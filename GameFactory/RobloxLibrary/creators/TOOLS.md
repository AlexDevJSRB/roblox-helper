# Инструменты из разбора авторов

Проверено 08.12.2026.

Обновление 20.12.2026: [полный каталог 65 сервисов, назначение и таймкоды](youtube-2026-12-19/Сервисы_и_инструменты.md); [проверенный рабочий маршрут по инструментам](../../../references/research-tools.md).

| Дополнительный инструмент | Состояние и назначение на 20.12.2026 |
|---|---|
| [RoTerminal Rising](https://roterminal.co/rising), [Trends](https://roterminal.co/trends), [Games](https://roterminal.co/games) и [Genres](https://roterminal.co/genres) | Публичные таблицы и профиль известной игры прочитаны. Проверенные API endpoint без ключа вернули authentication_required; при доступе к ключу см. документацию. История и оценочные числа имеют свои определения, даты и лимиты. |
| [RoTrends](https://www.rotrends.com/) и [Creator Exchange](https://creatorexchange.io/faq) | Публичные страницы прочитаны. Сопоставляй предложения, игры и жанровые кластеры; расчётные метрики помечай. |
| [Rebloxed](https://rebloxed.com/discover) и [qptr.io](https://qptr.io/) | В живом браузере открылись Trend Finder Biggest/Fastest/Open, Charts Growing fastest, формы Front Page Test и qptr.io (Desktop/Mobile/Console, Home/Search/Charts). Часть детализации Rebloxed требует Pro. Qptr.io использует соседние исторические карточки, его MCP на проверке ещё Coming soon. Старый Just Discovered из видео проверяй через актуальные режимы роста и возраст игр. |
| [Share Links](https://create.roblox.com/docs/production/promotion/share-links), Creator Hub и Ads Manager | Подтверждена документация об измерении внешних каналов и текущих рекламных целях. Применяется по [плейбуку](../../../references/growth-advisor.md). |

| Задача | Что доступно |
|---|---|
| Дневная история Roblox | Публичный CSV RoWatcher и сохранённый срез. В режиме оценки отделять avg от max. [Пример запроса](https://rowatcher.com/api/v1/games/383310974/history.csv?days=14) |
| Сравнение креативов и рекламы | Документация Creator Hub открылась. В собственном кабинете сверять периоды, источники и устройство. [Тамбнейлы](https://create.roblox.com/docs/production/publishing/thumbnails) · [Ads Manager](https://create.roblox.com/docs/production/promotion/ads-manager) |
| Воронка и бенчмарки | Официальные определения доступны в Creator Hub. Нужен свой экспорт для проверки проекта и разделения когорт. [Analytics](https://create.roblox.com/docs/production/analytics) |
| Ниши по метаданным | Лендинг Creator Exchange отдаёт HTTP 200. Поиск и тарифы за аккаунтом в этом переносе не проверены. Рабочий путь по Roblox — официальные метаданные, дефицит покрытия обсуждается в отчёте. [Creator Exchange](https://creatorexchange.io/) |
| Субтитры и разговорный текст | Получение публичных VTT через yt-dlp, выборочный локальный Whisper для доступного аудио, таймкоды в базе. При 429 отметить пробел или использовать уже доступный материал. |
| Форумы и соседний рынок | Официальные Steam Charts и Google Play открылись. SteamDB отдал HTTP 403. Снимки разных источников сохранять с датой и определением метрики. [Steam](https://store.steampowered.com/charts/) · [Google Play](https://play.google.com/store/games) |
| Рекламируемая генерация GUI | Лендинг ForgeGUI открылся, качество и доступность платных действий в этой проверке не проверялись. Используй внешний продукт только по отдельному запросу. [ForgeGUI](https://forgegui.com/) |
