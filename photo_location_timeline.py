#!/usr/bin/env python3
"""
Build a read-only timeline of where you were in a given year, based on the
location metadata of the photos in your local Photos library (which syncs
with iCloud).

Uses osxphotos, which reads the Photos library database read-only. It never
writes to or modifies your library.

Output looks like:
    Jan 01 - Jan 22  ->  Rome, Italy
    Jan 23 - Jan 25  ->  Munich, Germany

Requires Full Disk Access for the app running this script (Terminal / VS Code).
"""

from __future__ import annotations

import argparse
from collections import Counter
from datetime import date

import osxphotos


def place_label(photo) -> str | None:
    """Return a 'City, Country' style label for a photo, or None if no place."""
    place = photo.place
    if not place:
        return None

    names = place.names
    # osxphotos PlaceNames fields are lists (most-specific first).
    city = None
    for field in ("city", "sub_administrative_area", "state_province"):
        vals = getattr(names, field, None)
        if vals:
            city = vals[0]
            break

    country = names.country[0] if getattr(names, "country", None) else None

    if city and country:
        return f"{city}, {country}"
    if country:
        return country
    if city:
        return city
    # Fall back to Apple's full formatted name.
    return place.name or None


def daily_locations(year: int) -> dict[date, str]:
    """Map each day in `year` to its dominant (most photographed) location."""
    db = osxphotos.PhotosDB()

    per_day: dict[date, Counter] = {}
    for photo in db.photos():
        if not photo.date or photo.date.year != year:
            continue
        label = place_label(photo)
        if not label:
            continue
        day = photo.date.date()
        per_day.setdefault(day, Counter())[label] += 1

    # Pick the most common location for each day.
    return {day: counter.most_common(1)[0][0] for day, counter in per_day.items()}


def merge_ranges(day_loc: dict[date, str]) -> list[tuple[date, date, str]]:
    """Merge consecutive days with the same location into (start, end, loc)."""
    ranges: list[tuple[date, date, str]] = []
    for day in sorted(day_loc):
        loc = day_loc[day]
        if ranges and ranges[-1][2] == loc:
            start, _, _ = ranges[-1]
            ranges[-1] = (start, day, loc)
        else:
            ranges.append((day, day, loc))
    return ranges


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--year", type=int, default=2025, help="Year to analyze (default: 2025)")
    parser.add_argument(
        "--output",
        "-o",
        default=None,
        help="Path to save the timeline (default: location_timeline_<year>.txt)",
    )
    args = parser.parse_args()

    day_loc = daily_locations(args.year)
    if not day_loc:
        print(f"No photos with location metadata found for {args.year}.")
        return

    ranges = merge_ranges(day_loc)

    def fmt(d: date) -> str:
        return d.strftime("%b %d")

    width = max(len(f"{fmt(s)} - {fmt(e)}") for s, e, _ in ranges)
    lines = [f"{f'{fmt(s)} - {fmt(e)}':<{width}}  ->  {loc}" for s, e, loc in ranges]

    text = "\n".join(lines)
    print(text)

    out_path = args.output or f"location_timeline_{args.year}.txt"
    with open(out_path, "w", encoding="utf-8") as fh:
        fh.write(text + "\n")
    print(f"\nSaved {len(ranges)} ranges to {out_path}")


if __name__ == "__main__":
    main()
