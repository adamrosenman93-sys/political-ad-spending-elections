"""Download The Downballot's presidential results by congressional district.

One public Google Sheet per set of district lines. We export the main results tab of each
sheet as CSV and store it under data/raw/downballot/<cycle>/.
Page: https://www.the-downballot.com/data  (section "Presidential results by congressional district")

If Google refuses the CSV export, this script stops with an error. In that case download the
sheets by hand into data/raw/downballot/<cycle>/ using the same file names.
"""

from helpers import RAW_DIR, already_logged, count_rows, fetch_and_cache, log_download

DOWNBALLOT_DIR = RAW_DIR / "downballot"
EXPORT_URL = "https://docs.google.com/spreadsheets/d/{sheet_id}/export?format=csv&gid={gid}"

# cycle -> (sheet id, gid of the results tab, district lines the sheet is calculated for)
SHEETS = {
    2010: ("1l7W130tPRF6dQ4JoqlQJSJexnEg4rZct-7kwDXqgoLE", 429358610, "2006-2010 lines"),
    2012: ("1xn6nCNM97oFDZ4M-HQgoUT3X4paOiSDsRMSuxbaOBdg", 0, "2012-2014 lines"),
    2014: ("1xn6nCNM97oFDZ4M-HQgoUT3X4paOiSDsRMSuxbaOBdg", 0, "2012-2014 lines (same sheet as 2012)"),
    2016: ("1VfkHtzBTP5gf4jAu8tcVQgsBJ1IDvXEHjuMqYlOgYbA", 0, "2016 lines"),
    2018: ("1zLNAuRqPauss00HDz4XbTH2HqsCzMe0pR8QmD1K8jk8", 0, "2018 lines"),
    2020: ("1XbUXnI9OyfAuhP5P3vWtMuGc5UJlrhXbzZo3AwMuHtk", 0, "2020 lines"),
    2022: ("1CKngqOp8fzU22JOlypoxNsxL6KSAH920Whc-rd7ebuM", 1871835782, "2022 lines"),
    2024: ("1eZfaFI-c-PFOoKx1-zZA2MP0_dxRq_LVK0re3BOQqy0", 620838163, "2024 lines (Percentages tab)"),
}


def collect_cycle(cycle):
    sheet_id, gid, _lines = SHEETS[cycle]
    url = EXPORT_URL.format(sheet_id=sheet_id, gid=gid)
    file_name = f"downballot_president_{cycle}.csv"
    path, downloaded = fetch_and_cache(url, DOWNBALLOT_DIR / str(cycle), file_name)

    # A private or blocked sheet returns an HTML page instead of CSV
    start = path.read_bytes()[:200].lower()
    if b"<!doctype html" in start or b"<html" in start:
        path.unlink()
        raise RuntimeError(f"Google returned HTML for {file_name}; download this sheet by hand.")

    if downloaded or not already_logged("downballot", file_name):
        # Rows include the title lines at the top of each sheet (cleaned in Phase 2)
        rows = count_rows(path, "csv")
        log_download("downballot", file_name, cycle, url, path, rows)
        print(f"  {file_name}: {rows:,} rows (all lines, incl. title/header lines)")


def main():
    print("The Downballot")
    for cycle in SHEETS:
        collect_cycle(cycle)


if __name__ == "__main__":
    main()
