"""Проверяет прогноз дневного avg CCU на отложенных играх и датах."""
import argparse
import datetime as dt
from statistics import median

import ccu
from paths import HISTORY


def weekday_factors(training, cutoff):
    by_day = {i: [] for i in range(7)}
    for rows in training:
        baseline = [a for d, a, _ in rows if d < cutoff and d.weekday() in (1, 2, 3) and a >= 300]
        if len(baseline) < 8:
            continue
        level = median(baseline)
        for day, avg, _ in rows:
            if day < cutoff and avg > 0:
                by_day[day.weekday()].append(avg / level)
    return {i: median(ratios) if len(ratios) >= 10 else 1.0 for i, ratios in by_day.items()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cutoff", type=dt.date.fromisoformat, help="первая закрытая для обучения дата")
    args = parser.parse_args()
    horizon = (3, 7)
    files = [p for p in HISTORY.glob("*.csv") if p.stem.isdecimal()]
    holdout = {p.stem for p in files if int(p.stem) % 5 == 0}
    cutoff = args.cutoff
    training = [ccu.rows_cached(p) for p in files if p.stem not in holdout]
    ccu.WDAY = weekday_factors(training, cutoff)
    table = ccu.growth_table(tuple(h + 1 for h in horizon), before=cutoff, omit=holdout)
    results = {k: [] for k in horizon}
    needed = cutoff - dt.timedelta(days=1)
    dates = [(cutoff + dt.timedelta(days=h)).isoformat() for h in horizon]
    for universe in sorted(holdout):
        rows = ccu.rows_cached(HISTORY / f"{universe}.csv")
        actual = {d: a for d, a, _ in rows}
        if not 300 <= actual.get(needed, 0) <= 15_000:
            continue
        prediction, error = ccu.predict(universe, dates, table, before=cutoff)
        if error or prediction["last_date"] != str(needed):
            continue
        if prediction["pace_class"] in ("±3%", "<-3%"):
            continue
        for k, target in zip(horizon, prediction["targets"]):
            day = dt.date.fromisoformat(target["date"])
            observed = actual.get(day)
            if observed is None or target["avg"] is None:
                continue
            baseline = prediction["base_level"] * ccu.WDAY[day.weekday()]
            results[k].append((observed, target["avg"], target["low"], target["high"],
                               baseline, target["p25"], target["p75"]))
    print(f"Граница обучения {cutoff} UTC, последний доступный модели день {needed}.")
    print(f"Кэш: {len(files)} universeId, отложено {len(holdout)}. Множители недели рассчитаны по обучающей части.")
    print()
    print("| Горизонт | Целей | В p25–p75 | В рабочем диапазоне | Медиана ошибки модели | Базовый уровень без роста |")
    print("|---|---:|---:|---:|---:|---:|")
    for k, values in results.items():
        count = len(values)
        hit = sum(lo <= a <= hi for a, _, lo, hi, _, _, _ in values)
        hit_inner = sum(lo <= a <= hi for a, _, _, _, _, lo, hi in values)
        ape = [(abs(p - a) / a, abs(b - a) / a) for a, p, _, _, b, _, _ in values if a]
        if not ape:
            print(f"| D+{k} | {count} | — | — | — | — |")
        else:
            print(f"| D+{k} | {count} | {hit_inner}/{count} | {hit}/{count} | {median(x[0] for x in ape):.0%} | {median(x[1] for x in ape):.0%} |")
    print()
    print("Выборка построена из игр, попавших в локальный кэш. Трекер не измеряет весь рынок, а p25–p75 не является гарантией.")


if __name__ == "__main__":
    main()
