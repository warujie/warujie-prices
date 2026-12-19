"""Throwaway probe 4 (card scan, 2026-12-19): the printings and pictures behind 50 real scans of the owner's cards (only
which cards: no photos), so each step of the scan can be replayed offline against the pictures the phone compared.
Not part of the price data."""
import json, os, time, urllib.parse
src = open(os.path.join(os.path.dirname(__file__), "fetch.py")).read().replace("\nmain()\n", "\n")
f1 = {}; exec(compile(src, "fetch.py", "exec"), f1)
get, trim, pics, save, KEEP = f1["get"], f1["trim"], f1["pics"], f1["save"], f1["KEEP"]
KEEP += ["digital", "set_type", "artist", "games", "lang"]
OUT = "probe_scan/out4"
want = json.load(open("probe_scan/rec19_cards.json"))

def search_site(oid):   # the same search as the site's scan.js scanPrintsLoad()
    url = "https://api.scryfall.com/cards/search?" + urllib.parse.urlencode({"q": f"oracleid:{oid} (lang:en or lang:ja or lang:ph)",
        "unique": "prints", "include_multilingual": "true", "include_extras": "true", "order": "released"})
    out = []
    for page in range(8):
        if not url: break
        time.sleep(0.15)
        b = get(url)
        if not b: break
        d = json.loads(b); out += d.get("data", [])
        url = d.get("next_page") if d.get("has_more") else None
    return out

def ills(c):
    s = set()
    if c.get("illustration_id"): s.add(c["illustration_id"])
    for f in c.get("card_faces") or []:
        if f.get("illustration_id"): s.add(f["illustration_id"])
    return s

os.makedirs(OUT, exist_ok=True)
allc, n = {}, 0
for oid, w in want.items():
    prints = [trim(c) for c in search_site(oid)]
    ent = {tuple(e) for e in w["entries"]}
    keyed = [p for p in prints if (p["set"], p["collector_number"], p["lang"]) in ent or p["id"] in w["ids"]]
    il = set().union(*[ills(p) for p in keyed]) if keyed else set()
    use = [p for p in prints if p["id"] in w["ids"] or (ills(p) & il)]
    allc[oid] = {"prints": prints, "pictured": [p["id"] for p in use]}
    print(oid, prints[0]["name"] if prints else "?", "prints", len(prints), "same art", len(use))
    for p in use:
        if p.get("image_status") == "missing": continue
        for i, u in enumerate(pics(p)):
            for size in ("small", "normal"):
                if u.get(size) and save(u[size], f"{OUT}/img/{size}/{p['id']}_{i}.jpg"): n += 1
json.dump({"cards": allc}, open(f"{OUT}/printings.json", "w"), ensure_ascii=False)
print("pictures", n)
