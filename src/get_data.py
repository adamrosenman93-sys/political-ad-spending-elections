"""Set up data/raw/ so the notebook can run.

1. Download the raw FEC, OpenFEC and MIT files (one zip attached to this repository's release).
2. Unzip the FEC bulk files (the collection script does this and downloads nothing it already has).
3. Download The Downballot's spreadsheets from their own Google Sheets (not redistributed here).

Run from the project folder:  python src/get_data.py
No API key is needed.
"""

import subprocess
import sys
import zipfile
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent / "collect"))
from helpers import PROJECT_ROOT, fetch_and_cache

DATA_URL = ("https://github.com/adamrosenman93-sys/political-ad-spending-elections/"
            "releases/download/data-v1/raw_data.zip")
DATA_DIR = PROJECT_ROOT / "data"


def main():
    print("Downloading the raw data (about 450 MB)")
    zip_path, _ = fetch_and_cache(DATA_URL, DATA_DIR, "raw_data.zip")
    print("Unpacking")
    with zipfile.ZipFile(zip_path) as zf:
        zf.extractall(DATA_DIR)

    for script in ["collect_fec.py", "collect_downballot.py"]:
        subprocess.run([sys.executable, str(PROJECT_ROOT / "src" / "collect" / script)], check=True)
    print("Done. Open notebooks/main.ipynb and run all cells.")


if __name__ == "__main__":
    main()
