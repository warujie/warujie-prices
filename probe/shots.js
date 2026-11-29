// one-off screenshots of the collection page on the test site (deleted after use)
const { chromium } = require('playwright');
const fs = require('fs');
const SITE = 'https://staging-warujie.warujie-mtg.workers.dev/';
const LIST = `1 Ragavan, Nimble Pilferer
4 稲妻
1 Sol Ring
4 Counterspell
2 思考囲い
1 The One Ring
3 Orcish Bowmasters
4 Fatal Push
2 Urza's Saga
1 Swords to Plowshares
4 Llanowar Elves
1 Shivan Dragon
10 Island`;
const log = (...a) => { console.log(...a); fs.appendFileSync('probe_out/log.txt', a.join(' ') + '\n'); };
(async () => {
  fs.mkdirSync('probe_out', { recursive: true });
  // wait for the Workers build to put the collection page on the test site
  for (let i = 0; i < 40; i++) {
    let html = '';
    try { html = await (await fetch(SITE + '?view=collection&t=' + Date.now(), { headers: { 'User-Agent': 'Mozilla/5.0 warujie.jp screenshot probe' } })).text(); } catch (e) { html = ''; }
    if (html.includes('id="collView"')) { log('collection page is on the test site after', i * 20, 's'); break; }
    if (i === 39) log('collection page NOT found on the test site');
    await new Promise(r => setTimeout(r, 20000));
  }
  const browser = await chromium.launch({ args: ['--use-fake-ui-for-media-stream', '--use-fake-device-for-media-stream'] });
  const ctx = await browser.newContext({ viewport: { width: 1280, height: 900 }, deviceScaleFactor: 2, locale: 'ja-JP' });
  const page = await ctx.newPage();
  page.on('pageerror', e => log('pageerror', e.message));
  try {
    await page.goto(SITE + '?view=collection', { waitUntil: 'domcontentloaded', timeout: 60000 });
    await page.waitForSelector('#collView', { state: 'visible', timeout: 60000 });
    await page.waitForTimeout(4000);
    await page.screenshot({ path: 'probe_out/1_empty_desktop.png' });
    await page.click('#collMore summary');
    await page.click('[data-coll-act=paste]');
    await page.fill('#collPasteText', LIST);
    await page.click('[data-coll-act=paste-go]');
    await page.waitForSelector('#collSum:not([hidden])', { timeout: 60000 });
    await page.waitForTimeout(12000);
    await page.evaluate(() => window.scrollTo(0, 0));
    await page.screenshot({ path: 'probe_out/2_collection_desktop.png', fullPage: true });
    log('sum', await page.innerText('#collSum'));
    await page.click('#collMv');
    await page.waitForTimeout(1500);
    await page.screenshot({ path: 'probe_out/3_mana_value_desktop.png' });
    await page.locator('[data-coll-act=pick]').first().click();
    await page.waitForTimeout(6000);
    await page.screenshot({ path: 'probe_out/4_printing_picker_desktop.png' });
    await page.keyboard.press('Escape');
    await page.goto(SITE + '?view=decks', { waitUntil: 'domcontentloaded' });
    await page.waitForSelector('#dkGrid .dk-coll', { timeout: 60000 });
    await page.waitForTimeout(4000);
    await page.screenshot({ path: 'probe_out/5_my_decks_desktop.png' });
  } catch (e) { log('desktop error', e.message); }
  const state = await ctx.storageState();
  const phone = await browser.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true, locale: 'ja-JP', storageState: state,
    userAgent: 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1' });
  const p = await phone.newPage();
  p.on('pageerror', e => log('phone pageerror', e.message));
  try {
    await p.goto(SITE + '?view=collection', { waitUntil: 'domcontentloaded', timeout: 60000 });
    await p.waitForSelector('#collSum:not([hidden])', { timeout: 60000 });
    await p.waitForTimeout(12000);
    await p.screenshot({ path: 'probe_out/6_collection_phone.png' });
    await p.screenshot({ path: 'probe_out/7_collection_phone_full.png', fullPage: true });
    if (await p.locator('#collScan').isVisible()) {
      await p.click('#collScan');
      await p.waitForTimeout(8000);
      await p.screenshot({ path: 'probe_out/8_scan_collect_phone.png' });
    } else log('no camera button on the phone page');
  } catch (e) { log('phone error', e.message); }
  await browser.close();
})();
