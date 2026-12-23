"""Throwaway probe: Cardmarket's own product list (names, expansions) to check Scryfall's cardmarket ids."""
import gzip, json, urllib.request
UA = {"User-Agent": "warujie-prices-probe/1.0 (warujie.jp)"}
def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=600)
for name in ("products_singles_1.json", "products_nonsingles_1.json"):
    url = "https://downloads.s3.cardmarket.com/productCatalog/productList/" + name
    try:
        raw = get(url).read()
        d = json.loads(raw)
        print(name, list(d.keys()), {k: (len(v) if isinstance(v, list) else v) for k, v in d.items()})
        lst = d.get("products") or []
        print("sample", lst[:2])
        if name.startswith("products_singles"):
            with gzip.open("probe/out/cm_products.json.gz", "wt") as fh:
                json.dump(d, fh, separators=(",", ":"))
    except Exception as e:
        print(name, "failed", e)
