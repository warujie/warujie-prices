# 2026-12-10: the operator page taken out, the privacy policy and about page trimmed. Checks each address in BASES.
import urllib.request, re, os, hashlib
BASES = os.environ.get("BASES", "https://staging-warujie.warujie-mtg.workers.dev").split()
B = BASES[0]
GB = "Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)"
def get(path, ua="Mozilla/5.0 probe"):
    req = urllib.request.Request(B + path, headers={"User-Agent": ua})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, dict(r.headers), r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers), ""
def text(html):
    m = re.search(r"<main[^>]*>(.*?)</main>", html, re.S)
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", m.group(1) if m else html)).strip()
for B in BASES:
    print('=====', B)
    for p in ["/operator", "/operator.html", "/privacy", "/updates", "/guide/", "/sitemap.xml"]:
        s, h, t = get(p)
        print(p, s, "operator-links", t.count('/operator'), "運営者情報", t.count('運営者情報'))
    s, h, t = get("/privacy")
    pt = text(t)
    print("privacy chars", len(pt), {w: (w in pt) for w in ["第三者配信事業者", "パートナー", "広告設定", "aboutads.info", "外部のサービスに送られる情報", "第三者への提供", "免責事項", "localStorage", "Cloudflare", "運営者"]})
    print("privacy settings link", "https://www.google.com/settings/ads" in t)
    print(pt[:600])
    for ua, name in [("Mozilla/5.0 probe", "person"), (GB, "googlebot")]:
        s, h, t = get("/?view=about", ua)
        i = t.find('id="aboutView"'); seg = t[i:t.find('id="contactView"', i)]
        print("about", name, s, "lead", "無料の非公式ファンサイト" in seg, "privacy link", 'href="/privacy"' in seg, "operator", "/operator" in seg,
              "h2", seg.count("<h2"), "title", (re.search(r"<title>(.*?)</title>", t) or [None, ""])[1])
    s, h, t = get("/")
    i = t.find('<footer class="attribution"'); ft = t[i:t.find('</footer>', i)]
    print("footer operator", "/operator" in ft, "privacy line", re.sub(r"<[^>]+>", "", (re.search(r'id="footPrivacy"[^>]*>(.*?)</p>', ft, re.S) or [None, ""])[1]))
    s, h, t = get('/')
    print('index sha256', hashlib.sha256(t.encode('utf-8')).hexdigest(), 'proxy menu', 'menuProxy' in t, 'adSlot', 'adSlot' in t, 'rakuten', '/shop/rakuten' in t)
print("run 5: live after the publish e280d6be")
