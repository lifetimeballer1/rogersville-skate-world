// Lightweight filmic post chain for Rogersville Skate World.
//
// Pass order (quality 1 and 2):
//   scene -> HDR target
//   depth prepass -> half-res depth target (quality 2 only)
//   bright pass -> quarter/half-res target
//   separable blur (horizontal, vertical)
//   composite: bloom + exposure + ACES + warm/cool grade + hand-inked edge
//              (luma, plus depth at Q2) + soft vignette + screen-fixed paper
//              grain + grain + dither -> screen
//
// Screen pass (slice 4): small hand-inked wavy edge from luma (all post tiers)
// and depth (Q2), tiny noise wobble, light paper grain fixed to the screen,
// soft vignette, gentle bloom that only picks fire, lamps and the sun (HDR
// threshold). No chromatic aberration in the game grade; the optional CA
// uniform stays at 0.
//
// Tone mapping is owned here. While the scene is rendered to the HDR target,
// renderer.toneMapping is set to NoToneMapping so ACES is applied exactly once
// in the composite. The renderer's toneMappingExposure is read every frame, so
// the existing time-of-day exposure keeps working. The composite writes sRGB
// directly (custom ShaderMaterial has no automatic colorspace chunk), and
// restores the renderer state afterwards.
//
// Quality 0 is a true off path: renderer.render(scene, camera) is used.
// Quality 1 uses quarter-res bloom and no grain. Quality 2 uses half-res bloom,
// grain and 4x MSAA on the scene target when WebGL2 supports it.
//
// No external addons or assets. No per-frame allocations.
//
// Integration:
//   const post = createVisualPost({ renderer, scene, camera });
//   post.setSize(window.innerWidth, window.innerHeight); // CSS pixels
//   post.setQuality(2);
//   // In the frame loop, replace renderer.render(scene, camera) with:
//   post.render();
//   // On resize, after renderer.setSize(...): post.setSize(w, h);
//   // On quality steps: post.setQuality(0 | 1 | 2);
//   // To follow the game's exposure: post.setExposure(null);
//   // To override it: post.setExposure(1.1);
//   // To tune the look: post.setGrade({ bloomStrength, temperature, ... });
//   // To bypass: post.setEnabled(false);
//   // On teardown: post.dispose();
//
// render() auto-syncs to the renderer drawing buffer, so pixel-ratio changes
// from the existing quality governor are handled without another resize call.
// saveShot() should call post.render() before toDataURL, not renderer.render.

import * as THREE from 'three';

const QUALITY_OFF = 0;
const QUALITY_LOW = 1;
const QUALITY_HIGH = 2;

const FULLSCREEN_VERT = /* glsl */`
varying vec2 vUv;
void main() {
  vUv = uv;
  gl_Position = vec4(position.xy, 0.0, 1.0);
}
`;

const BRIGHT_FRAG = /* glsl */`
uniform sampler2D tScene;
uniform vec2 uTexel;
uniform float uThreshold;
uniform float uKnee;
varying vec2 vUv;

vec3 tap(vec2 uv) { return texture2D(tScene, uv).rgb; }

void main() {
  // Four taps reduce fireflies on small bright highlights.
  vec3 c = tap(vUv + uTexel * vec2(-0.5, -0.5))
         + tap(vUv + uTexel * vec2( 0.5, -0.5))
         + tap(vUv + uTexel * vec2(-0.5,  0.5))
         + tap(vUv + uTexel * vec2( 0.5,  0.5));
  c *= 0.25;

  float br = max(c.r, max(c.g, c.b));
  // Warm emitter lean: fire, lamps and the sun are warm. Warm pixels get a
  // lower bright-pass threshold so they glow gently while cool/neutral sky,
  // road and grass stay below the line. No extra pass or texture tap.
  float warm = smoothstep(0.20, 0.48, (c.r - c.b) / max(br, 1e-4));
  // Night (threshold ~1.0) lets warm emitters glow at a low 0.30 floor;
  // daylight raises the warm cutoff with the grade threshold so sunlit sand
  // and dry grass do not bloom, leaving the sun disk and real emitters.
  float warmTh = 0.30 + max(0.0, uThreshold - 1.05) * 1.8;
  float th = mix(uThreshold, warmTh, warm);
  float knee = max(uKnee, 1e-4);
  float soft = clamp(br - th + knee, 0.0, 2.0 * knee);
  soft = soft * soft / (4.0 * knee);
  float contrib = max(soft, br - th) / max(br, 1e-4);
  gl_FragColor = vec4(c * contrib, 1.0);
}
`;

const BLUR_FRAG = /* glsl */`
uniform sampler2D tInput;
uniform vec2 uTexel;
uniform vec2 uDirection;
varying vec2 vUv;

void main() {
  vec2 off = uTexel * uDirection;
  vec3 c = texture2D(tInput, vUv).rgb * 0.227027;
  c += (texture2D(tInput, vUv + off * 1.384615).rgb
      + texture2D(tInput, vUv - off * 1.384615).rgb) * 0.316216;
  c += (texture2D(tInput, vUv + off * 3.230769).rgb
      + texture2D(tInput, vUv - off * 3.230769).rgb) * 0.070270;
  gl_FragColor = vec4(c, 1.0);
}
`;

const COMPOSITE_FRAG = /* glsl */`
uniform sampler2D tScene;
uniform sampler2D tBloom;
uniform vec2 uResolution;
uniform float uTime;
uniform float uExposure;
uniform float uBloomStrength;
uniform float uTemperature;
uniform float uTint;
uniform float uSaturation;
uniform float uContrast;
uniform vec3 uShadowTint;
uniform vec3 uHighlightTint;
uniform float uGradeStrength;
uniform float uVignette;
uniform float uGrain;
uniform float uDither;
uniform float uCA;
uniform float uSRGB;
uniform float uInk;
uniform float uInkWidth;
uniform float uInkDepth;
uniform float uWobble;
uniform float uInkDepthOn;
uniform sampler2D tDepth;
uniform vec2 uDepthTexel;
uniform float uNear;
uniform float uFar;
uniform float uPaper;
uniform float uLift;
varying vec2 vUv;

float luma3(vec3 c) { return dot(c, vec3(0.2126, 0.7152, 0.0722)); }

vec3 ACESFilmicToneMapping(vec3 color) {
  const mat3 ACESInputMat = mat3(
    vec3(0.59719, 0.07600, 0.02840),
    vec3(0.35458, 0.90834, 0.13383),
    vec3(0.04823, 0.01566, 0.83777)
  );
  const mat3 ACESOutputMat = mat3(
    vec3( 1.60475, -0.10208, -0.00327),
    vec3(-0.53108,  1.10813, -0.07276),
    vec3(-0.07367, -0.00605,  1.07602)
  );
  color *= uExposure / 0.6;
  color = ACESInputMat * color;
  vec3 a = color * (color + 0.0245786) - 0.000090537;
  vec3 b = color * (0.983729 * color + 0.4329510) + 0.238081;
  color = a / b;
  color = ACESOutputMat * color;
  return clamp(color, 0.0, 1.0);
}

vec3 linearToSRGB(vec3 c) {
  vec3 lo = c * 12.92;
  vec3 hi = 1.055 * pow(max(c, vec3(0.0)), vec3(1.0 / 2.4)) - 0.055;
  return mix(hi, lo, step(c, vec3(0.0031308)));
}

float hash12(vec2 p) {
  vec3 p3 = fract(vec3(p.xyx) * 0.1031);
  p3 += dot(p3, p3.yzx + 33.33);
  return fract((p3.x + p3.y) * p3.z);
}

float valueNoise(vec2 p) {
  vec2 i = floor(p), f = fract(p);
  f = f * f * (3.0 - 2.0 * f);
  return mix(mix(hash12(i), hash12(i + vec2(1.0, 0.0)), f.x),
             mix(hash12(i + vec2(0.0, 1.0)), hash12(i + vec2(1.0, 1.0)), f.x), f.y);
}

// Depth buffer value -> metres in front of the camera.
float linearDepth(vec2 uv) {
  float d = texture2D(tDepth, uv).x;
  float ndc = d * 2.0 - 1.0;
  return (2.0 * uNear * uFar) / max(uFar + uNear - ndc * (uFar - uNear), 1e-4);
}

void main() {
  vec2 uv = vUv;
  vec3 scene;
  if (uCA > 0.0001) {
    vec2 d = (uv - 0.5) * uCA * 0.0025;
    scene.r = texture2D(tScene, uv + d).r;
    scene.g = texture2D(tScene, uv).g;
    scene.b = texture2D(tScene, uv - d).b;
  } else {
    scene = texture2D(tScene, uv).rgb;
  }

  // Small hand-inked wavy edge. Luma breaks (all post tiers) plus a
  // half-res depth break (Q2) are sampled through a tiny slow noise wobble so
  // the line drifts like a brush and never offsets the scene itself. The taps
  // are skipped when the ink grade is off.
  float ink = 0.0;
  if (uInk > 0.001) {
    vec2 iuv = uv;
    if (uWobble > 0.001) {
      vec2 w = vec2(valueNoise(uv * 22.0 + uTime * 0.22),
                    valueNoise(uv * 22.0 - uTime * 0.18 + 13.0)) - 0.5;
      iuv += w * uWobble * 0.003;
    }
    vec2 px = (0.9 + 0.45 * clamp(uInkWidth, 0.05, 3.0)) / uResolution;
    float lC = luma3(scene);
    float lN = luma3(texture2D(tScene, iuv + vec2(px.x, 0.0)).rgb)
             + luma3(texture2D(tScene, iuv - vec2(px.x, 0.0)).rgb)
             + luma3(texture2D(tScene, iuv + vec2(0.0, px.y)).rgb)
             + luma3(texture2D(tScene, iuv - vec2(0.0, px.y)).rgb);
    float rel = abs(lN * 0.25 - lC) / (0.22 + lC);
    float edge = smoothstep(0.14, 0.55, rel);
    if (uInkDepthOn > 0.5) {
      vec2 o = uDepthTexel * max(uInkWidth, 0.05);
      float dC = linearDepth(iuv);
      float dz = max(max(abs(linearDepth(iuv - vec2(o.x, 0.0)) - dC),
                         abs(linearDepth(iuv + vec2(o.x, 0.0)) - dC)),
                     max(abs(linearDepth(iuv - vec2(0.0, o.y)) - dC),
                         abs(linearDepth(iuv + vec2(0.0, o.y)) - dC)));
      float edgeD = smoothstep(uInkDepth * dC, uInkDepth * dC * 2.2 + 1e-3, dz);
      // Far town keeps its soft haze: no ink at the horizon.
      edgeD *= 1.0 - smoothstep(uFar * 0.35, uFar * 0.9, dC);
      edge = max(edge, edgeD);
    }
    ink = edge * 0.72 * uInk;
  }

  vec3 bloom = texture2D(tBloom, uv).rgb;
  vec3 color = scene + bloom * uBloomStrength;

  // White balance before tone mapping. Positive temperature is warmer.
  color *= vec3(
    1.0 + uTemperature * 0.12 + uTint * 0.02,
    1.0 + uTint * 0.06,
    1.0 - uTemperature * 0.12 + uTint * 0.02
  );

  color = ACESFilmicToneMapping(color);

  // Warm highlights, cool shadows. This is deliberately gentle.
  float luma = dot(color, vec3(0.2126, 0.7152, 0.0722));
  vec3 tint = mix(uShadowTint, uHighlightTint, smoothstep(0.05, 0.85, luma));
  color += tint * uGradeStrength;
  color = mix(vec3(luma), color, uSaturation);
  color = (color - 0.5) * uContrast + 0.5;
  color = max(color, 0.0);

  // Shadow lift (readability floor): blue-grey moonlight fill in the
  // darkest values so ground/grass never crush to pure black at dusk or
  // night, while highlights and warm lamps are untouched.
  vec3 liftW = pow(1.0 - clamp(color, 0.0, 1.0), vec3(2.0));
  color += uLift * liftW * vec3(0.92, 0.98, 1.10);

  // Warm charcoal ink line on strong edges, before the sRGB transfer.
  color = mix(color, vec3(0.035, 0.027, 0.022), ink * 0.75);

  // Soft vignette. It must not hide the road or the HUD.
  vec2 q = uv - 0.5;
  float vig = 1.0 - uVignette * smoothstep(0.35, 0.85, length(q) * 1.25);
  color *= vig;

  // Subtle animated grain, weaker in highlights.
  float n = hash12(uv * uResolution + uTime * 60.0) - 0.5;
  color += n * uGrain * (1.0 - luma * 0.6);
  color = clamp(color, 0.0, 1.0);

  if (uSRGB > 0.5) color = linearToSRGB(color);

  // Light paper grain fixed to the screen (display space): broad soft mottle
  // plus fine fibre tooth. No time term, so it stays glued to the screen and
  // never shimmers; no texture taps, three cheap noise calls.
  vec2 qp = uv * uResolution;
  float tooth = (valueNoise(qp * 0.09) - 0.5) * 0.65
              + (valueNoise(qp * 0.035 + 7.0) - 0.5) * 0.55
              + (hash12(qp + 5.3) - 0.5) * 0.45;
  color += tooth * uPaper * vec3(1.0, 0.93, 0.82);

  // Dither after the transfer curve, in display space, to break sky banding.
  float d = hash12(uv * uResolution + 17.0) - 0.5;
  color += d * uDither / 255.0;

  gl_FragColor = vec4(color, 1.0);
}
`;

function clampQuality(v) {
  const n = Math.round(Number(v));
  if (!Number.isFinite(n)) return QUALITY_HIGH;
  return Math.max(QUALITY_OFF, Math.min(QUALITY_HIGH, n));
}

function setColorUniform(uniform, value) {
  if (value === undefined || value === null) return;
  if (value && value.isColor) uniform.value.copy(value);
  else if (Array.isArray(value)) uniform.value.setRGB(value[0], value[1], value[2]);
  else if (typeof value === 'number') uniform.value.setHex(value);
}

export function createVisualPost({ renderer, scene, camera } = {}) {
  if (!renderer || !scene || !camera) {
    throw new Error('createVisualPost needs renderer, scene and camera');
  }

  const canvas = renderer.domElement;
  const gl = renderer.getContext();
  const isWebGL2 = !!(renderer.capabilities && renderer.capabilities.isWebGL2);
  const maxSamples = (renderer.capabilities && renderer.capabilities.maxSamples) || 0;

  // Half-float keeps HDR values above 1.0 for bloom. If the device cannot
  // render to it, fall back to LDR and lower the bloom threshold.
  const halfFloat = !!(renderer.extensions && (
    renderer.extensions.has('EXT_color_buffer_half_float') ||
    renderer.extensions.has('EXT_color_buffer_float')
  ));
  let targetType = halfFloat ? THREE.HalfFloatType : THREE.UnsignedByteType;
  let hdr = targetType === THREE.HalfFloatType;
  // Black-world guard (2026-12-19): some GPUs expose half-float but cannot
  // render multisampled half-float targets; the framebuffer is incomplete
  // and every post frame composites black with no JS error. Probe and
  // degrade: MSAA off -> LDR target -> direct render.
  let fbFallback = null; let fbProbed = false; let msaaOverride = null;

  let width = 1;
  let height = 1;
  let bloomWidth = 1;
  let bloomHeight = 1;
  let depthWidth = 1;
  let depthHeight = 1;
  let quality = QUALITY_HIGH;
  let enabled = true;
  let disposed = false;
  let contextLost = false;
  let exposureOverride = null;
  let msaaSamples = 0;

  const drawSize = new THREE.Vector2();
  const texel = new THREE.Vector2(1, 1);
  const clearColor = new THREE.Color();

  const grade = {
    // Slice 1 grade defaults (visual_grade.js Noon); game.js composes the
    // per-phase/zone/wet/dread grade every frame via setGrade. Bloom
    // threshold is high so only fire/lamps/windows bloom, never sky/road.
    bloomStrength: 0.15,
    bloomThreshold: hdr ? 1.40 : 0.95,
    bloomKnee: 0.35,
    temperature: -0.02,
    tint: 0.01,
    saturation: 0.70,
    contrast: 1.05,
    shadowTint: new THREE.Color(-0.003, -0.001, 0.005),
    highlightTint: new THREE.Color(0.020, 0.010, -0.004),
    gradeStrength: 1.0,
    vignette: 0.16,
    grain: 0.003,
    dither: 1.0,
    chromaticAberration: 0.0,
    ink: 0.45,
    inkWidth: 0.85,
    inkDepth: 0.032,
    wobble: 0.35,
    paper: 0.035,
    lift: 0.004,
  };

  const quadScene = new THREE.Scene();
  const quadCamera = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 2);
  quadCamera.position.z = 1;
  const quadGeometry = new THREE.PlaneGeometry(2, 2);
  const quadMesh = new THREE.Mesh(quadGeometry, null);
  quadMesh.frustumCulled = false;
  quadScene.add(quadMesh);

  const brightMaterial = new THREE.ShaderMaterial({
    uniforms: {
      tScene: { value: null },
      uTexel: { value: texel },
      uThreshold: { value: grade.bloomThreshold },
      uKnee: { value: grade.bloomKnee },
    },
    vertexShader: FULLSCREEN_VERT,
    fragmentShader: BRIGHT_FRAG,
    depthTest: false,
    depthWrite: false,
    toneMapped: false,
  });

  const blurMaterial = new THREE.ShaderMaterial({
    uniforms: {
      tInput: { value: null },
      uTexel: { value: texel },
      uDirection: { value: new THREE.Vector2(1, 0) },
    },
    vertexShader: FULLSCREEN_VERT,
    fragmentShader: BLUR_FRAG,
    depthTest: false,
    depthWrite: false,
    toneMapped: false,
  });

  const compositeMaterial = new THREE.ShaderMaterial({
    uniforms: {
      tScene: { value: null },
      tBloom: { value: null },
      uResolution: { value: new THREE.Vector2(1, 1) },
      uTime: { value: 0 },
      uExposure: { value: 1 },
      uBloomStrength: { value: grade.bloomStrength },
      uTemperature: { value: grade.temperature },
      uTint: { value: grade.tint },
      uSaturation: { value: grade.saturation },
      uContrast: { value: grade.contrast },
      uShadowTint: { value: grade.shadowTint.clone() },
      uHighlightTint: { value: grade.highlightTint.clone() },
      uGradeStrength: { value: grade.gradeStrength },
      uVignette: { value: grade.vignette },
      uGrain: { value: grade.grain },
      uDither: { value: grade.dither },
      uCA: { value: grade.chromaticAberration },
      uSRGB: { value: 1 },
      uInk: { value: grade.ink },
      uInkWidth: { value: grade.inkWidth },
      uInkDepth: { value: grade.inkDepth },
      uWobble: { value: grade.wobble },
      uInkDepthOn: { value: 0 },
      tDepth: { value: null },
      uDepthTexel: { value: new THREE.Vector2(1, 1) },
      uNear: { value: 0.1 },
      uFar: { value: 6000 },
      uPaper: { value: grade.paper },
      uLift: { value: grade.lift },
    },
    vertexShader: FULLSCREEN_VERT,
    fragmentShader: COMPOSITE_FRAG,
    depthTest: false,
    depthWrite: false,
    toneMapped: false,
  });

  let sceneRT = null;
  let brightRT = null;
  let blurA = null;
  let blurB = null;
  let depthRT = null;
  const depthMaterial = new THREE.MeshDepthMaterial();

  function makeTarget(w, h, withDepth, samples) {
    const rt = new THREE.WebGLRenderTarget(Math.max(1, w), Math.max(1, h), {
      type: targetType,
      format: THREE.RGBAFormat,
      minFilter: THREE.LinearFilter,
      magFilter: THREE.LinearFilter,
      depthBuffer: !!withDepth,
      stencilBuffer: false,
      samples: samples || 0,
    });
    rt.texture.colorSpace = THREE.LinearSRGBColorSpace;
    rt.texture.generateMipmaps = false;
    return rt;
  }

  function makeDepthTarget(w, h) {
    const depth = new THREE.DepthTexture(Math.max(1, w), Math.max(1, h));
    depth.type = THREE.UnsignedIntType;
    depth.format = THREE.DepthFormat;
    depth.minFilter = THREE.NearestFilter;
    depth.magFilter = THREE.NearestFilter;
    const rt = new THREE.WebGLRenderTarget(Math.max(1, w), Math.max(1, h), {
      type: THREE.UnsignedByteType,
      format: THREE.RGBAFormat,
      minFilter: THREE.NearestFilter,
      magFilter: THREE.NearestFilter,
      depthBuffer: true,
      stencilBuffer: false,
      samples: 0,
      depthTexture: depth,
    });
    rt.texture.colorSpace = THREE.NoColorSpace;
    rt.texture.generateMipmaps = false;
    return rt;
  }

  function disposeTargets() {
    for (const rt of [sceneRT, brightRT, blurA, blurB, depthRT]) {
      if (rt) rt.dispose();
    }
    sceneRT = null;
    brightRT = null;
    blurA = null;
    blurB = null;
    depthRT = null;
  }

  function createTargets() {
    // The scene target replaces the default framebuffer, so renderer
    // antialias does not apply here. Keep 2x MSAA on low and 4x on high.
    msaaSamples = msaaOverride !== null ? msaaOverride
      : (quality >= QUALITY_LOW && isWebGL2
        ? Math.min(quality >= QUALITY_HIGH ? 4 : 2, maxSamples) : 0);
    sceneRT = makeTarget(width, height, true, msaaSamples);
    brightRT = makeTarget(bloomWidth, bloomHeight, false, 0);
    blurA = makeTarget(bloomWidth, bloomHeight, false, 0);
    blurB = makeTarget(bloomWidth, bloomHeight, false, 0);
    // Depth+luma ink is the high tier only: the half-res depth target and the
    // extra scene pass never allocate on the phone/Q1 tier.
    if (quality >= QUALITY_HIGH) depthRT = makeDepthTarget(depthWidth, depthHeight);
  }

  function resizeTargets(w, h) {
    width = Math.max(1, Math.floor(Number.isFinite(+w) ? +w : 1));
    height = Math.max(1, Math.floor(Number.isFinite(+h) ? +h : 1));
    const scale = quality >= QUALITY_HIGH ? 0.5 : 0.25;
    bloomWidth = Math.max(1, Math.floor(width * scale));
    bloomHeight = Math.max(1, Math.floor(height * scale));
    depthWidth = Math.max(1, Math.floor(width * 0.5));
    depthHeight = Math.max(1, Math.floor(height * 0.5));
    if (sceneRT) sceneRT.setSize(width, height);
    if (brightRT) brightRT.setSize(bloomWidth, bloomHeight);
    if (blurA) blurA.setSize(bloomWidth, bloomHeight);
    if (blurB) blurB.setSize(bloomWidth, bloomHeight);
    if (depthRT) depthRT.setSize(depthWidth, depthHeight);
    texel.set(1 / bloomWidth, 1 / bloomHeight);
    compositeMaterial.uniforms.uResolution.value.set(width, height);
    compositeMaterial.uniforms.uDepthTexel.value.set(1 / depthWidth, 1 / depthHeight);
  }

  function rebuildTargets() {
    disposeTargets();
    createTargets();
    resizeTargets(width, height);
  }

  function applyGrain() {
    const u = compositeMaterial.uniforms;
    const high = quality >= QUALITY_HIGH;
    u.uGrain.value = high ? grade.grain : 0;
    // Tiny hand-ink wobble is a Q2 cost; static paper grain stays cheap at Q1.
    u.uWobble.value = high ? grade.wobble : 0;
    u.uPaper.value = quality >= QUALITY_LOW ? grade.paper : 0;
  }

  function setSize(w, h) {
    if (disposed) return;
    const dpr = renderer.getPixelRatio ? (renderer.getPixelRatio() || 1) : 1;
    const cw = Number.isFinite(+w) ? +w : 1;
    const ch = Number.isFinite(+h) ? +h : 1;
    resizeTargets(Math.max(1, Math.round(cw * dpr)), Math.max(1, Math.round(ch * dpr)));
  }

  function setEnabled(on) {
    if (disposed) return;
    enabled = !!on;
  }

  function setQuality(level) {
    if (disposed) return;
    const next = clampQuality(level);
    if (next === quality && (next === QUALITY_OFF || sceneRT)) return;
    quality = next;
    // While the context is lost, only remember the tier. The restore handler
    // rebuilds targets at the new size/quality when the context comes back.
    if (contextLost) { applyGrain(); return; }
    if (next === QUALITY_OFF) {
      // The off tier renders straight to the screen. Free the HDR/MSAA
      // targets so low-end devices do not keep four idle render targets.
      disposeTargets();
      msaaSamples = 0;
    } else {
      rebuildTargets();
    }
    applyGrain();
  }

  function setExposure(v) {
    if (disposed) return;
    if (v === null || v === undefined || v === '') { exposureOverride = null; return; }
    const n = Number(v);
    exposureOverride = Number.isFinite(n) ? Math.max(0.05, Math.min(8, n)) : null;
  }

  function setGrade(opts) {
    if (disposed || !opts || typeof opts !== 'object') return;
    const u = compositeMaterial.uniforms;
    if (opts.bloomStrength !== undefined) {
      grade.bloomStrength = Math.max(0, Number(opts.bloomStrength) || 0);
      u.uBloomStrength.value = grade.bloomStrength;
    }
    if (opts.bloomThreshold !== undefined) {
      grade.bloomThreshold = Math.max(0, Number(opts.bloomThreshold) || 0);
      brightMaterial.uniforms.uThreshold.value = grade.bloomThreshold;
    }
    if (opts.bloomKnee !== undefined) {
      grade.bloomKnee = Math.max(0.001, Number(opts.bloomKnee) || 0.001);
      brightMaterial.uniforms.uKnee.value = grade.bloomKnee;
    }
    if (opts.temperature !== undefined) {
      grade.temperature = Math.max(-1, Math.min(1, Number(opts.temperature) || 0));
      u.uTemperature.value = grade.temperature;
    }
    if (opts.tint !== undefined) {
      grade.tint = Math.max(-1, Math.min(1, Number(opts.tint) || 0));
      u.uTint.value = grade.tint;
    }
    if (opts.saturation !== undefined) {
      grade.saturation = Math.max(0, Math.min(2, Number(opts.saturation) || 0));
      u.uSaturation.value = grade.saturation;
    }
    if (opts.contrast !== undefined) {
      grade.contrast = Math.max(0, Math.min(2, Number(opts.contrast) || 0));
      u.uContrast.value = grade.contrast;
    }
    if (opts.shadowTint !== undefined) {
      setColorUniform(u.uShadowTint, opts.shadowTint);
      grade.shadowTint.copy(u.uShadowTint.value);
    }
    if (opts.highlightTint !== undefined) {
      setColorUniform(u.uHighlightTint, opts.highlightTint);
      grade.highlightTint.copy(u.uHighlightTint.value);
    }
    if (opts.gradeStrength !== undefined) {
      grade.gradeStrength = Math.max(0, Math.min(2, Number(opts.gradeStrength) || 0));
      u.uGradeStrength.value = grade.gradeStrength;
    }
    if (opts.vignette !== undefined) {
      grade.vignette = Math.max(0, Math.min(1, Number(opts.vignette) || 0));
      u.uVignette.value = grade.vignette;
    }
    if (opts.grain !== undefined) {
      grade.grain = Math.max(0, Math.min(0.2, Number(opts.grain) || 0));
      applyGrain();
    }
    if (opts.dither !== undefined) {
      grade.dither = Math.max(0, Math.min(4, Number(opts.dither) || 0));
      u.uDither.value = grade.dither;
    }
    if (opts.chromaticAberration !== undefined) {
      grade.chromaticAberration = Math.max(0, Math.min(1, Number(opts.chromaticAberration) || 0));
      u.uCA.value = grade.chromaticAberration;
    }
    if (opts.ink !== undefined) {
      grade.ink = Math.max(0, Math.min(1, Number(opts.ink) || 0));
      u.uInk.value = grade.ink;
    }
    if (opts.inkWidth !== undefined) {
      grade.inkWidth = Math.max(0.05, Math.min(3, Number(opts.inkWidth) || 1));
      u.uInkWidth.value = grade.inkWidth;
    }
    if (opts.inkDepth !== undefined) {
      grade.inkDepth = Math.max(0.005, Math.min(0.08, Number(opts.inkDepth) || 0.018));
      u.uInkDepth.value = grade.inkDepth;
    }
    if (opts.wobble !== undefined) {
      grade.wobble = Math.max(0, Math.min(1.4, Number(opts.wobble) || 0));
      applyGrain();
    }
    if (opts.lift !== undefined) {
      grade.lift = Math.max(0, Math.min(0.12, Number(opts.lift) || 0));
      u.uLift.value = grade.lift;
    }
    if (opts.paper !== undefined) {
      grade.paper = Math.max(0, Math.min(0.2, Number(opts.paper) || 0));
      applyGrain();
    }
  }

  function syncSize() {
    if (!renderer.getDrawingBufferSize) return;
    renderer.getDrawingBufferSize(drawSize);
    if (drawSize.x !== width || drawSize.y !== height) {
      resizeTargets(drawSize.x, drawSize.y);
    }
  }

  function probeFramebuffer() {
    if (fbProbed || !sceneRT) return true;
    fbProbed = true;
    try {
      const gl = renderer.getContext();
      renderer.setRenderTarget(sceneRT);
      const status = gl.checkFramebufferStatus(gl.FRAMEBUFFER);
      renderer.setRenderTarget(null);
      if (status === gl.FRAMEBUFFER_COMPLETE) return true;
      if (msaaSamples > 0) { msaaOverride = 0; fbFallback = 'msaa-off:' + status; }
      else if (hdr) { targetType = THREE.UnsignedByteType; hdr = false; fbFallback = 'ldr:' + status; }
      else { fbFallback = 'direct:' + status; enabled = false; disposeTargets(); return false; }
      rebuildTargets(); fbProbed = false;
      return probeFramebuffer();
    } catch (e) { fbFallback = 'probe-error'; enabled = false; return false; }
  }

  function render() {
    if (disposed || contextLost) return;
    const ctx = renderer.getContext && renderer.getContext();
    if (ctx && ctx.isContextLost && ctx.isContextLost()) return;

    if (!enabled || quality === QUALITY_OFF) {
      renderer.setRenderTarget(null);
      renderer.render(scene, camera);
      if (typeof window !== 'undefined' && window.__rsw && renderer.info) {
        window.__rsw.sceneCalls = renderer.info.render.calls;
        window.__rsw.sceneTris = renderer.info.render.triangles;
      }
      return;
    }

    if (!sceneRT) {
      createTargets();
      resizeTargets(width, height);
    }
    syncSize();
    if (!probeFramebuffer()) {
      renderer.setRenderTarget(null);
      renderer.render(scene, camera);
      if (typeof window !== 'undefined' && window.__rsw && renderer.info) {
        window.__rsw.sceneCalls = renderer.info.render.calls;
        window.__rsw.sceneTris = renderer.info.render.triangles;
      }
      return;
    }

    const prevTarget = renderer.getRenderTarget();
    const prevToneMapping = renderer.toneMapping;
    const prevAutoClear = renderer.autoClear;
    const u = compositeMaterial.uniforms;

    try {
      // Scene to HDR target. No tone mapping here: the composite owns it.
      renderer.toneMapping = THREE.NoToneMapping;
      renderer.autoClear = true;
      renderer.setRenderTarget(sceneRT);
      renderer.render(scene, camera);
      if (typeof window !== 'undefined' && window.__rsw && renderer.info) {
        window.__rsw.sceneCalls = renderer.info.render.calls;
        window.__rsw.sceneTris = renderer.info.render.triangles;
      }

      // Depth prepass (Q2 only): half-res, depth only, no fog/background.
      if (quality >= QUALITY_HIGH && depthRT) {
        const prevOverride = scene.overrideMaterial;
        const prevFog = scene.fog;
        const prevBackground = scene.background;
        renderer.getClearColor(clearColor);
        const prevAlpha = renderer.getClearAlpha();
        try {
          scene.overrideMaterial = depthMaterial;
          scene.fog = null;
          scene.background = null;
          renderer.setClearColor(0x000000, 1);
          renderer.autoClear = true;
          renderer.setRenderTarget(depthRT);
          renderer.render(scene, camera);
        } finally {
          scene.overrideMaterial = prevOverride;
          scene.fog = prevFog;
          scene.background = prevBackground;
          renderer.setClearColor(clearColor, prevAlpha);
        }
        u.tDepth.value = depthRT.depthTexture;
        u.uInkDepthOn.value = 1;
      } else {
        u.tDepth.value = null;
        u.uInkDepthOn.value = 0;
      }
      u.uNear.value = camera.near || 0.1;
      u.uFar.value = camera.far || 6000;

      // Bright pass.
      brightMaterial.uniforms.tScene.value = sceneRT.texture;
      quadMesh.material = brightMaterial;
      renderer.autoClear = false;
      renderer.setRenderTarget(brightRT);
      renderer.render(quadScene, quadCamera);

      // Horizontal blur.
      blurMaterial.uniforms.tInput.value = brightRT.texture;
      blurMaterial.uniforms.uDirection.value.set(1, 0);
      quadMesh.material = blurMaterial;
      renderer.setRenderTarget(blurA);
      renderer.render(quadScene, quadCamera);

      // Vertical blur.
      blurMaterial.uniforms.tInput.value = blurA.texture;
      blurMaterial.uniforms.uDirection.value.set(0, 1);
      renderer.setRenderTarget(blurB);
      renderer.render(quadScene, quadCamera);

      // Composite to screen.
      u.tScene.value = sceneRT.texture;
      u.tBloom.value = blurB.texture;
      u.uTime.value = (performance.now() * 0.001) % 1000;
      u.uExposure.value = exposureOverride !== null
        ? exposureOverride
        : (renderer.toneMappingExposure || 1);
      u.uSRGB.value = renderer.outputColorSpace === THREE.SRGBColorSpace ? 1 : 0;
      quadMesh.material = compositeMaterial;
      renderer.setRenderTarget(null);
      renderer.render(quadScene, quadCamera);
    } finally {
      renderer.toneMapping = prevToneMapping;
      renderer.autoClear = prevAutoClear;
      renderer.setRenderTarget(prevTarget);
    }
  }

  function onContextLost(event) {
    event.preventDefault();
    contextLost = true;
  }

  function onContextRestored() {
    if (disposed) return;
    contextLost = false;
    if (quality === QUALITY_OFF) {
      disposeTargets();
      msaaSamples = 0;
    } else {
      rebuildTargets();
    }
  }

  function dispose() {
    if (disposed) return;
    disposed = true;
    if (canvas) {
      canvas.removeEventListener('webglcontextlost', onContextLost);
      canvas.removeEventListener('webglcontextrestored', onContextRestored);
    }
    disposeTargets();
    depthMaterial.dispose();
    brightMaterial.dispose();
    blurMaterial.dispose();
    compositeMaterial.dispose();
    quadGeometry.dispose();
    quadScene.remove(quadMesh);
    quadMesh.material = null;
  }

  function debug() {
    return {
      enabled,
      quality,
      width,
      height,
      bloomWidth,
      bloomHeight,
      hdr,
      targetType: hdr ? 'half-float' : 'ldr',
      msaa: msaaSamples,
      contextLost,
      fbFallback,
      exposure: exposureOverride !== null ? exposureOverride : (renderer.toneMappingExposure || 1),
      grainActive: quality >= QUALITY_HIGH ? grade.grain : 0,
      grade: {
        bloomStrength: grade.bloomStrength,
        bloomThreshold: grade.bloomThreshold,
        bloomKnee: grade.bloomKnee,
        temperature: grade.temperature,
        tint: grade.tint,
        saturation: grade.saturation,
        contrast: grade.contrast,
        gradeStrength: grade.gradeStrength,
        vignette: grade.vignette,
        grain: grade.grain,
        dither: grade.dither,
        chromaticAberration: grade.chromaticAberration,
        ink: grade.ink,
        inkWidth: grade.inkWidth,
        inkDepth: grade.inkDepth,
        wobble: grade.wobble,
        paper: grade.paper,
        lift: grade.lift,
      },
      depthActive: !!(quality >= QUALITY_HIGH && depthRT),
      depthWidth,
      depthHeight,
      inkFrom: quality >= QUALITY_HIGH && depthRT ? 'depth+luma' : 'luma',
      wobbleActive: compositeMaterial.uniforms.uWobble.value,
      paperActive: compositeMaterial.uniforms.uPaper.value,
    };
  }

  if (canvas) {
    canvas.addEventListener('webglcontextlost', onContextLost, false);
    canvas.addEventListener('webglcontextrestored', onContextRestored, false);
  }

  // Start at a safe 1x1 target; the first render syncs to the drawing buffer.
  createTargets();
  resizeTargets(1, 1);
  applyGrain();

  return {
    render,
    setSize,
    setEnabled,
    setQuality,
    setExposure,
    setGrade,
    dispose,
    debug,
  };
}
