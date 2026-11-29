// one-off screenshots of the collection page's round 2 on the test site (deleted after use)
const { chromium } = require('playwright');
const fs = require('fs');
const SITE = 'https://staging-warujie.warujie-mtg.workers.dev/';
const LIST = `1 Ragavan, Nimble Pilferer (MH2) 138
4 Lightning Bolt (M10) 146
4 稲妻
1 Sol Ring
4 Counterspell
2 思考囲い
1 The One Ring
3 Orcish Bowmasters
4 Fatal Push
2 Urza's Saga
1 Swords to Plowshares
4 Llanowar Elves (M10) 190
1 Shivan Dragon (M10) 154
2 Serra Angel (M10) 32
1 Baneslayer Angel (M10) 5
10 Island`;
const DECK = `About
Name イゼット・テンポ

Deck
4 Lightning Bolt
4 Counterspell
4 Ragavan, Nimble Pilferer
4 Expressive Iteration
4 Dragon's Rage Channeler
4 Murktide Regent
4 Consider
2 Spell Pierce
4 Scalding Tarn
4 Steam Vents
8 Island
4 Mountain`;
const log = (...a) => { console.log(...a); fs.appendFileSync('probe_out/log.txt', a.join(' ') + '\n'); };
const shot = async (pg, name, full = false) => { try { await pg.screenshot({ path: `probe_out/${name}.png`, fullPage: full }); } catch (e) { log('shot', name, e.message); } };
(async () => {
  fs.mkdirSync('probe_out', { recursive: true });
  for (let i = 0; i < 40; i++) {
    let html = '';
    try { html = await (await fetch(SITE + '?view=collection&t=' + Date.now(), { headers: { 'User-Agent': 'Mozilla/5.0 warujie.jp screenshot probe' } })).text(); } catch (e) { html = ''; }
    if (html.includes('id="binderView"')) { log('round 2 is on the test site after', i * 20, 's'); break; }
    if (i === 39) log('round 2 NOT found on the test site');
    await new Promise(r => setTimeout(r, 20000));
  }
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ viewport: { width: 1280, height: 900 }, deviceScaleFactor: 2, locale: 'ja-JP' });
  const page = await ctx.newPage();
  page.on('pageerror', e => log('pageerror', e.message));
  let binder = '';
  try {
    await page.goto(SITE + '?view=collection', { waitUntil: 'domcontentloaded', timeout: 60000 });
    await page.waitForSelector('#collView', { state: 'visible', timeout: 60000 });
    await page.waitForTimeout(3000);
    await page.click('#collMore summary');
    await page.click('[data-coll-act=paste]');
    await page.fill('#collPasteText', LIST);
    await page.click('[data-coll-act=paste-go]');
    await page.waitForSelector('#collSum:not([hidden])', { timeout: 60000 });
    await page.waitForTimeout(12000);
    // a history 30 days long, so the chart has a line (made up for the picture), trade copies and an alert
    await page.evaluate(() => {
      const d = {}, now = Date.now(), base = collStats().yen;
      for (let i = 30; i >= 1; i--) d[new Date(now - i * 864e5).toISOString().slice(0, 10)] = [Math.round(base * (0.86 + 0.14 * Math.sin(i / 5) * 0.5 + (30 - i) / 30 * 0.1)), 50];
      d[collDay()] = [base, 50];
      localStorage.setItem('warujie-coll-history', JSON.stringify({ v: 1, d }));
      const k = n => collKeyOf(coll.list.find(e => (collRow(e) || {}).name_en === n));
      collUpdate(k('Orcish Bowmasters'), { r: 2 });
      collUpdate(k('Fatal Push'), { r: 3 });
      collUpdate(k('Shivan Dragon'), { r: 1 });
      collUpdate(k('The One Ring'), { hi: 1000 });
      collState.view.trName = 'あきら'; saveCollView();
    });
    await page.goto(SITE + '?view=collection', { waitUntil: 'domcontentloaded' });
    await page.waitForSelector('#collSum:not([hidden])', { timeout: 60000 });
    await page.waitForTimeout(10000);
    await shot(page, '1_list_alert_desktop');
    await page.locator('[data-coll-act=rowmore]').nth(1).click();
    await page.waitForTimeout(500);
    await shot(page, '2_row_menu_desktop');
    await page.locator('[data-coll-act=rowmore]').nth(1).click();
    await page.click('#collTabs [data-coll-tab=stats]');
    await page.waitForTimeout(4000);
    await shot(page, '3_stats_desktop', true);
    await page.click('#collStatsBox [data-coll-pick="color:R"]');
    await page.waitForTimeout(1500);
    await shot(page, '4_filter_red_desktop');
    await page.click('#collFNote [data-coll-act=fclear]');
    await page.click('#collTabs [data-coll-tab=trade]');
    await page.waitForTimeout(3000);
    await shot(page, '5_trade_desktop');
    binder = await page.evaluate(() => collTradeLinkPrep());
    log('binder link length', binder.length);
    await page.goto(binder, { waitUntil: 'domcontentloaded' });
    await page.waitForSelector('#binderBody .binder-row', { timeout: 60000 });
    await page.waitForTimeout(6000);
    await shot(page, '6_binder_desktop');
    const id = await page.evaluate(() => rowByEnglishName('Lightning Bolt').id);
    await page.goto(SITE + '?card=' + id, { waitUntil: 'domcontentloaded' });
    await page.waitForSelector('#cpColl .coll-cp-btn', { timeout: 60000 });
    await page.waitForTimeout(4000);
    await shot(page, '7_card_page_desktop');
    await page.goto(SITE + '?q=' + encodeURIComponent('天使'), { waitUntil: 'domcontentloaded' });
    await page.waitForTimeout(8000);
    await shot(page, '8_results_desktop');
    await page.goto(SITE + '?set=m10', { waitUntil: 'domcontentloaded' });
    await page.waitForTimeout(8000);
    await shot(page, '9_set_page_desktop');
    const did = await page.evaluate(t => { const x = deckNew(t, 'modern'); return x && x.id; }, DECK);
    await page.goto(SITE + '?view=import&d=' + did, { waitUntil: 'domcontentloaded' });
    await page.waitForTimeout(8000);
    const st = page.locator('#impTabs [data-pane=stats]');
    if (await st.count()) await st.click();
    await page.waitForTimeout(3000);
    await page.evaluate(() => { const t = document.querySelector('#impPaneStats .st-coll'); if (t) t.scrollIntoView({ block: 'center' }); });
    await page.waitForTimeout(800);
    await shot(page, '10_deck_stats_desktop');
  } catch (e) { log('desktop error', e.message); }
  const state = await ctx.storageState();
  const phone = await browser.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true, locale: 'ja-JP', storageState: state,
    userAgent: 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1' });
  const p = await phone.newPage();
  p.on('pageerror', e => log('phone pageerror', e.message));
  try {
    await p.goto(SITE + '?view=collection&tab=stats', { waitUntil: 'domcontentloaded', timeout: 60000 });
    await p.waitForSelector('#collSum:not([hidden])', { timeout: 60000 });
    await p.waitForTimeout(10000);
    await shot(p, '11_stats_phone', true);
    log('phone width', await p.evaluate(() => document.documentElement.scrollWidth));
    await p.click('#collTabs [data-coll-tab=trade]');
    await p.waitForTimeout(3000);
    await shot(p, '12_trade_phone');
    if (binder) {
      await p.goto(binder, { waitUntil: 'domcontentloaded' });
      await p.waitForSelector('#binderBody .binder-row', { timeout: 60000 });
      await p.waitForTimeout(5000);
      await shot(p, '13_binder_phone');
      log('binder phone width', await p.evaluate(() => document.documentElement.scrollWidth));
    }
  } catch (e) { log('phone error', e.message); }
  await browser.close();
})();
