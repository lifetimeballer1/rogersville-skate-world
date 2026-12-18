// Rogersville: items, workbench recipes, salvage, chits and progression.
// ECONOMY-QA owned. Pure ES module, Node-importable, no DOM or THREE.
//
// Effects and returned ops (Lead applies them; this module never mutates ctx):
//   heal       -> healthDelta: positive number (capped at 100)
//   repair30 / repair -> pieceOps[{kind:'repair', index, type, hp, maxHp, amount, fromHp}]
//   harden / upgrade  -> pieceOps[{kind:'upgrade', index, type, tier, fromTier, hp, maxHp, amount}]
// Salvage consumes junk (default 3) and returns a canonical resource bundle worth
// no more than the junk consumed. Learn-by-scrapping learns at most one recipe
// per call from the salvage learn pool, using a seeded PRNG.
// Wallet/health/pieces are never modified here: return walletDelta/pieceOps/
// healthDelta and events for the Lead to apply and save.

import { RESOURCE_IDS } from './ids.js';
import { makeRng, streamRng } from './prng.js';

export { RESOURCE_IDS };
export const MAX_TIER = 5;
export const WORKBENCH_TIERS = Object.freeze([1, 2, 3, 4, 5]);
export const MAX_STACK = 99999;
export const BARRIER_TYPES = Object.freeze(['wall', 'gate', 'door', 'fence']);
export const ACTIONS = Object.freeze(['heal', 'repair30', 'repair', 'harden', 'upgrade']);
export const LEARN_SOURCES = Object.freeze(['start', 'craft', 'salvage', 'blueprint']);
export const TIER_HP_MULT = Object.freeze([1, 1.5, 2, 2.5, 3]);

const BASE_PIECE_HP = Object.freeze({
  floor: 40, wall: 100, door: 120, roof: 60, campfire: 60, bedroll: 40,
  stash: 80, fence: 80, gate: 120, workbench: 100, water_collector: 70, garden_plot: 50,
});

// Mirrors data/game/recipes.json exactly. Used when fetch is unavailable and
// when a pure Node caller imports this module without a loader.
const EMBEDDED_DATA = {
  version: 1,
  chitValue: {
    wood: 1, metal: 2, cloth: 2, parts: 5, food: 1, water: 1, fuel: 3, junk: 1, chits: 1,
  },
  salvage: {
    junkCost: 3,
    learnChance: 0.35,
    learnEvery: 4,
    learnPool: ['brace_repair', 'temper_barrier'],
    gainPool: [
      { resource: 'wood', amount: 2 },
      { resource: 'metal', amount: 1 },
      { resource: 'cloth', amount: 1 },
      { resource: 'fuel', amount: 1 },
    ],
  },
  recipes: [
    { id: 'bandage', name: 'Bandage', tier: 1, cost: { cloth: 2 }, effect: 'heal', amount: 25, desc: 'Heal 25 health', repeatable: true, learnedBy: 'start' },
    { id: 'field_repair', name: 'Field repair', tier: 2, cost: { metal: 3 }, effect: 'repair30', amount: 30, desc: 'Restore 30 HP to damaged pieces', repeatable: true, learnedBy: 'start' },
    { id: 'harden', name: 'Harden barrier', tier: 3, cost: { metal: 4, cloth: 2 }, effect: 'harden', amount: 1, desc: 'Upgrade the weakest barrier one tier', repeatable: true, learnedBy: 'start' },
    { id: 'brace_repair', name: 'Brace repair', tier: 4, cost: { metal: 5, cloth: 1, parts: 1 }, effect: 'repair30', amount: 45, desc: 'Restore 45 HP to damaged pieces', repeatable: true, learnedBy: 'blueprint' },
    { id: 'temper_barrier', name: 'Temper barrier', tier: 5, cost: { metal: 7, cloth: 3, parts: 2 }, effect: 'harden', amount: 1, desc: 'Upgrade the weakest barrier one tier', repeatable: true, learnedBy: 'blueprint' },
  ],
};

const RESOURCE_SET = new Set(RESOURCE_IDS);

function intOr(v, fallback = 0) {
  const n = Number(v);
  return Number.isFinite(n) ? Math.round(n) : fallback;
}

function clamp(v, lo, hi, fallback = lo) {
  const n = Number(v);
  if (!Number.isFinite(n)) return fallback;
  return Math.max(lo, Math.min(hi, n));
}

function fail(reason, message, extra = {}) {
  return { ok: false, reason, message, ...extra };
}

export function normalizeRecipe(raw) {
  if (!raw || typeof raw !== 'object') return null;
  const id = typeof raw.id === 'string' ? raw.id.trim() : '';
  const name = typeof raw.name === 'string' ? raw.name.trim() : '';
  const tier = intOr(raw.tier, NaN);
  if (!id || !name || !Number.isFinite(tier) || tier < 1 || tier > MAX_TIER) return null;
  const cost = {};
  const rawCost = raw.cost && typeof raw.cost === 'object' ? raw.cost : null;
  if (!rawCost) return null;
  for (const [k, v] of Object.entries(rawCost)) {
    if (!RESOURCE_SET.has(k)) return null;
    const n = intOr(v, 0);
    if (n <= 0) return null;
    cost[k] = n;
  }
  if (!Object.keys(cost).length) return null;
  const effect = typeof raw.effect === 'string' ? raw.effect : '';
  if (!effect) return null;
  const amount = Number.isFinite(Number(raw.amount)) ? Number(raw.amount) : 0;
  if (amount < 0) return null;
  const learnedBy = LEARN_SOURCES.includes(raw.learnedBy) ? raw.learnedBy : 'start';
  return {
    id,
    name,
    tier,
    cost: Object.freeze(cost),
    effect,
    amount,
    desc: typeof raw.desc === 'string' ? raw.desc.slice(0, 160) : '',
    repeatable: raw.repeatable !== false,
    learnedBy,
  };
}

export function normalizeRecipesData(data) {
  const src = data && typeof data === 'object' ? data : EMBEDDED_DATA;
  const chit = {};
  const rawChit = src.chitValue && typeof src.chitValue === 'object' ? src.chitValue : EMBEDDED_DATA.chitValue;
  for (const id of RESOURCE_IDS) {
    const v = Number(rawChit[id]);
    chit[id] = Number.isFinite(v) && v > 0 ? v : (EMBEDDED_DATA.chitValue[id] || 1);
  }
  const s = src.salvage && typeof src.salvage === 'object' ? src.salvage : EMBEDDED_DATA.salvage;
  const fallbackGain = EMBEDDED_DATA.salvage.gainPool;
  const gainPool = (Array.isArray(s.gainPool) ? s.gainPool : fallbackGain)
    .map((g) => {
      if (!g || typeof g !== 'object' || !RESOURCE_SET.has(g.resource)) return null;
      const amount = intOr(g.amount, 0);
      return amount > 0 ? Object.freeze({ resource: g.resource, amount }) : null;
    })
    .filter(Boolean);
  const salvage = Object.freeze({
    junkCost: Math.max(1, intOr(s.junkCost, EMBEDDED_DATA.salvage.junkCost)),
    learnChance: clamp(s.learnChance, 0, 1, EMBEDDED_DATA.salvage.learnChance),
    learnEvery: Math.max(0, intOr(s.learnEvery, EMBEDDED_DATA.salvage.learnEvery)),
    learnPool: Object.freeze((Array.isArray(s.learnPool) ? s.learnPool : EMBEDDED_DATA.salvage.learnPool)
      .filter((id) => typeof id === 'string')),
    gainPool: Object.freeze(gainPool.length ? gainPool : fallbackGain),
  });
  const rawRecipes = Array.isArray(src.recipes) ? src.recipes : EMBEDDED_DATA.recipes;
  const seen = new Set();
  const recipes = [];
  for (const raw of rawRecipes) {
    const rec = normalizeRecipe(raw);
    if (!rec || seen.has(rec.id)) continue;
    seen.add(rec.id);
    recipes.push(Object.freeze(rec));
  }
  if (!recipes.length) {
    for (const raw of EMBEDDED_DATA.recipes) {
      const rec = normalizeRecipe(raw);
      if (rec) recipes.push(Object.freeze(rec));
    }
  }
  return {
    version: intOr(src.version, 1),
    chitValue: Object.freeze(chit),
    salvage,
    recipes: Object.freeze(recipes),
  };
}

const NORMALIZED_DEFAULT = normalizeRecipesData(EMBEDDED_DATA);

export const CHIT_VALUE = NORMALIZED_DEFAULT.chitValue;
export const SALVAGE = NORMALIZED_DEFAULT.salvage;
export const RECIPES = NORMALIZED_DEFAULT.recipes;
export const WORKBENCH_RECIPES = RECIPES;

export function recipeById(id, recipes = RECIPES) {
  return (recipes || RECIPES).find((r) => r.id === id) || null;
}

export function recipesForTier(tier, recipes = RECIPES) {
  const t = clamp(tier, 0, MAX_TIER, 0);
  return (recipes || RECIPES).filter((r) => r.tier <= t);
}

export function allRecipeIds(recipes = RECIPES) {
  return (recipes || RECIPES).map((r) => r.id);
}

export function workbenchTier(pieces, tierOfFn) {
  if (!Array.isArray(pieces)) return 0;
  let best = 0;
  for (const p of pieces) {
    if (!p || typeof p !== 'object' || p.type !== 'workbench') continue;
    if (Number.isFinite(Number(p.hp)) && Number(p.hp) <= 0) continue;
    let tier;
    try {
      tier = typeof tierOfFn === 'function' ? tierOfFn(p) : p.tier;
    } catch (e) {
      tier = p.tier;
    }
    const t = Math.max(1, Math.min(MAX_TIER, intOr(tier, 1)));
    if (t > best) best = t;
  }
  return best;
}

function pieceTier(p) {
  return Math.max(1, Math.min(MAX_TIER, intOr(p && p.tier, 1)));
}

function pieceMaxHp(piece, ctx = {}) {
  const p = piece || {};
  if (Number.isFinite(Number(p.maxHp)) && Number(p.maxHp) > 0) return Math.round(Number(p.maxHp));
  if (typeof ctx.maxHpOf === 'function') {
    try {
      const v = Number(ctx.maxHpOf(p.type, pieceTier(p)));
      if (Number.isFinite(v) && v > 0) return Math.round(v);
    } catch (e) { /* use table */ }
  }
  const base = BASE_PIECE_HP[p.type] || 100;
  return Math.max(1, Math.round(base * TIER_HP_MULT[pieceTier(p) - 1]));
}

function pieceIndex(p, i) {
  return p && Number.isFinite(Number(p.index)) ? Math.round(Number(p.index)) : i;
}

function repairTargets(pieces, ctx) {
  if (!Array.isArray(pieces)) return [];
  const out = [];
  pieces.forEach((p, i) => {
    if (!p || typeof p !== 'object') return;
    const maxHp = pieceMaxHp(p, ctx);
    const hp = Number.isFinite(Number(p.hp)) ? Math.max(0, Math.min(maxHp, Number(p.hp))) : maxHp;
    if (hp < maxHp) out.push({ p, i, hp, maxHp });
  });
  return out;
}

function hardenTargets(pieces, ctx = {}) {
  if (!Array.isArray(pieces)) return [];
  const out = [];
  pieces.forEach((p, i) => {
    if (!p || typeof p !== 'object' || !BARRIER_TYPES.includes(p.type)) return;
    if (Number.isFinite(Number(p.hp)) && Number(p.hp) <= 0) return;
    if (pieceTier(p) >= MAX_TIER) return;
    const maxHp = pieceMaxHp(p, ctx);
    const hp = Number.isFinite(Number(p.hp)) ? Number(p.hp) : maxHp;
    out.push({ p, i, hp, maxHp, tier: pieceTier(p) });
  });
  out.sort((a, b) => (a.hp - b.hp)
    || ((a.hp / a.maxHp) - (b.hp / b.maxHp))
    || (a.i - b.i));
  return out;
}

function missingText(cost, wallet) {
  const w = wallet || {};
  const parts = [];
  for (const [k, v] of Object.entries(cost || {})) {
    const have = Math.max(0, intOr(w[k], 0));
    if (have < v) parts.push((v - have) + ' ' + k);
  }
  return parts.join(', ');
}

function benchTierOf(ctx = {}) {
  if (Number.isFinite(Number(ctx.workbenchTier))) return clamp(ctx.workbenchTier, 0, MAX_TIER, 0);
  return workbenchTier(ctx.pieces, ctx.tierOf);
}

function isLearned(recipe, learned) {
  if (!recipe) return false;
  if (recipe.learnedBy === 'start') return true;
  return Array.isArray(learned) && learned.includes(recipe.id);
}

function _canCraft(recipeId, ctx = {}, recipes = RECIPES) {
  const recipe = recipeById(recipeId, recipes);
  if (!recipe) return fail('unknown-recipe', 'That recipe does not exist');
  if (!ACTIONS.includes(recipe.effect)) return fail('unsupported-effect', recipe.name + ' is not supported yet');
  if (!isLearned(recipe, ctx.learned)) {
    return fail('recipe-locked', 'Find the ' + recipe.name + ' blueprint first (hardware store)', { recipeId: recipe.id });
  }
  const bench = benchTierOf(ctx);
  if (bench < recipe.tier) {
    return fail('workbench-tier', 'Needs an intact Tier ' + recipe.tier + ' workbench', { recipeId: recipe.id });
  }
  const wallet = ctx.wallet && typeof ctx.wallet === 'object' ? ctx.wallet : {};
  const miss = missingText(recipe.cost, wallet);
  if (miss) return fail('missing-resources', recipe.name + ' needs ' + miss, { recipeId: recipe.id, cost: { ...recipe.cost } });
  if (recipe.effect === 'heal') {
    const health = Number.isFinite(Number(ctx.health)) ? Number(ctx.health) : 100;
    if (health >= 100) return fail('health-full', 'Health is already full', { recipeId: recipe.id });
  } else if (recipe.effect === 'repair30' || recipe.effect === 'repair') {
    if (!repairTargets(ctx.pieces, ctx).length) {
      return fail('no-damage', 'No damaged pieces', { recipeId: recipe.id });
    }
  } else if (recipe.effect === 'harden' || recipe.effect === 'upgrade') {
    if (!hardenTargets(ctx.pieces, ctx).length) {
      return fail('no-barrier', 'No barrier can be hardened', { recipeId: recipe.id });
    }
  }
  return { ok: true, recipe, cost: { ...recipe.cost } };
}

function _craft(recipeId, ctx = {}, recipes = RECIPES) {
  const check = _canCraft(recipeId, ctx, recipes);
  if (!check.ok) return check;
  const recipe = check.recipe;
  const cost = check.cost;
  const walletDelta = {};
  const events = [];
  for (const [k, v] of Object.entries(cost)) {
    walletDelta[k] = -v;
    events.push({ type: 'resource:spent', resource: k, amount: v, source: recipe.id });
  }
  let healthDelta = 0;
  const pieceOps = [];
  let result = { effect: recipe.effect, amount: recipe.amount };
  if (recipe.effect === 'heal') {
    const health = Number.isFinite(Number(ctx.health)) ? Number(ctx.health) : 100;
    const actual = Math.max(0, Math.min(recipe.amount, 100 - health));
    healthDelta = actual;
    result = { effect: 'heal', amount: actual, healthBefore: health, healthAfter: health + actual };
  } else if (recipe.effect === 'repair30' || recipe.effect === 'repair') {
    const targets = repairTargets(ctx.pieces, ctx);
    let total = 0;
    for (const { p, i, hp, maxHp } of targets) {
      const nextHp = Math.max(0, Math.min(maxHp, Math.round(hp + recipe.amount)));
      const gain = nextHp - hp;
      if (gain <= 0) continue;
      total += gain;
      pieceOps.push({
        kind: 'repair', index: pieceIndex(p, i), type: p.type,
        hp: nextHp, maxHp, amount: gain, fromHp: hp,
      });
    }
    result = { effect: 'repair', amount: total, pieces: pieceOps.length, perPiece: recipe.amount };
  } else if (recipe.effect === 'harden' || recipe.effect === 'upgrade') {
    const target = hardenTargets(ctx.pieces, ctx)[0];
    if (!target) return fail('no-barrier', 'No barrier can be hardened', { recipeId: recipe.id });
    const { p, i, hp: oldHp, tier: fromTier } = target;
    const tier = Math.min(MAX_TIER, fromTier + 1);
    const oldMax = pieceMaxHp(p, ctx);
    const nextMax = Math.max(1, Math.round(oldMax * (TIER_HP_MULT[tier - 1] / TIER_HP_MULT[fromTier - 1])));
    const nextHp = Math.max(1, Math.min(nextMax, Math.round((oldHp / Math.max(1, oldMax)) * nextMax)));
    pieceOps.push({
      kind: 'upgrade', index: pieceIndex(p, i), type: p.type,
      tier, fromTier, hp: nextHp, maxHp: nextMax, amount: tier - fromTier,
    });
    result = { effect: 'upgrade', amount: 1, fromTier, tier, index: pieceIndex(p, i), type: p.type };
  }
  events.push({ type: 'economy:crafted', recipeId: recipe.id, cost: { ...cost }, result });
  return {
    ok: true,
    recipeId: recipe.id,
    name: recipe.name,
    cost,
    walletDelta,
    pieceOps,
    healthDelta,
    result,
    events,
  };
}

export function canCraft(recipeId, ctx = {}) {
  return _canCraft(recipeId, ctx, RECIPES);
}

export function craft(recipeId, ctx = {}) {
  return _craft(recipeId, ctx, RECIPES);
}

export function availableRecipes(input = {}) {
  const recipes = Array.isArray(input.recipes) ? input.recipes : RECIPES;
  const learned = Array.isArray(input.learned) ? input.learned : [];
  const wallet = input.wallet && typeof input.wallet === 'object' ? input.wallet : {};
  const bench = Number.isFinite(Number(input.workbenchTier))
    ? clamp(input.workbenchTier, 0, MAX_TIER, 0)
    : workbenchTier(input.pieces, input.tierOf);
  return recipes.map((recipe) => {
    let locked = false;
    let reason = null;
    let message = '';
    if (!isLearned(recipe, learned)) {
      locked = true; reason = 'recipe-locked';
      message = 'Find the ' + recipe.name + ' blueprint first (hardware store)';
    } else if (bench < recipe.tier) {
      locked = true; reason = 'workbench-tier';
      message = 'Needs an intact Tier ' + recipe.tier + ' workbench';
    } else {
      const miss = missingText(recipe.cost, wallet);
      if (miss) { locked = true; reason = 'missing-resources'; message = 'Needs ' + miss; }
    }
    return {
      ...recipe,
      cost: { ...recipe.cost },
      locked,
      reason,
      message,
    };
  });
}

function resourceValue(bundle, chitValue = CHIT_VALUE) {
  let total = 0;
  for (const [k, v] of Object.entries(bundle || {})) total += (Number(chitValue[k]) || 0) * (Number(v) || 0);
  return total;
}

function learnPoolFor(recipes, learned) {
  const pool = SALVAGE.learnPool.length
    ? SALVAGE.learnPool.filter((id) => recipeById(id, recipes))
    : recipes.filter((r) => r.learnedBy === 'salvage' || r.learnedBy === 'blueprint').map((r) => r.id);
  return pool.filter((id) => !Array.isArray(learned) || !learned.includes(id));
}

export function scrapJunk(opts = {}) {
  const recipes = Array.isArray(opts.recipes) && opts.recipes.length ? opts.recipes : RECIPES;
  const junk = intOr(opts.junk !== undefined ? opts.junk : (opts.wallet && opts.wallet.junk), 0);
  const cost = SALVAGE.junkCost;
  if (junk < cost) return fail('not-enough-junk', 'Need ' + cost + ' junk to scrap');
  const learned = Array.isArray(opts.learned) ? opts.learned.filter((id) => typeof id === 'string') : [];
  const salvaged = intOr(opts.salvaged, 0);
  const rng = opts.rng && typeof opts.rng.pick === 'function' && typeof opts.rng.chance === 'function'
    ? opts.rng
    : makeRng(0x51a7e);
  const inputValue = cost * (CHIT_VALUE.junk || 1);
  const pool = SALVAGE.gainPool.filter((g) => resourceValue({ [g.resource]: g.amount }) <= inputValue);
  const choice = pool.length ? rng.pick(pool) : { resource: 'wood', amount: 2 };
  const gained = { [choice.resource]: choice.amount };
  const newLearned = [];
  const poolIds = learnPoolFor(recipes, learned);
  if (poolIds.length) {
    const guaranteed = SALVAGE.learnEvery > 0 && ((salvaged + 1) % SALVAGE.learnEvery === 0);
    if (guaranteed || rng.chance(SALVAGE.learnChance)) {
      const id = rng.pick(poolIds);
      if (id) newLearned.push(id);
    }
  }
  const events = [
    { type: 'salvage:done', consumed: { junk: cost }, gained: { ...gained }, learned: [...newLearned] },
  ];
  for (const id of newLearned) events.push({ type: 'recipe:learned', recipeId: id, source: 'salvage' });
  return {
    ok: true,
    consumed: { junk: cost },
    gained,
    learned: newLearned,
    walletDelta: { junk: -cost, [choice.resource]: choice.amount },
    message: 'Scrapped ' + cost + ' junk: +' + choice.amount + ' ' + choice.resource
      + (newLearned.length ? ' · learned ' + (recipeById(newLearned[0], recipes) || {}).name : ''),
    events,
  };
}

export function salvage(ctx = {}) {
  return scrapJunk(ctx);
}

export function sellPrice(resource) {
  return Number.isFinite(Number(CHIT_VALUE[resource])) ? Number(CHIT_VALUE[resource]) : 0;
}

export function sellToChits({ wallet, resource, amount } = {}) {
  if (!RESOURCE_SET.has(resource) || resource === 'chits') {
    return fail('unknown-resource', 'That resource cannot be sold');
  }
  const price = sellPrice(resource);
  if (!(price > 0)) return fail('no-value', 'That resource has no chit value');
  const have = Math.max(0, intOr(wallet && wallet[resource], 0));
  const n = Math.max(1, intOr(amount, 1));
  if (have < n) return fail('not-enough-resource', 'Not enough ' + resource + ' to sell', { have, wanted: n });
  const gain = price * n;
  const events = [{ type: 'chits:changed', amount: gain, delta: gain, source: 'sell:' + resource }];
  events.push({ type: 'resource:spent', resource, amount: n, source: 'sell' });
  return {
    ok: true,
    cost: { [resource]: n },
    gain: { chits: gain },
    walletDelta: { [resource]: -n, chits: gain },
    message: 'Sold ' + n + ' ' + resource + ' for ' + gain + ' chits',
    events,
  };
}

export function progression(state = {}) {
  const wallet = state.wallet && typeof state.wallet === 'object' ? state.wallet : {};
  const learned = new Set(Array.isArray(state.learned) ? state.learned : []);
  const known = RECIPES.filter((r) => learned.has(r.id)).length;
  const crafted = typeof state.crafted === 'object' && state.crafted
    ? Object.values(state.crafted).reduce((s, v) => s + Math.max(0, intOr(v, 0)), 0)
    : Math.max(0, intOr(state.crafted, 0));
  const bench = Number.isFinite(Number(state.workbenchTier))
    ? clamp(state.workbenchTier, 0, MAX_TIER, 0)
    : workbenchTier(state.pieces, state.tierOf);
  const walletValue = Math.round(RESOURCE_IDS.reduce((s, k) => s + Math.max(0, intOr(wallet[k], 0)) * sellPrice(k), 0) * 100) / 100;
  return {
    day: Math.max(1, intOr(state.day, 1)),
    recipesKnown: known,
    recipesTotal: RECIPES.length,
    workbenchTier: bench,
    baseTier: state.baseTier == null ? null : state.baseTier,
    chits: Math.max(0, intOr(wallet.chits, 0)),
    crafted,
    salvaged: Math.max(0, intOr(state.salvaged, 0)),
    survivedRaids: Math.max(0, intOr(state.survivedRaids, 0)),
    walletValue,
  };
}

function auditCostAndLoop(recipes) {
  const violations = [];
  for (const r of recipes) {
    const costValue = resourceValue(r.cost);
    if (!(costValue > 0)) violations.push('recipe ' + r.id + ' has zero resource cost');
    if (r.outputs && typeof r.outputs === 'object') {
      const outValue = resourceValue(r.outputs);
      if (outValue >= costValue) violations.push('recipe ' + r.id + ' is net-positive');
    }
  }
  if (SALVAGE.junkCost > 0) {
    const inputValue = SALVAGE.junkCost * sellPrice('junk');
    for (const g of SALVAGE.gainPool) {
      if (resourceValue({ [g.resource]: g.amount }) > inputValue) {
        violations.push('salvage gain ' + g.resource + ':' + g.amount + ' exceeds junk input value');
      }
    }
  }
  return violations;
}

export function auditState(state = {}) {
  const violations = auditCostAndLoop(RECIPES);
  const mapNames = ['wallet', 'haul', 'stash'];
  for (const name of mapNames) {
    const map = state[name];
    if (!map || typeof map !== 'object') continue;
    for (const [k, v] of Object.entries(map)) {
      if (!RESOURCE_SET.has(k)) { violations.push(name + ' has unknown resource ' + k); continue; }
      const n = Number(v);
      if (!Number.isFinite(n)) violations.push(name + '.' + k + ' is not finite');
      else if (n < 0) violations.push(name + '.' + k + ' is negative');
      else if (n > MAX_STACK) violations.push(name + '.' + k + ' is over cap');
      else if (Math.round(n) !== n) violations.push(name + '.' + k + ' is not an integer');
    }
  }
  const validIds = new Set(RECIPES.map((r) => r.id));
  if (Array.isArray(state.learned)) {
    for (const id of state.learned) if (!validIds.has(id)) violations.push('unknown learned recipe ' + id);
  }
  if (state.crafted && typeof state.crafted === 'object') {
    for (const [id, v] of Object.entries(state.crafted)) {
      if (!validIds.has(id)) violations.push('unknown crafted recipe ' + id);
      if (!Number.isFinite(Number(v)) || Number(v) < 0) violations.push('crafted.' + id + ' is invalid');
    }
  }
  if (state.salvaged !== undefined) {
    const n = Number(state.salvaged);
    if (!Number.isFinite(n) || n < 0) violations.push('salvaged is invalid');
  }
  return { ok: violations.length === 0, violations };
}

export function serialize(state = {}) {
  const recipes = RECIPES;
  const validIds = new Set(recipes.map((r) => r.id));
  const learned = [...new Set((Array.isArray(state.learned) ? state.learned : []).filter((id) => validIds.has(id)))];
  const crafted = {};
  for (const [id, v] of Object.entries(state.crafted && typeof state.crafted === 'object' ? state.crafted : {})) {
    if (validIds.has(id)) crafted[id] = Math.max(0, intOr(v, 0));
  }
  return { version: 2, learned, crafted, salvaged: Math.max(0, intOr(state.salvaged, 0)) };
}

export function load(slice) {
  const src = slice && typeof slice === 'object' ? slice : {};
  const validIds = new Set(RECIPES.map((r) => r.id));
  const start = RECIPES.filter((r) => r.learnedBy === 'start').map((r) => r.id);
  const learned = [...new Set([...start, ...(Array.isArray(src.learned) ? src.learned : [])].filter((id) => validIds.has(id)))];
  const crafted = {};
  for (const [id, v] of Object.entries(src.crafted && typeof src.crafted === 'object' ? src.crafted : {})) {
    if (validIds.has(id)) crafted[id] = Math.max(0, intOr(v, 0));
  }
  return { version: 2, learned, crafted, salvaged: Math.max(0, intOr(src.salvaged, 0)) };
}

export function createEconomy(opts = {}) {
  const data = opts.recipesData ? normalizeRecipesData(opts.recipesData) : NORMALIZED_DEFAULT;
  const recipes = Array.isArray(opts.recipes) ? opts.recipes.map(normalizeRecipe).filter(Boolean) : data.recipes;
  const seed = Number.isFinite(Number(opts.seed)) ? Number(opts.seed) : 0x1a2b3c4d;
  const onEvent = typeof opts.onEvent === 'function' ? opts.onEvent : null;
  let state = {
    version: 2,
    learned: recipes.filter((r) => r.learnedBy === 'start').map((r) => r.id),
    crafted: {},
    salvaged: 0,
  };
  const emit = (events) => {
    if (!onEvent) return;
    for (const ev of events || []) {
      try { onEvent(ev.type, ev); } catch (e) { /* callback errors do not break economy */ }
    }
  };
  const mergedCtx = (ctx = {}) => ({
    ...ctx,
    learned: Array.isArray(ctx.learned) ? ctx.learned : state.learned,
  });
  return {
    recipes,
    canCraft(recipeId, ctx = {}) {
      return _canCraft(recipeId, mergedCtx(ctx), recipes);
    },
    craft(recipeId, ctx = {}) {
      const res = _craft(recipeId, mergedCtx(ctx), recipes);
      if (res.ok) {
        state.crafted[recipeId] = (state.crafted[recipeId] || 0) + 1;
        emit(res.events);
      }
      return res;
    },
    availableRecipes(ctx = {}) {
      return availableRecipes({ ...ctx, recipes, learned: Array.isArray(ctx.learned) ? ctx.learned : state.learned });
    },
    salvage(ctx = {}) {
      const rng = ctx.rng || streamRng(seed, 'salvage', state.salvaged);
      const res = scrapJunk({
        ...ctx,
        rng,
        learned: state.learned,
        salvaged: state.salvaged,
        recipes,
      });
      if (res.ok) {
        state.salvaged += 1;
        for (const id of res.learned) if (!state.learned.includes(id)) state.learned.push(id);
        emit(res.events);
      }
      return res;
    },
    scrapJunk(ctx = {}) { return this.salvage(ctx); },
    sellToChits(args = {}) {
      const res = sellToChits(args);
      if (res.ok) emit(res.events);
      return res;
    },
    progression(extra = {}) {
      return progression({ ...state, ...extra });
    },
    auditState(extra = {}) {
      return auditState({ ...state, ...extra });
    },
    state() {
      return { learned: [...state.learned], crafted: { ...state.crafted }, salvaged: state.salvaged };
    },
    serialize() { return serialize(state); },
    load(slice) { state = load(slice); return { ok: true, state: this.state() }; },
  };
}
