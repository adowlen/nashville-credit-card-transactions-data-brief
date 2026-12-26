import json, os, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = json.load(open(PKG + "/stats.json"))
plt.rcParams.update({"font.size": 9, "axes.edgecolor": "#444444", "axes.labelcolor": "#222222", "text.color": "#222222", "xtick.color": "#333333", "ytick.color": "#333333"})
AMBER = "#D98E00"; TEAL = "#0F766E"; CHAR = "#2B2B2B"
NOTE = "Source: Metro Nashville Credit Card Transactions (ArcGIS FeatureServer layer 0), pulled 2026-12-26. Amounts as recorded; negative amounts are refunds/credits included in net totals."

def barh(rows, labels, values, xlabel, fname, color, fmt="{:,.0f}"):
    rows = rows[::-1]; labels = labels[::-1]; values = values[::-1]
    fig, ax = plt.subplots(figsize=(7.2, max(2.8, .48 * len(rows) + 1.2)))
    ax.barh(labels, values, color=color)
    for i, v in enumerate(values):
        ax.text(v, i, "  " + fmt.format(v), va="center", fontsize=8)
    ax.set_xlabel(xlabel); ax.spines[["top", "right"]].set_visible(False)
    ax.ticklabel_format(useOffset=False, style="plain", axis="x")
    ax.set_xlim(0, max(values) * 1.22)
    fig.text(.01, .01, NOTE, fontsize=7, color="#555555", ha="left", wrap=True)
    fig.tight_layout(rect=[0, .06, 1, 1]); fig.savefig(PKG + "/charts/" + fname, dpi=200); plt.close(fig)

dept = S["department_top"][:10]
barh(dept, [r["group"] for r in dept], [r["total_amount"] for r in dept],
     "Net dollars, all 99,450 transactions (department as recorded)", "chart_department_dollars.png", CHAR, fmt="${:,.0f}")
merch = S["merchant_top"][:10]
barh(merch, [r["group"] for r in merch], [r["total_amount"] for r in merch],
     "Net dollars, all 99,450 transactions (merchant name as recorded)", "chart_merchant_dollars.png", TEAL, fmt="${:,.0f}")
fy = S["fiscal_year"]
fig, ax = plt.subplots(figsize=(7.2, 3.6))
ax.bar([str(r["fiscal_year_ending"]) for r in fy], [r["rows"] for r in fy], color=AMBER)
for i, r in enumerate(fy):
    ax.text(i, r["rows"] + 250, f"{r['rows']:,}", ha="center", fontsize=8)
ax.set_ylabel("Transactions"); ax.set_xlabel("Fiscal year ending (as recorded in Fiscal_Year_Ending)")
ax.spines[["top", "right"]].set_visible(False)
fig.text(.01, .01, NOTE, fontsize=7, color="#555555", ha="left", wrap=True)
fig.tight_layout(rect=[0, .08, 1, 1]); fig.savefig(PKG + "/charts/chart_fiscal_year_volume.png", dpi=200); plt.close(fig)
bands = S["amount_bands_positive"]
fig, ax = plt.subplots(figsize=(7.2, 3.6))
ax.bar([r["band"] for r in bands], [r["rows"] for r in bands], color=TEAL)
for i, r in enumerate(bands):
    ax.text(i, r["rows"] + 400, f"{r['rows']:,}", ha="center", fontsize=8)
ax.set_ylabel("Transactions (positive amounts only, 95,222)")
ax.set_xlabel("Transaction amount band (dollars)")
ax.spines[["top", "right"]].set_visible(False)
fig.text(.01, .01, NOTE, fontsize=7, color="#555555", ha="left", wrap=True)
fig.tight_layout(rect=[0, .08, 1, 1]); fig.savefig(PKG + "/charts/chart_amount_bands.png", dpi=200); plt.close(fig)
print("charts done")
