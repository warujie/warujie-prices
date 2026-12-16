"""Throwaway probe: the English picture, artist and art crop of each placeholder printing (same set and number, or the twin set)."""
import json, time, urllib.request, urllib.error
UA = {"User-Agent": "warujie.jp-probe/1.0 (layout mockups)", "Accept": "application/json", "Content-Type": "application/json"}
TWIN = {"4bb": "4ed", "bchr": "chr", "fbb": "3ed"}
def post(ids):
    for attempt in range(6):
        time.sleep(0.6 + attempt * 3)
        req = urllib.request.Request("https://api.scryfall.com/cards/collection", data=json.dumps({"identifiers": ids}).encode(), headers=UA)
        try: return json.load(urllib.request.urlopen(req, timeout=60))["data"]
        except urllib.error.HTTPError as e:
            if e.code != 429: raise
    raise RuntimeError("rate limited")
ph = json.load(open("probe_out/placeholders.json"))
ids = [{"id": r["en_id"]} for r in ph if r.get("en_id")]
twin = [r for r in ph if not r.get("en_id") and r["set"] in TWIN]
got = {}
for k in range(0, len(ids), 75):
    for c in post(ids[k:k + 75]): got[c["id"]] = c
tw = {}
for k in range(0, len(twin), 75):
    for c in post([{"set": TWIN[r["set"]], "collector_number": r["cn"]} for r in twin[k:k + 75]]): tw[(c["set"], c["collector_number"])] = c
out = {}
for r in ph:
    c = got.get(r.get("en_id")) if r.get("en_id") else tw.get((TWIN.get(r["set"]), r["cn"]))
    if not c or c.get("lang") != "en" or c.get("image_status") not in ("highres_scan", "lowres"): continue
    if c.get("name") != r["name"]: continue
    faces = c.get("card_faces") or []
    out[r["id"]] = [c["id"], c.get("artist") or (faces[0].get("artist") if faces else ""), c.get("set"), c.get("collector_number")]
json.dump(out, open("probe_out/en_pictures.json", "w"), ensure_ascii=False, separators=(",", ":"))
print("placeholders", len(ph), "with English picture", len(out), "twin tried", len(twin))
