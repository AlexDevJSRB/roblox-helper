# Где искать и что считать сигналом

`market.py` = `~/.claude/skills/web-google-analyst/scripts/market.py`, скаут = `~/.claude/skills/game-idea-scout/scripts/`. Запуск напрямую через `/usr/local/bin/python3` (сеть, слот `resource-run` не нужен). Длинный вывод сохраняй в файл в scratchpad и читай только сводку.

## Со скриптом
| Площадка | Команда | Сигнал | Оговорки |
|---|---|---|---|
| Google Play | `market.py gp snapshot` (ежедневно), `risers gp --days 7/30/90 --new 90`, `gp app ID`, `gp search`, `gp dev` | точные установки (`realInstalls`) и их прирост в день; молодые игры (≤ 90 д) с быстрым ростом; 1–2★ отзывы = что ломает игру | в снимке только витрина и 5 категорий в 5 странах + `market/watch.txt` + всё, что было раньше; это не весь Play |
| YouTube Playables | `yt snapshot`, `risers yt`, `yt game SLUG`, `yt dev SLUG` | запуски, +7 дней, запуски в день, возраст, «beats peers»; темы (asmr, ragdoll, makeover, tycoon…) | Playables Radar — сторонний трекер; цифры округлены YouTube; запуски ≠ игроки |
| CrazyGames | `cg snapshot`, `risers cg`, `cg game SLUG`, скаут `scout_compete.py` | запуски и лайки новых игр; голоса и рейтинг страницы | на странице игры нет запусков, только голоса |
| Poki | `poki snapshot`, `poki game SLUG`, поиск внутри `compete` | рейтинг и голоса; разработчик | данных о запусках нет |
| App Store | `as snapshot` | топ бесплатных и новых игр США | только источник спроса, не цель |
| Steam | скаут: `scout_steam.py hot / fun / risers`, `scout_hits.py gaps` | фантазии, которые растут на ПК (вишлисты, онлайн) | источник спроса для веба |
| Roblox | скаут: `scout_roblox.py report / clusters`, `scout_compete.py` | быстрорастущие механики | источник спроса; Roblox-вопросы ведёт `roblox-analyst` |
| YouTube видео | скаут `scout_youtube.py --queries "<игра> gameplay"` | вирусность, просмотры в день | — |
| Конкуренция | `market.py compete "kw1\|kw2\|kw3"` | вердикт пусто / лидер / забито на Roblox, Steam, CG, Playgama, Play, Playables, Poki | ключи — 3+ английские фразы, хотя бы одна из одного слова |
| Видео | `market.py video cg SLUG \| gp ID \| url URL --out DIR` → `tools/media_intake.py FILE <GF>/DesignLibrary/market/references --note "…"` | раскадровка первых 2 минут и всего ролика | превью CG и промо Play — рекламный монтаж, а не чистый геймплей |

Динамика за 7, 30 и 90 дней появится, когда накопятся снимки за эти сроки (с 2026-12-07). До этого — сторонний трекер с датой или «нет данных».

## Без скрипта (веб-поиск и встроенный браузер)
Записывай в журнал охвата с пометкой «вручную». Без ссылки и даты сигнал не считается.
- **TikTok, Reels, Shorts:** «viral mobile game <месяц год>», «#satisfyinggame», «ragdoll game tiktok».
- **Reddit:** r/AndroidGaming, r/iosgaming, r/WebGames, r/gamedev («hypercasual», «CPI test»); посты о тестах CPI и retention — ценный факт.
- **Facebook Instant Games:** открытых чартов нет. Ищи страницы игр, новости издателей и кейсы. Требования к сборке сверяй на developers.facebook.com перед G0, по памяти не пиши.
- **SteamDB, Apple Arcade, AppMagic, Sensor Tower:** только страницы и статьи с датой. SteamDB блокирует скрипты — открывай во встроенном браузере.
- **Каталоги студий:** `gp dev`, страница разработчика на Playgama (`playgama.com/developer/<id>`), `yt dev`.

## Журнал охвата `market/coverage/YYYY-MM-DD-<режим>.md`
Таблица: источник · дата и время · что смотрел (команда или запрос) · сколько игр · что нашёл · «нет данных» и почему. Отчёт ссылается на этот файл. Источник, который не ответил, остаётся в журнале с ошибкой: молча его не пропускай.

## Ловушки вердиктов (проверено 2026-12-07)
- Скаут ищет CrazyGames по совпадению слов в названии: «ragdoll destroy» → «пусто», хотя Playground Man (slug `ragdoll-break`) 128k голосов. Перед вердиктом «пусто» на CG сверь `kb.py known` и `market.py find`.
- Поиск Play семантический: строка «ещё N сильных без слова в названии» — часто прямые конкуренты, открой их.
- Цифра конкурента ≠ его смысл: критик находил «ASMR-уборку», которая оказалась стрижкой газона. Открывай карточку, прежде чем назвать игру конкурентом.

## Ловушки авторства и дат (проверено 2026-12-08)
- **Playables: издатель ≠ разработчик.** Строка «Published by … · developed by …» на странице `yt game <slug>`. Eccentric выходит через издателя Playgama и подписан по-разному (Eccentric Games / Studio Games / Studios). Студия ищется по разработчику, не по издателю.
- **Клоны названий.** Centrion (Mediacube) выпустил на Playables «Playground Man Ragdoll Show» и «Ragdoll Battle Royale» — названия Eccentric с Playgama/CG, вышедшие позже. Одинаковое название → сверяй разработчика и дату.
- **Дата выхода на CrazyGames** — в ld+json страницы: `datePublished` (страница) и `uploadDate` превью (часто раньше — ближе к первой загрузке). Пиши обе.
- **Интервью и цифры студий** — только с датой и меткой факт / заявление / мнение (`ORIGINS.md`). Страница из выдачи поиска, которая не открылась, — «по выдаче», не факт.
