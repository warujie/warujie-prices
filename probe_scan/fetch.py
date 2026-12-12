"""Throwaway probe (card scan accuracy, 2026-12-12): Scryfall printings and pictures of a few cards, to test
how the phone can tell a card's printing, language and foil from the camera picture. Not part of the price data."""
import json, os, random, time, urllib.parse, urllib.request

UA = {"User-Agent": "warujie.jp card-scan probe (contact via warujie.jp)", "Accept": "application/json"}
OUT = "probe_scan/out"
CARDS = """Sol Ring|Lightning Bolt|Counterspell|Swords to Plowshares|Llanowar Elves|Arcane Signet|Command Tower|Cultivate|
Evolving Wilds|Opt|Brainstorm|Ponder|Dark Ritual|Thoughtseize|Fatal Push|Path to Exile|Negate|Shock|Duress|Murder|
Lightning Strike|Serra Angel|Shivan Dragon|Mind Stone|Rampant Growth|Beast Within|Chaos Warp|Swiftfoot Boots|
Lightning Greaves|Esper Sentinel|The One Ring|Sheoldred, the Apocalypse|Orcish Bowmasters|Fable of the Mirror-Breaker|
Monastery Swiftspear|Lotus Petal|Ancient Tomb|Cyclonic Rift|Rhystic Study|Smothering Tithe|Demonic Tutor|
Thalia, Guardian of Thraben|Ragavan, Nimble Pilferer|Giant Growth|Unholy Strength|Llanowar Wastes|Fabled Passage|
Heroic Intervention|Teferi's Protection|Ornithopter""".replace("\n", "").split("|")
last = [0.0]

def get(url, accept_json=True, tries=4):
    for k in range(tries):
        wait = 0.12 - (time.time() - last[0])
        if wait > 0: time.sleep(wait)
        last[0] = time.time()
        try:
            req = urllib.request.Request(url, headers=UA if accept_json else {"User-Agent": UA["User-Agent"]})
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read()
        except Exception as e:
            print("retry", url, e); time.sleep(2 + 3 * k)
    return None

def search(q):
    url = "https://api.scryfall.com/cards/search?" + urllib.parse.urlencode({"q": q, "unique": "prints", "include_multilingual": "true", "order": "released", "dir": "desc"})
    out = []
    while url:
        b = get(url)
        if not b: break
        d = json.loads(b)
        out += d.get("data", [])
        url = d.get("next_page") if d.get("has_more") and len(out) < 600 else None
    return out

KEEP = ["id", "oracle_id", "name", "printed_name", "lang", "set", "set_name", "collector_number", "released_at", "rarity", "layout",
        "illustration_id", "frame", "border_color", "full_art", "textless", "frame_effects", "finishes", "promo", "promo_types",
        "image_status", "highres_image", "image_uris", "card_faces", "variation", "security_stamp"]

def trim(c):
    t = {k: c[k] for k in KEEP if k in c}
    if "card_faces" in t:
        t["card_faces"] = [{k: f.get(k) for k in ("name", "printed_name", "illustration_id", "image_uris") if k in f} for f in t["card_faces"]]
    return t

def pics(c):
    if c.get("image_uris"): return [c["image_uris"]]
    return [f["image_uris"] for f in c.get("card_faces", []) if f.get("image_uris")]

def save(url, path):
    if os.path.exists(path): return True
    b = get(url, accept_json=False)
    if not b: return False
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "wb").write(b)
    return True

def main():
    os.makedirs(OUT, exist_ok=True)
    rnd = random.Random(7)
    allcards = {}
    for name in CARDS:
        b = get("https://api.scryfall.com/cards/named?" + urllib.parse.urlencode({"exact": name}))
        if not b: print("no card", name); continue
        oid = json.loads(b)["oracle_id"]
        prints = [trim(c) for c in search(f"oracleid:{oid} (lang:en or lang:ja)")]
        prints = [p for p in prints if p.get("image_status") not in ("missing", "placeholder")]
        ja = [p for p in prints if p["lang"] == "ja"]
        en = [p for p in prints if p["lang"] == "en"][:60]
        prints = en + ja
        allcards[oid] = {"name": name, "prints": prints}
        print(name, len(en), len(ja))
    # foil star: foil-only modern printings (their pictures show the star) and nonfoil ones (the dot)
    star = [trim(c) for c in search("frame:2015 is:foil -is:nonfoil -is:digital (lang:en or lang:ja) -t:basic")]
    dot = [trim(c) for c in search("frame:2015 is:nonfoil -is:foil -is:digital (lang:en or lang:ja) -t:basic year>=2019 r:r")]
    rnd.shuffle(star); rnd.shuffle(dot)
    extra = {"star": [p for p in star if p.get("image_status") not in ("missing", "placeholder")][:80],
             "dot": [p for p in dot if p.get("image_status") not in ("missing", "placeholder")][:80]}
    json.dump({"cards": allcards, "extra": extra}, open(f"{OUT}/printings.json", "w"), ensure_ascii=False)
    n = 0
    for oid, v in allcards.items():
        for p in v["prints"]:
            for i, u in enumerate(pics(p)):
                for size in ("small", "normal", "large"):
                    if u.get(size) and save(u[size], f"{OUT}/img/{size}/{p['id']}_{i}.jpg"): n += 1
    for kind, lst in extra.items():
        for p in lst:
            u = pics(p)[0] if pics(p) else None
            if u:
                for size in ("small", "normal", "large"):
                    if u.get(size): save(u[size], f"{OUT}/img/{size}/{p['id']}_0.jpg"); n += 1
    print("pictures", n)

main()
