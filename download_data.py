"""Download the UCI Bank Marketing dataset used by this project.

Source (verified 2026-12-08, no login required):
    https://archive.ics.uci.edu/static/public/222/bank+marketing.zip
    UCI Machine Learning Repository, dataset 222, "Bank Marketing".
    DOI: 10.24432/C5K306. Licence: CC BY 4.0.
    Creators: Sergio Moro, Paulo Rita and Paulo Cortez (2014).

The zip contains bank-additional.zip, which contains
bank-additional/bank-additional-full.csv (41,188 rows, 21 columns,
semicolon-separated). That file is extracted to
data/raw/bank-additional-full.csv.

Usage:
    python download_data.py
"""
import io
import urllib.request
import zipfile
from pathlib import Path

URL = "https://archive.ics.uci.edu/static/public/222/bank+marketing.zip"
OUT = Path(__file__).resolve().parent / "data" / "raw" / "bank-additional-full.csv"
INNER = "bank-additional/bank-additional-full.csv"


def main() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    print(f"Downloading {URL}")
    with urllib.request.urlopen(URL) as resp:
        outer = zipfile.ZipFile(io.BytesIO(resp.read()))
    inner = zipfile.ZipFile(io.BytesIO(outer.read("bank-additional.zip")))
    data = inner.read(INNER)
    OUT.write_bytes(data)
    print(f"Saved {OUT} ({OUT.stat().st_size / 1e6:.2f} MB)")
    print(f"Lines (including header): {sum(1 for _ in open(OUT, encoding='utf-8')):,}")


if __name__ == "__main__":
    main()
