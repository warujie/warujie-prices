import urllib.request, re
B = "https://staging-warujie.warujie-mtg.workers.dev"
GB = "Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)"
def get(path, ua="Mozilla/5.0 probe"):
    req = urllib.request.Request(B + path, headers={"User-Agent": ua})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, dict(r.headers), r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers), ""
for p in ["/guide/", "/guide/search", "/guide/slang", "/guide/prices", "/guide/formats", "/guide/tournaments", "/operator", "/privacy", "/updates", "/sitemap.xml"]:
    s, h, t = get(p)
    title = (re.search(r"<title>(.*?)</title>", t) or [None, ""])[1]
    print(p, s, h.get("X-Robots-Tag") or h.get("x-robots-tag"), len(t), title, "q-links", t.count('class="q-link"'), "card-links", t.count('class="card-link"'))
s, h, t = get("/sitemap.xml")
print("sitemap guide urls", len(re.findall(r"<loc>https://warujie.jp/(guide|operator|privacy|updates)", t)))
s, h, t = get("/?card=45d31a65-ecb8-4cd8-ae69-5d2e3a14bc33", GB)  # Thoughtseize
i = t.find('crawler-card'); seg = t[i:t.find('</article>', i)]
print("card", s, "rulings" , "裁定" in seg, "decks", "このカードを使うデッキ" in seg, "rarity", "レアリティ" in seg)
print(re.sub(r"<[^>]+>", " ", seg)[:1500])
s, h, t = get("/?view=meta&format=modern", GB)
i = t.find('id="metaBody"'); print("meta", s, re.sub(r"<[^>]+>", " ", t[i:i+1500])[:500])
s, h, t = get("/", GB)
print("home footer", "/privacy" in t, "/guide/" in t, "広告はありません" in t)
print("rerun 2")
