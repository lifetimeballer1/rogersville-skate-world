// Loot-building door states: unlocked, barricaded/breakable, locked.
// Seeded per building + run. Pure logic; game.js owns prompts, audio, HUD.

import { hash32, makeRng } from './prng.js';

export const DOOR_UNLOCKED = 'unlocked';
export const DOOR_BARRICADED = 'barricaded';
export const DOOR_LOCKED = 'locked';

export const BARRICADE_HITS = 5;
export const LOCKPICK_SWEET = 0.18;
export const LOCKPICK_BREAK_CHANCE = 0.45;
export const DOOR_NOISE_RADIUS_M = 28;

function unitRng(rng) {
  if (typeof rng === 'function') return rng;
  if (rng && typeof rng.next === 'function') return () => rng.next();
  return () => 0.5;
}

export function seedDoorState(buildingIndex, runSeed, opts = {}) {
  const idx = Number(buildingIndex) || 0;
  const seed = hash32('door', runSeed || 0, idx, opts.kind || 'house');
  const rng = makeRng(seed);
  const early = !!opts.early;
  const roll = rng.next();
  let state = DOOR_UNLOCKED;
  if (early) {
    // Starter stretch: mostly open, a few stuck doors, almost no locks.
    if (roll > 0.82) state = DOOR_BARRICADED;
    else if (roll > 0.74) state = DOOR_LOCKED;
  } else if (roll > 0.72) state = DOOR_LOCKED;
  else if (roll > 0.46) state = DOOR_BARRICADED;
  return {
    buildingIndex: idx,
    state,
    open: false,
    broken: false,
    unlocked: state === DOOR_UNLOCKED,
    hits: 0,
    hitsNeeded: BARRICADE_HITS,
    pickAttempts: 0,
  };
}

export function doorPromptLabel(door, lockpickCount) {
  if (!door) return 'Door';
  if (door.open) return 'Close door';
  if (door.state === DOOR_BARRICADED && !door.broken) {
    const left = Math.max(0, (door.hitsNeeded || BARRICADE_HITS) - (door.hits || 0));
    return 'Break door (' + left + ')';
  }
  if (door.state === DOOR_LOCKED && !door.unlocked) {
    const n = Math.max(0, Math.round(Number(lockpickCount) || 0));
    return n > 0 ? 'Locked — Use Lockpick (' + n + ')' : 'Locked — Need Lockpick';
  }
  return 'Open door';
}

export function bashDoor(door) {
  if (!door) return { ok: false, reason: 'missing' };
  if (door.open) return { ok: true, opened: true, already: true };
  if (door.state !== DOOR_BARRICADED || door.broken) {
    return { ok: false, reason: 'not-barricaded' };
  }
  door.hits = (door.hits || 0) + 1;
  const done = door.hits >= (door.hitsNeeded || BARRICADE_HITS);
  if (done) {
    door.broken = true;
    door.open = true;
    door.unlocked = true;
  }
  return {
    ok: true,
    opened: !!door.open,
    hits: door.hits,
    hitsNeeded: door.hitsNeeded || BARRICADE_HITS,
    noise: true,
    progress: Math.min(1, door.hits / (door.hitsNeeded || BARRICADE_HITS)),
  };
}

export function lockpickWindow(attempt, runSeed, buildingIndex) {
  const rng = makeRng(hash32('pick', runSeed || 0, buildingIndex || 0, attempt || 0));
  const centre = 0.28 + rng.next() * 0.44;
  return { centre, half: LOCKPICK_SWEET / 2, start: centre - LOCKPICK_SWEET / 2, end: centre + LOCKPICK_SWEET / 2 };
}

export function tryLockpick(door, lockpickCount, marker01, windowSpec, rng) {
  const have = Math.max(0, Math.round(Number(lockpickCount) || 0));
  if (!door) return { ok: false, reason: 'missing', lockpicks: have };
  if (door.state !== DOOR_LOCKED || door.unlocked) {
    return { ok: false, reason: 'not-locked', lockpicks: have };
  }
  if (have <= 0) return { ok: false, reason: 'need-lockpick', lockpicks: 0 };
  const next = unitRng(rng);
  door.pickAttempts = (door.pickAttempts || 0) + 1;
  const t = Math.max(0, Math.min(1, Number(marker01) || 0));
  const win = windowSpec || { start: 0.41, end: 0.59 };
  const hit = t >= win.start && t <= win.end;
  if (hit) {
    door.unlocked = true;
    door.open = true;
    return { ok: true, unlocked: true, consumed: 1, broken: false, lockpicks: have - 1 };
  }
  const broke = next() < LOCKPICK_BREAK_CHANCE;
  return {
    ok: false,
    unlocked: false,
    consumed: broke ? 1 : 0,
    broken: broke,
    lockpicks: broke ? have - 1 : have,
    reason: broke ? 'pick-broke' : 'pick-slipped',
  };
}

export function openUnlockedDoor(door) {
  if (!door) return { ok: false };
  if (door.state === DOOR_BARRICADED && !door.broken) return { ok: false, reason: 'barricaded' };
  if (door.state === DOOR_LOCKED && !door.unlocked) return { ok: false, reason: 'locked' };
  door.open = !door.open;
  return { ok: true, open: door.open };
}

export function doorBlocksPassage(door) {
  if (!door) return true;
  if (door.open) return false;
  return true;
}

export function createDoorBook(runSeed) {
  const doors = new Map();
  function ensure(index, opts) {
    const i = Number(index);
    if (!doors.has(i)) doors.set(i, seedDoorState(i, runSeed, opts));
    return doors.get(i);
  }
  return {
    ensure,
    get: (index) => doors.get(Number(index)) || null,
    all: () => [...doors.values()],
    serialize: () => [...doors.values()].map((d) => ({ ...d })),
    load(list) {
      doors.clear();
      for (const d of Array.isArray(list) ? list : []) {
        if (!d || !Number.isFinite(Number(d.buildingIndex))) continue;
        doors.set(Number(d.buildingIndex), { ...d });
      }
    },
  };
}
