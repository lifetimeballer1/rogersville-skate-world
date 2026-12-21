// Skate feel helpers for phone play. Pure numbers: no THREE, no DOM.
// game.js uses these for landing-buffer ollies, grind lift, curb follow,
// and the landing camera dip so those curves stay unit-testable.

export const SKATE_FEEL = Object.freeze({
  tapCharge: 0.05,
  maxCharge: 0.4,
  grindLiftK: 14,
  grindDropK: 11,
  landDipS: 0.28,
  landDipM: 0.10,
  curbDropM: 0.16,
  curbSnapM: 0.42,
  curbFollowK: 18,
});

function finite(v, fallback = 0) {
  const n = Number(v);
  return Number.isFinite(n) ? n : fallback;
}

export function easeToward(current, target, dt, k) {
  const a = finite(current);
  const b = finite(target);
  const t = Math.max(0, finite(dt));
  const rate = Math.max(0.1, finite(k, 12));
  return a + (b - a) * (1 - Math.exp(-t * rate));
}

// A buffered tap that never charged on the ground still pops a short ollie.
export function ollieChargeForPop(charge, buffered) {
  const c = Math.max(0, finite(charge));
  if (c > 0) return Math.min(SKATE_FEEL.maxCharge, c);
  return buffered ? SKATE_FEEL.tapCharge : 0;
}

export function ollieAirSpeed(charge) {
  const c = Math.max(0, Math.min(SKATE_FEEL.maxCharge, finite(charge)));
  return 2.6 + 3.6 * (c / SKATE_FEEL.maxCharge);
}

// After an ollie, airTime leaves 0 on the same frame, so a second tap in the
// coyote window cannot double-jump. A curb drop keeps airTime at 0.
export function canStartOllie(airTime, coyoteGround) {
  return !!coyoteGround && finite(airTime) <= 1e-4;
}

export function leftCurb(prevGroundZ, groundZ, dropM = SKATE_FEEL.curbDropM) {
  if (!Number.isFinite(prevGroundZ) || !Number.isFinite(groundZ)) return false;
  return (prevGroundZ - groundZ) > dropM;
}

export function followGroundZ(prevZ, groundZ, dt) {
  if (!Number.isFinite(groundZ)) return Number.isFinite(prevZ) ? prevZ : 0;
  if (!Number.isFinite(prevZ)) return groundZ;
  if (Math.abs(groundZ - prevZ) > SKATE_FEEL.curbSnapM) return groundZ;
  return easeToward(prevZ, groundZ, dt, SKATE_FEEL.curbFollowK);
}

export function easeGrindLift(current, target, dt, grinding) {
  const k = grinding ? SKATE_FEEL.grindLiftK : SKATE_FEEL.grindDropK;
  const next = easeToward(current, grinding ? target : 0, dt, k);
  return grinding ? next : Math.max(0, next);
}

// Smooth dip: 0 at touchdown, peak mid-window, 0 at the end. No snap.
export function landingDipOffset(remaining, duration = SKATE_FEEL.landDipS, amp = SKATE_FEEL.landDipM) {
  const d = Math.max(1e-4, finite(duration, SKATE_FEEL.landDipS));
  const r = finite(remaining);
  if (!(r > 0) || r >= d) return 0;
  const u = 1 - r / d;
  return finite(amp, SKATE_FEEL.landDipM) * Math.sin(Math.PI * u);
}
