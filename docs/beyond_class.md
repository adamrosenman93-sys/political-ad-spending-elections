# Methods and tools beyond class

| Method / tool | Why it was needed | Where it is used |
|---|---|---|
| python-dotenv (listed for Phase 1 in CLAUDE.md) | Reads the FEC API key from `.env` so it is not in the code | `src/collect/collect_openfec.py` |
| `re` (Python standard library, regular expressions) | Splits candidate names into parts so MIT results can be matched to FEC records | `notebooks/main.ipynb`, step 6 (used again in step 7) |
| statsmodels (named in the proposal) | Standard errors, 95% confidence intervals and p-values for the regression coefficients; scikit-learn fits the models but does not give these. Used for nothing else | `notebooks/main.ipynb`, Phase 4 steps 3-7 |
| Random Forest (scikit-learn `RandomForestRegressor`, `RandomForestClassifier`) | Many decision trees on random samples, averaged; checks whether advertising adds predictive power once bends and interactions are allowed. Builds on decision trees (class) | `notebooks/main.ipynb`, Phase 4 steps 8-9 |
| XGBoost (`xgboost` package) | Gradient-boosted trees, each tree correcting the last; same purpose as Random Forest, usually more accurate | `notebooks/main.ipynb`, Phase 4 steps 8-9 |

PostgreSQL was part of the original plan but was dropped (2026-11-29): the raw files load fine
with pandas, which the course teaches.
