// F5 loot, haul and economy: place tier + noise ring + real-table find hint,
// haul panel (carried / at risk / banked flash), chit prices where spent,
// reload from the reserve, no gun in the loot table, first-hour costs,
// F1-F4 untouched and the muted palette.
//
// Run: node tests/js/f5_loot_economy_test.mjs   (prints "f5 PASS (N checks)")
import assert from 'node:assert/strict';
import { readFileSync, existsSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';
import * as THREE from '../../web/three.module.js';
import {
  NOISE_TIERS, PLACE_NAMES, HAUL_KEYS, PACK_CHITS, AMMO_LINE,
  placeTier, placeName, expectedLoot, findHint, placeTell,
  haulAtRisk, bundleCount, bankedFlash, priceText, packUpgradeCost, ammoRow,
} from '../../web/haul_f5.js';
import { PLACE_TYPES } from '../../web/ids.js';
import {
  LOOT_ITEM_ORDER, RAIDER_DROPS, WEAPON_DEFS, FIREARM_IDS, pickLootSpots, createWeaponSystem,
} from '../../web/weapons.js';
import { createLootDirector, DEFAULT_TABLES } from '../../web/loot_director.js';
import { sellPrice, CHIT_VALUE } from '../../web/economy.js';
import { TOLL_COST } from '../../web/mid_late_arcs.js';
import { PHONE_FEEL } from '../../web/combat_f4.js';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..', '..');
const read = (p) => readFileSync(join(ROOT, p), 'utf8');
const TABLES = JSON.parse(read('data/game/loot_tables.json'));
const PIECES = JSON.parse(read('data/game/base_pieces.json')).pieces;
const gameSrc = read('web/game.js');
const hudSrc = read('web/survival_hud.js');
const scavSrc = read('web/scavenge.js');
const fkSrc = read('web/field_kit.js');
const weaponsSrc = read('web/weapons.js');
const htmlSrc = read('index.html');

let passed = 0;
const check = (name, fn) => {
  try { fn(); passed++; console.log('  ok  ' + name); } catch (e) {
    console.error('FAIL  ' + name + '\n      ' + (e && e.message ? e.message : e));
    process.exit(1);
  }
};

// 1. The find hint is computed from the real tables and never promises more.
check('find hint comes from the real loot tables', () => {
  assert.deepEqual(TABLES, DEFAULT_TABLES, 'data/game/loot_tables.json matches the tables the game runs on');
  for (const kind of PLACE_TYPES) {
    const items = expectedLoot(kind, TABLES);
    const hint = findHint(kind, TABLES);
    assert.ok(items.length >= 3, kind + ' has expected items');
    assert.ok(hint.line.startsWith('You might find: '), kind + ' hint line');
    assert.equal(hint.top.length, 3, kind + ' top three');
    for (const it of items) {
      assert.ok(HAUL_KEYS.includes(it.resource), kind + ' hint resource is a carried resource: ' + it.resource);
      assert.ok(it.avg > 0, kind + ' positive expected amount');
      const odds = TABLES.odds[kind];
      let inBundle = false;
      for (const r of Object.keys(odds)) {
        if ((odds[r] || 0) > 0 && (TABLES.bundles[r] || []).some((b) => (b[it.resource] || 0) > 0)) inBundle = true;
      }
      assert.ok(inBundle, kind + ' hint resource ' + it.resource + ' is really in a bundle that kind can roll');
    }
    assert.ok(!hint.top.some((r) => FIREARM_IDS.includes(r) || r === 'ammo'), kind + ' hint never lists a gun or ammo');
  }
  assert.ok(expectedLoot('wreck', TABLES).some((x) => x.resource === 'fuel'), 'wreck hint includes the fuel bonus');
  assert.equal(placeName('house'), 'House');
  assert.equal(placeName('store'), 'Shop / store');
  assert.equal(placeName('shed'), 'Shed / garage');
});

// 2. Expected hint against the real director roll (3000 searches per kind).
check('hint ranking matches 3000 real rolls (container, wreck)', () => {
  for (const kind of ['container', 'wreck']) {
    const places = [{ id: 'k-' + kind, kind, x: 0, y: 0, risk: 1, noiseRadius: 12, respawn: 'dawn' }];
    const dir = createLootDirector({ seed: 0x1295, tables: TABLES, places, day: 1 });
    const sum = {};
    let n = 0;
    for (let d = 1; d <= 3000; d++) {
      const r = dir.search('k-' + kind, { day: d });
      assert.equal(r.ok, true, kind + ' search ' + d + ' ok');
      for (const [k, v] of Object.entries(r.found.bundle)) sum[k] = (sum[k] || 0) + v;
      n++;
      dir.onDawn(d + 1);
    }
    const mean = Object.entries(sum).map(([resource, total]) => ({ resource, avg: total / n })).sort((a, b) => b.avg - a.avg);
    const exp = expectedLoot(kind, TABLES);
    assert.ok(exp.slice(0, 3).some((x) => x.resource === mean[0].resource), kind + ' top rolled resource is in the hint top three');
    for (const it of exp.slice(0, 3)) {
      const rank = mean.findIndex((x) => x.resource === it.resource);
      assert.ok(rank >= 0 && rank < 4, kind + ' hinted ' + it.resource + ' ranks in the roll top four');
    }
    for (const it of exp) {
      const m = mean.find((x) => x.resource === it.resource);
      assert.ok(m && m.avg > 0, kind + ' hinted ' + it.resource + ' really drops');
      // base expectation vs. real roll with pity: within 30%
      assert.ok(Math.abs(m.avg - it.avg) <= Math.max(0.25, it.avg * 0.3), kind + ' ' + it.resource + ' expected ' + it.avg + ' vs roll ' + m.avg.toFixed(2));
    }
  }
});

// 3. Place tier + noise ring + prompt tell.
check('place tier: quiet / loud / very loud with radius and prompt', () => {
  const q = placeTier({ risk: 1, noiseRadius: 10 });
  const l = placeTier({ risk: 2, noiseRadius: 15 });
  const v = placeTier({ risk: 3, noiseRadius: 18 });
  assert.equal(q.tier, 'quiet'); assert.equal(l.tier, 'loud'); assert.equal(v.tier, 'veryLoud');
  assert.equal(q.label, 'QUIET'); assert.equal(l.label, 'LOUD'); assert.equal(v.label, 'VERY LOUD');
  assert.equal(q.radiusM, 10); assert.equal(l.radiusM, 15); assert.equal(v.radiusM, 18);
  assert.notEqual(q.hex, l.hex); assert.notEqual(l.hex, v.hex);
  assert.equal(placeTier({ risk: 9 }).tier, 'veryLoud', 'risk clamps to very loud');
  const tell = placeTell({ kind: 'store', risk: 3, noiseRadius: 18 }, TABLES);
  assert.ok(tell.prompt.startsWith('VERY LOUD 18 m · find '), tell.prompt);
  assert.ok(tell.prompt.includes('You might find: ') === false, 'prompt keeps the short form');
  for (const t of Object.values(NOISE_TIERS)) assert.ok(t.label && t.note, 'tier has a text label, not colour only');
});

// 4. Haul panel model: carried, at risk, banked flash.
check('haul panel: carried count, amount at risk, banked flash', () => {
  const h = haulAtRisk({ haul: { wood: 3, cloth: 2, food: 1, chits: 55 } });
  assert.equal(h.carried, 6);
  assert.equal(h.atRisk, 6);
  assert.equal(h.line, 'HAUL 6 · AT RISK 6');
  assert.equal(h.risk, true);
  assert.equal(h.value, 3 * 1 + 2 * 2 + 1 * 1, 'chits are not carried and add no risk value');
  const empty = haulAtRisk({ haul: { chits: 40 } });
  assert.equal(empty.carried, 0); assert.equal(empty.atRisk, 0); assert.equal(empty.risk, false);
  assert.equal(empty.line, 'HAUL 0 · AT RISK 0');
  assert.deepEqual(bankedFlash({ wood: 3, cloth: 2 }), { amount: 5, text: 'BANKED +5' });
  assert.equal(bankedFlash({}), null);
  assert.equal(bankedFlash({ chits: 9 }), null, 'chits are not carried');
  assert.equal(bundleCount({ wood: 2, junk: 4, chits: 7 }), 6);
});

// 5. Haul panel wired in the HUD + game.
check('haul panel is wired in the HUD and the game', () => {
  assert.ok(hudSrc.includes("haulRiskEl.id = 'sh-haul-risk'"), 'risk line element');
  assert.ok(hudSrc.includes("haulBankEl.id = 'sh-haul-bank'"), 'banked flash element');
  assert.ok(hudSrc.includes('api.setHaulRisk = function setHaulRisk'), 'api.setHaulRisk');
  assert.ok(hudSrc.includes('api.bankedFlash = function bankedFlash'), 'api.bankedFlash');
  assert.ok(hudSrc.includes("#rsw-survival-hud .sh-haul-risk"), 'risk CSS');
  assert.ok(hudSrc.includes("#rsw-survival-hud .sh-haul-bank.sh-on"), 'banked flash CSS');
  assert.ok(gameSrc.includes('hud.setHaulRisk(haulAtRisk({ haul }))'), 'game pushes the haul risk every HUD tick');
  assert.ok(gameSrc.includes('const bf = bankedFlash(r.moved);'), 'game builds the banked flash on stash deposit');
  assert.ok(gameSrc.includes('survival.hud.bankedFlash(bf)'), 'game fires the banked flash');
});

// 6. Noise ring and prompt tell wired in scavenge.
check('noise ring + find hint wired in scavenge and game', () => {
  assert.ok(scavSrc.includes("noiseRing.name = 'scavenge-noise-ring'"), 'noise ring mesh');
  assert.ok(scavSrc.includes('function placeNoiseRing(node)'), 'noise ring placement');
  assert.ok(scavSrc.includes('placeNoiseRing(shown && !shown.empty ? shown : null)'), 'ring follows the prompt node');
  assert.ok(scavSrc.includes("extra = ' · ' + t.prompt"), 'prompt appends tier + hint');
  assert.ok(scavSrc.includes('noiseRing: () => ({'), 'noise ring test hook');
  assert.ok(scavSrc.includes("noiseRing.scale.set(r, r, 1)"), 'ring radius = noise radius');
  assert.ok(gameSrc.includes('placeTell: (place) => placeTell(place || {}, DEFAULT_TABLES)'), 'game passes the real tables to the tell');
});

// 7. Prices where the player spends.
check('chit prices shown where the player spends', () => {
  const row = ammoRow();
  assert.equal(row.id, 'ammo'); assert.equal(row.cost, 6); assert.equal(row.rounds, 8);
  assert.equal(row.label, 'Ammo (×8)');
  assert.ok(/reserve/.test(row.desc), 'ammo line says what one purchase gives and where it goes');
  assert.equal(row.priceLine, '6 chits · 8 rounds');
  assert.ok(gameSrc.includes('{ ...ammoRow(), gain: { ammo: AMMO_LINE.rounds } }'), 'ammo is a Field Kit shop row');
  assert.ok(gameSrc.includes("if (item.id === 'ammo') {") && gameSrc.includes('weapons.addReserve(item.gain.ammo)'), 'buying ammo adds reserve rounds');
  assert.ok(fkSrc.includes("main.appendChild(el(doc, 'span', { class: 'fk-cost' }, item.cost + ' chits'));"), 'shop shows the chit price on the row');
  // Workbench pack upgrades carry a chit price, shown on the prompt label.
  const up = packUpgradeCost({ defId: 'trail_pack', label: 'Trail pack', cost: { cloth: 8, junk: 2 } });
  assert.equal(up.chitCost, PACK_CHITS.trail_pack);
  assert.equal(up.chitCost, 8);
  assert.equal(up.cost.chits, 8);
  assert.equal(up.text, priceText({ cloth: 8, junk: 2, chits: 8 }));
  assert.ok(gameSrc.includes("label: 'Upgrade pack · ' + upgrade.chitCost + ' chits'"), 'workbench prompt shows the chit price');
  assert.ok(gameSrc.includes('const paid = payCost(upgrade.cost);'), 'workbench charges the chit price');
  assert.ok(!gameSrc.includes('payCost(upgrade.cost);\n    const r = applyPackUpgrade(storageState);\n    if (!r.ok) { paid.restore(); return false; }\n    storageState = r.state;\n    line = \'Pack upgraded: \' + upgrade.label;'), 'old chit-free pack upgrade is gone');
  // Build palette shows the piece price; the toll is a 4-chit sink.
  assert.ok(gameSrc.includes("bt.appendChild(document.createTextNode(rec.label + ' · ' + costStr));"), 'build palette shows each piece cost');
  assert.equal(TOLL_COST, 4);
  assert.ok(sellPrice('cloth') === 2 && CHIT_VALUE.parts === 5, 'sell prices are the chit values');
});

// 8. Reload draws from the reserve (real weapon system).
check('reload draws from the reserve; pickups fill the reserve', () => {
  const scene = new THREE.Scene();
  const player = { x: 0, y: 0, h: Math.PI / 2 };
  const rig = { rider: new THREE.Group() };
  const sys = createWeaponSystem({
    THREE, scene, modelPack: { peek: () => null }, dom: false,
    getPlayer: () => player, getRig: () => rig,
    onToast: () => {}, onSound: () => {},
    hitMelee: () => ({ hits: 0, kills: 0 }),
    hitGun: () => ({ hits: 1, kills: 0, hitX: 5, hitY: 0 }),
  });
  sys.update(0.05); // tick once after resetRun
  sys.resetRun();
  assert.equal(sys.addItem('pistol').ok, true);
  assert.deepEqual(sys.activeAmmo(), { cur: 8, max: 8, reserve: 0 });
  for (let i = 0; i < 30; i++) sys.update(0.05);
  for (let s = 0; s < 3; s++) { assert.equal(sys.attack(), true); sys.update(0.05); for (let i = 0; i < 30; i++) sys.update(0.05); }
  assert.deepEqual(sys.activeAmmo(), { cur: 5, max: 8, reserve: 0 }, 'three shots spent');
  assert.equal(sys.reload(), false, 'no reload with an empty reserve');
  // an ammo pickup goes to the reserve and never tops the magazine directly
  const drop = sys.dropAt('pistol', 0.5, 0, { ammo: 4 });
  assert.ok(drop, 'ammo pickup created');
  sys.update(0.05);
  assert.deepEqual(sys.activeAmmo(), { cur: 5, max: 8, reserve: 4 }, 'pickup adds reserve, magazine unchanged');
  assert.equal(sys.reload(), true, 'reload accepted with reserve rounds');
  for (let i = 0; i < 80; i++) sys.update(0.05);
  assert.deepEqual(sys.activeAmmo(), { cur: 8, max: 8, reserve: 1 }, 'reload filled the magazine from the reserve');
  // bought ammo (addReserve) goes to the reserve
  const add = sys.addReserve(8);
  assert.equal(add.ok, true); assert.equal(add.added, 8); assert.equal(add.item, 'pistol');
  assert.deepEqual(sys.activeAmmo(), { cur: 8, max: 8, reserve: 9 });
  assert.equal(sys.addReserve(-9).reserve, 0, 'remove rounds again (purchase rollback)');
  // gun numbers untouched
  assert.deepEqual({ d: WEAPON_DEFS.pistol.damage, a: WEAPON_DEFS.pistol.ammo, rd: WEAPON_DEFS.pistol.reloadDur }, { d: 32, a: 8, rd: 1.25 });
  assert.ok(weaponsSrc.includes('reserve: Math.max(0, Math.round(Number(slot.reserve) || 0))'), 'activeAmmo exposes the reserve');
});

// 9. No gun in the loot table.
check('no gun and no ammo in the loot table', () => {
  // The live loot roll is the director's tables. The old weapon-spot list still
  // names firearms in code, but the survival slice never calls it (checked below).
  assert.ok(!/pickLootSpots\(/.test(gameSrc), 'the survival slice does not use the old weapon-spot list');
  for (const [rarity, list] of Object.entries(TABLES.bundles)) {
    for (const b of list) for (const k of Object.keys(b)) {
      assert.ok(!/pistol|shotgun|rifle|gun|ammo/.test(k), rarity + ' bundle has no gun or ammo key: ' + k);
    }
  }
  // 3000 real rolls across every place kind: no gun and no ammo ever drops.
  for (const kind of PLACE_TYPES) {
    const dir = createLootDirector({ seed: 0x1295, tables: TABLES, places: [{ id: 'g-' + kind, kind, x: 0, y: 0, risk: 1, noiseRadius: 12, respawn: 'dawn', noLock: true }], day: 1 });
    for (let d = 1; d <= 1800; d += 3) {
      const r = dir.search('g-' + kind, { day: d });
      assert.equal(r.ok, true, kind + ' search ok');
      for (const k of Object.keys(r.found.bundle)) {
        assert.ok(!/pistol|shotgun|rifle|gun|ammo/.test(k), kind + ' roll dropped a gun/ammo key: ' + k);
      }
      assert.ok(!r.found.key || /^key_/.test(r.found.key.keyId), 'only POI keys can drop');
      dir.onDawn(d + 3);
    }
  }
  assert.deepEqual(RAIDER_DROPS.map((d) => d.item), ['bat', 'flashlight', 'rifle'], 'raider drops unchanged');
  const shop = gameSrc.slice(gameSrc.indexOf('const CHIT_SHOP = Object.freeze(['), gameSrc.indexOf('function trapDef(type)'));
  assert.ok(shop.includes('...ammoRow()'), 'ammo is a chit sink');
  assert.ok(gameSrc.indexOf('const CHIT_SHOP = Object.freeze([') < gameSrc.indexOf('function trapDef(type)'), 'CHIT_SHOP slice found');
  assert.ok(!/pistol|shotgun|rifle/i.test(shop), 'the chit shop sells no gun');
});

// 10. First-hour economy: the starting kit + one loot hour pays for a door barricade and a light.
check('first-hour costs: door barricade + light vs the starting kit', () => {
  const cost = (type) => PIECES.find((p) => p.type === type).cost;
  assert.deepEqual(cost('door'), { wood: 3, metal: 1 }, 'door barricade cost unchanged');
  assert.deepEqual(cost('campfire'), { wood: 5 }, 'campfire light cost unchanged');
  const need = { wood: cost('door').wood + cost('campfire').wood, metal: cost('door').metal };
  assert.deepEqual(need, { wood: 8, metal: 1 });
  const m = gameSrc.match(/let inventory = \{ wood: (\d+), metal: (\d+), cloth: (\d+)/);
  assert.ok(m, 'starting kit found');
  const kit = { wood: Number(m[1]), metal: Number(m[2]) };
  assert.ok(kit.wood >= need.wood && kit.metal >= need.metal, 'starting kit ' + JSON.stringify(kit) + ' pays for door + light');
  // day-1 hour of loot adds enough to matter (real tables: >= 4 wood and >= 1 metal expected per 6 searches)
  const order = ['container', 'container', 'shed', 'house', 'store', 'wreck'];
  const exp = order.map((k) => Object.fromEntries(expectedLoot(k, TABLES).map((x) => [x.resource, x.avg])));
  const sum = (r) => exp.reduce((a, e) => a + (e[r] || 0), 0);
  assert.ok(sum('wood') >= 4, 'a day-1 hour of loot adds wood: ' + sum('wood').toFixed(2));
  assert.ok(sum('metal') >= 2, 'a day-1 hour of loot adds metal: ' + sum('metal').toFixed(2));
});

// 11. F1-F4 untouched.
check('F1-F4 behaviour stays: one reward path, F4 feel, reload orb', () => {
  assert.equal((gameSrc.match(/completeMission\(/g) || []).length, 1, 'one completeMission call site');
  assert.ok(gameSrc.includes('function missionHudNow()'), 'one plate writer');
  assert.equal(PHONE_FEEL.windupSec, 0.45);
  assert.equal(PHONE_FEEL.downSec, 2.0);
  assert.equal(PHONE_FEEL.aimLockConeDeg, 25);
  const touchRule = (read('web/touch_hud.js').match(/body\.rsw-touch\.survival-mode #rsw-reload \{[^}]*\}/) || [''])[0];
  assert.ok(touchRule && !/display:\s*none/.test(touchRule), 'reload orb still reachable on touch');
  const htmlRule = (htmlSrc.match(/body\.rsw-touch\.survival-mode #rsw-reload\{[^}]*\}/) || [''])[0];
  assert.ok(htmlRule && !/display:\s*none/.test(htmlRule), 'index.html reload rule still open');
});

// 12. Palette: the F5 additions stay muted, no pure black or white.
check('F5 colours stay in the muted palette', () => {
  const f5css = hudSrc.slice(hudSrc.indexOf('/* F5: haul at risk'), hudSrc.indexOf('#rsw-survival-hud .sh-k {'));
  assert.ok(f5css.length > 100, 'F5 haul CSS block found');
  assert.ok(!/#(?:000|000000|fff|ffffff)\b/i.test(f5css), 'no pure black or white in the F5 CSS');
  assert.ok(!/\bblack\b|\bwhite\b/i.test(f5css), 'no named pure black or white');
  const colours = new Set((read('web/haul_f5.js').match(/#[0-9a-fA-F]{6}/g) || []).map((c) => c.toUpperCase()));
  const allowed = new Set(['#7A8B6B', '#C9A46A', '#B35C3E']);
  for (const c of colours) assert.ok(allowed.has(c), 'haul_f5 colour is muted: ' + c);
  const hexes = new Set((read('web/haul_f5.js').match(/0x[0-9a-fA-F]{6}/g) || []).map((c) => c.toLowerCase()));
  for (const h of hexes) assert.ok(allowed.has('#' + h.slice(2).toUpperCase()), 'haul_f5 THREE hex is muted: ' + h);
  assert.ok(scavSrc.includes('renderOrder = 998'), 'noise ring draws under the progress arc');
});

console.log('f5 PASS (' + passed + ' checks)');
