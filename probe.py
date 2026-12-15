"""Throwaway probe: how many database pictures are Scryfall placeholders, and the English pictures of some."""
import json, os, time, urllib.request, urllib.error
UA = {"User-Agent": "warujie.jp-probe/1.0 (layout mockups)", "Accept": "application/json", "Content-Type": "application/json"}
def post(ids):
    for attempt in range(6):
        time.sleep(0.6 + attempt * 3)
        req = urllib.request.Request("https://api.scryfall.com/cards/collection", data=json.dumps({"identifiers": ids}).encode(), headers=UA)
        try: return json.load(urllib.request.urlopen(req, timeout=60))["data"]
        except urllib.error.HTTPError as e:
            if e.code != 429: raise
    raise RuntimeError("rate limited")
ids = open("ids.txt").read().split()
os.makedirs("probe_out", exist_ok=True)
rows = []
for k in range(0, len(ids), 75):
    for c in post([{"id": i} for i in ids[k:k + 75]]):
        rows.append({"id": c["id"], "name": c["name"], "lang": c.get("lang"), "set": c["set"], "cn": c["collector_number"],
                     "st": c.get("image_status"), "rel": c.get("released_at")})
from collections import Counter
ph = [r for r in rows if r["st"] in ("placeholder", "missing")]
summary = {"rows": len(rows), "status": Counter(r["st"] for r in rows), "lang": Counter(r["lang"] for r in rows),
           "placeholder_by_set": Counter(r["set"] for r in ph).most_common(60)}
# the English printing at the same set and number
en = {}
for k in range(0, len(ph), 75):
    try:
        for c in post([{"set": r["set"], "collector_number": r["cn"]} for r in ph[k:k + 75]]):
            en[(c["set"], c["collector_number"])] = c
    except Exception as e: print("en batch", k, e)
have = 0
for r in ph:
    c = en.get((r["set"], r["cn"]))
    if c and c.get("lang") == "en" and c.get("image_status") in ("highres_scan", "lowres"):
        r["en_id"] = c["id"]; r["en_st"] = c["image_status"]; have += 1
summary["placeholder_with_english_scan"] = have
json.dump(summary, open("probe_out/summary.json", "w"), indent=1)
json.dump(ph, open("probe_out/placeholders.json", "w"), indent=0)
want = set(open("want.txt").read().split())
got = 0
for r in ph:
    if r["name"] not in want or "en_id" not in r: continue
    i = r["en_id"]
    for size in ("small", "normal"):
        p = f"probe_out/img/{size}/front/{i[0]}/{i[1]}/{i}.jpg"
        os.makedirs(os.path.dirname(p), exist_ok=True)
        time.sleep(0.12)
        try:
            open(p, "wb").write(urllib.request.urlopen(urllib.request.Request(f"https://cards.scryfall.io/{size}/front/{i[0]}/{i[1]}/{i}.jpg", headers={"User-Agent": UA["User-Agent"]}), timeout=60).read())
            got += 1
        except Exception as e: print("img", i, e)
print(json.dumps(summary)[:3000]); print("images", got)
