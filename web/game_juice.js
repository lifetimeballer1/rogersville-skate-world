// Skate & combat "juice" for Rogersville Skate World.
//
// Pure logic + pooled helpers. No THREE, no DOM, no audio. Hot-path methods
// reuse preallocated records so a 60 fps phone loop never allocates.
//
//   const juice = createGameJuice();
//   juice.press('jump', nowMs);
//   juice.setGrounded(grounded, nowMs);
//   if (juice.tryJump(nowMs, grounded)) { /* ollie */ }
//   juice.kick('ollie', dirX, dirY);
//   const simDt = juice.tick(dt, nowMs, { speed, maxV });
//   juice.sampleCamera(out);          // clamped impulse, reused object
//
// Camera offsets stay small (see JUICE.camMax*) so a chase boom never
// punches through a wall; chase_camera.js re-validates any applied pose.

export const JUICE = Object.freeze({
  jumpBufferMs: 120,
  dodgeBufferMs: 120,
  meleeBufferMs: 140,
  coyoteMs: 100,
  hitStopLightMs: 28,
  hitStopHeavyMs: 50,
  hitStopBailMs: 58,
  hitStopMinMs: 35,
  hitStopMaxMs: 65,
  camMaxOffsetM: 0.082,
  camMaxHeightM: 0.055,
  camMaxRollRad: 0.016,
  camMaxFovAdd: 5.5,
  camDecay: 11.5,
  cruiseSpeed01: 0.55,
  sprintSpeed01: 0.88,
  particleCap: 160,
  speedLineMin01: 0.72,
});

export const JUICE_KINDS = Object.freeze([
  'ollie', 'land', 'bail', 'melee', 'damage',
]);

function clamp(v, a, b) {
  return Math.max(a, Math.min(b, v));
}

function finite(v, fallback = 0) {
  const n = Number(v);
  return Number.isFinite(n) ? n : fallback;
}

function nowOr(nowMs) {
  return Number.isFinite(nowMs) ? nowMs : 0;
}

// ---------------------------------------------------------------- buffers --

export function createActionBuffer(windowMs = JUICE.jumpBufferMs) {
  const window = Math.max(1, finite(windowMs, JUICE.jumpBufferMs));
  let pressedAt = -1e12;
  let consumed = true;
  let held = false;

  function press(nowMs) {
    pressedAt = nowOr(nowMs);
    consumed = false;
  }

  function release() {
    held = false;
  }

  function setHeld(on, nowMs) {
    const next = !!on;
    if (next && !held) press(nowMs);
    held = next;
  }

  function age(nowMs) {
    return nowOr(nowMs) - pressedAt;
  }

  function pending(nowMs) {
    if (consumed) return false;
    const a = age(nowMs);
    return a >= 0 && a <= window;
  }

  function consume(nowMs) {
    if (!pending(nowMs)) {
      if (!consumed && age(nowMs) > window) consumed = true;
      return false;
    }
    consumed = true;
    return true;
  }

  function remaining(nowMs) {
    if (!pending(nowMs)) return 0;
    return Math.max(0, window - age(nowMs));
  }

  function clear() {
    pressedAt = -1e12;
    consumed = true;
    held = false;
  }

  return {
    windowMs: window,
    press,
    release,
    setHeld,
    pending,
    consume,
    remaining,
    clear,
    isHeld: () => held,
  };
}

export function createCoyote(windowMs = JUICE.coyoteMs) {
  const window = Math.max(0, finite(windowMs, JUICE.coyoteMs));
  let grounded = true;
  let leftAt = -1e12;

  function setGrounded(on, nowMs) {
    const next = !!on;
    if (grounded && !next) leftAt = nowOr(nowMs);
    if (next) leftAt = -1e12;
    grounded = next;
  }

  function canAct(nowMs) {
    if (grounded) return true;
    const a = nowOr(nowMs) - leftAt;
    return a >= 0 && a <= window;
  }

  function remaining(nowMs) {
    if (grounded) return window;
    const a = nowOr(nowMs) - leftAt;
    if (a < 0 || a > window) return 0;
    return window - a;
  }

  function reset() {
    grounded = true;
    leftAt = -1e12;
  }

  return {
    windowMs: window,
    setGrounded,
    canAct,
    remaining,
    reset,
    isGrounded: () => grounded,
  };
}

export function createMeleeBuffer(windowMs = JUICE.meleeBufferMs) {
  const buf = createActionBuffer(windowMs);
  let combo = 0;
  let comboUntil = -1e12;
  const comboWindow = Math.max(windowMs, 280);

  function press(nowMs) {
    buf.press(nowMs);
  }

  function consume(nowMs, swinging) {
    if (swinging) return false;
    if (!buf.consume(nowMs)) return false;
    const t = nowOr(nowMs);
    combo = t <= comboUntil ? Math.min(3, combo + 1) : 1;
    comboUntil = t + comboWindow;
    return true;
  }

  function tick(nowMs) {
    if (nowOr(nowMs) > comboUntil) combo = 0;
  }

  function clear() {
    buf.clear();
    combo = 0;
    comboUntil = -1e12;
  }

  return {
    windowMs: buf.windowMs,
    press,
    consume,
    pending: buf.pending,
    remaining: buf.remaining,
    tick,
    clear,
    combo: () => combo,
  };
}

// --------------------------------------------------------------- hit-stop --

export function hitStopMsFor(kind, impact = 1) {
  const k = String(kind || '');
  const amp = clamp(finite(impact, 1), 0.35, 1.45);
  if (k === 'bail') {
    return clamp(JUICE.hitStopBailMs * amp, JUICE.hitStopMinMs, JUICE.hitStopMaxMs);
  }
  if (k === 'heavy' || k === 'crowbar' || k === 'melee-heavy' || k === 'bat' || k === 'hammer-claw' || k === 'hatchet') {
    return clamp(JUICE.hitStopHeavyMs * amp, JUICE.hitStopMinMs, JUICE.hitStopMaxMs);
  }
  if (k === 'melee' || k === 'hit') {
    return clamp(JUICE.hitStopLightMs * amp, 18, JUICE.hitStopMaxMs);
  }
  return clamp(JUICE.hitStopLightMs * amp, 16, JUICE.hitStopMaxMs);
}

export function createHitStop() {
  let remainingMs = 0;
  let lastMs = 0;
  let kind = '';
  const tickOut = { frozen: false, remainingMs: 0, simDt: 0, consumedMs: 0 };

  function trigger(msOrKind, impact) {
    let ms;
    if (typeof msOrKind === 'string') ms = hitStopMsFor(msOrKind, impact);
    else ms = finite(msOrKind, 0);
    ms = clamp(ms, 0, JUICE.hitStopMaxMs);
    if (ms > remainingMs) {
      remainingMs = ms;
      lastMs = ms;
      kind = typeof msOrKind === 'string' ? msOrKind : kind;
    }
    return remainingMs;
  }

  function tick(dt) {
    const step = Math.max(0, finite(dt, 0));
    const stepMs = step * 1000;
    if (remainingMs <= 0) {
      remainingMs = 0;
      tickOut.frozen = false;
      tickOut.remainingMs = 0;
      tickOut.simDt = step;
      tickOut.consumedMs = 0;
      return tickOut;
    }
    const consumed = Math.min(remainingMs, stepMs);
    remainingMs = Math.max(0, remainingMs - stepMs);
    const leftoverMs = Math.max(0, stepMs - consumed);
    tickOut.frozen = leftoverMs <= 1e-9;
    tickOut.remainingMs = remainingMs;
    tickOut.simDt = leftoverMs / 1000;
    tickOut.consumedMs = consumed;
    return tickOut;
  }

  function clear() {
    remainingMs = 0;
    lastMs = 0;
    kind = '';
  }

  return {
    trigger,
    tick,
    clear,
    remainingMs: () => remainingMs,
    lastMs: () => lastMs,
    kind: () => kind,
    isFrozen: () => remainingMs > 0,
  };
}

// -------------------------------------------------------- camera impulse --

const KIND_KICK = Object.freeze({
  ollie:  { ox: 0.00, oy: -0.028, oh: 0.034, roll: 0.004, fov: 0.6, trauma: 0.22 },
  land:   { ox: 0.00, oy:  0.000, oh: -0.040, roll: 0.003, fov: -0.4, trauma: 0.28 },
  bail:   { ox: 0.00, oy:  0.018, oh: -0.048, roll: 0.012, fov: -0.8, trauma: 0.46 },
  melee:  { ox: 0.00, oy: -0.022, oh: 0.012, roll: 0.008, fov: 0.3, trauma: 0.30 },
  damage: { ox: 0.00, oy:  0.026, oh: 0.010, roll: 0.014, fov: -0.5, trauma: 0.40 },
});

export function clampCameraImpulse(sample, out) {
  const dst = out || {
    ox: 0, oy: 0, oh: 0, roll: 0, fovAdd: 0, lag: 0, trauma: 0,
  };
  const maxO = JUICE.camMaxOffsetM;
  let ox = finite(sample && sample.ox, 0);
  let oy = finite(sample && sample.oy, 0);
  const mag = Math.hypot(ox, oy);
  if (mag > maxO && mag > 1e-9) {
    const s = maxO / mag;
    ox *= s;
    oy *= s;
  }
  dst.ox = ox;
  dst.oy = oy;
  dst.oh = clamp(finite(sample && sample.oh, 0), -JUICE.camMaxHeightM, JUICE.camMaxHeightM);
  dst.roll = clamp(finite(sample && sample.roll, 0), -JUICE.camMaxRollRad, JUICE.camMaxRollRad);
  dst.fovAdd = clamp(finite(sample && sample.fovAdd, 0), -1.2, JUICE.camMaxFovAdd);
  dst.lag = clamp(finite(sample && sample.lag, 0), 0, 0.18);
  dst.trauma = clamp(finite(sample && sample.trauma, 0), 0, 1);
  return dst;
}

export function speedFeel(speed, maxV, out) {
  const dst = out || { fovAdd: 0, lag: 0, speed01: 0, lines: 0 };
  const cap = Math.max(1, finite(maxV, 8));
  const spd01 = clamp(finite(speed, 0) / cap, 0, 1.25);
  const cruise = clamp((spd01 - JUICE.cruiseSpeed01) / Math.max(0.05, 1 - JUICE.cruiseSpeed01), 0, 1);
  const sprint = clamp((spd01 - JUICE.sprintSpeed01) / Math.max(0.05, 1.15 - JUICE.sprintSpeed01), 0, 1);
  dst.speed01 = spd01;
  dst.fovAdd = cruise * 2.4 + sprint * 2.2;
  dst.lag = cruise * 0.06 + sprint * 0.07;
  dst.lines = spd01 >= JUICE.speedLineMin01 ? clamp((spd01 - JUICE.speedLineMin01) / 0.28, 0, 1) : 0;
  return dst;
}

export function createCameraImpulse() {
  const state = {
    ox: 0, oy: 0, oh: 0, roll: 0, fovKick: 0, trauma: 0,
    fovAdd: 0, lag: 0, speed01: 0, lines: 0,
    clock: 0,
  };
  const sampleOut = {
    ox: 0, oy: 0, oh: 0, roll: 0, fovAdd: 0, lag: 0, trauma: 0, lines: 0,
  };
  const speedOut = { fovAdd: 0, lag: 0, speed01: 0, lines: 0 };
  const clampOut = {
    ox: 0, oy: 0, oh: 0, roll: 0, fovAdd: 0, lag: 0, trauma: 0,
  };

  function kick(kind, dirX = 0, dirY = 1, strength = 1) {
    const spec = KIND_KICK[kind] || KIND_KICK.land;
    const amp = clamp(finite(strength, 1), 0.15, 1.35);
    let dx = finite(dirX, 0);
    let dy = finite(dirY, 1);
    const len = Math.hypot(dx, dy) || 1;
    dx /= len;
    dy /= len;
    // Directional: melee/damage follow the hit vector; ollie/land stay mostly vertical.
    const along = (kind === 'melee' || kind === 'damage' || kind === 'bail') ? 0.034 * amp : 0.012 * amp;
    state.ox += dx * along + spec.ox * amp;
    state.oy += dy * along + spec.oy * amp;
    state.oh += spec.oh * amp;
    state.roll += spec.roll * amp * (dx >= 0 ? 1 : -1);
    state.fovKick += spec.fov * amp;
    state.trauma = Math.min(1, state.trauma + spec.trauma * amp);
    clampCameraImpulse(state, clampOut);
    state.ox = clampOut.ox;
    state.oy = clampOut.oy;
    state.oh = clampOut.oh;
    state.roll = clampOut.roll;
    return sample();
  }

  function tick(dt, motion) {
    const step = clamp(finite(dt, 0), 0, 0.05);
    state.clock += step;
    const decay = Math.exp(-step * JUICE.camDecay);
    state.ox *= decay;
    state.oy *= decay;
    state.oh *= decay;
    state.roll *= decay;
    state.fovKick *= Math.exp(-step * 8.4);
    state.trauma = Math.max(0, state.trauma - step * 2.4);
    const speed = motion && Number.isFinite(motion.speed) ? motion.speed : 0;
    const maxV = motion && Number.isFinite(motion.maxV) ? motion.maxV : 8;
    speedFeel(speed, maxV, speedOut);
    const follow = 1 - Math.exp(-step * 4.2);
    state.fovAdd += (speedOut.fovAdd - state.fovAdd) * follow;
    state.lag += (speedOut.lag - state.lag) * follow;
    state.speed01 = speedOut.speed01;
    state.lines = speedOut.lines;
    if (Math.abs(state.ox) < 1e-5) state.ox = 0;
    if (Math.abs(state.oy) < 1e-5) state.oy = 0;
    if (Math.abs(state.oh) < 1e-5) state.oh = 0;
    if (Math.abs(state.roll) < 1e-5) state.roll = 0;
    return sample();
  }

  function sample(out) {
    const traumaAmp = state.trauma * state.trauma;
    const t = state.clock * 29;
    sampleOut.ox = state.ox + Math.sin(t * 1.6) * 0.012 * traumaAmp;
    sampleOut.oy = state.oy + Math.cos(t * 2.1) * 0.010 * traumaAmp;
    sampleOut.oh = state.oh + Math.sin(t * 1.3) * 0.008 * traumaAmp;
    sampleOut.roll = state.roll + Math.sin(t * 0.9) * 0.006 * traumaAmp;
    sampleOut.fovAdd = state.fovAdd + state.fovKick;
    sampleOut.lag = state.lag;
    sampleOut.trauma = state.trauma;
    sampleOut.lines = state.lines;
    clampCameraImpulse(sampleOut, clampOut);
    sampleOut.ox = clampOut.ox;
    sampleOut.oy = clampOut.oy;
    sampleOut.oh = clampOut.oh;
    sampleOut.roll = clampOut.roll;
    sampleOut.fovAdd = clampOut.fovAdd;
    sampleOut.lag = clampOut.lag;
    sampleOut.trauma = clampOut.trauma;
    if (out && out !== sampleOut) {
      out.ox = sampleOut.ox;
      out.oy = sampleOut.oy;
      out.oh = sampleOut.oh;
      out.roll = sampleOut.roll;
      out.fovAdd = sampleOut.fovAdd;
      out.lag = sampleOut.lag;
      out.trauma = sampleOut.trauma;
      out.lines = sampleOut.lines;
      return out;
    }
    return sampleOut;
  }

  function reset() {
    state.ox = state.oy = state.oh = state.roll = 0;
    state.fovKick = state.trauma = state.fovAdd = state.lag = 0;
    state.speed01 = state.lines = state.clock = 0;
  }

  return { kick, tick, sample, reset, state };
}

// Apply a clamped impulse to a chase pose. `isSafe(x, y)` lets the camera
// solver reject offsets that would bury the lens in a wall.
const _juiceApply = {
  ox: 0, oy: 0, oh: 0, roll: 0, fovAdd: 0, lag: 0, trauma: 0,
};

export function applyChaseJuice(pose, juice, ctx = {}) {
  if (!pose) return pose;
  const sample = juice && typeof juice.sample === 'function'
    ? juice.sample()
    : (juice && juice.sample ? juice.sample : juice);
  clampCameraImpulse(sample, _juiceApply);
  let ox = _juiceApply.ox;
  let oy = _juiceApply.oy;
  const isSafe = typeof ctx.isSafe === 'function' ? ctx.isSafe : null;
  if (isSafe && (ox !== 0 || oy !== 0)) {
    if (!isSafe(pose.camX + ox, pose.camY + oy)) {
      if (isSafe(pose.camX + ox * 0.5, pose.camY + oy * 0.5)) {
        ox *= 0.5;
        oy *= 0.5;
      } else if (isSafe(pose.camX + ox * 0.25, pose.camY + oy * 0.25)) {
        ox *= 0.25;
        oy *= 0.25;
      } else {
        ox = 0;
        oy = 0;
      }
    }
  }
  pose.camX = finite(pose.camX, 0) + ox;
  pose.camY = finite(pose.camY, 0) + oy;
  pose.camH = finite(pose.camH, 0) + _juiceApply.oh;
  pose.roll = _juiceApply.roll;
  pose.fovAdd = _juiceApply.fovAdd;
  pose.lag = _juiceApply.lag;
  pose.trauma = _juiceApply.trauma;
  if (Number.isFinite(pose.lookX)) pose.lookX += ox * 0.35;
  if (Number.isFinite(pose.lookY)) pose.lookY += oy * 0.35;
  return pose;
}

// ------------------------------------------------------ hit flash / knock --

const FLASH_OUT = { intensity: 0, durationMs: 0, r: 1, g: 1, b: 1 };

export function hitFlash(kind, impact = 1) {
  const amp = clamp(finite(impact, 1), 0.2, 1.4);
  const k = String(kind || 'melee');
  if (k === 'damage') {
    FLASH_OUT.intensity = clamp(0.28 * amp, 0.08, 0.42);
    FLASH_OUT.durationMs = 90;
    FLASH_OUT.r = 0.72; FLASH_OUT.g = 0.12; FLASH_OUT.b = 0.14;
  } else if (k === 'bail') {
    FLASH_OUT.intensity = clamp(0.22 * amp, 0.08, 0.36);
    FLASH_OUT.durationMs = 80;
    FLASH_OUT.r = 0.92; FLASH_OUT.g = 0.86; FLASH_OUT.b = 0.74;
  } else if (k === 'hallow') {
    FLASH_OUT.intensity = clamp(0.26 * amp, 0.08, 0.40);
    FLASH_OUT.durationMs = 85;
    FLASH_OUT.r = 0.42; FLASH_OUT.g = 0.28; FLASH_OUT.b = 0.62;
  } else {
    FLASH_OUT.intensity = clamp(0.18 * amp, 0.06, 0.32);
    FLASH_OUT.durationMs = 70;
    FLASH_OUT.r = 0.96; FLASH_OUT.g = 0.93; FLASH_OUT.b = 0.84;
  }
  return FLASH_OUT;
}

const KNOCK_OUT = { vx: 0, vy: 0 };

export function knockbackImpulse(dirX, dirY, impact = 1, mass = 1) {
  let dx = finite(dirX, 0);
  let dy = finite(dirY, 1);
  const len = Math.hypot(dx, dy) || 1;
  dx /= len;
  dy /= len;
  const mag = clamp(finite(impact, 1), 0, 1.6) * 3.4 / Math.max(0.35, finite(mass, 1));
  KNOCK_OUT.vx = dx * mag;
  KNOCK_OUT.vy = dy * mag;
  return KNOCK_OUT;
}

// ----------------------------------------------------------- VFX recipes --

const RECIPE_OUT = {
  kind: 'asphalt',
  count: 0,
  sparks: 0,
  streaks: 0,
  rings: 0,
  life: 0.6,
  power: 1,
  r: 0.55, g: 0.52, b: 0.46,
  r2: 0.12, g2: 0.10, b2: 0.09,
};

export function juiceBurstRecipe(kind, quality = 1) {
  const q = clamp(Math.round(finite(quality, 1)), 0, 2);
  const scale = q === 0 ? 0.45 : (q === 1 ? 0.7 : 1);
  const k = String(kind || 'asphalt');
  RECIPE_OUT.kind = k;
  RECIPE_OUT.rings = 0;
  RECIPE_OUT.sparks = 0;
  RECIPE_OUT.streaks = 0;
  if (k === 'grind') {
    RECIPE_OUT.count = Math.round(4 * scale);
    RECIPE_OUT.sparks = Math.round(12 * scale);
    RECIPE_OUT.streaks = Math.round(8 * scale);
    RECIPE_OUT.life = 0.28;
    RECIPE_OUT.power = 2.6;
    RECIPE_OUT.r = 1.0; RECIPE_OUT.g = 0.78; RECIPE_OUT.b = 0.36;
    RECIPE_OUT.r2 = 0.55; RECIPE_OUT.g2 = 0.52; RECIPE_OUT.b2 = 0.46;
  } else if (k === 'ink' || k === 'melee') {
    RECIPE_OUT.count = Math.round(10 * scale);
    RECIPE_OUT.sparks = Math.round(3 * scale);
    RECIPE_OUT.streaks = Math.round(6 * scale);
    RECIPE_OUT.rings = 1;
    RECIPE_OUT.life = 0.38;
    RECIPE_OUT.power = 1.8;
    RECIPE_OUT.r = 0.10; RECIPE_OUT.g = 0.08; RECIPE_OUT.b = 0.09;
    RECIPE_OUT.r2 = 0.62; RECIPE_OUT.g2 = 0.22; RECIPE_OUT.b2 = 0.20;
  } else if (k === 'hallow') {
    RECIPE_OUT.count = Math.round(12 * scale);
    RECIPE_OUT.sparks = Math.round(4 * scale);
    RECIPE_OUT.streaks = Math.round(7 * scale);
    RECIPE_OUT.rings = 1;
    RECIPE_OUT.life = 0.42;
    RECIPE_OUT.power = 2.0;
    RECIPE_OUT.r = 0.16; RECIPE_OUT.g = 0.10; RECIPE_OUT.b = 0.22;
    RECIPE_OUT.r2 = 0.48; RECIPE_OUT.g2 = 0.36; RECIPE_OUT.b2 = 0.70;
  } else if (k === 'speed') {
    RECIPE_OUT.count = 0;
    RECIPE_OUT.sparks = 0;
    RECIPE_OUT.streaks = Math.round(5 * scale);
    RECIPE_OUT.life = 0.16;
    RECIPE_OUT.power = 1.2;
    RECIPE_OUT.r = 0.92; RECIPE_OUT.g = 0.90; RECIPE_OUT.b = 0.84;
    RECIPE_OUT.r2 = 0.70; RECIPE_OUT.g2 = 0.68; RECIPE_OUT.b2 = 0.62;
  } else if (k === 'land' || k === 'push') {
    RECIPE_OUT.count = Math.round((k === 'land' ? 14 : 8) * scale);
    RECIPE_OUT.life = k === 'land' ? 0.85 : 0.55;
    RECIPE_OUT.power = k === 'land' ? 1.15 : 0.7;
    RECIPE_OUT.r = 0.54; RECIPE_OUT.g = 0.51; RECIPE_OUT.b = 0.45;
    RECIPE_OUT.r2 = 0.42; RECIPE_OUT.g2 = 0.40; RECIPE_OUT.b2 = 0.36;
  } else {
    RECIPE_OUT.count = Math.round(10 * scale);
    RECIPE_OUT.life = 0.7;
    RECIPE_OUT.power = 1;
    RECIPE_OUT.r = 0.55; RECIPE_OUT.g = 0.52; RECIPE_OUT.b = 0.46;
    RECIPE_OUT.r2 = 0.40; RECIPE_OUT.g2 = 0.38; RECIPE_OUT.b2 = 0.34;
  }
  return RECIPE_OUT;
}

// CPU particle pool used by unit tests and as a spawn budget helper.
// Records are allocated once; spawn/tick never create objects.
export function createJuiceParticlePool(cap = JUICE.particleCap) {
  const n = Math.max(8, Math.round(finite(cap, JUICE.particleCap)));
  const px = new Float32Array(n);
  const py = new Float32Array(n);
  const pz = new Float32Array(n);
  const vx = new Float32Array(n);
  const vy = new Float32Array(n);
  const vz = new Float32Array(n);
  const life = new Float32Array(n);
  const age = new Float32Array(n);
  const size = new Float32Array(n);
  const kind = new Uint8Array(n);
  let live = 0;

  function spawn(x, y, z, ivx, ivy, ivz, ilife, isize, ikind) {
    if (live >= n) return -1;
    const i = live++;
    px[i] = finite(x, 0); py[i] = finite(y, 0); pz[i] = finite(z, 0);
    vx[i] = finite(ivx, 0); vy[i] = finite(ivy, 0); vz[i] = finite(ivz, 0);
    life[i] = Math.max(0.02, finite(ilife, 0.4));
    age[i] = 0;
    size[i] = Math.max(0.01, finite(isize, 0.1));
    kind[i] = ikind & 255;
    return i;
  }

  function kill(i) {
    const last = live - 1;
    if (i !== last) {
      px[i] = px[last]; py[i] = py[last]; pz[i] = pz[last];
      vx[i] = vx[last]; vy[i] = vy[last]; vz[i] = vz[last];
      life[i] = life[last]; age[i] = age[last];
      size[i] = size[last]; kind[i] = kind[last];
    }
    live--;
  }

  function tick(dt) {
    const step = clamp(finite(dt, 0), 0, 0.05);
    for (let i = 0; i < live; i++) {
      age[i] += step;
      if (age[i] >= life[i]) { kill(i); i--; continue; }
      vy[i] -= 4.2 * step;
      const d = Math.exp(-1.8 * step);
      vx[i] *= d; vy[i] *= d; vz[i] *= d;
      px[i] += vx[i] * step;
      py[i] += vy[i] * step;
      pz[i] += vz[i] * step;
    }
    return live;
  }

  function burst(recipe, x, y, z, dirX = 0, dirY = 1) {
    const rec = recipe || juiceBurstRecipe('asphalt', 1);
    const total = (rec.count || 0) + (rec.sparks || 0) + (rec.streaks || 0);
    let spawned = 0;
    let dx = finite(dirX, 0);
    let dy = finite(dirY, 1);
    const len = Math.hypot(dx, dy) || 1;
    dx /= len;
    dy /= len;
    for (let i = 0; i < total; i++) {
      const t = i / Math.max(1, total);
      const ang = t * Math.PI * 2;
      const slot = spawn(
        finite(x, 0) + Math.cos(ang) * 0.08,
        finite(y, 0) + 0.05,
        finite(z, 0) + Math.sin(ang) * 0.08,
        Math.cos(ang) * rec.power + dx * 0.4,
        0.4 + rec.power * 0.25,
        Math.sin(ang) * rec.power + dy * 0.4,
        rec.life,
        0.08,
        rec.rings ? 2 : 1,
      );
      if (slot < 0) break;
      spawned++;
    }
    return spawned;
  }

  function clear() { live = 0; }

  return {
    cap: n,
    spawn,
    tick,
    burst,
    clear,
    live: () => live,
    buffers: { px, py, pz, vx, vy, vz, life, age, size, kind },
  };
}

// -------------------------------------------------------------- facade --

export function createGameJuice(opts = {}) {
  const jump = createActionBuffer(opts.jumpBufferMs || JUICE.jumpBufferMs);
  const dodge = createActionBuffer(opts.dodgeBufferMs || JUICE.dodgeBufferMs);
  const melee = createMeleeBuffer(opts.meleeBufferMs || JUICE.meleeBufferMs);
  const coyote = createCoyote(opts.coyoteMs || JUICE.coyoteMs);
  const hitStop = createHitStop();
  const camera = createCameraImpulse();
  const particles = createJuiceParticlePool(opts.particleCap || JUICE.particleCap);
  const camSample = {
    ox: 0, oy: 0, oh: 0, roll: 0, fovAdd: 0, lag: 0, trauma: 0, lines: 0,
  };
  let reducedMotion = !!opts.reducedMotion;

  function press(action, nowMs) {
    if (action === 'jump' || action === 'ollie') jump.press(nowMs);
    else if (action === 'dodge') dodge.press(nowMs);
    else if (action === 'melee' || action === 'swing') melee.press(nowMs);
  }

  function setGrounded(on, nowMs) {
    coyote.setGrounded(on, nowMs);
  }

  function tryJump(nowMs, grounded) {
    if (grounded !== undefined) coyote.setGrounded(!!grounded, nowMs);
    if (!coyote.canAct(nowMs)) return false;
    return jump.consume(nowMs);
  }

  function tryDodge(nowMs) {
    return dodge.consume(nowMs);
  }

  function tryMelee(nowMs, swinging) {
    const fired = melee.consume(nowMs, !!swinging);
    if (fired) melee.tick(nowMs);
    return fired;
  }

  function kick(kind, dirX, dirY, strength) {
    if (reducedMotion) return camera.sample(camSample);
    return camera.kick(kind, dirX, dirY, strength);
  }

  function impact(kind, optsImpact = {}) {
    const heavy = !!optsImpact.heavy || kind === 'bail' || kind === 'crowbar';
    const stopKind = kind === 'bail' ? 'bail' : (heavy ? 'crowbar' : (kind || 'melee'));
    hitStop.trigger(stopKind, optsImpact.impact);
    kick(kind === 'hallow' ? 'melee' : (kind === 'crowbar' ? 'melee' : kind),
      optsImpact.dirX, optsImpact.dirY, optsImpact.impact);
    const recipeKind = kind === 'bail' ? 'land'
      : (kind === 'hallow' ? 'hallow' : (kind === 'grind' ? 'grind' : (heavy || kind === 'melee' ? 'ink' : 'asphalt')));
    particles.burst(
      juiceBurstRecipe(recipeKind, optsImpact.quality ?? 1),
      optsImpact.x, optsImpact.y, optsImpact.z,
      optsImpact.dirX, optsImpact.dirY,
    );
    return hitFlash(kind === 'hallow' ? 'hallow' : kind, optsImpact.impact);
  }

  function tick(dt, nowMs, motion) {
    const stop = hitStop.tick(dt);
    melee.tick(nowMs);
    camera.tick(stop.frozen ? 0 : dt, motion);
    particles.tick(stop.frozen ? 0 : dt);
    camera.sample(camSample);
    return stop.simDt;
  }

  function sampleCamera(out) {
    return camera.sample(out || camSample);
  }

  function setReducedMotion(on) {
    reducedMotion = !!on;
    if (reducedMotion) camera.reset();
  }

  function reset() {
    jump.clear();
    dodge.clear();
    melee.clear();
    coyote.reset();
    hitStop.clear();
    camera.reset();
    particles.clear();
  }

  return {
    jump,
    dodge,
    melee,
    coyote,
    hitStop,
    camera,
    particles,
    press,
    setGrounded,
    tryJump,
    tryDodge,
    tryMelee,
    kick,
    impact,
    tick,
    sampleCamera,
    setReducedMotion,
    reset,
    camSample,
  };
}
