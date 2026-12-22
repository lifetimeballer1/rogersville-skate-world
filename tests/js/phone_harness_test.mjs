// Wave A phone proof harness: pure helper logic + source guards for the build
// stamp, Survival-pause diagnostics, phone T_world mark, ?perf=1 strip and
// ?qa=1 playtest hook.
import { readFileSync } from 'node:fs';
import {
  parseBuildStamp, summarizeFrameTimes, resolveTWorld, QA_TIME, qaTimeProgress, rescaleCycleForDay,
} from '../../web/phone_harness.js';

let n = 0, fails = 0;
const ok = (c, m) => { n++; if (!c) { fails++; console.error('FAIL', m); } };
const eq = (a, b, m) => { n++; if (JSON.stringify(a) !== JSON.stringify(b)) { fails++; console.error('FAIL', m, JSON.stringify(a), '!=', JSON.stringify(b)); } };

// --- build stamp parsing ---------------------------------------------------
eq(parseBuildStamp('802f59b@2026-12-22T13:00:00Z', null),
  { sha: '802f59b', built_at: '2026-12-22T13:00:00Z', source: 'meta' }, 'meta stamp parsed');
eq(parseBuildStamp('', null), { sha: 'local', built_at: null, source: 'local' }, 'no stamp falls back to local');
eq(parseBuildStamp('   ', ''), { sha: 'local', built_at: null, source: 'local' }, 'blank stamp stays local');
eq(parseBuildStamp('abc1234', null), { sha: 'abc1234', built_at: null, source: 'meta' }, 'sha without time is valid');
eq(parseBuildStamp('802f59b@2026-12-22T13:00:00Z', 'deadbee'),
  { sha: 'deadbee', built_at: null, source: 'query' }, '?build= query marker wins');
ok(parseBuildStamp('x'.repeat(80), null).sha.length === 40, 'sha capped at 40 chars');
ok(parseBuildStamp('a@' + 'b'.repeat(80), null).built_at.length === 40, 'built_at capped at 40 chars');

// --- windowed frame-time percentiles --------------------------------------
eq(summarizeFrameTimes([]), { window_fps: null, p50_ms: null, p95_ms: null, max_ms: null, samples: 0 }, 'empty samples -> nulls');
const perf = summarizeFrameTimes([16, 16, 16, 33, 50]);
eq(perf.samples, 5, 'sample count');
eq(perf.p50_ms, 16, 'p50');
eq(perf.p95_ms, 50, 'p95');
eq(perf.max_ms, 50, 'max');
ok(Math.abs(perf.window_fps - Math.round((1000 / (131 / 5)) * 10) / 10) < 0.001, 'window fps from mean frame ms');
eq(summarizeFrameTimes([16, 0, NaN, -5, 33, null]).samples, 2, 'invalid samples filtered');
const p100 = summarizeFrameTimes(new Array(120).fill(16.6667));
eq(p100.samples, 120, 'full window kept');
ok(p100.window_fps > 59.9 && p100.window_fps < 60.1, '120x16.67ms ~ 60 fps');
ok(p100.p50_ms <= p100.p95_ms && p100.p95_ms <= p100.max_ms, 'percentiles ordered');

// --- phone T_world mark mapping -------------------------------------------
eq(resolveTWorld([['rsw:shim', 0], ['rsw:glb-instanced', 11799]], false), 11799, 'desktop glb-instanced wins');
eq(resolveTWorld([['rsw:shim', 0], ['rsw:phone-ready', 12345.4]], true), 12345, 'phone maps T_world to phone-ready');
eq(resolveTWorld([['rsw:shim', 0]]), null, 'absent mark stays null');
eq(resolveTWorld([['rsw:shim', 0]], false), null, 'missing phone mark stays null');
eq(resolveTWorld([['rsw:glb-instanced', 500], ['rsw:phone-ready', 900]], true), 500, 'desktop mark preferred if both exist');
eq(resolveTWorld([], true), null, 'no marks -> null');

// --- playtest time presets -------------------------------------------------
eq(qaTimeProgress('Noon'), 0.25, 'Noon progress');
eq(qaTimeProgress('night'), 0.9, 'Night progress case-insensitive');
eq(qaTimeProgress('nope'), null, 'unknown preset -> null');
for (const k of Object.keys(QA_TIME)) ok(QA_TIME[k] > 0 && QA_TIME[k] < 1, `${k} progress in (0,1)`);
ok(QA_TIME.Night >= 0.8, 'Night preset is in the raid/swarm window');

// --- QA day change keeps normalized cycle progress -------------------------
eq(rescaleCycleForDay(702, 780, 600), 540, 'night progress preserved from day 4 to day 1');
ok(rescaleCycleForDay(702, 780, 600) < 600, 'day 1 cycle stays below day 1 length');
eq(rescaleCycleForDay(195, 780, 600), 150, 'noon progress preserved');
eq(rescaleCycleForDay(0, 600, 780), 0, 'dawn stays dawn');
eq(rescaleCycleForDay(600, 600, 780), 780, 'full cycle maps to full cycle');
eq(rescaleCycleForDay(NaN, 600, 780), 0, 'invalid cycle -> 0');
eq(rescaleCycleForDay(100, 0, 780), 0, 'invalid old length -> 0');

// --- source guards ---------------------------------------------------------
const game = readFileSync(new URL('../../web/game.js', import.meta.url), 'utf8');
const html = readFileSync(new URL('../../index.html', import.meta.url), 'utf8');
const pages = readFileSync(new URL('../../.github/workflows/pages.yml', import.meta.url), 'utf8');
const runbook = readFileSync(new URL('../../docs/coverage/SWARM3_20261214_b0phone.md', import.meta.url), 'utf8');

ok(game.includes("from './phone_harness.js'"), 'game imports phone_harness');
ok(!game.includes("build: 'unknown'"), 'diagnostics no longer reports build unknown');
ok(game.includes('build: buildStamp()'), 'diagnostics reports buildStamp()');
ok(game.includes('fps_window: perf.window_fps'), 'diagnostics has window fps');
ok(game.includes('frame_ms: { p50: perf.p50_ms, p95: perf.p95_ms'), 'diagnostics has p50/p95 frame ms');
ok(game.includes('pixelRatio: renderer.getPixelRatio()'), 'diagnostics has pixelRatio');
ok(game.includes('atmosphereShed: atmosphereShed'), 'diagnostics has atmosphereShed');
ok(game.includes('postShed: postShed'), 'diagnostics has postShed');
ok(game.includes('locked30: govLocked30'), 'diagnostics has governor locked30');
ok(game.includes('diagErrors: { count: __diagErrors.length'), 'diagnostics has __diagErrors summary');
ok(game.includes('window.__rsw.diagErrors'), '__rsw exposes diag errors');
ok(game.includes("window.__rswMark('rsw:phone-ready')"), 'phone-ready mark emitted at ready');
ok(game.includes('T_world: resolveTWorld(marks'), 'T_world mapped through resolveTWorld');
ok(game.includes('blenderMapSkippedPhone'), 'phone skip flag drives T_world mapping');
ok(game.includes('const PERF_STRIP ='), '?perf=1 flag present');
ok(game.includes("perfStripEl.id = 'rsw-perf'"), 'perf strip element id');
ok(game.includes('if (PERF_STRIP) updatePerfStrip(t);'), 'perf strip updated in frame loop');
ok(game.includes('recordPerfFrame(rawDt * 1000)'), 'frame loop records raw frame samples');
ok(!game.includes('recordPerfFrame(m * 1000)'), 'frame loop does not clamp stall samples to 500 ms');
ok(game.includes("state.mode !== 'paused' || !perfCount"), 'paused frames do not overwrite play window');
ok(game.includes('rescaleCycleForDay(oldCycle, oldLen, nextLen)'), 'QA day change rescales the cycle');
ok(game.includes('const QA_MODE ='), '?qa=1 flag present');
ok(game.includes('window.__rsw.qa = { downtown: qaDowntown, nightRaid: qaNightRaid'), 'qa helpers exposed');
ok(game.includes("mk('Downtown'") && game.includes("mk('Night raid'"), 'playtest row has Downtown + Night raid');
ok(game.includes("mk('Day 4'") && game.includes("mk('Night'"), 'playtest row has day/time controls');
const diagFn = game.slice(game.indexOf('function buildDiagnosticsMenu'), game.indexOf('buildPlaytestMenu'));
ok(diagFn.length > 100, 'diagnostics menu function found');
ok(!diagFn.includes('free-skate-only'), 'diagnostics menu is not free-skate-only');
ok(diagFn.includes("quit.insertAdjacentElement('afterend', row)"), 'diagnostics row sits under Quit above the fold');
ok(diagFn.includes("btn.dataset.diag = 'copy'"), 'Copy diagnostics button kept');
ok(diagFn.includes('row.dataset.diagRow'), 'diagnostics row marker present');
const playFn = game.slice(game.indexOf('function buildPlaytestMenu'), game.indexOf('buildPlaytestMenu();'));
ok(playFn.length > 100 && playFn.includes('if (!QA_MODE) return;'), 'playtest menu gated on ?qa=1');
ok(html.includes('<meta name="rsw-build" content="">'), 'index.html carries the build meta placeholder');
ok(pages.includes('python scripts/write_build_stamp.py _site'), 'Pages workflow stamps the build');
ok(runbook.includes('warm') && runbook.includes('cold-private'), 'runbook names both arms');
ok(runbook.includes('10-minute') && runbook.includes('Copy diagnostics'), 'runbook covers soak + diagnostics paste');
ok(runbook.includes('?qa=1') && runbook.includes('?perf=1'), 'runbook names the playtest + perf flags');
ok(runbook.includes('look, feel, play') && runbook.includes('battery'), 'runbook asks for ratings + device/battery notes');
ok(runbook.toLowerCase().includes('heat'), 'runbook asks for heat notes');
ok(!runbook.includes('covers the whole soak'), 'runbook does not claim one paste covers the whole soak');
ok(runbook.includes('rolling window'), 'runbook describes the rolling window');

console.log(`phone_harness_test: ${n - fails}/${n} checks passed`);
process.exit(fails ? 1 : 0);
