// F4a combat feel and enemies: retuned melee feel (guns untouched), swing arc
// cue, wind-up before damage, dodge i-frames, knockback/stagger/down, three
// enemy kinds, soft aim lock, hit-direction edge flash, two-second down state,
// reload reachable on touch, one reward path.
//
// Run: node tests/js/f4_combat_test.mjs   (prints "f4 PASS (N checks)")
import assert from 'node:assert';
import { readFileSync, existsSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';
import { WEAPON_DEFS, HIT_FEEL } from '../../web/weapons.js';
import {
  PHONE_FEEL, ENEMY_KINDS, ENEMY_KIND_IDS, createDrillFight, aimLock, aimTurn, edgeFlash,
  downState, windupTell, reloadButton, hitWeight, kindCue, swingArcCue, hitBearing,
} from '../../web/combat_f4.js';
import {
  createCombatState, tryDodge, incomingDamage, tickCombat, DODGE_IFRAMES,
} from '../../web/combat_feel.js';
import { HUNTER_BEAT_HITS, defaultStoryState, applyNpcDialogue } from '../../web/story_state.js';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..', '..');
const read = (p) => readFileSync(join(ROOT, p), 'utf8');
const gameSrc = read('web/game.js');
const touchSrc = read('web/touch_hud.js');
const htmlSrc = read('index.html');
const hudSrc = read('web/survival_hud.js');
const weaponsSrc = read('web/weapons.js');

let passed = 0;
const check = (name, fn) => {
  try { fn(); passed++; console.log('  ok  ' + name); } catch (e) {
    console.error('FAIL  ' + name + '\n      ' + (e && e.message ? e.message : e));
    process.exit(1);
  }
};

const step = (drill, dt, ctx, n = 1) => { for (let i = 0; i < n; i++) drill.tick(dt, ctx); };

// 1. Guns untouched: every gun number stays exactly as it shipped.
check('gun numbers unchanged (pistol, shotgun, rifle)', () => {
  const base = {
    rifle: { damage: 55, range: 32, arc: 0.35, knockback: 3.0, maxTargets: 1, cooldown: 0.95, swingDur: 0.30, hitTime: 0.02, hitStop: 0.05, shake: 0.55, ammo: 6, mag: 6, pellets: 1, spread: 0.02, reloadDur: 1.85 },
    pistol: { damage: 32, range: 18, arc: 0.42, knockback: 2.4, maxTargets: 1, cooldown: 0.28, swingDur: 0.18, hitTime: 0.02, hitStop: 0.035, shake: 0.32, ammo: 8, mag: 8, pellets: 1, spread: 0.04, reloadDur: 1.25 },
    shotgun: { damage: 42, range: 14, arc: 0.55, knockback: 5.2, maxTargets: 3, cooldown: 0.85, swingDur: 0.28, hitTime: 0.02, hitStop: 0.06, shake: 0.62, ammo: 5, mag: 5, pellets: 6, spread: 0.12, reloadDur: 1.55 },
  };
  for (const [id, want] of Object.entries(base)) {
    for (const [k, v] of Object.entries(want)) {
      assert.strictEqual(WEAPON_DEFS[id][k], v, id + '.' + k + ' changed');
    }
    assert.strictEqual(WEAPON_DEFS[id].kind, 'gun');
  }
});

// 2. Melee feel retuned for 2x phone scale (feel numbers only).
check('melee feel retuned at phone scale', () => {
  assert.ok(WEAPON_DEFS.bat.hitStop >= 0.09, 'bat hit stop >= 90 ms');
  assert.ok(WEAPON_DEFS.knife.hitStop >= 0.04 && WEAPON_DEFS.knife.hitStop < WEAPON_DEFS.bat.hitStop, 'knife lighter than bat');
  assert.ok(HIT_FEEL.maxHitStop >= 0.11, 'hit-stop cap raised for heavy phone hits');
  assert.ok(HIT_FEEL.maxTraumaAdd >= 0.7, 'shake cap raised a little');
  for (const [id, d] of Object.entries(WEAPON_DEFS)) {
    if (d.kind !== 'melee') continue;
    assert.ok(d.hitStop <= HIT_FEEL.maxHitStop, id + ' hit stop under the cap');
    assert.ok(d.hitStop >= 0.03, id + ' hit stop reads at phone size (>= 30 ms)');
  }
  // damage, range and cooldown stay as they were
  assert.strictEqual(WEAPON_DEFS.bat.damage, 34);
  assert.strictEqual(WEAPON_DEFS.bat.range, 2.6);
  assert.strictEqual(WEAPON_DEFS.skateboard.damage, 22);
});

// 3. One short swing arc cue.
check('swing arc cue shows at the hit frame and ends', () => {
  const d = WEAPON_DEFS.bat;
  const atHit = swingArcCue(d.hitTime, d.swingDur, d.hitTime);
  assert.strictEqual(atHit.visible, true);
  assert.ok(atHit.fade > 0.9 && atHit.t01 > 0.4, 'arc is swept at the hit frame');
  assert.strictEqual(swingArcCue(-1, d.swingDur, d.hitTime).visible, false);
  assert.strictEqual(swingArcCue(d.swingDur + 0.05, d.swingDur, d.hitTime).visible, false);
  assert.ok(weaponsSrc.includes("name = 'rsw-swing-arc'"), 'arc line exists in weapons.js');
  assert.ok(/swingArc:\s*\(\)\s*=>/.test(weaponsSrc), 'weapons exposes swingArc state');
  assert.ok(weaponsSrc.includes('updateSwingArc();'), 'arc updates each frame');
});

// 4. Wind-up exists before damage.
check('enemy wind-up holds 0.45 s before any damage', () => {
  assert.strictEqual(PHONE_FEEL.windupSec, 0.45);
  const hits = [];
  const drill = createDrillFight({ onPlayerHit: (kind, dmg) => hits.push({ kind, dmg }) });
  const u = drill.spawn('hallow', 0, 1.6);
  const ctx = { px: 0, py: 0, noiseAge: 99 };
  step(drill, 0.016, ctx); // picks the grab wind-up
  assert.strictEqual(u.windup, true, 'wind-up starts in reach');
  assert.ok(u.windupT > 0.4, 'wind-up timer holds near 0.45 s');
  const tell = windupTell('hallow', u.windupT, ENEMY_KINDS.hallow.windupSec);
  assert.ok(tell.holding && tell.color === '#B35C3E', 'wind-up has a colour tell');
  let t = 0;
  while (!hits.length && t < 2) { step(drill, 0.02, ctx); t += 0.02; }
  assert.strictEqual(hits.length, 1, 'grab lands once');
  assert.ok(t >= 0.4, 'first hit lands only after the hold (' + t.toFixed(2) + ' s)');
  step(drill, 0.05, ctx);
  assert.strictEqual(hits.length, 1, 'grab lands once, not every tick');
  assert.strictEqual(hits[0].kind, 'hallow');
  assert.ok(hits[0].dmg > 0);
  // a landed hit stops the wind-up
  const d2 = createDrillFight();
  const a = d2.spawn('hallow', 0, 1.4);
  step(d2, 0.016, ctx);
  assert.strictEqual(a.windup, true);
  d2.hurtAt({ x: 0, y: 0, facing: 0, range: 3, arc: 1.2, damage: 22, knockback: 4.2, maxTargets: 3 });
  assert.strictEqual(a.windup, false, 'hit interrupts the wind-up');
});

// 5. Dodge grants i-frames.
check('dodge grants i-frames', () => {
  const s = createCombatState();
  assert.strictEqual(tryDodge(s), true);
  assert.ok(s.iframeT > 0 && s.iframeT <= DODGE_IFRAMES + 1e-9, 'i-frames start with the dodge');
  const d = incomingDamage(s, 9);
  assert.strictEqual(d.damage, 0);
  assert.strictEqual(d.dodged, true);
  tickCombat(s, DODGE_IFRAMES + 0.02, {});
  assert.strictEqual(tryDodge(s), false, 'dodge has a cooldown');
  const s2 = createCombatState();
  assert.strictEqual(incomingDamage(s2, 9).damage, 9, 'no dodge: the hit lands');
  // the phone control is wired to the same dodge
  assert.ok(touchSrc.includes("rsw.playerDodge()"), 'Dodge orb taps playerDodge');
  assert.ok(gameSrc.includes('if (state.mode !== \'play\' || buildMode || playerDownT > 0) return false;'), 'dodge is blocked while down');
});

// 6. Knockback, stagger, down.
check('hit pushes back; heavy hit staggers; downed target falls', () => {
  const drill = createDrillFight();
  const u = drill.spawn('hallow', 0, 1.6);
  const r = drill.hurtAt({ x: 0, y: 0, facing: 0, range: 3, arc: 1.2, damage: 22, knockback: 6.0, maxTargets: 3 });
  assert.strictEqual(r.hits, 1);
  assert.ok(u.kvy > 0, 'knockback pushes the target away from the player');
  assert.ok(u.staggerT > 0, 'a heavy hit staggers');
  const y0 = u.y;
  step(drill, 0.05, { px: 0, py: 0, noiseAge: 99 });
  assert.ok(u.y > y0 + 0.05, 'the target moves back');
  // light hit: pushes, no stagger
  const d2 = createDrillFight();
  const l = d2.spawn('raider', 0, 2.0);
  d2.hurtAt({ x: 0, y: 0, facing: 0, range: 3, arc: 1.2, damage: 16, knockback: 2.0, maxTargets: 1 });
  assert.ok(l.kvx === 0 && l.kvy > 0, 'light hit still pushes');
  assert.strictEqual(l.staggerT, 0, 'light hit does not stagger');
  // down: third hit on a Hallow falls
  const d3 = createDrillFight();
  const h = d3.spawn('hallow', 0, 1.6);
  for (let i = 0; i < 2; i++) d3.hurtAt({ x: 0, y: 0, facing: 0, range: 3, arc: 1.2, knockback: 4.2, maxTargets: 1 });
  assert.strictEqual(h.down, false, 'two hits do not down a Hallow');
  const k = d3.hurtAt({ x: 0, y: 0, facing: 0, range: 3, arc: 1.2, knockback: 4.2, maxTargets: 1 });
  assert.strictEqual(k.kills, 1);
  assert.strictEqual(h.down, true, 'third hit downs it');
  step(d3, 0.05, { px: 0, py: 0, noiseAge: 99 }, 6);
  assert.ok(h.fall >= 0.99, 'a downed target falls');
  assert.strictEqual(h.alive, true, 'it stays down for the stay beat');
  step(d3, 0.05, { px: 0, py: 0, noiseAge: 99 }, 20);
  assert.strictEqual(h.alive, false, 'then it is removed');
  assert.ok(hitWeight({ knockback: 6, impact: 1.1, hpAfter: 1 }).heavy === true);
  assert.ok(hitWeight({ knockback: 2, impact: 0.8, hpAfter: 1 }).heavy === false);
});

// 7. F3 rule: the hunter reacts after each hit; the third hit breaks him.
check('hunter three-hit rule unchanged', () => {
  assert.strictEqual(HUNTER_BEAT_HITS, 3);
  let r = applyNpcDialogue({ ...defaultStoryState(), early: 'town' }, 'hunter', 'power', { day: 4 });
  assert.strictEqual(r.state.early, 'silent');
  r = applyNpcDialogue(r.state, 'hunter-beat', 'beat', { day: 4 });
  assert.strictEqual(r.state.early, 'silent'); assert.strictEqual(r.event, null);
  r = applyNpcDialogue(r.state, 'hunter-beat', 'beat', { day: 4 });
  assert.strictEqual(r.state.early, 'silent'); assert.strictEqual(r.event, null);
  r = applyNpcDialogue(r.state, 'hunter-beat', 'beat', { day: 4 });
  assert.strictEqual(r.state.early, 'week', 'third hit breaks him');
  assert.strictEqual(r.state.hunterHits, HUNTER_BEAT_HITS);
  assert.ok(gameSrc.includes('function tryHunterMelee()'), 'hunter melee path untouched');
});

// 8. Three enemy kinds with distinct silhouette, model and sound.
check('three enemy kinds: silhouette, model exists, own sound', () => {
  assert.deepStrictEqual([...ENEMY_KIND_IDS].sort(), ['hallow', 'raider', 'shepherd']);
  const cues = new Set(ENEMY_KIND_IDS.map((k) => kindCue(k, 'windup') || kindCue(k, 'act')));
  assert.strictEqual(cues.size, 3, 'each kind has its own cue');
  assert.strictEqual(kindCue('hallow', 'windup'), 'hollow-aggro');
  assert.strictEqual(kindCue('raider', 'act'), 'shot-pistol');
  assert.strictEqual(kindCue('shepherd', 'act'), 'shot-rifle');
  const sil = new Set(ENEMY_KIND_IDS.map((k) => ENEMY_KINDS[k].silhouette));
  assert.strictEqual(sil.size, 3, 'distinct silhouettes');
  for (const k of ENEMY_KIND_IDS) {
    const id = ENEMY_KINDS[k].modelId;
    assert.ok(existsSync(join(ROOT, 'models', id, id + '.glb')), k + ' model exists in the repo: models/' + id + '/' + id + '.glb');
    assert.ok(ENEMY_KINDS[k].fallbackModel, k + ' names its fallback');
  }
  assert.ok(ENEMY_KINDS.hallow.stopsAtNoise && ENEMY_KINDS.hallow.grabs);
  assert.strictEqual(ENEMY_KINDS.raider.gun, 'pistol');
  assert.strictEqual(ENEMY_KINDS.shepherd.gun, 'rifle');
});

// 9. Kind behaviour: Hallow stops at noise, raider keeps distance, Shepherd fires in range.
check('hallow stops at noise; raider keeps distance; shepherd fires', () => {
  // Hallow stops at noise
  const d = createDrillFight();
  const h = d.spawn('hallow', 0, 5);
  step(d, 0.05, { px: 0, py: 0, noiseAge: 0.1 }, 6);
  assert.ok(Math.abs(h.y - 5) < 0.01, 'Hallow does not move while noise is fresh');
  step(d, 0.05, { px: 0, py: 0, noiseAge: 5 }, 4);
  assert.ok(h.y < 4.9, 'Hallow moves again when the noise is old');
  // Raider keeps its distance
  const r1 = createDrillFight();
  const ra = r1.spawn('raider', 0, 2.5);
  step(r1, 0.05, { px: 0, py: 0, noiseAge: 99 }, 4);
  assert.ok(ra.y > 2.7, 'raider backs off when the player is too close');
  const r2 = createDrillFight();
  const rb = r2.spawn('raider', 0, 16);
  step(r2, 0.05, { px: 0, py: 0, noiseAge: 99 }, 4);
  assert.ok(rb.y < 15.8, 'raider closes in when the player is too far');
  // Raider and Shepherd fire after a wind-up
  const shots = [];
  const f = createDrillFight({ onPlayerHit: (kind, dmg, x, y, how) => shots.push({ kind, dmg, how }) });
  const sh = f.spawn('shepherd', 0, 8);
  let t = 0;
  while (!shots.length && t < 2) { step(f, 0.02, { px: 0, py: 0, noiseAge: 99 }); t += 0.02; }
  assert.strictEqual(shots.length, 1, 'shepherd fires');
  assert.strictEqual(shots[0].kind, 'shepherd');
  assert.strictEqual(shots[0].how, 'shot');
  assert.ok(t >= 0.4, 'shepherd shot comes after the wind-up (' + t.toFixed(2) + ' s)');
  void sh;
  // Shepherd patrols in place when the player is out of range
  const p = createDrillFight();
  const s2 = p.spawn('shepherd', 0, 0);
  step(p, 0.05, { px: 60, py: 60, noiseAge: 99 }, 10);
  const moved = Math.hypot(s2.x - 0, s2.y - 0);
  assert.ok(moved > 0.05, 'shepherd walks its patrol loop');
});

// 10. Soft aim lock: nearest target inside a 25 degree cone within 14 m.
check('soft aim lock: 25 degree cone, 14 m, nearest first', () => {
  assert.strictEqual(PHONE_FEEL.aimLockConeDeg, 25);
  assert.strictEqual(PHONE_FEEL.aimLockRangeM, 14);
  const inside = aimLock(0, 0, 0, [{ x: 1, y: 8, hp: 3 }]);
  assert.ok(inside && inside.dist === Math.hypot(1, 8), 'target 7 degrees off axis is locked');
  assert.ok(inside.angleDeg <= 12.5);
  const outside = aimLock(0, 0, 0, [{ x: 4, y: 8, hp: 3 }]);
  assert.strictEqual(outside, null, 'target ~27 degrees off axis is not locked');
  const far = aimLock(0, 0, 0, [{ x: 0, y: 14.5, hp: 3 }]);
  assert.strictEqual(far, null, 'target past 14 m is not locked');
  const near = aimLock(0, 0, 0, [{ x: 0, y: 9, hp: 3 }, { x: 0, y: 5, hp: 3 }]);
  assert.strictEqual(near.dist, 5, 'nearest target wins');
  const dead = aimLock(0, 0, 0, [{ x: 0, y: 5, hp: 0 }, { x: 0, y: 7, hp: 2 }]);
  assert.strictEqual(dead.dist, 7, 'downed target is skipped');
  const behind = aimLock(0, 0, 0, [{ x: 0, y: -5, hp: 3 }]);
  assert.strictEqual(behind, null, 'target behind is not locked');
  // soft turn eases toward the target
  const turned = aimTurn(0, 0.3, 0.05);
  assert.ok(turned > 0 && turned < 0.3, 'aim turn is soft, not a snap');
  assert.ok(Math.abs(aimTurn(0, 0.05, 0.05) - 0.05) < 1e-9, 'small error snaps in');
  // game wiring
  assert.ok(gameSrc.includes('aimLock(player.h, player.x, player.y, targets)'), 'game calls the aim lock for a held gun');
  assert.ok(gameSrc.includes('hud.setReticle({ x: sx, y: sy, locked: !!f4Lock })'), 'reticle follows the lock');
  assert.ok(hudSrc.includes("reticleEl.id = 'rsw-reticle'"), 'reticle element exists');
});

// 11. Red edge flash from the hit direction.
check('edge flash comes from the hit direction', () => {
  const front = edgeFlash(0, 2, 0, 0, 0);
  assert.strictEqual(front.side, 'front');
  assert.strictEqual(front.deg, 180, 'front hit = red at the top edge');
  assert.strictEqual(edgeFlash(2, 0, 0, 0, 0).side, 'right');
  assert.strictEqual(edgeFlash(2, 0, 0, 0, 0).deg, 270, 'right hit = red at the right edge');
  assert.strictEqual(edgeFlash(-2, 0, 0, 0, 0).side, 'left');
  assert.strictEqual(edgeFlash(-2, 0, 0, 0, 0).deg, 90, 'left hit = red at the left edge');
  assert.strictEqual(edgeFlash(0, -2, 0, 0, 0).side, 'back');
  assert.strictEqual(edgeFlash(0, -2, 0, 0, 0).deg, 0, 'back hit = red at the bottom edge');
  assert.ok(Math.abs(hitBearing(0, 2, 0, 0, 0)) < 1e-9);
  // the ring around the facing turns with the player
  const turned = edgeFlash(Math.sin(1) * 2, Math.cos(1) * 2, 0, 0, 1);
  assert.strictEqual(turned.side, 'front', 'a hit from straight ahead stays at the top after turning');
  assert.ok(hudSrc.includes('linear-gradient('), 'HUD paints the edge gradient');
  assert.ok(gameSrc.includes('function hurtPlayer(') && gameSrc.includes('hitEdgeFlash(sx, sy)'), 'every hit on Eli goes through hurtPlayer');
});

// 12. Two-second down state before the death card.
check('two-second down state before the death card', () => {
  assert.strictEqual(PHONE_FEEL.downSec, 2.0);
  assert.strictEqual(downState(2).text, 'DOWN 2.0');
  assert.strictEqual(downState(0.5).text, 'DOWN 0.5');
  assert.ok(hudSrc.includes("downEl.id = 'rsw-down'"), 'down readout element exists');
  assert.ok(gameSrc.includes('playerDownT = PHONE_FEEL.downSec;'), 'death starts the down timer');
  assert.ok(gameSrc.includes('playerDownT = Math.max(0, playerDownT - rawDt);'), 'down timer runs on real time');
  assert.ok(gameSrc.includes('if (playerDownT <= 0) finishRun(\'death\');'), 'death card opens after the down state');
  assert.ok(gameSrc.includes('const downHold = playerDownT > 0;'), 'the sim holds during the down state');
  assert.ok(!gameSrc.includes('if(state.health<=0) finishRun(\'death\');'), 'no sudden death in the defend fight');
  const hits = gameSrc.match(/finishRun\('death'\)/g) || [];
  assert.ok(hits.length <= 4, 'death stays on the down path and the needs path (' + hits.length + ' call sites)');
});

// 13. Reload reachable on touch (and gun numbers untouched).
check('reload reachable on touch', () => {
  // survival-mode CSS must not hide the reload orb any more
  const touchRule = (touchSrc.match(/body\.rsw-touch\.survival-mode #rsw-reload \{[^}]*\}/) || [''])[0];
  assert.ok(touchRule && !/display:\s*none/.test(touchRule), 'touch_hud survival-mode reload rule does not hide it');
  const htmlRule = (htmlSrc.match(/body\.rsw-touch\.survival-mode #rsw-reload\{[^}]*\}/) || [''])[0];
  assert.ok(htmlRule && !/display:\s*none/.test(htmlRule), 'index.html survival-mode reload rule does not hide it');
  assert.ok(/#rsw-reload\{[^}]*width:44px/.test(htmlRule), 'reload orb keeps a 44 px target');
  assert.ok(touchSrc.includes('<button id="rsw-reload"'), 'reload button exists in the touch rig');
  assert.ok(touchSrc.includes('tapOrb(reloadBtn, () => {') && touchSrc.includes('rsw.playerReload()'), 'reload tap calls playerReload');
  assert.ok(touchSrc.includes("reloadBtn.style.display = gun ? 'flex' : 'none'"), 'reload orb shows only with a gun out');
  assert.ok(gameSrc.includes("if (am && am.cur <= 0 && typeof weapons.reload === 'function' && weapons.reload()) return true;"),
    'a fire tap on an empty gun reloads on touch');
  assert.ok(weaponsSrc.includes('isReloading: () => reloadT > 0'), 'weapons exposes the reloading state');
  const ui = reloadButton({ gunOut: true, ammo: 3, cap: 8, reloadT: 0, reloadDur: 1.25 });
  assert.ok(ui.visible && ui.ready && ui.label === 'Reload');
  assert.strictEqual(reloadButton({ gunOut: false, ammo: 3, cap: 8 }).visible, false);
  assert.strictEqual(reloadButton({ gunOut: true, ammo: 3, cap: 8, reloadT: 0.5, reloadDur: 1.25 }).reloading, true);
  // gun numbers still untouched after the touch work
  assert.strictEqual(WEAPON_DEFS.pistol.ammo, 8);
  assert.strictEqual(WEAPON_DEFS.pistol.reloadDur, 1.25);
  assert.strictEqual(WEAPON_DEFS.pistol.damage, 32);
});

// 14. One reward path unchanged (F2/F3).
check('one reward path unchanged', () => {
  const callSites = (gameSrc.match(/completeMission\(/g) || []).length;
  assert.strictEqual(callSites, 1, 'exactly one completeMission call in game.js');
  assert.ok(gameSrc.includes('function missionHudNow()'), 'one plate writer (missionHudNow wraps missionHud)');
  assert.ok(!gameSrc.includes('grantMissionReward('), 'no second reward path');
  const twoArg = gameSrc.match(/hud\.setObjective\([^)]*,[^)]*\)/g) || [];
  assert.deepStrictEqual(twoArg, ['hud.setObjective(objText, objSub)'], 'one two-line plate write');
  assert.ok(!gameSrc.includes('rewardLog.push'), 'no second reward writer');
  assert.ok(!/rsw\.f4[\s\S]{0,400}rewardLog/.test(gameSrc), 'the F4 drill never writes rewards');
  assert.ok(!/rewardLog/.test(read('web/combat_f4.js')), 'combat_f4.js never touches rewards');
});

// 15. Palette: no pure black or white added in the F4 HUD rules.
check('F4 HUD rules add no pure black or pure white', () => {
  const s = hudSrc.slice(hudSrc.indexOf('/* F4a: a health number'), hudSrc.indexOf('/* F3 (E7): hollow counter'));
  assert.ok(s.length > 100, 'F4a HUD block found');
  assert.ok(!/#(?:000|000000|fff|ffffff)\b/i.test(s), 'no pure black or pure white');
  assert.ok(!/\bblack\b|\bwhite\b/i.test(s), 'no named pure black or white');
  assert.ok(s.includes('#B35C3E') && s.includes('#EDE3CC'), 'uses the muted rust and cream palette');
});

console.log(`f4 PASS (${passed} checks)`);
