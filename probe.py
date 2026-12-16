# Throwaway probe: Scryfall JSON for Japanese placeholder printings + their English printings, and English art crops / normal pictures.
import json, os, time, urllib.request
UA = {"User-Agent": "warujie.jp-probe/1.0 (mockup check)", "Accept": "application/json"}
def get(url, binary=False):
    for k in range(5):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                b = r.read(); return b if binary else json.loads(b)
        except Exception as e:
            print("retry", url, e); time.sleep(2 + 3 * k)
    return None
os.makedirs("probe_out/jb/img", exist_ok=True)
cards = {}
for line in open("jbids.txt"):
    ja, en = line.split()
    for i in (ja, en):
        time.sleep(0.15); c = get("https://api.scryfall.com/cards/" + i)
        if c: cards[i] = c
    e = cards.get(en)
    if e and e.get("image_uris"):
        for k in ("art_crop", "normal", "large"):
            time.sleep(0.12); b = get(e["image_uris"][k], True)
            if b:
                d = f"probe_out/jb/img/{k}/front/{en[0]}/{en[1]}"; os.makedirs(d, exist_ok=True)
                open(f"{d}/{en}.jpg", "wb").write(b)
json.dump(cards, open("probe_out/jb/cards.json", "w"), ensure_ascii=False)
print("cards", len(cards))
