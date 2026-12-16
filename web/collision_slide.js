// Slide-along collision response + stuck escape (pure, testable).
// Heading convention matches game.js: forward = (sin h, cos h).
// pushX/pushY is the pushOut correction vector; its direction is the
// contact normal (pointing away from the wall).

export function slideResponse(h, v, pushX, pushY, steer = 0) {
  const nl = Math.hypot(pushX, pushY);
  if (!Number.isFinite(h) || !Number.isFinite(v) || nl < 1e-9) {
    return { h, v, into: 0, slid: false };
  }
  const nx = pushX / nl, ny = pushY / nl;
  const fx = Math.sin(h), fy = Math.cos(h);
  const into = -(fx * nx + fy * ny); // >0 heading into the wall
  if (into <= 0.05) return { h, v, into, slid: false };
  // Tangent along the wall; pick the side the rider is steering toward,
  // else the side their heading already leans to.
  let tx = -ny, ty = nx;
  const lean = fx * tx + fy * ty;
  const side = steer !== 0 ? Math.sign(steer) : (lean >= 0 ? 1 : -1);
  // Steering sign: +steer turns heading clockwise in (sin,cos) space,
  // which is toward (-ty?) — resolve by testing both tangents against a
  // small heading step in the steer direction.
  if (steer !== 0) {
    const step = 0.3 * side;
    const sx = Math.sin(h + step), sy = Math.cos(h + step);
    if (sx * tx + sy * ty < 0) { tx = -tx; ty = -ty; }
  } else if (lean < 0) { tx = -tx; ty = -ty; }
  // Blend heading toward tangent proportional to how head-on the hit is:
  // glancing hits barely deflect, head-on hits turn along the wall.
  const blend = Math.min(1, into * 1.15);
  let bx = fx * (1 - blend) + tx * blend;
  let by = fy * (1 - blend) + ty * blend;
  const bl = Math.hypot(bx, by) || 1;
  bx /= bl; by /= bl;
  // Keep tangential speed, shed only the into-wall component (min 35%
  // retained so a head-on tap still rolls away along the wall).
  const keep = Math.max(0.35, Math.sqrt(Math.max(0, 1 - into * into)));
  return { h: Math.atan2(bx, by), v: v * keep, into, slid: true, nx, ny };
}

export function createStuckEscape({ seconds = 2, speed = 0.5 } = {}) {
  let t = 0, cooldown = 0;
  return {
    // Returns true on the frame the escape should fire.
    update(dt, { gas, v, hit }) {
      if (cooldown > 0) cooldown = Math.max(0, cooldown - dt);
      if (gas && hit && Math.abs(v) < speed) t += dt;
      else t = 0;
      if (t >= seconds && cooldown <= 0) {
        t = 0; cooldown = 3;
        return true;
      }
      return false;
    },
    get timer() { return t; },
  };
}

// Low-speed steering floor: a near-stopped rider holding Left/Right can
// still turn out of a pocket instead of needing speed they cannot build.
export function turnFactor(v, isWalk, isCar) {
  if (isWalk) return 0.35 + 0.65 * Math.min(1, Math.abs(v) / 1.1);
  const base = Math.min(1, Math.abs(v) / 3.2);
  return isCar ? base : Math.max(0.38, base);
}
