import csv
import sys
from pathlib import Path

sys.path.append(".")

#
if Path("config.py").exists():
    from config import TAG_RANGES
else:
    TAG_RANGES = {
        "party": {"energy": (0.70, 1.0), "valence": (0.50, 1.0)},
        "sunset": {"energy": (0.40, 0.70), "valence": (0.50, 1.0)},
        "nature": {"energy": (0.0, 0.45), "valence": (0.40, 1.0)},
        "rainy": {"energy": (0.0, 0.50), "valence": (0.0, 0.40)},
    }

REQUIRED_COLS = ["title", "artist", "vibes", "energy", "valence", "link", "feature_source"]

#
def is_number(text):
    if text is None:
        return False
    s = text.strip()
    if s.startswith("-") or s.startswith("+"):
        s = s[1:]
    return s.replace(".", "", 1).isdigit()

#
def suggest_tags(energy, valence):
    tags = []
    for vibe in TAG_RANGES:
        e_min, e_max = TAG_RANGES[vibe]["energy"]
        v_min, v_max = TAG_RANGES[vibe]["valence"]
        if e_min <= energy <= e_max and v_min <= valence <= v_max:
            tags.append(vibe)
    return tags

#
def validate_rows(rows):
    if len(rows) == 0:
        return ["CSV file is empty."]

    for col in REQUIRED_COLS:
        if col not in rows[0]:
            return [f"Missing column: {col}"]

    errors = []
    counts = {"party": 0, "sunset": 0, "nature": 0, "rainy": 0}
    row_num = 2

    for row in rows:
        title = row["title"].strip()
        if title == "" or row["artist"].strip() == "" or row["link"].strip() == "":
            errors.append(f"Row {row_num}: empty title, artist, or link.")

        if is_number(row["energy"]) and is_number(row["valence"]):
            e = float(row["energy"])
            v = float(row["valence"])
            if e < 0 or e > 1 or v < 0 or v > 1:
                errors.append(f"Row {row_num} ({title}): energy/valence must be 0-1.")
        else:
            errors.append(f"Row {row_num} ({title}): energy/valence must be numbers.")

        has_vibe = False
        for item in row["vibes"].split(";"):
            vibe = item.strip()
            if vibe != "":
                has_vibe = True
                if vibe in counts:
                    counts[vibe] = counts[vibe] + 1
                else:
                    errors.append(f"Row {row_num} ({title}): invalid vibe '{vibe}'.")

        if not has_vibe:
            errors.append(f"Row {row_num} ({title}): vibes is empty.")

        if row["feature_source"].strip() not in ("tool", "manual"):
            errors.append(f"Row {row_num} ({title}): feature_source must be tool or manual.")

        row_num = row_num + 1

    for vibe in counts:
        if counts[vibe] < 12:
            errors.append(f"Vibe '{vibe}' only has {counts[vibe]} songs (min 12).")

    return errors

#
def report_mismatches(rows):
    mismatches = []
    row_num = 2

    for row in rows:
        if not is_number(row["energy"]) or not is_number(row["valence"]):
            row_num = row_num + 1
            continue

        e = float(row["energy"])
        v = float(row["valence"])

        current = []
        for item in row["vibes"].split(";"):
            tag = item.strip()
            if tag != "":
                current.append(tag)

        suggested = suggest_tags(e, v)
        current.sort()
        suggested.sort()

        if current != suggested:
            mismatches.append(f"Row {row_num} ({row['title']}): tag '{row['vibes']}' != suggested {suggested}")

        row_num = row_num + 1

    return mismatches

#
def main():
    csv_path = Path("songs/songs.csv")
    if not csv_path.exists():
        csv_path = Path("songs.csv")

    f = open(csv_path, encoding="utf-8-sig")
    rows = list(csv.DictReader(f))
    f.close()

    print("=== VALIDATION ===")
    errors = validate_rows(rows)
    if len(errors) == 0:
        print("OK! All rows are valid.")
    else:
        for err in errors:
            print(err)

    print("\n=== MISMATCHES ===")
    mismatches = report_mismatches(rows)
    if len(mismatches) == 0:
        print("OK! No tag mismatches.")
    else:
        for m in mismatches:
            print(m)
main()