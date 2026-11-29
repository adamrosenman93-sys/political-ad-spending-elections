"""Shared helpers for the Phase 1 collection scripts.

Contains the `fetch_and_cache` pattern from Lab 1 (download once, then reuse the
cached copy), plus a small download log and row counter.
"""

import csv
from datetime import date
from pathlib import Path

import pandas as pd
import requests

# Project folders (this file lives in src/collect/)
PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = PROJECT_ROOT / "data" / "raw"
LOG_PATH = PROJECT_ROOT / "data" / "download_log.csv"

LOG_COLUMNS = ["source", "file", "cycle", "url", "date_pulled", "size_bytes", "row_count"]
HEADERS = {"User-Agent": "Mozilla/5.0 (CS439 class project)"}


def fetch_and_cache(data_url, data_dir, local_file, timeout=300, params=None):
    """Download data_url into data_dir/local_file once; reuse the file if it exists.

    params (optional) are added to the URL as a query string, e.g. for API requests.
    Returns (path, downloaded) where downloaded is True only if we fetched it now.
    """
    data_dir = Path(data_dir)
    data_dir.mkdir(parents=True, exist_ok=True)
    path = data_dir / local_file

    if path.exists() and path.stat().st_size > 0:
        return path, False

    # Stream to a temporary name so a failed download never leaves a half file behind
    tmp_path = path.with_name(path.name + ".part")
    with requests.get(data_url, headers=HEADERS, params=params, stream=True,
                      timeout=timeout) as response:
        response.raise_for_status()
        with open(tmp_path, "wb") as f:
            for chunk in response.iter_content(chunk_size=1024 * 1024):
                f.write(chunk)
    tmp_path.replace(path)
    return path, True


def count_rows(path, kind, header_lines=0):
    """Count data rows in a text file.

    kind="lines": one record per line (FEC pipe files).
    kind="csv":   parse as CSV so quoted fields containing newlines count once.
    header_lines rows at the top are not counted.
    """
    with open(path, "r", encoding="latin-1", newline="") as f:
        if kind == "lines":
            n = sum(1 for _ in f)
        else:
            n = sum(1 for _ in csv.reader(f))
    return n - header_lines


def already_logged(source, file_name):
    """True if this file already has a line in the download log."""
    if not LOG_PATH.exists():
        return False
    log = pd.read_csv(LOG_PATH)
    return bool(((log["source"] == source) & (log["file"] == file_name)).any())


def log_download(source, file_name, cycle, url, path, row_count, size_bytes=None):
    """Add one line to data/download_log.csv (replacing an older line for the same file).

    size_bytes defaults to the size of `path`; pass it when one log line covers many files.
    """
    new_row = {
        "source": source,
        "file": file_name,
        "cycle": cycle,
        "url": url,
        "date_pulled": date.today().isoformat(),
        "size_bytes": size_bytes if size_bytes is not None else Path(path).stat().st_size,
        "row_count": row_count,
    }
    if LOG_PATH.exists():
        log = pd.read_csv(LOG_PATH)
        log = log[~((log["source"] == source) & (log["file"] == file_name))]
        log = pd.concat([log, pd.DataFrame([new_row])], ignore_index=True)
    else:
        log = pd.DataFrame([new_row], columns=LOG_COLUMNS)
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    log.to_csv(LOG_PATH, index=False)
