"""Throwaway probe 7 (card scan, 2026-12-25): every printing of two cards (Orcish Bowmasters, Thorin, Mountain-king) and
their pictures in the three sizes the site's scan asks for, so a photo-mode run can be replayed offline with Scryfall's
real pictures (special foils such as HOC 59, the surge foil of HOC 19, share the picture of their plain printing).
Only Scryfall's API and pictures. Not part of the price data."""
import json, os, time, urllib.parse
src = open(os.path.join(os.path.dirname(__file__), "fetch.py")).read().replace("\nmain()\n", "\n")
f1 = {}; exec(compile(src, "fetch.py", "exec"), f1)
get, pics, save = f1["get"], f1["pics"], f1["save"]
OUT = "probe_scan/out7"
NAMES = ["Orcish Bowmasters", "Thorin, Mountain-king"]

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

os.makedirs(OUT, exist_ok=True)
allc, n = {}, 0
for name in NAMES:
    time.sleep(0.15)
    c = json.loads(get("https://api.scryfall.com/cards/named?" + urllib.parse.urlencode({"exact": name})))
    prints = search_site(c["oracle_id"])
    allc[name] = [{"id": p["id"], "set": p["set"], "cn": p["collector_number"], "lang": p["lang"]} for p in prints]
    print(name, c["oracle_id"], "prints", len(prints))
    for p in prints:
        if p.get("image_status") == "missing": continue
        for i, u in enumerate(pics(p)):
            for size in ("small", "normal", "large"):
                if u.get(size) and save(u[size], f"{OUT}/img/{size}/{p['id']}_{i}.jpg"): n += 1
json.dump(allc, open(f"{OUT}/printings.json", "w"), ensure_ascii=False)
print("pictures", n)
