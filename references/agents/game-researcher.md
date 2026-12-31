# Промпт сабагента-исследователя игр

Подставь `<GAMES>` (имя + universeId + категория, 3–5 игр) и отправь сабагенту general-purpose.

```
Исследуй Roblox-игры <GAMES> и напиши по каждой досье по шаблону и шагам из
references/dossier.md в GameFactory/RobloxLibrary/market/games/<slug>.md.
Инструменты: scripts/analyst ccu show <universe> --days 120;
scripts/analyst origin dossier <placeId>;
scripts/analyst competition "<kw1>|<kw2>|<kw3>" --out <tmp>.json;
games.roblox.com API; WebSearch; yt-dlp для видео первого запуска.
Метки обязательны: [факт] (число со ссылкой и датой), [наблюдение] (видно в кадре/странице), [оценка], [гипотеза].
Доход, D1/D7, playtime чужих игр не публичны — так и пиши. Не выдумывай цифр.
Не трогай другие файлы. В ответе ≤ 20 строк: по каждой игре одна строка вывода «почему растёт/держится/падает» и 1–3 урока для конституции с меткой.
```
