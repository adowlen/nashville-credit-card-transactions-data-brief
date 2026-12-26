# Sources - Nashville Metro Credit Card Transactions, 2026-12-26

Primary source: Metro_Credit_Card_Transactions_view, Metropolitan Government of Nashville and Davidson County, ArcGIS FeatureServer layer 0, services2.arcgis.com/HdTo6HJqh92wn4D8, pulled live 2026-12-26. Server count 99,450 = pulled rows 99,450 (data/pull_log.json). Service data last-edit epoch 1787674835723 ms per service metadata. All figures are in stats.json; derived figures are labeled derived.

| Figure | Fields | Source / method |
|---|---|---|
| Total rows 99,450 | all | Server count = pulled rows; data/pull_log.json |
| Date range 2015-07-01 to 2026-06-30 | Transaction_Date | min/max of pulled rows; stats.json date_range_transaction_date |
| Net total $30,870,268.15 | Transaction_Amount | Sum over all rows as recorded, negatives included; stats.json total_net_amount; reproduced by code/verify_independent.py |
| Positive total $31,885,408.94 on 95,222 rows | Transaction_Amount > 0 | stats.json total_positive_amount |
| Negative 4,220 rows, -$1,015,140.79; zero 8 rows; null amounts 0 | Transaction_Amount | data/audit_output.txt; stats.json negative_rows, negative_total, zero_rows, null_amount_rows |
| Median positive $163.76, mean $334.85, p90 $815.00 (all derived) | Transaction_Amount > 0 | stats.json; reproduced independently (csv module) in data/verification_independent.json |
| Max $13,860.00; min -$5,910.00 | Transaction_Amount | stats.json overall_max, overall_min; reproduced independently |
| Amount bands (positive rows) | Transaction_Amount | stats.json amount_bands_positive |
| Departments: 60 distinct, 0 nulls; Police 17,322 rows, $5,185,412.04 net, 16.8 percent of net (derived), median $144.00 (derived); top 5 share 44.9 percent (derived) | Department___Agency, Transaction_Amount | stats.json department_top; full Counter in data/audit_output.txt |
| Department variants: NDOT 683 rows; Nashville Department of Transportation 1,594; Justice Integration Systems 178; Justice Integration Services 164 | Department___Agency | data/audit_output.txt Counter; names as recorded, not merged |
| Merchants: 23,921 distinct names as recorded, 0 nulls; SOUTHWEST AIRLINES 6,282 rows, $2,261,266.61 net, 7.3 percent of net (derived), median $363.84 (derived); top 10 share 16.1 percent (derived) | Merchant_Name, Transaction_Amount | stats.json merchant_top |
| Fiscal years: rows and net dollars by Fiscal_Year_Ending 2016-2026 (2021 low 4,601 rows / $1,208,811.34; 2026 high 12,716 rows / $5,317,230.59); median positive by year $100.00 (2016) to $237.55 (2026), derived | Fiscal_Year_Ending, Transaction_Amount, Transaction_Date | stats.json fiscal_year |
| Fiscal-year consistency: implied FY (June 30 year-end) reproduces Fiscal_Year_Ending on 99,387 of 99,450 rows; 63 mismatches (0.06 percent, derived), all dated 2023-06-26 to 2023-06-30 and recorded as fiscal year ending 2024 | Fiscal_Year_Ending, Transaction_Date | code/audit.py; stats.json fiscal_year_consistency; reproduced independently |
| Human scale: 24.8 transactions per day, $7,684.91 net per day (derived) | rows, Transaction_Date span 4,017 days | stats.json human_scale |
| Vendor payments context (prose only, no join): 1,307,617 distribution lines, $12,979,556,260.11, median line $200.00, mean line $9,926.11, payment dates 2022-07-01 to 2025-12-31 | n/a | Machine Readable Nashville Metro Vendor Payments brief, published 2026-12-09 (hidden_files/nashville-vendor-payments-brief-2026-12-09/stats.json and brief-draft.md) |
| Card net total about 0.24 percent of vendor distribution total (derived) | the two published totals above | Derived from the two briefs' totals; populations and periods differ and are stated in the brief |
