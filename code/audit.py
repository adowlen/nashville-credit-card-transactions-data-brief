# Pre-flight audit (Section 10) for Nashville credit card package. Runs BEFORE build_stats/charts/prose.
import pandas as pd, os, json
PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
df = pd.read_csv(PKG + "/data/nashville_credit_card_raw.csv", low_memory=False, na_values=[""])
out = []
out.append(f"rows={len(df)}")
# 10.1.4 Categorical exhaustiveness: Counter of ALL unique values for every categorical column used
for c in ["Fiscal_Year_Ending", "Department___Agency"]:
    vc = df[c].value_counts(dropna=False)
    out.append(f"\n## {c} null={int(df[c].isna().sum())} unique={df[c].nunique(dropna=True)}")
    for k, v in vc.items():
        out.append(f"{k!r}: {v}")
mc = df["Merchant_Name"].value_counts(dropna=False)
out.append(f"\n## Merchant_Name null={int(df['Merchant_Name'].isna().sum())} unique={df['Merchant_Name'].nunique(dropna=True)}")
out.append("Merchant_Name full counter is in stats.json merchant list; top 30:")
for k, v in mc.head(30).items():
    out.append(f"{k!r}: {v}")
# 10.1.1 Zero/null sentinel handling: amounts
amt = df["Transaction_Amount"]
null_amt = int(amt.isna().sum()); zero_amt = int((amt == 0).sum()); neg = df[amt < 0]; pos = df[amt > 0]
out.append(f"\n## Transaction_Amount null={null_amt} zero={zero_amt} negative={len(neg)} negative_sum={neg['Transaction_Amount'].sum():.2f} positive={len(pos)} min={amt.min()} max={amt.max()}")
out.append("Negative amounts are treated as refunds/credits as recorded: reported separately, included in net totals as recorded, and never silently dropped. Zero and null amounts are mapped to 'unknown' for typical-size statistics: medians/means in build_stats use positive amounts only where labeled, and net totals use all rows as recorded.")
# 10.1.2 Matched vs excluded sample (polarity check) for the positive-amount filter
out.append(f"\n## Filter sample: positive-amount filter (Transaction_Amount > 0)")
out.append(f"Matched (positive) sample rows:\n{pos.head(3).to_string()}")
out.append(f"Excluded (negative/zero/null) sample rows:\n{df[~(amt > 0)].head(3).to_string()}")
out.append(f"Matched={len(pos)} excluded={len(df) - len(pos)}; excluded share={100*(len(df)-len(pos))/len(df):.2f}% of rows. Excluded rows are refunds/credits, zero, or null amounts, not missing transactions.")
# 10.1.3 Numerator/denominator unit agreement
out.append("\n## Unit agreement: every share is transactions / transactions (rows / rows) or dollars / dollars (Transaction_Amount sums over the same row population). No rate mixes units. Asserted in build_stats.py.")
# 10.1.5 Nullable denominator: fiscal-year and department shares use full row count; unknown shares printed
for c in ["Fiscal_Year_Ending", "Department___Agency", "Merchant_Name"]:
    n_null = int(df[c].isna().sum())
    out.append(f"{c}: recorded={len(df)-n_null} null={n_null} null_share_pct={100*n_null/len(df):.2f}; determined + null shares sum to 100% by construction (denominator = {len(df)}).")
# Fiscal year field vs Transaction_Date consistency
df["Transaction_Date"] = pd.to_datetime(df["Transaction_Date"], unit="ms", errors="coerce")
out.append(f"\nTransaction_Date min={df.Transaction_Date.min()} max={df.Transaction_Date.max()} null={int(df.Transaction_Date.isna().sum())}")
# Metro fiscal year ending June 30: a transaction in Jul Y-1..Jun Y belongs to Fiscal_Year_Ending Y
def implied_fy(ts):
    if pd.isna(ts): return None
    return ts.year + 1 if ts.month >= 7 else ts.year
df["implied_fy"] = df["Transaction_Date"].apply(implied_fy)
both = df[df["implied_fy"].notna() & df["Fiscal_Year_Ending"].notna()]
mismatch = both[both["implied_fy"] != both["Fiscal_Year_Ending"]]
out.append(f"Fiscal-year consistency: rows with both Transaction_Date and Fiscal_Year_Ending recorded={len(both)}; implied FY (year ending June 30) != Fiscal_Year_Ending on {len(mismatch)} rows ({100*len(mismatch)/max(len(both),1):.2f}%).")
out.append(f"Mismatch sample:\n{mismatch.head(5).to_string() if len(mismatch) else 'none'}")
out.append(f"Fiscal_Year_Ending values by Transaction_Date calendar year (for readers who do not assume the June 30 convention):\n{pd.crosstab(df.Transaction_Date.dt.year, df.Fiscal_Year_Ending).to_string()}")
# Internal control: median by fiscal year should move gradually; a single-year jump would flag a definition/coverage change
med = df[amt > 0].groupby("Fiscal_Year_Ending")["Transaction_Amount"].median()
out.append(f"\n## Internal control: median positive amount by fiscal year\n{med.to_string()}")
open(PKG + "/data/audit_output.txt", "w").write("\n".join(out))
print("\n".join(out[:80]))
