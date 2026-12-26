# Verification

## Pre-flight audit
Audit script: code/audit.py (output: data/audit_output.txt, generated during build, before charts and prose).
- Zero/null sentinel handling: Transaction_Amount has 0 nulls, 8 zero rows, and 4,220 negative rows summing to -$1,015,140.79. Negative amounts are treated as refunds or credits as recorded: reported separately in the brief and stats.json, included in net totals as recorded, and never silently dropped. Zero amounts are excluded from the positive-amount medians, means, and bands; those statistics are labeled "positive" wherever used, and the unknown/excluded share for typical-size statistics is 4,228 of 99,450 rows (4.25 percent, derived).
- Matched-vs-excluded sample for the positive-amount filter (polarity check): matched = 95,222 rows with Transaction_Amount > 0; excluded = 4,228 rows (4,220 negative, 8 zero, 0 null). Sample rows of both sets are printed in data/audit_output.txt. The code's filter (amount > 0) matches its stated intent: typical-size statistics describe charges, while net totals use all rows as recorded. Excluded rows are refunds/credits or zero amounts, not missing transactions.
- Numerator/denominator unit agreement: every share is transactions / transactions (rows / rows on the full 99,450 denominator, asserted in build_stats.py) or dollars / dollars (Transaction_Amount sums over the same stated row population). No rate mixes units. Shares of net dollars use the net total ($30,870,268.15) as denominator, stated at point of use.
- Counter of all unique values for every column used in a categorical grouping or filter: recorded in full in data/audit_output.txt (Fiscal_Year_Ending 11 values, Department___Agency 60 values, Merchant_Name 23,921 values with top 30 printed and the full ranked list in stats.json merchant_top plus row counts reproducible from the raw CSV).

## Join hygiene
- No external join and no numeric join of any kind was performed. The vendor payments comparison is prose context from the published 2026-12-09 brief, with its basis (distribution lines, Distribution_Amount, payment dates 2022-07-01 to 2025-12-31) stated in the brief; the two totals are never added, and the single derived ratio (card net about 0.24 percent of the vendor distribution total) is labeled derived with both populations and periods printed.
- Intersection cross-street snapping: not applicable; no spatial data or join is used.
- Physical scale: 99,450 card transaction records are reported as transactions, not as unique purchases, cardholders, or vendors.
- Internal control group: two controls. (1) Fiscal-year field consistency: the implied fiscal year from Transaction_Date (June 30 year-end convention) reproduces Fiscal_Year_Ending on 99,387 of 99,450 rows (99.94 percent, derived); the 63 exceptions are all dated 2023-06-26 to 2023-06-30 and recorded under the fiscal year ending 2024, consistent with late-June transactions posting into the next fiscal year. (2) Median positive charge by fiscal year moves within $100.00 to $237.55 (derived) across 2016-2026 with no single-year break, recorded in data/audit_output.txt.

## Independent verification ledger
Independent recomputation: code/verify_independent.py, a separate code path using only the Python standard library (csv module, no pandas), run on data/nashville_credit_card_raw.csv; output in data/verification_independent.json. Every headline figure reproduced exactly:
- Rows: 99,450 = 99,450. Net total: $30,870,268.15 = $30,870,268.15.
- Positive median $163.76, mean $334.85, p90 $815.00: reproduced.
- Max $13,860.00, min -$5,910.00: reproduced.
- Negative rows 4,220, negative total -$1,015,140.79, zero rows 8, null amounts 0: reproduced.
- Date range 2015-07-01 to 2026-06-30: reproduced.
- Distinct departments 60, distinct merchant names 23,921: reproduced.
- Top department by dollars and rows: Police ($5,185,412.04; 17,322 rows): reproduced.
- Top merchant by rows: SOUTHWEST AIRLINES (6,282): reproduced.
- Fiscal-year row counts for all 11 years: reproduced. Fiscal-year mismatches: 63 of 99,450: reproduced.
Corrected figures: none. Caveated figures: department and merchant rankings follow names as recorded (variant pairs printed in the brief); fiscal-year trend carries the coverage/recording alternative in "What this might mean."

## Sync gate
README dependency list matches the code's actual imports: requests (code/pull_data.py); pandas (audit, build_stats); matplotlib (charts); Pillow (hero_composite); standard library only (verify_independent). Every number in brief-draft.md was cross-checked against stats.json during the build (totals, negative/zero counts, median/mean/p90, bands, department and merchant tops and shares, fiscal-year rows and dollars, consistency counts, human-scale per-day figures, vendor context figures against the 2026-12-09 package stats.json).

## Methods checklist
- Base rates/exposure: shares are of card spending only; the dataset carries no per-department budget, staffing, or card-count denominator, stated prominently in the brief; no rate per unit of exposure is computed and no causal pattern is implied.
- Direction of causality: considered for the fiscal-year trend and rankings; no causal claim is made, and the coverage/recording alternative is stated in "What this might mean."
- Category/definition changes: department and merchant names are reported as recorded, including variant pairs (NDOT / Nashville Department of Transportation; Justice Integration Systems / Justice Integration Services; store-number merchant variants). No renaming or coverage change over the window is documented in the layer; the fiscal-year ending 2021 low is reported as a count with no cause assigned.
- Exact date range: Transaction_Date 2015-07-01 to 2026-06-30 as recorded, stated in the brief. No policy-effect window is claimed, so no policy-in-effect check applies.
- Join match rate: no join; not applicable beyond the prose vendor context, whose non-join status is stated.
- Small counts: counts printed with percentages; groups under 30 flagged in stats.json (for example Criminal Justice Planning, 3 transactions, appears in the audit Counter and in no ranking).
- Official definitions: department, merchant, and fiscal-year values are Metro's as recorded in the layer. Fiscal_Year_Ending is checked against Transaction_Date under the June 30 year-end convention (see control above); no external plan or standard is compared.

## Story gate
Thesis: see reviewer-notes.md (recorded before analysis, from Alex's 2026-12-25 pick).
Cold reader (fresh agent, brief-draft.md only, run 2026-12-26 at QA):
1. Point returned: "Nashville Metro's credit cards are a high-volume, small-ticket channel - mostly modest travel and day-to-day charges, concentrated in a few departments, and tiny next to the city's invoiced vendor payments." This matches the recorded thesis in substance. PASS on point.
2. Most memorable number returned: the $30,870,268.15 net total, for its contrast with the $12.98 billion vendor payments total (about 0.24 percent). That number was not the original headline (median $163.76), a story defect under section 13.3. Fixed in this run by structure only, no figures changed: the brief title, one-line summary, and hero headline now lead with the $30.87 million net total and the 0.24 percent contrast, with the $163.76 median as the second figure. PASS after fix.
3. Bored/confused: the fiscal-year bullet's eleven straight years of totals, and the repeated name-variant caveats interrupting the findings. Noted; the totals list is the auditable record for the trend claim and the caveats are required at point of use under the standards, so no further restructure was made in this run.
Human-scale conversions (derived, recomputed from stats.json): 24.8 transactions per day and $7,684.91 net per day over the 4,017-day span; about 2 in 5 positive charges are $100 or less (37,723 of 95,222, derived from stats.json amount bands).
