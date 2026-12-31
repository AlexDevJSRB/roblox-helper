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
import csv, datetime as dt, fcntl, json, math, os, sys, statistics as st
from pathlib import Path
from tempfile import NamedTemporaryFile

from paths import MARKET

sys.path.insert(0, str(Path(__file__).resolve().parent / 'scout'))
import scout_origin as so
from scout_lib import load

LOG = str(MARKET / 'forecasts/forecasts.jsonl')
OFFLINE = '--offline' in sys.argv


def rows(u, *, offline=False, force=False):
    """[(date, avg, mx)] oldest first, via scout_origin's cache (fetches when stale)."""
    so.history(u, offline=offline or OFFLINE, force=force)
    return rows_cached(Path(so.C) / f'{u}.csv')


def chg(h, n):
    """% change of avg: last full day vs n days before it."""
    target = h[-1][0] - dt.timedelta(days=n)
    a, b = h[-1][1], next((a for d, a, _ in h if d == target), None)
    return 100 * (a / b - 1) if b else None


def stats(h):
    if not h: return None
    full = h
    pk = max(full, key=lambda r: r[1])
    last = full[-1][1]
    tail = full[-4:]
    ups = sum(1 for x, y in zip(tail, tail[1:]) if (y[0] - x[0]).days == 1 and y[1] > x[1])
    phase = so.phase([(d, v) for d, v, _ in full]) if pk[1] else 'нулевой avg в доступных строках'
    return dict(last_date=full[-1][0], last=last, peak=pk[1], peak_date=pk[0], d3=chg(h, 3), d7=chg(h, 7), d14=chg(h, 14),
                ups=ups, days=len(h), phase=phase)


def f(x, pct=False):
    if x is None: return '—'
    return f'{x:+.0f}%' if pct else (f'{x/1000:.1f}k' if x >= 1000 else f'{x:.0f}')


def show(us, days=21, asof=None):
    for u in us:
        h = rows(u, offline=bool(asof))
        if asof: h = [r for r in h if r[0] < dt.date.fromisoformat(asof)]   # blind mode: the world as of that date
        s = stats(h)
        if not s: print(f'{u}: нет данных'); continue
        print(f'\n{u}: дней в RoWatcher {s["days"]}, пик avg {f(s["peak"])} ({s["peak_date"]:%d.%m}), {s["phase"]}; '
              f'изм. avg 3д {f(s["d3"],1)} 7д {f(s["d7"],1)} 14д {f(s["d14"],1)}')
        print('дата  avg  max')
        for d, a, m in h[-days:]: print(f'{d:%d.%m} {f(a):>6} {f(m):>6}')


def risers(lo=300, hi=15000, max_age=90, fetch=120, top=30):
    snapshots = load(os.path.join(so.SCOUT, 'snapshots/roblox'))
    if not snapshots:
        print('нет снимков Roblox')
        return []
    snap = snapshots[-1][1]
    today = so.TODAY; pool = []
    for u, g in snap['games'].items():
        if not (lo / 2 <= g.get('playing', 0) <= hi * 2): continue  # morning snapshot is low; band checked on avg below
        if g.get('created') and (today - dt.date.fromisoformat(g['created'])).days > max_age: continue
        pool.append((g['playing'], u, g))
    pool.sort(reverse=True); out = []
    for _, u, g in pool[:fetch]:
        h = rows(u)
        s = stats(h)
        if (not s or s['d3'] is None or not (lo <= s['last'] <= hi)
                or (today - s['last_date']).days > 2): continue
        if sum(a > 0 for _, a, _ in h) < 5: continue
        like = 100 * g['up'] / max(1, g['up'] + g['down'])
        out.append((s['d3'] + 0.5 * (s['d7'] or 0), u, g, s, like))
    out.sort(key=lambda x: x[0], reverse=True)
    print(f"Снимок {snap.get('taken') or snap['date']}, полоса дневного avg {lo}-{hi}, возраст ≤ {max_age} д, проверено {min(fetch,len(pool))} из {len(pool)}")
    print('счёт | universe | сейчас (снимок) | последний avg (дата) | 3д | 7д | рост дней из 3 | пик avg | лайк | созд. | обн. | название')
    for sc, u, g, s, like in out[:top]:
        print(f"{sc:+5.0f} | {u} | {f(g['playing'])} | {f(s['last'])} ({s['last_date']:%d.%m}) | {f(s['d3'],1)} | {f(s['d7'],1)} | {s['ups']}/3 | "
              f"{f(s['peak'])} {s['peak_date']:%d.%m} | {like:.0f}% | {g.get('created','?')} | {g.get('updated','?')} | {g['name']}")
    return out[:top]


# Weekday factors (avg of the day / Tue-Thu level), measured 2026-12 on the cache; refresh with `growth-table`.
WDAY = {0: 1.10, 1: 1.0, 2: 1.0, 3: 1.0, 4: 1.10, 5: 1.42, 6: 1.42}
CLASSES = ((1.0, '>100%'), (0.5, '50-100%'), (0.25, '25-50%'), (0.10, '10-25%'), (0.03, '3-10%'), (-0.03, '±3%'))


def cls(g):
    return next((n for lo, n in CLASSES if g > lo), '<-3%')


def level(h):
    """{date: weekday-equalised avg} — removes the weekend swing so growth is not counted twice."""
    return {d: a / WDAY[d.weekday()] for d, a, _ in h}


def growth_table(ks=range(1, 15), *, before=None, omit=()):
    """Empirical {(class, k): sorted ratios L(t+k)/L(t)} from every cached game; class = 2-day daily pace at t."""
    import glob; T = {}
    for p in glob.glob(os.path.join(so.C, '*.csv')):
        u = os.path.basename(p)[:-4]
        if u in omit: continue
        L = level([r for r in rows_cached(p) if not before or r[0] < before])
        for t, v in L.items():
            a = L.get(t - dt.timedelta(2))
            if not a or a < 200 or v < 1000 or (t - dt.timedelta(1)) not in L: continue
            c = cls((v / a) ** 0.5 - 1)
            for k in ks:
                e = L.get(t + dt.timedelta(k))
                if e is not None: T.setdefault((c, k), []).append(e / v)
    for v in T.values(): v.sort()
    return T


def rows_cached(p):
    path = Path(p)
    if not path.is_file():
        return []
    result = {}
    with path.open(encoding='utf-8-sig') as file:
        for date, avg, *rest in (r for r in csv.reader(file) if len(r) == 4):
            try:
                day, a, high = dt.date.fromisoformat(date), float(avg), float(rest[1] or avg)
            except ValueError:
                continue
            if day < so.TODAY and math.isfinite(a) and math.isfinite(high) and 0 <= a <= high:
                result[day] = (day, a, high)
    return [result[d] for d in sorted(result)]


def q(v, x): return v[min(len(v) - 1, int(x * len(v)))]


def forecast_range(avg, low, high, lead):
    margin = .35 if lead <= 3 else .45 if lead <= 5 else .50
    return max(0, min(low, int(avg * (1 - margin)))), max(high, math.ceil(avg * (1 + margin)))


def predict(u, dates, T=None, *, before=None):
    """Forecast avg for each date from the last full day: class of the 2-day pace → empirical median and p25–p75."""
    h = rows(u, offline=bool(before))
    if before:
        h = [r for r in h if r[0] < before]
    if sum(a > 0 for _, a, _ in h) < 5: return None, 'мало данных (< 5 ненулевых дней)'
    if ((before or so.TODAY) - h[-1][0]).days > 2: return None, f'последний полный день устарел ({h[-1][0]})'
    if not h[-1][1]: return None, 'дневной avg последнего дня = 0'
    if T is None:
        T = growth_table(before=before)
    L = level(h); t = h[-1][0]
    a = L.get(t - dt.timedelta(2))
    if not a or t - dt.timedelta(1) not in L: return None, 'нет непрерывной истории за три дня'
    c = cls((L[t] / a) ** 0.5 - 1); out = []
    for ds in dates:
        d = dt.date.fromisoformat(ds); k = (d - t).days; v = T.get((c, k), [])
        if len(v) < 8: out.append({'date': ds, 'avg': None, 'low': None, 'high': None, 'n': len(v)}); continue
        f = WDAY[d.weekday()]; r = lambda x: int(round(x, -2)) if x >= 1000 else int(round(x, -1))
        avg, p25, p75 = (r(L[t] * q(v, pct) * f) for pct in (.5, .25, .75))
        low, high = forecast_range(avg, p25, p75, (d - (before or so.TODAY)).days)
        out.append({'date': ds, 'avg': avg, 'low': low, 'high': high, 'p25': p25, 'p75': p75, 'n': len(v)})
    return dict(universe=u, last_date=str(t), last_avg=h[-1][1], base_level=round(L[t]), pace_class=c, targets=out), None


def trend_label(base_level, target):
    """Label from the forecast, not from the current pace: weekday-equalised D+7 vs the last level."""
    x = target['avg'] / WDAY[dt.date.fromisoformat(target['date']).weekday()] / base_level - 1
    return 'взлёт' if x >= .5 else 'рост' if x >= .1 else 'плато' if x > -.1 else 'спад'


def forecast_add(path):
    items = json.loads(Path(path).read_text())
    if not isinstance(items, list) or not items:
        raise ValueError('ожидается непустой JSON-массив')
    for it in items:
        validate_forecast(it)
    log = Path(LOG)
    log.parent.mkdir(parents=True, exist_ok=True)
    with log.with_suffix('.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        prior = log.read_text() if log.exists() else ''
        seen = {(str(j['universe']), j['made']) for j in map(json.loads, prior.splitlines())}
        additions = []
        for it in items:
            key = str(it['universe']), it['made']
            if key in seen:
                print(f"! дубль {it['name']} {it['made']}")
                continue
            seen.add(key)
            additions.append(json.dumps(it, ensure_ascii=False))
        if additions:
            with NamedTemporaryFile(mode='w', encoding='utf-8', dir=log.parent, delete=False) as file:
                if prior:
                    file.write(prior.rstrip('\n') + '\n')
                file.write('\n'.join(additions) + '\n')
            Path(file.name).replace(log)
    print(f'+{len(additions)} прогнозов → {log}')


def validate_forecast(item):
    def number(x):
        return type(x) in (float, int) and math.isfinite(x) and x >= 0
    required = {'universe', 'name', 'made', 'targets', 'trend', 'why'}
    if not isinstance(item, dict) or not required <= item.keys():
        raise ValueError('неполная запись прогноза')
    if not str(item['universe']).isascii() or not str(item['universe']).isdecimal():
        raise ValueError('universeId должен быть числом')
    base = item.get('base_level', item.get('base_avg'))
    if not number(base) or not base:
        raise ValueError('нужен положительный базовый CCU')
    made = dt.date.fromisoformat(item['made'])
    if not isinstance(item['targets'], list) or not item['targets']:
        raise ValueError('прогноз без целей')
    seen = set()
    for target in item['targets']:
        date = dt.date.fromisoformat(target['date'])
        low, avg, high = (target[k] for k in ('low', 'avg', 'high'))
        if (date <= made or date in seen or not all(number(x) for x in (low, avg, high))
                or not low <= avg <= high):
            raise ValueError('некорректная дата или границы прогноза')
        seen.add(date)


def forecast_check(log=LOG):
    if not os.path.exists(log): print('журнала нет'); return
    today = so.TODAY; n = hit = dirok = 0; errs = []
    print('сделан | игра | цель | прогноз avg [диапазон] | факт avg | ошибка | в диапазоне | направление')
    for l in open(log):
        it = json.loads(l); cp = os.path.join(so.C, f"{it['universe']}.csv")
        due = [dt.date.fromisoformat(t['date']) for t in it['targets'] if dt.date.fromisoformat(t['date']) < today]
        h = {d: a for d, a, _ in rows_cached(cp)}
        if due and any(d not in h for d in due):
            h = {d: a for d, a, _ in rows(it['universe'], force=True)}
        for t in it['targets']:
            d = dt.date.fromisoformat(t['date'])
            if d >= today: print(f"{it['made']} | {it['name']} | {t['date']} | {f(t['avg'])} | ждём"); continue
            a = h.get(d)
            if a is None: print(f"{it['made']} | {it['name']} | {t['date']} | {f(t['avg'])} | нет данных"); continue
            e = 100 * (t['avg'] - a) / a if a else None; inr = t['low'] <= a <= t['high']
            f0 = WDAY[d.weekday()]; base = it.get('base_level') or it['base_avg']
            dpred = t['avg'] / f0 >= base; dact = a / f0 >= base   # both weekday-equalised vs the level at forecast time
            n += 1; hit += inr; dirok += dpred == dact
            if e is not None:
                errs.append(abs(e))
            print(f"{it['made']} | {it['name']} | {t['date']} | {f(t['avg'])} [{f(t['low'])}–{f(t['high'])}] | {f(a)} | {f(e, True)} | "
                  f"{'да' if inr else 'нет'} | {'верно' if dpred == dact else 'мимо'}")
    if n:
        error = f'{st.median(errs):.0f}%' if errs else '—'
        print(f'\nИтого {n} целей: в диапазоне {hit}/{n}, направление {dirok}/{n}, медиана |ошибки| {error}')


if __name__ == '__main__':
    a = sys.argv[1:]
    opt = lambda k, d: type(d)(a[a.index(k) + 1]) if k in a else d
    if not a: print(__doc__); sys.exit(0)
    if a[0] == 'show': show(a[1].split(','), opt('--days', 21), opt('--asof', ''))
    elif a[0] == 'risers': risers(opt('--min', 300), opt('--max', 15000), opt('--max-age', 90), opt('--fetch', 200), opt('--top', 60))
    elif a[0] == 'predict':
        cut = opt('--asof', '')
        before = dt.date.fromisoformat(cut) if cut else None
        T = growth_table(before=before)
        for u in a[1].split(','):
            r, err = predict(u, a[2].split(','), T, before=before)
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
