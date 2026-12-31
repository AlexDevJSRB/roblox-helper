"""Проверяет свежие публикации зарегистрированных YouTube-каналов по Atom."""
import argparse
from datetime import date, datetime, timedelta, timezone
import json
import re
from xml.etree import ElementTree
from zoneinfo import ZoneInfo

from collect_games import request, save
from paths import LIBRARY

CREATORS = LIBRARY / "creators"
VILNIUS = ZoneInfo("Europe/Vilnius")
NAMESPACES = {"a": "http://www.w3.org/2005/Atom", "yt": "http://www.youtube.com/xml/schemas/2015"}
FEED_URL = "https://www.youtube.com/feeds/videos.xml?channel_id={}"
CHANNEL_ID = re.compile(r"UC[0-9A-Za-z_-]{22}")
VIDEO_ID = re.compile(r"[0-9A-Za-z_-]{11}")


def feed_videos(data, channel_id):
    root = ElementTree.fromstring(data)
    if root.tag != f"{{{NAMESPACES['a']}}}feed":
        raise ValueError("YouTube вернул ответ вне Atom")
    owner = root.findtext("yt:channelId", namespaces=NAMESPACES)
    # Atom omits the UC prefix in the feed header but includes it in entries.
    if owner not in (channel_id, channel_id[2:]):
        raise ValueError("идентификатор в ленте отличается от запрошенного")

    videos = {}
    for entry in root.findall("a:entry", NAMESPACES):
        creator = entry.findtext("yt:channelId", namespaces=NAMESPACES)
        video_id = entry.findtext("yt:videoId", default="", namespaces=NAMESPACES)
        if creator != channel_id or not VIDEO_ID.fullmatch(video_id):
            continue
        published = entry.findtext("a:published", default="", namespaces=NAMESPACES)
        timestamp = datetime.fromisoformat(published.replace("Z", "+00:00"))
        if timestamp.tzinfo is None:
            raise ValueError("время публикации без часового пояса")
        title = entry.findtext("a:title", default="", namespaces=NAMESPACES)
        videos[video_id] = {
            "id": video_id,
            "title": " ".join(title.split()),
            "published": timestamp.astimezone(VILNIUS).isoformat(),
            "url": f"https://www.youtube.com/watch?v={video_id}",
        }
    return sorted(videos.values(), key=lambda video: video["published"], reverse=True)


def existing_transcripts():
    paths = (LIBRARY / "transcripts").rglob("*.txt")
    ids = {path.stem for path in paths if path.stat().st_size and VIDEO_ID.fullmatch(path.stem)}
    for path in (CREATORS / "evidence").rglob("*.vtt"):
        video_id = path.name.split(".", 1)[0]
        if path.stat().st_size and VIDEO_ID.fullmatch(video_id):
            ids.add(video_id)
    return ids


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--since", type=date.fromisoformat, help="начало окна включительно, по Вильнюсу")
    args = parser.parse_args()
    now = datetime.now(VILNIUS)
    since = args.since or now.date() - timedelta(days=2)
    if since > now.date():
        parser.error("--since позже текущей даты")

    registry = json.loads((CREATORS / "channels.json").read_text(encoding="utf-8"))
    if not registry or len(set(registry.values())) != len(registry):
        parser.error("пустой реестр или повторяющиеся channelId")
    transcripts = existing_transcripts()
    channels = []
    for name, channel_id in registry.items():
        if not CHANNEL_ID.fullmatch(channel_id):
            parser.error(f"неверный channelId для {name}")
        source = FEED_URL.format(channel_id)
        data, error = request(source)
        videos = []
        if not error:
            try:
                videos = feed_videos(data, channel_id)
            except (ElementTree.ParseError, ValueError) as problem:
                error = str(problem)
        for video in videos:
            video["transcript_in_cache"] = video["id"] in transcripts
        channels.append({"name": name, "id": channel_id, "feed": source, "error": error, "videos": videos})

    stamp = now.astimezone(timezone.utc).strftime("%Y-%m-%dT%H%M%S.%fZ")
    target = CREATORS / "evidence" / f"{stamp}-rss.json"
    save(target, {"checked_at": now.isoformat(timespec="seconds"), "since": str(since), "channels": channels})
    print(target)
    checked = sum(channel["error"] is None for channel in channels)
    print(f"Ленты: {checked}/{len(channels)}. Публикации с {since} по Вильнюсу:")
    for channel in channels:
        if channel["error"]:
            print(f"- {channel['name']}: {channel['error']}")
        for video in channel["videos"]:
            published = datetime.fromisoformat(video["published"])
            if since <= published.date() and published <= now:
                cached = "есть расшифровка" if video["transcript_in_cache"] else "нужна проверка"
                print(f"- {video['published']} | {channel['name']} | {video['title']} | {cached} | {video['url']}")
    return 0 if checked else 1


if __name__ == "__main__":
    raise SystemExit(main())
