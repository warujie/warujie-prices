"""Throwaway probe 5 (card scan, 2026-12-20): printings that look almost like a regular one, which the owner's real scans
mixed up (The List's corner mark, promo packs' planeswalker stamp, prereleases' date stamp, serialized cards' number, 7th
Edition's black-bordered foils), each with the regular printings drawn with the same art, and their pictures, so the
scan's printing check can be tested on them offline. Only Scryfall's bulk file and pictures. Not part of the price data."""
import gzip, json, os, random, time, urllib.request
src = open(os.path.join(os.path.dirname(__file__), "fetch.py")).read().replace("\nmain()\n", "\n")
f1 = {}; exec(compile(src, "fetch.py", "exec"), f1)
get, trim, pics, save, KEEP, UA = f1["get"], f1["trim"], f1["pics"], f1["save"], f1["KEEP"], f1["UA"]
KEEP += ["digital", "set_type", "artist", "games", "lang", "oracle_id"]
OUT = "probe_scan/out5"
WANT = {"list": 40, "promopack": 30, "prerelease": 30, "serialized": 30, "foil7ed": 20}


def download(url, path):
    req = urllib.request.Request(url, headers={"User-Agent": UA["User-Agent"]})
    with urllib.request.urlopen(req, timeout=600) as r, open(path, "wb") as f:
        while True:
            b = r.read(1 << 20)
            if not b: break
            f.write(b)


def cards():
    d = json.loads(get("https://api.scryfall.com/bulk-data/default-cards"))
    url = d.get("jsonl_download_uri")
    if url:
        download(url, "/tmp/default_cards.jsonl.gz")
        with gzip.open("/tmp/default_cards.jsonl.gz", "rt", encoding="utf-8") as f:
            for line in f:
                line = line.strip().rstrip(",")
                if line.startswith("{"): yield json.loads(line)
    else:
        download(d["download_uri"], "/tmp/default_cards.json")
        yield from json.load(open("/tmp/default_cards.json", encoding="utf-8"))


def ill0(c):
    if c.get("illustration_id"): return c["illustration_id"]
    f = c.get("card_faces") or []
    return f[0].get("illustration_id") if f else None


def look(c):
    return "|".join(str(c.get(k)) for k in ("frame", "border_color", "full_art", "textless")) + "|" + "+".join(
        sorted(x for x in (c.get("frame_effects") or []) if x not in ("legendary", "enchantment")))


def category(c):
    pt = set(c.get("promo_types") or [])
    if c["set"] == "plst": return "list"
    if "serialized" in pt: return "serialized"
    if "promopack" in pt: return "promopack"
    if "prerelease" in pt or "datestamped" in pt: return "prerelease"
    if c["set"] == "7ed" and "★" in c["collector_number"]: return "foil7ed"
    return None


def regular(c):
    return (c["set"] != "plst" and not c.get("promo") and not c.get("promo_types") and "★" not in c["collector_number"]
            and c.get("set_type") not in ("promo", "memorabilia", "token", "funny", "alchemy", "minigame"))


def main():
    t0 = time.time()
    groups = {}
    n = 0
    for c in cards():
        n += 1
        if c.get("lang") != "en" or c.get("digital") or c.get("image_status") in ("missing", "placeholder", None): continue
        if "paper" not in (c.get("games") or []): continue
        il = ill0(c)
        if not il or not c.get("oracle_id"): continue
        groups.setdefault((c["oracle_id"], il), []).append(c)
    print("bulk cards", n, "art groups", len(groups), "in %.0f s" % (time.time() - t0))
    rnd = random.Random(11)
    pool = {k: [] for k in WANT}
    for key, g in groups.items():
        for c in g:
            cat = category(c)
            if not cat: continue
            # a regular printing with the same art (and, but for 7th Edition's foils, the same frame and border)
            regs = [r for r in g if r is not c and regular(r) and (cat == "foil7ed" or look(r) == look(c))]
            if regs: pool[cat].append((key, c))
    chosen = {}
    for cat, want in WANT.items():
        items = pool[cat]
        rnd.shuffle(items)
        seen = set()
        for key, c in items:
            if len([1 for v in chosen.values() if v["cat"] == cat]) >= want: break
            if key in seen or key in chosen: continue
            seen.add(key)
            chosen[key] = {"cat": cat, "special": c["id"]}
        print(cat, "pool", len(items), "chosen", sum(1 for v in chosen.values() if v["cat"] == cat))
    os.makedirs(OUT, exist_ok=True)
    out, k = {}, 0
    for (oid, il), v in chosen.items():
        g = [trim(c) for c in groups[(oid, il)]]
        ent = out.setdefault(oid, {"prints": [], "special": []})
        have = {p["id"] for p in ent["prints"]}
        ent["prints"] += [p for p in g if p["id"] not in have]
        ent["special"].append({"cat": v["cat"], "id": v["special"], "illustration_id": il})
        for p in g:
            for i, u in enumerate(pics(p)[:1]):
                for size in ("small", "normal"):
                    if u.get(size) and save(u[size], f"{OUT}/img/{size}/{p['id']}_{i}.jpg"): k += 1
    json.dump({"cards": out}, open(f"{OUT}/printings.json", "w"), ensure_ascii=False)
    print("groups", len(chosen), "printings", sum(len(v["prints"]) for v in out.values()), "pictures", k, "in %.0f s" % (time.time() - t0))


main()
