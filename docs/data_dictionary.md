# Data dictionary: `data/processed/candidate_election_table.csv`

One row per Democratic or Republican candidate per regular House or Senate general election,
2010-2024. Built by `notebooks/main.ipynb`.

## Race and candidate

| Column | Meaning |
|---|---|
| `cycle` | Election year |
| `office` | `H` House, `S` Senate |
| `state`, `district` | State abbreviation; district number (0 for at-large and Senate) |
| `candidate` | Name as written by MIT |
| `party_group` | `D` or `R` |
| `party_labels` | All party lines the candidate appeared on |
| `cand_id` | FEC candidate ID (blank if unmatched) |
| `match_type` | How the ID was found: `same district`, `other district`, `manual` |
| `incumbency` | FEC code: `I` incumbent, `C` challenger, `O` open seat |

## Outcome

| Column | Meaning |
|---|---|
| `votes` | November votes (all party lines added). Placeholder values in uncontested seats |
| `vote_share_all` | Share of all candidates' votes |
| `two_party_share` | **Main outcome.** Votes / all Democratic and Republican votes in the race |
| `won` | 1 or 0. Blank for runoff races and the voided 2018 NC-9 race |

## Race flags

| Column | Meaning |
|---|---|
| `no_major_opponent` | No Democrat or no Republican in the race (includes unopposed) |
| `several_same_party` | More than one candidate of one party |
| `went_to_runoff` | Georgia or Louisiana race with nobody over 50% in November |
| `result_voided` | Result never certified |
| `votes_unreported` | Vote count is a placeholder |

For modelling the two-party share, races with `no_major_opponent` or `several_same_party` are
not ordinary Democrat-versus-Republican contests.

## Money (dollars)

| Column | Meaning |
|---|---|
| `total_receipts`, `total_disbursements` | FEC summary file, two-year cycle, **includes spending after Election Day** |
| `early_receipts_cycle_to_date` | From the July quarterly report. **Election-cycle-to-date: up to six years for senators** |
| `ad_spend` | Candidate committee payments flagged as advertising, up to Election Day |
| `contact_spend` | Payments flagged as direct contact (mail, signs, texts, phones), up to Election Day |
| `candidate_payments` | All itemized committee payments up to Election Day (memo entries excluded) |
| `ie_support_ad`, `ie_oppose_ad` | Outside groups' advertising for / against this candidate |
| `ie_support_contact`, `ie_oppose_contact` | Outside groups' direct contact for / against |

Blank own-committee spending means no payment records were found (unknown, not zero). Outside
spending is 0 for a matched candidate with none.

## Prior advantage

| Column | Meaning |
|---|---|
| `pres_year` | Presidential election used |
| `dem_pres_share` | Democratic two-party presidential share in the district or state |
| `party_pres_share` | The same, from this candidate's party's point of view |
| `prior_share` | Incumbents only: their two-party share in the previous election for that office |
| `prior_unopposed` | That previous race had no major-party opponent |

## Known limitations

- No race for Connecticut Senate 2022 (missing from the MIT file).
- No partisanship for California 2012, Florida 2016, and Alabama, Louisiana, North Carolina 2024.
- Total money is blank where FEC's summary file omits the candidate (about 6% of rows).
- Advertising is found by keywords. Vague purposes ("consulting", "credit card payment") are not
  counted. Ads that appear only as credit card memo lines are missed (about 0.5-1% of the total).
- Independent expenditures with no candidate ID cannot be assigned to anyone.
- Six competitive candidates have no FEC ID: Glenn Ivey (2022, 2024), Keith Self (2022, 2024),
  John McGuire (2024), Glo Smith (2014).
