"""Throwaway probe 2 (card scan, 2026-12-12): old cards whose Japanese printings may have no or poor pictures on
Scryfall (owner's Japanese 5th-edition-era Armageddon went in as English). Keeps every en/ja printing whatever its
image_status, plus counts of Japanese printings by picture quality. Not part of the price data."""
import json, os, sys, urllib.parse
sys.path.insert(0, os.path.dirname(__file__))
import importlib.util
spec = importlib.util.spec_from_file_location("f1", os.path.join(os.path.dirname(__file__), "fetch.py"))
src = open(spec.origin).read().replace("\nmain()\n", "\n")
f1 = {}; exec(compile(src, "fetch.py", "exec"), f1)
get, search, trim, pics, save = f1["get"], f1["search"], f1["trim"], f1["pics"], f1["save"]
OUT = "probe_scan/out2"
CARDS = ["Armageddon", "Wrath of God", "Shivan Dragon", "Serra Angel", "Counterspell", "Dark Ritual", "Lightning Bolt",
         "Giant Growth", "Disenchant", "Hypnotic Specter", "Birds of Paradise", "Llanowar Elves", "Swords to Plowshares",
         "Unsummon", "Terror", "Pacifism", "Shock", "Wild Growth", "Stone Rain", "Sengir Vampire", "Prodigal Sorcerer",
         "Icy Manipulator", "Howling Mine", "Fireball", "Tranquility", "Lord of Atlantis", "Mahamoti Djinn", "Royal Assassin"]
def count(q):
    b = get("https://api.scryfall.com/cards/search?" + urllib.parse.urlencode({"q": q, "unique": "prints", "include_multilingual": "true"}))
    return json.loads(b).get("total_cards") if b else None
os.makedirs(OUT, exist_ok=True)
stats = {q: count(q) for q in ["lang:ja", "lang:ja is:hires", "lang:ja year<2003", "lang:ja year<2003 is:hires", "lang:ja year>=2003 is:hires", "lang:ja year>=2003"]}
print(stats)
allc = {}
for name in CARDS:
    b = get("https://api.scryfall.com/cards/named?" + urllib.parse.urlencode({"exact": name}))
    if not b: print("no card", name); continue
    oid = json.loads(b)["oracle_id"]
    prints = [trim(c) for c in search(f"oracleid:{oid} (lang:en or lang:ja)")]
    allc[oid] = {"name": name, "prints": prints}
    st = {}
    for p in prints: st.setdefault(p["lang"], {}).setdefault(p.get("image_status"), 0); st[p["lang"]][p.get("image_status")] += 1
    print(name, st)
json.dump({"cards": allc, "stats": stats}, open(f"{OUT}/printings.json", "w"), ensure_ascii=False)
n = 0
for oid, v in allc.items():
    for p in v["prints"]:
        for i, u in enumerate(pics(p)):
            for size in ("small", "normal"):
                if u.get(size) and save(u[size], f"{OUT}/img/{size}/{p['id']}_{i}.jpg"): n += 1
print("pictures", n)
