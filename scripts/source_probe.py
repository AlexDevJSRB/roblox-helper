#!/usr/bin/env python3
"""Probe research sources: is each one reachable without login, blocked, or paywalled.
  python3 source_probe.py [--out FILE.md]
Writes a markdown table: url | http | bytes | title | verdict. Verdict is a first guess
(ok / js-shell / blocked / login / error); open the page in a browser before trusting «js-shell».
"""
import re, sys, json, ssl, urllib.request, concurrent.futures as cf, datetime

URLS = """
roblox|https://www.roblox.com/charts
roblox|https://www.roblox.com/discover
roblox|https://create.roblox.com/docs/
roblox|https://create.roblox.com/docs/discovery
roblox|https://devforum.roblox.com/latest.json
roblox|https://ads.roblox.com/
roblox|https://www.rolimons.com/games
roblox|https://romonitorstats.com/
roblox|https://rbxtrack.net/
roblox|https://rtrack.live/
roblox|https://rowatcher.com/
roblox|https://rowatcher.com/data-sources
roblox|https://roterminal.co/rising
roblox|https://roterminal.co/trends
roblox|https://roterminal.co/genres
roblox|https://www.rotrends.com/
roblox|https://rebloxed.com/discover
roblox|https://rebloxed.com/discover/charts
roblox|https://creatorexchange.io/faq
roblox|https://qptr.io/
roblox|https://create.roblox.com/docs/production/promotion/ads-manager
roblox|https://create.roblox.com/docs/production/promotion/share-links
roblox-api|https://apis.roblox.com/explore-api/v1/get-sorts?sessionId=probe
roblox-api|https://games.roblox.com/v1/games?universeIds=10776692342
steam|https://steamdb.info/
steam|https://steamdb.info/charts/
steam|https://steamdb.info/upcoming/
steam|https://steamdb.info/stats/mostwished/
steam|https://store.steampowered.com/charts/
steam|https://store.steampowered.com/search/?filter=popularwishlist
steam|https://store.steampowered.com/sale/nextfest
steam|https://gamalytic.com/
steam|https://vginsights.com/
steam|https://gamediscover.co/
steam|https://howtomarketagame.com/
mobile|https://play.google.com/store/games
mobile|https://apps.apple.com/
mobile|https://appmagic.rocks/
mobile|https://www.appbrain.com/stats/google-play-rankings
mobile|https://sensortower.com/
mobile|https://www.gamerefinery.com/
mobile|https://www.pocketgamer.biz/
mobile|https://rss.applemarketingtools.com/api/v2/us/apps/top-free/25/apps.json
web|https://www.crazygames.com/
web|https://playgama.com/
web|https://poki.com/
web|https://gamedistribution.com/
web|https://itch.io/games
trends|https://www.youtube.com/
trends|https://developers.google.com/youtube/v3
trends|https://trends.google.com/
trends|https://ads.tiktok.com/business/creativecenter/
trends|https://explodingtopics.com/
trends|https://knowyourmeme.com/
trends|https://socialblade.com/
trends|https://vidiq.com/
trends|https://www.reddit.com/r/roblox/top.json?t=week&limit=5
trends|https://www.reddit.com/r/robloxgamedev/top.json?t=week&limit=5
trends|https://www.reddit.com/r/gamedev/top.json?t=week&limit=5
trends|https://www.gamedeveloper.com/
"""
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"
CTX = ssl.create_default_context()

def probe(line):
    grp, url = line.split("|", 1)
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "en"})
    try:
        with urllib.request.urlopen(req, timeout=20, context=CTX) as r:
            body = r.read(400000).decode("utf-8", "replace"); code = r.status
    except urllib.error.HTTPError as e:
        body = e.read(20000).decode("utf-8", "replace") if e.fp else ""; code = e.code
    except Exception as e:
        return grp, url, "-", 0, "", "error: " + type(e).__name__
    m = re.search(r"<title[^>]*>(.*?)</title>", body, re.S | re.I)
    title = re.sub(r"\s+", " ", m.group(1)).strip()[:60] if m else ""
    low = body.lower()
    text = re.sub(r"<script.*?</script>|<style.*?</style>|<[^>]+>", " ", body, flags=re.S)
    words = len(text.split())
    if code in (403, 429, 503) and ("cloudflare" in low or "just a moment" in low or "captcha" in low):
        v = "blocked (anti-bot)"
    elif code >= 400:
        v = f"http {code}"
    elif body.lstrip().startswith(("{", "[")):
        v = "ok (json)"
    elif "sign in" in low[:5000] and words < 300:
        v = "login?"
    elif words < 150:
        v = "js-shell (browser needed)"
    else:
        v = "ok"
    return grp, url, code, len(body), title.replace("|", "/"), v

def main():
    out = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else None
    lines = [l.strip() for l in URLS.strip().splitlines() if l.strip()]
    with cf.ThreadPoolExecutor(8) as ex:
        rows = list(ex.map(probe, lines))
    md = [f"Проба {datetime.date.today()} (urllib, без входа, обычный UA)", "",
          "| группа | url | http | байт | title | вердикт |", "|---|---|---|---|---|---|"]
    md += [f"| {g} | {u} | {c} | {n} | {t} | {v} |" for g, u, c, n, t, v in rows]
    s = "\n".join(md)
    if out: open(out, "w").write(s + "\n")
    print(s)

if __name__ == "__main__":
    main()
