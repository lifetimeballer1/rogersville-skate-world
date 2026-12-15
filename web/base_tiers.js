// Rogersville: base piece tiers, costs, repair/refund math and tint looks.
//
// Pure JS (no THREE, no DOM) so game.js, base.js, base_build.js and Node
// checks share one rule set. Tier 1 is the built piece; tiers 2-5 are paid
// upgrades: Lash -> Timber -> Block -> Sheet -> Plate.
// Tiers 1-3 keep the live formulas; tiers 4-5 extend them with a strictly
// increasing metal cost.

export const TIER_MIN = 1;
export const TIER_MAX = 5;
export const TIER_IDS = [1, 2, 3, 4, 5];
export const TIER_HP_MULT = [1, 1.5, 2, 2.5, 3];
export const TIER_NAMES = { 1: 'Lash', 2: 'Timber', 3: 'Block', 4: 'Sheet', 5: 'Plate' };

// Material tint by tier (blended toward the target before damage darkening).
export const TIER_TINT = {
  1: { target: null, mix: 0 },
  2: { target: 0x8d949c, mix: 0.58 }, // timber/bare metal grey
  3: { target: 0x55738f, mix: 0.74 }, // block/painted blue-grey
  4: { target: 0xb7b0a0, mix: 0.58 }, // sheet/corrugated pale zinc
  5: { target: 0x3f4a55, mix: 0.78 }, // plate/dark steel
};

export function tierOf(piece) {
  const t = piece && typeof piece === 'object' ? piece.tier : piece;
  const n = Math.round(Number(t) || 1);
  return Math.max(TIER_MIN, Math.min(TIER_MAX, n));
}

export function tierLabel(tier) {
  const t = tierOf(tier);
  return TIER_NAMES[t] || ('Tier ' + t);
}

export function tierMaxHp(recOrHp, tier) {
  const base = typeof recOrHp === 'number' ? recOrHp : ((recOrHp && recOrHp.hp) || 100);
  const t = tierOf(tier);
  return Math.max(1, Math.round(base * TIER_HP_MULT[t - 1]));
}

function addCost(a, b) {
  const out = { ...(a || {}) };
  for (const [k, v] of Object.entries(b || {})) out[k] = (out[k] || 0) + v;
  return out;
}

// Upgrade cost grows in scrap (metal) and keeps the other build resources
// proportional to the piece. Every tier costs more metal than the one before.
export function upgradeCost(rec, toTier) {
  const base = (rec && rec.cost) || {};
  const t = tierOf(toTier);
  if (t === 1) return {};
  if (t === 2) {
    const out = { metal: 2 + (base.metal || 0) };
    if (base.wood) out.wood = Math.max(1, Math.ceil(base.wood / 2));
    if (base.cloth) out.cloth = Math.max(1, Math.ceil(base.cloth / 2));
    return out;
  }
  if (t === 3) {
    const out = { metal: 5 + (base.metal || 0) * 2 };
    if (base.wood) out.wood = base.wood;
    if (base.cloth) out.cloth = base.cloth;
    return out;
  }
  if (t === 4) {
    const out = { metal: 9 + (base.metal || 0) * 3 };
    if (base.wood) out.wood = Math.max(1, Math.ceil(base.wood * 1.5));
    if (base.cloth) out.cloth = Math.max(1, Math.ceil(base.cloth * 1.5));
    return out;
  }
  const out = { metal: 14 + (base.metal || 0) * 4 };
  if (base.wood) out.wood = Math.max(1, base.wood * 2);
  if (base.cloth) out.cloth = Math.max(1, base.cloth * 2);
  return out;
}

// Every resource paid to own this piece at this tier (build + upgrades).
export function totalInvested(rec, tier) {
  const t = tierOf(tier);
  let total = { ...((rec && rec.cost) || {}) };
  for (let k = 2; k <= t; k++) total = addCost(total, upgradeCost(rec, k));
  return total;
}

// Fair refund: all invested resources (build + upgrades), scaled by current HP.
export function refundFor(rec, tier, hp) {
  const t = tierOf(tier);
  const maxHp = tierMaxHp(rec, t);
  const frac = maxHp > 0 ? Math.max(0, Math.min(1, (Number(hp) || 0) / maxHp)) : 0;
  const out = {};
  for (const [k, v] of Object.entries(totalInvested(rec, t))) {
    const r = Math.floor(v * frac);
    if (r > 0) out[k] = r;
  }
  return out;
}

// Repair uses scrap (metal) as well as the piece's other materials. Cost is
// half the invested cost, scaled by missing HP, and rounded up per resource.
export function repairCostFor(rec, tier, hp) {
  const t = tierOf(tier);
  const maxHp = tierMaxHp(rec, t);
  const missing = maxHp > 0 ? Math.max(0, 1 - (Number(hp) || 0) / maxHp) : 1;
  if (missing <= 0) return {};
  const out = {};
  for (const [k, v] of Object.entries(totalInvested(rec, t))) {
    const r = Math.ceil(v * missing * 0.5);
    if (r > 0) out[k] = r;
  }
  out.metal = Math.max(out.metal || 0, 1); // repairs always take at least 1 scrap
  return out;
}

export function tierLook(tier) {
  return TIER_TINT[tierOf(tier)] || TIER_TINT[1];
}

// Damage tint: rust/darken as HP drops; rubble gets the darkest rust tone.
export function damageLook(hpFrac) {
  const frac = Math.max(0, Math.min(1, Number(hpFrac)));
  const d = 1 - frac;
  if (d <= 0.001) return { target: null, mix: 0 };
  return {
    target: d > 0.55 ? 0x2a1b15 : 0x4a2e24,
    mix: Math.min(0.68, d * 0.78),
  };
}
