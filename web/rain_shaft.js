// Rogersville: storm rain shaft (atmosphere S5).
//
// One tall curved translucent card that stands under the nimbus base 160 m
// from the camera (the plan's 120-220 m band): a partial cylinder around the
// camera, open, seen from inside, with a procedural canvas texture of soft
// vertical rain streaks. It is a distant grey curtain that connects the cloud
// wall to the ground; the near drops are the LineSegments in game.js.
//
// Rules: one mesh, one draw call, alpha 0.18, shown only while rainRate > 0.4,
// and off at Q0 (visual quality 0). No exterior assets: the texture is drawn
// with a seeded PRNG on a small canvas (white/grey streaks with alpha), so it
// adds no file and no atlas. The scene lighting does not touch it
// (MeshBasicMaterial), so it costs no per-pixel lighting.

export const RAIN_SHAFT = Object.freeze({
  minRainRate: 0.4,     // shown only when rainRate > 0.4
  opacity: 0.18,        // card alpha
  radiusM: 160,         // distance from the camera, inside 120-220 m
  heightM: 150,         // top (cloud base) to bottom
  bottomM: -8,          // bottom sits a little below the camera/ground
  arcRad: 0.95,         // curved span (~152 m wide at 160 m)
  color: 0xcbd5dd,      // grey-blue curtain tone (0.18 alpha over the storm sky)
  minQuality: 1,        // Q0 off
  textureW: 64,
  textureH: 256,
});

const clamp01 = v => Math.min(1, Math.max(0, Number.isFinite(v) ? v : 0));

// Should the shaft be drawn this frame?
export function rainShaftVisible(rainRate, quality) {
  return ((Number(quality) || 0) >= RAIN_SHAFT.minQuality)
    && (Number(rainRate) || 0) > RAIN_SHAFT.minRainRate;
}

function mulberry32(seed) {
  let a = seed >>> 0;
  return function rng() {
    a = (a + 0x6D2B79F5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

// Deterministic streak pattern for the shaft texture: rows of vertical bands
// with varying alpha, dense at the top (under the nimbus) and thinning down.
// Returns an alpha grid (0..1) of w x h; also used by tests.
export function rainShaftAlphaGrid(w = RAIN_SHAFT.textureW, h = RAIN_SHAFT.textureH, seed = 0x5a17) {
  const rng = mulberry32(seed);
  const cols = new Float32Array(w);
  // Curtain bands: a third of the columns are thin gaps, a third are soft
  // streaks and a third are dense streaks, so at alpha 0.18 the card reads as
  // falling rain curtains and not as a flat veil.
  for (let x = 0; x < w; x++) {
    const r = rng();
    cols[x] = r < 0.34 ? 0.05 + rng() * 0.11 : (r < 0.70 ? 0.52 + rng() * 0.26 : 0.84 + rng() * 0.16);
  }
  const grid = new Float32Array(w * h);
  for (let y = 0; y < h; y++) {
    const v = 1 - y / (h - 1); // 1 top .. 0 bottom
    const fall = 0.45 + 0.55 * v; // denser at the cloud base
    for (let x = 0; x < w; x++) {
      const ripple = 0.80 + 0.20 * Math.sin(x * 1.37 + y * 0.05 + cols[x] * 5);
      grid[y * w + x] = clamp01(cols[x] * fall * ripple);
    }
  }
  return { w, h, data: grid };
}

function buildTexture(THREE, seed) {
  const W = RAIN_SHAFT.textureW, H = RAIN_SHAFT.textureH;
  const { data } = rainShaftAlphaGrid(W, H, seed);
  let tex = null;
  try {
    const c = document.createElement('canvas');
    c.width = W; c.height = H;
    const g = c.getContext && c.getContext('2d');
    if (!g || !g.createImageData) return null;
    const img = g.createImageData(W, H);
    for (let i = 0; i < W * H; i++) {
      const a = data[i];
      img.data[i * 4] = 205;
      img.data[i * 4 + 1] = 214;
      img.data[i * 4 + 2] = 222;
      img.data[i * 4 + 3] = Math.round(a * 255);
    }
    g.putImageData(img, 0, 0);
    tex = new THREE.CanvasTexture(c);
    tex.wrapS = THREE.RepeatWrapping;
    tex.wrapT = THREE.ClampToEdgeWrapping;
    tex.colorSpace = THREE.SRGBColorSpace;
    tex.needsUpdate = true;
  } catch (e) { tex = null; }
  return tex;
}

// Create the shaft. `THREE` is injected like the other visual modules.
export function createRainShaft({ THREE, scene, seed = 0x5a17, quality = 2 } = {}) {
  const S = RAIN_SHAFT;
  let q = Math.max(0, Math.round(Number(quality) || 0));
  let rainRate = 0;
  let visible = false;
  let disposed = false;
  const group = new THREE.Group();
  group.name = 'rain-shaft';
  group.visible = false;
  let mesh = null, tex = null;
  try {
    tex = buildTexture(THREE, seed);
    const geo = new THREE.CylinderGeometry(S.radiusM, S.radiusM, S.heightM, 24, 1, true,
      -S.arcRad / 2, S.arcRad);
    geo.translate(0, S.heightM / 2 + S.bottomM, 0);
    const mat = new THREE.MeshBasicMaterial({
      color: S.color, map: tex || null, transparent: true, opacity: S.opacity,
      depthWrite: false, side: THREE.BackSide, fog: false, toneMapped: true,
    });
    mesh = new THREE.Mesh(geo, mat);
    mesh.frustumCulled = false;
    mesh.renderOrder = 2;
    mesh.visible = false;
    group.add(mesh);
  } catch (e) { mesh = null; }
  if (mesh && scene) scene.add(group);

  // cam: THREE.Camera; yaw: player heading (radians); rainRate: 0..1;
  // quality: current visual tier (atmoForce.quality overrides like mist).
  function update(cam, yaw, rate, qualityLevel) {
    if (disposed || !mesh) return;
    rainRate = Number(rate) || 0;
    if (qualityLevel !== undefined && qualityLevel !== null) q = Math.max(0, Math.round(Number(qualityLevel) || 0));
    visible = rainShaftVisible(rainRate, q);
    group.visible = visible;
    mesh.visible = visible;
    if (!visible) return;
    const p = cam && cam.position ? cam.position : null;
    if (p) group.position.set(p.x, p.y, p.z);
    // The cylinder arc is centred on local +z; forward is (sin yaw, -cos yaw).
    group.rotation.y = Math.PI - (Number(yaw) || 0);
    mesh.material.opacity = S.opacity;
  }

  return {
    group, mesh,
    update,
    setQuality(next) { q = Math.max(0, Math.round(Number(next) || 0)); return q; },
    debug: () => ({
      visible: !!visible, opacity: mesh ? mesh.material.opacity : 0,
      color: '#' + S.color.toString(16).padStart(6, '0'),
      radiusM: S.radiusM, heightM: S.heightM, arcRad: S.arcRad,
      minRainRate: S.minRainRate, rainRate: +rainRate.toFixed(3),
      quality: q, hasTexture: !!tex, drawCalls: visible ? 1 : 0,
    }),
    dispose() {
      disposed = true;
      try { if (scene && group.parent) scene.remove(group); } catch (e) { /* optional */ }
      try { if (mesh) { mesh.geometry.dispose(); mesh.material.dispose(); } } catch (e) { /* optional */ }
      try { if (tex) tex.dispose(); } catch (e) { /* optional */ }
      mesh = null;
    },
  };
}
