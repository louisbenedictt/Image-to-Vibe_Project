import csv
import sys
from pathlib import Path

sys.path.append(".")

# Load energy thresholds from config.py (or use defaults) and define required columns
if Path("config.py").exists():
    from config import TAG_RANGES
else:
    TAG_RANGES = {
        "party": {"energy": (0.70, 1.0)},
        "sunset": {"energy": (0.40, 0.70)},
        "nature": {"energy": (0.0, 0.45)},
        "rainy": {"energy": (0.0, 0.50)},
    }
REQUIRED_COLS = ["title", "artist", "vibes", "energy", "link", "feature_source"]

# Check if a string can be safely converted into a number
def is_number(text):
    s = (text or "").strip()
    if s[:1] in "+-":
        s = s[1:]
    return s.replace(".", "", 1).isdigit()

# Suggest matching vibe tags based on a song's energy value
def suggest_tags(energy):
    tags = []
    for vibe in TAG_RANGES:
        low, high = TAG_RANGES[vibe]["energy"]
        if low <= energy <= high:
            tags.append(vibe)
    return tags

# Validate CSV headers, row values, and minimum 12 songs per vibe
def validate_rows(rows):
    if not rows:
        return ["CSV file is empty."]
    for col in REQUIRED_COLS:
        if col not in rows[0]:
            return [f"Missing column: {col}"]

    errors = []
    counts = {"party": 0, "sunset": 0, "nature": 0, "rainy": 0}

    for i, row in enumerate(rows, start=2):
        title = row["title"].strip()
        if not title or not row["artist"].strip() or not row["link"].strip():
            errors.append(f"Row {i}: empty title, artist, or link.")

        if not is_number(row["energy"]) or not (0 <= float(row["energy"]) <= 1):
            errors.append(f"Row {i} ({title}): energy must be a number between 0-1.")

        valid_vibe = False
        for item in row["vibes"].split(";"):
            vibe = item.strip()
            if vibe in counts:
                counts[vibe] += 1
                valid_vibe = True
            elif vibe != "":
                errors.append(f"Row {i} ({title}): invalid vibe '{vibe}'.")
        if not valid_vibe:
            errors.append(f"Row {i} ({title}): vibes is empty.")

        if row["feature_source"].strip() not in ("tool", "manual"):
            errors.append(f"Row {i} ({title}): feature_source must be tool or manual.")

    for vibe in counts:
        if counts[vibe] < 12:
            errors.append(f"Vibe '{vibe}' only has {counts[vibe]} songs (min 12).")

    return errors

# Find songs whose vibe tags disagree with the energy-based suggestions
def report_mismatches(rows):
    mismatches = []
    for i, row in enumerate(rows, start=2):
        if not is_number(row["energy"]):
            continue

        current = []
        for item in row["vibes"].split(";"):
            if item.strip():
                current.append(item.strip())

        suggested = suggest_tags(float(row["energy"]))
        if sorted(current) != sorted(suggested):
            mismatches.append(f"Row {i} ({row['title']}): '{row['vibes']}' != {suggested}")

    return mismatches

# Read songs.csv and print validation and mismatch reports
def main():
    csv_path = Path("songs/songs.csv") if Path("songs/songs.csv").exists() else Path("songs.csv")
    f = open(csv_path, encoding="utf-8-sig")
    rows = list(csv.DictReader(f))
    f.close()

    errors = validate_rows(rows)
    print("=== VALIDATION ===")
    print("\n".join(errors) if errors else "OK! All rows are valid.")

    mismatches = report_mismatches(rows)
    print("\n=== MISMATCHES ===")
    print("\n".join(mismatches) if mismatches else "OK! No tag mismatches.")

main()