# План: скилл `roblox-analyst` (Roblox Intelligence & Game Architect)

Статус: **этапы 0, 1, 2 (частично), 5-тест, 7 сделаны 2026-12-07**; дальше этапы 3–4 (досье 60 игр), 6 (консультация на проекте Alex), 8. Итог — раздел «Отчёт» внизу.

## 1. Что уже есть (аудит 2026-12-07)

| Что | Где | Что делает сейчас | Что берём |
|---|---|---|---|
| `roblox-game-builder` | `~/.claude/skills/roblox-game-builder/` | Плейбук практика: 8 блоков дизайна, 5 факторов виральности, первые 90 с, алгоритм, Sponsored Ads, воронка PTR→bounce→D1/D7, монетизация, live ops, таблица диагнозов | Правила → основа конституции v0. Остаётся «как строить и запускать» |
| Конспект Tap (`UCb0CbfnzYo6mLreJIXDxMtQ`) | `references/*.md`, 24 транскрипта `RobloxLibrary/transcripts/tap/` | Собран 2026-11-27, таймкоды есть | Канал из списка Alex **уже разобран**; дособрать видео после 27.11 |
| Похожие каналы | `references/similar-channels.md`, 15 транскриптов `transcripts/similar/` | rasdev, MoseyTube77, Zyonic, waveshine, DitchyDevelopments | rasdev из списка Alex **уже разобран** |
| `game-idea-scout` | `~/.claude/skills/game-idea-scout/` (13 скриптов) | Ежедневно в 10:00 (launchd `com.gamefactory.scout`): чарты Roblox, рост «к рынку», кластеры, вишлисты и новинки Steam, YouTube, фильмы/аниме; `scout_compete.py` (Roblox/Steam/CG/Playgama); база Roblox-идей (16 шт., обновление раз в 3 дня); 15 вопросов конституции | Сбор данных и конкуренция целиком. Новый скилл вызывает эти скрипты, не копирует |
| Отчёты разведки | `DesignLibrary/scout/` (33 отчёта, `candidates/*.tsv`, `snapshots/`, `daily/`) | Roblox-тренды, происхождение хитов, новый год, risers | История: не повторять уже сделанные исследования |
| RobloxLibrary | `STYLE.md`, `REFS.md`, `notes/`, `media/` | Вид, HUD, VFX, экономика, темп первой сессии 41–45 топ-игр с кадрами | Визуал и FTUE в досье игр |
| Конституция фабрики | `DESIGN/CONSTITUTION.md`, `IDEA_FILTER.md`, `GATES.md`, `GENRES.md`, `PLATFORMS.md`, `ROBLOX.md` | Общие законы и запреты, ворота G0–G6 | Roblox-конституция наследует их, не противоречит |
| Бенчмарк | `DesignLibrary/benchmark/` (R-игры в `raw/roblox-survival.md`) | FTUE/ядро/мета доказанных хитов | Формат досье |
| roblox-brain (34 скилла `roblox-*`) | `~/.claude/skills/roblox-*` | Техника: Luau, GUI, данные, монетизация, liveops, psychology, analytics | Справка по API и метрикам Creator Hub |
| Соседний план `web-google-analyst` | `docs/plans/2026-12-07-web-google-analyst.md` | Тот же каркас (100 баллов + критик) для веба и Play | Общая шкала и критик — одни файлы на оба скилла |

Нет: «Casual Game Architect» в скиллах не найден — если это внешний промпт, пришли его, возьму методы. Нет отдельной Roblox-конституции, досье 60 игр с историей CCU, разбора RapstrikeDev / Bacondev12 / ItsTaptify, шкалы 100 баллов с тирами, режима консультации по проекту, разбора результатов после релиза.

## 2. Что создаём

```
~/.claude/skills/roblox-analyst/
  SKILL.md                    — 4 режима, маршрут, правила факт/гипотеза
  references/scoring.md       — 100 баллов, 9 весов, тиры S≥85 A≥70 B≥55 C≥40 D
  references/methods.md       — Cross-Platform Arbitrage, Trend Lag, Resurrection, Mechanic Fusion,
                                Review Mining, Genre Gap, Upcoming Radar + методы авторов
  references/dossier-template.md, idea-card-template.md, consult-checklist.md
  scripts/ccu_history.py      — история CCU (RoMonitor/RTrack/Rolimons, что доступно)
  scripts/creators_sync.py    — новые видео каналов → субтитры → очередь разбора
  agents (промпты сабагентов в references/agents/):
    game-researcher  — досье одной игры
    creator-miner    — конспект видео автора с таймкодами
    critic           — адвокат дьявола: ищет причины провала идеи/проекта

GameFactory/RobloxLibrary/
  ROBLOX_CONSTITUTION.md      — свод правил, у каждого: обоснование + источник + дата + [факт]/[гипотеза]
  market/games/<slug>.md      — досье игры (60 шт.)
  market/INDEX.md             — таблица: категория, жанр, CCU-пик/сейчас, тренд, ссылки
  market/trends/YYYY-MM-DD.md — снимки трендов
  creators/<канал>.md         — методы, кейсы, советы, проверка достоверности
  creators/TOOLS.md           — инструменты, которые советуют авторы, и проверка их
  ideas/YYYY-MM-DD-<тема>.md  — карточки идей с оценкой и тиром
  postmortems/<игра>.md       — мои релизы: прогноз vs факт → правка методики
```

Сбор данных остаётся в `game-idea-scout` (+ новые источники туда же). `roblox-game-builder` остаётся «как строить», в его SKILL.md — ссылка на конституцию.

## 3. Этапы

| # | Шаг | Критерий готовности |
|---|---|---|
| 0 | Проба источников: скрипт открывает каждый URL из ТЗ, пишет таблицу «работает / нужен вход / платно / блок / что берём» | `RobloxLibrary/market/SOURCES.md`, все ~45 источников с вердиктом |
| 1 | Каркас скилла, шкала, шаблоны, конституция v0 из существующих правил | SKILL.md ≤ 200 строк, конституция с источниками у каждого правила |
| 2 | Авторы: RapstrikeDev, Bacondev12, rasdevblox, ItsTaptify + дособрать Tap и 5 похожих за 2026; поиск 3–5 новых каналов | `creators/*.md`, таймкоды, советы помечены «проверено / спорно / неверно» |
| 3 | **Пилот 10 игр** (4 устоявшихся, 3 растущих, 2 падающих, 1 провал/клон): CCU-история, апдейты, происхождение, конкуренты, loop, первая минута по видео, монетизация, реклама | 10 досье; показываю тебе, правим шаблон |
| 4 | Расширение до 60 игр (20/20/10/10), выводы → конституция v1 | `INDEX.md`, конституция обновлена, причины успеха/провала с пометками |
| 5 | Режим идей: свежий сбор → методы → оценка → тир-лист | Пробный прогон, 10+ идей, карточки по шаблону ТЗ |
| 6 | Режим консультации: прогон на твоём текущем Roblox-проекте | Список слабых мест + альтернативы, критик не соглашается автоматически |
| 7 | Автоматизация: ежедневно Roblox + видео авторов (в существующий launchd), еженедельно Steam/Play/YouTube-тренды | Логи двух прогонов без ошибок |
| 8 | Отчёт: переиспользовано, создано, источники, ограничения, что нужно от тебя | Раздел в этом файле |

## 4. Ограничения (известно заранее)

- Внутренние метрики чужих игр (D1/D7, доход, playtime) **не публичны** — только оценки с пометкой «гипотеза». Публичны: CCU, визиты, лайки, фавориты, дата создания/обновления.
- Sensor Tower, AppMagic, GameRefinery, Gamalytic, VG Insights, vidIQ — в основном платные; беру бесплатную часть, подписку только по твоему «да».
- TikTok Creative Center и часть Reddit может требовать входа; SteamDB режет ботов — нужен браузер.
- Транскрипты YouTube — автосубтитры yt-dlp; без субтитров — Whisper локально (дольше).
- Твоя статистика Creator Hub — только экспорт/скрин от тебя.

## Отчёт 2026-12-07

**Создано:** скилл `~/.claude/skills/roblox-analyst/` (SKILL.md, 8 режимов, таблица модулей; references: scoring, methods, forecasting, idea-card, dossier, agents/critic, game-researcher, creator-miner; scripts: `ccu.py` show/risers/predict/growth-table/forecast-add/forecast-check, `source_probe.py`, `daily_roblox.sh`). `RobloxLibrary/ROBLOX_CONSTITUTION.md` v0 (160 правил, у каждого источник и статус; 6 конфликтов с фабричной конституцией в §17). `RobloxLibrary/market/` (SOURCES, INDEX, forecasts, blind-tests), `creators/` (3 новых канала + кандидаты + INDEX).
**Связано:** CLAUDE.md (маршрут), описание и SKILL `game-idea-scout`, SKILL `roblox-game-builder`, KNOWLEDGE.md, RobloxLibrary/README; ежедневный launchd-сбор вызывает `daily_roblox.sh` (проверка прогнозов → `market/forecasts/CHECK.md`, risers → `market/trends/`).
**Проверки:** слепой тест 9 механик — полоса CCU 6/9 точно, 9/9 ±1 тир, Спирмен 0.55/0.70 (`market/blind-tests/2026-12-07.md`). Прогноз топ-5 растущих игр на 10/12/14.12 в журнале (`market/forecasts/2026-12-07.md`), проверяется сам.
**Исправлено по тестам:** затухание роста → эмпирическая модель `predict`; фильтр risers по avg; нули в истории; трактовка 429 в `scout_compete.py`; `--asof`; якоря шкалы; слепой режим; граница R16.1; автор канала UCb0… = Tizzy RBLX, не Tap.
**Открыто:** досье 60 игр (этапы 3–4); 4 видео RapstrikeDev (YouTube 429); 6 каналов-кандидатов; `scout_compete --asof`; выжимка конституции для пакетной оценки; Google Play-сбор (делает `web-google-analyst`); оценка выручки на CCU ($5–7) — гипотеза, 2 новые точки ниже.
