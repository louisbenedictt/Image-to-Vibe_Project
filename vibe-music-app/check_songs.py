import csv  # Module to read and process CSV files
from pathlib import Path  # Module to handle file and folder paths cleanly

# Get the exact location where this check_songs.py file is located
GET_LOCATION = Path(__file__).parent

# Providing the energy requirements for each of the vibes
ENERGY_RANGES = {
    "nature": {"energy": (0.0, 0.35)},
    "rainy": {"energy": (0.35, 0.60)},
    "sunset": {"energy": (0.60, 0.85)},
    "party": {"energy": (0.85, 1.0)},
}

# List of mandatory column headers that must exist in songs.csv
HEADERS = ["title", "artist", "youtube_link", "vibes", "energy"]

# Make sure that a text string can be safely converted into a number
def is_number(text):
    # Replace none with an empty string and remove the spaces from the first and last words
    s = (text or "").strip()
    # Getting the first character
    # If the first character have '+' or '-' then remove it before checking digits
    if s[:1] in "+-":
        s = s[1:]
    # Allow at most one decimal point and check if all remaining characters are digits
    return s.replace(".", "", 1).isdigit()


# Suggest matching vibe tags based on a song's numeric energy range
def suggest_tags(energy):
    # Add empty list to store matching vibe names
    tags = []
    # Loop through each vibe category in ENERGY_RANGES
    for vibe in ENERGY_RANGES:
        # Check the minimum (low) and maximum (high) energy limits
        low, high = ENERGY_RANGES[vibe]["energy"]
        # If the song's energy within the range, add the vibe to the list
        if low <= energy <= high:
            tags.append(vibe)
    # Return all suggested vibe tags
    return tags


# Validate CSV headers, row values and minimum 12 songs per vibe
def validate_rows(rows):
    # Directly stop the program if the CSV file contains no data rows
    if not rows:
        return ["CSV file is empty."]

    # Loop through HEADERS to ensure none are missing from it
    for col in HEADERS:
        # Check if the column name exists in the first row's dictionary keys
        if col not in rows[0]:
            return [f"Missing column: {col}"]

    # Create a list to collect all validation error messages
    errors = []
    # Initialize song counters for each vibes
    counts = {"party": 0, "sunset": 0, "nature": 0, "rainy": 0}

    # Loop through every song row, starting index at 2 to match Excel/CSV line numbers
    for i, row in enumerate(rows, start=2):
        # Remove extra spaces around the song title
        title = row["title"].strip()
        # Check if title, artist, or youtube_link is empty
        if not title or not row["artist"].strip() or not row["youtube_link"].strip():
            errors.append(f"Row {i}: empty title, artist, or youtube_link.")

        # Check if energy is NOT a valid number or outside the range
        if not is_number(row["energy"]) or not (0 <= float(row["energy"]) <= 1):
            errors.append(f"Row {i} ({title}): energy must be a number between 0-1.")

        # Flag to track whether this row contains at least one valid vibe tag
        valid_vibe = False
        # Split multiple vibes separated by semicolons (;) and check each one
        for item in row["vibes"].split(";"):
            # Delete whitespace around the vibe tag
            vibe = item.strip()
            # If the vibe is valid then increment its counter and mark valid_vibe as true
            if vibe in counts:
                counts[vibe] += 1
                valid_vibe = True
            # Else if the tag is not blank then record it as an unrecognized vibe error
            elif vibe != "":
                errors.append(f"Row {i} ({title}): invalid vibe '{vibe}'.")

        # If no valid vibe was found in this row then report that the vibes field is empty
        if not valid_vibe:
            errors.append(f"Row {i} ({title}): vibes is empty.")

    # After checking all rows then loop through the vibe counters
    for vibe in counts:
        # Ensure every vibe has at least 12 songs
        if counts[vibe] < 12:
            errors.append(f"Vibe '{vibe}' only has {counts[vibe]} songs (min 12).")

    # Return all collected validation errors (empty list means all rows passed)
    return errors

# Find songs whose assigned vibe tags differ from the energy-based suggestions
def report_mismatches(rows):
    # Create a list to store mismatch warnings
    mismatches = []
    # Loop through each row with its corresponding CSV line number
    for i, row in enumerate(rows, start=2):
        # Skip this row if energy is not a valid number (already caught in validate_rows)
        if not is_number(row["energy"]):
            continue

        # Collect the song's current vibe tags from the CSV into a clean list
        current = []
        # Split the vibes string by semicolon
        for item in row["vibes"].split(";"):
            # Only append non empty tags after deleting whitespace
            if item.strip():
                current.append(item.strip())

        # Calculate the expected vibe tags based on the song's energy score
        suggested = suggest_tags(float(row["energy"]))
        # Sort both lists before comparing so tag order does not cause false mismatches
        if sorted(current) != sorted(suggested):
            mismatches.append(f"Row {i} ({row['title']}): '{row['vibes']}' != {suggested}")

    # Return all detected tag mismatches
    return mismatches


# Main function to read songs.csv and print validation and mismatch reports
def main():
    # Use songs/songs.csv if the songs subfolder exists; otherwise use songs.csv in GET_LOCATION
    csv_path = GET_LOCATION / "songs" / "songs.csv" if (GET_LOCATION / "songs" / "songs.csv").exists() else GET_LOCATION / "songs.csv"
    # Open the CSV file with utf-8-sig encoding to handle Excel Byte Order Mark characters safely
    f = open(csv_path, encoding="utf-8-sig")
    # Convert the CSV rows into a list of dictionaries keyed by column headers
    rows = list(csv.DictReader(f))
    # Close the file after reading all the data
    f.close()

    # Run validation checks and print either all errors or an OK message
    errors = validate_rows(rows)
    print("VALIDATION: ")
    print("\n".join(errors) if errors else "OK! All rows are valid.")

    # Run mismatch checks and print either all mismatches or an OK message
    mismatches = report_mismatches(rows)
    print("\nMISMATCHES: ")
    print("\n".join(mismatches) if mismatches else "OK! No tag mismatches.")


# Run the main function when this script is executed
main()