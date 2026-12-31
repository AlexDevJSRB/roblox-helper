# Roblox Helper для Codex

Навык помогает выбрать идею игры, проверить конкурентов и динамику онлайна, спланировать запуск, рекламу и обновления. В репозитории лежат рабочая база, инструменты анализа и история исследований.

## Установка на другом устройстве

Войди в GitHub под **AlexDevJSRB** или аккаунтом с доступом к приватному репозиторию. Установи Git, Git LFS, GitHub CLI, Bash и Python 3.11 или новее. Для Windows используй WSL с Codex внутри Linux. Команды аналитики используют Unix-модуль `fcntl`.

В терминале macOS или Linux выполни команды по очереди. Если GitHub CLI уже подключён к нужному аккаунту, начни с `git lfs install`.

```bash
gh auth login --hostname github.com --git-protocol https --web
gh auth setup-git
git lfs install
mkdir -p ~/.codex/skills
git clone https://github.com/AlexDevJSRB/roblox-helper.git ~/.codex/skills/roblox-helper
cd ~/.codex/skills/roblox-helper
git lfs pull
git lfs fsck
scripts/analyst ccu show 10563114921 --days 3 --offline
```

Для установки нужен свободный каталог. Если папка или ссылка `~/.codex/skills/roblox-helper` уже существует, сначала сохрани текущие правки и выбери свободное место для клона. При другом значении `CODEX_HOME` используй его каталог `skills`. Сохрани структуру папок. Git LFS загружает видео, изображения и архивы. В ZIP с кнопки GitHub могут оказаться только указатели на них.

После проверки появится таблица с тремя днями истории. Открой новый чат Codex и отправь

> $roblox-helper прочитай SKILL.md и references/operations.md. Покажи последнюю дату в локальной базе и сравни динамику трёх игр по сохранённым данным.

Если нужен конкретный Python, укажи путь в `ROBLOX_PYTHON`. Для Google Play дополнительно установи `google-play-scraper` в выбранное окружение, для поиска YouTube добавь `yt-dlp` в PATH или задай `ROBLOX_YTDLP`. Внешним сервисам с авторизацией потребуется вход на устройстве.

## Где работать

| Материал | Путь |
|---|---|
| Примеры запросов и правила работы | [Начать](НАЧАТЬ.md) · [SKILL.md](SKILL.md) · [Команды](references/operations.md) |
| База игр и авторов | [RobloxLibrary](GameFactory/RobloxLibrary/README.md) · [Досье](GameFactory/RobloxLibrary/market/INDEX.md) · [Каналы](GameFactory/RobloxLibrary/creators/INDEX.md) |
| Прогнозы, идеи и сырые данные | [Прогнозы](GameFactory/RobloxLibrary/market/forecasts/) · [Идеи](GameFactory/RobloxLibrary/ideas/) · [Снимки](GameFactory/DesignLibrary/scout/snapshots/) |
| Отдельные отчёты, таблицы и архивы | [По датам](reports/) · [План запуска](reports/2026-12-29/Roblox-Launch-2027.md) |
| Дополнительные инструкции | [Методики](references/) · [40 модулей](modules/) · [Скрипты](scripts/) |
| История переноса и исходные материалы | [Разбор](migration/РАЗБОР-СЕССИИ.md) · [Архив исходной библиотеки](migration/RobloxLibrary-original/) |

## Обновление базы

Для ручного сбора из корня репозитория запусти `scripts/analyst update --no-import --collect-roblox`. Если работает отдельный сборщик GameFactory, укажи его каталог через `--from-factory /path/to/GameFactory` вместо `--no-import`. В старых отчётах встречаются пути исходного Mac. Новые данные сохраняй относительно корня клона.

Чтобы восстановить ежедневную проверку в 10:45, создай задачу по [инструкции](automation.md). Время указано для Вильнюса. Проверь, на каком устройстве выполняется задача, чтобы избежать одновременного изменения прогнозов.

## Как синхронизировать правки

Перед работой в чистой копии выполни `git pull --ff-only`. После работы проверь `git status --short`, добавь нужные файлы и отправь изменения. Например, для правок основной инструкции и базы Roblox выполни

```bash
git add SKILL.md GameFactory/RobloxLibrary
git diff --cached --stat
git commit -m "Обновлены инструкции и база Roblox"
git push
```

GitHub хранит отправленные изменения. На каждом устройстве после обновления другой копии подтяни их через `git pull --ff-only`. Если на обоих устройствах появились свои коммиты, сначала сверь различия и объедини правки.
