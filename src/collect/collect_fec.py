"""Download the FEC bulk files for cycles 2010-2024.

Per cycle: all-candidates summary (weball), candidate master (cn), committee master (cm),
candidate-committee linkage (ccl), operating expenditures (oppexp) and independent
expenditures (indexp). Files are stored untouched under data/raw/fec/<cycle>/.
Re-running skips anything already downloaded.

Source page: https://www.fec.gov/data/browse-data/?tab=bulk-data
"""

import shutil
import zipfile

from helpers import RAW_DIR, already_logged, count_rows, fetch_and_cache, log_download

CYCLES = [2010, 2012, 2014, 2016, 2018, 2020, 2022, 2024]
BASE_URL = "https://www.fec.gov/files/bulk-downloads"
FEC_DIR = RAW_DIR / "fec"

# table name -> FEC file prefix. These are zipped, pipe-delimited files with no header row.
ZIPPED_TABLES = {
    "weball": "weball",
    "cn": "cn",
    "cm": "cm",
    "ccl": "ccl",
    "oppexp": "oppexp",
}

# Header files published by FEC (weball has none; see write_weball_header below)
HEADER_URL = BASE_URL + "/data_dictionaries/{table}_header_file.csv"
HEADER_TABLES = ["cn", "cm", "ccl", "oppexp"]

# FEC does not publish a header file for the all-candidates summary. These are the 30 fields
# in the order given on https://www.fec.gov/campaign-finance-data/all-candidates-file-description/
# (we checked that the 2018 file has exactly 30 pipe-separated columns and the values line up).
WEBALL_COLUMNS = [
    "CAND_ID", "CAND_NAME", "CAND_ICI", "PTY_CD", "CAND_PTY_AFFILIATION", "TTL_RECEIPTS",
    "TRANS_FROM_AUTH", "TTL_DISB", "TRANS_TO_AUTH", "COH_BOP", "COH_COP", "CAND_CONTRIB",
    "CAND_LOANS", "OTHER_LOANS", "CAND_LOAN_REPAY", "OTHER_LOAN_REPAY", "DEBTS_OWED_BY",
    "TTL_INDIV_CONTRIB", "CAND_OFFICE_ST", "CAND_OFFICE_DISTRICT", "SPEC_ELECTION",
    "PRIM_ELECTION", "RUN_ELECTION", "GEN_ELECTION", "GEN_ELECTION_PRECENT",
    "OTHER_POL_CMTE_CONTRIB", "POL_PTY_CONTRIB", "CVG_END_DT", "INDIV_REFUNDS", "CMTE_REFUNDS",
]


def collect_headers():
    """Download the FEC header files (one per table, same for all cycles)."""
    header_dir = FEC_DIR / "headers"
    for table in HEADER_TABLES:
        url = HEADER_URL.format(table=table)
        file_name = f"fec_{table}_header.csv"
        path, downloaded = fetch_and_cache(url, header_dir, file_name)
        if downloaded or not already_logged("fec", file_name):
            log_download("fec", file_name, "all", url, path, count_rows(path, "lines"))

    # Hand-written header for weball (not published by FEC)
    weball_path = header_dir / "fec_weball_header.csv"
    if not weball_path.exists():
        weball_path.write_text(",".join(WEBALL_COLUMNS) + "\n", encoding="utf-8")
        log_download("fec", weball_path.name, "all", "hand-written from FEC file description page",
                     weball_path, 1)


def collect_zipped_table(table, prefix, cycle):
    """Download one zipped pipe-delimited table for one cycle and unzip it."""
    cycle_dir = FEC_DIR / str(cycle)
    short_year = str(cycle)[2:]
    url = f"{BASE_URL}/{cycle}/{prefix}{short_year}.zip"
    zip_name = f"fec_{table}_{cycle}.zip"
    txt_name = f"fec_{table}_{cycle}.txt"

    zip_path, downloaded = fetch_and_cache(url, cycle_dir, zip_name)
    txt_path = cycle_dir / txt_name

    # Unzip once: each FEC zip holds a single text file, which we rename to our convention
    if not txt_path.exists():
        with zipfile.ZipFile(zip_path) as zf:
            member = zf.namelist()
            assert len(member) == 1, f"{zip_name} holds {member}"
            with zf.open(member[0]) as src, open(txt_path, "wb") as dst:
                shutil.copyfileobj(src, dst)
        downloaded = True

    if downloaded or not already_logged("fec", txt_name):
        rows = count_rows(txt_path, "lines")
        log_download("fec", txt_name, cycle, url, txt_path, rows)
        print(f"  {txt_name}: {rows:,} rows")


def collect_independent_expenditures(cycle):
    """Download the independent expenditures CSV (it ships with its own header row)."""
    url = f"{BASE_URL}/{cycle}/independent_expenditure_{cycle}.csv"
    file_name = f"fec_indexp_{cycle}.csv"
    path, downloaded = fetch_and_cache(url, FEC_DIR / str(cycle), file_name)
    if downloaded or not already_logged("fec", file_name):
        rows = count_rows(path, "csv", header_lines=1)
        log_download("fec", file_name, cycle, url, path, rows)
        print(f"  {file_name}: {rows:,} rows")


def main():
    collect_headers()
    for cycle in CYCLES:
        print(f"FEC cycle {cycle}")
        for table, prefix in ZIPPED_TABLES.items():
            collect_zipped_table(table, prefix, cycle)
        collect_independent_expenditures(cycle)


if __name__ == "__main__":
    main()
