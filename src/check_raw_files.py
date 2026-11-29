"""Load every raw file with pandas and compare its row count to data/download_log.csv.

This is the Phase 1 check that the raw files are readable. Nothing is cleaned or saved:
all columns are read as text (dtype=str) so pandas does not guess types.
Each file is loaded one at a time and then dropped, so memory stays small.

Run:  python src/check_raw_files.py
"""

import json
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "data" / "raw"
LOG_PATH = PROJECT_ROOT / "data" / "download_log.csv"
CYCLES = [2010, 2012, 2014, 2016, 2018, 2020, 2022, 2024]


def read_fec_pipe(table, cycle):
    """FEC pipe-delimited file: no header row, so take column names from the header file."""
    header_path = RAW_DIR / "fec" / "headers" / f"fec_{table}_header.csv"
    columns = header_path.read_text(encoding="utf-8").strip().split(",")
    if table == "oppexp":
        columns.append("trailing_empty")  # every oppexp line ends with an extra "|"
    path = RAW_DIR / "fec" / str(cycle) / f"fec_{table}_{cycle}.txt"
    # quoting=3 means "no quoting": FEC names contain stray double quotes
    return pd.read_csv(path, sep="|", header=None, names=columns, dtype=str,
                       quoting=3, keep_default_na=False)


def read_fec_indexp(cycle):
    path = RAW_DIR / "fec" / str(cycle) / f"fec_indexp_{cycle}.csv"
    return pd.read_csv(path, dtype=str, keep_default_na=False)


def read_mit(file_name):
    path = RAW_DIR / "mit" / "all" / file_name
    # Check the header line for the delimiter: the House file is named .tab but uses commas
    first_line = path.read_text(encoding="utf-8-sig").split("\n", 1)[0]
    sep = "\t" if first_line.count("\t") > first_line.count(",") else ","
    return pd.read_csv(path, sep=sep, dtype=str, keep_default_na=False)


def read_downballot(cycle):
    # No usable header: the sheets start with title lines, so keep every line as a row
    path = RAW_DIR / "downballot" / str(cycle) / f"downballot_president_{cycle}.csv"
    return pd.read_csv(path, header=None, dtype=str, keep_default_na=False)


def read_openfec(cycle):
    """Stack the 'results' of every cached API page for one cycle."""
    pages = sorted((RAW_DIR / "openfec" / str(cycle)).glob("openfec_reports_q2_*_p[0-9][0-9][0-9].json"))
    frames = [pd.DataFrame(json.loads(p.read_text(encoding="utf-8"))["results"]) for p in pages]
    return pd.concat(frames, ignore_index=True) if frames else None


def main():
    log = pd.read_csv(LOG_PATH)
    expected = {(row.source, row.file): row.row_count for row in log.itertuples()}
    results = []

    def check(source, file_name, df):
        want = expected.get((source, file_name))
        status = "OK" if len(df) == want else f"MISMATCH (log says {want})"
        results.append((source, file_name, len(df), df.shape[1], status))

    for table in ["weball", "cn", "cm", "ccl", "oppexp"]:
        for cycle in CYCLES:
            check("fec", f"fec_{table}_{cycle}.txt", read_fec_pipe(table, cycle))
    for cycle in CYCLES:
        check("fec", f"fec_indexp_{cycle}.csv", read_fec_indexp(cycle))
        check("downballot", f"downballot_president_{cycle}.csv", read_downballot(cycle))

    for file_name in ["mit_house_all.tab", "mit_senate_all.csv", "mit_president_all.csv"]:
        if (RAW_DIR / "mit" / "all" / file_name).exists():
            check("mit", file_name, read_mit(file_name))
        else:
            results.append(("mit", file_name, 0, 0, "MISSING (not downloaded)"))

    for cycle in CYCLES:
        df = read_openfec(cycle)
        if df is None:
            results.append(("openfec", f"cycle {cycle}", 0, 0, "MISSING (not downloaded)"))
        else:
            pages = len(list((RAW_DIR / "openfec" / str(cycle)).glob("*_p[0-9][0-9][0-9].json")))
            check("openfec", f"openfec_reports_q2_{cycle}_p001-p{pages:03d}.json", df)

    summary = pd.DataFrame(results, columns=["source", "file", "rows", "columns", "status"])
    print(summary.to_string(index=False))
    print("\nFiles not OK:", int((summary["status"] != "OK").sum()), "of", len(summary))


if __name__ == "__main__":
    main()
