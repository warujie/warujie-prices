import hashlib, urllib.request, gzip
r = urllib.request.urlopen(urllib.request.Request("https://warujie.warujie-mtg.workers.dev/?v=73873d7e", headers={"User-Agent": "warujie.jp-probe/1.0 (publish check)", "Accept-Encoding": "gzip"}), timeout=60)
b = r.read()
if r.headers.get("Content-Encoding") == "gzip": b = gzip.decompress(b)
import os; os.makedirs("probe_out", exist_ok=True)
h = hashlib.sha256(b).hexdigest()
open("probe_out/live_check.txt", "w").write(f"{h}\nexpected a2a8e45eb9fe6b5b6c23ccae7d656b8c810e1553240330eda3794c9e17f35a53\nmatch {h == 'a2a8e45eb9fe6b5b6c23ccae7d656b8c810e1553240330eda3794c9e17f35a53'}\nhas jaOverHtml {b'jaOverHtml' in b}\n")
print(open("probe_out/live_check.txt").read())
