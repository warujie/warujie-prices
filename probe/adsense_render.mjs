// render pages as Google would: Googlebot UA, /data/ blocked (robots.txt), then the text people/Google see
import { chromium } from 'playwright';
import { writeFileSync } from 'node:fs';
const BASE = 'https://warujie.warujie-mtg.workers.dev';
const UA = 'Mozilla/5.0 (Linux; Android 6.0.1; Nexus 5X Build/MMB29P) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)';
const PATHS = ['/', '/?view=about', '/?card=b68be6a7-0515-42e0-abe9-b3f14b118c19', '/?card=32ad175b-6b17-426c-b03d-1de732e1876e', '/?view=meta&format=modern', '/?view=events'];
const out = {};
const browser = await chromium.launch();
for (const p of PATHS) {
  const ctx = await browser.newContext({ userAgent: UA, viewport: { width: 412, height: 915 }, locale: 'ja-JP' });
  const page = await ctx.newPage();
  const blocked = [];
  await page.route('**/data/**', r => { blocked.push(r.request().url()); r.abort(); });
  try {
    await page.goto(BASE + p, { waitUntil: 'networkidle', timeout: 45000 });
    await page.waitForTimeout(4000);
    const text = await page.evaluate(() => document.body.innerText);
    out[p] = { chars: text.length, blocked: blocked.slice(0, 10), text: text.slice(0, 4000) };
    await page.screenshot({ path: `probe/render${p.replace(/[^a-z0-9]+/gi, '_')}.png`, fullPage: true });
  } catch (e) { out[p] = { error: String(e) }; }
  await ctx.close();
}
await browser.close();
writeFileSync('probe/out_render.json', JSON.stringify(out, null, 1));
