import os, re, time, urllib.request, urllib.parse
UA = os.environ["UA"]; OUT = "probe_out"; os.makedirs(OUT, exist_ok=True)
def get(u, name):
    time.sleep(4)
    try:
        r = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": UA, "Accept-Language": "ja"}), timeout=60)
        b = r.read(); open(f"{OUT}/{name}", "wb").write(b); print("ok", name, len(b), u); return b
    except Exception as e:
        print("FAIL", name, u, e); return b""
for host in ["islandwalker.akazunoma.com", "tokyomtg.com", "calendar.google.com"]:
    get(f"https://{host}/robots.txt", f"robots_{host}.txt")
get("https://calendar.google.com/calendar/ical/islandwalker4thedition%40gmail.com/public/basic.ics", "az.ics")
b = get("https://tokyomtg.com/content.html?p=eventcalendar", "tmtg_cal.html").decode("utf-8", "replace")
ids = set()
for m in re.findall(r"calendar/embed\?[^\"'<> ]+", b):
    for k, v in urllib.parse.parse_qsl(m.split("?", 1)[1].replace("&amp;", "&")):
        if k == "src": ids.add(v)
print("tokyomtg calendar ids:", ids)
for i, cid in enumerate(sorted(ids)):
    get(f"https://calendar.google.com/calendar/ical/{urllib.parse.quote(cid)}/public/basic.ics", f"tmtg_{i}.ics")
