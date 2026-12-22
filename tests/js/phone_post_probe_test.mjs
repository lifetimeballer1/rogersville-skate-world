// Wave B: pure logic for the S8 phone post boot probe + auto-shed decision.
// Run: node tests/js/phone_post_probe_test.mjs
import assert from 'node:assert/strict';
import {
  PHONE_POST_PROBE, parsePhonePostForce, evaluatePhonePostProbe, createPhonePostProbe,
} from '../../web/phone_post_probe.js';

let checks = 0;
const ok = (cond, msg) => { assert.ok(cond, msg); checks++; };
const eq = (a, b, msg) => { assert.equal(a, b, msg); checks++; };
const near = (a, b, tol, msg) => { assert.ok(Math.abs(a - b) <= tol, `${msg} (${a} vs ${b})`); checks++; };

// --- config: a short 1-2 s window at the phone floor ------------------------
ok(PHONE_POST_PROBE.windowMs >= 1000 && PHONE_POST_PROBE.windowMs <= 2000, 'probe window is 1-2 s');
eq(PHONE_POST_PROBE.floorFps, 50, 'probe floor matches the phone governor floor');
ok(PHONE_POST_PROBE.minFrames >= 8, 'probe needs a real sample count');
ok(PHONE_POST_PROBE.maxP95Ms <= 34, 'p95 guard stays at the 30 fps frame budget');
ok(PHONE_POST_PROBE.warmupFrames >= 0, 'warmup frames are non-negative');
ok(PHONE_POST_PROBE.maxGapMs >= PHONE_POST_PROBE.windowMs, 'gap restart threshold is at least the window');

// --- QA force parsing -------------------------------------------------------
for (const v of ['1', 'on', 'pass', 'true', 'ON', ' Pass ']) eq(parsePhonePostForce(v), true, `force ${v} -> keep Q1`);
for (const v of ['0', 'off', 'fail', 'false', 'OFF', ' Fail ']) eq(parsePhonePostForce(v), false, `force ${v} -> shed Q0`);
for (const v of ['', null, undefined, 'maybe', '2']) eq(parsePhonePostForce(v), null, `force ${v} -> run the probe`);

// --- pure decision ----------------------------------------------------------
const fast = Array.from({ length: 90 }, () => 16.7);
const slow = Array.from({ length: 45 }, () => 33.3);
const fastRes = evaluatePhonePostProbe(fast);
eq(fastRes.pass, true, '60 fps holds the budget');
eq(fastRes.reason, 'holds-budget', '60 fps reason');
eq(fastRes.samples, 90, '60 fps sample count');
near(fastRes.fps, 59.9, 0.1, '60 fps reported');
eq(fastRes.p50_ms, 16.7, '60 fps p50');
eq(fastRes.p95_ms, 16.7, '60 fps p95');
eq(fastRes.max_ms, 16.7, '60 fps max');

const slowRes = evaluatePhonePostProbe(slow);
eq(slowRes.pass, false, '30 fps sheds');
eq(slowRes.reason, 'below-floor', '30 fps reason');
near(slowRes.fps, 30, 0.1, '30 fps reported');

const fewRes = evaluatePhonePostProbe(fast.slice(0, 8));
eq(fewRes.pass, false, 'too few frames sheds');
eq(fewRes.reason, 'too-few-frames', 'too few frames reason');
eq(fewRes.fps, null, 'too few frames has no fps');
eq(evaluatePhonePostProbe([]).reason, 'too-few-frames', 'empty window sheds');
eq(evaluatePhonePostProbe(null).reason, 'too-few-frames', 'null window sheds');

// 15% dropped frames (85 x 16.7 + 15 x 33.3): mean 19.19 ms -> 52.1 fps, p95 33.3.
const mostlyFast = [...Array.from({ length: 85 }, () => 16.7), ...Array.from({ length: 15 }, () => 33.3)];
const mostlyFastRes = evaluatePhonePostProbe(mostlyFast);
eq(mostlyFastRes.pass, true, '15% dropped frames still holds 50 fps');
near(mostlyFastRes.fps, 52.1, 0.1, '15% dropped fps');
eq(mostlyFastRes.p95_ms, 33.3, '15% dropped p95');

// 30% dropped frames (70 x 16.7 + 30 x 33.3): mean 21.68 ms -> 46.1 fps.
const janky = [...Array.from({ length: 70 }, () => 16.7), ...Array.from({ length: 30 }, () => 33.3)];
const jankyRes = evaluatePhonePostProbe(janky);
eq(jankyRes.pass, false, '30% dropped frames sheds');
eq(jankyRes.reason, 'below-floor', '30% dropped reason');
near(jankyRes.fps, 46.1, 0.1, '30% dropped fps');

// 92 fast + 8 at 45 ms: mean 18.96 ms -> 52.7 fps passes the floor, but the
// p95 guard catches the sustained jank (p95 45 > 34).
const spiky = [...Array.from({ length: 92 }, () => 16.7), ...Array.from({ length: 8 }, () => 45)];
const spikyRes = evaluatePhonePostProbe(spiky);
eq(spikyRes.pass, false, 'p95 spike sheds even when mean fps passes');
eq(spikyRes.reason, 'p95-spike', 'p95 spike reason');
near(spikyRes.fps, 52.7, 0.1, 'p95 spike mean fps');

// Invalid samples are ignored, not counted as frames.
const dirty = [0, -5, NaN, Infinity, null, undefined, 'x', ...fast];
const dirtyRes = evaluatePhonePostProbe(dirty);
eq(dirtyRes.pass, true, 'invalid samples are ignored');
eq(dirtyRes.samples, 90, 'invalid samples do not count');

// Percentiles + rounding on a known ladder.
const ladder = Array.from({ length: 20 }, (_, i) => i + 1);
const ladderRes = evaluatePhonePostProbe(ladder);
eq(ladderRes.samples, 20, 'ladder sample count');
eq(ladderRes.p50_ms, 10, 'ladder p50');
eq(ladderRes.p95_ms, 19, 'ladder p95');
eq(ladderRes.max_ms, 20, 'ladder max');
near(ladderRes.fps, 95.2, 0.1, 'ladder fps');

// --- state machine ----------------------------------------------------------
const probe = createPhonePostProbe();
eq(probe.state().phase, 'idle', 'probe starts idle');
eq(probe.isRunning(), false, 'idle is not running');
eq(probe.sample(16.7, 16.7), null, 'sample before begin is ignored');
eq(probe.begin(0), null, 'real probe begins running');
eq(probe.isRunning(), true, 'probe is running after begin');
eq(probe.state().phase, 'running', 'state reports running');
eq(probe.sample(16.7, 16.7), null, 'window not elapsed yet');
let res = null;
for (let i = 2; i <= 90 && !res; i++) res = probe.sample(16.7, i * 16.7);
ok(res && res.pass === true, 'fast window keeps Q1');
eq(res.samples, 88, 'warmup frames are dropped');
eq(probe.isRunning(), false, 'probe stops after deciding');
eq(probe.state().phase, 'done', 'state reports done');
eq(probe.sample(16.7, 9999), res, 'samples after done return the same result');
eq(probe.begin(9999), res, 'begin after done is a no-op');
eq(probe.state().result.pass, true, 'state exposes the result');
const copy = probe.state().result;
copy.pass = false;
eq(probe.result().pass, true, 'state result is a copy');

// Warmup frames are skipped even when they are slow.
const warm = createPhonePostProbe();
warm.begin(0);
eq(warm.sample(500, 16.7), null, 'warmup 1 recorded');
eq(warm.sample(500, 33.4), null, 'warmup 2 recorded');
let warmRes = null;
for (let i = 1; i <= 90 && !warmRes; i++) warmRes = warm.sample(16.7, 33.4 + i * 16.7);
ok(warmRes && warmRes.pass === true, 'slow warmup frames do not fail the probe');
eq(warmRes.samples, 88, 'warmup frames excluded from the decision');

// Too few frames in the window fails closed.
const sparse = createPhonePostProbe();
sparse.begin(0);
let sparseRes = null;
for (let i = 1; i <= 5 && !sparseRes; i++) sparseRes = sparse.sample(400, i * 400);
ok(sparseRes && sparseRes.pass === false, 'sparse window sheds');
eq(sparseRes.reason, 'too-few-frames', 'sparse window reason');

// A multi-second gap (tab switch / stall) restarts the window.
const gap = createPhonePostProbe();
gap.begin(0);
eq(gap.sample(16.7, 16.7), null, 'pre-gap sample');
eq(gap.sample(5000, 5016.7), null, 'gap restarts the window');
eq(gap.state().samples, 0, 'gap clears the samples');
let gapRes = null;
for (let i = 1; i <= 90 && !gapRes; i++) gapRes = gap.sample(16.7, 5016.7 + i * 16.7);
ok(gapRes && gapRes.pass === true, 'post-gap fast window keeps Q1');
eq(gapRes.samples, 88, 'gap sample is not counted');

// Forced QA results resolve at begin without measuring.
const forceOn = createPhonePostProbe({ forced: true });
const onRes = forceOn.begin(0);
eq(onRes.pass, true, 'forced pass keeps Q1');
eq(onRes.reason, 'forced-pass', 'forced pass reason');
eq(forceOn.isRunning(), false, 'forced pass does not run');
const forceOff = createPhonePostProbe({ forced: false });
const offRes = forceOff.begin(0);
eq(offRes.pass, false, 'forced fail sheds Q0');
eq(offRes.reason, 'forced-fail', 'forced fail reason');
eq(forceOff.isRunning(), false, 'forced fail does not run');

// force() mid-window decides immediately.
const mid = createPhonePostProbe();
mid.begin(0);
mid.sample(16.7, 16.7);
const midRes = mid.force(false);
eq(midRes.pass, false, 'mid-window force fail sheds');
eq(midRes.reason, 'forced-fail', 'mid-window force reason');
eq(midRes.samples, 1, 'mid-window force keeps the sample count');
eq(mid.force(true), midRes, 'force after done is a no-op');

console.log(`phone_post_probe_test PASS (${checks} checks)`);
