#!/usr/bin/env python3
"""Require a contiguous Ninely puzzle pack with at least MIN_DAYS of runway.

A missing date makes /ninely/play/ offer a practice puzzle. The weekly workflow
checks coverage through the last dated puzzle and leaves time to refresh from
the Ninely pipeline (Tools/WebDaily/run.sh; see tools/pack_generator/README.md).
"""

from datetime import date, timedelta
from pathlib import Path
import json
import sys

MIN_DAYS = 30
PACK = Path(__file__).resolve().parent.parent / 'ninely/play/daily-pack.json'


def runway(today=None):
    today = today or date.today()
    pack = json.loads(PACK.read_text(encoding='utf-8'))
    entries = pack.get('days') if isinstance(pack, dict) else None
    if not isinstance(entries, dict) or not entries:
        raise ValueError('pack has no dated puzzles')

    days = []
    for key in entries:
        day = date.fromisoformat(key)
        if day.isoformat() != key:
            raise ValueError(f'non-canonical puzzle date {key!r}')
        days.append(day)
    upcoming = (day for day in sorted(days) if day >= today)
    for offset, day in enumerate(upcoming):
        expected = today + timedelta(days=offset)
        if day != expected:
            raise ValueError(f'missing puzzle for {expected}')

    last = max(days)
    return last, (last - today).days


def main():
    try:
        last, left = runway()
    except (OSError, ValueError) as error:
        print(f'Ninely daily pack check failed: {error}.')
        return 1
    if left < MIN_DAYS:
        print(f'Ninely daily pack ends {last}: {left} days left (minimum {MIN_DAYS}). Regenerate it.')
        return 1
    print(f'Ninely daily pack ends {last}: {left} days left. OK.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
