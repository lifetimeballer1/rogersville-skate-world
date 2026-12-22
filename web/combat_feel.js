// Player melee / dodge / block / stealth feel for the vertical slice.
// Pure logic: no DOM, no three.js.

export const DODGE_DURATION = 0.36;
export const DODGE_IFRAMES = 0.28;
export const DODGE_COOLDOWN = 0.55;
export const DODGE_DISTANCE = 2.4;
export const BLOCK_DAMAGE_SCALE = 0.32;
export const DETECT_RANGE_OPEN = 9.5;
export const DETECT_RANGE_CROUCH = 4.2;
export const HALLOW_LUNGE_RANGE = 2.15;
export const HALLOW_TELEGRAPH = 0.42;
export const RAIDER_TELEGRAPH = 0.62;
export const RAIDER_CHASE_SPEED = 3.45;
export const RAIDER_DEAGGRO_SLACK = 4.4;
export const RAIDER_PLAYER_DAMAGE = 9;

export function detectRange(crouch) {
  return crouch ? DETECT_RANGE_CROUCH : DETECT_RANGE_OPEN;
}

export function createCombatState() {
  return {
    dodgeT: 0,
    iframeT: 0,
    dodgeCd: 0,
    blocking: false,
    crouch: false,
    hitReactT: 0,
    lastHit: 0,
  };
}

export function tickCombat(state, dt, input = {}) {
  const s = state || createCombatState();
  const step = Math.max(0, Number(dt) || 0);
  s.dodgeT = Math.max(0, s.dodgeT - step);
  s.iframeT = Math.max(0, s.iframeT - step);
  s.dodgeCd = Math.max(0, s.dodgeCd - step);
  s.hitReactT = Math.max(0, s.hitReactT - step);
  s.crouch = !!input.crouch;
  s.blocking = !!input.block && s.dodgeT <= 0;
  return s;
}

export function tryDodge(state) {
  const s = state || createCombatState();
  if (s.dodgeCd > 0 || s.dodgeT > 0) return false;
  s.dodgeT = DODGE_DURATION;
  s.iframeT = DODGE_IFRAMES;
  s.dodgeCd = DODGE_COOLDOWN;
  s.blocking = false;
  return true;
}

export function incomingDamage(state, amount) {
  const s = state || createCombatState();
  const raw = Math.max(0, Number(amount) || 0);
  if (s.iframeT > 0) return { damage: 0, dodged: true, blocked: false };
  if (s.blocking) {
    s.hitReactT = 0.28;
    return { damage: Math.max(1, Math.round(raw * BLOCK_DAMAGE_SCALE)), dodged: false, blocked: true };
  }
  s.hitReactT = 0.42;
  s.lastHit = raw;
  return { damage: raw, dodged: false, blocked: false };
}

export function raiderShouldAggro(dist, crouch, alreadyHunting) {
  const d = Number(dist);
  if (!Number.isFinite(d)) return false;
  if (alreadyHunting) return d < detectRange(crouch) + RAIDER_DEAGGRO_SLACK;
  return d <= detectRange(crouch);
}

export function hallowWantsLunge(dist, telegraphT) {
  const d = Number(dist);
  if (!Number.isFinite(d)) return false;
  return d <= HALLOW_LUNGE_RANGE && telegraphT <= 0;
}

export function dodgeOffset(facing, steer) {
  const side = Number(steer) || 0;
  const yaw = Number(facing) || 0;
  const fx = Math.sin(yaw), fy = Math.cos(yaw);
  const rx = Math.cos(yaw), ry = -Math.sin(yaw);
  if (Math.abs(side) > 0.2) {
    return { dx: rx * Math.sign(side) * DODGE_DISTANCE, dy: ry * Math.sign(side) * DODGE_DISTANCE };
  }
  return { dx: -fx * DODGE_DISTANCE, dy: -fy * DODGE_DISTANCE };
}
