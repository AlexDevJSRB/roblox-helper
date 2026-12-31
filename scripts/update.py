"""Обновляет отдельную базу и проверяет прогнозы по полным дням UTC."""
import argparse
from contextlib import redirect_stdout
import datetime as dt
from pathlib import Path
import io
import json
import sys
from zoneinfo import ZoneInfo

import ccu
from collect_games import write
from paths import MARKET, SCOUT, SNAPSHOTS

SOURCE = Path.home() / "Downloads/WebAIGames/Rules/GameFactory"
SNAPSHOT_FOLDERS = ("roblox", "steam", "steam-new", "youtube", "templates")


def ingest(source):
    origin = source / "DesignLibrary" / "scout"
    if not origin.is_dir():
        raise ValueError(f"Папка общего сборщика недоступна: {origin}")
    created = 0
    for category in SNAPSHOT_FOLDERS:
        for item in (origin / "snapshots" / category).glob("*.json"):
            target = SNAPSHOTS / category / item.name
            if item.is_symlink() or target.exists():
                continue
            try:
                raw = item.read_bytes()
                json.loads(raw)
            except (ValueError, OSError):
                print(f"Пропущен повреждённый снимок {category}/{item.name}")
                continue
            write(target, raw)
            created += 1
    for item in (origin / "daily").glob("20??-??-??.md"):
        target = SCOUT / "daily" / item.name
        if not item.is_symlink() and not target.exists():
            write(target, item.read_bytes())
            created += 1
    for item in (origin / "snapshots" / "rowatcher").glob("*.csv"):
        if item.is_symlink() or not item.stem.isdecimal():
            continue
        target = SNAPSHOTS / "rowatcher" / item.name
        if target.exists() and target.stat().st_mtime >= item.stat().st_mtime:
            continue
        history = ccu.rows_cached(item)
        local = ccu.rows_cached(target)
        if history and (not local or (history[-1][0] >= local[-1][0] and history[0][0] <= local[0][0])):
            write(target, item.read_bytes())
            created += 1
    return created


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--from-factory", type=Path, default=SOURCE)
    parser.add_argument("--no-import", action="store_true")
    parser.add_argument("--offline", action="store_true", help="проверять журнал только по имеющимся CSV")
    parser.add_argument("--collect-roblox", action="store_true", help="обновить Roblox и при отсутствии нового снимка собрать чарты")
    args = parser.parse_args()
    now = dt.datetime.now(ZoneInfo("Europe/Vilnius"))
    day = now.date().isoformat()
    imported = 0
    limitations = []
    if not args.no_import:
        try:
            imported = ingest(args.from_factory)
        except ValueError as error:
            limitations.append(str(error))
    roblox_snapshots = SNAPSHOTS / "roblox"
    if args.collect_roblox and not args.offline and not any(roblox_snapshots.glob(f"{day}T*.json")):
        import scout_roblox
        try:
            scout_roblox.snapshot(str(roblox_snapshots))
        except (RuntimeError, OSError, KeyError) as error:
            limitations.append(f"Свежий срез чартов Roblox недоступен ({error}).")
    for limitation in limitations:
        print(limitation, file=sys.stderr)
    result = io.StringIO()
    ccu.OFFLINE = args.offline
    with redirect_stdout(result):
        ccu.forecast_check()
    report = result.getvalue()
    write(MARKET / "forecasts" / "CHECK.md", (f"# Проверка прогнозов {day}\n\n" + report).encode())
    result = io.StringIO()
    ccu.OFFLINE = True
    with redirect_stdout(result):
        ccu.risers(fetch=180, top=50)
    trend = result.getvalue()
    if limitations:
        trend = "\n".join(limitations) + "\n\n" + trend
    write(MARKET / "trends" / f"risers-{day}-codex.txt", trend.encode())
    print(f"Импортировано файлов: {imported}. Обновлены журнал и список растущих игр за {day}.")
    print(next((line for line in reversed(report.splitlines()) if line.startswith("Итого")), "Нет завершившихся целей с данными."))


if __name__ == "__main__":
    main()
