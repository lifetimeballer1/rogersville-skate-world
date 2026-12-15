// Cheap part-based rider motion for the new rider GLBs.
//
// The new riders have no bones and no animation clips. Each rider is a set of
// separate mesh nodes (torso, head, arms, legs, gloves, shoes, gear). This
// module groups those existing meshes under a few empty pivot groups and turns
// the pivots. It adds no meshes, materials or draw calls; each frame it writes
// about ten rotations and two positions.
//
// The rider faces glTF -Z, up is +Y, and the model's +X is the rider's right.
// A positive X rotation swings a hanging arm/leg forward; a positive Z rotation
// leans the torso toward the rider's left.
//
// API:
//   const motion = createRiderMotion(riderClone, { type, vehicle });
//   motion.update(dt, type, speed, steer, gas, brake, air, charge, crank);
//   motion.land(impactSpeed);
//   motion.reset(type);
//   motion.dispose();
//
// `type` is the game vehicle type (skate, longboard, bike, ebike, car, ...).
// `vehicle` is optional; when present, a bicycle handlebar gets a tiny sway.

import * as THREE from 'three';

const HEAD_WORDS = [
  'head', 'cap', 'hair', 'face', 'eye', 'iris', 'pupil', 'lip', 'mouth',
  'nose', 'nostril', 'ear', 'brow', 'eyebrow', 'eyelid', 'chin', 'jaw',
  'cheek', 'stubble', 'beard', 'moustache', 'sideburn', 'sunglass', 'bandana',
  'headphone', 'neck',
];
const ARM_WORDS = [
  'arm', 'sleeve', 'forearm', 'upperarm', 'biceps', 'triceps', 'elbow',
  'cuff', 'glove', 'hand', 'palm', 'finger', 'thumb', 'knuckle', 'wrist',
  'watch',
];
const LEG_WORDS = [
  'leg', 'thigh', 'calf', 'shin', 'knee', 'pants_leg', 'pants_cargo',
  'pants_fold', 'pants_hem', 'shorts_leg', 'shorts_cuff', 'shorts_tear',
  'shorts_worn', 'boot', 'shoe', 'sneaker', 'foot', 'toe', 'heel', 'sole',
  'lace', 'tongue', 'vamp', 'instep', 'midsole', 'outsole', 'toecap',
  'dust_calf', 'dust_knee',
];
const PELVIS_WORDS = [
  'pelvis', 'hips', 'seat', 'pants_hips', 'shorts_hips', 'body_hips',
  'pants_seat', 'pants_beltloop', 'pants_backpocket', 'pants_stain',
  'pants_trim', 'pants_patch', 'pants_tape', 'shorts_fly', 'shorts_loops',
  'shorts_threads', 'shorts_backpocket', 'shorts_pocketseam',
];
const LOWER_LEG_WORDS = [
  'calf', 'shin', 'knee', 'foot', 'sneaker', 'shoe', 'boot', 'sole', 'lace',
  'tongue', 'vamp', 'instep', 'midsole', 'outsole', 'toecap', 'heel',
  'dust_calf', 'dust_knee',
];
const COMBINED_LEG_WORDS = ['leg_body', 'pants_leg', 'survivor_leg'];

const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
const damp = (cur, target, rate, dt) => cur + (target - cur) * (1 - Math.exp(-rate * dt));

function hasWord(name, words) {
  const tokens = name.toLowerCase().split(/[^a-z0-9]+/).filter(Boolean);
  const tokenMatch = (token, part) => token === part || token.startsWith(part);
  for (let i = 0; i < words.length; i++) {
    const w = words[i];
    if (w.includes('_')) {
      const parts = w.split('_');
      if (parts.every(part => tokens.some(token => tokenMatch(token, part)))) return true;
    } else if (tokens.some(token => tokenMatch(token, w))) return true;
  }
  return false;
}

function sideOf(name, box) {
  const n = name.toLowerCase();
  if (/(^|[_\s])l(\d+)?($|[_\s])/.test(n)) return 'L';
  if (/(^|[_\s])r(\d+)?($|[_\s])/.test(n)) return 'R';
  const cx = (box.min.x + box.max.x) * 0.5;
  if (cx < -0.055) return 'L';
  if (cx > 0.055) return 'R';
  return null;
}

function classify(name, side) {
  const n = name.toLowerCase();
  if (n.includes('headphone') && n.includes('cord')) return 'torso';
  if (hasWord(n, HEAD_WORDS)) return 'head';
  if (hasWord(n, PELVIS_WORDS)) return 'pelvis';
  if (hasWord(n, LEG_WORDS)) return side ? 'leg' : 'legCombined';
  if (hasWord(n, ARM_WORDS)) return side ? 'arm' : 'torso';
  return 'torso';
}

function catOf(type) {
  if (type === 'walk') return 'walk';
  if (type === 'bike' || type === 'ebike') return 'bike';
  if (type === 'skate' || type === 'longboard') return 'skate';
  return 'car';
}

function carDrop(type) {
  if (type === 'pickup' || type === 'farm') return -0.48;
  if (type === 'suv' || type === 'trail') return -0.48;
  if (type === 'atv') return -0.26;
  return -0.50;
}

function localBox(mesh, root) {
  const box = new THREE.Box3().setFromObject(mesh);
  const inv = new THREE.Matrix4().copy(root.matrixWorld).invert();
  box.applyMatrix4(inv);
  return box;
}

function makePivot(parent, x, y, z, name) {
  const g = new THREE.Group();
  g.name = name;
  g.position.set(x, y, z);
  parent.add(g);
  return g;
}

function attach(mesh, pivot, anchor) {
  const p = mesh.position.clone();
  pivot.add(mesh);
  mesh.position.copy(p).sub(anchor);
}

function setupHandlebar(vehicle) {
  if (!vehicle) return null;
  if (vehicle.userData && vehicle.userData.rswHandlebarPivot) {
    return vehicle.userData.rswHandlebarPivot;
  }
  let node = null;
  vehicle.traverse(o => {
    if (!node && o.isMesh && /handlebar/i.test(o.name || '')) node = o;
  });
  if (!node || !node.parent) return null;
  const parent = node.parent;
  parent.updateMatrixWorld(true);
  const box = new THREE.Box3().setFromObject(node);
  const inv = new THREE.Matrix4().copy(parent.matrixWorld).invert();
  box.applyMatrix4(inv);
  const anchor = new THREE.Vector3(0, box.min.y - 0.02, box.min.z + 0.03);
  const pivot = makePivot(parent, anchor.x, anchor.y, anchor.z, 'rsw-handlebar-pivot');
  attach(node, pivot, anchor);
  if (vehicle.userData) vehicle.userData.rswHandlebarPivot = pivot;
  return pivot;
}

export function createRiderMotion(riderClone, opts = {}) {
  if (!riderClone) return null;
  let skinned = false;
  riderClone.traverse(o => { if (o.isSkinnedMesh) skinned = true; });
  if (skinned) return null; // old riders already have clips

  const meshes = [];
  riderClone.traverse(o => {
    if (o.isMesh && !o.isSkinnedMesh) meshes.push(o);
  });
  if (!meshes.length) return null;
  const baseRoot = meshes[0].parent;
  if (!baseRoot) return null;

  baseRoot.updateMatrixWorld(true);
  const items = [];
  for (const mesh of meshes) {
    const box = localBox(mesh, baseRoot);
    const name = mesh.name || '';
    const side = sideOf(name, box);
    const kind = classify(name, side);
    items.push({ mesh, box, name, side, kind });
  }

  const byKind = { head: [], torso: [], pelvis: [], armL: [], armR: [], legL: [], legR: [], legCombined: [] };
  for (const it of items) {
    if (it.kind === 'arm') byKind[it.side === 'L' ? 'armL' : 'armR'].push(it);
    else if (it.kind === 'leg') byKind[it.side === 'L' ? 'legL' : 'legR'].push(it);
    else if (it.kind === 'legCombined') byKind.legCombined.push(it);
    else byKind[it.kind].push(it);
  }

  const combinedLegs = byKind.legCombined.length > 0;
  const hasKneeSplit = !combinedLegs && ['legL', 'legR'].every(side => {
    const list = byKind[side];
    if (!list.length) return false;
    const names = list.map(it => it.name.toLowerCase());
    const hasUpper = names.some(n => n.includes('thigh'));
    const hasLower = names.some(n => hasWord(n, LOWER_LEG_WORDS));
    const hasWhole = names.some(n => hasWord(n, COMBINED_LEG_WORDS));
    return hasUpper && hasLower && !hasWhole;
  });

  const pelvisTop = byKind.pelvis.length
    ? Math.max(...byKind.pelvis.map(it => it.box.max.y)) : 0.96;
  const torsoBottom = byKind.torso.length
    ? Math.min(...byKind.torso.map(it => it.box.min.y)) : 1.0;
  const waistY = clamp((pelvisTop + torsoBottom) * 0.5, 0.90, 1.05);

  const headMesh = byKind.head.find(it => /(^|[^a-z])head([^a-z]|$)/i.test(it.name));
  const headBottom = headMesh ? headMesh.box.min.y
    : (byKind.head.length ? Math.min(...byKind.head.map(it => it.box.min.y)) : waistY + 0.45);
  const neckY = clamp(headBottom - 0.03, waistY + 0.25, 1.56);

  const armAnchor = side => {
    const list = byKind[side === 'L' ? 'armL' : 'armR'];
    if (!list.length) return null;
    const top = Math.max(...list.map(it => it.box.max.y));
    const inner = side === 'L'
      ? Math.max(...list.map(it => it.box.max.x))
      : Math.min(...list.map(it => it.box.min.x));
    const x = side === 'L' ? Math.min(-0.12, inner - 0.02) : Math.max(0.12, inner + 0.02);
    return new THREE.Vector3(x, top - 0.02, 0);
  };
  const armLAnchor = armAnchor('L');
  const armRAnchor = armAnchor('R');

  const legAnchor = side => {
    const list = byKind[side === 'L' ? 'legL' : 'legR'];
    if (!list.length) return null;
    const top = Math.max(...list.map(it => it.box.max.y));
    return new THREE.Vector3(side === 'L' ? -0.09 : 0.09, top - 0.02, 0);
  };
  const legLAnchor = legAnchor('L');
  const legRAnchor = legAnchor('R');

  const rootPivot = makePivot(baseRoot, 0, 0, 0, 'rsw-rider-root');
  const torsoPivot = makePivot(rootPivot, 0, waistY, 0, 'rsw-rider-torso');
  const headPivot = makePivot(torsoPivot, 0, neckY - waistY, 0, 'rsw-rider-head');
  const armLPivot = armLAnchor
    ? makePivot(torsoPivot, armLAnchor.x, armLAnchor.y - waistY, 0, 'rsw-rider-arm-l') : null;
  const armRPivot = armRAnchor
    ? makePivot(torsoPivot, armRAnchor.x, armRAnchor.y - waistY, 0, 'rsw-rider-arm-r') : null;
  const legLPivot = legLAnchor
    ? makePivot(rootPivot, legLAnchor.x, legLAnchor.y, 0, 'rsw-rider-leg-l') : null;
  const legRPivot = legRAnchor
    ? makePivot(rootPivot, legRAnchor.x, legRAnchor.y, 0, 'rsw-rider-leg-r') : null;

  let kneeLPivot = null, kneeRPivot = null;
  const kneeAnchor = side => {
    const list = byKind[side === 'L' ? 'legL' : 'legR'];
    const knee = list.find(it => /knee/i.test(it.name) && !/wrap/i.test(it.name));
    const y = knee ? (knee.box.min.y + knee.box.max.y) * 0.5
      : (legAnchor(side) ? legAnchor(side).y - 0.36 : 0.48);
    return new THREE.Vector3(side === 'L' ? -0.08 : 0.08, y, 0);
  };
  if (hasKneeSplit) {
    const ka = kneeAnchor('L');
    const kb = kneeAnchor('R');
    kneeLPivot = makePivot(legLPivot, ka.x - legLAnchor.x, ka.y - legLAnchor.y, 0, 'rsw-rider-knee-l');
    kneeRPivot = makePivot(legRPivot, kb.x - legRAnchor.x, kb.y - legRAnchor.y, 0, 'rsw-rider-knee-r');
  }

  // Reparent every existing mesh. Empty pivots add no draw calls.
  for (const it of items) {
    const { mesh, kind, side } = it;
    if (kind === 'head') attach(mesh, headPivot, new THREE.Vector3(0, neckY, 0));
    else if (kind === 'arm' && side === 'L' && armLPivot) attach(mesh, armLPivot, armLAnchor);
    else if (kind === 'arm' && side === 'R' && armRPivot) attach(mesh, armRPivot, armRAnchor);
    else if (kind === 'leg' && side === 'L' && legLPivot) {
      const lower = hasKneeSplit && hasWord(it.name.toLowerCase(), LOWER_LEG_WORDS);
      if (lower && kneeLPivot) {
        const ka = kneeAnchor('L');
        attach(mesh, kneeLPivot, ka);
      } else attach(mesh, legLPivot, legLAnchor);
    } else if (kind === 'leg' && side === 'R' && legRPivot) {
      const lower = hasKneeSplit && hasWord(it.name.toLowerCase(), LOWER_LEG_WORDS);
      if (lower && kneeRPivot) {
        const kb = kneeAnchor('R');
        attach(mesh, kneeRPivot, kb);
      } else attach(mesh, legRPivot, legRAnchor);
    } else if (kind === 'torso') attach(mesh, torsoPivot, new THREE.Vector3(0, waistY, 0));
    else attach(mesh, rootPivot, new THREE.Vector3(0, 0, 0));
  }

  const handlebar = setupHandlebar(opts.vehicle || null);
  const type0 = opts.type || 'skate';
  let t = 0, phase = 0, walkPhase = 0, prevAir = 0;
  let wobbleT = 0, wobbleAmp = 0;
  let enabled = true;
  const pose = {
    rootY: 0, torsoX: 0, torsoY: 0, torsoZ: 0,
    headX: 0, headY: 0, headZ: 0,
    armLX: 0, armRX: 0, armLZ: 0, armRZ: 0,
    legLX: 0, legRX: 0, kneeLX: 0, kneeRX: 0,
    handlebarY: 0,
  };

  function apply() {
    rootPivot.position.y = pose.rootY;
    torsoPivot.position.y = waistY + pose.torsoY;
    torsoPivot.rotation.set(pose.torsoX, 0, pose.torsoZ);
    headPivot.rotation.set(pose.headX, pose.headY, pose.headZ);
    if (armLPivot) armLPivot.rotation.set(pose.armLX, 0, pose.armLZ);
    if (armRPivot) armRPivot.rotation.set(pose.armRX, 0, pose.armRZ);
    if (legLPivot) legLPivot.rotation.set(pose.legLX, 0, 0);
    if (legRPivot) legRPivot.rotation.set(pose.legRX, 0, 0);
    if (kneeLPivot) kneeLPivot.rotation.set(pose.kneeLX, 0, 0);
    if (kneeRPivot) kneeRPivot.rotation.set(pose.kneeRX, 0, 0);
    if (handlebar) handlebar.rotation.y = pose.handlebarY;
  }

  function reset(type) {
    const cat = catOf(type || type0);
    t = 0; phase = 0; walkPhase = 0; prevAir = 0; wobbleT = 0; wobbleAmp = 0;
    pose.rootY = cat === 'car' ? carDrop(type || type0) : 0;
    pose.torsoX = 0; pose.torsoY = 0; pose.torsoZ = 0;
    pose.headX = 0; pose.headY = 0; pose.headZ = 0;
    pose.armLX = 0; pose.armRX = 0; pose.armLZ = 0; pose.armRZ = 0;
    pose.legLX = 0; pose.legRX = 0; pose.kneeLX = 0; pose.kneeRX = 0;
    pose.handlebarY = 0;
    if (cat === 'car') {
      pose.armLX = 0.35; pose.armRX = 0.35;
      pose.armLZ = -0.04; pose.armRZ = 0.04;
      pose.legLX = hasKneeSplit ? 1.25 : 1.15;
      pose.legRX = pose.legLX;
      if (hasKneeSplit) { pose.kneeLX = -1.15; pose.kneeRX = -1.15; }
    }
    apply();
  }

  function land(impact) {
    if (!enabled) return;
    const n = Math.abs(Number(impact) || 0);
    if (n < 3.2) return;
    wobbleT = 0.42;
    wobbleAmp = clamp((n - 3) / 9, 0.02, 0.10);
  }

  function update(dt, type, speed, steer, gas, brake, air, charge, crank) {
    if (!enabled || !(dt > 0)) return;
    const cat = catOf(type || type0);
    const sp = Math.abs(Number(speed) || 0);
    const sp01 = clamp(sp / (cat === 'walk' ? 2.1 : cat === 'skate' ? 10 : cat === 'bike' ? 11 : 14), 0, 1);
    const st = clamp(Number(steer) || 0, -1, 1);
    const airN = Math.max(0, Number(air) || 0);
    const chargeN = Math.max(0, Number(charge) || 0);
    t += dt;

    if (prevAir > 0.12 && airN <= 0.001) land(0); // fallback; game calls land() with impact
    prevAir = airN;
    if (wobbleT > 0) wobbleT = Math.max(0, wobbleT - dt);

    let rootY = 0, torsoX = 0, torsoY = 0, torsoZ = 0;
    let headX = 0, headY = 0, headZ = 0;
    let armLX = 0, armRX = 0, armLZ = 0, armRZ = 0;
    let legLX = 0, legRX = 0, kneeLX = 0, kneeRX = 0;
    let handlebarY = 0;

    if (cat === 'walk') {
      walkPhase += dt * (2.2 + sp * 3.4);
      const gait = Math.min(1, sp / 1.2);
      rootY = Math.sin(walkPhase * 2) * 0.018 * gait;
      torsoX = -0.035 * sp01 + Math.sin(walkPhase * 2) * 0.010 * gait;
      torsoZ = -st * 0.05 * sp01;
      headX = -torsoX * 0.45;
      headY = Math.sin(walkPhase) * 0.03 * gait;
      const swing = Math.sin(walkPhase) * 0.34 * gait;
      legLX = swing; legRX = -swing;
      armLX = -swing; armRX = swing;
      armLZ = -0.04; armRZ = 0.04;
    } else if (cat === 'skate') {
      phase += dt * (1.6 + sp * 1.1 + (gas ? 2.2 : 0));
      const push = gas ? 1 : 0;
      rootY = Math.sin(phase * 2) * 0.010 * (0.35 + sp01)
        + (push ? Math.sin(phase * 4) * 0.005 : 0);
      const crouch = 0.022 + 0.045 * clamp(chargeN / 0.4, 0, 1) + 0.05 * Math.min(1, airN / 0.5);
      torsoY = -crouch;
      torsoX = -0.045 - 0.10 * Math.min(1, airN / 0.5) - 0.025 * sp01;
      torsoZ = -st * 0.13 * sp01;
      headX = 0.035 + 0.03 * Math.min(1, airN / 0.5);
      headY = -st * 0.04 * sp01;
      const swing = Math.sin(phase * 2) * (0.09 + 0.10 * push) * Math.min(1, 0.3 + sp01);
      armLX = swing; armRX = -swing;
      armLZ = -0.06; armRZ = 0.06;
      if (airN > 0.02) {
        armLX += 0.22; armRX += 0.22;
        armLZ -= 0.10; armRZ += 0.10;
        legLX = 0.10; legRX = 0.10;
        if (hasKneeSplit) { kneeLX = -0.18; kneeRX = -0.18; }
      }
      if (wobbleT > 0) {
        const k = wobbleT / 0.42;
        const w = Math.sin(t * 38) * wobbleAmp * k;
        torsoZ += w;
        torsoX += w * 0.35;
        armLZ -= Math.abs(w) * 1.2;
        armRZ += Math.abs(w) * 1.2;
      }
    } else if (cat === 'bike') {
      phase += dt * (1.2 + sp * 0.9);
      rootY = Math.sin(phase * 2) * 0.006 * sp01;
      torsoX = -0.055 - 0.035 * sp01;
      torsoZ = -st * 0.16 * sp01;
      headX = 0.03;
      headY = -st * 0.05 * sp01;
      armLX = 0.32; armRX = 0.32;
      armLZ = -0.05; armRZ = 0.05;
      const pedal = Number.isFinite(Number(crank)) ? Number(crank) : phase;
      legLX = Math.sin(pedal) * 0.28;
      legRX = Math.sin(pedal + Math.PI) * 0.28;
      if (hasKneeSplit) {
        kneeLX = Math.max(0, -Math.cos(pedal)) * 0.42;
        kneeRX = Math.max(0, -Math.cos(pedal + Math.PI)) * 0.42;
      }
      handlebarY = Math.sin(t * 2.2) * 0.025 + st * 0.035;
    } else {
      rootY = carDrop(type || type0);
      torsoX = -0.05;
      torsoZ = -st * 0.06 * sp01;
      headX = 0.01;
      headY = -st * 0.03 * sp01;
      armLX = 0.35; armRX = 0.35;
      armLZ = -0.04; armRZ = 0.04;
      legLX = hasKneeSplit ? 1.25 : 1.15;
      legRX = legLX;
      if (hasKneeSplit) { kneeLX = -1.15; kneeRX = -1.15; }
    }

    // A little breathing at rest keeps every rider from looking frozen.
    if (cat !== 'car') {
      torsoX += Math.sin(t * 1.7) * 0.004;
      rootY += Math.sin(t * 1.7) * 0.002;
    }

    pose.rootY = damp(pose.rootY, rootY, 10, dt);
    pose.torsoX = damp(pose.torsoX, torsoX, 10, dt);
    pose.torsoY = damp(pose.torsoY, torsoY, 10, dt);
    pose.torsoZ = damp(pose.torsoZ, torsoZ, 10, dt);
    pose.headX = damp(pose.headX, headX, 9, dt);
    pose.headY = damp(pose.headY, headY, 9, dt);
    pose.headZ = damp(pose.headZ, headZ, 9, dt);
    pose.armLX = damp(pose.armLX, armLX, 9, dt);
    pose.armRX = damp(pose.armRX, armRX, 9, dt);
    pose.armLZ = damp(pose.armLZ, armLZ, 9, dt);
    pose.armRZ = damp(pose.armRZ, armRZ, 9, dt);
    pose.legLX = damp(pose.legLX, legLX, 9, dt);
    pose.legRX = damp(pose.legRX, legRX, 9, dt);
    pose.kneeLX = damp(pose.kneeLX, kneeLX, 9, dt);
    pose.kneeRX = damp(pose.kneeRX, kneeRX, 9, dt);
    pose.handlebarY = damp(pose.handlebarY, handlebarY, 8, dt);
    apply();
  }

  const motion = {
    update,
    reset,
    land,
    dispose() { enabled = false; if (handlebar) handlebar.rotation.y = 0; },
    setEnabled(v) { enabled = !!v; },
    get enabled() { return enabled; },
    get pose() { return pose; },
    get pivots() {
      return { rootPivot, torsoPivot, headPivot, armLPivot, armRPivot,
        legLPivot, legRPivot, kneeLPivot, kneeRPivot, handlebar };
    },
    get info() {
      return { combinedLegs, hasKneeSplit, meshes: meshes.length,
        waistY, neckY, handlebar: !!handlebar };
    },
  };
  reset(type0);
  return motion;
}
