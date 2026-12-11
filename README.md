# Does political ad spending win elections?

CS 439 (Intro to Data Science) final project: how campaign spending, and advertising in particular,
relates to vote share in U.S. House and Senate general elections, 2010-2024.

**Project summary:** the project combines FEC filings, MIT election results and presidential results by
district into one table of races. It measures how campaign and advertising spending relate to the
Democrat's two-party vote share and to who wins, after accounting for district partisanship, incumbency
and the incumbent's previous result. The work covers data collection, cleaning, exploratory analysis and
models (linear and logistic regression, seat fixed effects, a falsification test, a decision tree,
Random Forest and XGBoost). The results describe associations, not causal effects.

To read the results without running anything, open [notebooks/main.ipynb](notebooks/main.ipynb).

## Run it in GitHub Codespaces

You must be signed in to a GitHub account to use Codespaces.

1. On this page, click **Code > Codespaces > Create codespace on main**. Wait for the setup to finish
   installing the packages.
2. In the terminal, run `python src/get_data.py`.
3. Open `notebooks/main.ipynb`, choose the Python kernel and click **Run All**.

## Run it on your own computer

Needs Python 3.13, Git and about 5 GB of free disk space.

```
git clone https://github.com/adamrosenman93-sys/political-ad-spending-elections.git
cd political-ad-spending-elections
python -m venv .venv
.venv\Scripts\activate            # Mac or Linux: source .venv/bin/activate
pip install -r requirements.txt
python src/get_data.py
```

Then open `notebooks/main.ipynb` and run all cells. No API key is needed.

## Layout

| Path | Contents |
|---|---|
| `notebooks/main.ipynb` | Cleaning, features, exploration, models and evaluation |
| `src/get_data.py` | Puts the raw data in `data/raw/` |
| `src/collect/` | The original download scripts. Re-downloading from the sources needs a free OpenFEC key in a `.env` file (`FEC_API_KEY=...`) |
| `src/check_raw_files.py` | Checks that every raw file loads |
| `docs/` | Data and feature dictionaries, hand-checked candidate matches |
| `figures/` | Plots saved by the notebook |

## Data sources

- [Federal Election Commission](https://www.fec.gov/data/browse-data/?tab=bulk-data): bulk files and the OpenFEC API.
- MIT Election Data and Science Lab, U.S. [House](https://doi.org/10.7910/DVN/IG0UN2),
  [Senate](https://doi.org/10.7910/DVN/PEJ5QU) and [President](https://doi.org/10.7910/DVN/42MVDX) results (CC0).
- [The Downballot](https://www.the-downballot.com/data): presidential results by congressional district.
  Downloaded from their sheets by `get_data.py`; not redistributed here.
