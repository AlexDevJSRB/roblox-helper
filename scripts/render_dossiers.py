"""Строит досье из датированного среза, дневных рядов и авторского TSV-разбора."""
import argparse
from collections import Counter
import csv
import datetime as dt
import json
from pathlib import Path

from ccu import rows_cached, stats
from collect_games import PASSES, ROWATCHER, write
from paths import HISTORY, MARKET


def number(n):
    return '—' if n is None else f'{n:,.0f}'.replace(',', ' ')


def signed(n):
    return 'нет сравнимой строки' if n is None else f'{n:+.1f}%'.replace('.', ',')


def load_reviews(path):
    with path.open(encoding='utf-8', newline='') as file:
        return {int(r['n']): r for r in csv.DictReader(file, delimiter='\t')}


def snapshots():
    for path in sorted((HISTORY.parent / 'roblox').glob('*.json')):
        data = json.loads(path.read_text())
        yield path.name, data


def update_marks(snaps, universe, last_date):
    seen = {}
    for file, data in snaps:
        row = data.get('games', {}).get(universe)
        if row and row.get('updated') and row['updated'] <= last_date:
            seen.setdefault(row['updated'], file)
    return sorted(seen.items())[-4:]


def md(text):
    return str(text).replace('|', '\\|').replace('\n', ' ')


def pass_lines(game, universe):
    info = game.get('passes')
    if not info or info['error']:
        return 'Ответ API пассов не получен.'
    listed = [p for p in info['items'] if p.get('isForSale') or p.get('price') is not None]
    source = f'[публичный список пассов]({PASSES.format(universe)})'
    if not listed:
        return f'[факт] На проверенной странице нет пассов с открытой продажей. {source}'
    examples = []
    for p in listed[:4]:
        price = f' · {number(p["price"])} Robux' if p.get('price') is not None else ''
        examples.append(f'[{md(p.get("displayName") or p["name"])}](https://www.roblox.com/game-pass/{p["id"]}){price}')
    return f'[факт] {", ".join(examples)}. Источник и цены среза — {source}.'


def card(game, spec, review, count, all_games, reviews, series, snaps, fetched, capture, gameplay):
    u = spec['universe']
    meta = game['meta']
    votes = game.get('votes') or {}
    n = votes.get('upVotes', 0) + votes.get('downVotes', 0)
    like = f'{100 * votes["upVotes"] / n:.1f}% из {number(n)} голосов'.replace('.', ',') if n else 'нет данных'
    url = f'https://www.roblox.com/games/{meta["rootPlaceId"]}'
    first_thumb = next((r for r in game.get('thumbnail_rows', []) if r.get('file')), None)
    m = stats(series)
    marks = update_marks(snaps, u, fetched[:10])
    cohort = spec['category'].replace('провал/клон', 'слабый проект или формульный аналог')
    out = [
        f'# {meta["name"]}', '',
        f'[Страница игры]({url}) · [Оглавление](../INDEX.md) · выборка {spec["index"]} из {count}.',
        '',
        f'Когорта отбора от 08.12.2026 — **{cohort}**. Разбор {fetched[:10]}, метрики Roblox на {fetched[11:16]} UTC.',
        '',
        '## Рынок и обновления', '',
        f'- [факт] {meta["creator"]["name"]}, universe {u}, место {meta["rootPlaceId"]}. Дата создания {meta["created"][:10]}, последнее изменение по API {meta["updated"][:10]}. '
        f'Жанр {meta.get("genre_l1") or meta.get("genre") or "—"} / {meta.get("genre_l2") or "—"}. До {meta["maxPlayers"]} игроков на сервере. [Метаданные Roblox](https://games.roblox.com/v1/games?universeIds={u})',
        f'- [факт] Онлайн в момент запроса {number(meta["playing"])}, визиты {number(meta["visits"])}, избранное {number(meta.get("favoritedCount"))}, оценка {like}. '
        f'[Голоса Roblox](https://games.roblox.com/v1/games/votes?universeIds={u}) · [сырой срез](../{capture})',
    ]
    if m:
        chart = f'{m["last_date"]}: {number(m["last"])} avg, {number(series[-1][2])} max'
        peak_max = max(series, key=lambda t: t[2])
        ratio = f'{m["last"] / m["peak"]:.1%}'.replace('.', ',') if m["peak"] else '—'
        out.extend([
            f'- [факт] RoWatcher · {chart}. С {series[0][0]} по {m["last_date"]} есть {len(series)} дневных строк. '
            f'Максимум дневного avg в окне {number(m["peak"])} ({m["peak_date"]}), максимум внутри дня {number(peak_max[2])} ({peak_max[0]}). '
            f'[CSV RoWatcher, CC BY 4.0]({ROWATCHER.format(u)})',
            f'- [факт] Изменение по дням с одинаковой календарной дистанцией: 3 дня {signed(m["d3"])}, 7 дней {signed(m["d7"])}, '
            f'14 дней {signed(m["d14"])}. Текущий avg / пик avg окна — {ratio}. '
            f'[Локальные строки](../evidence/series-{fetched[:10]}/{u}.csv)',
        ])
    else:
        error = game.get('history_retrieval', {}).get('error')
        error_display = f' ({error})' if error else ''
        out.append(f'- [факт] У RoWatcher нет доступной дневной истории{error_display}. '
                   f'Используем разовый онлайн Roblox. [Запрос CSV]({ROWATCHER.format(u)})')
    if marks:
        dates = ', '.join(f'[{date}](../../../DesignLibrary/scout/snapshots/roblox/{path})' for date, path in marks)
        out.append(f'- [наблюдение] Значения поля updated, зафиксированные в чартах: {dates}. Это даты видимых изменений метаданных. Содержание и периодичность релизов требуют журнала патчей.')
    else:
        out.append('- Изменений в соседних снимках недостаточно, чтобы восстановить ритм релизов.')
    out.extend(['', '## Цикл, прогрессия и люди', '',
                f'- [наблюдение по описанию] {review["loop"]}',
                f'- [оценка] {review["progress"]} [Страница и описание]({url})', '',
                '## Вход, управление и упаковка', ''])
    if first_thumb:
        out.append(f'- [наблюдение] {review["cover"]} [Обложка со страницы](../{first_thumb["file"]})')
    if gameplay:
        out.append('- **Запись.** ' + gameplay)
    else:
        out.append('- Таймкоды первого запуска пока отсутствуют.')
    out.append(f'- **Что измерить на новом аккаунте.** {review["first_action"]}')
    out.extend(['', '## Аналоги и происхождение', '', f'- [оценка] {review["relation"]}'])
    for peer_n in map(int, review['peers'].split(',')):
        peer_meta = all_games[peer_n]['meta']
        out.append(f'- [{md(peer_meta["name"])}]({reviews[peer_n]["slug"]}.md) · '
                   f'{number(peer_meta["playing"])} в том же срезе Roblox · '
                   f'[страница](https://www.roblox.com/games/{peer_meta["rootPlaceId"]}).')
    out.extend([
        '', '## Монетизация и продвижение', '', pass_lines(game, u), '',
        'Доход, D1/D7, фактическая длительность игры, рекламный бюджет и каналы приобретения игроков '
        'для этого среза не верифицированы. Публичная упаковка описана отдельно выше.',
        '', '## Вывод для разработки', '', f'[оценка] {review["test"]}',
        '', 'Резкие изменения CCU можно привязать к датам. Вклад обновления, рекламы, рекомендаций и других причин '
        'проверяется дополнительными данными о показах и когортах.', '',
    ])
    return '\n'.join(out), m


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('capture', type=Path)
    parser.add_argument('--market', type=Path, default=MARKET)
    args = parser.parse_args()
    base = args.market.resolve()
    capture = args.capture.resolve()
    record = json.loads(capture.read_text())
    fetched = record['timestamp']
    day = dt.date.fromisoformat(fetched[:10])
    reviews = load_reviews(base / 'evidence/design-review.tsv')
    footage_path = base / 'evidence/gameplay.json'
    footage = json.loads(footage_path.read_text()) if footage_path.is_file() else {}
    specs = record['selection']
    games = {r['index']: record['games'][r['universe']] for r in specs}
    if not specs or set(games) != set(reviews) or any('meta' not in game for game in games.values()):
        raise SystemExit('Данные Roblox и редакционные строки должны покрывать одну выборку.')
    local_series = base / 'evidence' / f'series-{day}'
    local_series.mkdir(parents=True, exist_ok=True)
    source_snaps = [(p, s) for p, s in snapshots() if s['date'] <= str(day)]
    counts = Counter()
    index = [
        '# Досье Roblox', '',
        f'Срез {day}, {len(specs)} игр. По каждой игре есть страница, сравнимые метрики, '
        'публичные предложения в проверенном ответе API, разбор описания и обложки, аналоги и проверка для прототипа.',
        '',
        '[Как собрана выборка](SELECTION-2026-12-08.md) · [Покрытие и выводы](COVERAGE-2026-12-08.md) '
        '· [Данные среза](' + str(capture.relative_to(base)) + ')',
        '',
        '| # | Игра | Когорта отбора | Avg на дату | Пик avg в окне | 7 дн. | Запись |',
        '|---|---|---|---|---|---|---|',
    ]
    for spec in specs:
        i, u = spec['index'], spec['universe']
        game = games[i]
        entry = reviews[i]
        frozen = local_series / f'{u}.csv'
        history = HISTORY / f'{u}.csv'
        if not frozen.exists() and history.is_file() and rows_cached(history):
            with history.open(encoding='utf-8-sig') as file:
                lines = file.readlines()
            stable = [line for line in lines[1:] if line[:10] < str(day) and line.startswith('20')]
            if stable:
                write(frozen, (lines[0] + ''.join(stable)).encode())
        series = [r for r in rows_cached(frozen) if r[0] < day]
        text, stat = card(game, spec, entry, len(specs), games, reviews, series, source_snaps, fetched,
                          capture.relative_to(base), footage.get(str(i)))
        write(base / 'games' / f'{entry["slug"]}.md', text.encode())
        avg = f'{number(stat["last"])} ({stat["last_date"]:%d.%m})' if stat else '—'
        peak = f'{number(stat["peak"])} ({stat["peak_date"]:%d.%m})' if stat else '—'
        trend = signed(stat["d7"]) if stat else '—'
        received = 'да' if str(i) in footage else '—'
        index.append(f'| {i} | [{md(game["meta"]["name"])}](games/{entry["slug"]}.md) | {spec["category"]} | {avg} | {peak} | {trend} | {received} |')
        counts['history'] += bool(series)
        counts['thumb'] += any(row.get('file') for row in game.get('thumbnail_rows', []))
        counts['passes'] += bool(game.get('passes') and not game['passes']['error'])
    write(base / 'INDEX.md', ('\n'.join(index) + '\n').encode())
    print(json.dumps({'cards': len(specs), 'filmed': len(footage), **counts}, ensure_ascii=False))


if __name__ == '__main__':
    main()
