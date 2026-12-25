"""Throwaway probe 8 (card scan, 2026-12-25): every printing of the cards on three table photos (named below) with their
pictures in the three sizes the site's scan asks for, so the photo-mode runs can be replayed offline with Scryfall's real
pictures. Only Scryfall's API and pictures (the photos themselves never leave the sandbox). Not part of the price data."""
import json, os, time, urllib.parse
src = open(os.path.join(os.path.dirname(__file__), "fetch.py")).read().replace("\nmain()\n", "\n")
f1 = {}; exec(compile(src, "fetch.py", "exec"), f1)
get, pics, save = f1["get"], f1["pics"], f1["save"]
OUT = "probe_scan/out8"
NAMES = ["Cauldron Familiar", "Ygra, Eater of All", "Night's Whisper", "Skullsnatcher", "Pippin, Warden of Isengard",
    "Arcbound Ravager", "Takenuma, Abandoned Mire", "Gyome, Master Chef", "Glissa Sunslayer", "Bilbo, Fellow Conspirator",
    "Ornithopter", "Garruk's Uprising", "Veil of Summer", "Staff of Domination", "Karametra's Acolyte", "Fanatic of Rhonas",
    "Selvala, Heart of the Wilds", "Ghalta, Primal Hunger", "Sylvan Library", "Glóin the Mighty", "Troop of Ponies",
    "Thranduil, the Elvenking", "The Arkenstone", "Kíli the Resourceful", "Bilbo, Thief in the Night", "Radagast of Rhosgobel"]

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
    c = json.loads(get("https://api.scryfall.com/cards/named?" + urllib.parse.urlencode({"fuzzy": name})))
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
