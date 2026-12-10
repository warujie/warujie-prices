# throwaway: screenshots of the staging site's proxy page in Japanese and English, round 4, live site (never merge)
import json, time
from playwright.sync_api import sync_playwright
SITE = "https://warujie.warujie-mtg.workers.dev/"
cards = [["4457ed35-7c10-48c8-9776-456485fdf070", "", "", "ja", 2], ["e157ad1e-be35-47f3-92db-01799f8fb6a5", "", "", "ja", 1],
         ["37108cd4-bbab-4ce3-9ed6-f60e8422e703", "mh2", "138", "ja", 1], ["edd531b9-f615-4399-8c8c-1c5e18c4acbf", "", "", "ja", 1],
         ["34f34409-326d-4994-a0ea-1a69aa278f03", "dmu", "107", "ja", 1], ["7f993ac7-c2cd-413c-a106-2c051a77ebf6", "", "", "ja", 1]]
PX = json.dumps({"v": 1, "cards": cards, "o": {"m": "img", "p": "a4", "c": 1, "k": 1}})
INFO = """() => proxy.list.map(e => { const r = collRow(e); const p = e.s ? pxPrintCard(e) : null; const u = r && CARD_CACHE.get('oracle:' + r.oracle_id);
  return { name: r && r.name_en, l: e.l, s: e.s, printLang: p && p.card && p.card.lang, usualEn: u ? u.lang + ' ' + u.set + ' ' + u.collector_number : '', faces: pxFaces(e, r, 'normal') }; })"""
out = {}
with sync_playwright() as p:
    b = p.chromium.launch()
    for size, vp in (("computer", {"width": 1280, "height": 1000}), ("phone", {"width": 390, "height": 844})):
        ctx = b.new_context(viewport=vp, device_scale_factor=2, locale="ja-JP")
        ctx.add_init_script("try{if(!sessionStorage.getItem('px')){localStorage.setItem('warujie-proxy'," + json.dumps(PX) + ");localStorage.setItem('warujie-new-off','');sessionStorage.setItem('px','1')}}catch(e){}")
        page = ctx.new_page(); errs = []
        page.on("pageerror", lambda e: errs.append(str(e)))
        page.goto(SITE + "?view=proxy", wait_until="networkidle", timeout=90000)
        page.wait_for_function("typeof dbState !== 'undefined' && dbState === 'ready'", timeout=90000)
        page.wait_for_timeout(6000)
        if size == "phone": page.click("#pxPbarShow"); page.wait_for_timeout(1500)
        page.screenshot(path=f"probe_out/{size}-ja.png")
        out[size + "-ja"] = page.evaluate(INFO)
        page.click('button[data-px-opt="l"][data-v="en"]'); page.wait_for_timeout(8000)
        page.screenshot(path=f"probe_out/{size}-en.png")
        out[size + "-en"] = page.evaluate(INFO)
        if size == "computer":
            page.click('button[data-px-opt="m"][data-v="text"]'); page.wait_for_timeout(1500)
            page.screenshot(path=f"probe_out/computer-en-text.png")
            page.evaluate("() => { window.print = () => { window.__printed = 1 }; }")
            page.click('#pxCtl [data-px-act="print"]'); page.wait_for_function("window.__printed === 1", timeout=60000)
            page.emulate_media(media="print"); page.pdf(path="probe_out/print-en-text.pdf", prefer_css_page_size=True, print_background=True)
            page.emulate_media(media="screen"); page.wait_for_timeout(2000)
            page.click('button[data-px-opt="m"][data-v="img"]'); page.wait_for_timeout(500)
            page.evaluate("() => { window.__printed = 0; }")
            page.click('#pxCtl [data-px-act="print"]'); page.wait_for_function("window.__printed === 1", timeout=60000)
            page.emulate_media(media="print"); page.pdf(path="probe_out/print-en-img.pdf", prefer_css_page_size=True, print_background=True)
            page.emulate_media(media="screen")
        out[size + "-errors"] = errs
        ctx.close()
    b.close()
json.dump(out, open("probe_out/info.json", "w"), ensure_ascii=False, indent=1)
