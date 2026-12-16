#!/usr/bin/env node
// Headless 30-day economy simulation: 6 archetypes, seeded PRNG only.
// Usage: node tools/economy_sim.mjs [--days 30] [--json] [--seed 123456789]
// Imports pure modules/data only (no DOM, no THREE, no network).

import fs from 'node:fs';
import { RESOURCE_IDS } from '../web/ids.js';
import { makeRng, streamRng } from '../web/prng.js';
import {
  CHIT_VALUE, SALVAGE, MAX_STACK, WORKBENCH_TIERS,
  normalizeRecipesData, createEconomy, auditState, progression, sellPrice,
} from '../web/economy.js';

const recipeUrl = new URL('../data/game/recipes.json', import.meta.url);
const lootUrl = new URL('../data/game/loot_tables.json', import.meta.url);
const DEFAULT_SEED = 0x1a2b3c4d;
const START_WALLET = Object.freeze({ wood: 10, metal: 2, cloth: 6, parts: 0, food: 0, water: 0, fuel: 0, junk: 0, chits: 0 });
const ARCHETYPES = ['builder', 'hoarder', 'scavenger', 'raider', 'trader', 'minimalist'];
const RARITIES = ['common', 'uncommon', 'rare', 'legendary'];

function parseArgs(argv) {
  const out = { days: 30, json: false, seed: DEFAULT_SEED };
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a === '--json') out.json = true;
    else if (a === '--days') out.days = Math.max(1, Math.round(Number(argv[++i]) || 30));
    else if (a === '--seed') out.seed = (Number(argv[++i]) || DEFAULT_SEED) >>> 0;
  }
  return out;
}

function addWallet(wallet, delta) {
  for (const [k, v] of Object.entries(delta || {})) {
    if (!RESOURCE_IDS.includes(k)) continue;
    const n = Number(v) || 0;
    if (n >= 0) wallet[k] = Math.min(MAX_STACK, (wallet[k] || 0) + Math.round(n));
    else wallet[k] = Math.max(0, (wallet[k] || 0) + Math.round(n));
  }
}

function walletValue(wallet) {
  return Math.round(RESOURCE_IDS.reduce((s, k) => s + Math.max(0, wallet[k] || 0) * sellPrice(k), 0) * 100) / 100;
}

function initialPieces(archetype) {
  const p = (type, tier, hpMul = 1) => {
    const base = type === 'wall' ? 100 : type === 'gate' || type === 'door' ? 120 : type === 'fence' ? 80 : 100;
    const mult = [1, 1.5, 2, 2.5, 3][tier - 1];
    const maxHp = Math.round(base * mult);
    return { type, tier, maxHp, hp: Math.round(maxHp * hpMul), index: 0 };
  };
  const list = {
    builder: [p('wall', 1), p('gate', 1), p('fence', 1)],
    hoarder: [p('wall', 2), p('gate', 2), p('fence', 1)],
    scavenger: [p('wall', 1), p('fence', 2)],
    raider: [p('wall', 3), p('gate', 2), p('door', 2), p('fence', 2)],
    trader: [p('wall', 1), p('gate', 2)],
    minimalist: [p('fence', 1)],
  }[archetype] || [];
  list.forEach((x, i) => { x.index = i; });
  return list;
}

const PROFILE = {
  builder: {
    benchStart: 1, benchUpgradeDays: [4, 9, 14, 19], raidEvery: 3,
    income: { wood: 8, metal: 2, cloth: 1, food: 1, water: 1, junk: 2 },
    repairAt: 0.82, hardenAt: 0.72, salvage: true, sell: 0.15, repairRecipe: 'field_repair',
  },
  hoarder: {
    benchStart: 2, benchUpgradeDays: [12, 22], raidEvery: 3,
    income: { wood: 4, metal: 1, cloth: 1, parts: 1, food: 1, water: 1, fuel: 1, junk: 2 },
    repairAt: 0.55, hardenAt: 0.9, salvage: true, sell: 0.05, repairRecipe: 'field_repair',
  },
  scavenger: {
    benchStart: 2, benchUpgradeDays: [8, 16, 24], raidEvery: 3,
    income: { wood: 3, metal: 1, cloth: 1, parts: 1, food: 1, water: 1, fuel: 1, junk: 4 },
    repairAt: 0.75, hardenAt: 0.85, salvage: true, sell: 0.12, repairRecipe: 'field_repair',
  },
  raider: {
    benchStart: 3, benchUpgradeDays: [10, 20], raidEvery: 2,
    income: { wood: 4, metal: 3, cloth: 1, parts: 1, food: 1, water: 1, fuel: 1, junk: 2 },
    repairAt: 0.8, hardenAt: 0.45, salvage: true, sell: 0.1, repairRecipe: 'field_repair',
  },
  trader: {
    benchStart: 2, benchUpgradeDays: [11, 21], raidEvery: 3,
    income: { wood: 4, metal: 2, cloth: 2, parts: 1, food: 1, water: 1, fuel: 1, junk: 1 },
    repairAt: 0.7, hardenAt: 0.8, salvage: true, sell: 0.55, repairRecipe: 'field_repair',
  },
  minimalist: {
    benchStart: 1, benchUpgradeDays: [15], raidEvery: 3,
    income: { wood: 2, metal: 1, cloth: 1, food: 1, water: 1, junk: 1 },
    repairAt: 0.45, hardenAt: 0.98, salvage: false, sell: 0.0, repairRecipe: 'field_repair',
  },
};

function upgradeCostFor(nextTier) {
  return { wood: 4 * nextTier, metal: 2 * nextTier };
}

function damagedPieces(pieces) {
  return pieces.filter((p) => p.hp < p.maxHp);
}

function applyPieceOps(pieces, ops) {
  let repairs = 0;
  for (const op of ops || []) {
    const p = pieces.find((x) => x.index === op.index);
    if (!p) continue;
    if (op.kind === 'repair') {
      const before = p.hp;
      p.hp = Math.max(0, Math.min(p.maxHp, op.hp));
      if (p.hp > before) repairs += 1;
    } else if (op.kind === 'upgrade') {
      p.tier = op.tier;
      p.maxHp = op.maxHp;
      p.hp = op.hp;
    }
  }
  return repairs;
}

function runArchetype(archetype, days, seed, recipesData) {
  const prof = PROFILE[archetype];
  const wallet = { ...START_WALLET };
  let pieces = initialPieces(archetype);
  let benchTier = prof.benchStart;
  let health = 100;
  const eco = createEconomy({ recipesData, seed });
  let learned = [...eco.state().learned];
  let crafted = 0;
  let repairs = 0;
  let raidsSurvived = 0;
  let raidsFaced = 0;
  let salvages = 0;
  let sold = 0;
  let resourcesGained = 0;
  let resourcesSpent = 0;
  let maxWallet = 0;
  let itemsCrafted = {};
  const fun = { learnEvents: 0, hardenCrafts: 0, repairCrafts: 0, healCrafts: 0, trades: 0 };

  for (let day = 1; day <= days; day++) {
    const rng = streamRng(seed, 'sim', archetype, day);
    // Loot / forage yield for the day.
    const yieldBundle = {};
    for (const [res, base] of Object.entries(prof.income)) {
      const n = Math.max(0, base + (rng.chance(0.35) ? 1 : 0));
      if (n > 0) yieldBundle[res] = n;
    }
    if (rng.chance(0.12)) yieldBundle.parts = (yieldBundle.parts || 0) + 1;
    addWallet(wallet, yieldBundle);
    resourcesGained += Object.values(yieldBundle).reduce((s, v) => s + v, 0);

    // Workbench progression: spend resources on selected days when affordable.
    if (prof.benchUpgradeDays.includes(day) && benchTier < 5) {
      const cost = upgradeCostFor(benchTier + 1);
      if (RESOURCE_IDS.every((k) => (wallet[k] || 0) >= (cost[k] || 0))) {
        addWallet(wallet, Object.fromEntries(Object.entries(cost).map(([k, v]) => [k, -v])));
        resourcesSpent += Object.values(cost).reduce((s, v) => s + v, 0);
        benchTier += 1;
      }
    }

    // Raid night: damage a barrier and steal a bounded share of one resource.
    if (day % prof.raidEvery === 0) {
      raidsFaced += 1;
      const barrier = pieces[rng.int(pieces.length)];
      const dmg = 18 + rng.int(20) + Math.floor(day / 4);
      if (barrier) barrier.hp = Math.max(0, barrier.hp - dmg);
      const candidates = RESOURCE_IDS.filter((k) => k !== 'chits' && (wallet[k] || 0) > 0);
      if (candidates.length) {
        const res = rng.pick(candidates);
        const steal = Math.min(wallet[res], Math.max(1, Math.floor(wallet[res] * 0.12)));
        wallet[res] -= steal;
      }
      health = Math.max(25, health - (6 + rng.int(12)));
      raidsSurvived += 1;
    }

    // Salvage junk (learn-by-scrapping is seeded and bounded to one per call).
    if (prof.salvage && (wallet.junk || 0) >= SALVAGE.junkCost) {
      const beforeLearned = learned.length;
      const sr = eco.salvage({ junk: wallet.junk, wallet, rng: rng.fork('salvage') });
      if (sr.ok) {
        addWallet(wallet, sr.walletDelta);
        resourcesGained += Object.values(sr.gained).reduce((s, v) => s + v, 0);
        resourcesSpent += SALVAGE.junkCost;
        salvages += 1;
        learned = eco.state().learned;
        if (learned.length > beforeLearned) fun.learnEvents += 1;
      }
    }

    // Craft: heal, repair, harden, and newly learned recipes when useful.
    const tryCraft = (id) => {
      const res = eco.craft(id, { wallet, pieces, health, workbenchTier: benchTier });
      if (!res.ok) return false;
      addWallet(wallet, res.walletDelta);
      const costCount = Object.values(res.cost || {}).reduce((s, v) => s + v, 0);
      resourcesSpent += costCount;
      itemsCrafted[id] = (itemsCrafted[id] || 0) + 1;
      crafted += 1;
      if (res.pieceOps && res.pieceOps.length) {
        repairs += applyPieceOps(pieces, res.pieceOps);
        const isUpgrade = res.pieceOps.some((op) => op.kind === 'upgrade');
        if (isUpgrade) fun.hardenCrafts += 1;
        else fun.repairCrafts += 1;
      }
      if (res.healthDelta) {
        health = Math.min(100, health + res.healthDelta);
        fun.healCrafts += 1;
      }
      learned = eco.state().learned;
      return true;
    };

    if (health < 80 && tryCraft('bandage')) { /* healed */ }
    if (damagedPieces(pieces).some((p) => p.hp / p.maxHp < prof.repairAt)) {
      if (learned.includes('brace_repair') && benchTier >= 4) tryCraft('brace_repair');
      else tryCraft(prof.repairRecipe);
    }
    const weakest = pieces.filter((p) => p.hp > 0 && p.tier < 5).sort((a, b) => (a.hp / a.maxHp) - (b.hp / b.maxHp))[0];
    if (weakest && weakest.hp / weakest.maxHp < prof.hardenAt && benchTier >= 3) {
      if (learned.includes('temper_barrier') && benchTier >= 5) tryCraft('temper_barrier');
      else tryCraft('harden');
    }
    // Second pass: spend leftover resources on repair/harden if still possible and desired.
    if (damagedPieces(pieces).some((p) => p.hp / p.maxHp < prof.repairAt)) {
      if (learned.includes('brace_repair') && benchTier >= 4) tryCraft('brace_repair');
      else tryCraft(prof.repairRecipe);
    }
    if (weakest && weakest.hp > 0 && weakest.tier < 5 && weakest.hp / weakest.maxHp < prof.hardenAt && benchTier >= 3) {
      if (learned.includes('temper_barrier') && benchTier >= 5) tryCraft('temper_barrier');
      else tryCraft('harden');
    }

    // Trader sells a bounded share of surplus for chits.
    if (prof.sell > 0) {
      for (const res of ['wood', 'metal', 'cloth', 'parts', 'fuel']) {
        const have = wallet[res] || 0;
        const amount = Math.floor(have * prof.sell);
        if (amount < 2) continue;
        const sr = eco.sellToChits({ wallet, resource: res, amount });
        if (sr.ok) {
          addWallet(wallet, sr.walletDelta);
          resourcesSpent += amount;
          sold += amount;
          fun.trades += 1;
        }
      }
    }

    // Cleanup: keep counts finite/sane; record max wallet.
    for (const k of RESOURCE_IDS) {
      if (!Number.isFinite(wallet[k])) wallet[k] = 0;
      if (wallet[k] < 0) wallet[k] = 0;
      if (wallet[k] > MAX_STACK) wallet[k] = MAX_STACK;
    }
    const v = walletValue(wallet);
    if (v > maxWallet) maxWallet = v;
  }

  const state = eco.serialize();
  const audit = auditState({ ...state, wallet });
  const prog = progression({ ...state, wallet, day: days, workbenchTier: benchTier, survivedRaids: raidsSurvived });
  const ending = prog.walletValue >= 600 ? 'thriving' : prog.walletValue >= 300 ? 'stable' : 'scraping';
  return {
    archetype,
    ok: audit.ok,
    daysCompleted: days,
    wallet,
    walletValue: prog.walletValue,
    maxWallet,
    workbenchTier: benchTier,
    health,
    pieces: pieces.map((p) => ({ type: p.type, tier: p.tier, hp: p.hp, maxHp: p.maxHp })),
    learned: state.learned,
    crafted: state.crafted,
    itemsCrafted,
    craftedTotal: state.crafted ? Object.values(state.crafted).reduce((s, n) => s + n, 0) : crafted,
    salvaged: state.salvaged,
    resourcesGained,
    resourcesSpent,
    repairs,
    raidsSurvived,
    raidsFaced,
    sold,
    chits: wallet.chits || 0,
    ending,
    fun,
    progression: prog,
    audit,
  };
}

function checkOddsData(path) {
  if (!fs.existsSync(path)) return { checked: false, note: 'data/game/loot_tables.json not present yet' };
  try {
    const data = JSON.parse(fs.readFileSync(path, 'utf8'));
    const candidates = [];
    const visit = (node, depth = 0) => {
      if (!node || typeof node !== 'object' || depth > 6) return;
      if (Array.isArray(node)) { for (const x of node) visit(x, depth + 1); return; }
      const keys = Object.keys(node);
      if (RARITIES.every((r) => keys.includes(r) && Number.isFinite(Number(node[r])))) {
        candidates.push(Object.fromEntries(RARITIES.map((r) => [r, Number(node[r])])));
      }
      for (const v of Object.values(node)) visit(v, depth + 1);
    };
    visit(data);
    for (const c of candidates) {
      const sum = RARITIES.reduce((s, r) => s + c[r], 0);
      if (Math.abs(sum - 1) <= 0.011 || Math.abs(sum - 100) <= 0.11) {
        return { checked: true, ok: true, note: 'rarity odds sum to ' + sum };
      }
    }
    return { checked: true, ok: false, note: 'no 4-rarity odds map summing to 1.0/100 found' };
  } catch (e) {
    return { checked: true, ok: false, note: 'loot_tables.json invalid JSON' };
  }
}

function checkRecipeData(recipesData) {
  const failures = [];
  const ids = new Set();
  const tiers = new Set();
  for (const r of recipesData.recipes) {
    if (ids.has(r.id)) failures.push('duplicate recipe ' + r.id);
    ids.add(r.id);
    tiers.add(r.tier);
    if (!(r.cost && Object.keys(r.cost).length)) failures.push('recipe ' + r.id + ' has no cost');
    for (const [k, v] of Object.entries(r.cost || {})) {
      if (!RESOURCE_IDS.includes(k)) failures.push('recipe ' + r.id + ' uses unknown resource ' + k);
      if (!Number.isInteger(v) || v <= 0) failures.push('recipe ' + r.id + ' has bad cost ' + k);
    }
  }
  for (const t of WORKBENCH_TIERS) if (!tiers.has(t)) failures.push('no recipe for workbench tier ' + t);
  for (const id of ['bandage', 'field_repair', 'harden']) if (!ids.has(id)) failures.push('missing base recipe ' + id);
  for (const g of SALVAGE.gainPool) {
    const value = (CHIT_VALUE[g.resource] || 0) * g.amount;
    if (value > SALVAGE.junkCost * (CHIT_VALUE.junk || 1)) failures.push('salvage gain exceeds junk value: ' + g.resource);
  }
  return failures;
}

// Night raid model: one gate (120 hp), one wall (100 hp) and one trap. The
// raiders hit the weakest barrier (the wall) for the whole night window.
const NIGHT_RAID_CANDIDATES = [
  { id: 'baseline', label: 'Current: 2 raiders, 6 dmg, 1.25 s', firstOne: false, baseHit: 6, interval: 1.25, gateHp: 120, wallHp: 100 },
  { id: 'gate_hp_240', label: 'Gate hp 240 only', firstOne: false, baseHit: 6, interval: 1.25, gateHp: 240, wallHp: 100 },
  { id: 'damage_3', label: 'Raider damage 3 only', firstOne: false, baseHit: 3, interval: 1.25, gateHp: 120, wallHp: 100 },
  { id: 'cadence_2_5', label: 'Cadence 2.5 s only', firstOne: false, baseHit: 6, interval: 2.5, gateHp: 120, wallHp: 100 },
  { id: 'first_one', label: 'First night one raider only', firstOne: true, baseHit: 6, interval: 1.25, gateHp: 120, wallHp: 100 },
  { id: 'first_one_damage_3', label: 'First night one + damage 3', firstOne: true, baseHit: 3, interval: 1.25, gateHp: 120, wallHp: 100 },
  { id: 'first_one_cadence_2_5', label: 'First night one + cadence 2.5 s', firstOne: true, baseHit: 6, interval: 2.5, gateHp: 120, wallHp: 100 },
  { id: 'chosen', label: 'First night one + damage 3 + cadence 2.5 s', firstOne: true, baseHit: 3, interval: 2.5, gateHp: 120, wallHp: 100 },
];

function nightLengthForDay(day) {
  return day <= 1 ? 48 : day <= 4 ? 42 : 24; // 20% of the 240 / 210 / 120 s day
}

function raidModel(cfg, day) {
  const nightSeconds = nightLengthForDay(day);
  const walkSeconds = 6.0;
  const attackSeconds = Math.max(0, nightSeconds - walkSeconds - 0.25);
  const wave = cfg.firstOne && day <= 2 ? 1 : Math.min(4, 2 + Math.floor((Math.max(2, day) - 2) / 3));
  const hitDamage = cfg.baseHit + Math.min(3, Math.floor((Math.max(2, day) - 2) / 3));
  const hitsPerRaider = attackSeconds > 0 ? 1 + Math.floor(attackSeconds / cfg.interval) : 0;
  const totalDamage = wave * hitsPerRaider * hitDamage;
  const target = cfg.wallHp <= cfg.gateHp ? 'wall' : 'gate';
  const targetHp = target === 'wall' ? cfg.wallHp : cfg.gateHp;
  const left = targetHp - totalDamage;
  return {
    day, nightSeconds, attackSeconds: +attackSeconds.toFixed(1), wave, hitDamage, interval: cfg.interval,
    hitsPerRaider, totalDamage, target, targetHp,
    gateLeft: target === 'gate' ? Math.max(0, left) : cfg.gateHp,
    wallLeft: target === 'wall' ? Math.max(0, left) : cfg.wallHp,
    held: left > 0, outcome: left > 0 ? 'held' : 'breach',
  };
}

function nightRaidReport() {
  const candidates = NIGHT_RAID_CANDIDATES.map((cfg) => {
    const night1 = raidModel(cfg, 2);
    const night3 = raidModel(cfg, 3);
    const night10 = raidModel(cfg, 10);
    const night10Tier3 = raidModel({ ...cfg, gateHp: 240, wallHp: 200 }, 10); // both pieces tier 3
    return {
      id: cfg.id, label: cfg.label, night1, night3, night10, night10Tier3,
      pass: night1.held && night3.held && night10Tier3.held,
    };
  });
  const chosen = candidates.find((c) => c.pass) || null;
  const chosenCfg = NIGHT_RAID_CANDIDATES.find((c) => chosen && c.id === chosen.id) || null;
  const outcomes = {};
  if (chosenCfg) {
    for (const [key, day] of [['night-1', 2], ['night-3', 3], ['night-10', 10]]) {
      const o = raidModel(chosenCfg, day);
      const tier3 = raidModel({ ...chosenCfg, gateHp: 240, wallHp: 200 }, day); // both pieces tier 3
      outcomes[key] = { ...o, wallTier3Left: tier3.wallLeft, wallTier3Held: tier3.held };
    }
  }
  return {
    referenceBuild: { gateHp: 120, wallHp: 100, trap: 'one trap on the wall' },
    candidates, chosen: chosen ? chosen.id : null, outcomes,
  };
}

function main() {
  const args = parseArgs(process.argv.slice(2));
  let recipesData;
  try {
    recipesData = normalizeRecipesData(JSON.parse(fs.readFileSync(recipeUrl, 'utf8')));
  } catch (e) {
    console.error('economy_sim: could not read data/game/recipes.json:', e.message);
    process.exit(1);
  }
  const results = {};
  const failures = [];
  const recipeFailures = checkRecipeData(recipesData);
  failures.push(...recipeFailures.map((f) => 'recipe: ' + f));
  for (const arch of ARCHETYPES) {
    try {
      const r = runArchetype(arch, args.days, args.seed, recipesData);
      results[arch] = r;
      if (!r.ok) failures.push(arch + ': audit failed: ' + r.audit.violations.join('; '));
      if (r.daysCompleted !== args.days) failures.push(arch + ': did not finish ' + args.days + ' days');
      if (!WORKBENCH_TIERS.includes(r.workbenchTier)) failures.push(arch + ': bad workbench tier');
      if (!Number.isFinite(r.walletValue) || r.walletValue < 0) failures.push(arch + ': bad wallet value');
      if (!r.learned.every((id) => recipesData.recipes.some((x) => x.id === id))) failures.push(arch + ': unknown learned recipe');
      if (r.maxWallet > MAX_STACK * RESOURCE_IDS.length) failures.push(arch + ': unbounded wallet');
    } catch (e) {
      failures.push(arch + ': threw ' + (e && e.message ? e.message : e));
    }
  }
  const odds = checkOddsData(lootUrl);
  if (odds.checked && !odds.ok) failures.push('loot odds: ' + odds.note);
  const nightRaid = nightRaidReport();
  if (!nightRaid.chosen) failures.push('night raid: no candidate holds night 1, night 3 and a tier-3 base on night 10');
  const all = Object.values(results);
  const mean = (fn) => all.length ? Math.round((all.reduce((s, r) => s + fn(r), 0) / all.length) * 100) / 100 : 0;
  const metrics = {
    archetypes: all.length,
    days: args.days,
    meanWalletValue: mean((r) => r.walletValue),
    meanResourcesGained: mean((r) => r.resourcesGained),
    meanResourcesSpent: mean((r) => r.resourcesSpent),
    meanRepairs: mean((r) => r.repairs),
    meanRaidsSurvived: mean((r) => r.raidsSurvived),
    meanRecipesLearned: mean((r) => r.learned.length),
    meanWorkbenchTier: mean((r) => r.workbenchTier),
    meanChits: mean((r) => r.chits),
    totalSalvages: all.reduce((s, r) => s + r.salvaged, 0),
    totalCrafts: all.reduce((s, r) => s + r.craftedTotal, 0),
    totalTrades: all.reduce((s, r) => s + r.sold, 0),
  };
  const pass = failures.length === 0 && all.length === ARCHETYPES.length;
  const out = {
    pass,
    seed: args.seed,
    days: args.days,
    checks: {
      recipes: recipeFailures.length === 0,
      audit: all.every((r) => r.ok),
      odds,
      allFinished: all.every((r) => r.daysCompleted === args.days),
    },
    failures,
    metrics,
    nightRaid,
    archetypes: results,
  };
  if (args.json) {
    process.stdout.write(JSON.stringify(out, null, 2) + '\n');
  } else {
    console.log((pass ? 'PASS' : 'FAIL') + ' economy sim · ' + args.days + ' days · seed ' + args.seed);
    console.log('archetype   value  max   bench learned raids  repairs salvaged crafts  chits  ending');
    for (const arch of ARCHETYPES) {
      const r = results[arch];
      if (!r) { console.log(arch.padEnd(11) + ' FAILED'); continue; }
      console.log(
        arch.padEnd(11)
        + String(r.walletValue).padStart(6)
        + String(r.maxWallet).padStart(6)
        + String(r.workbenchTier).padStart(6)
        + String(r.learned.length).padStart(8)
        + String(r.raidsSurvived).padStart(6)
        + String(r.repairs).padStart(9)
        + String(r.salvaged).padStart(9)
        + String(r.craftedTotal).padStart(7)
        + String(r.chits).padStart(7)
        + '  ' + r.ending
      );
    }
    console.log('metrics:', JSON.stringify(metrics));
    console.log('night raid chosen:', nightRaid.chosen, '· reference: gate 120 hp, wall 100 hp, one trap');
    for (const [key, o] of Object.entries(nightRaid.outcomes)) {
      console.log('  ' + key.padEnd(8) + ' day ' + String(o.day).padStart(2) + ' · wave ' + o.wave + ' · hit ' + o.hitDamage + ' · every ' + o.interval + ' s · ' + o.totalDamage + ' dmg · wall ' + o.targetHp + ' -> ' + o.wallLeft + ' (' + o.outcome + ') · tier-3 wall -> ' + o.wallTier3Left);
    }
    if (failures.length) console.log('failures:', failures.join(' | '));
  }
  if (!pass) process.exitCode = 1;
}

main();
