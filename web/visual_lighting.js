// Visual lighting upgrade for Rogersville Skate World.
//
// This module augments the existing sun and hemisphere light. It does not
// replace them. It adds:
//   - a cool sky fill from the side opposite the sun,
//   - a warm ground-bounce hemisphere light,
//   - tighter, higher-quality sun shadow settings,
//   - a procedural PMREM environment map for PBR reflections and ambient light.
//
// The environment map is regenerated only when setPreset() receives a new
// preset. update() is allocation-free and only moves the fill light with the
// player. Quality 0 disables the extra lights and uses the cheapest shadow
// settings; quality 2 uses the best settings.
//
// No external assets. No ray tracing. This is an approximation of bounced
// light and image-based lighting, not a GI solver.

import * as THREE from './three.module.js';

const QUALITY = {
  0: {
    shadowSize: 512,
    shadowExtent: 30,
    shadowFar: 150,
    bias: -0.0008,
    normalBias: 0.05,
    radius: 1,
    envIntensity: 0,
    fillScale: 0,
    bounceScale: 0,
  },
  1: {
    shadowSize: 1024,
    shadowExtent: 44,
    shadowFar: 220,
    bias: -0.0005,
    normalBias: 0.035,
    radius: 2,
    envIntensity: 0.32,
    fillScale: 0.75,
    bounceScale: 0.8,
  },
  2: {
    shadowSize: 2048,
    shadowExtent: 55,
    shadowFar: 260,
    bias: -0.00035,
    normalBias: 0.025,
    radius: 3,
    envIntensity: 0.5,
    fillScale: 1,
    bounceScale: 1,
  },
};

// Noon is the shipped default. The game passes its own preset object, so this
// is only a safe fallback for a test page or a missing preset.
const DEFAULT_PRESET = {
  sun: 0xfff2dc,
  sunI: 3.1,
  sunPos: [-70, 118, 55],
  hemiSky: 0xd6e6f4,
  hemiGround: 0x6b7050,
  hemiI: 0.5,
  fog: 0xcfd6d2,
  sky: 0xffffff,
  exposure: 0.95,
};

const clamp = (v, lo, hi) => Math.min(hi, Math.max(lo, v));

function colorFrom(value, fallback) {
  if (value && value.isColor) return value;
  if (typeof value === 'number') return new THREE.Color(value);
  return new THREE.Color(fallback);
}

function makeEnvironmentScene() {
  const envScene = new THREE.Scene();
  const uniforms = {
    uSkyTop: { value: new THREE.Color(0xd6e6f4) },
    uSkyHorizon: { value: new THREE.Color(0xcfd6d2) },
    uGround: { value: new THREE.Color(0x6b7050) },
    uSunColor: { value: new THREE.Color(0xfff2dc) },
    uSunDir: { value: new THREE.Vector3(0, 1, 0) },
    uSunIntensity: { value: 1 },
    uNight: { value: 0 },
  };
  const material = new THREE.ShaderMaterial({
    name: 'rsw_visual_lighting_env',
    side: THREE.BackSide,
    depthWrite: false,
    depthTest: false,
    uniforms,
    vertexShader: [
      'varying vec3 vWorldDir;',
      'void main() {',
      '  vec4 world = modelMatrix * vec4(position, 1.0);',
      '  vWorldDir = normalize(world.xyz);',
      '  gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);',
      '}',
    ].join('\n'),
    fragmentShader: [
      'uniform vec3 uSkyTop;',
      'uniform vec3 uSkyHorizon;',
      'uniform vec3 uGround;',
      'uniform vec3 uSunColor;',
      'uniform vec3 uSunDir;',
      'uniform float uSunIntensity;',
      'uniform float uNight;',
      'varying vec3 vWorldDir;',
      'void main() {',
      '  vec3 dir = normalize(vWorldDir);',
      '  float up = smoothstep(-0.02, 0.72, dir.y);',
      '  vec3 col = mix(uSkyHorizon, uSkyTop, up);',
      '  float below = smoothstep(0.0, -0.28, dir.y);',
      '  col = mix(col, uGround, below);',
      // A warm horizon band. It reads as haze, not as a second sun.
      '  float horizon = pow(1.0 - abs(dir.y), 6.0);',
      '  col += uSunColor * horizon * 0.035 * uSunIntensity;',
      // Sun/moon disk and a soft glow. The disk is small so PMREM does not
      // smear a huge white blob across every reflection.
      '  float d = max(dot(dir, normalize(uSunDir)), 0.0);',
      '  float disk = smoothstep(0.99955, 0.99992, d);',
      '  float glow = pow(d, 48.0) * 0.22 + pow(d, 10.0) * 0.06;',
      '  col += uSunColor * (disk * 6.0 + glow) * uSunIntensity;',
      // Night keeps a little blue ambient so black materials do not go pure
      // black. Stars are the atmosphere module's job, not the probe's.
      '  col += vec3(0.012, 0.018, 0.032) * uNight;',
      '  gl_FragColor = vec4(col, 1.0);',
      '}',
    ].join('\n'),
  });
  const mesh = new THREE.Mesh(new THREE.SphereGeometry(50, 32, 16), material);
  mesh.name = 'rsw_visual_lighting_env_sphere';
  mesh.frustumCulled = false;
  envScene.add(mesh);
  return { envScene, mesh, material, uniforms };
}

export function createVisualLighting({ scene, renderer, sun, hemi, camera } = {}) {
  if (!scene || !renderer || !sun) {
    throw new Error('createVisualLighting needs scene, renderer and sun');
  }

  const hemiRef = hemi || null;
  const cameraRef = camera || null;
  const canvas = renderer.domElement || null;

  // Save what we change so dispose() can put the scene back.
  const original = {
    environment: scene.environment || null,
    environmentIntensity: scene.environmentIntensity,
    shadow: {
      mapSize: sun.shadow.mapSize.clone(),
      left: sun.shadow.camera.left,
      right: sun.shadow.camera.right,
      top: sun.shadow.camera.top,
      bottom: sun.shadow.camera.bottom,
      near: sun.shadow.camera.near,
      far: sun.shadow.camera.far,
      bias: sun.shadow.bias,
      normalBias: sun.shadow.normalBias,
      radius: sun.shadow.radius,
    },
  };

  // Default to the medium path. The game can raise this to 2 on desktop or
  // lower it to 0 on a weak phone. This keeps the module safe if the caller
  // forgets to set quality.
  let quality = 1;
  let presetName = '';
  let presetKey = '';
  let disposed = false;
  let contextLost = false;
  let envRT = null;
  let pmrem = null;
  let env = null;
  let baseFill = 0.3;
  let baseBounce = 0.16;
  let sunIntensity = 1;
  let envBuilds = 0;
  let lastShadowQuality = -1;

  // Cool fill from the side opposite the sun. No shadow: it is a fill.
  const fill = new THREE.DirectionalLight(0xbfd8ff, baseFill);
  fill.name = 'rsw_visual_sky_fill';
  fill.castShadow = false;
  fill.target = new THREE.Object3D();
  fill.target.name = 'rsw_visual_sky_fill_target';
  scene.add(fill);
  scene.add(fill.target);

  // Warm bounce from below. A hemisphere light with a black sky color only
  // adds light to downward-facing surfaces, which is what a ground bounce does.
  const bounce = new THREE.HemisphereLight(0x000000, 0xffc98a, baseBounce);
  bounce.name = 'rsw_visual_ground_bounce';
  scene.add(bounce);

  // Reused objects: update() must not allocate.
  const _sunDir = new THREE.Vector3(0, 1, 0);
  const _fillPos = new THREE.Vector3();
  const _target = new THREE.Vector3();
  const _sunColor = new THREE.Color(0xfff2dc);
  const _skyColor = new THREE.Color(0xd6e6f4);
  const _groundColor = new THREE.Color(0x6b7050);
  const _horizonColor = new THREE.Color(0xcfd6d2);
  const _coolColor = new THREE.Color(0x9fc4ff);
  const _warmColor = new THREE.Color(0xffc98a);

  function applyShadowSettings() {
    const q = QUALITY[quality];
    const maxSize = (renderer.capabilities && renderer.capabilities.maxTextureSize) || 2048;
    const size = Math.min(q.shadowSize, maxSize);
    sun.shadow.mapSize.set(size, size);
    // A size change needs a fresh shadow map. Dispose the old one so the
    // renderer allocates the new size on the next shadow pass.
    if (sun.shadow.map) {
      sun.shadow.map.dispose();
      sun.shadow.map = null;
    }
    sun.shadow.camera.left = -q.shadowExtent;
    sun.shadow.camera.right = q.shadowExtent;
    sun.shadow.camera.top = q.shadowExtent;
    sun.shadow.camera.bottom = -q.shadowExtent;
    sun.shadow.camera.near = 1;
    sun.shadow.camera.far = q.shadowFar;
    sun.shadow.camera.updateProjectionMatrix();
    sun.shadow.bias = q.bias;
    sun.shadow.normalBias = q.normalBias;
    sun.shadow.radius = q.radius;
    sun.shadow.needsUpdate = true;
  }

  function applyQuality() {
    const q = QUALITY[quality];
    fill.visible = quality > 0;
    bounce.visible = quality > 0;
    fill.intensity = baseFill * q.fillScale;
    bounce.intensity = baseBounce * q.bounceScale;
    if (quality > 0 && envRT) {
      scene.environment = envRT.texture;
      scene.environmentIntensity = q.envIntensity;
    } else {
      // Quality 0 turns off our probe. If the scene already had an
      // environment before this module, keep it instead of clobbering it.
      scene.environment = original.environment;
      scene.environmentIntensity = original.environment ? original.environmentIntensity : 0;
    }
    // setPreset() calls applyQuality() too; only reallocate the shadow map
    // when the quality tier actually changes. Rebuilding it on every time of
    // day would re-create a 1024/2048 shadow map needlessly.
    if (lastShadowQuality !== quality) {
      lastShadowQuality = quality;
      applyShadowSettings();
    }
  }

  function buildEnvironment() {
    // A lost context cannot render a PMREM probe. The restore handler clears
    // the old targets and calls this again with the latest preset colors.
    if (contextLost) return false;
    // Quality 0 samples no environment. Do not allocate a PMREM target that
    // nothing will use; setQuality() builds it lazily if the tier goes up.
    if (quality <= 0) {
      if (envRT) {
        envRT.dispose();
        envRT = null;
      }
      return false;
    }
    if (!env) env = makeEnvironmentScene();
    if (!pmrem) {
      pmrem = new THREE.PMREMGenerator(renderer);
      pmrem.compileCubemapShader();
    }
    const u = env.uniforms;
    u.uSkyTop.value.copy(_skyColor);
    u.uSkyHorizon.value.copy(_horizonColor);
    u.uGround.value.copy(_groundColor);
    u.uSunColor.value.copy(_sunColor);
    u.uSunDir.value.copy(_sunDir);
    u.uSunIntensity.value = sunIntensity;
    u.uNight.value = presetName === 'Night' ? 1 : 0;

    if (envRT) {
      envRT.dispose();
      envRT = null;
    }
    // sigma 0.04 softens the sun disk a little. near/far cover the 50 m sphere.
    envRT = pmrem.fromScene(env.envScene, 0.04, 0.1, 100);
    envBuilds += 1;
    scene.environment = envRT.texture;
    scene.environmentIntensity = QUALITY[quality].envIntensity;
    return true;
  }

  function setPreset(name, preset) {
    if (disposed) return false;
    const p = preset || DEFAULT_PRESET;
    const label = name || 'Custom';
    const key = [
      label,
      p.sun, p.sunI, p.hemiSky, p.hemiGround, p.hemiI, p.fog, p.sky,
      Array.isArray(p.sunPos) ? p.sunPos.join(',') : '',
    ].join('|');
    if (key === presetKey && envRT) return false;
    presetName = label;
    presetKey = key;

    _sunColor.copy(colorFrom(p.sun, sun.color));
    _skyColor.copy(colorFrom(p.hemiSky, hemiRef ? hemiRef.color : 0xd6e6f4));
    _groundColor.copy(colorFrom(p.hemiGround, hemiRef ? hemiRef.groundColor : 0x6b7050));
    _horizonColor.copy(colorFrom(p.fog, p.sky !== undefined ? p.sky : 0xcfd6d2));

    if (Array.isArray(p.sunPos) && p.sunPos.length >= 3) {
      _sunDir.set(+p.sunPos[0] || 0, +p.sunPos[1] || 0, +p.sunPos[2] || 0);
    } else {
      _sunDir.copy(sun.position).sub(sun.target ? sun.target.position : _target);
    }
    if (_sunDir.lengthSq() < 1e-8) _sunDir.set(0, 1, 0);
    _sunDir.normalize();

    const sunI = Number.isFinite(+p.sunI) ? +p.sunI : (sun.intensity || 3.1);
    const hemiI = Number.isFinite(+p.hemiI) ? +p.hemiI : (hemiRef ? hemiRef.intensity : 0.5);
    const day = clamp(sunI / 3.1, 0.2, 1.4);
    const night = label === 'Night' || sunI < 1.0;
    sunIntensity = clamp(sunI / 3.1, 0.2, 1.4);
    baseFill = (0.2 + 0.12 * clamp(hemiI / 0.5, 0, 1.5)) * (night ? 0.55 : 1);
    baseBounce = (0.12 + 0.06 * day) * (night ? 0.6 : 1);

    fill.color.copy(_skyColor).lerp(_coolColor, 0.35);
    bounce.color.set(0x000000);
    bounce.groundColor.copy(_groundColor).lerp(_warmColor, 0.25);

    if (quality > 0 && !contextLost) buildEnvironment();
    else if (quality <= 0 && envRT) {
      // Release the probe while the off tier is active. scene.environment is
      // restored to the caller's original value by applyQuality().
      envRT.dispose();
      envRT = null;
    }
    applyQuality();
    return true;
  }

  function setQuality(level) {
    if (disposed) return quality;
    const next = clamp(Math.round(Number(level) || 0), 0, 2);
    if (next === quality) return quality;
    quality = next;
    if (quality > 0 && !envRT && !contextLost) buildEnvironment();
    else if (quality <= 0 && envRT) {
      envRT.dispose();
      envRT = null;
    }
    applyQuality();
    return quality;
  }

  function update(dt, player) {
    if (disposed) return;
    const px = player && Number.isFinite(player.x) ? player.x : 0;
    const py = player && Number.isFinite(player.y) ? player.y : 0;
    // Map Y is three's -Z, the same convention as the game.
    _target.set(px, 0, -py);
    fill.target.position.copy(_target);
    fill.target.updateMatrixWorld();
    // Opposite side of the sun, lifted so it reads as sky fill, not a rim.
    // Use the sun's horizontal direction only: subtracting the full vector
    // would put the fill below ground when the sun is high.
    _fillPos.set(
      _target.x - _sunDir.x * 80,
      _target.y + 40,
      _target.z - _sunDir.z * 80
    );
    fill.position.copy(_fillPos);
    // The hemisphere bounce is global; its position stays at the default up.
    // camera is accepted for API symmetry and future screen-space work.
    void dt;
    void cameraRef;
  }

  function onContextLost() {
    contextLost = true;
  }

  function onContextRestored() {
    if (disposed) return;
    contextLost = false;
    // PMREM's internal render targets do not survive a context loss.
    if (pmrem) {
      pmrem.dispose();
      pmrem = null;
    }
    if (envRT) {
      envRT.dispose();
      envRT = null;
    }
    if (quality > 0 && presetKey) buildEnvironment();
    // Force the shadow settings to be re-applied: the old shadow target's GPU
    // storage did not survive the context loss.
    lastShadowQuality = -1;
    applyQuality();
  }

  if (canvas && canvas.addEventListener) {
    canvas.addEventListener('webglcontextlost', onContextLost, false);
    canvas.addEventListener('webglcontextrestored', onContextRestored, false);
  }

  function dispose() {
    if (disposed) return;
    disposed = true;
    if (canvas && canvas.removeEventListener) {
      canvas.removeEventListener('webglcontextlost', onContextLost, false);
      canvas.removeEventListener('webglcontextrestored', onContextRestored, false);
    }
    fill.visible = false;
    bounce.visible = false;
    scene.remove(fill);
    scene.remove(fill.target);
    scene.remove(bounce);
    if (fill.dispose) fill.dispose();
    if (bounce.dispose) bounce.dispose();
    if (envRT) {
      if (scene.environment === envRT.texture || scene.environment === null) {
        scene.environment = original.environment;
      }
      envRT.dispose();
      envRT = null;
    } else {
      scene.environment = original.environment;
    }
    scene.environmentIntensity = original.environmentIntensity;
    if (env) {
      env.envScene.remove(env.mesh);
      env.mesh.geometry.dispose();
      env.material.dispose();
      env = null;
    }
    if (pmrem) {
      pmrem.dispose();
      pmrem = null;
    }
    // Restore the sun shadow settings we changed.
    const s = original.shadow;
    sun.shadow.mapSize.copy(s.mapSize);
    if (sun.shadow.map) {
      sun.shadow.map.dispose();
      sun.shadow.map = null;
    }
    sun.shadow.camera.left = s.left;
    sun.shadow.camera.right = s.right;
    sun.shadow.camera.top = s.top;
    sun.shadow.camera.bottom = s.bottom;
    sun.shadow.camera.near = s.near;
    sun.shadow.camera.far = s.far;
    sun.shadow.camera.updateProjectionMatrix();
    sun.shadow.bias = s.bias;
    sun.shadow.normalBias = s.normalBias;
    sun.shadow.radius = s.radius;
    sun.shadow.needsUpdate = true;
  }

  function debug() {
    return {
      disposed,
      quality,
      preset: presetName,
      envReady: !!envRT,
      envBuilds,
      contextLost,
      envIntensity: scene.environmentIntensity,
      fill: {
        visible: fill.visible,
        intensity: +fill.intensity.toFixed(3),
        color: '#' + fill.color.getHexString(),
      },
      bounce: {
        visible: bounce.visible,
        intensity: +bounce.intensity.toFixed(3),
        groundColor: '#' + bounce.groundColor.getHexString(),
      },
      shadow: {
        mapSize: sun.shadow.mapSize.x,
        extent: sun.shadow.camera.right,
        far: sun.shadow.camera.far,
        bias: sun.shadow.bias,
        normalBias: sun.shadow.normalBias,
        radius: sun.shadow.radius,
      },
      sunDir: { x: +_sunDir.x.toFixed(3), y: +_sunDir.y.toFixed(3), z: +_sunDir.z.toFixed(3) },
    };
  }

  // Start on the shipped Noon look. The game will call setPreset() again with
  // its own preset, which is cheap because the key is unchanged.
  setPreset('Noon', DEFAULT_PRESET);

  return { update, setPreset, setQuality, dispose, debug };
}
