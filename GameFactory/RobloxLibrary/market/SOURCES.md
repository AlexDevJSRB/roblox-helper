# Источники исследования: доступность

Обновлять: `python3 ~/.claude/skills/roblox-analyst/scripts/source_probe.py --out <scratch>/probe.md` раз в месяц или при ошибке сбора. «js-shell» = страница рисуется скриптом: нужен встроенный браузер или API.

## Что реально работает (2026-12-07)

| Задача | Рабочий путь | Как | Ограничения |
|---|---|---|---|
| Чарты Roblox (trending, up-and-coming, жанры) | `apis.roblox.com/explore-api` | `scout_roblox.py snapshot` каждый день в 09–10 (launchd) | ~690 игр в снимке; только то, что в сортировках |
| Карточка игры (CCU сейчас, визиты, лайки, даты) | `games.roblox.com/v1/games?universeIds=` | JSON без входа | без истории |
| **История CCU** (дневные avg/min/max до ~400 дней) | RoWatcher `rowatcher.com/api/v1/games/<universeId>/history.csv?days=N` | `ccu_history.py` (кэш), CC BY 4.0 | 500 запросов/день; игра видна с `firstSeen` |
| Список 8 163 игр с текущим онлайном | Rolimons `api.rolimons.com/games/v1/gamelist` | JSON без входа | только текущий онлайн |
| DevForum | `devforum.roblox.com/latest.json`, `/search.json?q=` | JSON | — |
| Документация Roblox (discovery, ads, analytics) | `create.roblox.com/docs/...` | HTML | — |
| Steam чарты, вишлисты, Next Fest | `store.steampowered.com` + `api/appdetails` | `scout_steam.py` | — |
| Мобильные | Google Play, App Store страницы | HTML / web search | топы AppBrain → 429, Apple RSS → 502 (на дату пробы) |
| Веб-порталы | CrazyGames, Playgama, Poki, itch.io | HTML / `scout_compete.py` | GameDistribution js-shell |
| YouTube | `yt-dlp` (метаданные, автосубтитры) | `scout_youtube.py` | без ключа API; Data API v3 — только с ключом Alex |
| Тренды | Google Trends, Exploding Topics, KnowYourMeme, TikTok Creative Center | встроенный браузер / web search | Creative Center частично без входа |
| Индустрия | GameDiscoverCo, HowToMarketAGame, PocketGamer.biz, GameDeveloper | HTML / web search | части GameDiscoverCo — платная рассылка |

## Не работает без браузера или денег

| Источник | Результат пробы | Что делать |
|---|---|---|
| roblox.com/charts, /discover | js-shell | тот же explore-api (уже в сборе) |
| ads.roblox.com | js-shell, кабинет | только данные кабинета Alex |
| RoMonitor Stats | js-shell, API не открыт | встроенный браузер для отдельной игры; основной — RoWatcher |
| rbxtrack.net | 502 | не использовать (лежит) |
| rtrack.live | 429 Vercel checkpoint | браузер вручную |
| SteamDB (все страницы) | 403 Cloudflare | Steam Store API; SteamDB — только встроенным браузером, по одной странице |
| Gamalytic, VG Insights | js-shell; оценки продаж — платно | бесплатные карточки игр через браузер |
| AppMagic, Sensor Tower, GameRefinery | платные данные | только открытые статьи и бесплатные топы; подписка — по «да» Alex |
| AppBrain | 429 anti-bot | web search, повтор позже |
| Reddit JSON | 403 | web search `site:reddit.com`, браузер |
| vidIQ, Social Blade | маркетинговая страница; данные за входом/лимитом | Social Blade — браузер для одного канала |

## Сырой лог пробы
Проба 2026-12-07 (urllib, без входа, обычный UA)

| группа | url | http | байт | title | вердикт |
|---|---|---|---|---|---|
| roblox | https://www.roblox.com/charts | 200 | 71195 | Top Roblox Games | js-shell (browser needed) |
| roblox | https://www.roblox.com/discover | 200 | 71195 | Top Roblox Games | js-shell (browser needed) |
| roblox | https://create.roblox.com/docs/ | 200 | 399772 | Learn / Documentation - Roblox Creator Hub | ok |
| roblox | https://create.roblox.com/docs/discovery | 200 | 399879 | Discovery / Documentation - Roblox Creator Hub | ok |
| roblox | https://devforum.roblox.com/latest.json | 200 | 76758 |  | ok (json) |
| roblox | https://ads.roblox.com/ | 200 | 0 |  | js-shell (browser needed) |
| roblox | https://www.rolimons.com/games | 200 | 398340 | Roblox Games - Rolimon's | ok |
| roblox | https://romonitorstats.com/ | 200 | 12388 | RoMonitor Stats | js-shell (browser needed) |
| roblox | https://rbxtrack.net/ | 502 | 16 |  | http 502 |
| roblox | https://rtrack.live/ | 429 | 16036 | Vercel Security Checkpoint | http 429 |
| roblox | https://rowatcher.com/ | 200 | 7568 | RoWatcher — Roblox Player Count Tracker &amp; Game Analytics | ok |
| roblox-api | https://apis.roblox.com/explore-api/v1/get-sorts?sessionId=probe | 200 | 160044 |  | ok (json) |
| roblox-api | https://games.roblox.com/v1/games?universeIds=10776692342 | 200 | 1172 |  | ok (json) |
| steam | https://steamdb.info/ | 403 | 10092 | SteamDB | http 403 |
| steam | https://steamdb.info/charts/ | 403 | 10125 | SteamDB | http 403 |
| steam | https://steamdb.info/upcoming/ | 403 | 10133 | SteamDB | http 403 |
| steam | https://steamdb.info/stats/mostwished/ | 403 | 10167 | SteamDB | http 403 |
| steam | https://store.steampowered.com/charts/ | 200 | 399863 | Steam Charts | ok |
| steam | https://store.steampowered.com/search/?filter=popularwishlist | 200 | 399910 | Steam Search | ok |
| steam | https://store.steampowered.com/sale/nextfest | 200 | 87026 | Steam Next Fest: June 2027 Edition - Coming Soon | ok |
| steam | https://gamalytic.com/ | 200 | 125870 | Gamalytic | js-shell (browser needed) |
| steam | https://vginsights.com/ | 200 | 8055 | Video Game Insights – Games industry data and analysis | js-shell (browser needed) |
| steam | https://gamediscover.co/ | 200 | 75511 | GameDiscoverCo | ok |
| steam | https://howtomarketagame.com/ | 200 | 82024 | How To Market A Game &#8211; Feel Confident marketing your g | ok |
| mobile | https://play.google.com/store/games | 200 | 399999 |  | ok |
| mobile | https://apps.apple.com/ | 200 | 399734 | ‎Today for iPhone - App Store | ok |
| mobile | https://appmagic.rocks/ | 200 | 68863 | AppMagic | js-shell (browser needed) |
| mobile | https://www.appbrain.com/stats/google-play-rankings | 429 | 7673 | AppBrain | blocked (anti-bot) |
| mobile | https://sensortower.com/ | 200 | 262165 | Digital Intelligence &amp; App Data Analysis by Sensor Tower | ok |
| mobile | https://www.gamerefinery.com/ | 200 | 56989 | GameRefinery - We know mobile games | ok |
| mobile | https://www.pocketgamer.biz/ | 200 | 223557 | Mobile games industry news, discussion, analysis, opinion, e | ok |
| mobile | https://rss.applemarketingtools.com/api/v2/us/apps/top-free/25/apps.json | 502 | 552 | 502 Bad Gateway | http 502 |
| web | https://www.crazygames.com/ | 200 | 309150 | Free Online Games on CrazyGames / Play Now! | ok |
| web | https://playgama.com/ | 200 | 399911 | Free Online Games — Play now on Playgama | ok |
| web | https://poki.com/ | 200 | 399726 | Free Online Games at Poki - Play Now! | ok |
| web | https://gamedistribution.com/ | 200 | 3485 |  | js-shell (browser needed) |
| web | https://itch.io/games | 200 | 94284 | Top games - itch.io | ok |
| trends | https://www.youtube.com/ | 200 | 400000 | YouTube | ok |
| trends | https://developers.google.com/youtube/v3 | 200 | 133941 | YouTube Data API &nbsp;/&nbsp; Google for Developers | ok |
| trends | https://trends.google.com/ | 200 | 400000 |  | ok |
| trends | https://ads.tiktok.com/business/creativecenter/ | 200 | 91013 | TikTok One Creative Suite | ok |
| trends | https://explodingtopics.com/ | 200 | 399971 | Exploding Topics - Discover the hottest new trends. | ok |
| trends | https://knowyourmeme.com/ | 200 | 204067 | Internet Meme Database / Know Your Meme | ok |
| trends | https://socialblade.com/ | 200 | 50605 | YouTube, Instagram, Twitch, TikTok, and more Statistics - So | ok |
| trends | https://vidiq.com/ | 200 | 163622 | vidIQ: Get More Subscribers &amp; Views on YouTube / YouTube | ok |
| trends | https://www.reddit.com/r/roblox/top.json?t=week&limit=5 | 403 | 20000 |  | http 403 |
| trends | https://www.reddit.com/r/robloxgamedev/top.json?t=week&limit=5 | 403 | 20000 |  | http 403 |
| trends | https://www.reddit.com/r/gamedev/top.json?t=week&limit=5 | 403 | 20000 |  | http 403 |
| trends | https://www.gamedeveloper.com/ | 200 | 399876 | Game Industry News, Deep Dives, and Interviews / Game Develo | ok |

## Проверка при переносе 08.12.2026

| Источник | Наблюдение |
|---|---|
| Roblox Games, Votes и Game Passes | В пакетном срезе получены 65 карточек, включая 60 отобранных игр и 5 прогнозов. Пассы получены через актуальный публичный маршрут с passView=Full. Снимок включает первые 15 предложений. [Срез](evidence/2026-12-08.json) · [объявление Roblox](https://devforum.roblox.com/t/official-list-of-deprecated-web-endpoints/62889/103) |
| Roblox Thumbnails | Для 65 игр сохранено 125 различных в пределах каждой игры файлов, в том числе как минимум одна обложка для всех 60. |
| RoWatcher | В выборке 57 игр с рядами. Параметр days=120 задаёт окно выгрузки, а объём истории зависит от покрытия и тарифного ограничения. Сервер возвращает CC BY 4.0 и лимит на минуту. Исторические числа указываются как дневной avg и max. [Описание API и покрытия](https://rowatcher.com/guides/roblox-game-trackers-compared) |
| YouTube | Для части субтитров получен 429. Официальные видео, уже записанные локальные кадры, существующие VTT и расшифровка законно доступного аудио обеспечили выборочное покрытие. |
| Roblox Creator Hub | Доступны спецификации сигналов Home, Ads Manager и персонализации обложек. Метрики конкретного проекта берутся из экспорта владельца. [Home и discovery](https://create.roblox.com/docs/discovery) · [Ads Manager](https://create.roblox.com/docs/production/promotion/ads-manager) |
