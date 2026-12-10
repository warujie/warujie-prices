# throwaway: screenshots of the staging site's proxy page, per-card language and printing (never merge)
import json
from playwright.sync_api import sync_playwright
SITE = "https://staging-warujie.warujie-mtg.workers.dev/"
cards = [["4457ed35-7c10-48c8-9776-456485fdf070", "", "", "ja", 2], ["e157ad1e-be35-47f3-92db-01799f8fb6a5", "", "", "ja", 1],
         ["37108cd4-bbab-4ce3-9ed6-f60e8422e703", "mh2", "138", "ja", 1], ["edd531b9-f615-4399-8c8c-1c5e18c4acbf", "", "", "ja", 1],
         ["34f34409-326d-4994-a0ea-1a69aa278f03", "dmu", "107", "ja", 1], ["7f993ac7-c2cd-413c-a106-2c051a77ebf6", "", "", "ja", 1]]
PX = json.dumps({"v": 1, "cards": cards, "o": {"m": "img", "p": "a4", "c": 1, "k": 1}})
out = {}
with sync_playwright() as p:
    b = p.chromium.launch()
    for size, vp in (("computer", {"width": 1280, "height": 1000}), ("phone", {"width": 390, "height": 844})):
        ctx = b.new_context(viewport=vp, device_scale_factor=2, locale="ja-JP")
        ctx.add_init_script("try{if(!sessionStorage.getItem('px')){localStorage.setItem('warujie-proxy'," + json.dumps(PX) + ");sessionStorage.setItem('px','1')}}catch(e){}")
        page = ctx.new_page(); errs = []
        page.on("pageerror", lambda e: errs.append(str(e)))
        page.goto(SITE + "?view=proxy", wait_until="networkidle", timeout=90000)
        page.wait_for_function("typeof dbState !== 'undefined' && dbState === 'ready'", timeout=90000)
        page.wait_for_timeout(5000)
        page.locator("#pxPanelBody .px-row").nth(1).locator("[data-px-act='lang'][data-v='en']").click()
        page.locator("#pxPanelBody .px-row").nth(4).locator("[data-px-act='lang'][data-v='en']").click()
        page.wait_for_timeout(6000)
        page.screenshot(path=f"probe_out/{size}-mixed.png")
        out[size] = page.evaluate("proxy.list.map(e => [e.l, e.s, (pxFaces(e, collRow(e), 'normal')[0] || '').split('/').pop()])")
        page.locator("#pxPanelBody .px-row").nth(2).locator("[data-px-act='pick']").click()
        page.wait_for_timeout(6000)
        page.screenshot(path=f"probe_out/{size}-picker.png")
        out[size + "-errors"] = errs
        ctx.close()
    b.close()
json.dump(out, open("probe_out/info.json", "w"), ensure_ascii=False, indent=1)
