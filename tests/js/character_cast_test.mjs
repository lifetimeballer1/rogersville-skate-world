// Game Bible character cast: budgets, rig/clips, lazy story NPC wiring,
// and downtown walker names that do not collide with bible characters.
// v4 Eli / story NPC / night raider sculpts keep the approved geometry, so
// those three groups use the v4 triangle and GLB caps below.
import assert from 'node:assert/strict';
import { existsSync, readFileSync, statSync } from 'node:fs';
import { MODEL_IDS } from '../../web/model_pack.js';

let n = 0;
const ok = (c, m) => { assert.ok(c, m); n++; };
const eq = (a, b, m) => { assert.deepStrictEqual(a, b, m); n++; };

function glbInfo(id) {
  const p = `models/${id}/${id}.glb`;
  ok(existsSync(p), `${id} GLB exists`);
  const d = readFileSync(p);
  const ln = d.readUInt32LE(12);
  const j = JSON.parse(d.subarray(20, 20 + ln).toString());
  let tris = 0, ink = 0;
  let ymin = Infinity, ymax = -Infinity;
  let xmin = Infinity, xmax = -Infinity, zmin = Infinity, zmax = -Infinity;
  for (const m of j.meshes || []) for (const pr of m.primitives) {
    const acc = j.accessors[pr.indices ?? pr.attributes.POSITION];
    const t = Math.floor(acc.count / 3);
    tris += t;
    const mat = j.materials && j.materials[pr.material];
    if (mat && mat.name === 'ink') ink += t;
    const pos = j.accessors[pr.attributes.POSITION];
    ymin = Math.min(ymin, pos.min[1]); ymax = Math.max(ymax, pos.max[1]);
    xmin = Math.min(xmin, pos.min[0]); xmax = Math.max(xmax, pos.max[0]);
    zmin = Math.min(zmin, pos.min[2]); zmax = Math.max(zmax, pos.max[2]);
  }
  let texW = 0, texH = 0;
  const binOff = 20 + ln + 8;
  for (const im of j.images || []) {
    const bv = j.bufferViews[im.bufferView];
    const off = binOff + (bv.byteOffset || 0);
    if (d[off] === 0x89) {
      texW = d.readUInt32BE(off + 16); texH = d.readUInt32BE(off + 20);
    }
  }
  const bones = j.skins && j.skins[0] ? j.skins[0].joints.length : 0;
  const clips = (j.animations || []).map(a => a.name);
  const ext = [...(j.extensionsUsed || []), ...(j.extensionsRequired || [])];
  return { bytes: d.length, tris, ink, texW, texH, bones, clips, height: ymax - ymin,
    xmin, xmax, ymin, ymax, zmin, zmax, ext, nodes: (j.nodes || []).map(n => n.name) };
}

const RIDER_CLIPS = ['Idle', 'Walk', 'SkatePush', 'SkateCruise', 'Ollie', 'Brake', 'Fall',
  'BikePedal', 'Sit', 'CarDrive', 'SkateGlide', 'SkateOllie', 'Bail', 'IdleLook', 'EmoteWave', 'Point', 'Victory'];
const NPC_CLIPS = ['Idle', 'Walk', 'IdleLook', 'EmoteWave', 'Point', 'Sit'];
const BONES = 19;

const eli = glbInfo('rider-a-slate');
ok(eli.tris <= 26000, `Eli tris ${eli.tris} <= 26000`);
ok(eli.texW <= 1024 && eli.texH <= 1024, `Eli atlas ${eli.texW}x${eli.texH}`);
ok(eli.bytes <= 2.5 * 1048576, `Eli GLB ${eli.bytes}`);
eq(eli.bones, BONES, 'Eli 19 bones');
for (const c of RIDER_CLIPS) ok(eli.clips.includes(c), `Eli clip ${c}`);
ok(eli.nodes.some(n => /_ink$/.test(n)), 'Eli ink hull');

for (const id of ['rider-b-flannel', 'rider-c-hoodie', 'rider-d-workwear', 'rider-e-summer']) {
  const g = glbInfo(id);
  ok(g.tris <= 12000, `${id} tris ${g.tris} <= 12000`);
  ok(g.texW <= 1024 && g.texH <= 1024, `${id} atlas ${g.texW}`);
  ok(g.bytes <= 1.5 * 1048576, `${id} GLB ${g.bytes}`);
  eq(g.bones, BONES, `${id} bones`);
  for (const c of RIDER_CLIPS) ok(g.clips.includes(c), `${id} clip ${c}`);
}

for (const id of ['raider-night', 'raider-night-b', 'raider-night-c']) {
  const g = glbInfo(id);
  ok(g.tris <= 44000, `${id} tris ${g.tris} <= 44000`);
  ok(g.tris >= 6000, `${id} tris ${g.tris} >= 6000 sculpted budget`);
  ok(g.texW <= 1024 && g.texH <= 1024, `${id} atlas`);
  ok(g.bytes <= 3.25 * 1048576, `${id} GLB`);
  eq(g.bones, BONES, `${id} bones`);
  ok(g.clips.includes('Walk') && g.clips.includes('Idle'), `${id} core clips`);
  ok(g.zmin > -0.55 && g.zmax < 0.55, `${id} rest depth ${g.zmin.toFixed(3)}..${g.zmax.toFixed(3)} has no ink spike`);
  ok(g.ymax < 2.05 && g.ymin > -0.05, `${id} rest height ${g.ymin.toFixed(3)}..${g.ymax.toFixed(3)}`);
}

const npcIds = [
  ...MODEL_IDS.earlyStoryNpcs,
  ...MODEL_IDS.lateStoryNpcs,
];
eq(npcIds.length, 11, 'eleven Game Bible NPCs registered');
for (const id of npcIds) {
  const g = glbInfo(id);
  ok(g.tris <= 38000, `${id} tris ${g.tris} <= 38000`);
  ok(g.tris >= 5000, `${id} tris ${g.tris} >= 5000 sculpted budget`);
  ok(g.texW <= 512 && g.texH <= 512, `${id} atlas ${g.texW}x${g.texH}`);
  ok(g.bytes <= 2.0 * 1048576, `${id} GLB ${g.bytes} <= 2MB`);
  eq(g.bones, BONES, `${id} bones`);
  for (const c of NPC_CLIPS) ok(g.clips.includes(c), `${id} clip ${c}`);
  ok(!g.ext.includes('KHR_draco_mesh_compression') && !g.ext.includes('EXT_meshopt_compression'), `${id} plain GLB`);
  ok(g.zmin > -0.55 && g.zmax < 0.55, `${id} rest depth ${g.zmin.toFixed(3)}..${g.zmax.toFixed(3)} has no ink spike`);
  ok(g.ymax < 2.05 && g.ymin > -0.05, `${id} rest height ${g.ymin.toFixed(3)}..${g.ymax.toFixed(3)}`);
}
const sam = glbInfo('npc-sam');
ok(sam.height >= 1.38 && sam.height <= 1.42, `Sam height ${sam.height.toFixed(3)} in 1.38-1.42`);

const game = readFileSync('web/game.js', 'utf8');
ok(game.includes('upgradeStoryFigure'), 'story figures upgrade from GLB');
ok(game.includes('makeHallowFigure'), 'hallow fight uses hollow model helper');
ok(game.includes('cloneSkinnedScene'), 'skinned clone path present');
ok(game.includes('makeFigure('), 'makeFigure fallback remains');
ok(game.includes('requestStoryCast'), 'story NPCs lazy-load');
ok(game.includes("MODEL_IDS.earlyStoryNpcs"), 'early NPC ids wired');
ok(!game.includes("'rider-a-slate', 'skateboard', 'sedan', 'npc-"), 'boot gate source does not list NPCs');
ok(game.includes("const PED_NAMES = ['Nell', 'Cole', 'Maya', 'Hank', 'Rosa', 'Beau', 'Ada', 'Willa']"),
  'downtown walker names avoid Eli/Sam/June');

const social = readFileSync('web/character_social.js', 'utf8');
ok(!/'Eli'/.test(social) && !/'Sam'/.test(social) && !/'June'/.test(social),
  'social walker names avoid Eli/Sam/June');

const boot = readFileSync('tests/js/mobile_crash_budget_test.mjs', 'utf8');
ok(boot.includes("'rider-a-slate', 'skateboard', 'sedan'"), 'phone boot gate still rider+board+sedan');
ok(!boot.includes('npc-nathan'), 'phone boot gate does not preload story NPCs');

const manifest = JSON.parse(readFileSync('models/manifest.json', 'utf8'));
const listed = new Set((manifest.models || []).map(m => m.id));
for (const id of npcIds) ok(listed.has(id), `manifest lists ${id}`);

console.log(`character_cast PASS (${n} checks)`);
