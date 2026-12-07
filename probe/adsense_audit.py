# throwaway probe: what search engines and AdSense's crawler get from the live site (main build on workers.dev)
import json, re, sys, urllib.request, html
BASE = 'https://warujie.warujie-mtg.workers.dev'
UAS = {
  'googlebot': 'Mozilla/5.0 (Linux; Android 6.0.1; Nexus 5X Build/MMB29P) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)',
  'mediapartners': 'Mediapartners-Google',
  'browser': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',
}
PATHS = ['/', '/?view=about', '/?view=contact', '/?card=b68be6a7-0515-42e0-abe9-b3f14b118c19',
  '/?card=b0faa7f2-b547-42c4-a810-839da50dadfe', '/?card=32ad175b-6b17-426c-b03d-1de732e1876e', '/?set=mh3', '/?view=sets',
  '/?view=meta', '/?view=meta&format=modern', '/?view=events', '/?view=prices', '/?view=finder', '/ads.txt', '/robots.txt']
def visible(doc):
  doc = re.sub(r'(?is)<(script|style|svg|template|noscript)\b.*?</\1>', ' ', doc)
  # drop elements hidden with style="display:none" (one level, rough) and hidden attr
  out = []
  depth_hide = 0
  for tok in re.split(r'(<[^>]+>)', doc):
    if tok.startswith('<'):
      continue
    out.append(tok)
  t = html.unescape(' '.join(out))
  return re.sub(r'\s+', ' ', t).strip()
res = {}
for who, ua in UAS.items():
  for p in PATHS:
    if who == 'browser' and p not in ('/', '/?view=about', '/?card=b68be6a7-0515-42e0-abe9-b3f14b118c19'): continue
    try:
      req = urllib.request.Request(BASE + p, headers={'User-Agent': ua, 'Accept-Language': 'ja'})
      with urllib.request.urlopen(req, timeout=30) as r:
        body = r.read()
        if r.headers.get('Content-Encoding') == 'gzip':
          import gzip; body = gzip.decompress(body)
        doc = body.decode('utf-8', 'replace')
        res[f'{who} {p}'] = {'status': r.status, 'bytes': len(doc), 'xrobots': r.headers.get('X-Robots-Tag'),
          'canonical': (re.search(r'<link rel="canonical" href="([^"]+)"', doc) or [None, None])[1],
          'title': (re.search(r'<title>(.*?)</title>', doc, re.S) or [None, None])[1]}
        # the crawler blocks worker.js inserts
        blocks = re.findall(r'(?s)<(article|div) class="crawler-[^"]*"[^>]*>.*?</\1>', doc)
        res[f'{who} {p}']['crawler_text'] = visible(' '.join(re.findall(r'(?s)class="crawler-[^"]*".*?</(?:article|div)>', doc)))[:3000]
        if p in ('/?view=about', '/'):
          m = re.search(r'(?s)<div id="aboutView".*?<!-- the contact form', doc)
          res[f'{who} {p}']['about_raw_text'] = visible(m.group(0))[:3000] if m else None
        if p.startswith('/ads') or p.startswith('/robots'): res[f'{who} {p}']['body'] = doc[:500]
    except Exception as e:
      res[f'{who} {p}'] = {'error': repr(e)}
json.dump(res, open('probe/out_fetch.json', 'w'), ensure_ascii=False, indent=1)
