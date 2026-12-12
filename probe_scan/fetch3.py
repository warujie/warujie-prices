"""Throwaway probe 3 (card scan, 2026-12-12): the owner's test cards (Bouncing Beebles, Elesh Norn incl. Phyrexian,
Armageddon) in every English, Japanese and Phyrexian printing, all picture sizes, whatever the image_status. Not part of
the price data."""
import json, os, time, urllib.parse
src = open(os.path.join(os.path.dirname(__file__), "fetch.py")).read().replace("\nmain()\n", "\n")
f1 = {}; exec(compile(src, "fetch.py", "exec"), f1)
get, trim, pics, save = f1["get"], f1["trim"], f1["pics"], f1["save"]
OUT = "probe_scan/out3"
def search(q):
    url = "https://api.scryfall.com/cards/search?" + urllib.parse.urlencode({"q": q, "unique": "prints", "include_multilingual": "true", "order": "released", "dir": "desc"})
    out = []
    while url:
        time.sleep(0.3)
        b = get(url)
        if not b: break
        d = json.loads(b); out += d.get("data", [])
        url = d.get("next_page") if d.get("has_more") else None
    return out
os.makedirs(OUT, exist_ok=True)
allc = {}
for name in ["Bouncing Beebles", "Elesh Norn, Grand Cenobite", "Armageddon"]:
    time.sleep(0.5)
    b = get("https://api.scryfall.com/cards/named?" + urllib.parse.urlencode({"exact": name}))
    if not b: print("no card", name); continue
    oid = json.loads(b)["oracle_id"]
    prints = [trim(c) for c in search(f"oracleid:{oid} (lang:en or lang:ja or lang:ph)")]
    allc[oid] = {"name": name, "prints": prints}
    for p in prints: print(name, p["set"], p["collector_number"], p["lang"], p.get("image_status"), p.get("frame"), p.get("border_color"), p.get("finishes"), (p.get("illustration_id") or "")[:8], p.get("promo_types"))
json.dump({"cards": allc}, open(f"{OUT}/printings.json", "w"), ensure_ascii=False)
n = 0
for oid, v in allc.items():
    for p in v["prints"]:
        for i, u in enumerate(pics(p)):
            for size in ("small", "normal", "large"):
                if u.get(size):
                    time.sleep(0.05)
                    if save(u[size], f"{OUT}/img/{size}/{p['id']}_{i}.jpg"): n += 1
print("pictures", n)
