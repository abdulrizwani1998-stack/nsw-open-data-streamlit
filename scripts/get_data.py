"""Download ABS Labour Force state/territory tables into ./data/raw.

Source: Australian Bureau of Statistics — Labour Force, Australia (6202.0),
Table 10 workbook (62020010.xlsx): labour force status by state and territory.

Usage
-----
    py -3.11 scripts/get_data.py
"""
from __future__ import annotations

import re
import sys
from pathlib import Path
from urllib.parse import urljoin

import requests

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "data" / "raw"
TARGET_NAME = "62020010.xlsx"
LATEST_RELEASE_URL = (
    "https://www.abs.gov.au/statistics/labour/employment-and-unemployment/"
    "labour-force-australia/latest-release"
)
USER_AGENT = "nsw-open-data-streamlit/1.0 (portfolio; educational use)"


def find_table10_link(html: str) -> str | None:
    pattern = re.compile(r'href="([^"]*62020010\.xlsx)"', re.IGNORECASE)
    match = pattern.search(html)
    return match.group(1) if match else None


def main() -> int:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    out_path = RAW_DIR / TARGET_NAME
    if out_path.exists():
        print(f"Raw file already present: {out_path.name}")
        return 0

    headers = {"User-Agent": USER_AGENT}
    page = requests.get(LATEST_RELEASE_URL, headers=headers, timeout=60)
    page.raise_for_status()

    link = find_table10_link(page.text)
    if not link:
        print("Could not find 62020010.xlsx on the ABS page.", file=sys.stderr)
        return 1

    file_url = urljoin(LATEST_RELEASE_URL, link)
    print(f"Downloading: {file_url}")
    response = requests.get(file_url, headers=headers, timeout=120)
    response.raise_for_status()
    out_path.write_bytes(response.content)
    print(f"Saved {out_path} ({len(response.content):,} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
