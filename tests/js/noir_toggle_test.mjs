// Noir toggle (VFX slice 7): replace-not-stack, Q1 luma cap, persistence,
// governor behaviour. Mock chains record every call; no GL needed because
// noir_toggle.js injects its chains. Comic-look budget terms that live
// behind a bare 'three' import are asserted against the source text.
// Run by tests/test_noir_toggle.py (pytest) or directly: node this file.
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import {
  NOIR_SETTING_KEY, NOIR_MAX_QUALITY, NOIR_SETTING,
  noirQualityFor, noirPassPlan, parseNoirSetting,
  readNoirSetting, writeNoirSetting, createNoirToggle,
} from '../../web/noir_toggle.js';

let checks = 0;
function ok(cond, msg) { assert.ok(cond, msg); checks++; }
function eq(a, b, msg) { assert.equal(a, b, msg); checks++; }

function mockChain(name) {
  const calls = [];
  return {
    name, calls, renders: 0, quality: null, size: null, exposure: undefined,
    style: null, grade: null, disposed: false,
    render() { this.renders++; calls.push('render'); },
    setSize(w, h) { this.size = [w, h]; calls.push('setSize'); },
    setQuality(q) { this.quality = q; calls.push('setQuality:' + q); },
    setExposure(v) { this.exposure = v; calls.push('setExposure'); },
    setGrade(g) { this.grade = { ...(this.grade || {}), ...g }; calls.push('setGrade'); },
    setStyle(s) { this.style = s; calls.push('setStyle:' + s); return true; },
    dispose() { this.disposed = true; calls.push('dispose'); },
  };
}

function mockStorage(seed = {}) {
  const map = new Map(Object.entries(seed));
  return {
    map,
    getItem(k) { return map.has(k) ? map.get(k) : null; },
    setItem(k, v) { map.set(k, String(v)); },
  };
}

// --- pure helpers -----------------------------------------------------------
eq(NOIR_MAX_QUALITY, 1, 'noir capped at Q1');
eq(noirQualityFor(0), 0, 'governor Q0 -> noir off/direct');
eq(noirQualityFor(1), 1, 'governor Q1 -> luma ink');
eq(noirQualityFor(2), 1, 'governor Q2 -> still Q1 luma, no prepass');
eq(noirQualityFor(99), 1, 'quality clamped high');
eq(noirQualityFor(-3), 0, 'quality clamped low');
eq(noirPassPlan(1).inkFrom, 'luma', 'Q1 ink from luma');
eq(noirPassPlan(1).passes.length, 2, 'noir Q1 is scene + composite only');
ok(!noirPassPlan(2).bloom && !noirPassPlan(2).prepass && !noirPassPlan(2).grain,
  'no bloom/prepass/grain at any governor tier');
eq(parseNoirSetting('1'), true);
eq(parseNoirSetting('0'), false);
eq(parseNoirSetting('yes'), false, 'unknown stored value reads as off');
eq(parseNoirSetting(null), false);
eq(NOIR_SETTING.defaultValue, false, 'noir defaults off');
eq(NOIR_SETTING.key, NOIR_SETTING_KEY);

// --- default off: filmic only, noir never built -----------------------------
{
  const filmic = mockChain('filmic');
  let noirBuilt = 0;
  const t = createNoirToggle({
    filmic,
    createNoir: () => { noirBuilt++; return mockChain('noir'); },
    storage: mockStorage(),
    quality: 2,
  });
  eq(t.isNoir(), false);
  eq(noirBuilt, 0, 'noir chain is lazy: zero cost while off');
  eq(filmic.quality, 2, 'filmic keeps full governor quality');
  t.render(); t.render();
  eq(filmic.renders, 2, 'filmic renders');
  eq(t.debug().activePath, 'filmic');
  eq(t.debug().stacked, false);
}

// --- persisted on: noir replaces filmic, filmic parked at Q0 ----------------
{
  const filmic = mockChain('filmic');
  let noir = null;
  const storage = mockStorage({ [NOIR_SETTING_KEY]: '1' });
  const t = createNoirToggle({
    filmic,
    createNoir: () => { noir = mockChain('noir'); return noir; },
    storage,
    quality: 2, // desktop governor: noir must still cap at Q1
  });
  eq(t.isNoir(), true, 'persisted preference honoured at boot');
  eq(noir.style, 'noir', 'noir style applied on build');
  eq(noir.quality, 1, 'noir capped Q1 even at governor Q2');
  eq(filmic.quality, 0, 'filmic parked Q0 (targets freed), not stacked');
  t.render();
  eq(noir.renders, 1, 'noir renders');
  eq(filmic.renders, 0, 'filmic does not render: replace, never stack');
  eq(t.debug().inkFrom, 'luma');
  eq(t.debug().effectiveQuality, 1);

  // Governor steps: noir sheds to direct at Q0, never rises past Q1.
  t.setQuality(0);
  eq(noir.quality, 0, 'governor Q0 sheds noir to direct render');
  eq(filmic.quality, 0, 'filmic stays parked');
  t.render();
  eq(noir.renders, 2, 'Q0 still renders through the active chain (direct)');
  t.setQuality(2);
  eq(noir.quality, 1, 'governor recovery returns noir to Q1 cap, not Q2');

  // Toggle off: persistence written, filmic wakes at full quality, noir parks.
  const seen = [];
  const t2storage = storage;
  eq(t.toggle(), false);
  eq(t2storage.map.get(NOIR_SETTING_KEY), '0', 'toggle off persists');
  eq(noir.quality, 0, 'noir parked Q0 when off');
  eq(filmic.quality, 2, 'filmic restored to governor quality');
  t.render();
  eq(filmic.renders, 1, 'filmic renders again');
  eq(noir.renders, 2, 'noir does not render while off');
  eq(t.toggle(), true);
  eq(storage.map.get(NOIR_SETTING_KEY), '1', 'toggle on persists');
  eq(seen.length, 0);
}

// --- onChange + settings descriptor -----------------------------------------
{
  const events = [];
  const t = createNoirToggle({
    filmic: mockChain('filmic'),
    createNoir: () => mockChain('noir'),
    storage: mockStorage(),
    quality: 1,
    onChange: (on, state) => events.push([on, state.activePath]),
  });
  eq(t.getSetting().value, false);
  eq(t.getSetting().label, 'Noir ink');
  t.setNoir(true);
  t.setNoir(true); // no change -> no duplicate event
  eq(events.length, 1, 'onChange fires once per change');
  assert.deepEqual(events[0], [true, 'noir']); checks++;
  eq(t.getSetting().value, true);
  t.applySetting('0');
  eq(t.isNoir(), false, 'applySetting accepts stored form');
  t.applySetting(true);
  eq(t.isNoir(), true, 'applySetting accepts boolean form');
}

// --- size / exposure / grade replay across the switch -----------------------
{
  const filmic = mockChain('filmic');
  let noir = null;
  const t = createNoirToggle({
    filmic,
    createNoir: () => { noir = mockChain('noir'); return noir; },
    storage: mockStorage(),
    quality: 1,
  });
  t.setSize(390, 844); // phone CSS pixels
  t.setExposure(null);
  t.setGrade({ saturation: 0.9 });
  eq(filmic.grade.saturation, 0.9, 'grade routes to active filmic');
  t.setNoir(true);
  assert.deepEqual(noir.size, [390, 844]); checks++;
  eq(noir.exposure, null, 'exposure replayed onto noir (follow renderer)');
  eq(noir.grade, null, 'filmic grade does not leak into noir');
  t.setGrade({ ink: 0.9 });
  eq(noir.grade.ink, 0.9, 'grade routes to active noir');
  t.setSize(844, 390);
  assert.deepEqual(noir.size, [844, 390]); checks++;
  t.setNoir(false);
  assert.deepEqual(filmic.size, [844, 390], 'latest size replayed back to filmic'); checks++;
  eq(filmic.grade.saturation, 0.9, 'filmic grade remembered');
  t.setNoir(true);
  eq(noir.grade.ink, 0.9, 'noir grade remembered');
}

// --- storage failures never break the toggle --------------------------------
{
  const throwing = {
    getItem() { throw new Error('private mode'); },
    setItem() { throw new Error('quota'); },
  };
  eq(readNoirSetting(throwing), false);
  eq(writeNoirSetting(throwing, true), false);
  const t = createNoirToggle({
    filmic: mockChain('filmic'),
    createNoir: () => mockChain('noir'),
    storage: throwing,
    quality: 1,
  });
  eq(t.toggle(), true, 'toggle works when persistence throws');
  eq(t.debug().persisted, false, 'debug reports non-persistence honestly');
  t.render(); // must not throw
  checks++;
}

// --- noir build failure degrades to filmic, preference kept, retry works ----
{
  const filmic = mockChain('filmic');
  let attempts = 0;
  const errors = [];
  const t = createNoirToggle({
    filmic,
    createNoir: () => {
      attempts++;
      if (attempts === 1) throw new Error('no half-float');
      return mockChain('noir');
    },
    storage: mockStorage(),
    quality: 1,
    onError: (e) => errors.push(e.message),
  });
  t.setNoir(true);
  eq(t.isNoir(), true, 'preference kept after build failure');
  eq(t.debug().degraded, true);
  eq(t.debug().activePath, 'filmic', 'filmic carries the frame');
  eq(errors[0], 'no half-float');
  t.render();
  eq(filmic.renders, 1, 'degraded render goes to filmic, never blank');
  t.setNoir(true); // retry
  eq(attempts, 2, 'setNoir(true) retries a degraded build');
  eq(t.debug().activePath, 'noir');
  eq(t.debug().degraded, false);
}

// --- explicit initial wins over storage; dispose ownership ------------------
{
  const filmic = mockChain('filmic');
  let noir = null;
  const t = createNoirToggle({
    filmic,
    createNoir: () => { noir = mockChain('noir'); return noir; },
    storage: mockStorage({ [NOIR_SETTING_KEY]: '1' }),
    initialNoir: false,
    quality: 1,
  });
  eq(t.isNoir(), false, 'explicit initialNoir beats storage');
  eq(noir, null, 'noir not built while off');
  t.setNoir(true);
  t.dispose();
  eq(noir.disposed, true, 'factory-built noir is disposed');
  eq(filmic.disposed, false, 'passed-in filmic is caller-owned, not disposed');
  eq(filmic.quality, 0, 'passed-in filmic parked on dispose');
  t.render(); // no-op after dispose, must not throw
  checks++;
}

// --- comic_look Q1 budget terms (source-asserted; bare 'three' import) ------
{
  const src = readFileSync(new URL('../../web/comic_look.js', import.meta.url), 'utf8');
  ok(src.includes('export function comicQualityPlan'), 'comic quality plan exported');
  ok(src.includes('export const COMIC_NOIR_GRADE'), 'noir grade exported as data');
  const bloomAt = src.indexOf('brightRT = makeTarget');
  const guardAt = src.lastIndexOf('if (quality >= QUALITY_HIGH)', bloomAt);
  ok(guardAt !== -1 && bloomAt - guardAt < 200,
    'bloom targets allocated only at Q2, not on the Q1 phone tier');
  ok(src.includes('u.uGrain.value = high ? grade.grain : 0'), 'grain gated to Q2');
  ok(src.includes('u.uWobble.value = high ? grade.wobble : 0'), 'wobble gated to Q2');
  ok(src.includes('u.uPaper.value = high ? grade.paper : 0'), 'paper gated to Q2');
  ok(src.includes('clamp(uInkWidth'), 'luma ink honours inkWidth at Q1');
  // Noir style stays monochrome ink: the look Tension toggles to.
  const noirBlock = src.slice(src.indexOf('noir: {'), src.indexOf('clean: {'));
  ok(/saturation: 0\.0/.test(noirBlock), 'noir saturation is 0');
  ok(/ink: 0\.9/.test(noirBlock), 'noir ink is strong');
}

// --- phone floor: governor Q0 boot, noir opt-in spends Q1, shed takes it ---
{
  const filmic = mockChain('filmic');
  let noir = null;
  const t = createNoirToggle({
    filmic,
    createNoir: () => { noir = mockChain('noir'); return noir; },
    storage: mockStorage(),
    quality: 0,      // phone boot tier
    noirFloor: 1,    // opt-in floor
  });
  eq(filmic.quality, 0, 'phone boot: filmic parked, no targets');
  t.setNoir(true);
  eq(noir.quality, 1, 'noir floor spends Q1 luma on phone despite governor Q0');
  eq(t.debug().noirVisible, true);
  eq(filmic.quality, 0, 'filmic still parked: floor replaces, never stacks');
  t.shedNoir();
  eq(noir.quality, 0, 'governor shed takes the floor back');
  eq(t.isNoir(), true, 'preference survives shed');
  eq(t.debug().noirVisible, false, 'debug admits ink is not on screen');
  t.resetShed();
  eq(noir.quality, 1, 'governor reset restores the floor');
  t.shedNoir();
  t.setNoir(false);
  t.setNoir(true);
  eq(noir.quality, 1, 'explicit re-toggle re-spends the floor');
}
{
  // No floor (desktop default): governor Q0 means no ink, honestly reported.
  let noir = null;
  const t = createNoirToggle({
    filmic: mockChain('filmic'),
    createNoir: () => { noir = mockChain('noir'); return noir; },
    storage: mockStorage({ [NOIR_SETTING_KEY]: '1' }),
    quality: 0,
  });
  eq(noir.quality, 0);
  eq(t.debug().noirVisible, false);
  eq(t.debug().inkFrom, 'off');
}

console.log(`noir_toggle PASS (${checks} checks)`);
