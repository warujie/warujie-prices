"""Throwaway probe (never merge): card pictures and mana symbols for the metagame mockups.
Scryfall etiquette: a real User-Agent, at least 100 ms between API requests, the image CDN for pictures."""
import json, os, time, urllib.request
UA = {"User-Agent": "WarujieMockups/1.0 (warujie.jp)", "Accept": "application/json"}
OUT = "probe_out"
os.makedirs(OUT + "/art", exist_ok=True); os.makedirs(OUT + "/small", exist_ok=True); os.makedirs(OUT + "/normal", exist_ok=True); os.makedirs(OUT + "/sym", exist_ok=True)
def get(url, data=None, accept="application/json"):
    h = dict(UA); h["Accept"] = accept
    if data is not None: h["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=h)
    for i in range(4):
        try:
            with urllib.request.urlopen(req, timeout=60) as r: return r.read()
        except Exception as e:
            print("retry", url, e); time.sleep(2 + i * 3)
    return None
ids = json.load(open("probe/ids.json"))
want = {}
for kind in ("art", "small", "normal"):
    for i in ids.get(kind, []): want.setdefault(i, set()).add(kind)
uris = {}
allids = sorted(want)
for k in range(0, len(allids), 75):
    body = json.dumps({"identifiers": [{"id": i} for i in allids[k:k + 75]]}).encode()
    raw = get("https://api.scryfall.com/cards/collection", body); time.sleep(0.15)
    if not raw: continue
    for c in json.loads(raw)["data"]:
        iu = c.get("image_uris") or ((c.get("card_faces") or [{}])[0].get("image_uris")) or {}
        uris[c["id"]] = iu
print("cards", len(uris))
n = 0
for i, kinds in want.items():
    iu = uris.get(i) or {}
    for kind in kinds:
        src = iu.get("art_crop" if kind == "art" else kind)
        if not src: continue
        dest = f"{OUT}/{kind}/{i}.jpg"
        if os.path.exists(dest): continue
        b = get(src, accept="image/*"); time.sleep(0.05)
        if b: open(dest, "wb").write(b); n += 1
print("images", n)
sym = json.loads(get("https://api.scryfall.com/symbology"))["data"]; time.sleep(0.15)
for s in sym:
    code = s["symbol"].strip("{}").replace("/", "")
    b = get(s["svg_uri"], accept="image/svg+xml"); time.sleep(0.05)
    if b: open(f"{OUT}/sym/{code}.svg", "wb").write(b)
print("symbols", len(sym))
