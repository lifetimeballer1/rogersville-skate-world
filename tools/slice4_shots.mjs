// Captures the 390x844 Slice 4 harness evidence shots (labelled harness).
// Not part of the game build. Run: node tools/slice4_shots.mjs
import { chromium } from 'playwright';
import { mkdirSync } from 'node:fs';

const BASE = process.env.SLICE4_BASE || 'http://127.0.0.1:3016';
const OUT = 'docs/evidence/story_slice4';
const views = [
  ['ridge', 'sam_ridge_390x844.png'],
  ['door', 'sam_door_hide_390x844.png'],
  ['gate', 'shepherd_search_gate_390x844.png'],
  ['settled', 'sam_settled_390x844.png'],
];
mkdirSync(OUT, { recursive: true });
const browser = await chromium.launch({ headless: true, args: ['--no-sandbox', '--disable-dev-shm-usage'] });
const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 1, isMobile: true, hasTouch: true });
for (const [view, file] of views) {
  const page = await ctx.newPage();
  const errors = [];
  page.on('pageerror', (e) => errors.push(String(e)));
  page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()); });
  await page.goto(`${BASE}/docs/evidence/story_slice4/harness.html?view=${view}`, { waitUntil: 'networkidle' });
  await page.waitForFunction(() => !!window.__rswEvidence, null, { timeout: 10000 });
  const info = await page.evaluate(() => ({
    view: window.__rswEvidence.view,
    scrollW: document.documentElement.scrollWidth,
    innerW: window.innerWidth,
    dialogOverflow: (() => { const d = document.getElementById('npc-dialogue'); return d ? d.scrollWidth - d.clientWidth : 0; })(),
    err: (document.getElementById('err') || {}).textContent || '',
  }));
  await page.screenshot({ path: `${OUT}/${file}` });
  console.log(`${file} ${JSON.stringify(info)} errors=${JSON.stringify(errors)}`);
  await page.close();
}
await browser.close();
