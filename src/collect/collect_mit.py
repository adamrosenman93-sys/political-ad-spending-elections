"""Download the MIT Election Data and Science Lab files from Harvard Dataverse.

U.S. House 1976-2024      DOI 10.7910/DVN/IG0UN2
U.S. Senate (statewide)   DOI 10.7910/DVN/PEJ5QU
U.S. President by state   DOI 10.7910/DVN/42MVDX

Files are stored under data/raw/mit/all/ (each file covers all years, not one cycle).

The House data file is behind a Dataverse "guestbook" form that the download API refuses
without a name and email. If the script cannot fetch it, download it by hand from
https://doi.org/10.7910/DVN/IG0UN2 and save it as data/raw/mit/all/mit_house_all.tab,
then run this script again so it gets logged.
"""

import requests

from helpers import RAW_DIR, already_logged, count_rows, fetch_and_cache, log_download

MIT_DIR = RAW_DIR / "mit" / "all"
ACCESS_URL = "https://dataverse.harvard.edu/api/access/datafile/{file_id}"

# table -> (Dataverse file id, local file name, extra query string).
# format=original gives the file as the authors uploaded it (CSV) instead of Dataverse's .tab copy.
DATA_FILES = {
    "house": (13592823, "mit_house_all.tab", ""),
    "senate": (13887039, "mit_senate_all.csv", "?format=original"),
    "president": (13887042, "mit_president_all.csv", "?format=original"),
}

# Codebooks are small markdown files that describe each column (kept as documentation)
CODEBOOKS = {
    "house": (12066703, "mit_codebook_house_all.md"),
    "senate": (6708560, "mit_codebook_senate_all.md"),
    "president": (7241480, "mit_codebook_president_all.md"),
}


def collect_data_file(table):
    file_id, file_name, query = DATA_FILES[table]
    url = ACCESS_URL.format(file_id=file_id) + query
    try:
        path, downloaded = fetch_and_cache(url, MIT_DIR, file_name)
    except requests.HTTPError as err:
        print(f"  MISSING {file_name}: {err}")
        return
    if downloaded or not already_logged("mit", file_name):
        rows = count_rows(path, "csv", header_lines=1)
        log_download("mit", file_name, "all", url, path, rows)
        print(f"  {file_name}: {rows:,} rows")


def collect_codebook(table):
    file_id, file_name = CODEBOOKS[table]
    url = ACCESS_URL.format(file_id=file_id)
    try:
        path, downloaded = fetch_and_cache(url, MIT_DIR, file_name)
    except requests.HTTPError as err:
        print(f"  MISSING {file_name}: {err}")  # the House codebook is behind the same guestbook
        return
    if downloaded or not already_logged("mit", file_name):
        log_download("mit", file_name, "all", url, path, count_rows(path, "lines"))


def collect_house_by_hand():
    """If the House file was saved by hand, log it (the API route is blocked)."""
    path = MIT_DIR / DATA_FILES["house"][1]
    if path.exists() and not already_logged("mit", path.name):
        rows = count_rows(path, "csv", header_lines=1)
        log_download("mit", path.name, "all", "https://doi.org/10.7910/DVN/IG0UN2 (manual download)",
                     path, rows)
        print(f"  {path.name}: {rows:,} rows (manual download)")


def main():
    print("MIT Election Lab")
    collect_house_by_hand()
    for table in DATA_FILES:
        collect_data_file(table)
        collect_codebook(table)


if __name__ == "__main__":
    main()
