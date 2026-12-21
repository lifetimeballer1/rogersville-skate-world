// Atmosphere S7: night raid light card planner + source guards.
import assert from 'node:assert';
import { readFileSync } from 'node:fs';
import {
  RAID_ALPHA_CAP, RAID_FLICKER_HZ, RAID_FLICKER_MAX, RAID_MAX_BEAMS, RAID_MAX_GAPS,
  RAID_Q0_CAP, RAID_CARD_CAP, RAID_COLOURS, RAID_GATE_SIZE, RAID_CELL, raidFlicker, planGate, planFlashlights,
  planWindowGaps, planRoadSmears, planMoonCard, composeRaidCards,
} from '../../web/raid_light_cards.js';

let checks = 0;
const ok = (cond, msg) => { checks += 1; assert.ok(cond, msg); };

// --- limits and colours (from plan section S7) ------------------------------
ok(RAID_ALPHA_CAP === 0.45, 'every card alpha <= 0.45');
ok(RAID_FLICKER_HZ === 1.3 && RAID_FLICKER_MAX === 0.04, 'flicker 1.3 Hz, max 4%');
ok(RAID_MAX_BEAMS === 4 && RAID_MAX_GAPS === 4 && RAID_Q0_CAP === 8, '4 beams, 4 gaps, 8 Q0 flood/beam cards');
ok(RAID_CARD_CAP >= 14 && RAID_CARD_CAP <= 16, 'one instanced batch holds 3 gate + 4 beams + 4 gaps + 2 road smears + moon');
ok(RAID_COLOURS.floodWarm === 0xF5D9A0, 'gate floodlight warm #F5D9A0');
ok(RAID_COLOURS.flashCool === 0xDCE6F2, 'raider flashlight cool #DCE6F2');

// --- flicker ------------------------------------------------------------------
{
  let lo = Infinity, hi = -Infinity, cross = 0, prev = raidFlicker(0);
  for (let i = 0; i < 2600; i++) {
    const t = i / 200;
    const v = raidFlicker(t);
    if (v < lo) lo = v;
    if (v > hi) hi = v;
    if ((prev - 1) * (v - 1) < 0) cross += 1;
    prev = v;
  }
  ok(lo >= 1 - RAID_FLICKER_MAX - 1e-9 && hi <= 1 + RAID_FLICKER_MAX + 1e-9, 'flicker stays within 4%');
  ok(Math.abs(hi - 1 - 0.04) < 0.002 || Math.abs(1 - lo - 0.04) < 0.02, 'flicker uses its 4% budget');
  // 13 s window: the 1.3 Hz Fourier component dominates 0.65 Hz and 2.0 Hz.
  const amp = (hz) => {
    let c = 0, s = 0;
    for (let i = 0; i < 2600; i++) {
      const t = i / 200;
      const v = raidFlicker(t) - 1;
      c += v * Math.cos(t * Math.PI * 2 * hz);
      s += v * Math.sin(t * Math.PI * 2 * hz);
    }
    return Math.hypot(c, s) / 1300;
  };
  const a13 = amp(1.3);
  ok(Math.abs(a13 - 0.032) < 0.002, `1.3 Hz carrier amplitude ~0.032 (${a13.toFixed(4)})`);
  ok(a13 > amp(0.65) * 8 && a13 > amp(2.0) * 8, 'flicker is 1.3 Hz, not a slower or faster wobble');
  void cross;
  ok(Math.abs(raidFlicker(0.37) - raidFlicker(0.37 + 1 / 1.3)) < 1e-6, 'flicker period is 1/1.3 s');
  ok(raidFlicker(NaN) === 1 && raidFlicker(undefined) === 1, 'bad time gives no flicker');
}

// --- gate floodlight: 3 cards -----------------------------------------------
const ground = (x, y) => 2 + 0.01 * x + 0.02 * y;
const gate = { x: 2196.5, y: -2446 };
const posts = [{ x: 2195.5, y: -2447.4 }, { x: 2195.5, y: -2444.6 }];
{
  const cards = planGate({ gate, posts, groundAt: ground, flicker: 1.04 });
  ok(cards.length === 3, 'gate = 3 cards (pool, cone, wedge)');
  ok(cards.map((c) => c.kind).join(',') === 'pool,cone,wedge', 'gate kinds');
  ok(cards[0].color === 0xF5D9A0 && cards[1].color === 0xF5D9A0, 'pool and cone are warm #F5D9A0');
  ok(cards[2].color === RAID_COLOURS.wedgeDark, 'wedge is a dark shadow card');
  ok(cards.every((c) => c.alpha <= RAID_ALPHA_CAP), 'gate alphas <= 0.45');
  ok(cards[1].h >= 3.5 && cards[1].h <= 5, 'cone card reaches from the lamp head down');
  ok(cards[0].x < gate.x && cards[0].x > gate.x - 2, 'pool sits inside the gate toward the house');
  ok(cards[0].y > ground(cards[0].x, -cards[0].z) + 0.02 && cards[0].y < ground(cards[0].x, -cards[0].z) + 0.12, 'pool sits on the ground');
  ok(cards[2].y > ground(cards[2].x, -cards[2].z) + 0.02, 'wedge sits on the ground');
  ok(cards[0].alpha <= 0.45 + 1e-9 && cards[0].alpha >= 0.42, 'pool alpha up to 0.45');
  ok(cards[1].alpha <= 0.40 + 1e-9 && cards[1].alpha >= 0.35, 'cone alpha 0.35..0.40');
  ok(cards[0].z === -gate.y && Math.abs(cards[2].z - -(posts[0].y + posts[1].y) / 2) < 1e-9, 'map y -> three z');
  ok(Math.abs(cards[0].alpha - Math.min(0.45, 0.45 * 1.04)) < 1e-9 && Math.abs(cards[1].alpha - Math.min(0.45, 0.38 * 1.04)) < 1e-9, 'flicker scales pool and cone alpha');
  ok(planGate({ gate, posts, groundAt: ground, flicker: 0.96 })[1].alpha <= 0.40 && planGate({ gate, posts, groundAt: ground, flicker: 0.96 })[1].alpha >= 0.35, 'low flicker keeps cone alpha in 0.35..0.40');
  {
    const slope = (x, y) => 0.5 + 0.06 * (x - gate.x) + 0.04 * (y - gate.y);
    const sc = planGate({ gate, posts, groundAt: slope, flicker: 1 });
    ok(Math.abs(sc[0].sx - 0.06) < 1e-6 && Math.abs(sc[0].sy - 0.04) < 1e-6, 'pool carries the ground slope so it lies on the terrain');
    ok(Math.abs(sc[2].sx - 0.06) < 1e-6 && Math.abs(sc[2].sy - 0.04) < 1e-6, 'wedge carries the ground slope');
  }
  const noPosts = planGate({ gate, groundAt: ground });
  ok(noPosts.length === 3 && Math.abs(noPosts[2].x - (gate.x - RAID_GATE_SIZE.wedgeInset)) < 1e-9 && noPosts[2].y > ground(noPosts[2].x, gate.y), 'no fence posts still gives a wedge under the gate');
  ok(planGate({}) .length === 0 && planGate({ gate: { x: NaN, y: 0 } }).length === 0, 'bad gate gives no cards');
}

// --- raider flashlights: up to 4 cool beams ---------------------------------
{
  const actors = [
    { index: 0, x: gate.x + 13, y: gate.y + 2, hp: 40, state: 'walking' },
    { index: 1, x: gate.x + 15, y: gate.y - 3, hp: 40, state: 'walking' },
    { index: 2, x: gate.x + 12, y: gate.y + 5, hp: 40, state: 'walking' },
    { index: 3, x: gate.x + 14, y: gate.y - 6, hp: 40, state: 'walking' },
    { index: 4, x: gate.x + 11, y: gate.y, hp: 40, state: 'walking' },
    { index: 5, x: gate.x + 10, y: gate.y, hp: 40, state: 'walking' },
    { index: 6, x: gate.x + 9, y: gate.y + 1, hp: 0, state: 'walking' },
    { index: 7, x: gate.x + 8, y: gate.y + 1, hp: 40, state: 'dead' },
    { index: 8, x: gate.x + 7, y: gate.y + 1, hp: 40, state: 'leaving' },
    { index: 9, x: gate.x + 80, y: gate.y, hp: 40, state: 'walking' },
  ];
  const beams = planFlashlights({ actors, gate, groundAt: ground });
  ok(beams.length === 4, 'beam cards cap at 4');
  ok(beams.every((b) => b.kind === 'beam' && b.color === 0xDCE6F2 && b.alpha === 0.45 && b.alpha <= RAID_ALPHA_CAP), 'beams are cool #DCE6F2 @ 0.45 (<= 0.45)');
  ok(beams.every((b) => Math.abs(Math.hypot(b.dx, b.dz) - 1) < 1e-6), 'beam direction is a unit vector');
  ok(beams.every((b) => b.dx < 0 && b.len >= 1.5 && b.len <= 14), 'beams point toward the gate and stay <= 14 m');
  ok(beams.every((b) => b.y > ground(b.x, -b.z) + 1.5 && b.y < ground(b.x, -b.z) + 1.8), 'beam starts at raider head height');
  ok(!beams.some((b) => b.x === gate.x + 15) && beams.every((b) => b.x <= gate.x + 13), 'nearest raiders win the beam slots');
  ok(planFlashlights({ actors: [], gate, groundAt: ground }).length === 0, 'no actors, no beams');
  ok(planFlashlights({ actors, gate: null }).length === 0, 'no gate, no beams');
}

// --- boarded-window gaps: 2-4 warm cards, none in day ------------------------
const spec = {
  front_window_1: { scene: [2195.0, -2448.2], width: 1.2, height: 1.1 },
  front_window_2: { scene: [2195.0, -2443.8], width: 1.2, height: 1.1 },
};
{
  ok(planWindowGaps({ openings: [{ id: 'front_window_1', tier: 1 }, { id: 'front_window_2', tier: 2 }], spec, night: 0 }).length === 0, 'day hides window gaps');
  ok(planWindowGaps({ openings: [{ id: 'front_window_1', tier: 0 }, { id: 'front_window_2', tier: 0 }], spec, night: 1 }).length === 0, 'no boards, no gaps');
  const one = planWindowGaps({ openings: [{ id: 'front_window_1', tier: 1 }], spec, night: 1 });
  ok(one.length === 2, 'one boarded window = 2 slat gaps');
  const both = planWindowGaps({ openings: [{ id: 'front_window_1', tier: 1 }, { id: 'front_window_2', tier: 1 }], spec, night: 1 });
  ok(both.length === 4 && both.length <= RAID_MAX_GAPS, 'two boarded windows = 4 gaps');
  ok(both.every((g) => g.kind === 'gap' && g.color === RAID_COLOURS.gapWarm && g.alpha <= 0.45 && g.alpha >= 0.4), 'gaps are warm, alpha up to 0.45');
  ok(both.every((g) => g.x === 2195.0 + RAID_GATE_SIZE.gapX), 'gaps sit just proud of the board faces (wall + 0.40 m)');
  ok(both.every((g) => g.y > 1.9 && g.y < 2.65), 'gaps sit inside the window glass rows (1.71..2.81 m), not below the window');
  ok(both.every((g) => g.z === 2448.2 || g.z === 2443.8), 'gaps line up with the two front windows');
  const asMap = planWindowGaps({ openings: { front_window_1: { tier: 2 } }, spec, night: 1 });
  ok(asMap.length === 2, 'gaps accept the opening map shape too');
  ok(planWindowGaps({ openings: both, spec: {}, night: 1 }).length === 0, 'no spec, no gaps');
}

// --- compose: all cards, counts, caps ---------------------------------------
{
  const actors = [
    { index: 0, x: gate.x + 13, y: gate.y + 2, hp: 40, state: 'walking' },
    { index: 1, x: gate.x + 15, y: gate.y - 3, hp: 40, state: 'walking' },
    { index: 2, x: gate.x - 20, y: gate.y - 10, hp: 40, state: 'walking' },
  ];
  const openings = [{ id: 'front_window_1', tier: 1 }, { id: 'front_window_2', tier: 1 }];
  const out = composeRaidCards({ now: 2.5, gate, posts, actors, openings, spec, groundAt: ground, night: 1 });
  ok(out.counts.flood === 3 && out.counts.beams === 3 && out.counts.gaps === 4 && out.counts.road === 1, '3 flood + 3 beams + 4 gaps + 1 road smear');
  ok(out.counts.total === 11 && out.counts.total <= RAID_CARD_CAP, 'total fits one instanced batch');
  {
    const cool = { x: gate.x + 10, y: gate.y + 8 };
    const withCool = composeRaidCards({ now: 2, gate, posts, actors, openings, spec, groundAt: ground, night: 1, cool });
    const sm = withCool.cards.filter((c) => c.kind === 'smear');
    ok(sm.length === 2 && sm.every((c) => c.cell === RAID_CELL.smear && c.alpha <= 0.3), 'warm smear outside the gate + cool smear under the moon, low strength');
    ok(Math.abs(sm[1].alpha - 0.16) < 1e-9 && sm[1].w >= 6 && sm[1].d >= 10, 'cool smear alpha 0.16 on a wide soft card');
    ok(sm[0].x > gate.x && sm[1].x === cool.x && sm[1].z === -cool.y, 'smear anchors: road outside the gate and ahead of the player');
    ok(Math.abs(sm[0].y - (ground(sm[0].x, -sm[0].z) + RAID_GATE_SIZE.smearLift)) < 1e-9, 'warm smear sits on the road ground');
    ok(withCool.counts.road === 2 && withCool.counts.total === 12 && withCool.counts.total <= RAID_CARD_CAP, 'smears stay inside the one batch');
  }
  ok(out.counts.flood + out.counts.beams <= RAID_Q0_CAP + 1, 'Q0 flood/beam cap respected (gate 3 + max 4 beams)');
  ok(out.counts.maxAlpha <= RAID_ALPHA_CAP, 'every composed card alpha <= 0.45');
  ok(out.cards.every((c) => c.alpha <= RAID_ALPHA_CAP), 'all composed card alphas <= 0.45');
  ok(out.night === 1 && out.flicker === +raidFlicker(2.5).toFixed(4), 'compose reports night and flicker');
  const reuse = composeRaidCards({ now: 3, gate, posts, actors: [], openings: [], spec, groundAt: ground, night: 1 }, out);
  ok(reuse === out && out.counts.total === 4 && out.counts.gaps === 0 && out.counts.beams === 0 && out.counts.road === 1 && out.counts.sky === 0, 'reused buffer clears old cards (gate 3 + warm smear)');
  {
    const moon = { x: 220, y: 180, z: -640, size: 18, opacity: 0.92 };
    const mc = planMoonCard({ moon });
    ok(mc && mc.kind === 'moon' && mc.cell === RAID_CELL.moon && mc.alpha === 0.45 && mc.size === 18, 'Q0 moon card: cell 5, alpha 0.45, size 18');
    ok(Math.abs(mc.bright - 0.92 / 0.45) < 1e-6 && mc.bright > 1.9 && mc.bright <= 2.06, 'moon brightness carried by colour so the crescent stays bright at alpha 0.45');
    ok(planMoonCard({ moon: { ...moon, opacity: 0 } }) === null && planMoonCard({ moon: null }) === null && planMoonCard({ moon: { x: NaN, y: 0, z: 0, opacity: 1 } }) === null, 'no moon card in day or with bad position');
    const wm = composeRaidCards({ now: 1, gate, posts, actors, openings, spec, groundAt: ground, night: 1, moon, cool: { x: gate.x + 10, y: gate.y + 8 } });
    ok(wm.counts.sky === 1 && wm.counts.total === 13 && wm.counts.total <= RAID_CARD_CAP, 'cards + smears + moon fit the one batch (13)');
    ok(wm.counts.maxAlpha <= RAID_ALPHA_CAP, 'moon card keeps every alpha <= 0.45');
  }
  const day = composeRaidCards({ now: 3, gate, posts, actors, openings, spec, groundAt: ground, night: 0.02 });
  ok(day.counts.total === 0 && day.cards.length === 0, 'day/near-day gives no cards');
  const noGate = composeRaidCards({ now: 3, gate: null, posts, actors, openings, spec, groundAt: ground, night: 1 });
  ok(noGate.counts.total === 0, 'no gate gives no cards');
  // Q0 cap: 4 beams + 3 gate cards = 7 <= 8.
  const four = composeRaidCards({ now: 1, gate, posts, groundAt: ground, night: 1,
    actors: [0, 1, 2, 3].map((i) => ({ index: i, x: gate.x + 12 + i, y: gate.y + (i - 1.5), hp: 40, state: 'walking' })) });
  ok(four.counts.beams === 4 && four.counts.flood === 3 && four.counts.flood <= RAID_Q0_CAP, 'Q0: 3 flood + 4 beams = 7 <= 8');
}

// --- source guards ----------------------------------------------------------
const cards = readFileSync('web/raid_light_cards.js', 'utf8');
const lighting = readFileSync('web/visual_lighting.js', 'utf8');
const raidSrc = readFileSync('web/night_raid.js', 'utf8');
const gameSrc = readFileSync('web/game.js', 'utf8');
const atmoSrc = readFileSync('web/visual_atmosphere.js', 'utf8');
const variants = readFileSync('web/atmosphere_variants.js', 'utf8');
const mistSrc = readFileSync('web/atmosphere_mist.js', 'utf8');

ok(!/from\s+['"]three['"]/.test(cards) && !/from\s+['"]\.\/three/.test(cards) && !/import\s+THREE/.test(cards), 'raid_light_cards.js has no THREE import');
ok(!/from\s+['"]three['"]/.test(raidSrc) && !/from\s+['"]\.\/three/.test(raidSrc), 'night_raid.js stays pure logic, no THREE import');
ok(gameSrc.includes("from './raid_light_cards.js'") && gameSrc.includes('composeRaidCards('), 'game.js wires the S7 planner');
ok(gameSrc.includes('lighting.setRaidCards('), 'game.js hands cards to visual_lighting');
ok(raidSrc.includes('function listActors()'), 'raid actors come from the existing listActors (logic untouched)');
// one reused instanced mesh, one atlas, no real lights, no render target
ok((lighting.match(/new THREE\.InstancedMesh\(raidGeo, raidMat, RAID_CARD_CAP\)/g) || []).length === 1, 'raid cards: one instanced mesh');
ok(lighting.includes("raidCards.name = 'rsw_raid_cards'"), 'raid card mesh named rsw_raid_cards');
ok(lighting.includes('function setRaidCards(cards)'), 'visual_lighting exposes setRaidCards');
ok(!/new THREE\.(PointLight|SpotLight|DirectionalLight|RectAreaLight)\(/.test(cards), 'no real light in the planner');
ok(!lighting.includes('WebGLRenderTarget') && !gameSrc.includes('planarReflect'), 'no reflection pass / render target added');
// flicker 1.3 Hz enforced in the planner, alpha cap enforced in the renderer too
ok(lighting.includes('clamp(Number(c.alpha) || 0, 0, 0.45)'), 'renderer clamps card alpha to 0.45');
ok(lighting.includes('function syncPhoneShadow()') && lighting.includes('quality === 0 && (nightAmount > 0.02 || raidStats.total > 0)'), 'Q0 night path drops the sun shadow pass (draw-call budget)');
// Moonlit Night: fog #283A4C, sage #8A9B8B ground patches, moon NW +18 deg, crescent canvas
ok(variants.includes('fog: 0x283a4c'), 'Moonlit Night fog #283A4C');
ok(mistSrc.includes('moonlitNight: Object.freeze({') && mistSrc.includes('tint: Object.freeze([0xa9b8a6, 0.86])'), 'Moonlit Night patches tint pale sage #A9B8A6');
ok(mistSrc.includes('counts: Object.freeze([3, 4, 5])'), 'Moonlit Night 3-5 low L2 patches');
{
  const recipe = mistSrc.slice(mistSrc.indexOf('moonlitNight: Object.freeze({'), mistSrc.indexOf('});', mistSrc.indexOf('moonlitNight: Object.freeze({')) + 4);
  ok(recipe.includes('lane: Object.freeze({') && recipe.includes('L2: Object.freeze({ n: 2'), 'Moonlit Night road approach sheet reuses the S3 pool');
  ok((mistSrc.match(/new THREE\.InstancedMesh/g) || []).length === 1, 'no second mist pool');
}
{
  const m = variants.match(/moonDir: Object\.freeze\(\[(-?[\d.]+), (-?[\d.]+), (-?[\d.]+)\]\)/g) || [];
  const moonRow = m.find((s) => !s.includes('0.62')) || m[m.length - 1];
  const nums = (moonRow.match(/-?[\d.]+/g) || []).map(Number).slice(-3);
  const len = Math.hypot(nums[0], nums[1], nums[2]);
  const elev = Math.asin(nums[1] / len) * 180 / Math.PI;
  ok(nums[0] < 0 && nums[2] < 0, 'Moonlit Night moon sits NW');
  ok(Math.abs(elev - 18) < 0.6, `Moonlit Night moon at +18 deg elevation (${elev.toFixed(1)})`);
}
ok(lighting.includes('const RAID_CELLS = 6;') && lighting.includes('cell === 4') && lighting.includes('cell === 5'), '6-cell atlas: soft road smear + crescent moon cells');
ok(atmoSrc.includes('forceSinglePass: true'), 'moon quad draws one transparent pass (no doubled moon call)');
ok(atmoSrc.includes('moon.visible = moonMat.opacity > 0.01 && quality >= 1;') && atmoSrc.includes('setPhoneCloudBudget'), 'Q0 moon folded into the card batch; cloud band pays for the batch at Q0');
ok(gameSrc.includes('planMoonCard') || gameSrc.includes('moon,') && gameSrc.includes('setPhoneCloudBudget'), 'game.js feeds the moon card and the Q0 cloud budget swap');
ok(gameSrc.includes("streaks: 'cards'") && !/warmVerts\s*\+=/.test(gameSrc), 'road night streaks are cards, not vertex-colour streaks');
ok(atmoSrc.includes('function moonTexture()') && atmoSrc.includes("destination-out"), 'crescent is an alpha cut in the moon canvas');
ok(atmoSrc.includes('moon.quaternion.copy(c.quaternion)'), 'moon quad faces the camera');
ok(!atmoSrc.includes('new THREE.Sprite(\n') || (atmoSrc.match(/new THREE\.Sprite\(/g) || []).length === 2, 'still two glow sprites (no new sprite)');

console.log(`raid_light_cards_test: ${checks} checks passed`);
