#!/usr/bin/env python3
"""Web and mobile market data for web-google-analyst. No keys, no login. Snapshots: $M/snapshots/<platform>/YYYY-MM-DDTHHMM.json
  market.py gp app ID [--reviews 40] [--country us]   Play card: exact installs, ★, ratings, release, dev, IAP/ads + newest and 1–2★ reviews
  market.py gp search "kw1|kw2" [--n 30]              Play search per keyword (release date of the leaders), verdict пусто/лидер/забито
  market.py gp dev "KAYAC Inc."|DEV_ID [--max 120] [--also id,id]   developer catalog sorted by installs
  market.py gp snapshot [--countries us,gb,de,br,in]  store front + 5 game categories + watchlist → exact installs per app
  market.py cg snapshot | cg game SLUG                CrazyGames new/hot/updated/categories (plays, votes) · one game page (rating, votes, developer)
  market.py poki snapshot | poki game SLUG            Poki new + home (developer) · one game (rating, votes)
  market.py yt snapshot | yt game SLUG | yt dev SLUG  YouTube Playables through Playables Radar (independent tracker): plays, +7 d, plays/day, age
  market.py as snapshot                               App Store US top free + new free games (iTunes RSS) — demand source only
  market.py risers gp|cg|yt [--days 7] [--top 30] [--new 90]   growth: latest snapshot vs the one nearest N days earlier
  market.py find "kw1|kw2"                            matching names in the latest snapshot of every platform
  market.py compete "kw1|kw2|kw3" [--out F.json] [--no-scout]   scout_compete.py (Roblox, Steam, CrazyGames, Playgama) + Play + Playables + Poki
  market.py video cg SLUG|gp APP_ID|url URL --out DIR   gameplay video: CrazyGames preview mp4 (portrait if any), Play promo or any YouTube link (yt-dlp)
                                                      → then tools/media_intake.py FILE <GameFactory>/DesignLibrary/market/references --note "…" for the storyboard
Strong game: Play ≥ 1M installs · Playables ≥ 1M plays · CrazyGames ≥ 50k votes (scout rule) · Poki ≥ 100k votes.
Growth needs two snapshots; with one, print «нет данных». Numbers are as seen, write them with the date."""
import datetime as dt, html, json, os, re, subprocess, sys, time, urllib.parse
import shutil
from pathlib import Path

SC = str(Path(__file__).resolve().parents[1] / 'scout'); sys.path.insert(0, SC)
from scout_lib import get, save, load          # noqa: E402  (shared with game-idea-scout)
from scout_compete import relevant, verdict    # noqa: E402

GF = str(Path(__file__).resolve().parents[2] / 'GameFactory')
M = os.environ.get('MARKET_DIR') or os.path.join(GF, 'DesignLibrary/market'); SN = os.path.join(M, 'snapshots')
TODAY = dt.date.today()
GP_CATS = ['GAME_CASUAL', 'GAME_SIMULATION', 'GAME_PUZZLE', 'GAME_ARCADE', 'GAME_ACTION']
CG_PAGES = ['new', 'hot', 'updated', 'c/casual', 'c/clicker', 'c/driving', 'c/puzzle', 'c/action']
PR = 'https://playablesradar.com'
PR_PAGES = ['/trending', '/new', '/top', '/games?age=0-60&sort=growth'] + ['/genre/' + g for g in 'action arcade board-card brain-puzzle multiplayer music racing rpg-strategy simulation sports trivia-word'.split()] + \
    ['/theme/' + t for t in 'animals asmr brain-test brainrot cooking destruction draw driving evolution heist hide-seek io makeover match merge mini-games obby ragdoll rescue runner shooter sort sports strategy tycoon word'.split()]


def arg(name, default=None, cast=str):
    return cast(sys.argv[sys.argv.index(name) + 1]) if name in sys.argv else default


def page(u):
    try: return get(u, as_json=False)
    except Exception as e: print(f'  ! {u[:90]}: {e}', file=sys.stderr); return ''


def gps():
    try: import google_play_scraper as g
    except ImportError: sys.exit('нет google_play_scraper: /usr/local/bin/python3 -m pip install --user google-play-scraper')
    return g


def n(x):
    return f'{x / 1e6:.1f}M' if x >= 1e6 else f'{x / 1e3:.0f}k' if x >= 1e3 else str(x)


def latest(plat):
    s = load(os.path.join(SN, plat)); return s[-1][1] if s else None


# ---------- Google Play ----------
def gp_card(app_id, country='us'):
    g = gps()
    for i in range(3):
        try:
            a = g.app(app_id, lang='en', country=country); break
        except g.exceptions.NotFoundError: return None
        except Exception: time.sleep(2 * (i + 1))
    else: return None
    rel = a.get('released'); age = None
    try: age = (TODAY - dt.datetime.strptime(rel, '%b %d, %Y').date()).days
    except Exception: pass
    return dict(id=app_id, t=a.get('title'), dev=a.get('developer'), dev_id=a.get('developerId'), real=a.get('realInstalls') or 0,
                installs=a.get('installs'), score=round(a.get('score') or 0, 2), ratings=a.get('ratings') or 0, released=rel, age=age,
                updated=dt.date.fromtimestamp(a['updated']).isoformat() if a.get('updated') else None, genre=a.get('genre'), gid=a.get('genreId') or '',
                ads=a.get('containsAds'), iap=a.get('offersIAP'), iap_range=a.get('inAppProductPrice'), video=a.get('video'),
                summary=a.get('summary'), url=f'https://play.google.com/store/apps/details?id={app_id}')


def gp_app():
    c = gp_card(sys.argv[3], arg('--country', 'us')) or sys.exit('нет такой карточки в Play')
    print(f"{c['t']} · {c['dev']} · {c['genre']} · {c['url']}")
    print(f"установки {c['installs']} (точно {c['real']:,}) · ★{c['score']} · оценок {c['ratings']:,} · вышла {c['released']} ({c['age']} д) · обновлена {c['updated']}")
    print(f"реклама {c['ads']} · IAP {c['iap']} {c['iap_range'] or ''} · видео {c['video'] or 'нет'}\n{c['summary']}")
    k = arg('--reviews', 40, int)
    if k:
        g = gps(); new, _ = g.reviews(c['id'], lang='en', country='us', sort=g.Sort.NEWEST, count=k)
        bad = [r for s in (1, 2) for r in g.reviews(c['id'], lang='en', country='us', sort=g.Sort.MOST_RELEVANT, count=k // 2, filter_score_with=s)[0]]
        print(f"\nсвежие {len(new)}: средняя ★{sum(r['score'] for r in new) / max(len(new), 1):.1f}")
        for r in new[:12]: print(f"  ★{r['score']} {r['at']:%d.%m} {r['content'][:150]!r}")
        print('частые жалобы (1–2★, по полезности):')
        for r in bad[:15]: print(f"  ★{r['score']} 👍{r['thumbsUpCount']} {r['content'][:150]!r}")
    if '--json' in sys.argv: json.dump(c, open(arg('--json'), 'w'), ensure_ascii=False, indent=1)


def gp_search_kw(q, nhits=30):
    g = gps(); res = []
    try: hits = g.search(q, lang='en', country='us', n_hits=nhits)
    except Exception as e: print(f'  ! Play search {q}: {e}', file=sys.stderr); return dict(q=q, found=0, strong=0, verdict='нет данных', top=[])
    inst = lambda h: int(re.sub(r'\D', '', h.get('installs') or '0') or 0)
    hits.sort(key=inst, reverse=True)
    for h in hits[:16]:
        c = gp_card(h['appId']) or dict(id=h['appId'], t=h['title'], real=inst(h), score=h.get('score'), age=None, dev=h.get('developer'),
                                         url=f"https://play.google.com/store/apps/details?id={h['appId']}")
        if c.get('gid') is not None and not c.get('gid', 'GAME').startswith('GAME'): continue   # apps (file recovery, cleaners) are not competitors
        c['match'] = relevant(c['t'] or '', q); res.append(c)
    strong = [c for c in res if c['match'] and c['real'] >= 1e6]
    near = [c for c in res if not c['match'] and c['real'] >= 1e6]   # Play search is semantic: strong games without the keyword in the title are often direct rivals
    return dict(q=q, found=len(hits), strong=len(strong), near=len(near), young_strong=sum(1 for c in strong if (c.get('age') or 9999) <= 730),
                verdict=verdict(len(strong)), top=res)


def gp_search():
    for q in sys.argv[3].split('|'):
        r = gp_search_kw(q.strip(), arg('--n', 30, int))
        print(f"\nPlay «{r['q']}»: {r['verdict']} · найдено {r['found']}, сильных по названию (≥1M) {r['strong']}, из них моложе 2 лет {r.get('young_strong', 0)}")
        for c in r['top']:
            print(f"  {'*' if c['match'] else ' '} {n(c['real']):>6} ★{c.get('score') or 0:.1f} {('%d д' % c['age']) if c.get('age') is not None else '?':>7} {c['t'][:48]:48} {c.get('dev', '')[:22]:22} {c['url']}")


def gp_dev():
    who = sys.argv[3]; mx = arg('--max', 120, int)
    q = f'dev?id={who}' if who.isdigit() else 'developer?id=' + urllib.parse.quote_plus(who)
    ids = list(dict.fromkeys(re.findall(r'details\?id=([A-Za-z0-9._]+)', page(f'https://play.google.com/store/apps/{q}&hl=en&gl=us'))))
    cards = [c for c in (gp_card(i) for i in ids[:mx]) if c]
    name = cards[0]['dev'] if cards else who
    # the page lists ~20 apps; searches by the studio name + genre words and --also ids add the rest
    w0 = name.split()[0]; extra = [x for x in (arg('--also') or '').split(',') if x]
    for q in [name, w0, w0 + ' game'] + [w0 + ' ' + g for g in ('ragdoll', 'puzzle', 'action', 'draw', 'simulator', 'casual', 'idle', 'number')]:
        try: extra += [h['appId'] for h in gps().search(q, lang='en', country='us', n_hits=100) if h.get('developer') == name]
        except Exception as e: print(f'  ! поиск «{q}»: {e}', file=sys.stderr)
    for i in dict.fromkeys(extra):
        if i not in ids and len(cards) < mx:
            c = gp_card(i); ids.append(i); cards += [c] if c else []
    cards = [c for c in cards if c['dev'] == name]; cards.sort(key=lambda c: -c['real'])
    print(f'{name}: {len(cards)} игр в Play (снято {TODAY}; страница студии + поиск, может быть неполно)')
    for c in cards: print(f"  {n(c['real']):>6} ★{c['score']:.1f} {c['released'] or '?':>13} {c['genre'] or '':12} {c['t'][:50]:50} {c['url']}")
    if '--json' in sys.argv: json.dump(cards, open(arg('--json'), 'w'), ensure_ascii=False, indent=0)


def gp_snapshot():
    srcs = {}
    for cc in arg('--countries', 'us,gb,de,br,in').split(','):
        for p in ['store/games'] + ['store/apps/category/' + c for c in GP_CATS]:
            for i in re.findall(r'details\?id=([A-Za-z0-9._]+)', page(f'https://play.google.com/{p}?hl=en&gl={cc}')):
                srcs.setdefault(i, set()).add(f"{cc}:{p.split('/')[-1]}")
    w = os.path.join(M, 'watch.txt')   # ids we follow on purpose (studios, refs, competitors)
    if os.path.exists(w):
        for i in re.findall(r'^([A-Za-z][A-Za-z0-9._]+)', open(w).read(), re.M): srcs.setdefault(i, set()).add('watch')
    prev = latest('googleplay') or {}
    for i in (prev.get('apps') or {}): srcs.setdefault(i, set()).add('prev')   # keep following what we saw, so growth exists
    apps = {}
    for k, i in enumerate(srcs):
        c = gp_card(i)
        if c: apps[i] = {x: c[x] for x in ('t', 'dev', 'real', 'score', 'ratings', 'released', 'age', 'genre')} | dict(src=sorted(srcs[i]))
        if k % 50 == 49: print(f'  … {k + 1}/{len(srcs)}', file=sys.stderr)
    print(save(os.path.join(SN, 'googleplay'), dict(apps=apps)), len(apps), 'apps')


# ---------- CrazyGames ----------
def next_data(h):
    m = re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', h, re.S); return json.loads(m.group(1)) if m else {}


def walk(o, ok):
    if isinstance(o, dict):
        if ok(o): yield o
        for v in o.values(): yield from walk(v, ok)
    elif isinstance(o, list):
        for v in o: yield from walk(v, ok)


def cg_snapshot():
    games = {}
    for p in CG_PAGES:
        for g in walk(next_data(page('https://www.crazygames.com/' + p)), lambda o: 'slug' in o and 'totalPlays' in o):
            x = games.setdefault(g['slug'], dict(name=g.get('name'), plays=g.get('totalPlays'), likes=g.get('totalLikes'), votes=g.get('totalVotes'),
                                                cat=g.get('categoryName'), year=g.get('releaseYear'), src=[]))
            x['src'].append(p)
    print(save(os.path.join(SN, 'crazygames'), dict(games=games)), len(games), 'games')


def cg_game():
    s = sys.argv[3]; h = page(f'https://www.crazygames.com/game/{s}'); t = json.dumps(next_data(h))
    f = lambda k: (re.search(r'"%s":\s*"?([^",}]+)' % k, t) or [None, None])[1]
    up, down = int(f('upvotes') or 0), int(f('downvotes') or 0)
    cat = (re.search(r'"category":\s*\{[^}]*?"name":\s*"([^"]+)', t) or [0, '?'])[1]
    print(f"https://www.crazygames.com/game/{s} · рейтинг {f('rating')} · голосов {up + down:,} (👍{up:,} 👎{down:,}) · разработчик {f('developer') or '?'} · "
          f"категория {cat} · запусков {f('totalPlays') or 'нет на странице'} (снято {TODAY})")


# ---------- Poki ----------
def poki_state(h):
    m = re.search(r'window\.INITIAL_STATE\s*=\s*JSON\.parse\("(.*?)"\);', h, re.S)
    return json.loads(json.loads('"' + m.group(1) + '"')) if m else {}


def poki_snapshot():
    games = {}
    for p in ['/en/new', '/en']:
        for g in walk(poki_state(page('https://poki.com' + p)), lambda o: o.get('type') == 'game' and 'slug' in o):
            games.setdefault(g['slug'], dict(title=g.get('title'), dev=g.get('developer'), src=[]))['src'].append(p)
    print(save(os.path.join(SN, 'poki'), dict(games=games)), len(games), 'games')


def poki_game_info(s):
    h = page(f'https://poki.com/en/g/{s}')
    rv = re.search(r'"ratingValue":\s*([\d.]+)', h); rc = re.search(r'"ratingCount":\s*(\d+)', h)
    return dict(slug=s, rating=float(rv[1]) if rv else None, votes=int(rc[1]) if rc else None, url=f'https://poki.com/en/g/{s}')


def poki_search(q):
    try: d = get('https://api.poki.com/search/query/3?q=' + urllib.parse.quote(q))
    except Exception as e: print(f'  ! Poki search {q}: {e}', file=sys.stderr); return []
    return [dict(slug=g['slug'], title=g['title'], dev=g.get('developer')) for g in d.get('games', [])]


def poki_game():
    r = poki_game_info(sys.argv[3]); print(f"{r['url']} · рейтинг {r['rating']} · голосов {r['votes']:,} (снято {TODAY})" if r['votes'] else f"{r['url']}: нет данных")


# ---------- YouTube Playables (Playables Radar) ----------
def pr_rows(h):
    """Rows of a Playables Radar table: # | game + publisher | genre | plays | +7 d | plays/day | age (days) | beats peers."""
    for row in h.split('<tr><td class="rk">')[1:]:
        row = row.split('</tr>', 1)[0]
        g = re.search(r'href="/game/([a-z0-9-]+)">([^<]*)</a>', row); p = re.search(r'href="/publisher/[a-z0-9-]+">(?:<img[^>]*>)?([^<]*)</a>', row)
        v = re.findall(r'<td class="[^"]*" data-v="(-?[\d.]+)"', row)   # numeric cells in order: plays, +7 d, plays/day, age, beats
        gen = re.search(r'class="c-genre" data-v="([^"]*)"', row)
        if g and len(v) >= 4:
            yield g[1], dict(name=html.unescape(g[2]), pub=html.unescape(p[1]) if p else '', genre=gen[1] if gen else '',
                             plays=int(float(v[0])), g7=int(float(v[1])), ppd=int(float(v[2])), age=int(float(v[3])))


def yt_snapshot():
    games = {}
    for p in PR_PAGES:
        for slug, d in pr_rows(page(PR + p)): games.setdefault(slug, d | dict(src=[]))['src'].append(p)
        time.sleep(0.5)
    print(save(os.path.join(SN, 'playables'), dict(games=games)), len(games), 'games')


def text(h):
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'<script.*?</script>', ' ', h, flags=re.S))))


def yt_game():
    t = text(page(f'{PR}/game/{sys.argv[3]}'))
    m = re.search(r'(?:Published by.*?)?Total plays.*?Beats peers.*?games aged [\d–-]+ days', t)
    a = re.search(r'is a .*? game on YouTube Playables.*?(?=Benchmarks by age|$)', t)
    print(f'{PR}/game/{sys.argv[3]} (Playables Radar, сторонний трекер, снято {TODAY})')
    print(m[0] if m else 'нет данных'); print(a[0][:900] if a else '')


def yt_dev():
    s = sys.argv[3]; h = page(f'{PR}/developer/{s}') or page(f'{PR}/publisher/{s}')
    t = text(h); print(f'{PR}/developer/{s} (снято {TODAY})'); print((re.search(r'Developer of.*?plays\.?', t) or re.search(r'Publisher of.*?plays\.?', t) or [''])[0])
    for slug, d in pr_rows(h): print(f"  {n(d['plays']):>6} +7д {n(d['g7']):>5} {n(d['ppd']):>5}/д {d['age']:>4} д {d['genre']:12} {d['name'][:50]} {PR}/game/{slug}")
    if '<tr><td class="rk">' not in h:   # page without a table: plain list of game links
        for slug, name in dict(re.findall(r'href="/game/([a-z0-9-]+)"[^>]*>([^<]{3,80})<', h)).items(): print(f'  {name.strip()[:60]} {PR}/game/{slug}')


# ---------- App Store ----------
def as_snapshot():
    apps = {}
    for feed in ('topfreeapplications', 'newfreeapplications'):
        d = get(f'https://itunes.apple.com/us/rss/{feed}/limit=100/genre=6014/json')
        for k, e in enumerate(d['feed'].get('entry', []), 1):
            i = e['id']['attributes']['im:id']
            apps.setdefault(i, dict(name=e['im:name']['label'], dev=e['im:artist']['label'], url=e['id']['label'], rank={}))['rank'][feed] = k
    print(save(os.path.join(SN, 'appstore'), dict(apps=apps)), len(apps), 'apps')


# ---------- growth, search, competition ----------
KEY = {'gp': ('googleplay', 'apps', 'real', 't'), 'cg': ('crazygames', 'games', 'plays', 'name'), 'yt': ('playables', 'games', 'plays', 'name')}


def risers():
    plat, coll, metric, nm = KEY[sys.argv[2]]; days = arg('--days', 7, int); top = arg('--top', 30, int); newd = arg('--new', 0, int)
    s = load(os.path.join(SN, plat))
    if len(s) < 2 or '--single' in sys.argv:
        if not s: return print(f'{plat}: снимков нет')
        tn, new = s[-1]; rows = []
        for k, v in new[coll].items():
            if newd and (v.get('age') or 10 ** 6) > newd: continue
            if plat == 'playables' and v.get('g7'): rows.append((v['g7'] / 7, v['g7'] / max(v['plays'] - v['g7'], 1), k, v))
            elif plat == 'googleplay' and v.get('real') and v.get('age'): rows.append((v['real'] / max(v['age'], 1), None, k, v))
        if not rows: return print(f'{plat}: снимков {len(s)} — рост: нет данных (нужно ≥ 2)')
        rows.sort(key=lambda r: -r[0])
        how = 'колонка трекера «+7 д» / 7' if plat == 'playables' else 'установки / дни с выхода (средний темп, не свежий рост)'
        print(f'{plat}: один снимок {tn:%d.%m}; метрика в день = {how}; игр {len(rows)}')
        for per, rel, k, v in rows[:top]:
            print(f"  +{n(int(per)):>6}/д {'(' + format(rel * 100, '+.0f') + '% за 7 д)' if rel is not None else ''} всего {n(v[metric]):>6} возраст {v.get('age', '?')} д {v.get(nm, k)[:45]} · {k}")
        return
    tn, new = s[-1]; to, old = min(s[:-1], key=lambda x: abs((tn - x[0]).days - days))
    span = (tn - to).total_seconds() / 86400
    if span < 0.8: return print(f'{plat}: снимки ближе суток — рост: нет данных')
    rows = []
    for k, v in new[coll].items():
        o = old[coll].get(k)
        if not o or not o.get(metric) or v.get(metric) is None: continue
        if newd and (v.get('age') or 0) > newd: continue
        d = v[metric] - o[metric]; rows.append((d / span, d / o[metric], k, v))
    rows.sort(key=lambda r: -r[0])
    print(f'{plat}: {to:%d.%m %H:%M} → {tn:%d.%m %H:%M} ({span:.1f} д вместо {days}), игр в обоих снимках {len(rows)}; метрика {metric} в день')
    for per, rel, k, v in rows[:top]: print(f"  +{n(int(per)):>6}/д ({rel * 100:+.1f}%) всего {n(v[metric]):>6} {v.get(nm, k)[:50]} · {k}")


def find():
    qs = [q.strip() for q in sys.argv[2].split('|')]
    for plat, coll, f in (('playables', 'games', 'name'), ('crazygames', 'games', 'name'), ('poki', 'games', 'title'), ('googleplay', 'apps', 't'), ('appstore', 'apps', 'name')):
        d = latest(plat)
        if not d: print(f'{plat}: снимка нет'); continue
        hit = [(k, v) for k, v in d[coll].items() if any(relevant(v.get(f) or '', q) for q in qs)]
        print(f"{plat} ({d['date']}, в снимке {len(d[coll])}): совпадений {len(hit)}")
        for k, v in sorted(hit, key=lambda x: -(x[1].get('plays') or x[1].get('real') or 0))[:12]:
            num = v.get('plays') or v.get('real'); print(f"  {n(num) if num else '':>6} {v.get(f)[:55]} · {k}")


def compete():
    qs = [q.strip() for q in sys.argv[2].split('|')]; out = {'date': TODAY.isoformat(), 'keywords': qs}
    if '--no-scout' not in sys.argv:
        f = (arg('--out') or f'/tmp/compete-{os.getpid()}.json') + '.scout.json'
        r = subprocess.run([sys.executable, os.path.join(SC, 'scout_compete.py'), '|'.join(qs), '--out', f], capture_output=True, text=True)
        print(r.stdout.strip()); out['scout'] = json.load(open(f)) if os.path.exists(f) else r.stderr[-500:]
    out['googleplay'] = [gp_search_kw(q) for q in qs]
    for r in out['googleplay']:
        print(f"\nGoogle Play «{r['q']}»: {r['verdict']} · сильных (≥1M, по названию) {r['strong']}, моложе 2 лет {r.get('young_strong', 0)}" + (f" · ещё {r['near']} сильных без слова в названии — открой, часто это прямые конкуренты" if r.get('near') else ''))
        for c in r['top'][:6]: print(f"  {'*' if c['match'] else ' '} {n(c['real']):>6} ★{c.get('score') or 0:.1f} {c['t'][:50]} {c['url']}")
    yt = latest('playables')
    for q in qs:
        if yt:
            hit = sorted([(k, v) for k, v in yt['games'].items() if relevant(v['name'], q)], key=lambda x: -x[1]['plays'])
            st = sum(1 for _, v in hit if v['plays'] >= 1e6)
            out.setdefault('playables', []).append(dict(q=q, found=len(hit), strong=st, verdict=verdict(st), top=[dict(slug=k, **v) for k, v in hit[:6]]))
            print(f"\nPlayables «{q}» (снимок Playables Radar {yt['date']}, {len(yt['games'])} игр — не весь каталог): {verdict(st)} · совпадений {len(hit)}, сильных (≥1M запусков) {st}")
            for k, v in hit[:6]: print(f"  {n(v['plays']):>6} +7д {n(v['g7']):>5} {v['age']:>4} д {v['name'][:50]} · {PR}/game/{k}")
        else: print('\nPlayables: снимка нет — запусти «market.py yt snapshot»')
        hit = [g for g in poki_search(q) if relevant(g['title'], q)][:6]
        hit = [g | poki_game_info(g['slug']) for g in hit]; st = sum(1 for g in hit if (g.get('votes') or 0) >= 1e5)
        out.setdefault('poki', []).append(dict(q=q, found=len(hit), strong=st, verdict=verdict(st), top=hit))
        print(f"\nPoki «{q}» (поиск Poki): {verdict(st)} · по названию {len(hit)}, сильных (≥100k голосов) {st}")
        for g in hit: print(f"  ★{g.get('rating')} {g.get('votes') or 0:>10,} гол  {g['title'][:45]} · {g.get('dev') or ''} · {g['url']}")
    if arg('--out'): json.dump(out, open(arg('--out'), 'w'), ensure_ascii=False, indent=1); print('\n→', arg('--out'))


def video():
    kind, x = sys.argv[2], sys.argv[3]; out = arg('--out') or sys.exit('--out DIR'); os.makedirs(out, exist_ok=True)
    if kind == 'cg':
        t = json.dumps(next_data(page(f'https://www.crazygames.com/game/{x}')))
        v = re.search(r'"portraitOriginal":\s*"([^"]+\.mp4)"', t) or re.search(r'"original":\s*"([^"]+\.mp4)"', t)
        if not v: sys.exit('у игры нет видео на CrazyGames')
        f = os.path.join(out, f'cg_{x}.mp4'); subprocess.run(['curl', '-sL', '-o', f, 'https://videos.crazygames.com/' + v[1]], check=True)
    else:
        u = x if kind == 'url' else (gp_card(x) or {}).get('video') or sys.exit('у карточки Play нет видео')
        u = re.sub(r'.*/embed/([\w-]+).*', r'https://www.youtube.com/watch?v=\1', u)
        f = os.path.join(out, f"{kind}_{re.sub(r'[^A-Za-z0-9._-]', '_', x)[-60:]}.mp4")
        downloader = os.environ.get('ROBLOX_YTDLP') or shutil.which('yt-dlp') or os.path.expanduser('~/.local/bin/yt-dlp')
        subprocess.run([downloader, '-q', '-f', 'mp4[height<=720]/best[height<=720]/best', '-o', f, u], check=True)
    print(f, f'{os.path.getsize(f) / 1e6:.1f} MB')


CMD = {('gp', 'app'): gp_app, ('gp', 'search'): gp_search, ('gp', 'dev'): gp_dev, ('gp', 'snapshot'): gp_snapshot,
       ('cg', 'snapshot'): cg_snapshot, ('cg', 'game'): cg_game, ('poki', 'snapshot'): poki_snapshot, ('poki', 'game'): poki_game,
       ('yt', 'snapshot'): yt_snapshot, ('yt', 'game'): yt_game, ('yt', 'dev'): yt_dev, ('as', 'snapshot'): as_snapshot}
if __name__ == '__main__':
    a = sys.argv[1:3]
    if tuple(a) in CMD: CMD[tuple(a)]()
    elif a and a[0] in ('risers', 'find', 'compete', 'video') and len(sys.argv) > 2: {'risers': risers, 'find': find, 'compete': compete, 'video': video}[a[0]]()
    else: print(__doc__)
