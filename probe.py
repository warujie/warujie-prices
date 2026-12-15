import json, os, time, urllib.request
UA = "warujie.jp-probe/1.0 (layout mockups)"
want = set(l.strip() for l in open("want.txt") if l.strip())
for r in json.load(open("probe_out/placeholders.json")):
    if r["name"] not in want or "en_id" not in r: continue
    i = r["en_id"]
    for size in ("small", "normal"):
        p = f"probe_out/img/{size}/front/{i[0]}/{i[1]}/{i}.jpg"
        if os.path.exists(p): continue
        os.makedirs(os.path.dirname(p), exist_ok=True); time.sleep(0.15)
        try: open(p, "wb").write(urllib.request.urlopen(urllib.request.Request(f"https://cards.scryfall.io/{size}/front/{i[0]}/{i[1]}/{i}.jpg", headers={"User-Agent": UA}), timeout=60).read())
        except Exception as e: print("img", i, e)
print("ok")
