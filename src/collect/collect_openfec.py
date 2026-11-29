"""Download House/Senate candidate-committee July quarterly reports from the OpenFEC API.

Uses the report-listing endpoint /v1/reports/house-senate/ filtered by cycle and
report_type=Q2 (July quarterly), 100 reports per page. Every page is saved as JSON under
data/raw/openfec/<cycle>/ and never fetched twice. The API key is read from .env
(FEC_API_KEY) and is never written to the log or the file names.

Rate limit is about 1,000 requests/hour, so we wait 4 seconds between real requests.
"""

import json
import os
import time

import requests
from dotenv import load_dotenv

from helpers import PROJECT_ROOT, RAW_DIR, already_logged, fetch_and_cache, log_download

CYCLES = [2010, 2012, 2014, 2016, 2018, 2020, 2022, 2024]
API_URL = "https://api.open.fec.gov/v1/reports/house-senate/"
OPENFEC_DIR = RAW_DIR / "openfec"
PER_PAGE = 100
SECONDS_BETWEEN_REQUESTS = 4  # 3600 / 4 = 900 requests per hour, under the limit


def fetch_page(cycle, page, api_key):
    """Fetch (or reuse) one page of reports. Returns (path, downloaded)."""
    params = {
        "cycle": cycle,
        "report_type": "Q2",
        "per_page": PER_PAGE,
        "page": page,
        # Must be a field that is unique per filing. Sorting by a field with ties (like
        # coverage_end_date) makes page-based paging repeat some reports and skip others.
        "sort": "beginning_image_number",
        "api_key": api_key,
    }
    file_name = f"openfec_reports_q2_{cycle}_p{page:03d}.json"
    for attempt in range(5):
        try:
            path, downloaded = fetch_and_cache(API_URL, OPENFEC_DIR / str(cycle), file_name,
                                               params=params)
            if downloaded:
                time.sleep(SECONDS_BETWEEN_REQUESTS)
            return path, downloaded
        except requests.HTTPError as err:
            if err.response is not None and err.response.status_code == 429:
                print("  rate limited, waiting 10 minutes")
                time.sleep(600)
            else:
                raise
    raise RuntimeError(f"Gave up on {file_name} after repeated rate limiting")


def collect_cycle(cycle, api_key):
    """Download every page for one cycle, then log the cycle as a whole."""
    path, _ = fetch_page(cycle, 1, api_key)
    pagination = json.loads(path.read_text(encoding="utf-8"))["pagination"]
    pages, expected = pagination["pages"], pagination["count"]

    for page in range(2, pages + 1):
        fetch_page(cycle, page, api_key)

    # Count reports across all pages; the total should match what the API said it had
    rows = 0
    size = 0
    image_numbers = []
    whole_records = []
    for page in range(1, pages + 1):
        page_path = OPENFEC_DIR / str(cycle) / f"openfec_reports_q2_{cycle}_p{page:03d}.json"
        results = json.loads(page_path.read_text(encoding="utf-8"))["results"]
        rows += len(results)
        image_numbers += [r["beginning_image_number"] for r in results]
        whole_records += [json.dumps(r, sort_keys=True) for r in results]
        size += page_path.stat().st_size

    # Unstable paging scatters repeats of the same report across pages. The API itself also
    # lists a few reports on several adjacent rows (amendment chains); those are source data.
    last_seen = {}
    scattered, adjacent = 0, 0
    for position, record in enumerate(whole_records):
        if record in last_seen:
            if position - last_seen[record] <= 3:
                adjacent += 1
            else:
                scattered += 1
        last_seen[record] = position
    if scattered:
        raise RuntimeError(f"Cycle {cycle}: {scattered} reports returned again on a later page. "
                           "Paging is unstable; do not use these pages.")
    if adjacent:
        print(f"  note: {adjacent} identical row(s) listed next to each other by the API (kept)")
    # A repeated image number with different content is a quirk of the source data; just report it
    same_image = len(image_numbers) - len(set(image_numbers))
    if same_image:
        print(f"  note: {same_image} report(s) share an image number with another (kept as is)")

    label = f"openfec_reports_q2_{cycle}_p001-p{pages:03d}.json"
    if not already_logged("openfec", label):
        # One log line per cycle: size is the total of all page files
        log_download("openfec", label, cycle, f"{API_URL}?cycle={cycle}&report_type=Q2",
                     path, rows, size_bytes=size)
    print(f"  cycle {cycle}: {pages} pages, {rows:,} reports (API says {expected:,})")


def main():
    load_dotenv(PROJECT_ROOT / ".env")
    api_key = os.getenv("FEC_API_KEY")
    if not api_key:
        raise SystemExit("FEC_API_KEY is missing. Add it to .env (see .env.example) and re-run.")
    print("OpenFEC")
    for cycle in CYCLES:
        collect_cycle(cycle, api_key)


if __name__ == "__main__":
    main()
