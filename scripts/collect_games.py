"""Сохраняет срез публичных данных Roblox и дневные ряды RoWatcher по списку universeId."""
import argparse
import csv
import datetime as dt
import io
import json
from pathlib import Path
import re
import sys
from tempfile import NamedTemporaryFile
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen

from paths import HISTORY, MARKET

ROBLOX = "https://games.roblox.com/v1/games"
PASSES = "https://apis.roblox.com/game-passes/v1/universes/{}/game-passes?passView=Full&pageSize=15"
ROWATCHER = "https://rowatcher.com/api/v1/games/{}/history.csv?days=120"
THUMBS = ("https://thumbnails.roblox.com/v1/games/multiget/thumbnails?universeIds={}"
          "&countPerUniverse=2&defaults=true&size=384x216&format=Jpeg&isCircular=false")


def now():
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")


def request(url):
    try:
        with urlopen(Request(url, headers={"Accept-Language": "en-US", "User-Agent": "Mozilla/5.0"}), timeout=12) as response:
            return response.read(), None
    except (HTTPError, URLError, TimeoutError) as error:
        return None, str(error)


def get_json(url):
    data, error = request(url)
    if error:
        return {}, error
    try:
        return json.loads(data), None
    except ValueError:
        return {}, "ответ не является JSON"


def write(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=path.parent, delete=False) as file:
        file.write(content)
    Path(file.name).replace(path)


def save(path, payload):
    write(path, (json.dumps(payload, ensure_ascii=False, indent=2) + "\n").encode())


def selection(path):
    rows = []
    for line in path.read_text().splitlines():
        match = re.match(r"^\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(.*?)\s*\|\s*([^|]+?)\s*\|$", line)
        if match:
            idx, universe, title, category = match.groups()
            rows.append(dict(index=int(idx), universe=universe, title=title, category=category))
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--selection", type=Path)
    parser.add_argument("--ids", help="universeId через запятую")
    parser.add_argument("--extra", default="", help="дополнительные universeId через запятую")
    parser.add_argument("--passes", action="store_true")
    parser.add_argument("--history", action="store_true")
    parser.add_argument("--thumbnails", action="store_true")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if not args.selection and not args.ids:
        parser.error("укажи --selection или --ids")
    pick = selection(args.selection) if args.selection else []
    ids = list(dict.fromkeys([r["universe"] for r in pick]
                            + [u.strip() for u in ",".join((args.ids or "", args.extra)).split(",") if u.strip()]))
    if not ids or not all(u.isascii() and u.isdecimal() for u in ids):
        parser.error("нужен непустой список числовых universeId")
    payload = dict(timestamp=now(), selection=pick, games={}, errors=[])
    games = payload["games"]
    for universe in ids:
        games[universe] = {}
    for start in range(0, len(ids), 35):
        joined = ",".join(ids[start:start + 35])
        for key, endpoint in (("meta", ROBLOX), ("votes", ROBLOX + "/votes")):
            url = f"{endpoint}?universeIds={joined}"
            result, error = get_json(url)
            if error:
                payload["errors"].append([url, error])
            for row in result.get("data", []):
                if str(row.get("id")) in games:
                    games[str(row["id"])][key] = row
        if args.thumbnails:
            url = THUMBS.format(joined)
            result, error = get_json(url)
            if error:
                payload["errors"].append([url, error])
            for row in result.get("data", []):
                if str(row.get("universeId")) in games:
                    games[str(row["universeId"])]["thumbnail_rows"] = row.get("thumbnails", [])
    save(args.out, payload)
    print(f"Roblox: метаданные {sum('meta' in r for r in games.values())}/{len(ids)}", flush=True)
    if args.passes:
        for number, (universe, game) in enumerate(games.items()):
            if "meta" not in game:
                continue
            result, error = get_json(PASSES.format(universe))
            game["passes"] = {"items": result.get("gamePasses", []), "has_more": bool(result.get("nextPageToken")),
                              "error": error}
            if error and "429" in error:
                print("Пассы: 429, оставшиеся запросы пропущены", file=sys.stderr)
                break
            if number % 10 == 9:
                save(args.out, payload)
        save(args.out, payload)
        print(f"Ответы API пассов: {sum('passes' in r and not r['passes']['error'] for r in games.values())}", flush=True)
    if args.history:
        for universe, game in games.items():
            data, error = request(ROWATCHER.format(universe))
            if data is not None:
                header = next(csv.reader(io.StringIO(data.decode("utf-8-sig"))), [])
                if header != ["date", "playing_avg", "playing_min", "playing_max"]:
                    error = "неизвестный формат истории"
                else:
                    write(HISTORY / f"{universe}.csv", data)
            game["history_retrieval"] = {"at": now(), "error": error}
            if error and "429" in error:
                print("RoWatcher: 429, остальные ряды оставлены из кэша", file=sys.stderr)
                break
            time.sleep(1.05)
        save(args.out, payload)
        print("История RoWatcher сохранена", flush=True)
    if args.thumbnails:
        media = MARKET / "evidence" / "thumbnails" / payload["timestamp"][:10]
        for universe, game in games.items():
            for index, row in enumerate(game.get("thumbnail_rows", []), 1):
                url = row.get("imageUrl") or ""
                parsed = urlparse(url)
                if parsed.scheme != "https" or not (parsed.hostname or "").endswith(".rbxcdn.com"):
                    continue
                if any(row.get("imageUrl") == old.get("imageUrl")
                       for old in game["thumbnail_rows"][:index - 1]):
                    continue
                data, error = request(url)
                if data and data.startswith(b"\xff\xd8\xff"):
                    path = media / f"{universe}-{index}.jpg"
                    write(path, data)
                    row["file"] = str(path.relative_to(MARKET))
        save(args.out, payload)
        print(f"Обложки: {sum(bool(r.get('file')) for g in games.values() for r in g.get('thumbnail_rows', []))}", flush=True)


if __name__ == "__main__":
    main()
