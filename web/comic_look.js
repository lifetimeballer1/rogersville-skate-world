// Stylized comic-book look for Rogersville Skate World.
//
// A Telltale-style pass: dark ink lines on silhouettes and creases, toned
// (cel-banded) value, hatched shadows, printed paper tooth and a hand-drawn
// wobble on the line work. It is a drop-in replacement for visual_post.js:
// same render()/setSize()/setQuality()/setGrade()/setExposure() contract, same
// tone-mapping ownership (the composite applies ACES once), same sRGB output.
//
// Pass order:
//   quality 2:  scene -> HDR target
//               bright -> 1/2-res blur (h, v)                    [bloom]
//               scene -> normal+depth prepass at 1/2 res          [ink]
//               composite: bloom + exposure + ACES + grade + cel bands
//                          + hatch + halftone + ink + impact ring
//                          + vignette + grain + paper + dither -> screen
//   quality 1:  scene -> HDR target -> composite with luma-only ink
//               (no prepass, no bloom targets allocated, no grain/wobble/
//               paper; the cheap phone path, and the only tier the noir
//               toggle in noir_toggle.js ever runs — see slice 7)
//   quality 0:  a true off path; renderer.render(scene, camera)
//
// The ink comes from a second, cheap render of the scene with three's own
// MeshNormalMaterial as scene.overrideMaterial into a half-res target that
// also carries a depth texture. That material keeps skinning and morph targets
// (a hand-written override shader would not), so characters pass through it
// correctly. Depth edges catch silhouettes; normal edges catch folds and
// corner creases.
//
// No external addons or assets. No per-frame allocations.
//
// Integration:
//   const comic = createComicLook({ renderer, scene, camera });
//   comic.setSize(window.innerWidth, window.innerHeight);  // CSS pixels
//   comic.setQuality(2);
//   // in the frame loop, where post.render() would be:
//   comic.render();
//   // pick a look: 'telltale' | 'inked' | 'halftone' | 'noir' | 'clean'
//   comic.setStyle('telltale');
//   // tune one term: comic.setGrade({ inkWidth: 1.4, bands: 4 });
//   // keep translucent VFX out of the prepass (they would get an ink rim):
//   comic.setPrepassHidden([vfx.group]);
//   // a comic impact ring on a hard landing:
//   comic.impact(0.5, 0.55, 0.85);
//   // to bypass: comic.setEnabled(false);
//   // on teardown: comic.dispose();
//
// Player-facing noir is NOT wired here: noir_toggle.js owns the toggle,
// persistence and the replace-not-stack rule against visual_post.js, and
// caps this chain at quality 1 (luma ink) on every device.

import * as THREE from 'three';

const QUALITY_OFF = 0;
const QUALITY_LOW = 1;
const QUALITY_HIGH = 2;

const IMPACT_SECONDS = 0.55;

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
  vec3 c = tap(vUv + uTexel * vec2(-0.5, -0.5))
         + tap(vUv + uTexel * vec2( 0.5, -0.5))
         + tap(vUv + uTexel * vec2(-0.5,  0.5))
         + tap(vUv + uTexel * vec2( 0.5,  0.5));
  c *= 0.25;

  float br = max(c.r, max(c.g, c.b));
  float knee = max(uKnee, 1e-4);
  float soft = clamp(br - uThreshold + knee, 0.0, 2.0 * knee);
  soft = soft * soft / (4.0 * knee);
  float contrib = max(soft, br - uThreshold) / max(br, 1e-4);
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
uniform sampler2D tNormal;
uniform sampler2D tDepth;
uniform vec2 uResolution;
uniform vec2 uNormalTexel;
uniform float uNear;
uniform float uFar;
uniform float uTime;
uniform float uAspect;
uniform float uExposure;
uniform float uBloomStrength;
uniform float uTemperature;
uniform float uTint;
uniform float uSaturation;
uniform float uContrast;
uniform float uLift;
uniform vec3 uShadowTint;
uniform vec3 uHighlightTint;
uniform float uGradeStrength;
uniform float uVignette;
uniform float uGrain;
uniform float uDither;
uniform float uSRGB;
uniform float uInk;
uniform float uInkWidth;
uniform float uInkDepth;
uniform float uInkNormal;
uniform float uInkFrom;
uniform float uInkColorTint;
uniform float uBands;
uniform float uBandSoft;
uniform float uHatch;
uniform float uHatchScale;
uniform float uHalftone;
uniform float uHalftoneScale;
uniform float uPaper;
uniform float uWobble;
uniform float uImpact;
uniform vec2  uImpactAt;
uniform float uImpactAge;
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

// View-space normal from the prepass. The clear colour decodes to a zero
// vector, which is given a sane default instead of producing NaN.
vec3 viewNormal(vec2 uv) {
  vec3 n = texture2D(tNormal, uv).xyz * 2.0 - 1.0;
  float len = length(n);
  return len > 1e-4 ? n / len : vec3(0.0, 0.0, 1.0);
}

// Quantise a value into cel-ish bands with a controllable edge softness.
float banded(float value, float n, float soft) {
  float f = clamp(value, 0.0, 1.0) * n;
  float i = floor(f);
  float w = clamp(soft, 0.001, 1.0) * 0.5;
  float s = smoothstep(0.5 - w, 0.5 + w, f - i);
  return (i + s) / n;
}

void main() {
  vec2 uv = vUv;

  // Hand-drawn wobble: the line work is sampled through a slow noise field so
  // the ink drifts like a brush rather than a raster edge. The scene itself is
  // never offset, only the edge lookups.
  vec2 inkUv = uv;
  if (uWobble > 0.001) {
    vec2 w = vec2(valueNoise(uv * 26.0 + uTime * 0.30),
                  valueNoise(uv * 26.0 - uTime * 0.24 + 19.0)) - 0.5;
    inkUv += w * uWobble * 0.004;
  }

  vec3 scene = texture2D(tScene, uv).rgb;

  // ------------------------------------------------------------- ink ------
  float ink = 0.0;
  if (uInkFrom > 1.5) {
    // Normal + depth edges. Both are relative to the local surface so a line
    // keeps roughly the same weight near the camera and down the street.
    vec2 o = uNormalTexel * max(uInkWidth, 0.05);
    float dC = linearDepth(inkUv);
    float dL = linearDepth(inkUv - vec2(o.x, 0.0));
    float dR = linearDepth(inkUv + vec2(o.x, 0.0));
    float dU = linearDepth(inkUv - vec2(0.0, o.y));
    float dD = linearDepth(inkUv + vec2(0.0, o.y));
    float dz = max(max(abs(dL - dC), abs(dR - dC)), max(abs(dU - dC), abs(dD - dC)));
    float edgeD = smoothstep(uInkDepth * dC, uInkDepth * dC * 2.2 + 1e-3, dz);
    // The far town keeps its soft haze: no ink at the horizon.
    edgeD *= 1.0 - smoothstep(uFar * 0.35, uFar * 0.9, dC);

    vec3 nC = viewNormal(inkUv);
    float nd = (1.0 - dot(nC, viewNormal(inkUv - vec2(o.x, 0.0))))
             + (1.0 - dot(nC, viewNormal(inkUv + vec2(o.x, 0.0))))
             + (1.0 - dot(nC, viewNormal(inkUv - vec2(0.0, o.y))))
             + (1.0 - dot(nC, viewNormal(inkUv + vec2(0.0, o.y))));
    float edgeN = smoothstep(uInkNormal * 2.0, uInkNormal * 5.0, nd);
    // Creases only matter where the surface faces us; grazing ground would
    // otherwise stripe with every triangle.
    edgeN *= smoothstep(0.03, 0.35, abs(nC.z));

    ink = clamp(max(edgeD, edgeN), 0.0, 1.0);
  } else if (uInkFrom > 0.5) {
    // Cheap path: relative luma breaks in the colour buffer. The tap
    // offset follows inkWidth so line weight still means something at Q1
    // (noir inkWidth 1.4 -> ~1.5px, near the old fixed 1.35px).
    vec2 px = (0.9 + 0.45 * clamp(uInkWidth, 0.05, 3.0)) / uResolution;
    float lC = luma3(scene);
    float lN = luma3(texture2D(tScene, inkUv + vec2(px.x, 0.0)).rgb)
             + luma3(texture2D(tScene, inkUv - vec2(px.x, 0.0)).rgb)
             + luma3(texture2D(tScene, inkUv + vec2(0.0, px.y)).rgb)
             + luma3(texture2D(tScene, inkUv - vec2(0.0, px.y)).rgb);
    float rel = abs(lN * 0.25 - lC) / (0.22 + lC);
    ink = smoothstep(0.14, 0.55, rel);
  }
  ink *= uInk;

  // ------------------------------------------------------------ grade -----
  vec3 bloom = uBloomStrength > 0.0001 ? texture2D(tBloom, uv).rgb : vec3(0.0);
  vec3 color = scene + bloom * uBloomStrength;

  // White balance before tone mapping. Positive temperature is warmer.
  color *= vec3(
    1.0 + uTemperature * 0.12 + uTint * 0.02,
    1.0 + uTint * 0.06,
    1.0 - uTemperature * 0.12 + uTint * 0.02
  );

  color = ACESFilmicToneMapping(color);

  float luma = luma3(color);

  // Warm highlights, cool shadows. Deliberately gentle, as in the filmic pass.
  vec3 tint = mix(uShadowTint, uHighlightTint, smoothstep(0.05, 0.85, luma));
  color += tint * uGradeStrength;
  color = mix(vec3(luma), color, uSaturation);

  // Cel bands: quantise the value, keep the hue. This is the single term that
  // makes the image read as drawn rather than photographed.
  if (uBands > 1.5) {
    float target = banded(luma, uBands, uBandSoft);
    float ratio = clamp(target / max(luma, 0.03), 0.0, 3.0);
    color *= mix(1.0, ratio, 0.55);
    luma = luma3(color);
  }

  color = (color - 0.5) * uContrast + 0.5;
  color = max(color, 0.0);

  // Shadow lift: mid-grey detail in ground/buildings instead of a black
  // void (noir readability pass). Highlights/lamps untouched.
  color += uLift * pow(1.0 - clamp(color, 0.0, 1.0), vec3(2.0));
  luma = luma3(color);

  // Hatching in the shadow end: two line families on a screen-space lattice.
  if (uHatch > 0.001) {
    float shade = 1.0 - smoothstep(0.008, 0.034, luma); // hatch stays in the wash, not a ground quilt
    if (shade > 0.01) {
      vec2 p = uv * uResolution / max(uHatchScale, 1.0);
      // pi, not 0.60: the old factor made a ~63px plaid quilt at scale 6.
      // This is ~12px diagonal ink spacing, fine enough to read as hatch.
      float a = sin(dot(p, vec2(0.7071, 0.7071)) * 3.14159);
      float b = sin(dot(p, vec2(-0.7071, 0.7071)) * 3.14159);
      float h = smoothstep(0.72, 0.99, abs(a)) * 0.60
              + smoothstep(0.80, 0.99, abs(b)) * 0.55 * shade;
      color -= h * shade * uHatch * 0.08;
    }
  }

  // Print halftone: a rotated dot lattice that grows in the mid dark.
  if (uHalftone > 0.001) {
    vec2 p = uv * uResolution / max(uHalftoneScale, 1.0);
    p = mat2(0.7071, -0.7071, 0.7071, 0.7071) * p;
    vec2 cell = fract(p) - 0.5;
    float dotR = mix(0.10, 0.52, clamp(1.0 - luma * 1.35, 0.0, 1.0));
    float dotMask = 1.0 - smoothstep(dotR - 0.06, dotR + 0.06, length(cell));
    color = mix(color, color * 0.62, dotMask * uHalftone * 0.55);
  }

  // Ink last of the colour work, so nothing tones it back down.
  // Warm near-black matches the v4 character ink hull (0.015, 0.011, 0.009).
  vec3 inkRGB = mix(vec3(0.018, 0.013, 0.010), color * 0.14, uInkColorTint);
  color = mix(color, inkRGB, clamp(ink, 0.0, 1.0) * 0.92);

  // Comic impact: a hard ring and a two-frame white flash, triggered by
  // comic.impact() on a landing or a bail.
  if (uImpact > 0.001 && uImpactAge < 1.0) {
    float age = uImpactAge;
    vec2 d = (uv - uImpactAt) * vec2(uAspect, 1.0);
    float r = length(d);
    float radius = age * 0.95;
    float ring = smoothstep(0.055, 0.0, abs(r - radius)) * (1.0 - age) * uImpact;
    float flash = smoothstep(0.13, 0.0, age) * uImpact;
    color = mix(color, vec3(0.05, 0.045, 0.04), clamp(ring, 0.0, 1.0) * 0.8);
    color += vec3(1.0, 0.97, 0.90) * flash * 0.35;
  }

  // Soft vignette. It must not hide the road or the HUD.
  vec2 q = uv - 0.5;
  float vig = 1.0 - uVignette * smoothstep(0.35, 0.85, length(q) * 1.25);
  color *= vig;

  // Subtle animated grain, weaker in highlights.
  float n = hash12(uv * uResolution + uTime * 60.0) - 0.5;
  color += n * uGrain * (1.0 - luma * 0.6);
  color = clamp(color, 0.0, 1.0);

  if (uSRGB > 0.5) color = linearToSRGB(color);

  // Static canvas tooth in display space: broad, soft paper mottle, not
  // per-pixel speckle. No time term so it never shimmers.
  if (uPaper > 0.0005) {
    vec2 qp = uv * uResolution;
    float tooth = (valueNoise(qp * 0.09) - 0.5) * 0.7
                + (valueNoise(qp * 0.035 + 7.0) - 0.5) * 0.6;
    color += tooth * uPaper * vec3(1.0, 0.93, 0.82);
  }

  // Dither after the transfer curve, in display space, to break sky banding.
  float d2 = hash12(uv * uResolution + 17.0) - 0.5;
  color += d2 * uDither / 255.0;

  gl_FragColor = vec4(color, 1.0);
}
`;

// Art-directed starting points. Every term is still overridable per call with
// setGrade(), so a look can be dialled in without editing a table.
const STYLES = {
  telltale: {
    ink: 0.86, inkWidth: 1.18, inkDepth: 0.018, inkNormal: 0.32, inkColorTint: 0.12,
    bands: 3, bandSoft: 0.72, hatch: 0.10, hatchScale: 8, halftone: 0.0, halftoneScale: 4.5,
    wobble: 0.32, paper: 0.042, bloomStrength: 0.14, saturation: 0.76,
    contrast: 1.04, temperature: 0.16, vignette: 0.15,
  },
  inked: {
    ink: 1.0, inkWidth: 1.85, inkDepth: 0.016, inkNormal: 0.24, inkColorTint: 0.0,
    bands: 2, bandSoft: 0.38, hatch: 0.50, hatchScale: 6, halftone: 0.0, halftoneScale: 4.5,
    wobble: 0.50, paper: 0.05, bloomStrength: 0.08, saturation: 0.88,
    contrast: 1.10, temperature: 0.08, vignette: 0.12,
  },
  halftone: {
    ink: 0.74, inkWidth: 1.22, inkDepth: 0.022, inkNormal: 0.36, inkColorTint: 0.1,
    bands: 4, bandSoft: 0.48, hatch: 0.1, hatchScale: 7, halftone: 0.52, halftoneScale: 4.2,
    wobble: 0.22, paper: 0.05, bloomStrength: 0.14, saturation: 0.70,
    contrast: 1.04, temperature: 0.12, vignette: 0.17,
  },
  noir: {
    ink: 0.95, inkWidth: 1.4, inkDepth: 0.018, inkNormal: 0.30, inkColorTint: 0.0,
    // Readability pass (real screenshots): 3 hard bands + hatch from
    // luma 0.72 turned the dusk sky into a crosshatch checker and the
    // ground into a black void. 5 soft bands keep the sky a smooth
    // gradient, hatch now lives only in deep shadow (shader shade
    // window), and a neutral lift holds mid-grey ground/building detail.
    // Tension's darker-night verdict then pulled that lift back so noir
    // night does not sit brighter than the filmic night it replaces.
    bands: 5, bandSoft: 0.78, hatch: 0.30, hatchScale: 18, halftone: 0.0, halftoneScale: 4.5,
    wobble: 0.28, paper: 0.032, bloomStrength: 0.12, saturation: 0.0,
    contrast: 1.08, temperature: 0.0, vignette: 0.16, lift: 0.040,
    shadowTint: [0.028, 0.027, 0.026], highlightTint: [0.012, 0.011, 0.010],
  },
  clean: {
    ink: 0.38, inkWidth: 0.95, inkDepth: 0.024, inkNormal: 0.42, inkColorTint: 0.18,
    bands: 0, bandSoft: 0.6, hatch: 0.0, hatchScale: 7, halftone: 0.0, halftoneScale: 4.5,
    wobble: 0.0, paper: 0.024, bloomStrength: 0.15, saturation: 0.80,
    contrast: 1.02, temperature: 0.15, vignette: 0.14,
  },
};

// The noir grade as data, so the toggle/tests can assert it without a GL
// context. STYLES.noir above is the source; this is a frozen copy.
export const COMIC_NOIR_GRADE = Object.freeze({ ...STYLES.noir });

// Pure per-tier cost plan. Q1 is the phone/noir tier: one HDR scene target
// plus one composite, luma ink, nothing else allocated or sampled.
export function comicQualityPlan(level) {
  const q = Math.max(0, Math.min(2, Math.round(Number(level)) || 0));
  if (q === 0) {
    return { quality: 0, inkFrom: 'off', passes: ['scene-direct'], bloom: false, prepass: false, grain: false, wobble: false, paper: false };
  }
  if (q === 1) {
    return { quality: 1, inkFrom: 'luma', passes: ['scene-hdr', 'composite-luma-ink'], bloom: false, prepass: false, grain: false, wobble: false, paper: false };
  }
  return { quality: 2, inkFrom: 'normal+depth', passes: ['scene-hdr', 'bright', 'blur-h', 'blur-v', 'normal-depth-prepass', 'composite'], bloom: true, prepass: true, grain: true, wobble: true, paper: true };
}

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

export function createComicLook({ renderer, scene, camera } = {}) {
  if (!renderer || !scene || !camera) {
    throw new Error('createComicLook needs renderer, scene and camera');
  }

  const canvas = renderer.domElement;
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
  let normalWidth = 1;
  let normalHeight = 1;
  let quality = QUALITY_HIGH;
  let enabled = true;
  let disposed = false;
  let contextLost = false;
  let exposureOverride = null;
  let msaaSamples = 0;
  let styleName = 'telltale';

  let impactAge = Infinity;
  let impactStrength = 0;

  const drawSize = new THREE.Vector2();
  const texel = new THREE.Vector2(1, 1);
  const clearColor = new THREE.Color();
  let prepassHidden = [];
  let prepassWasVisible = [];

  const grade = {
    ink: 0.86,
    inkWidth: 1.18,
    inkDepth: 0.018,
    inkNormal: 0.32,
    inkColorTint: 0.12,
    bands: 3,
    bandSoft: 0.70,
    hatch: 0.10,
    hatchScale: 8,
    halftone: 0.0,
    halftoneScale: 4.5,
    wobble: 0.32,
    paper: 0.042,
    bloomStrength: 0.14,
    bloomThreshold: hdr ? 1.15 : 0.78,
    bloomKnee: 0.35,
    temperature: 0.16,
    tint: 0.012,
    saturation: 0.76,
    contrast: 1.04,
    shadowTint: new THREE.Color(0.006, 0.003, -0.001),
    highlightTint: new THREE.Color(0.024, 0.013, -0.004),
    gradeStrength: 1.0,
    vignette: 0.15,
    grain: 0.003,
    dither: 1.0,
    lift: 0.0,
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
      tNormal: { value: null },
      tDepth: { value: null },
      uResolution: { value: new THREE.Vector2(1, 1) },
      uNormalTexel: { value: new THREE.Vector2(1, 1) },
      uNear: { value: camera.near || 0.1 },
      uFar: { value: camera.far || 6000 },
      uTime: { value: 0 },
      uAspect: { value: 1 },
      uExposure: { value: 1 },
      uBloomStrength: { value: grade.bloomStrength },
      uTemperature: { value: grade.temperature },
      uTint: { value: grade.tint },
      uSaturation: { value: grade.saturation },
      uContrast: { value: grade.contrast },
      uLift: { value: grade.lift },
      uShadowTint: { value: grade.shadowTint.clone() },
      uHighlightTint: { value: grade.highlightTint.clone() },
      uGradeStrength: { value: grade.gradeStrength },
      uVignette: { value: grade.vignette },
      uGrain: { value: grade.grain },
      uDither: { value: grade.dither },
      uSRGB: { value: 1 },
      uInk: { value: grade.ink },
      uInkWidth: { value: grade.inkWidth },
      uInkDepth: { value: grade.inkDepth },
      uInkNormal: { value: grade.inkNormal },
      uInkFrom: { value: 1 },
      uInkColorTint: { value: grade.inkColorTint },
      uBands: { value: grade.bands },
      uBandSoft: { value: grade.bandSoft },
      uHatch: { value: grade.hatch },
      uHatchScale: { value: grade.hatchScale },
      uHalftone: { value: grade.halftone },
      uHalftoneScale: { value: grade.halftoneScale },
      uPaper: { value: grade.paper },
      uWobble: { value: grade.wobble },
      uImpact: { value: 0 },
      uImpactAt: { value: new THREE.Vector2(0.5, 0.5) },
      uImpactAge: { value: 1 },
    },
    vertexShader: FULLSCREEN_VERT,
    fragmentShader: COMPOSITE_FRAG,
    depthTest: false,
    depthWrite: false,
    toneMapped: false,
  });

  // Three's own normal material keeps skinning and morph targets working in
  // the prepass, which a hand-written override shader would silently lose.
  const normalMaterial = new THREE.MeshNormalMaterial();
  normalMaterial.toneMapped = false;
  normalMaterial.fog = false;

  let sceneRT = null;
  let brightRT = null;
  let blurA = null;
  let blurB = null;
  let normalRT = null;
  let normalDepth = null;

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

  function makeNormalTarget(w, h) {
    const depth = new THREE.DepthTexture(Math.max(1, w), Math.max(1, h));
    depth.type = THREE.UnsignedIntType;
    depth.format = THREE.DepthFormat;
    depth.minFilter = THREE.NearestFilter;
    depth.magFilter = THREE.NearestFilter;
    const rt = new THREE.WebGLRenderTarget(Math.max(1, w), Math.max(1, h), {
      type: THREE.UnsignedByteType,
      format: THREE.RGBAFormat,
      minFilter: THREE.LinearFilter,
      magFilter: THREE.LinearFilter,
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
    for (const rt of [sceneRT, brightRT, blurA, blurB, normalRT]) {
      if (rt) rt.dispose();
    }
    if (normalDepth) normalDepth.dispose();
    sceneRT = null;
    brightRT = null;
    blurA = null;
    blurB = null;
    normalRT = null;
    normalDepth = null;
  }

  function createTargets() {
    // The scene target replaces the default framebuffer, so renderer
    // antialias does not apply here. Keep 2x MSAA on low and 4x on high.
    msaaSamples = msaaOverride !== null ? msaaOverride
      : (quality >= QUALITY_LOW && isWebGL2
        ? Math.min(quality >= QUALITY_HIGH ? 4 : 2, maxSamples) : 0);
    sceneRT = makeTarget(width, height, true, msaaSamples);
    // Bloom targets exist only where bloom runs. At Q1 (the noir/phone
    // tier) allocating them was pure framebuffer memory on the devices
    // that can least afford it.
    if (quality >= QUALITY_HIGH) {
      brightRT = makeTarget(bloomWidth, bloomHeight, false, 0);
      blurA = makeTarget(bloomWidth, bloomHeight, false, 0);
      blurB = makeTarget(bloomWidth, bloomHeight, false, 0);
    }
    if (quality >= QUALITY_HIGH) {
      normalRT = makeNormalTarget(normalWidth, normalHeight);
      normalDepth = normalRT.depthTexture;
    }
  }

  function resizeTargets(w, h) {
    width = Math.max(1, Math.floor(Number.isFinite(+w) ? +w : 1));
    height = Math.max(1, Math.floor(Number.isFinite(+h) ? +h : 1));
    const scale = quality >= QUALITY_HIGH ? 0.5 : 0.25;
    bloomWidth = Math.max(1, Math.floor(width * scale));
    bloomHeight = Math.max(1, Math.floor(height * scale));
    normalWidth = Math.max(1, Math.floor(width * 0.5));
    normalHeight = Math.max(1, Math.floor(height * 0.5));
    if (sceneRT) sceneRT.setSize(width, height);
    if (brightRT) brightRT.setSize(bloomWidth, bloomHeight);
    if (blurA) blurA.setSize(bloomWidth, bloomHeight);
    if (blurB) blurB.setSize(bloomWidth, bloomHeight);
    if (normalRT) normalRT.setSize(normalWidth, normalHeight);
    texel.set(1 / bloomWidth, 1 / bloomHeight);
    compositeMaterial.uniforms.uResolution.value.set(width, height);
    compositeMaterial.uniforms.uNormalTexel.value.set(1 / normalWidth, 1 / normalHeight);
    compositeMaterial.uniforms.uAspect.value = width / Math.max(height, 1);
  }

  function rebuildTargets() {
    disposeTargets();
    createTargets();
    resizeTargets(width, height);
  }

  // Grain, wobble and paper are fragment-noise terms. They are authored in
  // the grade but only sampled at Q2; Q1 keeps ink + bands + hatch, which
  // carry the noir read, and drops the noise cost on phones.
  function applyQualityGrade() {
    const u = compositeMaterial.uniforms;
    const high = quality >= QUALITY_HIGH;
    u.uGrain.value = high ? grade.grain : 0;
    u.uWobble.value = high ? grade.wobble : 0;
    u.uPaper.value = high ? grade.paper : 0;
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
    if (contextLost) return;
    if (next === QUALITY_OFF) {
      disposeTargets();
      msaaSamples = 0;
    } else {
      rebuildTargets();
    }
    applyQualityGrade();
  }

  function setExposure(v) {
    if (disposed) return;
    if (v === null || v === undefined || v === '') { exposureOverride = null; return; }
    const n = Number(v);
    exposureOverride = Number.isFinite(n) ? Math.max(0.05, Math.min(8, n)) : null;
  }

  const NUMERIC_RANGE = {
    ink: [0, 1],
    inkWidth: [0.05, 4],
    inkDepth: [0.001, 0.2],
    inkNormal: [0.01, 1.5],
    inkColorTint: [0, 1],
    bands: [0, 8],
    bandSoft: [0.01, 1],
    hatch: [0, 1],
    hatchScale: [2, 24],
    halftone: [0, 1],
    halftoneScale: [2, 16],
    wobble: [0, 2],
    paper: [0, 0.2],
    bloomStrength: [0, 2],
    bloomThreshold: [0, 6],
    bloomKnee: [0.001, 2],
    temperature: [-1, 1],
    tint: [-1, 1],
    saturation: [0, 2],
    contrast: [0, 2],
    gradeStrength: [0, 2],
    vignette: [0, 1],
    grain: [0, 0.2],
    dither: [0, 4],
    lift: [0, 0.12],
  };

  const UNIFORM_OF = {
    ink: 'uInk',
    inkWidth: 'uInkWidth',
    inkDepth: 'uInkDepth',
    inkNormal: 'uInkNormal',
    inkColorTint: 'uInkColorTint',
    bands: 'uBands',
    bandSoft: 'uBandSoft',
    hatch: 'uHatch',
    hatchScale: 'uHatchScale',
    halftone: 'uHalftone',
    halftoneScale: 'uHalftoneScale',
    wobble: 'uWobble',
    paper: 'uPaper',
    bloomStrength: 'uBloomStrength',
    temperature: 'uTemperature',
    tint: 'uTint',
    saturation: 'uSaturation',
    contrast: 'uContrast',
    gradeStrength: 'uGradeStrength',
    vignette: 'uVignette',
    grain: 'uGrain',
    dither: 'uDither',
    lift: 'uLift',
  };

  function setGrade(opts) {
    if (disposed || !opts || typeof opts !== 'object') return;
    const u = compositeMaterial.uniforms;

    for (const key in NUMERIC_RANGE) {
      if (opts[key] === undefined) continue;
      const range = NUMERIC_RANGE[key];
      const n = Number(opts[key]);
      if (!Number.isFinite(n)) continue;
      grade[key] = Math.max(range[0], Math.min(range[1], n));
      const uniformName = UNIFORM_OF[key];
      if (uniformName && u[uniformName]) u[uniformName].value = grade[key];
    }

    if (opts.bloomThreshold !== undefined) brightMaterial.uniforms.uThreshold.value = grade.bloomThreshold;
    if (opts.bloomKnee !== undefined) brightMaterial.uniforms.uKnee.value = grade.bloomKnee;

    if (opts.shadowTint !== undefined) {
      setColorUniform(u.uShadowTint, opts.shadowTint);
      grade.shadowTint.copy(u.uShadowTint.value);
    }
    if (opts.highlightTint !== undefined) {
      setColorUniform(u.uHighlightTint, opts.highlightTint);
      grade.highlightTint.copy(u.uHighlightTint.value);
    }
    applyQualityGrade();
  }

  function setStyle(name) {
    if (disposed) return false;
    const style = STYLES[name];
    if (!style) return false;
    styleName = name;
    setGrade(style);
    return true;
  }

  // Objects kept out of the normal/depth prepass. Translucent VFX would
  // otherwise write an opaque depth step and collect a hard ink rim.
  function setPrepassHidden(list) {
    prepassHidden = Array.isArray(list) ? list.filter(Boolean) : [];
  }

  function hidePrepass() {
    prepassWasVisible.length = 0;
    for (const obj of prepassHidden) {
      prepassWasVisible.push(obj.visible);
      obj.visible = false;
    }
  }

  function showPrepass() {
    for (let i = 0; i < prepassHidden.length; i++) {
      prepassHidden[i].visible = prepassWasVisible[i];
    }
    prepassWasVisible.length = 0;
  }

  // A comic impact burst. x and y are in 0..1 screen space (y up from the
  // bottom, matching gl_FragCoord), strength 0..1.
  function impact(x, y, strength) {
    if (disposed) return;
    const u = compositeMaterial.uniforms;
    u.uImpactAt.value.set(
      Number.isFinite(+x) ? +x : 0.5,
      Number.isFinite(+y) ? +y : 0.5
    );
    impactAge = 0;
    impactStrength = Math.max(0, Math.min(1, Number.isFinite(+strength) ? +strength : 0.8));
    u.uImpact.value = impactStrength;
    u.uImpactAge.value = 0;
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
      return;
    }

    if (!sceneRT) {
      createTargets();
      resizeTargets(width, height);
    }
    syncSize();
    if (!probeFramebuffer()) { renderer.setRenderTarget(null); renderer.render(scene, camera); return; }

    const prevTarget = renderer.getRenderTarget();
    const prevToneMapping = renderer.toneMapping;
    const prevAutoClear = renderer.autoClear;
    const prevOverride = scene.overrideMaterial;
    const prevFog = scene.fog;
    const prevBackground = scene.background;
    renderer.getClearColor(clearColor);
    const prevClearAlpha = renderer.getClearAlpha();
    const u = compositeMaterial.uniforms;

    try {
      // Scene to HDR target. No tone mapping here: the composite owns it.
      renderer.toneMapping = THREE.NoToneMapping;
      renderer.autoClear = true;
      renderer.setRenderTarget(sceneRT);
      renderer.render(scene, camera);

      // Bright pass and separable blur, high tier only.
      if (quality >= QUALITY_HIGH && brightRT && blurB) {
        brightMaterial.uniforms.tScene.value = sceneRT.texture;
        quadMesh.material = brightMaterial;
        renderer.autoClear = false;
        renderer.setRenderTarget(brightRT);
        renderer.render(quadScene, quadCamera);

        blurMaterial.uniforms.tInput.value = brightRT.texture;
        blurMaterial.uniforms.uDirection.value.set(1, 0);
        quadMesh.material = blurMaterial;
        renderer.setRenderTarget(blurA);
        renderer.render(quadScene, quadCamera);

        blurMaterial.uniforms.tInput.value = blurA.texture;
        blurMaterial.uniforms.uDirection.value.set(0, 1);
        renderer.setRenderTarget(blurB);
        renderer.render(quadScene, quadCamera);

        u.tBloom.value = blurB.texture;
        u.uBloomStrength.value = grade.bloomStrength;
      } else {
        u.tBloom.value = null;
        u.uBloomStrength.value = 0;
      }

      // Normal + depth prepass, high tier only. Fog and the background are
      // lifted so they cannot blend into a normal; the clear is black. The
      // scene state is put back in a finally, so a throw mid-prepass cannot
      // leave the whole town rendering as normals.
      if (quality >= QUALITY_HIGH && normalRT) {
        hidePrepass();
        try {
          scene.overrideMaterial = normalMaterial;
          scene.fog = null;
          scene.background = null;
          renderer.setClearColor(0x000000, 1);
          renderer.autoClear = true;
          renderer.setRenderTarget(normalRT);
          renderer.render(scene, camera);
        } finally {
          showPrepass();
          scene.overrideMaterial = prevOverride;
          scene.fog = prevFog;
          scene.background = prevBackground;
          renderer.setClearColor(clearColor, prevClearAlpha);
        }
        u.tNormal.value = normalRT.texture;
        u.tDepth.value = normalRT.depthTexture;
        u.uInkFrom.value = 2;
      } else {
        u.tNormal.value = null;
        u.tDepth.value = null;
        u.uInkFrom.value = 1;
      }

      // Composite to the screen.
      if (impactAge < IMPACT_SECONDS) {
        impactAge += 1 / 60;
        u.uImpactAge.value = impactAge / IMPACT_SECONDS;
      } else if (impactStrength > 0) {
        impactStrength = 0;
        u.uImpact.value = 0;
        u.uImpactAge.value = 1;
      }

      u.tScene.value = sceneRT.texture;
      u.uTime.value = (performance.now() * 0.001) % 1000;
      u.uNear.value = camera.near || 0.1;
      u.uFar.value = camera.far || 6000;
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
    applyQualityGrade();
  }

  function dispose() {
    if (disposed) return;
    disposed = true;
    if (canvas) {
      canvas.removeEventListener('webglcontextlost', onContextLost);
      canvas.removeEventListener('webglcontextrestored', onContextRestored);
    }
    disposeTargets();
    brightMaterial.dispose();
    blurMaterial.dispose();
    compositeMaterial.dispose();
    normalMaterial.dispose();
    quadGeometry.dispose();
    quadScene.remove(quadMesh);
    quadMesh.material = null;
  }

  function debug() {
    return {
      enabled,
      quality,
      style: styleName,
      width,
      height,
      bloomWidth: brightRT ? bloomWidth : 0,
      bloomHeight: brightRT ? bloomHeight : 0,
      bloomTargets: [brightRT, blurA, blurB].filter(Boolean).length,
      passes: comicQualityPlan(quality).passes,
      normalWidth,
      normalHeight,
      hdr,
      targetType: hdr ? 'half-float' : 'ldr',
      msaa: msaaSamples,
      contextLost,
      fbFallback,
      inkFrom: quality >= QUALITY_HIGH ? 'normal+depth' : 'luma',
      exposure: exposureOverride !== null ? exposureOverride : (renderer.toneMappingExposure || 1),
      prepassHidden: prepassHidden.length,
      grade: {
        ink: grade.ink,
        inkWidth: grade.inkWidth,
        inkDepth: grade.inkDepth,
        inkNormal: grade.inkNormal,
        bands: grade.bands,
        bandSoft: grade.bandSoft,
        hatch: grade.hatch,
        hatchScale: grade.hatchScale,
        halftone: grade.halftone,
        wobble: grade.wobble,
        paper: grade.paper,
        bloomStrength: grade.bloomStrength,
        saturation: grade.saturation,
        contrast: grade.contrast,
        vignette: grade.vignette,
        grain: grade.grain,
        grainActive: compositeMaterial.uniforms.uGrain.value,
        wobbleActive: compositeMaterial.uniforms.uWobble.value,
        paperActive: compositeMaterial.uniforms.uPaper.value,
        dither: grade.dither,
      },
    };
  }

  if (canvas) {
    canvas.addEventListener('webglcontextlost', onContextLost, false);
    canvas.addEventListener('webglcontextrestored', onContextRestored, false);
  }

  // Start at a safe 1x1 target; the first render syncs to the drawing buffer.
  createTargets();
  resizeTargets(1, 1);
  applyQualityGrade();

  return {
    render,
    setSize,
    setEnabled,
    setQuality,
    setExposure,
    setGrade,
    setStyle,
    setPrepassHidden,
    impact,
    dispose,
    debug,
  };
}
