# Reviewer notes

Thesis (recorded BEFORE analysis, from Alex's pick 2026-12-25): Nashville Metro credit card spending is many small transactions concentrated in a few departments and merchants, and it is distinct in scale from invoiced vendor payments, so the two ledgers should be read separately, not added together.

Claims most likely to be challenged, incomplete checks, and surprising finding: completed after analysis; see the sections added below in this file and verification.md.

## Post-analysis notes

Claims most likely to be challenged:
- The fiscal-year rise (volume and dollars highest in the fiscal year ending 2026; the fiscal year ending 2021 is the low at 4,601 transactions). The brief assigns no cause and prints the strongest alternative: more cards in use, wider publication of card records, price changes, or a shift in what is charged to cards. If Metro changed publication coverage mid-window, the trend measures coverage, not purchasing.
- The merchant ranking. Merchant names are as recorded, with store-number variants (THE HOME DEPOT #0732 and similar), so 23,921 distinct names overstate distinct businesses and a chain split across store numbers ranks lower than a single-name chain. Southwest Airlines at rank 1 is a single recorded name on 6,282 transactions, so the top line is not a variant artifact; lower ranks may be. The brief prints this caveat at the ranking.
- The negative amounts. 4,220 rows (-$1,015,140.79) are read as refunds or credits; the dataset does not label them. They are included in net totals as recorded and also reported separately, so a reader who excludes them can recompute from stats.json (positive total $31,885,408.94).
- The vendor payments comparison. It is prose only, from the published 2026-12-09 brief, on a different basis (distribution lines, payment dates 2022-07-01 to 2025-12-31) and a different period; the brief states both bases and never adds the totals. The one derived ratio (card net about 0.24 percent of the vendor distribution total) is labeled derived.

Methods checks that could not be completed:
- Per-department exposure: the dataset carries no department budget, staffing, or card-count denominator, so no card-spend rate per budget dollar or per employee is computed; stated prominently in the brief.
- Merchant name standardization: no authoritative merchant registry was used to merge store-number variants; names are reported as recorded instead.
- Cardholder or card-count data: not in the dataset, so transactions cannot be converted to per-card figures.

Surprising finding: travel dominates the top of the merchant list - six of the top 10 merchant names by dollars are airlines or hotel brands as recorded, and the single largest, SOUTHWEST AIRLINES (6,282 transactions, $2,261,266.61 net), holds more than three times the net dollars of the second name, MARRIOTT ($638,888.43). Also: the layer is cleaner than most - no nulls in any field, and the recorded fiscal year reproduces from Transaction_Date on 99.94 percent of rows, with all 63 exceptions clustered on 2023-06-26 to 2023-06-30.
