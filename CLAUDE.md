# Project: Does Political Ad Spending Win Elections?

CS 439 (Intro to Data Science) final project. Final report due Dec 9, 2026.

## What the project is

Measure how campaign spending, and advertising spending in particular, relates to vote share in
U.S. House and Senate general elections from 2010 to 2024, after accounting for pre-existing
advantages (district partisanship, incumbency, prior results). Data comes from FEC filings,
MIT election results and district-level presidential results.

## How we work

The project runs in phases. **Work only on the current phase.** Do not start later phases, even if
they look quick or obvious. When the current phase is done, stop, report back, and wait for me to
update this file before continuing.

| Phase | Steps | Status |
|---|---|---|
| 1 | Data collection and raw storage | **CURRENT** |
| 2 | Integration and cleaning | Later |
| 3 | Feature engineering and exploratory analysis | Later |
| 4 | Models (regressions, fixed effects, falsification test, Random Forest, XGBoost) and evaluation | Later |
| 5 | Extensions, only if time allows | Later |

## Phase 1: Data collection and raw storage (current)

Goal: every raw file downloaded, stored untouched, loaded into PostgreSQL staging tables, and
documented. No cleaning, merging, filtering of rows or analysis in this phase.

### Sources to collect

1. **FEC bulk files, cycles 2010, 2012, 2014, 2016, 2018, 2020, 2022, 2024.**
   Start from the FEC bulk data page (https://www.fec.gov/data/browse-data/?tab=bulk-data) and
   confirm the exact file names and URLs there before writing download code. For each cycle:
   - All-candidates summary (candidate totals: receipts, disbursements, incumbent status)
   - Candidate master
   - Committee master
   - Candidate-committee linkage
   - Operating expenditures (large; itemized disbursements with a free-text purpose field)
   - Independent expenditures
   Most bulk files come without headers; download the matching header files from the FEC data
   dictionaries too. Check the delimiter of each file rather than assuming it.
2. **OpenFEC API**: cumulative receipts through June 30 of each election year for House and Senate
   candidate committees (the July quarterly report). Use a report-listing endpoint filtered by
   cycle and report type with pagination, not one request per candidate. Read the API key from
   `.env` (`FEC_API_KEY`). Respect the rate limit (about 1,000 requests/hour) and cache every
   response to disk so nothing is fetched twice.
3. **MIT Election Data and Science Lab** (https://electionlab.mit.edu/data, files on Harvard
   Dataverse): U.S. House results 1976-2024 (DOI 10.7910/DVN/IG0UN2), U.S. Senate results, and
   U.S. President results by state. Check whether statewide Senate results for 2022 and 2024
   exist; if not, note it in the inventory and tell me. Do not substitute another source on your
   own.
4. **The Downballot** (https://www.the-downballot.com/data): presidential results by
   congressional district for the district lines used in each cycle 2010-2024. These are public
   Google Sheets. Try exporting them as CSV; if that does not work, stop and ask me to download
   them by hand into `data/raw/downballot/`.

### Storage rules

- Folder layout:
  ```
  data/raw/<source>/<cycle>/   # files exactly as downloaded; never edit
  data/interim/                # empty for now
  data/processed/              # empty for now
  src/                         # scripts
  ```
- File naming: `<source>_<table>_<cycle>.<ext>`, e.g. `fec_oppexp_2018.txt`.
- PostgreSQL: one staging table per source file (`raw_fec_oppexp`, `raw_mit_house`, ...), loaded
  with `COPY`, all columns kept, plus a `cycle` column where the file is per cycle. No type
  conversions beyond what loading requires.
- Load large files one cycle at a time.
- Scripts: one per source in `src/collect/` (e.g. `collect_fec.py`), plus `src/load_staging.py`.
  Scripts must be re-runnable: skip files already downloaded.
- Log every download in `data/download_log.csv`: source, file, cycle, URL, date pulled, size,
  row count.

### Done when

- All files above are downloaded (or listed as missing with the reason).
- All staging tables are loaded, with row counts that match the raw files.
- `data/README.md` lists each source, its URL, date pulled, and any gaps or oddities found
  (e.g. a cycle with far fewer rows than its neighbors).
- You give me a short summary: what was collected, row counts per table and cycle, gaps, and
  anything that will matter for cleaning in Phase 2.

Then stop.

## Course conventions

The code must reflect what CS 439 teaches. Stay within the topics and tools below.

**Topics covered in class** (FILL IN from this semester's syllabus and lectures. The list below is
from the Fall 2020 syllabus by the same instructor, Prof. Gunawardena; replace it with the current one):
- Python for data science
- Data munging and cleaning
- Data modeling and visualization
- Statistical analysis, linear algebra
- Linear and logistic regression
- Bayesian classification
- Deep learning
- Big data platforms (MapReduce, TensorFlow)

**Libraries and tools used in homework** (FILL IN from the homework and lab assignments, e.g.
pandas, NumPy, Matplotlib, Seaborn, scikit-learn, SQL):
- ...

Rules:
- Use the class's libraries and techniques first. Write plain, readable code a classmate could
  follow: small functions, clear names, a short comment explaining the purpose of each step.
- Before using any library or method that is not on the lists above, stop and ask me. Explain in
  one or two sentences what it does and why the class tools are not enough.
- Every method I approve that goes beyond the class gets a line in `docs/beyond_class.md`: the
  method, why it was needed, and where it is used. I will explain these in the final report.
  Expected entries later: seat fixed effects, Random Forest / XGBoost if not covered in class, SHAP.
- In notebooks, put a short markdown cell before each step saying what it does and which course
  topic it relates to.
- Do not add extra features, tools or analysis I did not ask for.

## General rules

- Python with a virtual environment; list packages in `requirements.txt`
  (expected: requests, pandas, psycopg2 or SQLAlchemy, python-dotenv).
- Ask me before: installing system software (including PostgreSQL), anything that costs money,
  deleting files, or changing the plan above.
- Git: commit code and docs; never commit `data/` or `.env` (add both to `.gitignore`).
- Keep explanations short and tell me when something did not work rather than working around it
  silently.
