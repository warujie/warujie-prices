"""Throwaway probe: MTGDecks' robots.txt, terms/legal pages and one Hareruya event page, to read its terms (never merge)."""
import os, re, time, urllib.request, urllib.parse
OUT = "probe_out/mtgdecks/"
os.makedirs(OUT, exist_ok=True)
UA = "Mozilla/5.0 (compatible; warujie.jp terms check; https://warujie.jp)"
def get(url, name):
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "en,ja;q=0.8"})
        with urllib.request.urlopen(req, timeout=30) as r:
            body = r.read()
            status = r.status
    except urllib.error.HTTPError as e:
        body, status = e.read(), e.code
    except Exception as e:
        body, status = str(e).encode(), 0
    open(OUT + name, "wb").write(body)
    print(status, len(body), url, "->", name)
    time.sleep(4)
    return body.decode("utf-8", "replace")
get("https://mtgdecks.net/robots.txt", "robots.txt")
home = get("https://mtgdecks.net/", "home.html")
links = set()
for href in re.findall(r'href="([^"]+)"', home):
    if re.search(r'(?i)terms|legal|privacy|cookie|contact|about|condition|tos|api|faq', href):
        links.add(urllib.parse.urljoin("https://mtgdecks.net/", href))
print("legal-ish links:", sorted(links))
for i, u in enumerate(sorted(links)[:10]):
    if "mtgdecks.net" in u:
        get(u, f"legal{i}.html")
get("https://mtgdecks.net/Pioneer/hareruya-daily-tournaments-tournament-79563", "hareruya_event.html")
