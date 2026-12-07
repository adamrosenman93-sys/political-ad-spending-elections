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
| 1 | Data collection and raw storage | Done |
| 2 | Integration and cleaning | Done |
| 3 | Feature engineering and exploratory analysis | **CURRENT** |
| 4 | Models (regressions, fixed effects, falsification test, Random Forest, XGBoost) and evaluation | Later |
| 5 | Extensions, only if time allows | Later |

## Phase 1: Data collection and raw storage (done)

Goal: every raw file downloaded, stored untouched, checked by loading each one with pandas, and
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
- No database: raw files stay on disk and are read with pandas (`read_csv`). The check script
  loads each file as text (`dtype=str`, no type guessing) and compares its shape to the log.
- Load large files one cycle at a time.
- Scripts: one per source in `src/collect/` (e.g. `collect_fec.py`), plus `src/check_raw_files.py`.
  Scripts must be re-runnable: skip files already downloaded.
- Log every download in `data/download_log.csv`: source, file, cycle, URL, date pulled, size,
  row count.

### Done when

- All files above are downloaded (or listed as missing with the reason).
- Every raw file loads in pandas, with row counts that match the download log.
- `data/README.md` lists each source, its URL, date pulled, and any gaps or oddities found
  (e.g. a cycle with far fewer rows than its neighbors).
- You give me a short summary: what was collected, row counts per table and cycle, gaps, and
  anything that will matter for cleaning in Phase 2.

Then stop.

## Phase 2: Integration and cleaning (current)

Goal: one clean table with one row per candidate per general election (vote share, win/loss, ad
spending, total money, early money, incumbency, district or state partisanship, prior result).
No exploratory analysis, feature engineering or models.

### Rules for what counts

- House and Senate regular general elections, 2010-2024. Exclude special elections. Use the
  November general-election votes, not runoff votes, and flag seats that went to a runoff.
- Outcome: each candidate's share of the two-party (Democrat + Republican) vote.
- Advertising: payments flagged by a keyword list applied to the purpose text. Propose the list
  and wait for my approval before using it.
- Ad payments: count every flagged payment in the cycle dated up to and including Election Day (primary ads included, spending after the vote excluded). Same for independent expenditures.
- Unopposed races: keep them and flag them.
- Independents: exclude every race with a strong independent candidate (not Democrat or Republican, 20% of the vote or more; third parties such as Libertarians do not count). Senate: VT 2012, 2018, 2024; ME 2012, 2018, 2024; AK 2010; FL 2010; KS 2014; UT 2022; NE 2024. List any House races removed.
- Money totals cover the two-year cycle only, for Senate as well as House (a limitation to report).

### Steps

1. Clean MIT election results (outcome).
2. Clean FEC candidate and money tables (incumbency, total spending).
3. Build advertising spending from operating and independent expenditures, one cycle at a time.
4. Early money from the OpenFEC July quarterly reports (latest amendment).
5. Partisanship from The Downballot (House) and MIT President (Senate).
6. Prior result (the incumbent's previous vote share).
7. Merge. List unmatched candidates and report the match rate. Ask before any fuzzy matching.
8. Validate, save to `data/interim/` and `data/processed/`, and document every rule and how many
   rows it removed. Work in notebooks (`notebooks/`).

Then stop.

## Phase 3: Feature engineering and exploratory analysis (later)

Goal: turn the Phase 2 table into model-ready features, and understand the data well enough to
choose and explain the Phase 4 models. No models are fitted in this phase. Work continues in
`notebooks/main.ipynb`, under new "Phase 3" headings.

### Rules

- **Unit of analysis.** Two tables: the candidate-level table from Phase 2 (used for win/loss), and a
  new race-level table with one row per race, with the Democrat's and the Republican's values side by
  side (used for the vote-share model). Save the race table to `data/processed/race_table.csv`.
- **Analysis sample.** Races with both a Democrat and a Republican, one candidate per party, no
  runoff or voided result. Flagged races (`no_major_opponent`, `several_same_party`,
  `went_to_runoff`, `result_voided`) are left out of the analysis sample but kept in the files. Log
  how many races each filter removes.
- **No guessing for missing values.** Do not fill in missing values. Leave rows with missing key
  values out of the analysis sample, log how many, and add a missing-value flag where the gap itself
  may matter (for example, no previous result for an open seat).
- **No leakage.** Phase 3 uses only transformations that do not learn from the data (logs,
  differences, ratios, indicators). Anything that learns from the data, such as scaling, is done in
  Phase 4 after the train/test split.
- **No test set in Phase 3.** Use all cycles, 2010-2024, for the data-quality checks and the
  exploratory analysis. The test set is chosen in Phase 4 (planned: a random 20% of races in each
  cycle, keeping each seat's races together).
- **Dollars.** Money stays in nominal dollars. Do not bring in outside inflation data without asking.
  Cycle effects handle it in Phase 4; state it as a limitation.
- **Close races.** A race is close if the winner's margin is under 10 points (two-party share between
  45% and 55%). Show close races separately in the exploratory analysis, since the project asks about
  close elections.

### Steps

1. **Build the race table.** Pair each race's two candidates and keep the race-level columns
   (outcome, flags, partisanship, cycle, office).
2. **Create features** (each documented in `docs/feature_dictionary.md`: formula, reason, missing
   values):
   - log of each money column (`log1p`), since spending is very skewed;
   - advertising exposure for each side: own ads plus outside ads supporting them, and outside ads
     against their opponent;
   - Democratic minus Republican differences, and the Democrat's share of the two sides' ad dollars;
   - ad spending as a share of total disbursements;
   - incumbency for the race: Democratic incumbent, Republican incumbent, or open seat;
   - partisanship centered at 50%, and the incumbent's previous result (with a missing flag);
   - cycle, presidential year or midterm, and a seat ID (office, state, district) for fixed effects.
3. **Check data quality.** Missing values by cycle and office; zeros and extreme values in spending;
   whether any cycle looks out of line; how many races are lost at each sample filter.
4. **Describe each variable.** Histograms of the outcome and of spending, raw and logged.
5. **Explore relationships** (all cycles): outcome against ad spending difference, partisanship,
   incumbency, and previous result; by office and by cycle; close races against the rest. Also: how
   often the side that spent more on ads won, compared with the side the district's partisanship
   favored.
6. **Check how related the predictors are** with a correlation table and heatmap (own ads, outside
   ads, total spending, and partisanship tend to move together), to inform Phase 4.
7. **Write up the findings** and what they mean for Phase 4: variables to include, ones that overlap,
   transformations that help, and anything surprising.

### Conventions

- Plots: Matplotlib and Seaborn only. Every figure has a title, labeled axes and units, and a
  markdown cell under it saying in plain words what it shows. Save figures to `figures/`.
- Exploratory results describe patterns. They do not claim that ads cause wins.
- Use only class tools. Ask before anything else (for example, statistical test libraries or
  extra packages).

### Done when

- `data/processed/race_table.csv` exists, and every feature is described in
  `docs/feature_dictionary.md`.
- The notebook has the data-quality checks, the plots and the written findings, with a table of rows
  lost at each filter.
- Figures are saved in `figures/` and committed. Data stays out of git.
- You give me a short summary of what was built, what the exploratory analysis showed, and anything
  that should change the Phase 4 plan.

Then stop.

## Course conventions

The code must reflect what CS 439 teaches. Stay within the topics and tools below.

**Topics covered in class (Fall 2026):**
- Python and pandas; data manipulation; grouping and memory optimization
- Text data and NLP
- Data types and visualization
- Matrix foundations; SVD and PCA
- Probability fundamentals; Naive Bayes; decision trees
- Linear regression; gradient descent; regularization
- Classification; logistic regression (binary and multi-class)
- Model complexity, regularization and model selection (train/test splits, validation)
- Unsupervised learning (k-means, k-means++)
- Recommendation systems
- Deep learning (last two weeks; not needed for this project)

**Libraries and tools used in the labs:**
- pandas: `read_csv`, `read_excel`, `loc`/`iloc`, boolean filtering, `groupby`, `value_counts`,
  `merge`/`concat`, `drop`, `rename`, `unstack`, `.str` methods
- NumPy, including `np.linalg` (least squares, SVD, eigenvectors)
- Matplotlib and Seaborn for plots; Bokeh and ipywidgets for interactive plots
- scikit-learn: `train_test_split`, `MinMaxScaler`, `LinearRegression`, `metrics`, datasets
- Standard library: `requests`, `pathlib`, `zipfile`, `json`, `collections.Counter`, `time`, `random`
- Pillow (PIL) for images
- Jupyter notebooks, with markdown cells explaining each step
- The `fetch_and_cache` download helper from Lab 1: download a file once, then reuse the cached copy

**Already approved beyond class** (named in the project proposal; log each in `docs/beyond_class.md`):
- statsmodels, only for regression standard errors and confidence intervals
- `re` (Python's regular expression library), for text cleaning and matching

**How the planned methods map to class:**
- Controls regression: linear regression (class). Use scikit-learn or `np.linalg.lstsq` for fitting;
  statsmodels only to get confidence intervals.
- Seat fixed effects: implement as linear regression with one dummy column per seat
  (`pd.get_dummies`), which stays within class material. Do not use a panel-data library.
- Win/loss model: logistic regression (class).
- Model selection: time-based train/test splits (class).
- Random Forest: builds on decision trees (class), but is not itself covered. Ask before using it.
- XGBoost and SHAP: not covered. Ask before using either.

Rules:
- Use the class's libraries and techniques first. Write plain, readable code a classmate could
  follow: small functions, clear names, a short comment explaining the purpose of each step.
- Before using any library or method that is not on the lists above, stop and ask me. Explain in
  one or two sentences what it does and why the class tools are not enough.
- Every method I approve that goes beyond the class gets a line in `docs/beyond_class.md`: the
  method, why it was needed, and where it is used. I will explain these in the final report.
- Use the `fetch_and_cache` pattern from Lab 1 for every download in Phase 1.
- In notebooks, put a short markdown cell before each step saying what it does and which course
  topic it relates to.
- Do not add extra features, tools or analysis I did not ask for.

## General rules

- Python with a virtual environment; list packages in `requirements.txt`
  (Phase 1 expected: requests, pandas, python-dotenv).
- Ask me before: installing system software (including PostgreSQL), anything that costs money,
  deleting files, or changing the plan above.
- Git: commit code and docs; never commit `data/` or `.env` (add both to `.gitignore`).
- Keep explanations short and tell me when something did not work rather than working around it
  silently.
