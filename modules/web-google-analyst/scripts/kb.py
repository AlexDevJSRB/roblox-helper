#!/usr/bin/env python3
"""Knowledge base of web-google-analyst: <GameFactory>/DesignLibrary/market/
  kb.py known "<name>" ["<name>" …]   earlier cards, reports and ledgers (market/ and scout/) — read them before researching again
  kb.py add FILE.json                 add or merge cards (one object or a list); numbers are appended, never overwritten
  kb.py index                         one-time: cards for every game already linked in scout reports and candidate ledgers (source=index)
  kb.py render                        GAMES.md (by platform) + stale list (numbers older than 30 days)
  kb.py score market=12 simple=13 feel=11 content=7 retention=6 viral=7 speed=8 original=5 money=3 [--gates 2,2,1]
                                      100-point total + verdict; any gate (constitution questions 1–3) = 0 caps the verdict at «Доработать»
  kb.py check REPORT.md               the report has every required part (see references/output.md); exit 1 if not
  kb.py forecast add "<name>" SCORE "<verdict>" PLATFORM [--report PATH] · forecast close "<name>" "<fact with numbers and date>" right|wrong "<lesson>"
  kb.py forecast list                 open forecasts and the hit rate of closed ones (read before scoring: where I was wrong)
  kb.py outcome "<game>" PLATFORM "<metrics with date>" ["<note>"]      result of Alex's prototype or published game → outcomes.tsv
  kb.py reject "<game>" PLATFORM "<reason as written by the platform>"  platform or publisher rejection → rejections.md
Card fields: id (slug), name, platform, url; optional studio, genre, mechanic (main verb), hook, numbers [{metric, value, date, source}],
  status (растёт|жива|умерла|наша), verdict (взять|частично|пример ошибки|нет), score100, score37 (old scout scale), notes, refs [paths], studied."""
import csv, datetime as dt, glob, json, os, re, sys

GF = re.search(r'^- GameFactory: `(.*?)`', open(os.path.expanduser('~/.claude/CLAUDE.md')).read(), re.M)[1]
M = os.environ.get('MARKET_DIR') or os.path.join(GF, 'DesignLibrary/market'); S = os.path.join(GF, 'DesignLibrary/scout')
DB = os.path.join(M, 'games.jsonl'); TODAY = dt.date.today().isoformat()
W = dict(market=15, simple=15, feel=15, content=10, retention=10, viral=10, speed=10, original=10, money=5)
RU = dict(market='рынок', simple='простота', feel='визуал и звук', content='масштаб контента', retention='удержание', viral='вирусность',
          speed='скорость и цена', original='оригинальность', money='монетизация')


def slug(s): return re.sub(r'[^a-z0-9а-яё]+', '-', s.lower()).strip('-')[:60]


def platform_of(url):
    for k, v in (('play.google', 'googleplay'), ('crazygames', 'crazygames'), ('playgama', 'playgama'), ('poki.com', 'poki'), ('youtube.com/playables', 'playables'),
                 ('playablesradar', 'playables'), ('roblox.com', 'roblox'), ('steampowered', 'steam'), ('apps.apple', 'appstore'), ('yandex', 'yandex')):
        if k in url: return v
    return 'other'


def rd():
    return {c['id']: c for c in (json.loads(l) for l in open(DB, encoding='utf8') if l.strip())} if os.path.exists(DB) else {}


def wr(db):
    with open(DB + '.tmp', 'w', encoding='utf8') as f:
        for c in sorted(db.values(), key=lambda c: (c['platform'], c['name'].lower())): f.write(json.dumps(c, ensure_ascii=False) + '\n')
    os.replace(DB + '.tmp', DB)


def merge(db, c):
    for k in ('name', 'platform', 'url'):
        if not c.get(k): raise SystemExit(f'карточка без поля {k}: {c}')
    c.setdefault('id', slug(c['name']) + '-' + c['platform']); c.setdefault('studied', TODAY)
    for x in c.get('numbers', []):
        if not (x.get('date') and x.get('source')): raise SystemExit(f"{c['name']}: число без даты или источника: {x}")
    o = db.get(c['id'])
    if not o: db[c['id']] = c; return 'новая'
    nums = o.get('numbers', []) + [x for x in c.get('numbers', []) if x not in o.get('numbers', [])]
    refs = list(dict.fromkeys(o.get('refs', []) + c.get('refs', [])))
    if o.get('source') == 'index': o.pop('source')
    o.update({k: v for k, v in c.items() if v not in (None, '', [])}, numbers=nums, refs=refs); return 'обновлена'


def known(names):
    files = [f for p in ('*.md', 'reports/*.md', 'studios/*.md', '*.tsv', '*.jsonl') for f in glob.glob(os.path.join(M, p))] + \
            [f for p in ('*.md', 'roblox-ideas/*.md', 'candidates/*.tsv', 'briefs/*/*.md') for f in glob.glob(os.path.join(S, p))]
    for nm in [x.strip() for n0 in names for x in n0.split('|') if x.strip()]:
        hits = [(f, i, l) for f in sorted(files) for i, l in enumerate(open(f, errors='ignore'), 1) if nm.lower() in l.lower()]
        print(f'{nm}: ' + ('раньше не встречалась' if not hits else f'{len(hits)} упоминаний'))
        for f, i, l in hits[:8]: print(f'  {os.path.relpath(f, os.path.dirname(M))}:{i} {l.strip()[:170]}')


def index():
    db = rd(); found = {}
    for f in glob.glob(os.path.join(S, 'candidates/*.tsv')):
        for r in csv.reader(open(f, encoding='utf8'), delimiter='\t', quoting=csv.QUOTE_NONE):
            if len(r) > 1 and r[1].startswith('http') and r[0] != 'name':
                found.setdefault(r[1], dict(name=r[0].split(' (')[0].split(' → ')[0], ref=os.path.relpath(f, GF), why=(r[-1] if len(r) > 10 else '')))
    for f in sorted(glob.glob(os.path.join(S, '*.md')) + glob.glob(os.path.join(S, 'briefs/*/*.md')) + glob.glob(os.path.join(GF, 'DesignLibrary/benchmark/raw/*.md'))):
        for nm, u in re.findall(r'\[([^\]]{2,80})\]\((https?://[^)\s]+)\)', open(f, errors='ignore').read()):
            if platform_of(u) != 'other' and not re.search(r'/(search|benchmarks|stats|trending|new|developer|publisher)\b', u):
                found.setdefault(u, dict(name=nm, ref=os.path.relpath(f, GF), why=''))
    k = 0
    for u, x in found.items():
        c = dict(name=x['name'], platform=platform_of(u), url=u, refs=[x['ref']], source='index', notes=x['why'][:200])
        c['id'] = slug(c['name']) + '-' + c['platform']
        if c['id'] not in db: db[c['id']] = c; k += 1
        else: db[c['id']]['refs'] = list(dict.fromkeys(db[c['id']].get('refs', []) + [x['ref']]))
    wr(db); print(f'ссылок найдено {len(found)}, новых карточек {k}, всего {len(db)}')


def render():
    db = rd(); by = {}
    for c in db.values(): by.setdefault(c['platform'], []).append(c)
    out = [f'# Изученные игры · {len(db)} · сгенерировано kb.py {TODAY}', '',
           'Источник правды — `games.jsonl`. «index» = игра только упомянута в старом отчёте (открыть ссылку в refs), полной карточки нет.', '']
    stale = []
    for p in sorted(by):
        out += [f'## {p} ({len(by[p])})', '', '| Игра | Студия | Механика | Хук | Цифры | Вердикт | Где разбор |', '|---|---|---|---|---|---|---|']
        for c in sorted(by[p], key=lambda c: (c.get('source') == 'index', c['name'].lower())):
            nums = c.get('numbers', []); last = max((x['date'] for x in nums), default='')
            if nums and last < (dt.date.today() - dt.timedelta(days=30)).isoformat(): stale.append(c['name'])
            num = '; '.join(f"{x['metric']} {x['value']} ({x['date']})" for x in sorted(nums, key=lambda x: x['date'])[-2:])
            ref = ', '.join(os.path.basename(r) for r in c.get('refs', [])[:2])
            out.append(f"| [{c['name']}]({c['url']}) | {c.get('studio', '')} | {c.get('mechanic', '')} | {c.get('hook', '')} | {num} | "
                       f"{c.get('verdict', 'index' if c.get('source') == 'index' else '')}{' · ' + str(c['score100']) if c.get('score100') else ''} | {ref} |")
        out.append('')
    out += ['## Устарели (цифры старше 30 дней)', ', '.join(stale) or 'нет']
    open(os.path.join(M, 'GAMES.md'), 'w', encoding='utf8').write('\n'.join(out) + '\n'); print(f'GAMES.md: {len(db)} игр, устарели {len(stale)}')


def score(args):
    v = dict(a.split('=') for a in args if '=' in a); miss = [k for k in W if k not in v]
    if miss: raise SystemExit('нет критериев: ' + ', '.join(miss))
    tot = 0
    for k, mx in W.items():
        x = float(v[k]); tot += x
        if not 0 <= x <= mx: raise SystemExit(f'{k}={x} вне 0–{mx}')
    gates = [int(g) for g in (sys.argv[sys.argv.index('--gates') + 1].split(',') if '--gates' in sys.argv else [])]
    verdict = 'Разрабатывать' if tot >= 75 else 'Проверить прототипом' if tot >= 60 else 'Доработать' if tot >= 45 else 'Отложить' if tot >= 30 else 'Отказаться'
    capped = gates and min(gates) == 0 and tot >= 45
    clone = float(v.get('original', 10)) <= 3 and tot >= 45   # a direct clone of a game already on the target platform (DESIGN/DISTINCT.md)
    if capped or clone: verdict = 'Доработать'
    print(' · '.join(f'{RU[k]} {v[k]}/{W[k]}' for k in W) + f'\nИтог {tot:g}/100 → {verdict}' +
          (' (вопрос 1–3 фильтра = 0: выше «Доработать» нельзя)' if capped else '') +
          (' (оригинальность ≤ 3 — клон: выше «Доработать» нельзя, нужен свой глагол)' if clone and not capped else '') + ('' if gates else '\n! пороги 1–3 не переданы (--gates)'))


REQ = ['Вердикт', 'Рынок', 'Концепц', 'Core Loop', 'Meta', 'Первые 5', '30 с', 'Управление', 'Уровни', 'Вирусный хук', 'Web', 'Google Play', 'Playables',
       'MVP', 'Риски', 'Проверк']


def check(path):
    t = open(path, encoding='utf8').read(); bad = []
    concepts = re.split(r'\n### ', t)[1:]
    if not concepts: bad.append('нет ни одного концепта (заголовки «### …»)')
    for c in concepts:
        name = c.split('\n')[0][:60]
        bad += [f'«{name}»: нет пункта «{r}»' for r in REQ if r.lower() not in c.lower()]
        m = re.search(r'Итог\s*\**\s*(\d+)\s*/\s*100', c)
        parts = re.findall(r'(рынок|простота|визуал и звук|масштаб контента|удержание|вирусность|скорость и цена|оригинальность|монетизация)\s*(\d+(?:\.\d)?)\s*/\s*(\d+)', c)
        if not m: bad.append(f'«{name}»: нет «Итог N/100»')
        elif len(parts) < 9: bad.append(f'«{name}»: баллов по критериям {len(parts)} из 9')
        elif abs(sum(float(p[1]) for p in parts[:9]) - int(m[1])) > 0.5: bad.append(f'«{name}»: сумма критериев ≠ итогу')
        if 'http' not in c: bad.append(f'«{name}»: нет ни одной ссылки на рынок/конкурентов')
    if not re.search(r'критик|аудит', t, re.I): bad.append('нет раздела независимого аудита (критик)')
    if 'coverage/' not in t and 'Охват' not in t: bad.append('нет ссылки на журнал охвата')
    print('\n'.join(bad) if bad else f'ок: концептов {len(concepts)}'); sys.exit(1 if bad else 0)


FC = os.path.join(M, 'forecasts.tsv'); FCOL = ['date', 'name', 'score', 'verdict', 'platform', 'report', 'fact', 'result', 'lesson', 'closed']


def forecast(a):
    rows = list(csv.DictReader(open(FC, encoding='utf8'), delimiter='\t')) if os.path.exists(FC) else []
    if a[0] == 'add':
        rows.append(dict(date=TODAY, name=a[1], score=a[2], verdict=a[3], platform=a[4], report=sys.argv[sys.argv.index('--report') + 1] if '--report' in sys.argv else '',
                         fact='', result='', lesson='', closed=''))
    elif a[0] == 'close':
        r = [r for r in rows if r['name'].lower() == a[1].lower() and not r['closed']] or sys.exit('открытого прогноза нет: ' + a[1])
        r[-1].update(fact=a[2], result=a[3], lesson=a[4], closed=TODAY)
    else:
        op = [r for r in rows if not r['closed']]; cl = [r for r in rows if r['closed']]
        print(f'открыто {len(op)}, закрыто {len(cl)}, верных {sum(r["result"] == "right" for r in cl)}')
        for r in op: print(f"  ? {r['date']} {r['name']} {r['score']} {r['verdict']} {r['platform']}")
        for r in cl: print(f"  {'✓' if r['result'] == 'right' else '✗'} {r['name']} {r['score']} {r['verdict']} → {r['fact']} · урок: {r['lesson']}")
        return
    with open(FC, 'w', encoding='utf8', newline='') as f:
        w = csv.DictWriter(f, FCOL, delimiter='\t'); w.writeheader(); w.writerows(rows)
    print('записано:', a[1])


def append(path, header, line):
    new = not os.path.exists(path)
    with open(path, 'a', encoding='utf8') as f: f.write((header + '\n' if new else '') + line + '\n')
    print('записано →', os.path.relpath(path, GF))


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a: print(__doc__)
    elif a[0] == 'known': known(a[1:])
    elif a[0] == 'add':
        db = rd(); d = json.load(open(a[1])); res = [merge(db, c) for c in (d if isinstance(d, list) else [d])]; wr(db)
        print(f"{res.count('новая')} новых, {res.count('обновлена')} обновлено, всего {len(db)}")
    elif a[0] == 'index': index()
    elif a[0] == 'render': render()
    elif a[0] == 'score': score(a[1:])
    elif a[0] == 'check': check(a[1])
    elif a[0] == 'forecast': forecast(a[1:] or ['list'])
    elif a[0] == 'outcome': append(os.path.join(M, 'outcomes.tsv'), 'date\tgame\tplatform\tmetrics\tnote', '\t'.join([TODAY] + a[1:4] + [a[4] if len(a) > 4 else '']))
    elif a[0] == 'reject': append(os.path.join(M, 'rejections.md'), '# Отказы площадок и издателя\n\n| Дата | Игра | Площадка | Причина |\n|---|---|---|---|',
                                  f'| {TODAY} | {a[1]} | {a[2]} | {a[3]} |')
    else: print(__doc__)
