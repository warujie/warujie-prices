"""Throwaway probe: Scryfall default cards (id, name, set, number, lang, prices,
cardmarket id) and Cardmarket's price guide rows, for checking EU prices."""
import gzip, json, urllib.request
UA = {"User-Agent": "warujie-prices-probe/1.0 (warujie.jp)", "Accept": "application/json"}
def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=600)
bulk = json.load(get("https://api.scryfall.com/bulk-data"))
item = next(b for b in bulk["data"] if b["type"] == "default_cards")
url = item.get("jsonl_download_uri") or item["download_uri"]
print("reading", url)
raw = get(url).read()
if raw[:2] == b"\x1f\x8b":
    raw = gzip.decompress(raw)
text = raw.decode("utf-8")
if text.lstrip().startswith("["):
    cards = json.loads(text)
else:
    cards = [json.loads(l) for l in text.splitlines() if l.strip()]
out = {}
for c in cards:
    p = c.get("prices") or {}
    out[c["id"]] = [c.get("name"), c.get("set"), c.get("collector_number"), c.get("lang"),
                    p.get("usd"), p.get("usd_foil"), p.get("eur"), p.get("eur_foil"),
                    c.get("cardmarket_id"), c.get("finishes"), c.get("promo_types"), c.get("tcgplayer_id")]
print(len(out), "cards")
with gzip.open("probe/out/scry.json.gz", "wt") as fh:
    json.dump(out, fh, separators=(",", ":"))
guide = json.load(get("https://downloads.s3.cardmarket.com/productCatalog/priceGuide/price_guide_1.json"))
print("guide keys", list(guide.keys()), len(guide.get("priceGuides") or []))
print("sample", (guide.get("priceGuides") or [None])[0])
with gzip.open("probe/out/guide.json.gz", "wt") as fh:
    json.dump(guide, fh, separators=(",", ":"))
