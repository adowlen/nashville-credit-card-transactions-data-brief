import pandas as pd, json, os
PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
df = pd.read_csv(PKG + "/data/nashville_credit_card_raw.csv", low_memory=False, na_values=[""])
df["Transaction_Date"] = pd.to_datetime(df["Transaction_Date"], unit="ms", errors="coerce")
amt = df["Transaction_Amount"]
pos = df[amt > 0]
total_net = float(amt.sum())
assert len(df) > 0
# unit agreement asserts (Section 10.1.3/10.1.5): shares are rows/rows on the full denominator
def group_stats(col, top=None):
    rows = []
    vc = df[col].value_counts(dropna=True)
    for name, cnt in vc.items():
        sub = df[df[col] == name]
        rows.append({"group": str(name), "rows": int(cnt),
                     "share_pct_derived": round(100 * cnt / len(df), 2),
                     "total_amount": round(float(sub["Transaction_Amount"].sum()), 2),
                     "share_of_net_total_pct_derived": round(100 * float(sub["Transaction_Amount"].sum()) / total_net, 2) if total_net else None,
                     "median_amount_derived": round(float(sub[amt.loc[sub.index] > 0]["Transaction_Amount"].median()), 2) if (sub["Transaction_Amount"] > 0).any() else None,
                     "negative_rows": int((sub["Transaction_Amount"] < 0).sum()),
                     "small_group_under_30": bool(cnt < 30)})
    rows.sort(key=lambda x: -x["total_amount"])
    return rows[:top] if top else rows

fy = []
for name, cnt in df["Fiscal_Year_Ending"].value_counts(dropna=True).sort_index().items():
    sub = df[df["Fiscal_Year_Ending"] == name]
    fy.append({"fiscal_year_ending": int(name), "rows": int(cnt), "share_pct_derived": round(100 * cnt / len(df), 2),
               "total_amount": round(float(sub["Transaction_Amount"].sum()), 2),
               "median_positive_amount_derived": round(float(sub[sub["Transaction_Amount"] > 0]["Transaction_Amount"].median()), 2),
               "mean_positive_amount_derived": round(float(sub[sub["Transaction_Amount"] > 0]["Transaction_Amount"].mean()), 2)})
dept = group_stats("Department___Agency")
merch = group_stats("Merchant_Name")
# fiscal year consistency (June 30 year-end convention)
def implied_fy(ts):
    return None if pd.isna(ts) else (ts.year + 1 if ts.month >= 7 else ts.year)
df["implied_fy"] = df["Transaction_Date"].apply(implied_fy)
both = df[df["implied_fy"].notna() & df["Fiscal_Year_Ending"].notna()]
mismatch_n = int((both["implied_fy"] != both["Fiscal_Year_Ending"]).sum())
# amount bands (positive amounts)
bands = [(0, 25), (25, 50), (50, 100), (100, 250), (250, 500), (500, 1000), (1000, 5000), (5000, float("inf"))]
band_rows = []
for lo, hi in bands:
    sub = pos[(pos["Transaction_Amount"] > lo) & (pos["Transaction_Amount"] <= hi)] if lo else pos[(pos["Transaction_Amount"] > 0) & (pos["Transaction_Amount"] <= hi)]
    band_rows.append({"band": f"${lo:,}-${hi:,.0f}" if hi != float("inf") else f"over ${lo:,}", "rows": int(len(sub)),
                      "share_of_positive_rows_pct_derived": round(100 * len(sub) / len(pos), 2) if len(pos) else None,
                      "total_amount": round(float(sub["Transaction_Amount"].sum()), 2)})
span_days = (df["Transaction_Date"].max() - df["Transaction_Date"].min()).days
top5_dept_share = round(sum(r["share_of_net_total_pct_derived"] for r in dept[:5]), 2)
top10_merch_share = round(sum(r["share_of_net_total_pct_derived"] for r in merch[:10]), 2)
stats = {
 "dataset": "Metro_Credit_Card_Transactions_view, Metropolitan Government of Nashville and Davidson County, ArcGIS FeatureServer layer 0, services2.arcgis.com/HdTo6HJqh92wn4D8",
 "snapshot_date": "2026-12-26",
 "rows_total": int(len(df)),
 "date_range_transaction_date": [str(df["Transaction_Date"].min().date()), str(df["Transaction_Date"].max().date())],
 "span_days_derived": int(span_days),
 "total_net_amount": round(total_net, 2),
 "total_positive_amount": round(float(pos["Transaction_Amount"].sum()), 2),
 "negative_rows": int((amt < 0).sum()), "negative_total": round(float(df[amt < 0]["Transaction_Amount"].sum()), 2),
 "zero_rows": int((amt == 0).sum()), "null_amount_rows": int(amt.isna().sum()),
 "overall_positive_median_derived": round(float(pos["Transaction_Amount"].median()), 2),
 "overall_positive_mean_derived": round(float(pos["Transaction_Amount"].mean()), 2),
 "overall_positive_p90_derived": round(float(pos["Transaction_Amount"].quantile(.9)), 2),
 "overall_max": float(amt.max()), "overall_min": float(amt.min()),
 "distinct_departments": int(df["Department___Agency"].nunique()),
 "distinct_merchants_as_recorded": int(df["Merchant_Name"].nunique()),
 "department_null_rows": int(df["Department___Agency"].isna().sum()),
 "merchant_null_rows": int(df["Merchant_Name"].isna().sum()),
 "fiscal_year": fy,
 "fiscal_year_null_rows": int(df["Fiscal_Year_Ending"].isna().sum()),
 "fiscal_year_consistency": {"convention": "Metro fiscal year ends June 30; implied FY = calendar year + 1 for Jul-Dec, calendar year for Jan-Jun",
                             "rows_with_both_fields": int(len(both)), "mismatch_rows": mismatch_n,
                             "mismatch_pct_derived": round(100 * mismatch_n / len(both), 2) if len(both) else None},
 "department_top": dept[:15], "department_all_count": len(dept),
 "merchant_top": merch[:20], "merchant_all_count": len(merch),
 "top5_department_share_of_net_pct_derived": top5_dept_share,
 "top10_merchant_share_of_net_pct_derived": top10_merch_share,
 "amount_bands_positive": band_rows,
 "monthly": [{"month": str(k), "rows": int(v)} for k, v in df["Transaction_Date"].dt.to_period("M").value_counts().sort_index().items()],
 "human_scale": {"transactions_per_day_derived": round(len(df) / span_days, 1) if span_days else None,
                 "net_dollars_per_day_derived": round(total_net / span_days, 2) if span_days else None,
                 "note": "Derived: totals divided by the Transaction_Date span in days."},
 "vendor_payments_context": {"source": "Machine Readable Nashville Metro Vendor Payments brief, published 2026-12-09 (read in prose only; no numeric join)",
                             "vendor_rows": 1307617, "vendor_distribution_total": 12979556260.11,
                             "vendor_median_line": 200.0, "vendor_mean_line": 9926.11},
}
json.dump(stats, open(PKG + "/stats.json", "w"), indent=1)
print(json.dumps({k: stats[k] for k in ["rows_total", "total_net_amount", "overall_positive_median_derived", "overall_positive_mean_derived", "overall_positive_p90_derived", "negative_rows", "zero_rows", "distinct_departments", "distinct_merchants_as_recorded", "top5_department_share_of_net_pct_derived", "top10_merchant_share_of_net_pct_derived", "human_scale", "fiscal_year_consistency"]}, indent=1))
print("FY", fy)
print("DEPT top5", dept[:5])
print("MERCH top5", merch[:5])
