// Hazard telegraph, needs pacing and day-clock credit. Pure module (imports
// cleanly in Node); lead-owned wiring lives in web/game.js.
//
// Why this exists (2026-12-16 playthrough): hazards fired the instant the
// rider came within 12 m of a POI centre, with the warning sound after the
// damage — and the default base lot centre (2180,-2650) IS the Strip POI
// centre, inside its fire (r10) + noise (r12) hazards, so standing at home
// drained health. Needs also drained on raw wall time, so load hitches
// (ground.bin / GLB arrival) burned day clock and hunger while the sim only
// credited 0.05 s of movement.

// Needs drain per second of credited clock time. Halved 2026-12-16: at the
// old rates (0.12 / 0.18) 80 thirst lasted ~7 min against a 4 min day 1, so
// needs, not the day, set the pace. Now 80 hunger lasts ~22 min and 80
// thirst ~15 min — a multi-day pressure you top up, not a second timer.
export const NEED_RATES = Object.freeze({ hunger: 0.06, thirst: 0.09 });

// Clock credit for one frame. Normal frames credit real elapsed time (a slow
// phone must not stretch the day), but a frame longer than HITCH_S is a load
// stall / hitch / tab switch, not play: credit only the sim step cap so the
// day clock, needs and search channel pause with the rider instead of
// burning up to 0.5 s per stall.
export const CLOCK_HITCH_S = 0.25;
export const CLOCK_SIM_CAP_S = 0.05;
export function clockCredit(rawDt) {
  const raw = Number(rawDt);
  if (!Number.isFinite(raw) || raw <= 0) return 0;
  if (raw > CLOCK_HITCH_S) return CLOCK_SIM_CAP_S;
  return raw;
}

// Is (x, y) on a base lot? Lots are axis-aligned rects: centre_m + size_m
// (polygon_m mirrors the rect). Margin expands the lot so the gate/step edge
// counts as home too.
export function pointOnLot(x, y, site, margin = 0) {
  if (!site || !Array.isArray(site.centre_m) || !Array.isArray(site.size_m)) return false;
  const cx = Number(site.centre_m[0]), cy = Number(site.centre_m[1]);
  const hw = Number(site.size_m[0]) / 2, hd = Number(site.size_m[1]) / 2;
  if (![cx, cy, hw, hd].every(Number.isFinite)) return false;
  const m = Math.max(0, Number(margin) || 0);
  return Math.abs(Number(x) - cx) <= hw + m && Math.abs(Number(y) - cy) <= hd + m;
}

// A hazard centred on the player's base lot never triggers: home is safe by
// definition, wherever the lot sits relative to POI data. Also suppressed
// while the rider is physically on the lot (lot edge inside a hazard ring
// centred just outside it).
export function hazardSuppressedAtBase(poi, player, sites, margin = 2) {
  const list = Array.isArray(sites) ? sites.filter(Boolean) : [];
  for (const site of list) {
    if (poi && pointOnLot(poi.x, poi.y, site, margin)) return true;
    if (player && pointOnLot(player.x, player.y, site, margin)) return true;
  }
  return false;
}

export const HAZARD_WARN_MS = 2500;      // telegraph grace before damage
export const HAZARD_COOLDOWN_MS = 20000; // per-POI quiet time after a hit
export const HAZARD_WARN_BUFFER_M = 8;   // warn this far outside damage ring

// Per-POI telegraph state machine. Feed it every frame the rider is near a
// POI; it answers 'warn' (show banner + sound now), 'hit' (grace expired
// inside the damage ring — resolve the hazard), or null.
// - Entering the warn ring warns once; leaving it re-arms the warning.
// - Spawning/teleporting straight into the damage ring still warns first
//   and gets the full grace to step out.
// - After a hit, cooldown runs; staying inside re-warns, then re-hits.
export function createHazardTelegraph(opts = {}) {
  const warnMs = Number(opts.warnMs) > 0 ? Number(opts.warnMs) : HAZARD_WARN_MS;
  const cooldownMs = Number(opts.cooldownMs) > 0 ? Number(opts.cooldownMs) : HAZARD_COOLDOWN_MS;
  const state = new Map(); // poiId -> { warnedAt, cooldownUntil }
  return {
    update(poiId, nowMs, inWarnRing, inDamageRing) {
      const id = String(poiId || '');
      if (!id) return null;
      const now = Number(nowMs);
      if (!Number.isFinite(now)) return null;
      let s = state.get(id);
      if (!s) { s = { warnedAt: null, cooldownUntil: 0 }; state.set(id, s); }
      if (!inWarnRing && !inDamageRing) { s.warnedAt = null; return null; }
      if (now < s.cooldownUntil) return null;
      if (s.warnedAt === null) { s.warnedAt = now; return 'warn'; }
      if (inDamageRing && now - s.warnedAt >= warnMs) {
        s.warnedAt = null;
        s.cooldownUntil = now + cooldownMs;
        return 'hit';
      }
      return null;
    },
    // Base-lot suppression / mode exit: forget any pending telegraph so a
    // stale warning can never mature into damage at home.
    clear(poiId) {
      if (poiId === undefined) state.clear();
      else state.delete(String(poiId || ''));
    },
  };
}

const HAZARD_WORDS = {
  fire: 'Fire', smoke: 'Smoke', collapse: 'Loose structure', flood: 'Floodwater',
  electric: 'Live wires', cold: 'Bitter cold', toxin: 'Bad air', noise: 'Noise',
};

// Player-facing warning line, e.g. "Fire at The Strip — step back".
export function hazardWarningLine(poiName, hazards) {
  const types = [...new Set((Array.isArray(hazards) ? hazards : [])
    .map((h) => HAZARD_WORDS[h && h.type] || 'Hazard'))];
  const what = types.length ? types.join(' and ') : 'Hazard';
  const where = typeof poiName === 'string' && poiName.trim() ? ' at ' + poiName.trim() : '';
  return what + where + ' — step back';
}
