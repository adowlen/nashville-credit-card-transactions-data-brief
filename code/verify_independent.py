# Independent verification: recomputes headline figures from the raw CSV using only the csv module (no pandas).
import csv, json, os, statistics
from collections import Counter, defaultdict
from datetime import datetime, timezone
PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rows = list(csv.DictReader(open(PKG + "/data/nashville_credit_card_raw.csv", encoding="utf-8")))
def amt(r):
    v = r["Transaction_Amount"]
    return float(v) if v not in ("", None) else None
amounts = [amt(r) for r in rows]
pos = sorted(a for a in amounts if a is not None and a > 0)
neg = [a for a in amounts if a is not None and a < 0]
dates = [datetime.fromtimestamp(int(r["Transaction_Date"]) / 1000, tz=timezone.utc) for r in rows if r["Transaction_Date"]]
def pctile(sorted_vals, q):
    i = q * (len(sorted_vals) - 1)
    lo = int(i); hi = min(lo + 1, len(sorted_vals) - 1)
    return sorted_vals[lo] + (sorted_vals[hi] - sorted_vals[lo]) * (i - lo)
dept_rows = Counter(r["Department___Agency"] for r in rows if r["Department___Agency"])
dept_dollars = defaultdict(float)
for r in rows:
    if r["Department___Agency"] and amt(r) is not None: dept_dollars[r["Department___Agency"]] += amt(r)
merch_rows = Counter(r["Merchant_Name"] for r in rows if r["Merchant_Name"])
fy_rows = Counter(r["Fiscal_Year_Ending"] for r in rows if r["Fiscal_Year_Ending"])
def implied_fy(d): return d.year + 1 if d.month >= 7 else d.year
mismatch = 0; both = 0
for r, d in zip(rows, [datetime.fromtimestamp(int(r["Transaction_Date"]) / 1000, tz=timezone.utc) if r["Transaction_Date"] else None for r in rows]):
    if d is not None and r["Fiscal_Year_Ending"]:
        both += 1
        if implied_fy(d) != int(r["Fiscal_Year_Ending"]): mismatch += 1
out = {
 "rows_total": len(rows),
 "total_net_amount": round(sum(a for a in amounts if a is not None), 2),
 "positive_median": round(statistics.median(pos), 2),
 "positive_mean": round(statistics.mean(pos), 2),
 "positive_p90": round(pctile(pos, 0.9), 2),
 "max": max(a for a in amounts if a is not None), "min": min(a for a in amounts if a is not None),
 "negative_rows": len(neg), "negative_total": round(sum(neg), 2),
 "zero_rows": sum(1 for a in amounts if a == 0), "null_amount_rows": sum(1 for a in amounts if a is None),
 "date_min": min(dates).date().isoformat(), "date_max": max(dates).date().isoformat(),
 "distinct_departments": len(dept_rows), "distinct_merchants": len(merch_rows),
 "top_department_by_dollars": max(dept_dollars.items(), key=lambda kv: kv[1]),
 "top_department_rows": dept_rows.most_common(1),
 "top_merchant_rows": merch_rows.most_common(1),
 "fiscal_year_rows": dict(sorted(fy_rows.items())),
 "fy_mismatch_rows": mismatch, "fy_both_rows": both,
}
print(json.dumps(out, indent=1, default=str))
json.dump(out, open(PKG + "/data/verification_independent.json", "w"), indent=1, default=str)
