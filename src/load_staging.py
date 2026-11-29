"""Load every raw file into a PostgreSQL staging table with COPY.

One staging table per source file type (raw_fec_oppexp, raw_mit_house, ...). Every column is
kept as TEXT (no type conversion), plus a `cycle` column for files that are per cycle.
Cycles are loaded one at a time. Re-running is safe: a cycle whose row count already matches
the raw file is skipped; otherwise it is deleted and loaded again.

Connection settings come from .env: PGHOST, PGPORT, PGDATABASE, PGUSER, PGPASSWORD.
Run:  python src/load_staging.py
"""

import codecs
import csv
import json
import os
import re
import tempfile
from pathlib import Path

import pandas as pd
import psycopg2
from dotenv import load_dotenv
from psycopg2 import sql

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "data" / "raw"
LOG_PATH = PROJECT_ROOT / "data" / "download_log.csv"
CYCLES = [2010, 2012, 2014, 2016, 2018, 2020, 2022, 2024]

# --- Connection -------------------------------------------------------------------------


def connect():
    """Connect to the project database, creating it first if it does not exist."""
    load_dotenv(PROJECT_ROOT / ".env")
    settings = dict(
        host=os.getenv("PGHOST", "localhost"),
        port=os.getenv("PGPORT", "5432"),
        user=os.getenv("PGUSER", "postgres"),
        password=os.getenv("PGPASSWORD"),
    )
    db_name = os.getenv("PGDATABASE", "election_ads")

    admin = psycopg2.connect(dbname="postgres", **settings)
    admin.autocommit = True
    with admin.cursor() as cur:
        cur.execute("SELECT 1 FROM pg_database WHERE datname = %s", (db_name,))
        if cur.fetchone() is None:
            cur.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(db_name)))
    admin.close()

    conn = psycopg2.connect(dbname=db_name, **settings)
    return conn


# --- Small helpers -----------------------------------------------------------------------


def clean_name(name):
    """Turn a header into a safe lowercase column name."""
    name = re.sub(r"[^0-9a-zA-Z]+", "_", name.strip()).strip("_").lower()
    return name if name and not name[0].isdigit() else "c_" + name


def file_encoding(path):
    """Return 'UTF8' if the whole file decodes as UTF-8, otherwise 'LATIN1'."""
    with open(path, "rb") as f:
        decoder = codecs.getincrementaldecoder("utf-8-sig")()
        try:
            while chunk := f.read(1024 * 1024):
                decoder.decode(chunk)
            decoder.decode(b"", final=True)
        except UnicodeDecodeError:
            return "LATIN1"
    return "UTF8"


def sniff_delimiter(path):
    """Look at the header line and decide between tab, comma and pipe."""
    with open(path, "r", encoding="utf-8-sig", errors="replace") as f:
        first_line = f.readline()
    counts = {"\t": first_line.count("\t"), ",": first_line.count(","), "|": first_line.count("|")}
    return max(counts, key=counts.get)


def read_header(path, delimiter):
    """Column names from the first line of a CSV-style file."""
    enc = "utf-8-sig" if file_encoding(path) == "UTF8" else "latin-1"
    with open(path, "r", encoding=enc, newline="") as f:
        names = next(csv.reader(f, delimiter=delimiter))
    columns = [clean_name(n) for n in names]
    assert len(set(columns)) == len(columns), f"Duplicate column names in {path.name}: {columns}"
    return columns


def expected_rows(source, file_name):
    """Row count we recorded in the download log when we downloaded the file."""
    log = pd.read_csv(LOG_PATH)
    match = log[(log["source"] == source) & (log["file"] == file_name)]
    return int(match["row_count"].iloc[0]) if len(match) else None


def table_count(conn, table, cycle=None):
    with conn.cursor() as cur:
        if cycle is None:
            cur.execute(sql.SQL("SELECT count(*) FROM {}").format(sql.Identifier(table)))
        else:
            cur.execute(sql.SQL("SELECT count(*) FROM {} WHERE cycle = %s").format(
                sql.Identifier(table)), (cycle,))
        return cur.fetchone()[0]


def create_table(conn, table, columns, with_cycle, with_line_no=False):
    """Create a staging table with all columns as TEXT."""
    parts = []
    if with_line_no:
        parts.append(sql.SQL("line_no bigint GENERATED ALWAYS AS IDENTITY"))
    if with_cycle:
        parts.append(sql.SQL("cycle integer"))
    parts += [sql.SQL("{} text").format(sql.Identifier(c)) for c in columns]
    with conn.cursor() as cur:
        cur.execute(sql.SQL("CREATE TABLE IF NOT EXISTS {} ({})").format(
            sql.Identifier(table), sql.SQL(", ").join(parts)))
    conn.commit()


def copy_file(conn, table, columns, path, delimiter, has_header, cycle=None):
    """COPY one raw file into a staging table, filling the cycle column if given."""
    options = [
        "FORMAT csv",
        f"DELIMITER {psycopg2.extensions.adapt(delimiter).getquoted().decode()}",
        # FEC pipe files contain stray double quotes, so for them use a quote character that
        # never appears (SOH). Normal CSV files keep the standard quote.
        "QUOTE E'\\x01'" if delimiter == "|" else "QUOTE '\"'",
        f"HEADER {'true' if has_header else 'false'}",
        f"ENCODING '{file_encoding(path)}'",
    ]
    copy_sql = sql.SQL("COPY {} ({}) FROM STDIN WITH ({})").format(
        sql.Identifier(table),
        sql.SQL(", ").join(sql.Identifier(c) for c in columns),
        sql.SQL(", ".join(options)),
    )
    with conn.cursor() as cur:
        if cycle is not None:
            # COPY cannot add a constant column, so set it as the default for this load
            cur.execute(sql.SQL("ALTER TABLE {} ALTER COLUMN cycle SET DEFAULT {}").format(
                sql.Identifier(table), sql.Literal(cycle)))
        with open(path, "rb") as f:
            cur.copy_expert(copy_sql, f)
    conn.commit()


def load_one(conn, table, columns, path, delimiter, has_header, expected, cycle=None,
             with_line_no=False):
    """Load one file unless the table already holds the right number of rows for it."""
    create_table(conn, table, columns, with_cycle=cycle is not None, with_line_no=with_line_no)
    have = table_count(conn, table, cycle)
    if have == expected:
        print(f"  {table} {cycle or ''}: already loaded ({have:,} rows)")
        return have
    if have:
        with conn.cursor() as cur:
            if cycle is None:
                cur.execute(sql.SQL("TRUNCATE {}").format(sql.Identifier(table)))
            else:
                cur.execute(sql.SQL("DELETE FROM {} WHERE cycle = %s").format(
                    sql.Identifier(table)), (cycle,))
        conn.commit()
    copy_file(conn, table, columns, path, delimiter, has_header, cycle)
    loaded = table_count(conn, table, cycle)
    flag = "OK" if loaded == expected else f"MISMATCH (raw file has {expected:,})"
    print(f"  {table} {cycle or ''}: {loaded:,} rows {flag}")
    return loaded


# --- Sources -----------------------------------------------------------------------------


def load_fec(conn):
    header_dir = RAW_DIR / "fec" / "headers"
    tables = ["weball", "cn", "cm", "ccl", "oppexp"]
    for table in tables:
        header_path = header_dir / f"fec_{table}_header.csv"
        columns = [clean_name(c) for c in header_path.read_text(encoding="utf-8").strip().split(",")]
        if table == "oppexp":
            # every oppexp line ends with an extra "|", giving one more field than the header
            columns.append("trailing_empty")
        for cycle in CYCLES:
            file_name = f"fec_{table}_{cycle}.txt"
            path = RAW_DIR / "fec" / str(cycle) / file_name
            load_one(conn, f"raw_fec_{table}", columns, path, "|", False,
                     expected_rows("fec", file_name), cycle)

    # Independent expenditures come with their own header row
    for cycle in CYCLES:
        file_name = f"fec_indexp_{cycle}.csv"
        path = RAW_DIR / "fec" / str(cycle) / file_name
        columns = read_header(path, ",")
        load_one(conn, "raw_fec_indexp", columns, path, ",", True,
                 expected_rows("fec", file_name), cycle)


def load_mit(conn):
    files = {
        "raw_mit_house": "mit_house_all.tab",
        "raw_mit_senate": "mit_senate_all.csv",
        "raw_mit_president": "mit_president_all.csv",
    }
    for table, file_name in files.items():
        path = RAW_DIR / "mit" / "all" / file_name
        if not path.exists():
            print(f"  {table}: SKIPPED, {file_name} is not downloaded yet")
            continue
        delimiter = sniff_delimiter(path)
        columns = read_header(path, delimiter)
        load_one(conn, table, columns, path, delimiter, True, expected_rows("mit", file_name))


def load_downballot(conn):
    # The sheets have different widths, so use generic columns c01..cNN and keep every line
    # (including title lines) in file order via line_no.
    widths = {}
    for cycle in CYCLES:
        path = RAW_DIR / "downballot" / str(cycle) / f"downballot_president_{cycle}.csv"
        with open(path, "r", encoding="utf-8", newline="") as f:
            widths[cycle] = len(next(csv.reader(f)))
    all_columns = [f"c{i:02d}" for i in range(1, max(widths.values()) + 1)]
    for cycle in CYCLES:
        file_name = f"downballot_president_{cycle}.csv"
        path = RAW_DIR / "downballot" / str(cycle) / file_name
        # Use the table's full column list for creation, only this file's columns for COPY
        create_table(conn, "raw_downballot_president", all_columns, True, with_line_no=True)
        load_one(conn, "raw_downballot_president", all_columns[:widths[cycle]], path, ",", False,
                 expected_rows("downballot", file_name), cycle, with_line_no=True)


def flatten_value(value):
    """Convert one JSON value to text for COPY (null stays empty)."""
    if value is None:
        return None
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (dict, list)):
        return json.dumps(value)
    return str(value)


def load_openfec(conn):
    """Flatten the cached API pages of each cycle into a temporary CSV, then COPY it."""
    page_files = {c: sorted((RAW_DIR / "openfec" / str(c)).glob("openfec_reports_q2_*_p*.json"))
                  for c in CYCLES}
    if not any(page_files.values()):
        print("  raw_openfec_reports: SKIPPED, no OpenFEC pages downloaded yet")
        return

    # Columns = every key seen in any report, so no field is dropped
    keys = set()
    for files in page_files.values():
        for path in files:
            for report in json.loads(path.read_text(encoding="utf-8"))["results"]:
                keys.update(report.keys())
    raw_keys = sorted(keys)
    columns = [clean_name(k) for k in raw_keys]
    assert len(set(columns)) == len(columns)

    for cycle in CYCLES:
        files = page_files[cycle]
        if not files:
            continue
        with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, newline="",
                                         encoding="utf-8") as tmp:
            writer = csv.writer(tmp)
            n = 0
            for path in files:
                for report in json.loads(path.read_text(encoding="utf-8"))["results"]:
                    writer.writerow([flatten_value(report.get(k)) for k in raw_keys])
                    n += 1
        try:
            load_one(conn, "raw_openfec_reports", columns, Path(tmp.name), ",", False, n, cycle)
        finally:
            os.unlink(tmp.name)


def main():
    conn = connect()
    print("FEC");        load_fec(conn)
    print("MIT");        load_mit(conn)
    print("Downballot"); load_downballot(conn)
    print("OpenFEC");    load_openfec(conn)
    conn.close()


if __name__ == "__main__":
    main()
