# Промпт сабагента-исследователя игр

Подставь `<GAMES>` (имя + universeId + категория, 3–5 игр) и отправь сабагенту general-purpose.

```
Исследуй Roblox-игры <GAMES> и напиши по каждой досье по шаблону и шагам из
~/.claude/skills/roblox-analyst/references/dossier.md в /Users/mac/Downloads/WebAIGames/Rules/GameFactory/RobloxLibrary/market/games/<slug>.md.
Инструменты: python3 ~/.claude/skills/roblox-analyst/scripts/ccu.py show <universe> --days 120;
python3 ~/.claude/skills/game-idea-scout/scripts/scout_origin.py dossier <placeId>;
python3 ~/.claude/skills/game-idea-scout/scripts/scout_compete.py "<kw1>|<kw2>|<kw3>" --out <tmp>.json;
games.roblox.com API; WebSearch; yt-dlp для видео первого запуска.
Метки обязательны: [факт] (число со ссылкой и датой), [наблюдение] (видно в кадре/странице), [оценка], [гипотеза].
Доход, D1/D7, playtime чужих игр не публичны — так и пиши. Не выдумывай цифр.
Не трогай другие файлы. В ответе ≤ 20 строк: по каждой игре одна строка вывода «почему растёт/держится/падает» и 1–3 урока для конституции с меткой.
```
