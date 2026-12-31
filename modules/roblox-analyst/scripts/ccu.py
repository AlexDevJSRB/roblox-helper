#!/usr/bin/env python3
"""Roblox CCU history, risers and forecast log. Data: RoWatcher daily avg/min/max (shared 2-day cache
<scout>/snapshots/rowatcher, 500 requests/day) + the daily chart snapshot of game-idea-scout.
  ccu.py show UNIVERSE[,UNIVERSE] [--days 21] [--asof YYYY-MM-DD] # daily avg/max, 3/7/14-day change, peak, phase
  ccu.py risers [--min 300] [--max 15000] [--max-age 90] [--fetch 200] [--top 60]
                                                      # games whose last full-day avg is in the band, ranked by recent growth
  ccu.py predict UNIVERSE[,U] DATE[,DATE]            # empirical forecast: avg, p25–p75 range, pace class, trend label
  ccu.py growth-table                                 # the empirical table behind predict (refresh after big cache growth)
  ccu.py forecast-add FILE.json                       # append forecasts (list of {universe,name,made,base_avg,
                                                      #   base_level,targets:[{date,avg,low,high}],trend,why}); checks schema, skips duplicates
  ccu.py forecast-check [--log PATH]                  # score every target whose date has data: error %, in range, direction
Numbers are daily averages (avg) unless the column says max. «нет данных» = RoWatcher has no row."""
import datetime as dt, json, os, sys, statistics as st
sys.path.insert(0, os.path.expanduser('~/.claude/skills/game-idea-scout/scripts'))
import scout_origin as so
from scout_lib import load

LIB = os.path.join(so.SCOUT.split('/DesignLibrary')[0], 'RobloxLibrary')
LOG = os.path.join(LIB, 'market/forecasts/forecasts.jsonl')


def rows(u):
    """[(date, avg, mx)] oldest first, via scout_origin's cache (fetches when stale)."""
    p = os.path.join(so.C, f'{u}.csv')
    if os.path.exists(p) and open(p).read(1) == '{': os.remove(p)  # cached error reply (limit), refetch
    so.history(u)
    if not os.path.exists(p): return []
    out = []; today = dt.date.today()
    for l in open(p):
        r = l.strip().split(',')
        if l[:2] == '20' and len(r) >= 4 and r[1] and float(r[1]) > 0:
            d = dt.date.fromisoformat(r[0])
            if d < today: out.append((d, float(r[1]), float(r[3] or r[1])))  # today's row is a partial day
    return out


def chg(h, n):
    """% change of avg: last full day vs n days before it."""
    if len(h) < n + 1: return None
    a, b = h[-1][1], h[-1 - n][1]
    return 100 * (a / b - 1) if b else None


def stats(h):
    if not h: return None
    full = h
    pk = max(full, key=lambda r: r[1])
    last = full[-1][1]
    tail = [r[1] for r in full[-4:]]
    ups = sum(1 for x, y in zip(tail, tail[1:]) if y > x)
    return dict(last_date=full[-1][0], last=last, peak=pk[1], peak_date=pk[0], d3=chg(h, 3), d7=chg(h, 7), d14=chg(h, 14),
                ups=ups, days=len(h), phase=so.phase([(d, v) for d, v, _ in full]))


def f(x, pct=False):
    if x is None: return '—'
    return f'{x:+.0f}%' if pct else (f'{x/1000:.1f}k' if x >= 1000 else f'{x:.0f}')


def show(us, days=21, asof=None):
    for u in us:
        h = rows(u)
        if asof: h = [r for r in h if r[0] < dt.date.fromisoformat(asof)]   # blind mode: the world as of that date
        s = stats(h)
        if not s: print(f'{u}: нет данных'); continue
        print(f'\n{u}: дней в RoWatcher {s["days"]}, пик avg {f(s["peak"])} ({s["peak_date"]:%d.%m}), {s["phase"]}; '
              f'изм. avg 3д {f(s["d3"],1)} 7д {f(s["d7"],1)} 14д {f(s["d14"],1)}')
        print('дата  avg  max')
        for d, a, m in h[-days:]: print(f'{d:%d.%m} {f(a):>6} {f(m):>6}')


def risers(lo=300, hi=15000, max_age=90, fetch=120, top=30):
    snap = load(os.path.join(so.SCOUT, 'snapshots/roblox'))[-1][1]
    today = dt.date.today(); pool = []
    for u, g in snap['games'].items():
        if not (lo / 2 <= g.get('playing', 0) <= hi * 2): continue  # morning snapshot is low; band checked on avg below
        if g.get('created') and (today - dt.date.fromisoformat(g['created'])).days > max_age: continue
        pool.append((g['playing'], u, g))
    pool.sort(reverse=True); out = []
    for _, u, g in pool[:fetch]:
        s = stats(rows(u))
        if not s or s['d3'] is None or not (lo <= s['last'] <= hi): continue
        like = 100 * g['up'] / max(1, g['up'] + g['down'])
        out.append((s['d3'] + 0.5 * (s['d7'] or 0), u, g, s, like))
    out.sort(key=lambda x: x[0], reverse=True)
    print(f"Снимок {snap.get('taken') or snap['date']}; полоса {lo}-{hi} сейчас, возраст ≤ {max_age} д; проверено {min(fetch,len(pool))} из {len(pool)}")
    print('счёт | universe | сейчас (снимок) | последний avg (дата) | 3д | 7д | рост дней из 3 | пик avg | лайк | созд. | обн. | название')
    for sc, u, g, s, like in out[:top]:
        print(f"{sc:+5.0f} | {u} | {f(g['playing'])} | {f(s['last'])} ({s['last_date']:%d.%m}) | {f(s['d3'],1)} | {f(s['d7'],1)} | {s['ups']}/3 | "
              f"{f(s['peak'])} {s['peak_date']:%d.%m} | {like:.0f}% | {g.get('created','?')} | {g.get('updated','?')} | {g['name']}")


# Weekday factors (avg of the day / Tue-Thu level), measured 2026-12 on the cache; refresh with `growth-table`.
WDAY = {0: 1.10, 1: 1.0, 2: 1.0, 3: 1.0, 4: 1.10, 5: 1.42, 6: 1.42}
CLASSES = ((1.0, '>100%'), (0.5, '50-100%'), (0.25, '25-50%'), (0.10, '10-25%'), (0.03, '3-10%'), (-0.03, '±3%'))


def cls(g):
    return next((n for lo, n in CLASSES if g > lo), '<-3%')


def level(h):
    """{date: weekday-equalised avg} — removes the weekend swing so growth is not counted twice."""
    return {d: a / WDAY[d.weekday()] for d, a, _ in h}


def growth_table(ks=range(1, 15)):
    """Empirical {(class, k): sorted ratios L(t+k)/L(t)} from every cached game; class = 2-day daily pace at t."""
    import glob; T = {}
    for p in glob.glob(os.path.join(so.C, '*.csv')):
        u = os.path.basename(p)[:-4]
        if open(p).read(1) != 'd': continue
        L = level(rows_cached(p))
        for t, v in L.items():
            a = L.get(t - dt.timedelta(2))
            if not a or a < 200 or v < 1000 or (t - dt.timedelta(1)) not in L: continue
            c = cls((v / a) ** 0.5 - 1)
            for k in ks:
                e = L.get(t + dt.timedelta(k))
                if e: T.setdefault((c, k), []).append(e / v)
    for v in T.values(): v.sort()
    return T


def rows_cached(p):
    out = []; today = dt.date.today()
    for l in open(p):
        r = l.strip().split(',')
        if l[:2] == '20' and len(r) >= 4 and r[1] and float(r[1]) > 0:
            d = dt.date.fromisoformat(r[0])
            if d < today: out.append((d, float(r[1]), float(r[3] or r[1])))
    return out


def q(v, x): return v[min(len(v) - 1, int(x * len(v)))]


def predict(u, dates, T=None):
    """Forecast avg for each date from the last full day: class of the 2-day pace → empirical median and p25–p75."""
    h = rows(u)
    if len(h) < 5: return None, 'мало данных (< 5 дней)'
    T = T or growth_table(); L = level(h); t = h[-1][0]
    a = L.get(t - dt.timedelta(2))
    if not a: return None, 'дыра в истории'
    c = cls((L[t] / a) ** 0.5 - 1); out = []
    for ds in dates:
        d = dt.date.fromisoformat(ds); k = (d - t).days; v = T.get((c, k), [])
        if len(v) < 8: out.append({'date': ds, 'avg': None, 'low': None, 'high': None, 'n': len(v)}); continue
        f = WDAY[d.weekday()]; r = lambda x: int(round(x, -2)) if x >= 1000 else int(round(x, -1))
        out.append({'date': ds, 'avg': r(L[t] * q(v, .5) * f), 'low': r(L[t] * q(v, .25) * f), 'high': r(L[t] * q(v, .75) * f), 'n': len(v)})
    return dict(universe=u, last_date=str(t), last_avg=h[-1][1], base_level=round(L[t]), pace_class=c, targets=out), None


def trend_label(base_level, target):
    """Label from the forecast, not from the current pace: weekday-equalised D+7 vs the last level."""
    x = target['avg'] / WDAY[dt.date.fromisoformat(target['date']).weekday()] / base_level - 1
    return 'взлёт' if x >= .5 else 'рост' if x >= .1 else 'плато' if x > -.1 else 'спад'


def forecast_add(path):
    items = json.load(open(path)); os.makedirs(os.path.dirname(LOG), exist_ok=True)
    seen = {(j['universe'], j['made']) for j in map(json.loads, open(LOG))} if os.path.exists(LOG) else set()
    need = {'universe', 'name', 'made', 'targets', 'trend', 'why'}; ok = 0
    with open(LOG, 'a') as fh:
        for it in items:
            miss = need - set(it)
            if 'base_level' not in it and 'base_avg' not in it: miss.add('base_level')
            bad = [t for t in it.get('targets', []) if not {'date', 'avg', 'low', 'high'} <= set(t) or not t['low'] <= t['avg'] <= t['high']]
            if miss or bad: print(f"! пропущен {it.get('name')}: нет {sorted(miss)} или кривые цели {bad}"); continue
            if (it['universe'], it['made']) in seen: print(f"! дубль {it['name']} {it['made']}"); continue
            fh.write(json.dumps(it, ensure_ascii=False, default=str) + '\n'); ok += 1
    print(f'+{ok} прогнозов → {LOG}')


def forecast_check(log=LOG):
    if not os.path.exists(log): print('журнала нет'); return
    today = dt.date.today(); n = hit = dirok = 0; errs = []
    print('сделан | игра | цель | прогноз avg [диапазон] | факт avg | ошибка | в диапазоне | направление')
    for l in open(log):
        it = json.loads(l); cp = os.path.join(so.C, f"{it['universe']}.csv")
        due = [dt.date.fromisoformat(t['date']) for t in it['targets'] if dt.date.fromisoformat(t['date']) < today]
        if due and os.path.exists(cp) and dt.date.fromtimestamp(os.path.getmtime(cp)) < today:
            have = [r[0] for r in rows_cached(cp)]
            if not have or max(have) < max(due): os.remove(cp)   # cache predates a due target: refetch
        h = {d: a for d, a, _ in rows(it['universe'])}
        for t in it['targets']:
            d = dt.date.fromisoformat(t['date'])
            if d >= today: print(f"{it['made']} | {it['name']} | {t['date']} | {f(t['avg'])} | ждём"); continue
            a = h.get(d)
            if a is None: print(f"{it['made']} | {it['name']} | {t['date']} | {f(t['avg'])} | нет данных"); continue
            e = 100 * (t['avg'] - a) / a; inr = t['low'] <= a <= t['high']
            f0 = WDAY[d.weekday()]; base = it.get('base_level') or it['base_avg']
            dpred = t['avg'] / f0 >= base; dact = a / f0 >= base   # both weekday-equalised vs the level at forecast time
            n += 1; hit += inr; dirok += dpred == dact; errs.append(abs(e))
            print(f"{it['made']} | {it['name']} | {t['date']} | {f(t['avg'])} [{f(t['low'])}–{f(t['high'])}] | {f(a)} | {e:+.0f}% | "
                  f"{'да' if inr else 'нет'} | {'верно' if dpred == dact else 'мимо'}")
    if n: print(f'\nИтого {n} целей: в диапазоне {hit}/{n}, направление {dirok}/{n}, медиана |ошибки| {st.median(errs):.0f}%')


if __name__ == '__main__':
    a = sys.argv[1:]
    opt = lambda k, d: type(d)(a[a.index(k) + 1]) if k in a else d
    if not a: print(__doc__); sys.exit(0)
    if a[0] == 'show': show(a[1].split(','), opt('--days', 21), opt('--asof', ''))
    elif a[0] == 'risers': risers(opt('--min', 300), opt('--max', 15000), opt('--max-age', 90), opt('--fetch', 200), opt('--top', 60))
    elif a[0] == 'predict':
        T = growth_table()
        for u in a[1].split(','):
            r, err = predict(u, a[2].split(','), T)
            if err: print(u, err); continue
            t7 = next((t for t in reversed(r['targets']) if t['avg']), None)
            print(json.dumps({**r, 'trend': trend_label(r['base_level'], t7) if t7 else '—'}, ensure_ascii=False))
    elif a[0] == 'growth-table':
        T = growth_table()
        for c in [n for _, n in CLASSES] + ['<-3%']:
            for k in (3, 5, 7):
                v = T.get((c, k), [])
                if len(v) >= 8: print(f'{c:8} k={k} n={len(v):5} медиана {q(v,.5):.2f} p25 {q(v,.25):.2f} p75 {q(v,.75):.2f}')
    elif a[0] == 'forecast-add': forecast_add(a[1])
    elif a[0] == 'forecast-check': forecast_check(opt('--log', LOG))
    else: print(__doc__)
