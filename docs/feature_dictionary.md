# Feature dictionary: `data/processed/race_table.csv`

One row per regular House or Senate general election race, 2010-2024 (3,708 races). Built in
`notebooks/main.ipynb`, Phase 3. All money is in **nominal dollars**. Nothing is scaled or filled in:
a missing input gives a missing feature. Candidate columns are prefixed `dem_` and `rep_`; they are
filled only for races with exactly one Democrat and one Republican.

## Race columns (from Phase 2)

| Column | Meaning |
|---|---|
| `cycle`, `office`, `state`, `district` | Race identifiers (`office`: H or S; district 0 for Senate and at-large) |
| `n_dem`, `n_rep` | Number of Democratic and Republican candidates in the race |
| `no_major_opponent`, `several_same_party`, `went_to_runoff`, `result_voided`, `votes_unreported` | Race flags from Phase 2 |
| `pres_year`, `dem_pres_share` | Presidential election used, and the Democratic two-party presidential share in the district or state |
| `dem_candidate`, `dem_cand_id`, `dem_incumbency` (and `rep_`) | Name, FEC ID, FEC incumbency code (I, C, O) |
| `dem_two_party_share` | **Outcome.** Democrat's share of the Democratic + Republican vote. The Republican's is 1 minus this |
| `dem_won` | 1 if the Democrat won, 0 if not; blank for runoff or voided races |
| `dem_total_receipts`, `dem_total_disbursements`, `dem_early_receipts`, `dem_ad_spend`, `dem_contact_spend`, `dem_candidate_payments`, `dem_ie_support_ad`, `dem_ie_oppose_ad`, `dem_ie_support_contact`, `dem_ie_oppose_contact` (and `rep_`) | Money columns, defined in `docs/data_dictionary.md`. `early_receipts` is `early_receipts_cycle_to_date` there. `ad_spend` is the candidate's own advertising |
| `dem_prior_share`, `dem_prior_unopposed` (and `rep_`) | An incumbent's previous two-party share; blank for non-incumbents |

## Features created in Phase 3

Missing values: a feature is missing whenever any column in its formula is missing. All logs
use `log(1 + x)`; a negative amount (2 values) is left missing instead of being forced to 0.

| Feature | Formula | Why | Missing when |
|---|---|---|---|
| `dem_outside_ads`, `rep_outside_ads` | Outside ads supporting this side + outside ads against the opponent (`ie_support_ad` + opponent's `ie_oppose_ad`) | Outside groups' advertising that helps a side | Either piece is missing (unmatched candidate) |
| `dem_ad_exposure`, `rep_ad_exposure` | Own ads (`ad_spend`) + `outside_ads` | Total advertising behind each side | Own ads blank (no payment records) or an outside piece missing |
| `dem_log_<col>`, `rep_log_<col>` | `log(1 + <col>)` for `total_receipts`, `total_disbursements`, `early_receipts`, `ad_spend`, `contact_spend`, `candidate_payments`, the four `ie_` columns, `outside_ads`, `ad_exposure` | Spending is very skewed; logs make it usable for regression | The money column is missing, or negative |
| `diff_log_<col>` | `dem_log_<col>` - `rep_log_<col>` | Democratic advantage on the log scale; the vote-share model works with differences | Either log is missing |
| `dem_ad_share` | `dem_ad_exposure / (dem_ad_exposure + rep_ad_exposure)` | The Democrat's share of the two sides' ad dollars | Either exposure missing, or both are 0 |
| `dem_ad_share_of_disb`, `rep_ad_share_of_disb` | `ad_spend / total_disbursements` | How much of a campaign's money goes to ads. Note: a few values (11 candidates) exceed 1, because ads are counted up to Election Day from itemized payments while totals come from the FEC summary file | Either missing, or disbursements are 0 or negative |
| `money_missing` | `dem_total_disbursements` or `rep_total_disbursements` is blank | Flags races with no summary money figure (the FEC summary file omits some candidates) | Never (flag) |
| `incumbency_race` | `dem_incumbent`, `rep_incumbent`, `open_seat`, or `both_incumbents` (redistricting) | Incumbency of the race, from the FEC codes | A candidate has no FEC record |
| `dem_incumbent`, `rep_incumbent` | 1 if that side holds the seat, else 0 | 0/1 columns for regression (open seat = both 0) | Never (0 when unknown) |
| `dem_lean` | `dem_pres_share - 0.5` | Partisanship centered at 50%; positive leans Democratic | No presidential result on these lines (CA 2012, FL 2016, AL/LA/NC 2024) |
| `inc_two_party_share` | The incumbent's own two-party share (the Democrat's if a Democrat holds the seat, else 1 minus it) | The incumbent's current result | Open seat, both incumbents, or unknown |
| `inc_prior_share` | The incumbent's own previous two-party share | The incumbent's previous result | Open seat, or no previous race on record |
| `prior_dem_share` | `inc_prior_share` seen from the Democrat's side (1 minus it if a Republican holds the seat) | Previous result in the same direction as the outcome | Same as `inc_prior_share` |
| `prior_missing` | `prior_dem_share` is blank | The gap itself matters: open seats have no previous result | Never (flag) |
| `presidential_year` | 1 if the cycle is a presidential year (2012, 2016, 2020, 2024), else 0 | Presidential-year versus midterm effects | Never |
| `seat_id` | `office-state-district`, e.g. `H-TX-7` | Identifier for seat fixed effects. District numbers are reused after redistricting, so the same ID can mean different territory before and after new maps | Never |
| `close_race` | `dem_two_party_share` between 0.45 and 0.55 | Close races (margin under 10 points) | Counts as false when the outcome is missing |

## Sample columns

| Column | Meaning |
|---|---|
| `in_analysis_sample` | True for races with exactly one Democrat and one Republican, no runoff, no voided result, and no missing partisanship, incumbency, advertising exposure or outcome |
| `in_eda_sample` | `in_analysis_sample` and cycle 2010-2020. 2022 and 2024 are held out of exploration |
| `sample_exclusion_reason` | The first filter that removed the race (blank for races in the sample) |

Rows lost at each filter are in the notebook (Phase 3, step 2c).
