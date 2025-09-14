"""Batch-generate QR codes for card URLs listed in a CSV file."""

import os

import pandas as pd
import segno

# Name and path to file with URLs
CSV_FILE = "foursouls_card_links.csv"
OUTPUT_DIR = "qr_for_print"


def generate_qr_codes(csv_file: str = CSV_FILE, output_dir: str = OUTPUT_DIR) -> None:
    """Generate QR codes for each row in the CSV file.

    The CSV must contain columns: 'url' and 'name'.
    """
    os.makedirs(output_dir, exist_ok=True)

    # parse_links.py writes comma-separated CSV, so use the default delimiter
    df = pd.read_csv(csv_file)

    for _, row in df.iterrows():
        url = str(row["url"]).strip()
        name = str(row["name"]).strip()
        if not url:
            continue  # skip empty
        filename = os.path.join(output_dir, f"{name}.png")
        try:
            # Create micro QR, if possible
            qr = segno.make_micro(url)
        except Exception:
            # Create common QR
            qr = segno.make(url)
        qr.save(filename, scale=4)
        print(f"Create QR for {name} ({url}) -> {filename}")

    print(f"Done! All QRs in the folder: {output_dir}")


def main() -> None:
    generate_qr_codes()


if __name__ == "__main__":
    main()
