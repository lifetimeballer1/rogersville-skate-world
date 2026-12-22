// Rogersville: storage wiring state transitions (slice 2).
//
// Pure JS (no DOM, no THREE, no localStorage). storage_system.js owns
// capacity/transfer math; this module owns the *wired* state shape the game
// persists and every transition the shell (game.js) performs:
//   backpack  = the scavenge haul (loot lands here, capacity-gated)
//   vehicle   = the starter sedan trunk (id vehicle:starter-sedan-1295:trunk)
//   cratesBySite = one storage_crate per intact `stash` piece at that site
//   leftovers = loot that did not fit, kept at its place for a return trip
// The wallet stays base stock (starting kit, chits, build spend) and is
// never dumped into the backpack. Build costs may draw on wallet first,
// then the claimed site's crates (payFromStock), so deposited stock builds.
//
// Every function returns a NEW state; inputs are never mutated and items
// are conserved (overflow returns as leftover / spilled, never deleted).

import {
  RESOURCE_IDS, CONTAINER_DEFS, BACKPACK_DEF_IDS,
  createContainer, normalizeContainer, containerUsage, encumbrance,
  addToContainer, removeFromContainer, transfer,
  transferToCrates, transferFromCrates, crateBankItems, crateBankUsage,
  itemsTotal, normalizeItems, emptyItems, raidRisk, storageSummaryLine,
  changeContainerDef, serializeContainer,
} from './storage_system.js';
import { STARTER_CAR_STORAGE_ID } from './starter_car.js';

export const TRUNK_CONTAINER_ID = STARTER_CAR_STORAGE_ID;
export const STORAGE_WIRING_VERSION = 1;

function cloneState(state) {
  const s = normalizeStorageWiring(state);
  return {
    version: STORAGE_WIRING_VERSION,
    backpack: { ...s.backpack, items: { ...s.backpack.items } },
    vehicle: { ...s.vehicle, items: { ...s.vehicle.items } },
    cratesBySite: Object.fromEntries(Object.entries(s.cratesBySite)
      .map(([site, crates]) => [site, crates.map((c) => ({ ...c, items: { ...c.items } }))])),
    leftovers: Object.fromEntries(Object.entries(s.leftovers)
      .map(([id, bundle]) => [id, { ...bundle }])),
    lastCue: s.lastCue,
  };
}

function cleanBundle(bundle) {
  const { items } = normalizeItems(bundle);
  const out = {};
  for (const id of RESOURCE_IDS) if (items[id] > 0) out[id] = items[id];
  return out;
}

export function createStorageState() {
  return {
    version: STORAGE_WIRING_VERSION,
    backpack: createContainer('starter_pack', null, { id: 'backpack' }),
    vehicle: createContainer('sedan_trunk', null, { id: TRUNK_CONTAINER_ID }),
    cratesBySite: {},
    leftovers: {},
    lastCue: '',
  };
}

export function normalizeStorageWiring(raw, siteId = null) {
  const src = raw && typeof raw === 'object' ? raw : {};
  const out = createStorageState();
  if (src.backpack) {
    out.backpack = normalizeContainer(src.backpack, 'starter_pack');
    out.backpack.id = 'backpack';
    if (!BACKPACK_DEF_IDS.includes(out.backpack.defId)) {
      out.backpack = createContainer('starter_pack', out.backpack.items, { id: 'backpack' });
    }
  }
  if (src.vehicle) {
    // The one wired vehicle is the starter sedan; force its identity so a
    // corrupt/foreign save cannot retarget the trunk hook.
    const v = normalizeContainer(src.vehicle, 'sedan_trunk');
    out.vehicle = createContainer('sedan_trunk', v.items, { id: TRUNK_CONTAINER_ID });
  }
  // Accept the core serializeStorageState shape ({crates:[...]}) as the
  // current-site bank under a neutral key, for forward compatibility.
  const bySite = src.cratesBySite && typeof src.cratesBySite === 'object' ? src.cratesBySite : {};
  for (const [siteId, crates] of Object.entries(bySite)) {
    if (!Array.isArray(crates)) continue;
    out.cratesBySite[String(siteId)] = crates.map((c, i) => {
      const n = normalizeContainer(c, 'storage_crate');
      return createContainer(n.defId === 'reinforced_crate' ? 'reinforced_crate' : 'storage_crate',
        n.items, { id: n.id && n.id !== 'storage_crate' ? n.id : `crate-${siteId}-${i + 1}` });
    });
  }
  if (Array.isArray(src.crates) && src.crates.length && !Object.keys(out.cratesBySite).length) {
    const key = siteId ? String(siteId) : '__legacy';
    out.cratesBySite[key] = src.crates.map((c, i) => {
      const n = normalizeContainer(c, 'storage_crate');
      return createContainer('storage_crate', n.items, { id: `crate-legacy-${i + 1}` });
    });
  }
  if (siteId && out.cratesBySite.__legacy) {
    const legacy = out.cratesBySite.__legacy;
    delete out.cratesBySite.__legacy;
    const key = String(siteId);
    out.cratesBySite[key] = (out.cratesBySite[key] || []).concat(legacy);
  }
  const leftovers = src.leftovers && typeof src.leftovers === 'object' ? src.leftovers : {};
  for (const [placeId, bundle] of Object.entries(leftovers)) {
    const clean = cleanBundle(bundle);
    if (itemsTotal(clean) > 0) out.leftovers[String(placeId)] = clean;
  }
  out.lastCue = typeof src.lastCue === 'string' ? src.lastCue.slice(0, 80) : '';
  return out;
}

export function serializeStorageWiring(state) {
  const s = normalizeStorageWiring(state);
  return {
    version: STORAGE_WIRING_VERSION,
    backpack: serializeContainer(s.backpack),
    vehicle: serializeContainer(s.vehicle),
    cratesBySite: Object.fromEntries(Object.entries(s.cratesBySite)
      .map(([site, crates]) => [site, crates.map(serializeContainer)])),
    leftovers: Object.fromEntries(Object.entries(s.leftovers)
      .map(([id, bundle]) => [id, cleanBundle(bundle)])),
    lastCue: s.lastCue,
  };
}

// Migrate a pre-storage profile without duplicating stock. The legacy
// stash ledger was a *mirror* of wallet build stock + haul consumables
// (game.js carriedStashValues), so at the current site the mirror amount
// is subtracted before the remainder becomes real crate contents; other
// sites keep their ledger whole. Haul becomes the backpack whole
// (grandfathered if over cap). Wallet is untouched base stock.
export function migrateProfileStorage({ haul, wallet, stashBySite, stashPiecesBySite, currentSiteId } = {}) {
  const state = createStorageState();
  state.backpack = createContainer('starter_pack', normalizeItems(haul).items, { id: 'backpack' });
  const walletItems = normalizeItems(wallet).items;
  const haulItems = normalizeItems(haul).items;
  const sites = new Set([
    ...Object.keys(stashBySite && typeof stashBySite === 'object' ? stashBySite : {}),
    ...Object.keys(stashPiecesBySite && typeof stashPiecesBySite === 'object' ? stashPiecesBySite : {}),
  ]);
  for (const siteId of sites) {
    const stash = normalizeItems(stashBySite && stashBySite[siteId]).items;
    const contents = { ...stash };
    if (siteId === currentSiteId) {
      for (const id of RESOURCE_IDS) {
        const mirrored = ['wood', 'metal', 'cloth'].includes(id)
          ? Math.max(walletItems[id], haulItems[id]) : haulItems[id];
        contents[id] = Math.max(0, contents[id] - mirrored);
      }
    }
    const pieces = Math.max(0, Math.floor(Number(stashPiecesBySite && stashPiecesBySite[siteId]) || 0));
    const bulk = RESOURCE_IDS.reduce((sum, id) => sum + contents[id] * (id === 'wood' || id === 'fuel' || id === 'junk' ? 2 : id === 'chits' ? 0 : 1), 0);
    const needed = bulk > 0 ? Math.ceil(bulk / CONTAINER_DEFS.storage_crate.bulkCap) : 0;
    const count = Math.max(pieces, needed);
    let crates = Array.from({ length: count }, (_, i) =>
      createContainer('storage_crate', null, { id: `crate-${siteId}-${i + 1}` }));
    if (itemsTotal(contents) > 0) {
      if (!crates.length) crates = [createContainer('storage_crate', null, { id: `crate-${siteId}-1` })];
      let put = transferToCrates(
        createContainer('storage_crate', contents, { id: 'migration-source' }), crates);
      crates = put.crates;
      while (itemsTotal(put.leftover) > 0) { // weight-cap edge: add crates, never drop stock
        crates.push(createContainer('storage_crate', null, { id: `crate-${siteId}-${crates.length + 1}` }));
        put = transferToCrates(
          createContainer('storage_crate', put.leftover, { id: 'migration-source' }), crates);
        crates = put.crates;
      }
    }
    if (crates.length) state.cratesBySite[siteId] = crates;
  }
  return state;
}

export function cratesForSite(state, siteId) {
  const s = normalizeStorageWiring(state);
  return (siteId && s.cratesBySite[siteId]) || [];
}

// Keep the crate bank in step with intact stash pieces: building a stash
// adds a crate; losing one merges its contents into the remaining crates
// (grandfathered exact if they overflow), or spills into the backpack
// (grandfathered) when no crate remains. Nothing is deleted.
export function reconcileCrates(state, siteId, stashCount) {
  const next = cloneState(state);
  if (!siteId) return { state: next, spilled: {}, changed: false };
  const want = Math.max(0, Math.floor(Number(stashCount) || 0));
  let crates = next.cratesBySite[siteId] || [];
  let spilled = {};
  let changed = false;
  while (crates.length < want) {
    crates.push(createContainer('storage_crate', null,
      { id: `crate-${siteId}-${crates.length + 1}` }));
    changed = true;
  }
  while (crates.length > want) {
    const removed = crates.pop();
    changed = true;
    if (itemsTotal(removed.items) === 0) continue;
    if (crates.length) {
      const put = transferToCrates(removed, crates);
      crates = put.crates;
      if (itemsTotal(put.leftover) > 0) {
        const first = crates[0];
        crates[0] = createContainer(first.defId,
          Object.fromEntries(RESOURCE_IDS.map((id) => [id, first.items[id] + (put.leftover[id] || 0)])),
          { id: first.id });
      }
    } else {
      spilled = cleanBundle(removed.items);
      next.backpack = createContainer(next.backpack.defId,
        Object.fromEntries(RESOURCE_IDS.map((id) =>
          [id, next.backpack.items[id] + (removed.items[id] || 0)])),
        { id: 'backpack' });
      next.lastCue = 'Crate lost — haul spilled into your pack';
    }
  }
  if (crates.length) next.cratesBySite[siteId] = crates;
  else delete next.cratesBySite[siteId];
  return { state: next, spilled, changed };
}

// Loot into the backpack. Leftover stays at the place (persisted) so a
// return trip after unloading picks up exactly what was left.
export function addLoot(state, bundle, placeId) {
  const next = cloneState(state);
  const res = addToContainer(next.backpack, bundle);
  next.backpack = res.container;
  const leftover = cleanBundle(res.leftover);
  if (placeId) {
    if (itemsTotal(leftover) > 0) next.leftovers[String(placeId)] = leftover;
    else delete next.leftovers[String(placeId)];
  }
  const packFull = itemsTotal(leftover) > 0;
  next.lastCue = packFull ? 'Pack full — leftover stays here' : '';
  return { state: next, added: cleanBundle(res.added), leftover, packFull, ok: res.ok };
}

export function leftoverFor(state, placeId) {
  const s = normalizeStorageWiring(state);
  const bundle = placeId ? s.leftovers[String(placeId)] : null;
  return bundle && itemsTotal(bundle) > 0 ? { ...bundle } : null;
}

export function depositToCrates(state, siteId) {
  const next = cloneState(state);
  const crates = next.cratesBySite[siteId] || [];
  const res = transferToCrates(next.backpack, crates);
  next.backpack = res.from;
  if (res.crates.length) next.cratesBySite[siteId] = res.crates;
  const needsCrate = itemsTotal(res.leftover) > 0;
  next.lastCue = needsCrate
    ? (crates.length ? 'Crates full — build another crate' : 'Build a crate (stash) to store this')
    : '';
  return {
    state: next, moved: cleanBundle(res.moved), leftover: cleanBundle(res.leftover),
    needsCrate, ok: res.ok,
  };
}

export function withdrawFromCrates(state, siteId) {
  const next = cloneState(state);
  const crates = next.cratesBySite[siteId] || [];
  const res = transferFromCrates(crates, next.backpack);
  next.backpack = res.to;
  if (res.crates.length) next.cratesBySite[siteId] = res.crates;
  const packFull = itemsTotal(res.leftover) > 0;
  next.lastCue = packFull ? 'Pack full — the rest stays crated' : '';
  return {
    state: next, moved: cleanBundle(res.moved), leftover: cleanBundle(res.leftover),
    packFull, ok: res.ok,
  };
}

export function loadTrunk(state) {
  const next = cloneState(state);
  const res = transfer(next.backpack, next.vehicle);
  next.backpack = res.from;
  next.vehicle = res.to;
  const trunkFull = itemsTotal(res.leftover) > 0;
  next.lastCue = trunkFull ? 'Trunk full — the rest stays in your pack' : '';
  return {
    state: next, moved: cleanBundle(res.moved), leftover: cleanBundle(res.leftover),
    trunkFull, ok: res.ok,
  };
}

export function unloadTrunk(state) {
  const next = cloneState(state);
  const res = transfer(next.vehicle, next.backpack);
  next.vehicle = res.from;
  next.backpack = res.to;
  const packFull = itemsTotal(res.leftover) > 0;
  next.lastCue = packFull ? 'Pack full — the rest stays in the trunk' : '';
  return {
    state: next, moved: cleanBundle(res.moved), leftover: cleanBundle(res.leftover),
    packFull, ok: res.ok,
  };
}

// Pour one sealed can into the tank. Source defaults to the trunk (the
// §6 wiring action); 'backpack' pours a carried can. A can is only spent
// when the tank has room for a meaningful amount; partial room still
// pours (the can is opened) but never overfills the tank.
export function pourFuelCan(state, tank, { tankCap = 100, canGain = 25, source = 'vehicle' } = {}) {
  const next = cloneState(state);
  const level = Math.max(0, Math.min(tankCap, Number(tank) || 0));
  const container = source === 'backpack' ? next.backpack : next.vehicle;
  if ((container.items.fuel || 0) <= 0) {
    return { state: next, tank: level, poured: 0, ok: false, reason: 'no-can' };
  }
  if (level >= tankCap) {
    return { state: next, tank: level, poured: 0, ok: false, reason: 'tank-full' };
  }
  const res = removeFromContainer(container, { fuel: 1 });
  if (source === 'backpack') next.backpack = res.container;
  else next.vehicle = res.container;
  const poured = Math.min(canGain, tankCap - level);
  next.lastCue = '';
  return { state: next, tank: level + poured, poured, ok: true, reason: null };
}

// Pack upgrades are crafted at a workbench (decision, veto point: loot
// duffels were the alternative; workbench keeps the ladder deterministic
// and uses the upgradeCost data already in storage_system.js).
export function nextPackUpgrade(state) {
  const s = normalizeStorageWiring(state);
  const idx = BACKPACK_DEF_IDS.indexOf(s.backpack.defId);
  if (idx < 0 || idx >= BACKPACK_DEF_IDS.length - 1) return null;
  const defId = BACKPACK_DEF_IDS[idx + 1];
  const def = CONTAINER_DEFS[defId];
  return { defId, label: def.label, cost: { ...(def.upgradeCost || {}) } };
}

export function applyPackUpgrade(state) {
  const next = cloneState(state);
  const upgrade = nextPackUpgrade(next);
  if (!upgrade) return { state: next, ok: false, reason: 'max-pack', upgrade: null };
  const res = changeContainerDef(next.backpack, upgrade.defId);
  next.backpack = { ...res.container, id: 'backpack' };
  next.lastCue = '';
  return { state: next, ok: true, upgrade };
}

// Base stock available to build/craft: wallet + claimed site's crates.
export function stockCounts(state, siteId, wallet) {
  const out = { ...normalizeItems(wallet).items };
  const bank = crateBankItems(cratesForSite(state, siteId));
  for (const id of RESOURCE_IDS) out[id] += bank[id] || 0;
  return out;
}

// Pay a cost from wallet first, then crates. All-or-nothing: on shortage
// nothing is deducted and `missing` says what is short.
export function payFromStock(state, siteId, wallet, cost) {
  const next = cloneState(state);
  const walletItems = { ...normalizeItems(wallet).items };
  const want = normalizeItems(cost).items;
  const stock = stockCounts(next, siteId, walletItems);
  const missing = {};
  for (const id of RESOURCE_IDS) {
    if (want[id] > stock[id]) missing[id] = want[id] - stock[id];
  }
  if (Object.keys(missing).length) {
    return { state: next, wallet: walletItems, ok: false, missing };
  }
  const fromCrates = {};
  for (const id of RESOURCE_IDS) {
    const fromWallet = Math.min(walletItems[id], want[id]);
    walletItems[id] -= fromWallet;
    if (want[id] - fromWallet > 0) fromCrates[id] = want[id] - fromWallet;
  }
  if (itemsTotal(fromCrates) > 0 && siteId) {
    const res = transferFromCrates(next.cratesBySite[siteId] || [],
      createContainer('storage_crate', null, { id: 'spend-sink' }), fromCrates);
    next.cratesBySite[siteId] = res.crates;
  }
  return { state: next, wallet: walletItems, ok: true, missing: {} };
}

// Raid steal from the claimed site's crates. Current cap is applied
// (docs/STORAGE_SYSTEM.md §3/§7.3: scaling to suggestedStealCap is
// Tension's call, reported here but not silently applied).
export function raidStealCrates(state, siteId) {
  const next = cloneState(state);
  const crates = next.cratesBySite[siteId] || [];
  const risk = raidRisk(crates);
  if (!risk.richest || risk.currentStealCap <= 0) {
    return { state: next, res: risk.richest, amount: 0, risk };
  }
  const bundle = { [risk.richest]: risk.currentStealCap };
  const res = transferFromCrates(crates,
    createContainer('storage_crate', null, { id: 'raid-sink' }), bundle);
  next.cratesBySite[siteId] = res.crates;
  return { state: next, res: risk.richest, amount: res.moved[risk.richest] || 0, risk };
}

export function storageHud(state, siteId) {
  const s = normalizeStorageWiring(state);
  const crates = cratesForSite(s, siteId);
  const line = storageSummaryLine([
    { label: 'Backpack', container: s.backpack },
    { label: 'Trunk', container: s.vehicle },
    { crates },
  ]);
  const enc = encumbrance(s.backpack);
  const packUsage = containerUsage(s.backpack);
  const crateUsage = crateBankUsage(crates);
  let cue = s.lastCue || '';
  if (!cue && (packUsage.overfull || packUsage.bulk >= packUsage.bulkCap
      || packUsage.weight >= packUsage.weightCap)) cue = 'Pack full';
  if (!cue && crates.length && crateUsage.bulk >= crateUsage.bulkCap
      && itemsTotal(s.backpack.items) > 0) cue = 'Crates full — build another crate';
  return { line, encumbrance: enc, cue, packUsage, crateUsage };
}
