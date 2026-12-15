// Seeded PRNG for Survival. Lead-owned. No Math.random() in new gameplay.
//
// Same seed + same key parts = same stream, on every device. Streams are
// independent, so adding a search or a raid never shifts another roll.

export function hash32(...parts) {
  let h = 2166136261 >>> 0;
  const feed = (s) => {
    for (let i = 0; i < s.length; i++) {
      h ^= s.charCodeAt(i);
      h = Math.imul(h, 16777619) >>> 0;
    }
    h ^= 0x9e;
    h = Math.imul(h, 16777619) >>> 0;
  };
  for (const part of parts) {
    if (part === null || part === undefined) feed('null');
    else if (typeof part === 'number') feed(Number.isFinite(part) ? String(part) : '0');
    else if (typeof part === 'string') feed(part);
    else {
      try { feed(JSON.stringify(part)); } catch (e) { feed(String(part)); }
    }
  }
  // Final avalanche so short or similar keys spread well.
  h ^= h >>> 16; h = Math.imul(h, 0x85ebca6b) >>> 0;
  h ^= h >>> 13; h = Math.imul(h, 0xc2b2ae35) >>> 0;
  h ^= h >>> 16;
  return h >>> 0;
}

export function makeRng(seed) {
  const initialSeed = (Number.isFinite(Number(seed)) ? Number(seed) : 0) >>> 0;
  let state = initialSeed;
  let forked = 0;

  function next() {
    state = (state + 0x6d2b79f5) >>> 0;
    let t = state;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  }

  function int(maxExclusive) {
    const max = Math.floor(Number(maxExclusive));
    if (!Number.isFinite(max) || max <= 1) return 0;
    return Math.min(max - 1, Math.floor(next() * max));
  }

  function pick(list) {
    if (!Array.isArray(list) || list.length === 0) return undefined;
    return list[int(list.length)];
  }

  function chance(p) {
    const q = Number(p);
    if (!Number.isFinite(q) || q <= 0) return false;
    if (q >= 1) return true;
    return next() < q;
  }

  function fork(label) {
    forked += 1;
    return streamRng(initialSeed, 'fork', label, forked);
  }

  function stateSnapshot() {
    return [state >>> 0, initialSeed >>> 0, forked >>> 0];
  }

  function restore(snapshot) {
    if (!Array.isArray(snapshot) || snapshot.length < 3) return false;
    const [s, init, f] = snapshot;
    if (![s, init, f].every((n) => Number.isFinite(Number(n)))) return false;
    state = Number(s) >>> 0;
    forked = Number(f) >>> 0;
    return true;
  }

  return {
    next,
    int,
    pick,
    chance,
    fork,
    state: stateSnapshot,
    restore,
    seed: initialSeed,
  };
}

export function streamRng(seed, ...keyParts) {
  return makeRng(hash32(seed, ...keyParts));
}
