"""Throwaway probe 9 (card scan, 2026-12-26): every printing of the cards on four table photos (named below) with their
pictures in the three sizes the site's scan asks for, so the photo-mode runs can be replayed offline with Scryfall's real
pictures (basic lands: only the printings sharing the artwork named). Only Scryfall's API and pictures (the photos
themselves never leave the sandbox). Not part of the price data."""
import json, os, time, urllib.parse
src = open(os.path.join(os.path.dirname(__file__), "fetch.py")).read().replace("\nmain()\n", "\n")
f1 = {}; exec(compile(src, "fetch.py", "exec"), f1)
get, pics, save = f1["get"], f1["pics"], f1["save"]
OUT = "probe_scan/out9"
NAMES = ["Curious Farm Animals", "The Wandering Minstrel", "Waterbending Lesson", "Gysahl Greens", "Basking Broodscale",
    "Razor Rings", "White Auracite", "Shared Roots", "Meteor Sword", "Badgermole", "Earth Kingdom Soldier",
    "Beetle-Headed Merchants", "Long Feng, Grand Secretariat", "Ruinous Waterbending", "Cat-Owl", "Swampsnare Trap",
    "Mystic Compass", "Mysidian Elder", "Giant Koi", "White Lotus Hideout", "Gold Myr", "Zhao, Ruthless Admiral",
    "Avatar Destiny", "Obyra, Dreaming Duelist"]
BASICS = {"Mountain": ("snc", "278"), "Swamp": ("fin", "302"), "Island": ("tla", "283")}   # name: a printing with the artwork

def search_site(oid, pages=8):   # the same search as the site's scan.js scanPrintsLoad()
    url = "https://api.scryfall.com/cards/search?" + urllib.parse.urlencode({"q": f"oracleid:{oid} (lang:en or lang:ja or lang:ph)",
        "unique": "prints", "include_multilingual": "true", "include_extras": "true", "order": "released"})
    out = []
    for page in range(pages):
        if not url: break
        time.sleep(0.15)
        b = get(url)
        if not b: break
        d = json.loads(b); out += d.get("data", [])
        url = d.get("next_page") if d.get("has_more") else None
    return out

def ills(p):
    return {f.get("illustration_id") for f in (p.get("card_faces") or [p]) if f.get("illustration_id")} | ({p["illustration_id"]} if p.get("illustration_id") else set())

os.makedirs(OUT, exist_ok=True)
allc, n = {}, 0
for name in NAMES + list(BASICS):
    time.sleep(0.15)
    c = json.loads(get("https://api.scryfall.com/cards/named?" + urllib.parse.urlencode({"exact": name})))
    prints = search_site(c["oracle_id"])
    if name in BASICS:
        s, cn = BASICS[name]
        keep = set().union(*[ills(p) for p in prints if p["set"] == s and p["collector_number"] == cn])
        prints = [p for p in prints if ills(p) & keep]
    allc[name] = [{"id": p["id"], "set": p["set"], "cn": p["collector_number"], "lang": p["lang"]} for p in prints]
    print(name, c["oracle_id"], "prints", len(prints))
    for p in prints:
        if p.get("image_status") == "missing": continue
        for i, u in enumerate(pics(p)):
            for size in ("small", "normal", "large"):
                if u.get(size) and save(u[size], f"{OUT}/img/{size}/{p['id']}_{i}.jpg"): n += 1
json.dump(allc, open(f"{OUT}/printings.json", "w"), ensure_ascii=False)
print("pictures", n)
