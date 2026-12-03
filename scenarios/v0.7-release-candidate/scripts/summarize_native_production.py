"""Summarize complete, non-overlapping Native production windows."""
from __future__ import annotations

import argparse
from collections import defaultdict
from pathlib import Path
import json
import math


def summarize(snapshots, planet_ids=(), item_ids=(), wall_ticks_per_second=None):
    captures = defaultdict(dict)
    for snapshot in snapshots:
        window = snapshot['window']
        if window['state'] != 'ready' or window['crossedSessionBoundary']:
            continue
        start, end = window['startGameTick'], window['endGameTick']
        if end - start + 1 != window['elapsedGameTicks'] or end < start:
            raise ValueError('Native production window has inconsistent tick boundaries')
        for planet in snapshot['planets']:
            planet_id = planet['planetId']
            if planet_ids and planet_id not in planet_ids:
                continue
            for item in planet['production']:
                item_id = item['itemId']
                if item_ids and item_id not in item_ids:
                    continue
                key = snapshot['sessionId'], planet_id, item_id
                sample = item['producedCount'], item['consumedCount']
                previous = captures[key].setdefault((start, end), sample)
                if sample != previous:
                    raise ValueError(f'Conflicting Native totals for {planet_id}/{item_id} at {start}–{end}')

    result = []
    for (session_id, planet_id, item_id), windows in sorted(captures.items()):
        produced = consumed = ticks = 0
        selected = []
        for start, end in sorted(windows, key=lambda span: (span[1], span[0])):
            if selected and start <= selected[-1][1]:
                continue
            selected.append((start, end))
            added, used = windows[start, end]
            produced += added
            consumed += used
            ticks += end - start + 1
        net = produced - consumed
        row = dict(sessionId=session_id, planetId=planet_id, itemId=item_id, produced=produced,
                   consumed=consumed, net=net, coveredGameTicks=ticks, windows=selected,
                   overlappingWindowsSkipped=len(windows) - len(selected),
                   netPerGameMinute=round(net * 3600 / ticks, 3))
        if wall_ticks_per_second is not None:
            row['netPerWallHourAtObservedCadence'] = round(net * wall_ticks_per_second * 3600 / ticks, 3)
        result.append(row)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('snapshot', type=Path, nargs='+')
    parser.add_argument('--planet', type=int, action='append', default=[])
    parser.add_argument('--item', type=int, action='append', default=[])
    parser.add_argument('--observed-ticks-per-second', type=float)
    args = parser.parse_args()
    cadence = args.observed_ticks_per_second
    if cadence is not None and (not math.isfinite(cadence) or cadence <= 0):
        parser.error('observed wall cadence must be finite and positive')
    snapshots = (json.loads(path.read_text(encoding='utf-8-sig')) for path in args.snapshot)
    result = summarize(snapshots, args.planet, args.item, cadence)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
