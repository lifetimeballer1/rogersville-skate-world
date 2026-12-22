// Walking Dead / Telltale Graphic Black VFX for Rogersville Skate World.
//
// Phone-first (iPhone 14+ / iOS Safari WebGL2). No extra full-screen pass,
// no SSAO/SSR/volumetrics, no new lights. The look is built from:
//   1. Graphic Black distance ink — a few lines appended to Three's existing
//      fog_fragment chunk so fogged geometry leans darker/more graphic while
//      nearby surfaces stay crisp. Works at phone quality 0 (direct render).
//   2. Alpha-flat light shafts — one instanced additive card mesh (max 4),
//      the cheap Telltale substitute for volumetric rays.
//   3. Comic loot cue — one ink ring on the nearest searchable cache.
//   4. Low-health / damage / death vignette — a DOM overlay (ink border +
//      red pulse), zero GPU cost, pointer-events none.
//
// Intensity is a player setting (Off / Low / Full), persisted, and exposed
// as exported parameters so the look can be tuned without editing shaders.
//
// THREE is injected so node tests can run without an import map.

export const GRAPHIC_BLACK_SETTING_KEY = 'rsw.graphicBlack.v1';
export const GRAPHIC_BLACK_LEVELS = Object.freeze(['off', 'low', 'full']);
export const GRAPHIC_BLACK_INTENSITY = Object.freeze({ off: 0, low: 0.55, full: 1 });
export const SHAFT_CAP = 4;
export const SHAFT_QUALITY_CAPS = Object.freeze([2, 3, 4]);
export const LOOT_CUE_RANGE_M = 14;

export const GRAPHIC_BLACK_SETTING = Object.freeze({
  key: GRAPHIC_BLACK_SETTING_KEY,
  label: 'Graphic Black',
  hint: 'Comic-ink distance, light shafts, and damage vignette. Phone-cheap.',
  type: 'cycle',
  defaultValue: 'full',
});

const clamp = (v, lo, hi) => Math.min(hi, Math.max(lo, Number.isFinite(v) ? v : lo));
const clamp01 = (v) => clamp(v, 0, 1);
const smooth = (a, b, v) => {
  const t = clamp01((v - a) / ((b - a) || 1));
  return t * t * (3 - 2 * t);
};

export function parseGraphicBlackLevel(raw) {
  if (raw === 'off' || raw === '0' || raw === 0 || raw === false) return 'off';
  if (raw === 'low' || raw === '1') return 'low';
  if (raw === 'full' || raw === '2' || raw === true || raw === 'on') return 'full';
  return GRAPHIC_BLACK_SETTING.defaultValue;
}

export function readGraphicBlackSetting(storage, key = GRAPHIC_BLACK_SETTING_KEY) {
  if (!storage) return GRAPHIC_BLACK_SETTING.defaultValue;
  try {
    const raw = storage.getItem(key);
    if (raw === null || raw === undefined || raw === '') return GRAPHIC_BLACK_SETTING.defaultValue;
    return parseGraphicBlackLevel(raw);
  } catch (err) {
    return GRAPHIC_BLACK_SETTING.defaultValue;
  }
}

export function writeGraphicBlackSetting(storage, level, key = GRAPHIC_BLACK_SETTING_KEY) {
  if (!storage) return false;
  try {
    storage.setItem(key, parseGraphicBlackLevel(level));
    return true;
  } catch (err) {
    return false;
  }
}

export function nextGraphicBlackLevel(level) {
  const cur = parseGraphicBlackLevel(level);
  const i = GRAPHIC_BLACK_LEVELS.indexOf(cur);
  return GRAPHIC_BLACK_LEVELS[(i + 1) % GRAPHIC_BLACK_LEVELS.length];
}

// Night eases the ink so interiors and moonlit roads stay readable.
export function graphicBlackIntensityFor(progress, userIntensity) {
  const user = clamp01(userIntensity);
  const p = clamp01(progress === undefined ? 0.25 : progress);
  const night = smooth(0.70, 1.0, p);
  return user * (1 - night * 0.42);
}

export function shaftCountForQuality(level) {
  const q = Math.max(0, Math.min(2, Math.round(Number(level)) || 0));
  return SHAFT_QUALITY_CAPS[q];
}

// Pure vignette math. health 0..100. Returns overlay strengths 0..1.
export function healthVignetteState({
  health = 100, prevHealth = 100, dead = false, damageAge = Infinity, pulseT = 0,
} = {}) {
  const hp = clamp(Number(health), 0, 100);
  const prev = clamp(Number(prevHealth), 0, 100);
  const hurt = hp < prev - 0.05;
  const low = hp <= 35 ? clamp01((35 - hp) / 35) : 0;
  const age = Number.isFinite(damageAge) ? damageAge : Infinity;
  const flash = hurt ? 1 : (age < 0.45 ? clamp01(1 - age / 0.45) : 0);
  const pulse = low > 0 ? (0.55 + 0.45 * Math.sin((pulseT || 0) * 4.2)) * low : 0;
  const death = dead || hp <= 0 ? 1 : 0;
  const ink = clamp01(0.10 + low * 0.42 + flash * 0.28 + death * 0.55);
  const red = clamp01(low * 0.55 + flash * 0.70 + death * 0.80 + pulse * 0.25);
  return {
    health: hp,
    low,
    flash,
    pulse,
    death,
    ink,
    red,
    visible: ink > 0.12 || red > 0.08 || death > 0,
  };
}

const FOG_MIX = 'gl_FragColor.rgb = mix( gl_FragColor.rgb, fogColor, fogFactor );';

// Build the patched fog chunk. Intensity 0 returns the original mix only.
export function graphicBlackFogChunk(originalChunk, intensity) {
  const src = typeof originalChunk === 'string' ? originalChunk : '';
  const k = clamp01(intensity);
  if (k <= 0.001 || !src.includes(FOG_MIX)) return src;
  const extra = [
    FOG_MIX,
    '\tfloat rswGb = fogFactor * ' + k.toFixed(3) + ';',
    '\tgl_FragColor.rgb *= 1.0 - rswGb * 0.34;',
    '\tfloat rswGbL = dot( gl_FragColor.rgb, vec3( 0.2126, 0.7152, 0.0722 ) );',
    '\tgl_FragColor.rgb = mix( gl_FragColor.rgb, vec3( rswGbL * 0.92 ), rswGb * 0.22 );',
  ].join('\n');
  return src.replace(FOG_MIX, extra);
}

const SHAFT_VERT = /* glsl */`
varying vec2 vUv;
void main() {
  vUv = uv;
#ifdef USE_INSTANCING
  vec4 mv = modelViewMatrix * instanceMatrix * vec4(position, 1.0);
#else
  vec4 mv = modelViewMatrix * vec4(position, 1.0);
#endif
  gl_Position = projectionMatrix * mv;
}
`;

const SHAFT_FRAG = /* glsl */`
uniform vec3 uColor;
uniform float uOpacity;
varying vec2 vUv;
void main() {
  float shaft = smoothstep(0.50, 0.0, abs(vUv.x - 0.5) * 2.15);
  shaft *= smoothstep(0.0, 0.16, vUv.y) * smoothstep(1.0, 0.52, vUv.y);
  float a = shaft * uOpacity;
  if (a < 0.004) discard;
  gl_FragColor = vec4(uColor, a);
}
`;

const STYLE_ID = 'rsw-graphic-black-style';
const VIGNETTE_ID = 'rsw-gb-vignette';

const VIGNETTE_CSS = `
#${VIGNETTE_ID} {
  position: fixed; inset: 0; z-index: 6; pointer-events: none;
  opacity: 0; transition: opacity .18s linear;
  background:
    radial-gradient(ellipse at center, rgba(0,0,0,0) 42%, rgba(18,6,6,0.0) 68%, rgba(8,4,4,0.55) 100%);
  box-shadow: inset 0 0 0 0 rgba(8,6,5,0);
}
#${VIGNETTE_ID}.gb-on { opacity: 1; }
#${VIGNETTE_ID}.gb-dead {
  background:
    radial-gradient(ellipse at center, rgba(20,0,0,0.18) 20%, rgba(8,2,2,0.72) 100%);
}
@media (prefers-reduced-motion: reduce) {
  #${VIGNETTE_ID} { transition: none; }
}
`;

function ensureDom() {
  if (typeof document === 'undefined') return null;
  if (!document.getElementById(STYLE_ID)) {
    const style = document.createElement('style');
    style.id = STYLE_ID;
    style.textContent = VIGNETTE_CSS;
    document.head.appendChild(style);
  }
  let el = document.getElementById(VIGNETTE_ID);
  if (!el) {
    el = document.createElement('div');
    el.id = VIGNETTE_ID;
    el.setAttribute('aria-hidden', 'true');
    document.body.appendChild(el);
  }
  return el;
}

export function createGraphicBlack(opts = {}) {
  const THREE = opts.THREE;
  if (!THREE) throw new Error('createGraphicBlack needs THREE');
  if (!opts.scene || !opts.camera) throw new Error('createGraphicBlack needs scene and camera');

  const scene = opts.scene;
  const camera = opts.camera;
  const storage = opts.storage || null;
  const originalFog = THREE.ShaderChunk && THREE.ShaderChunk.fog_fragment
    ? THREE.ShaderChunk.fog_fragment
    : '';

  let level = opts.level !== undefined
    ? parseGraphicBlackLevel(opts.level)
    : readGraphicBlackSetting(storage);
  let quality = Math.max(0, Math.min(2, Math.round(Number(opts.quality) || 0)));
  let disposed = false;
  let progress = 0.25;
  let appliedIntensity = -1;
  let lastHealth = 100;
  let damageAge = Infinity;
  let pulseT = 0;
  let dead = false;
  let lootCueOn = false;

  const group = new THREE.Group();
  group.name = 'rsw-graphic-black';
  scene.add(group);

  const shaftGeo = new THREE.PlaneGeometry(1, 1);
  const shaftMat = new THREE.ShaderMaterial({
    name: 'rsw_graphic_black_shaft',
    uniforms: {
      uColor: { value: new THREE.Color(0xffd2a0) },
      uOpacity: { value: 0 },
    },
    vertexShader: SHAFT_VERT,
    fragmentShader: SHAFT_FRAG,
    transparent: true,
    depthWrite: false,
    depthTest: true,
    blending: THREE.AdditiveBlending,
    side: THREE.DoubleSide,
    fog: false,
    toneMapped: false,
  });
  const shafts = new THREE.InstancedMesh(shaftGeo, shaftMat, SHAFT_CAP);
  shafts.name = 'rsw-gb-shafts';
  shafts.count = 0;
  shafts.frustumCulled = false;
  shafts.castShadow = false;
  shafts.receiveShadow = false;
  shafts.renderOrder = 3;
  group.add(shafts);

  const lootGeo = new THREE.RingGeometry(0.42, 0.58, 20);
  lootGeo.rotateX(-Math.PI / 2);
  const lootMat = new THREE.MeshBasicMaterial({
    color: 0x1a120c,
    transparent: true,
    opacity: 0,
    depthWrite: false,
    side: THREE.DoubleSide,
    fog: false,
  });
  const lootRing = new THREE.Mesh(lootGeo, lootMat);
  lootRing.name = 'rsw-gb-loot-cue';
  lootRing.visible = false;
  lootRing.frustumCulled = false;
  lootRing.renderOrder = 4;
  group.add(lootRing);

  const vignette = ensureDom();

  const _m = new THREE.Matrix4();
  const _p = new THREE.Vector3();
  const _q = new THREE.Quaternion();
  const _s = new THREE.Vector3();
  const _sun = new THREE.Vector3(0, 1, 0);
  const _cam = new THREE.Vector3();
  const _right = new THREE.Vector3();
  const _up = new THREE.Vector3(0, 1, 0);

  function userIntensity() {
    return GRAPHIC_BLACK_INTENSITY[level] || 0;
  }

  function liveIntensity() {
    return graphicBlackIntensityFor(progress, userIntensity());
  }

  function markMaterialsDirty() {
    scene.traverse((obj) => {
      if (!obj || !obj.material) return;
      const mats = Array.isArray(obj.material) ? obj.material : [obj.material];
      for (const m of mats) {
        if (m) m.needsUpdate = true;
      }
    });
  }

  function applyFogPatch(force) {
    if (!THREE.ShaderChunk || !originalFog) return liveIntensity();
    const next = Math.round(liveIntensity() * 20) / 20;
    if (!force && next === appliedIntensity) return next;
    appliedIntensity = next;
    THREE.ShaderChunk.fog_fragment = graphicBlackFogChunk(originalFog, next);
    markMaterialsDirty();
    return next;
  }

  function restoreFogPatch() {
    if (THREE.ShaderChunk && originalFog) {
      THREE.ShaderChunk.fog_fragment = originalFog;
      markMaterialsDirty();
    }
    appliedIntensity = -1;
  }

  function writeShafts(sunDir, night01, cam) {
    const cap = shaftCountForQuality(quality);
    const intensity = liveIntensity();
    if (intensity <= 0.02 || cap <= 0) {
      shafts.count = 0;
      shafts.visible = false;
      shaftMat.uniforms.uOpacity.value = 0;
      return 0;
    }
    _sun.copy(sunDir);
    if (_sun.lengthSq() < 1e-8) _sun.set(0, 1, 0);
    _sun.normalize();
    const sunUp = _sun.y;
    const dayAmt = clamp01((sunUp + 0.02) / 0.35);
    const moonAmt = night01 * clamp01(0.55 - sunUp);
    const show = Math.max(dayAmt * 0.85, moonAmt);
    if (show < 0.04) {
      shafts.count = 0;
      shafts.visible = false;
      return 0;
    }
    if (cam && cam.position) _cam.copy(cam.position);
    else _cam.set(0, 2, 0);
    _right.set(-_sun.z, 0, _sun.x);
    if (_right.lengthSq() < 1e-6) _right.set(1, 0, 0);
    _right.normalize();

    const warm = night01 > 0.55;
    shaftMat.uniforms.uColor.value.set(warm ? 0xb9c8de : 0xffd2a0);
    const opacity = clamp(0.045 + 0.10 * show * intensity, 0, 0.16);
    shaftMat.uniforms.uOpacity.value = opacity;

    const n = Math.min(cap, SHAFT_CAP);
    for (let i = 0; i < n; i++) {
      const spread = (i - (n - 1) * 0.5) * 0.18;
      _p.copy(_cam).addScaledVector(_sun, 18 + i * 3.5);
      _p.addScaledVector(_right, spread * 14);
      _p.y += 6 + i * 1.2;
      _q.setFromUnitVectors(_up, _sun);
      const w = 7.5 + i * 1.4;
      const h = 28 + i * 4;
      _s.set(w, h, 1);
      _m.compose(_p, _q, _s);
      shafts.setMatrixAt(i, _m);
    }
    shafts.count = n;
    shafts.instanceMatrix.needsUpdate = true;
    shafts.visible = true;
    return n;
  }

  function writeLootCue(loot, player, dt) {
    lootCueOn = false;
    if (liveIntensity() <= 0.02 || !loot || !player) {
      lootRing.visible = false;
      lootMat.opacity = 0;
      return false;
    }
    const dx = loot.x - player.x;
    const dy = (loot.y !== undefined ? loot.y : 0) - player.y;
    const dist = Math.hypot(dx, dy);
    if (!(dist <= LOOT_CUE_RANGE_M) || loot.empty) {
      lootRing.visible = false;
      lootMat.opacity = 0;
      return false;
    }
    const gy = Number.isFinite(loot.groundY) ? loot.groundY : (player.z || 0);
    lootRing.position.set(loot.x, gy + 0.05, -loot.y);
    const pulse = 0.92 + 0.08 * Math.sin(pulseT * 3.4);
    lootRing.scale.setScalar(pulse);
    lootMat.opacity = clamp(0.28 + 0.22 * liveIntensity(), 0, 0.55);
    lootRing.visible = true;
    lootCueOn = true;
    void dt;
    return true;
  }

  function writeVignette(state) {
    if (!vignette) return state;
    vignette.classList.toggle('gb-on', !!state.visible);
    vignette.classList.toggle('gb-dead', state.death > 0.5);
    const inkA = (0.22 + state.ink * 0.55).toFixed(3);
    const redA = (state.red * 0.55).toFixed(3);
    vignette.style.boxShadow = 'inset 0 0 0 ' + (6 + state.ink * 10).toFixed(1)
      + 'px rgba(8,6,5,' + inkA + '), inset 0 0 '
      + (48 + state.red * 70).toFixed(0) + 'px rgba(92,10,10,' + redA + ')';
    vignette.style.opacity = state.visible ? '1' : '0';
    return state;
  }

  function setLevel(next, persist = true) {
    if (disposed) return level;
    level = parseGraphicBlackLevel(next);
    if (persist) writeGraphicBlackSetting(storage, level);
    applyFogPatch(true);
    if (level === 'off') {
      shafts.visible = false;
      shafts.count = 0;
      lootRing.visible = false;
    }
    return level;
  }

  function cycle() {
    return setLevel(nextGraphicBlackLevel(level));
  }

  function setQuality(q) {
    quality = Math.max(0, Math.min(2, Math.round(Number(q) || 0)));
    return quality;
  }

  function setDead(on) {
    dead = !!on;
    return dead;
  }

  function update(dt, env = {}) {
    if (disposed) return debug();
    const step = clamp(dt, 0, 0.1);
    pulseT += step;
    if (Number.isFinite(env.progress)) progress = clamp01(env.progress);
    applyFogPatch(false);

    const health = Number.isFinite(env.health) ? env.health : lastHealth;
    if (health < lastHealth - 0.05) damageAge = 0;
    else damageAge += step;
    const vig = healthVignetteState({
      health,
      prevHealth: lastHealth,
      dead: dead || env.dead,
      damageAge,
      pulseT,
    });
    lastHealth = health;
    if (level === 'off') vig.visible = false;
    writeVignette(vig);

    let sunDir = env.sunDir;
    if (!sunDir && env.sun && env.sun.position) {
      if (env.sun.target && env.sun.target.position) {
        _sun.copy(env.sun.position).sub(env.sun.target.position);
        sunDir = _sun;
      } else {
        sunDir = env.sun.position;
      }
    }
    if (!sunDir) sunDir = _sun;
    const night01 = clamp01(env.night01 !== undefined ? env.night01 : smooth(0.62, 0.92, progress));
    writeShafts(sunDir, night01, env.camera || camera);
    writeLootCue(env.loot, env.player, step);
    return debug();
  }

  function debug() {
    return {
      level,
      quality,
      intensity: +liveIntensity().toFixed(3),
      userIntensity: userIntensity(),
      fogPatched: appliedIntensity > 0.001,
      shafts: shafts.count,
      shaftCap: shaftCountForQuality(quality),
      shaftOpacity: +shaftMat.uniforms.uOpacity.value.toFixed(3),
      lootCue: lootCueOn,
      dead,
      health: lastHealth,
      drawCalls: (shafts.visible && shafts.count > 0 ? 1 : 0) + (lootRing.visible ? 1 : 0),
      vignette: !!(vignette && vignette.classList.contains('gb-on')),
    };
  }

  function dispose() {
    if (disposed) return;
    disposed = true;
    restoreFogPatch();
    scene.remove(group);
    shaftGeo.dispose();
    shaftMat.dispose();
    lootGeo.dispose();
    lootMat.dispose();
    if (vignette && vignette.parentNode) vignette.parentNode.removeChild(vignette);
    const style = typeof document !== 'undefined' ? document.getElementById(STYLE_ID) : null;
    if (style && style.parentNode) style.parentNode.removeChild(style);
  }

  applyFogPatch(true);

  return {
    group,
    update,
    setLevel,
    cycle,
    setQuality,
    setDead,
    getLevel: () => level,
    getSetting: () => ({ ...GRAPHIC_BLACK_SETTING, value: level }),
    debug,
    dispose,
  };
}
