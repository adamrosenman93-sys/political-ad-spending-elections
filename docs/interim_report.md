# Interim Report: Does Political Ad Spending Win Elections?

CS 439 final project. Status as of December 6, 2026 (final report due December 9, 2026).

## 1. Project overview

**Team:** [names and roles to fill in]

**Question.** After accounting for district partisanship, incumbency and previous results, how much do campaign spending, and advertising spending in particular, relate to vote share in U.S. House and Senate general elections from 2010 to 2024? It matters because money in politics is a major public-policy debate, yet safe seats attract both votes and money, so raw comparisons are misleading.

**Changes since the proposal.** Unchanged in aim. Scope was tightened: only regular general elections, vote share measured as the Democratic-plus-Republican two-party share, and strong independent candidates' races excluded. Storage moved from a planned database to plain files read with pandas.

## 2. Data

**Sources (all public, downloaded once and cached, stored untouched in `data/raw/`):**
- FEC bulk files, 2010-2024: candidate and committee summaries, linkages, operating expenditures (ad payments, via the free-text purpose field) and independent expenditures (outside groups).
- OpenFEC API: cumulative receipts through the July quarterly report ("early money"). Needs a free API key and is limited to about 1,000 requests per hour.
- MIT Election Data and Science Lab (Harvard Dataverse): House and Senate results, plus presidential results.
- The Downballot: presidential results by congressional district, on each cycle's district lines.

All are open government or academic data. I have not checked the exact license terms for each file yet; this goes in the final report.

**Size and structure.** About 3.5 GB raw. Phase 2 produced a candidate table (7,270 rows, 34 columns; one row per candidate per race) and Phase 3 a race table (3,708 races, 102 columns; the Democrat and Republican side by side). The analysis sample is 2,812 races with one Democrat and one Republican, all cycles 2010-2024.

**Key variables.** Outcome: the Democrat's two-party vote share (win/loss is a second target). Predictors: own advertising, outside advertising for and against each side, total spending, early money, incumbency, district partisanship (Democratic presidential share minus 0.5), and the incumbent's previous result.

**Data quality issues and handling**
- Candidate matching across sources (99.6% matched, 99.9% for competitive races) used exact rules plus 45 hand-checked corrections. Six competitive candidates remain unmatched.
- Independent-expenditure files contained fake filings (billions of dollars); House and Senate rows only were kept and single payments over $10M were removed (8 payments).
- Advertising is identified by keywords in a free-text purpose field, so vague purposes ("consulting") are undercounted.
- Money totals cover the two-year cycle only, including for senators (a limitation).
- Connecticut Senate 2022 is missing from the MIT file. Partisanship is missing for California 2012, Florida 2016 and some 2024 states (new maps).
- Missing values are never filled in. **Advertising figures are missing for 440 races, mostly lopsided ones**, so the sample under-represents safe seats.

**Ethics.** The data are public records about candidates and organizations, with no private individuals. Possible bias: FEC reporting rules mean small campaigns are less completely recorded, and the keyword method may miss some ad types.

## 3. Exploratory data analysis

All cycles (2010-2024) are used here. No test set is held out in this phase. Figures are in `figures/`.

- **`rel_share_vs_ad_diff.png`:** the Democrat's vote share rises with the Democratic advertising advantage (correlation about 0.5 House, 0.7 Senate).
- **`rel_share_vs_partisanship.png`:** partisanship is a much tighter fit (about 0.93 House, 0.85 Senate).
- **`rel_who_won.png`:** the district-favored side won about 90% of races and the bigger advertiser 74%. When they disagreed (810 races), the district-favored side won 76%.
- **`rel_close_vs_rest.png`:** close races (45-55%, 20% of races) have far more advertising and smaller gaps, and the advertising link there is weaker (0.25 vs 0.53).
- **`hist_spending_raw_vs_log.png`:** spending is extremely skewed, so logs are used.
- **`corr_predictors.png`:** total spending, receipts and early money are nearly the same variable (0.92-0.99); partisanship, incumbency and previous result overlap (0.7-0.8); outside ads are nearly unrelated to the rest.

**Red flags.** Missing advertising data is not random. The median House candidate's own advertising drops in 2014, 2016 and 2024 while total spending is smooth, which suggests changing purpose wording. Seat IDs repeat across redistricting.

## 4. Methods (planned)

- **Vote-share model:** linear regression of the Democratic share on advertising differences (log scale), controlling for partisanship, incumbency and previous result, with cycle effects, and seat dummy columns as a robustness check. Statsmodels is used only for confidence intervals.
- **Win/loss model:** logistic regression.
- **Falsification test and tree-based models (decision tree; Random Forest and XGBoost if approved):** to check whether ads add predictive power beyond partisanship and incumbency.
- **Baselines to beat:** (1) predict the district-favored side wins (about 90% accuracy); (2) a regression with partisanship and incumbency only. The question is how much advertising adds on top.
- **Metrics:** RMSE and MAE for vote share (error in percentage points); accuracy and log-loss for win/loss; also performance on close races, since the project asks about them.
- **Validation:** a random 20% of races in each cycle held out as the test set, with each seat's races kept together so a seat's earlier result cannot leak into the test (to be confirmed in Phase 4); 2022-2024 are also reported separately as a check on whether relationships changed. Scaling is fit on the training data only. Features use only transformations that do not learn from the data, so nothing leaks from the test set.

Results from the models are descriptive of association. They will not be presented as proof that ads cause wins; money also flows to races expected to be close.

## 5. Preliminary results

No models are fitted yet. The only results are the descriptive benchmarks above: partisanship alone picks the winner about 90% of the time, so any advertising effect has to be judged against a strong baseline. This points toward modeling advertising on top of partisanship and incumbency, not alone.

## 6. Progress against the plan

| Phase | Status |
|---|---|
| 1. Data collection and raw storage | Done |
| 2. Integration and cleaning | Done |
| 3. Features and exploratory analysis | Done |
| 4. Models and evaluation | Not started |
| 5. Extensions | Not started (only if time allows) |

**Changes from the proposal:** database dropped for pandas (simpler, fits the course); Senate money limited to two years; ad payments counted up to Election Day; exact-match name linking with hand corrections instead of fuzzy matching.

## 7. Challenges and risks

| Risk | Fallback |
|---|---|
| Missing advertising data biases the sample toward competitive races | Report it as a limitation; run a sensitivity check treating blank own-ad figures as zero (needs approval) |
| Own-ad measure inconsistent across cycles | Cycle effects; compare results using total spending as an alternative |
| Tight time before the December 9 deadline | Phase 4 limited to the regressions and logistic model; tree models and Phase 5 dropped |
| Tree-based models (Random Forest, XGBoost) are beyond class material | Use only a decision tree unless approved |
| Seat fixed effects unreliable across redistricting | Treat as a robustness check only |

## 8. Remaining plan

| Date | Task | Owner |
|---|---|---|
| Dec 6-7 | Write Phase 4 plan; decisions on missing ad data and tree models; fit baselines and regressions | [owner] |
| Dec 7-8 | Logistic win/loss model, evaluation on the held-out test set, close-race results | [owner] |
| Dec 8-9 | Write and proofread the final report; check that figures and the notebook run | [owner] |
| Dec 9 | Submit | [owner] |
