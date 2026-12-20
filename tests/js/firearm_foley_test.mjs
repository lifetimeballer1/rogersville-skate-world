// Firearm configs, approved foley manifest entries, and GLB budget gates.
import assert from 'node:assert/strict';
import { existsSync, readFileSync, statSync } from 'node:fs';
import { WEAPON_DEFS, FIREARM_IDS, FIREARM_MODEL_IDS, attachFirearmToHandR } from '../../web/weapons.js';
import { APPROVED_FOLEY_FILES, FOLEY_FILES, FOLEY_LOOPS } from '../../web/game_audio.js';
import { MODEL_IDS } from '../../web/model_pack.js';
import { FOLEY_LOOP_CLIPS, FOLEY_SURFACE_CLIPS } from '../../web/sound_layers.js';

let n = 0;
const ok = (c, m) => { assert.ok(c, m); n++; };

const APPROVED = [
  'skate_roll_asphalt.mp3', 'skate_ollie_pop.mp3', 'gravel_footsteps.mp3',
  'crowbar_impact.mp3', 'radio_static_crackle.mp3', 'alabama_night_ambience.mp3',
  'gun_pistol.mp3', 'gun_shotgun.mp3', 'gun_rifle.mp3', 'gun_reload.mp3',
];
ok(APPROVED_FOLEY_FILES.length === 10, 'approved foley list has 10 clips');
for (const name of APPROVED) {
  const rel = 'foley/' + name;
  ok(FOLEY_FILES.includes(rel), rel + ' listed in FOLEY_FILES');
  ok(APPROVED_FOLEY_FILES.includes(rel), rel + ' listed in APPROVED_FOLEY_FILES');
  const path = 'web/audio/' + rel;
  ok(existsSync(path), path + ' exists');
  ok(statSync(path).size > 3000, path + ' is a real recording');
}
ok(existsSync('web/audio/foley/CREDITS.md'), 'foley credits shipped');
const credits = readFileSync('web/audio/foley/CREDITS.md', 'utf8');
ok(credits.includes('CC0') && credits.includes('836284') && credits.includes('553820'),
  'foley credits name CC0 sources');
ok(FOLEY_LOOPS.skate.endsWith('skate_roll_asphalt.mp3'), 'skate loop clip');
ok(FOLEY_LOOPS.night.endsWith('alabama_night_ambience.mp3'), 'night loop clip');
ok(FOLEY_LOOP_CLIPS.skate === FOLEY_LOOPS.skate, 'sound_layers names the skate foley loop');
ok(FOLEY_SURFACE_CLIPS.gravel.endsWith('gravel_footsteps.mp3'), 'gravel surface uses recorded footsteps');

const guns = [
  { id: 'pistol', model: 'gun-pistol', length: 0.22, shot: 'shot-pistol' },
  { id: 'shotgun', model: 'gun-shotgun', length: 0.95, shot: 'shot-shotgun' },
  { id: 'rifle', model: 'gun-rifle', length: 1.05, shot: 'shot' },
];
ok(FIREARM_IDS.join(',') === 'pistol,shotgun,rifle', 'three firearm ids');
ok(MODEL_IDS.firearms.pistol === 'gun-pistol', 'model pack lists pistol');
ok(MODEL_IDS.firearms.shotgun === 'gun-shotgun', 'model pack lists shotgun');
ok(MODEL_IDS.firearms.rifle === 'gun-rifle', 'model pack lists rifle');

function glbInfo(id) {
  const p = `models/${id}/${id}.glb`;
  ok(existsSync(p), id + ' GLB exists');
  const d = readFileSync(p);
  const ln = d.readUInt32LE(12);
  const j = JSON.parse(d.subarray(20, 20 + ln).toString());
  let tris = 0;
  let zmin = Infinity, zmax = -Infinity;
  const names = (j.nodes || []).map((n) => n.name);
  for (const m of j.meshes || []) for (const pr of m.primitives) {
    const acc = j.accessors[pr.indices ?? pr.attributes.POSITION];
    tris += Math.floor(acc.count / 3);
    const pos = j.accessors[pr.attributes.POSITION];
    zmin = Math.min(zmin, pos.min[2]);
    zmax = Math.max(zmax, pos.max[2]);
  }
  return {
    bytes: d.length, tris, zmin, zmax, names,
    mats: (j.materials || []).map((m) => m.name),
    images: (j.images || []).length,
    ext: j.extensionsUsed || [],
  };
}

for (const gun of guns) {
  const def = WEAPON_DEFS[gun.id];
  ok(def && def.kind === 'gun', gun.id + ' registered as a gun');
  ok(def.modelId === gun.model, gun.id + ' model id');
  ok(def.glb === `models/${gun.model}/${gun.model}.glb`, gun.id + ' glb path');
  ok(def.lazy === true, gun.id + ' lazy');
  ok(def.attach === 'hand.R', gun.id + ' hand.R');
  ok(def.grip[0] === 0 && def.grip[1] === 0 && def.grip[2] === 0, gun.id + ' grip origin');
  ok(def.damage > 0 && def.range > 8 && def.mag >= 5, gun.id + ' combat stats');
  ok(def.shotSfx === gun.shot && def.reloadSfx === 'reload', gun.id + ' foley keys');
  ok(def.reloadDur >= 1 && def.cooldown > 0.2, gun.id + ' fire rate / reload');
  const info = glbInfo(gun.model);
  ok(info.bytes <= 256 * 1024, `${gun.model} ${info.bytes} B <= 256 KB`);
  ok(info.tris <= 5000, `${gun.model} ${info.tris} tris <= 5000`);
  ok(info.images <= 1, gun.model + ' keeps a single lazy albedo atlas');
  ok(info.names.some((n) => n && n.endsWith('_ink')), gun.model + ' has ink mesh');
  ok(info.mats.some((n) => n === 'ink' || /ink/i.test(n || '')), gun.model + ' ink material');
  ok(!info.ext.includes('KHR_draco_mesh_compression') && !info.ext.includes('EXT_meshopt_compression'),
    gun.model + ' plain GLB');
  const length = info.zmax - info.zmin;
  ok(Math.abs(length - gun.length) < 0.04, `${gun.model} length ${length.toFixed(3)} ~ ${gun.length}`);
  ok(info.zmin < -0.1 && info.zmax > 0, gun.model + ' barrel points -Z from grip');
}

ok(WEAPON_DEFS.crowbar.kind === 'melee' && WEAPON_DEFS.crowbar.modelId === 'weapon-crowbar',
  'crowbar melee def unchanged');
ok(WEAPON_DEFS.shotgun.pellets === 6 && WEAPON_DEFS.shotgun.spread > 0.05, 'shotgun pellets/spread');

const fakeRoot = { parent: null, position: { set() {} }, rotation: { set() {} } };
const fakeHand = { add(obj) { obj.parent = fakeHand; } };
ok(attachFirearmToHandR(fakeRoot, fakeHand) === true, 'hand.R attach helper');
ok(attachFirearmToHandR(null, fakeHand) === false, 'attach helper fails soft');

const game = readFileSync('web/game.js', 'utf8');
ok(!game.includes("gun-pistol") && !game.includes('MODEL_IDS.firearms'),
  'game boot lists do not preload firearms');
const boot = readFileSync('tests/js/mobile_crash_budget_test.mjs', 'utf8');
ok(boot.includes("!bootGateIds.includes('gun-pistol')"),
  'phone boot gate census excludes firearms');
ok(existsSync('web/weapons_test.html'), 'showcase page exists');

console.log(`firearm_foley_test: ${n} checks passed`);
