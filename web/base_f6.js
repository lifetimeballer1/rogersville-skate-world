// F6 — base building and holding the yard: pure rules shared by the build
// palette, the survival HUD, the night raid report and the tests. No DOM, no
// THREE, no game state.

// One short line per piece: what the piece is FOR. Shown in the palette.
export const PIECE_ROLES = Object.freeze({
  door: 'Slows them',
  fence: 'Stops them',
  gate: 'You pass, they do not',
  barricade: 'Stops the front door',
  wall: 'Wall — slows them',
  window: 'Window — weak point',
  floor: 'Floor — house base',
  roof: 'Roof — closes the house',
  campfire: 'Light — they fear it',
  torch: 'Light — they fear it',
  light: 'Light — they fear it',
  beacon: 'Beacon — draws them',
  stash: 'Keeps your haul safe',
  workbench: 'Craft and pack upgrades',
  bedroll: 'Sleep to dawn',
  board_rack: 'Holds rounds and boards',
  water_collector: 'Water each dawn',
  garden_plot: 'Food each dawn',
});

export function pieceRole(type) {
  return PIECE_ROLES[type] || '';
}

// Phone ground fix (F6 P1). The baked grid is skipped on a coarse-pointer
// boot (PHONE_BOOT), so sampleGroundGrid returns NaN and every placement
// answered `no-ground`. Use the grid when it is there, else the drawn ground
// the player already stands on (the same height authority as pieceGround).
export function baseGroundAt(samplers, x, y) {
  const grid = samplers && typeof samplers.grid === 'function' ? samplers.grid : null;
  const g = grid ? grid(x, y) : NaN;
  if (Number.isFinite(g)) return g;
  const fallback = samplers && typeof samplers.fallback === 'function' ? samplers.fallback : null;
  const h = fallback ? fallback(x, y) : NaN;
  return Number.isFinite(h) ? h : NaN;
}

const LIGHT_TYPES = ['campfire', 'torch', 'light'];

function doorOf(openings) {
  const list = Array.isArray(openings) ? openings : [];
  return list.find((o) => /door/i.test(String(o && o.id || '')) || /door/i.test(String(o && o.label || ''))) || list[0] || null;
}

export function doorCondition(openings) {
  const o = doorOf(openings);
  if (!o) return 'house';
  if (!o.tier) return 'open';
  const maxHp = Math.max(1, Number(o.maxHp) || 1);
  const hp = Math.max(0, Math.round(Number(o.hp) || 0));
  if (hp <= 0) return 'rubble';
  return Math.round((hp / maxHp) * 100) + '%';
}

// Yard status line while the player stands on the claimed lot.
export function yardStatus({ pieces = [], openings = [] } = {}) {
  const live = (pieces || []).filter((p) => p && (p.hp === undefined || p.hp > 0));
  const fences = live.filter((p) => p.type === 'fence').length;
  const lights = live.filter((p) => LIGHT_TYPES.includes(p.type)).length;
  const door = doorCondition(openings);
  return {
    fences,
    lights,
    door,
    text: 'YARD · ' + fences + (fences === 1 ? ' fence' : ' fences') + ' · ' + lights + (lights === 1 ? ' light' : ' lights') + ' · door ' + door,
  };
}

// Dawn report: one line that names every damaged or broken piece.
export function damageSummaryLine(damaged = []) {
  const rows = (damaged || []).filter(Boolean).map((d) => {
    const label = d.label || d.type || 'Piece';
    const hp = Math.max(0, Math.round(Number(d.hp) || 0));
    const maxHp = Math.max(0, Math.round(Number(d.maxHp) || 0));
    return label + (d.destroyed || hp <= 0 ? ' rubble (' + hp + '/' + maxHp + ')' : ' ' + hp + '/' + maxHp);
  });
  return rows.length ? 'Damaged: ' + rows.join(' · ') : '';
}

// Repair pill text: one damaged piece is named so a ruin is a one-tap Repair.
export function repairPillText(info = {}) {
  const count = Math.max(0, Number(info.count) || 0);
  if (!count) return { main: '', sub: '' };
  if (count === 1 && info.label) {
    return { main: 'Repair ' + info.label + (info.rubble ? ' · rubble' : '') };
  }
  return { main: 'Repair all (' + count + ')' };
}

// E8/E1 first build: barricade the front door, then put a light in the yard.
// One hint per step; the key never repeats, so the Build button pulses once.
export function buildHintStep(flags = {}) {
  if (!flags.barricaded) return { id: 'barricade', text: 'Build: Barricade the front door. Tap Build.' };
  if (!flags.lit) return { id: 'light', text: 'Build: Put a light in the yard — campfire or torch. Tap Build.' };
  return null;
}

// Move-base pill in the pause panel: only when the player stands on another
// lot with a base elsewhere. Never on the home lot (already claimed).
export function moveBaseOption({ onLotId = null, claimedSiteId = null, homeSiteId = 'turner-1205-white-house' } = {}) {
  if (!onLotId || !claimedSiteId) return { show: false, text: '' };
  if (onLotId === claimedSiteId) return { show: false, text: '' };
  if (claimedSiteId === homeSiteId && onLotId === homeSiteId) return { show: false, text: '' };
  return { show: true, text: 'Move base here — archives your current lot' };
}
