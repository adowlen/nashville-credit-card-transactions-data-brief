import requests, csv, json, os
PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://services2.arcgis.com/HdTo6HJqh92wn4D8/ArcGIS/rest/services/Metro_Credit_Card_Transactions_view/FeatureServer/0"
s = requests.Session()
meta = s.get(BASE, params={"f": "json"}, timeout=60).json()
fields = [f["name"] for f in meta["fields"]]
count = s.get(BASE + "/query", params={"where": "1=1", "returnCountOnly": "true", "f": "json"}, timeout=60).json()["count"]
rows = []
offset = 0
while True:
    r = s.get(BASE + "/query", params={"where": "1=1", "outFields": "*", "returnGeometry": "false",
                                       "orderByFields": "OBJECTID ASC", "resultOffset": offset,
                                       "resultRecordCount": 2000, "f": "json"}, timeout=120)
    r.raise_for_status()
    feats = r.json().get("features", [])
    for f in feats:
        rows.append(dict(f["attributes"]))
    offset += len(feats)
    if not feats or offset >= count:
        break
print("rows", len(rows), "server_count", count)
assert len(rows) == count, "pulled rows do not match server count"
with open(PKG + "/data/nashville_credit_card_raw.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=fields)
    w.writeheader()
    for row in rows:
        w.writerow({k: row.get(k) for k in fields})
json.dump({"service": BASE, "dataset": "Metro_Credit_Card_Transactions_view, Metropolitan Government of Nashville and Davidson County",
           "server_count": count, "pulled_rows": len(rows), "pulled_at": "2026-12-26",
           "editingInfo_dataLastEditDate_epoch_ms": meta.get("editingInfo", {}).get("dataLastEditDate"),
           "fields": fields}, open(PKG + "/data/pull_log.json", "w"), indent=1)
