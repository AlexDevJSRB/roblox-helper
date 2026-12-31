Ты — исследователь Roblox-рынка. Сегодня 2026-12-08. Напиши досье на каждую из 5 игр ниже: один файл на игру, `/Users/mac/Downloads/WebAIGames/Rules/GameFactory/RobloxLibrary/market/games/<slug>.md` (slug — латиница, короткое имя без эмодзи и тегов апдейта, напр. `adopt-me`). Сначала прочитай шаблон и шаги: `~/.claude/skills/roblox-analyst/references/dossier.md`. Пиши по-русски.

Инструменты (сетевые запускай напрямую, ffmpeg — через `~/.local/bin/resource-run`):
- `python3 ~/.claude/skills/roblox-analyst/scripts/ccu.py show <universe> --days 120` — дневной avg CCU (RoWatcher, лимит 500/сутки на всех — не дёргай одну игру дважды).
- `curl -s "https://games.roblox.com/v1/games?universeIds=<id>"`, `.../v1/games/votes?universeIds=<id>`, `https://games.roblox.com/v2/games/<id>/media`; описание игры — поле description.
- `python3 ~/.claude/skills/game-idea-scout/scripts/scout_origin.py dossier <placeId>` и `wave` — происхождение и волна формулы.
- Конкуренты: omni-search `curl -s "https://apis.roblox.com/search-api/omni-search?searchQuery=<фраза>&sessionId=x&pageType=all"` (2–3 фразы на игру; при 429 подожди минуту и пропусти). `scout_compete.py` — не больше одного запуска на всю пачку (долго и делит лимит поиска).
- WebSearch: происхождение, апдейты, вики, новости, обсуждения.
- YouTube: субтитры сейчас отдают 429 — не трать попытки. Видео первого запуска: `yt-dlp "ytsearch5:<name> roblox first time" --flat-playlist --print "%(id)s|%(title)s|%(view_count)s|%(upload_date)s"`. Видео НЕ скачивай: на диске мало места (≈3 ГБ). Вид и первые секунды — по медиа страницы: картинки `https://thumbnails.roblox.com/v1/games/multiget/thumbnails?universeIds=<id>&size=768x432&format=Png&countPerUniverse=3` (скачай во временную папку `mktemp -d`, посмотри Read-ом, затем удали папку). Без кадров первая минута — [гипотеза] по описанию и медиа страницы.
- Правила конституции: `/Users/mac/Downloads/WebAIGames/Rules/GameFactory/RobloxLibrary/ROBLOX_CONSTITUTION.md` — читай через grep нужные разделы, а не целиком; в «Уроках» ссылайся на номера R<sec>.<n>.

Метки обязательны: [факт] (число со ссылкой и датой), [наблюдение] (видно на странице/в кадре), [оценка], [гипотеза]. Доход, D1/D7, playtime чужих игр не публичны — так и пиши, оценка только как [оценка] с рассуждением. Не выдумывай цифр и дат. RoWatcher хранит ~120 дней: для старых игр пик за всю жизнь бери из веба с источником или пиши «нет данных».
Для категории «провал/клон»: назови хит-родителя формулы (игра, его онлайн, дата) и сравни: что скопировано, чего не хватило, когда клон вошёл в волну (раньше/позже окна).
Для «падающий»: когда и почему начался спад (апдейт, конец волны, клоны, баны, сезон).

Не трогай другие файлы (INDEX.md я сведу сам).
Ответ ≤ 25 строк:
1) по каждой игре строка для INDEX ровно в формате `| slug | категория | жанр | avg сейчас | пик (дата) | фаза | главный вывод | 2026-12-08 |`;
2) 3–6 уроков для конституции на всю пачку: «R<sec>.<n> подтверждено / противоречие / НОВОЕ: <правило>» + игра-доказательство + метка.

Игры (universe | имя в чарте | категория | placeId):
