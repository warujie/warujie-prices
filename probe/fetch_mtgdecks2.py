"""Throwaway probe: MTGDecks' terms of service and FAQ pages (never merge)."""
import os, time, urllib.request
OUT = "probe_out/mtgdecks2/"
os.makedirs(OUT, exist_ok=True)
UA = "Mozilla/5.0 (compatible; warujie.jp terms check; https://warujie.jp)"
for path, name in (("/pages/terms", "terms.html"), ("/pages/faq", "faq.html"), ("/pages/guidelines", "guidelines.html")):
    try:
        with urllib.request.urlopen(urllib.request.Request("https://mtgdecks.net" + path, headers={"User-Agent": UA}), timeout=30) as r:
            body, status = r.read(), r.status
    except Exception as e:
        body, status = str(e).encode(), getattr(e, "code", 0)
    open(OUT + name, "wb").write(body); print(status, len(body), path); time.sleep(4)
