// Captures the 390x844 Slice 5 harness evidence shots (labelled harness).
// Not part of the game build. Run: node tools/slice5_shots.mjs
import { chromium } from 'playwright';
import { mkdirSync } from 'node:fs';

const BASE = process.env.SLICE5_BASE || 'http://127.0.0.1:3019';
const OUT = 'docs/evidence/story_slice5';
const views = [
  ['seal', 'toll_seal_390x844.png'],
  ['checkpoint', 'checkpoint_choice_390x844.png'],
  ['bounty', 'bounty_poster_390x844.png'],
  ['ledger', 'ledger_card_390x844.png'],
  ['resolve', 'resolve_card_390x844.png'],
];
mkdirSync(OUT, { recursive: true });
const browser = await chromium.launch({ headless: true, args: ['--no-sandbox', '--disable-dev-shm-usage'] });
const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 1, isMobile: true, hasTouch: true });
let failed = 0;
for (const [view, file] of views) {
  const page = await ctx.newPage();
  const errors = [];
  page.on('pageerror', (e) => errors.push(String(e)));
  page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()); });
  await page.goto(`${BASE}/docs/evidence/story_slice5/harness.html?view=${view}`, { waitUntil: 'networkidle' });
  await page.waitForFunction(() => !!window.__rswEvidence, null, { timeout: 10000 });
  const info = await page.evaluate(() => {
    const d = document.getElementById('npc-dialogue');
    const obj = document.querySelector('#rsw-survival-hud .sh-objective');
    const rect = d ? d.getBoundingClientRect() : null;
    const objRect = obj ? obj.getBoundingClientRect() : null;
    const buttons = d ? [...d.querySelectorAll('button')].map((b) => {
      const r = b.getBoundingClientRect();
      return { text: b.textContent.slice(0, 26), h: Math.round(r.height), w: Math.round(r.width), fs: getComputedStyle(b).fontSize };
    }) : [];
    const h2 = d ? d.querySelector('h2') : null;
    const p = d ? d.querySelector('p') : null;
    return {
      view: window.__rswEvidence.view,
      scrollW: document.documentElement.scrollWidth,
      innerW: window.innerWidth,
      dialogOverflowX: d ? d.scrollWidth - d.clientWidth : 0,
      dialogOverflowY: d ? Math.max(0, d.scrollHeight - d.clientHeight) : 0,
      dialog: rect ? { top: Math.round(rect.top), bottom: Math.round(rect.bottom), w: Math.round(rect.width), h: Math.round(rect.height) } : null,
      objective: objRect ? { top: Math.round(objRect.top), bottom: Math.round(objRect.bottom), w: Math.round(objRect.width), h: Math.round(objRect.height), overflow: obj.scrollHeight - obj.clientHeight, text: obj.textContent } : null,
      titleFs: h2 ? getComputedStyle(h2).fontSize : null,
      bodyFs: p ? getComputedStyle(p).fontSize : null,
      buttons,
      tag: (document.getElementById('tag') || {}).textContent || '',
      err: (document.getElementById('err') || {}).textContent || '',
    };
  });
  await page.screenshot({ path: `${OUT}/${file}` });
  const bad = errors.length || info.err || info.scrollW > info.innerW || info.dialogOverflowX > 0
    || (info.dialog && info.dialog.bottom > 844) || (info.objective && info.objective.overflow > 1)
    || (info.buttons.some((b) => b.h < 44));
  if (bad) failed++;
  console.log(`${file} ${bad ? 'FAIL' : 'PASS'} ${JSON.stringify(info)} errors=${JSON.stringify(errors)}`);
  await page.close();
}
await browser.close();
if (failed) process.exit(1);
