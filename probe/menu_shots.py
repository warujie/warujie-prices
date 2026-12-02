# Throwaway probe (never merge): phone and computer screenshots of the deck card menu on the test site.
import json, sys, time
from playwright.sync_api import sync_playwright

SITE = "https://staging-warujie.warujie-mtg.workers.dev/"
OUT = "probe_out/"
DECK = "\n".join([
    "4 Ragavan, Nimble Pilferer", "4 Lightning Bolt", "4 Dragon's Rage Channeler", "4 Unholy Heat", "4 Ledger Shredder",
    "4 Expressive Iteration", "3 Murktide Regent", "4 Consider", "2 Counterspell", "4 Scalding Tarn", "4 Steam Vents",
    "3 Spirebluff Canal", "2 Island", "2 Mountain", "", "Sideboard", "2 Blood Moon", "2 Spell Pierce", "2 Engineered Explosives",
    "", "考慮中", "1 Fury", "",
])
HOLD = """(([ev, name, inner]) => { const b = document.querySelector(`#importBody [data-imp-act="more"][data-in="${name}"]`);
  const item = b.closest('.imp-card, .imp-row'); const el = inner ? item.querySelector(inner) : (item.querySelector('a[href^="?card="]') || item);
  el.scrollIntoView({ block: 'center' }); const r = el.getBoundingClientRect();
  el.dispatchEvent(new PointerEvent(ev, { bubbles: true, pointerType: 'touch', clientX: r.left + 20, clientY: r.top + 20 })); })"""

def log(*a): print(*a, flush=True)

def setup(page):
    page.goto(SITE + "?view=decks")
    page.wait_for_load_state("load")
    page.evaluate("""(t) => { localStorage.setItem('akuchie-lang', 'ja'); localStorage.setItem('akuchie-deck-view', 'image');
      localStorage.setItem('warujie-decks', JSON.stringify({ v: 1, cur: 's1', decks: [{ id: 's1', name: 'イゼット・マークタイド', fmt: 'modern', text: t, made: Date.now(), edited: Date.now() }] })); }""", DECK)
    page.goto(SITE + "?view=import&d=s1")
    page.wait_for_selector("#importBody a.deck-card img", timeout=90000)
    page.wait_for_timeout(4000)

def imgs_loaded(page, sel):
    try: page.wait_for_function(f"[...document.querySelectorAll('{sel}')].every(i => i.complete && i.naturalWidth > 0)", timeout=15000)
    except Exception as e: log("img wait", e)

def hold(page, name, inner=None, up=True):
    page.evaluate(HOLD, ["pointerdown", name, inner])
    page.wait_for_selector("#cardHold.dm:not([hidden]) .dm-panel", timeout=5000)
    imgs_loaded(page, "#cardHold img")
    page.wait_for_timeout(300)
    if up:
        page.evaluate(HOLD, ["pointerup", name, inner]); page.wait_for_timeout(400)

with sync_playwright() as p:
    b = p.chromium.launch()
    errs = []
    ph = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
    page = ph.new_page(); page.on("pageerror", lambda e: errs.append(str(e)))
    try:
        setup(page)
        log("menu code present:", page.evaluate("typeof deckMenuAct"))
        page.screenshot(path=OUT + "1-phone-deck.png")
        hold(page, "Lightning Bolt", up=False)
        page.screenshot(path=OUT + "2-phone-holding.png")
        page.evaluate(HOLD, ["pointerup", "Lightning Bolt", None]); page.wait_for_timeout(400)
        page.screenshot(path=OUT + "3-phone-menu.png")
        log("menu text:", page.inner_text("#cardHold .dm-panel"))
        page.click("#cardHold [data-dm='step:+:side']"); page.wait_for_timeout(800)
        page.screenshot(path=OUT + "3b-phone-menu-after-plus-sideboard.png")
        page.click("#cardHold [data-dm='fin:f']"); page.wait_for_timeout(800)
        page.screenshot(path=OUT + "3c-phone-menu-foil.png")
        page.keyboard.press("Escape"); page.wait_for_timeout(300)
        page.evaluate("document.querySelector('#importBody [data-imp-act=\"more\"][data-ip=\"side\"]').scrollIntoView({ block: 'center' })")
        page.wait_for_timeout(1500)
        page.screenshot(path=OUT + "4-phone-moved-to-sideboard.png")
        hold(page, "Blood Moon")
        page.screenshot(path=OUT + "5-phone-sideboard-card-menu.png")
        page.keyboard.press("Escape"); page.wait_for_timeout(300)
        page.click("#importBody [data-iview='list']"); page.wait_for_timeout(1500)
        hold(page, "Murktide Regent", ".dl-yen")
        page.screenshot(path=OUT + "6-phone-list-view-menu.png")
        page.keyboard.press("Escape")
        small = b.new_context(viewport={"width": 375, "height": 667}, device_scale_factor=2, is_mobile=True, has_touch=True)
        sp = small.new_page(); setup(sp); hold(sp, "Ledger Shredder")
        sp.screenshot(path=OUT + "7-small-phone-menu.png")
    except Exception as e:
        log("phone error", e); page.screenshot(path=OUT + "phone-error.png")
    pc = b.new_context(viewport={"width": 1280, "height": 900}, device_scale_factor=2)
    page = pc.new_page(); page.on("pageerror", lambda e: errs.append(str(e)))
    try:
        setup(page)
        a = page.locator('#importBody [data-imp-act="more"][data-in="Murktide Regent"]').locator("xpath=ancestor::div[contains(@class,'imp-card')][1]").locator("a.deck-card")
        a.scroll_into_view_if_needed(); bb = a.bounding_box()
        page.mouse.click(bb["x"] + bb["width"] / 2, bb["y"] + 60, button="right"); page.wait_for_timeout(500)
        page.screenshot(path=OUT + "8-computer-right-click.png")
    except Exception as e:
        log("computer error", e); page.screenshot(path=OUT + "computer-error.png")
    log("errors:", errs)
    b.close()
