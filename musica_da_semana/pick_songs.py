#!/usr/bin/env python3
"""
Selects 5 MPB + 5 international songs not used in recent weeks,
then updates used_songs.json with this week's picks.

Usage: python pick_songs.py [--dry-run]
"""
import json
import sys
from pathlib import Path
from datetime import date
import random

DIR = Path(__file__).parent
POOL_FILE = DIR / "song_pool.json"
USED_FILE = DIR / "used_songs.json"
WEEKS_TO_AVOID = 4  # avoid repeating a song for this many weeks


def load_json(path):
    with open(path) as f:
        return json.load(f)


def save_json(path, data):
    with open(path, "w") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def recently_used_keys(history, weeks=WEEKS_TO_AVOID):
    recent = history[-weeks:] if len(history) >= weeks else history
    used = set()
    for week in recent:
        for song in week.get("songs", []):
            used.add(f"{song['title']}|{song['artist']}")
    return used


def pick(pool, used_keys, n):
    available = [s for s in pool if f"{s['title']}|{s['artist']}" not in used_keys]
    if len(available) < n:
        # fallback: relax constraint if pool is exhausted
        available = pool
    return random.sample(available, n)


def main():
    dry_run = "--dry-run" in sys.argv

    pool = load_json(POOL_FILE)
    used_data = load_json(USED_FILE)
    history = used_data.get("history", [])

    used_keys = recently_used_keys(history)

    mpb_picks = pick(pool["pool"]["mpb"], used_keys, 5)
    intl_picks = pick(pool["pool"]["internacional"], used_keys, 5)
    all_picks = mpb_picks + intl_picks

    print("=== Musica da Semana ===")
    print("\nMPB:")
    for s in mpb_picks:
        print(f"  • {s['title']} — {s['artist']}")
    print("\nInternacional:")
    for s in intl_picks:
        print(f"  • {s['title']} — {s['artist']}")

    if not dry_run:
        history.append({
            "week": str(date.today()),
            "songs": all_picks
        })
        used_data["history"] = history
        save_json(USED_FILE, used_data)
        print(f"\n✅ used_songs.json atualizado ({str(date.today())})")
    else:
        print("\n(dry-run: used_songs.json não foi alterado)")

    return all_picks


if __name__ == "__main__":
    main()
