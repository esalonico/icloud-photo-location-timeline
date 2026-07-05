# Photo Location Timeline

Build a **timeline of where you were** during a given year, based purely on the
location metadata (GPS → reverse-geocoded place names) stored in your macOS
Photos library.

It reads your local Photos library **read-only** — it never writes to or
modifies your photos — and produces a compact list of date ranges like:

```
Jan 01 - Jan 12  ->  Munich, Germany
Jan 13 - Jan 20  ->  Rome, Italy
Jan 21 - Jan 24  ->  Vienna, Austria
```

Consecutive days in the same city are merged into a single range, so you get a
clean travel summary instead of one line per photo.

## How it works

- Uses [`osxphotos`](https://github.com/RhetTbull/osxphotos) to read the local
  `Photos Library.photoslibrary` database (which syncs with iCloud).
- For each photo taken in the target year, it takes the day and the
  reverse-geocoded place name that **Apple already stored** (no external
  geocoding service, no network calls).
- Each day is assigned its **dominant** location (the city with the most photos
  that day).
- Consecutive days sharing the same location are merged into `start – end`
  ranges.

## Requirements

- macOS with the **Photos app** and a local library (originals or at least the
  synced metadata present on the machine).
- Python 3.9+
- Full Disk Access granted to the terminal / app running the script (see below).

## Setup

```bash
# Create an isolated virtual environment
python3 -m venv .venv-photos
.venv-photos/bin/pip install -r requirements.txt
```

### Grant Full Disk Access (one-time)

macOS protects the Photos library database. The app running the script
(Terminal, iTerm, VS Code, etc.) needs **Full Disk Access**:

1. **System Settings → Privacy & Security → Full Disk Access**
2. Enable your terminal app (add it with **+** if it isn't listed).
3. **Fully quit and reopen** that app (a reload isn't enough).

This is a read-only requirement — the script only reads the library.

## Usage

```bash
# Default: analyze 2025, write to location_timeline_2025.txt
.venv-photos/bin/python3 photo_location_timeline.py

# A different year
.venv-photos/bin/python3 photo_location_timeline.py --year 2024

# Custom output path
.venv-photos/bin/python3 photo_location_timeline.py -o my_trips.txt
```

The timeline is printed to the terminal and saved to a text file
(`location_timeline_<year>.txt` by default).

## Example output

```
Jan 01 - Jan 12  ->  Munich, Germany
Jan 13 - Jan 20  ->  Rome, Italy
Jan 21 - Jan 24  ->  Vienna, Austria
Feb 02 - Feb 15  ->  Lisbon, Portugal
Mar 08 - Mar 19  ->  Tokyo, Japan
...
```

> Note: gaps between ranges are days with **no geotagged photos** — the script
> simply has nothing to place you on those days. Day-trips and airport layovers
> may appear as their own single-day lines, since grouping is by city.

## Notes & limitations

- Only photos that contain **location metadata** are used. Screenshots, scans,
  and photos with GPS stripped are ignored.
- Location granularity is **city-level**, using Apple's own reverse-geocoded
  names. Some regions only resolve to a state/province if no city is available.
- Timezones follow whatever the photo's timestamp records.

## Privacy

This project is entirely local. It makes no network requests and does not log
in to any account. Generated timeline files contain your personal location
history and are excluded from version control via `.gitignore`.

## License

MIT
