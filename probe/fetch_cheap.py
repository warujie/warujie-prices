"""Throwaway probe (never merge): each card's cheapest paper price from Scryfall's default_cards bulk file,
in cheap.json.gz's shape, so the metagame mockups show real deck prices."""
import gzip, io, json, time, urllib.request
UA = {"User-Agent": "WarujieMockups/1.0 (warujie.jp)", "Accept": "application/json"}
def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=600) as r: return r.read()
bulk = json.loads(get("https://api.scryfall.com/bulk-data"))["data"]
d = next(b for b in bulk if b["type"] == "default_cards")
uri = d.get("jsonl_download_uri") or d["download_uri"]
time.sleep(0.2)
raw = get(uri)
print("bulk", uri, len(raw))
if raw[:2] == b"\x1f\x8b": raw = gzip.decompress(raw)
text = raw.decode("utf-8")
lines = text.splitlines() if not text.lstrip().startswith("[") else None
cards = (json.loads(l) for l in lines if l.strip() and l.strip() not in "[]") if lines is not None else iter(json.loads(text))
out = {}
RAR = {"common": "c", "uncommon": "u", "rare": "r", "mythic": "m", "special": "r", "bonus": "m"}
for c in cards:
    if not isinstance(c, dict): continue
    name = c.get("name")
    if not name: continue
    p = c.get("prices") or {}
    row = out.setdefault(name, [None, None, "", None, None, None])
    paper = "paper" in (c.get("games") or [])
    if paper and not c.get("digital"):
        for i, keys in ((0, ("usd", "usd_foil")), (1, ("eur", "eur_foil"))):
            v = p.get(keys[0]); vf = p.get(keys[1])
            if v:
                v = int(round(float(v) * 100)); row[i] = v if row[i] is None else min(row[i], v)
            elif vf:
                vf = int(round(float(vf) * 100)); row[4 + i] = vf if row[4 + i] is None else min(row[4 + i], vf)
    if "arena" in (c.get("games") or []):
        r = RAR.get(c.get("rarity"), "c")
        if not row[2] or "cumr".index(r) < "cumr".index(row[2]): row[2] = r
    if p.get("tix"):
        t = int(round(float(p["tix"]) * 100)); row[3] = t if row[3] is None else min(row[3], t)
final = {}
for n, r in out.items():
    usd = r[0] if r[0] is not None else r[4]; eur = r[1] if r[1] is not None else r[5]
    if usd is None and eur is None and not r[2] and r[3] is None: continue
    final[n] = [usd, eur, r[2], r[3]]
import os
os.makedirs("probe_out", exist_ok=True)
open("probe_out/cheap.json.gz", "wb").write(gzip.compress(json.dumps({"version": 1, "date": time.strftime("%Y-%m-%d"), "fields": ["usd", "eur", "arena", "tix"], "cards": final}, separators=(",", ":")).encode()))
print("cards", len(final))
