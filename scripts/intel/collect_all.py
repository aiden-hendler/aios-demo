"""
IntelOS — Master collection script.

Collects Fireflies meeting transcripts, writes to data/intel.db,
and classifies new meetings. Called daily by the Windows Task Scheduler
as part of the AIOS morning collection run.

Usage:
    python scripts/intel/collect_all.py              # Run all collectors
    python scripts/intel/collect_all.py --days 30    # Look back further
"""

import argparse
import sys
from pathlib import Path
from datetime import datetime, timezone

# Ensure scripts/intel/ is on the path for sibling imports
sys.path.insert(0, str(Path(__file__).resolve().parent))

from db import init_db, write_meetings, get_meeting_stats


def run(days: int = 7):
    """Run all configured collectors and write to database."""
    print(f"IntelOS collection starting at {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}")
    print("=" * 60)

    conn = init_db()

    # --- Meetings: Fireflies ---
    meeting_records = []

    try:
        from collect_fireflies import collect as collect_fireflies
        ff_meetings = collect_fireflies(days=days)
        if ff_meetings:
            meeting_records.extend(ff_meetings)
    except ImportError:
        print("Fireflies collector not found — skipping")
    except Exception as e:
        print(f"Fireflies error: {e}")

    if meeting_records:
        count = write_meetings(conn, meeting_records)
        print(f"Meetings: {count} records written to database")
    else:
        print("Meetings: no new records collected")

    # --- Classify new meetings ---
    try:
        from classify import classify_all
        classified = classify_all(conn)
        if classified:
            print(f"Classifier: {classified} meetings tagged")
    except Exception as e:
        print(f"Classifier error: {e}")

    # --- Summary ---
    print("\n" + "=" * 60)
    stats = get_meeting_stats(conn)
    print(f"IntelOS database totals:")
    print(f"  Meetings:      {stats['total_meetings']}")
    if stats['latest_meeting_date']:
        print(f"  Latest:        {stats['latest_meeting_date']}")
    print("=" * 60)

    conn.close()
    print("Done.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="IntelOS — collect meeting transcripts")
    parser.add_argument("--days", type=int, default=7, help="Days to look back (default: 7)")
    args = parser.parse_args()

    run(days=args.days)
