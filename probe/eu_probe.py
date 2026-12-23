"""Throwaway probe: non-English printings' Scryfall prices (all_cards), for checking EU prices."""
import gzip, json, urllib.request, io
UA = {"User-Agent": "warujie-prices-probe/1.0 (warujie.jp)", "Accept": "application/json"}
def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=1200)
print(json.dumps(json.load(get("https://api.scryfall.com/cards/eab6c852-6674-49ed-a344-b3c62fdf5ef3")).get("prices")))
bulk = json.load(get("https://api.scryfall.com/bulk-data"))
item = next(b for b in bulk["data"] if b["type"] == "all_cards")
url = item.get("jsonl_download_uri") or item["download_uri"]
print("reading", url)
resp = get(url)
stream = gzip.GzipFile(fileobj=resp) if url.endswith(".gz") else resp
out = {}
n = 0
for line in io.TextIOWrapper(stream, encoding="utf-8"):
    line = line.strip().rstrip(",")
    if not line.startswith("{"):
        continue
    c = json.loads(line)
    n += 1
    if c.get("lang") == "en":
        continue
    p = c.get("prices") or {}
    if not any(p.get(k) for k in ("usd", "usd_foil", "usd_etched", "eur", "eur_foil", "eur_etched", "tix")):
        continue
    out[c["id"]] = [c.get("name"), c.get("set"), c.get("collector_number"), c.get("lang"),
                    p.get("usd"), p.get("usd_foil"), p.get("eur"), p.get("eur_foil"),
                    c.get("cardmarket_id"), c.get("finishes"), p.get("tix")]
print(n, "cards;", len(out), "non-English with prices")
with gzip.open("probe/out/nonen.json.gz", "wt") as fh:
    json.dump(out, fh, separators=(",", ":"))
