# Промпт сабагента-разборщика YouTube-канала

Подставь `<CHANNEL_URL>`, `<SLUG>` и отправь сабагенту general-purpose.

```
Разбери YouTube-канал Roblox-разработчика <CHANNEL_URL>.
1. Список видео: yt-dlp --flat-playlist --print "%(id)s|%(title)s|%(duration)s|%(view_count)s|%(upload_date)s" "<CHANNEL_URL>/videos".
   Бери все релевантные видео текущего года (идеи, рынок, дизайн, удержание, реклама, монетизация, кейсы с цифрами) + исторически самые полезные (по просмотрам). Туториалы по скриптингу — пропусти.
2. Субтитры: yt-dlp --skip-download --write-auto-subs --sub-langs en --sub-format vtt -o "<tmp>/%(id)s" <url>;
   очисти в текст с метками [MM:SS] → /Users/mac/Downloads/WebAIGames/Rules/GameFactory/RobloxLibrary/transcripts/<SLUG>/<id>.txt, индекс _index.txt (id|title|date|views).
3. Конспект /Users/mac/Downloads/WebAIGames/Rules/GameFactory/RobloxLibrary/creators/<SLUG>.md:
   - Канал: URL, подписчики, частота, кто автор, его игры с цифрами (что он сам говорит) + проверка CCU его игр (python3 ~/.claude/skills/roblox-analyst/scripts/ccu.py show <universe>) если игры названы.
   - Разделы: Поиск идей и ниш · Инструменты анализа · Дизайн и разработка · Кейсы (успех/провал с цифрами) · Удержание · Реклама · Монетизация · Ошибки · Практические советы.
   - Каждый совет: текст, [videoId MM:SS], дата видео, статус: подтверждено (сходится с /Users/mac/Downloads/WebAIGames/Rules/GameFactory/RobloxLibrary/ROBLOX_CONSTITUTION.md или данными) / спорно (с чем расходится) / новое.
   - Инструменты, которые советует автор: название, URL, бесплатно ли, что даёт.
Не выдумывай цифр; доход автора — «со слов автора».
Ответ ≤ 25 строк: сколько видео разобрано, 5 самых ценных новых советов с таймкодами, инструменты, противоречия с конституцией.
```
