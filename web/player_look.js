// Rogersville Skate World — character look upgrade module.
//
// Self-contained visual polish for the player and pedestrian rider clones:
//   • per-clone material clones with tuned PBR + a small emissive lift so cloth
//     and skin read in shade and at night (template materials are never touched)
//   • cheap low-poly rest-pose details attached to skeleton bones: nose, ears,
//     mouth, brows, cap badge, wristwatch, shoe caps/laces, hoodie pocket/strings
//   • soft radial-gradient contact shadow for grounding characters
//
// The GLB characters face glTF -Z, up is +Y, and all detail coordinates below
// are rest-pose armature/three space (the same space the GLBs are authored in).
// Bone.attach() converts each detail to bone-local space after the rest pose is
// measured, so every detail follows the existing animations without touching
// the skinned meshes or their skeleton bindings.
//
// API:
//   enhanceRider(riderClone, {
//     variant?: 'A'..'E', pedestrian?: boolean, detail?: boolean,
//     rim?: boolean, outline?: boolean, rimStrength?: number,
//     outlineWidth?: number, outlineColor?: string,
//   })
//   enhanceModelLook(modelClone, { pedestrian?: boolean, lift?: number,
//     nightLift?: number, inkLift?: number, inkNightLift?: number,
//     night?: number, rim?: boolean, rimStrength?: number })
//     Generic lift + rim for any new model loaded through the new-model render
//     path (riders now, props/buildings later). Physical specular materials
//     convert to MeshStandardMaterial with a matte watercolor PBR lock. No
//     extra lights or draw calls: textured paint glows with its own atlas so
//     paint bands and ink lines stay separate, the ink shell gets its own
//     colour lift, and the rim is a directional Fresnel plus a light cel.
//     setModelLookNight(nightAmount) scales the lift with the game's night
//     amount (0 day, 1 full night).
//   setRiderRim(riderClone, { color?, skyColor?, strength?, power? })
//   setRiderOutline(riderClone, enabled)
//   setRiderBlink(riderClone, amount)   // 0 open .. 1 closed; disables auto blink
//   createContactShadow(radius = 0.55, opacity = 0.28)
//   disposeRiderLook(riderClone)
//
// Rim light is a view-space Fresnel term added to the standard material. It is
// cheap (no extra draw call) and defaults on for every rider. The outline is an
// inverted-hull SkinnedMesh copy with a normal offset; it defaults on for the
// player and off for pedestrians. Both can be disabled per clone.

import * as THREE from './three.module.js';

const ENHANCED = '__rswLookEnhanced';
const MODEL_ENHANCED = '__rswModelLookEnhanced';
const OWNED_MATS = '__rswLookMats';
const OWNED_GEOS = '__rswLookGeos';
const DETAIL_MESHES = '__rswLookDetails';
const DETAIL_FLAG = 'rswLookDetail';
const RIM = '__rswRimUniforms';
const OUTLINE_MESHES = '__rswOutlineMeshes';
const OUTLINE_FLAG = 'rswOutline';
const BLINK_MESH = '__rswBlinkMesh';
const BLINK_MAT = '__rswBlinkMat';
const BLINK_MANUAL = '__rswBlinkManual';
const BLINK_VALUE = '__rswBlinkValue';

// Tunings keyed by the material suffix after the variant prefix (`a_skin` ->
// `skin`). Values chosen for the game's ACES tone-mapped daylight and night
// lighting: a little more definition than the flat 0.9-roughness source.
const MATERIAL_LOOK = {
  skin:     { roughness: 0.58, metalness: 0.00, lift: 0.055, env: 0.55, rim: 0.55 },
  torso:    { roughness: 0.80, metalness: 0.00, lift: 0.036, env: 0.35, rim: 1.00 },
  sleeve:   { roughness: 0.82, metalness: 0.00, lift: 0.036, env: 0.35, rim: 1.00 },
  pants:    { roughness: 0.86, metalness: 0.00, lift: 0.030, env: 0.30, rim: 0.90 },
  shoe:     { roughness: 0.66, metalness: 0.00, lift: 0.030, env: 0.45, rim: 0.85 },
  sole:     { roughness: 0.90, metalness: 0.00, lift: 0.020, env: 0.20, rim: 0.70 },
  cap:      { roughness: 0.80, metalness: 0.00, lift: 0.034, env: 0.35, rim: 1.00 },
  hair:     { roughness: 0.74, metalness: 0.00, lift: 0.028, env: 0.40, rim: 0.80 },
  dark:     { roughness: 0.50, metalness: 0.02, lift: 0.070, env: 0.55, rim: 0.75 },
  pack:     { roughness: 0.88, metalness: 0.00, lift: 0.032, env: 0.25, rim: 0.85 },
  pack_dark:{ roughness: 0.86, metalness: 0.00, lift: 0.032, env: 0.25, rim: 0.85 },
  belt:     { roughness: 0.70, metalness: 0.04, lift: 0.030, env: 0.50, rim: 0.80 },
  pouch:    { roughness: 0.78, metalness: 0.00, lift: 0.030, env: 0.30, rim: 0.85 },
  hivis:    { roughness: 0.64, metalness: 0.00, lift: 0.048, env: 0.40, rim: 1.00 },
  refl:     { roughness: 0.30, metalness: 0.22, lift: 0.046, env: 0.90, rim: 1.20 },
  headphone:{ roughness: 0.42, metalness: 0.08, lift: 0.036, env: 0.70, rim: 1.10 },
};
const DEFAULT_LOOK = { roughness: 0.84, metalness: 0.00, lift: 0.030, env: 0.35, rim: 0.90 };

// New-model night lift. Textured paint glows through its own paint atlas
// (emissiveMap = map) so paint bands stay brighter than the ink shell; the
// ink shell has no map, so it gets an own-colour lift instead. The lift
// follows the same night amount as the lighting (0 at noon, 1 at full night):
// daylight keeps the authored paint, night raises what the far-side moon
// leaves dark. Values tuned at 390x844 on the night preset (progress 0.86 and
// 0.983, exposure 0.86): rider median luma ~40, ink/paint delta >= ~15, edge
// contrast ~17-19, and noon stays close to the authored model.
const MODEL_LOOK = {
  playerLift: 0.05,
  playerNightLift: 0.50,
  pedestrianLift: 0.04,
  pedestrianNightLift: 0.40,
  inkLift: 0.25,
  inkNightLift: 3.6,
  playerRim: 0.16,
  pedestrianRim: 0.10,
  rimPower: 3.1,
  rimColor: '#ffd2a0',
  rimSkyColor: '#9fc7ff',
};

// v4 Eli / story NPC / night raider GLBs ship as MeshPhysicalMaterial because
// they carry KHR_materials_specular. On iPhone WebGL2 that physical shader is
// extra cost and the IBL lobe reads as plastic. Convert those clones to
// MeshStandardMaterial and lock a matte watercolor response: metalness 0,
// roughness at least 0.90, and a low envMapIntensity so Day/Dusk/Night stay
// paper-matte. Ink hulls stay fully rough with no environment.
export const WATERCOLOR_LOOK = Object.freeze({
  roughnessMin: 0.90,
  inkRoughness: 1.0,
  metalness: 0,
  envMapIntensity: 0.18,
  inkEnvMapIntensity: 0,
});

// Variant-aware detail palettes. `skinShade` is derived from the actual skin
// material at runtime; the rest are small accent colours.
const VARIANT_DETAILS = {
  A: { // Slate — teal cap, yellow tee, white sneakers
    mouth: '#4b2b1e', brow: '#2a1b13', ears: true, brows: true,
    smile: 0.34, smileLift: 0.006, browY: 1.605, browTilt: 0.08,
    badge: '#f4ead2', badgeY: 1.654, badgeW: 0.070,
    watchBand: '#22262c', watchFace: '#ffd166',
    toeCap: '#dad6ca', laces: '#2f3338',
    hoodie: false,
  },
  B: { // Flannel — hair + backpack + work boots
    mouth: '#5a3323', brow: '#3a2316', ears: false, brows: false,
    smile: 0.28, smileLift: 0.005, browY: 1.605, browTilt: 0.06,
    badge: null, badgeY: 1.654, badgeW: 0.064,
    watchBand: '#2e2118', watchFace: '#f2c14e',
    toeCap: '#d1b58a', laces: null,
    hoodie: false,
  },
  C: { // Hoodie — headphones + hood, orange sneakers
    mouth: '#2c1811', brow: '#130d0b', ears: false, brows: true,
    smile: 0.24, smileLift: 0.004, browY: 1.608, browTilt: 0.13,
    smirks: [0.26, 0.08], // asymmetric smile: character's left corner higher
    badge: null, badgeY: 1.654, badgeW: 0.064,
    watchBand: '#1b1d23', watchFace: '#f4f1e8',
    toeCap: '#f1ede2', laces: '#f6f3ea',
    hoodie: true, strings: '#eceae2',
  },
  D: { // Workwear — dark cap, hi-vis vest, tan work boots
    mouth: '#43271a', brow: '#2a2119', ears: true, brows: true,
    smile: 0.16, smileLift: 0.002, browY: 1.603, browTilt: 0.05,
    badge: '#eef0e8', badgeY: 1.652, badgeW: 0.072,
    watchBand: '#1d1f22', watchFace: '#ffb84d',
    toeCap: '#d7c7a4', laces: null,
    hoodie: false,
  },
  E: { // Summer — messy hair, sunglasses, teal sneakers
    mouth: '#4e2d20', brow: '#3d2818', ears: true, brows: false,
    smile: 0.38, smileLift: 0.007, browY: 1.605, browTilt: 0.07,
    badge: null, badgeY: 1.654, badgeW: 0.064,
    watchBand: '#242326', watchFace: '#2ec4b6',
    toeCap: '#f0ece2', laces: '#f4f1e8',
    hoodie: false, sunglasses: true,
  },
};
const VARIANT_NAMES = { SLATE: 'A', FLANNEL: 'B', HOODIE: 'C', WORKWEAR: 'D', SUMMER: 'E' };

// ---------------------------------------------------------------- helpers ---

function normalizeVariant(v) {
  if (v === undefined || v === null) return null;
  const s = String(v).trim().toUpperCase();
  if (VARIANT_DETAILS[s]) return s;
  return VARIANT_NAMES[s] || null;
}

function inferVariant(root) {
  let found = null;
  root.traverse(o => {
    if (found) return;
    const names = [o.name];
    const mats = Array.isArray(o.material) ? o.material : (o.material ? [o.material] : []);
    for (const m of mats) if (m && m.name) names.push(m.name);
    for (const n of names) {
      const hit = /^([a-e])_/i.exec(n || '');
      if (hit) { found = hit[1].toUpperCase(); return; }
    }
  });
  return found || 'A';
}

function materialKind(name) {
  const s = String(name || '').toLowerCase();
  const cut = s.indexOf('_');
  return cut >= 0 ? s.slice(cut + 1) : s;
}

function tuneMaterial(mat) {
  // Transparent materials (glass, etc.) stay exactly as authored.
  if (!mat || mat.transparent || (mat.opacity !== undefined && mat.opacity < 1) ||
      /glass/i.test(mat.name || '')) return mat;
  if (!mat.color) return mat;
  const look = MATERIAL_LOOK[materialKind(mat.name)] || DEFAULT_LOOK;
  mat.roughness = look.roughness;
  mat.metalness = look.metalness;
  if (mat.envMapIntensity !== undefined) mat.envMapIntensity = look.env;
  if (mat.emissive) {
    // Subtle self-lit lift proportional to the material's own colour: keeps
    // dark navy/brown cloth from crushing to black at dusk/night.
    const lift = look.lift;
    mat.emissive.copy(mat.color).multiplyScalar(lift);
    if (mat.emissiveIntensity !== undefined) mat.emissiveIntensity = 1.0;
  }
  mat.needsUpdate = true;
  return mat;
}

function rememberMaterial(root, mat) {
  if (!mat) return;
  if (!root.userData[OWNED_MATS]) root.userData[OWNED_MATS] = [];
  root.userData[OWNED_MATS].push(mat);
}

// Every clone enhanced by enhanceModelLook, so one night-factor call updates
// the player, pedestrians and any future prop/building models together.
const MODEL_ROOTS = new Set();
let modelNight = 0;
let modelNightApplied = -1;

// Emissive lift for an opaque standard/physical material, interpolated by the
// game's night amount (0 day, 1 full night). Textured paint uses the paint
// atlas as its emissive map (one extra sample of the texture it already
// binds, no extra draw call or light), so paint value bands and ink lines
// stay distinct instead of washing out to flat white. Untextured materials
// (the ink shell) use their own colour as emissive, scaled by intensity.
function applyModelLift(mat, dayLift, nightLift, startNight) {
  if (!mat || !mat.emissive || !mat.emissive.isColor) return mat;
  const day = Math.max(0, Number(dayLift) || 0);
  const night = Math.max(0, Number(nightLift) || 0);
  if (day <= 0 && night <= 0) return mat;
  if (mat.emissiveMap || mat.emissive.r + mat.emissive.g + mat.emissive.b > 0.001) return mat;
  if (mat.map) {
    mat.emissiveMap = mat.map;
    mat.emissive.setRGB(1, 1, 1);
  } else {
    const c = mat.color || { r: 1, g: 1, b: 1 };
    mat.emissive.setRGB(c.r, c.g, c.b);
  }
  const raw = Number(startNight);
  const n = Number.isFinite(raw) ? Math.max(0, Math.min(1, raw)) : 0;
  mat.emissiveIntensity = day + (night - day) * n;
  mat.userData.rswModelLift = { day, night };
  mat.needsUpdate = true;
  return mat;
}

function isInkSurface(mat, mesh) {
  return /(^|_)ink(_|$)/i.test((mat && mat.name) || '')
    || /(^|_)ink(_|$)/i.test((mesh && mesh.name) || '');
}

// MeshPhysicalMaterial.copy lives on the physical class; MeshStandardMaterial
// still copies the shared PBR maps, colour, roughness and metalness from it.
function cloneLookMaterial(mat) {
  if (!mat) return mat;
  if (mat.isMeshPhysicalMaterial) {
    const std = new THREE.MeshStandardMaterial();
    std.copy(mat);
    std.name = mat.name || '';
    std.userData = { ...(mat.userData || {}) };
    return std;
  }
  return mat.clone();
}

function tuneWatercolorMaterial(mat, isInk) {
  if (!mat) return mat;
  if (mat.metalness !== undefined) mat.metalness = WATERCOLOR_LOOK.metalness;
  if (mat.roughness !== undefined) {
    mat.roughness = isInk
      ? WATERCOLOR_LOOK.inkRoughness
      : Math.max(Number(mat.roughness) || 0, WATERCOLOR_LOOK.roughnessMin);
  }
  if (mat.envMapIntensity !== undefined) {
    mat.envMapIntensity = isInk
      ? WATERCOLOR_LOOK.inkEnvMapIntensity
      : Math.min(Number(mat.envMapIntensity) || 1, WATERCOLOR_LOOK.envMapIntensity);
  }
  if (mat.specularIntensity !== undefined) mat.specularIntensity = isInk ? 0 : 0.12;
  mat.needsUpdate = true;
  return mat;
}

// --------------------------------------------------------------- rim light --

// Add a view-space Fresnel rim to a standard/physical material. The term is
// added to `outgoingLight` just before the opaque output, so it works with the
// existing lights, shadows, fog and tone mapping and costs no extra draw call.
function applyRim(mat, opts = {}) {
  if (!mat || mat.isShaderMaterial || mat.isMeshBasicMaterial || mat.transparent ||
      (mat.opacity !== undefined && mat.opacity < 1) || /glass/i.test(mat.name || '')) return mat;
  if (!mat.isMeshStandardMaterial && !mat.isMeshPhysicalMaterial) return mat;
  if (mat.userData[RIM]) return mat;

  const baseStrength = Math.max(0, Number(opts.strength) || 0.16);
  // `scale` keeps each material's relative rim weight (skin is dimmer than
  // cloth). setRiderRim({ strength }) multiplies this scale, so the public
  // strength value means the same thing on every material.
  const scale = opts.scale !== undefined ? Math.max(0, Number(opts.scale) || 0) : 1;
  const uniforms = {
    uRswRimColor: { value: new THREE.Color(opts.color || '#ffd2a0') },
    uRswRimSky: { value: new THREE.Color(opts.skyColor || '#9fc7ff') },
    uRswRimStrength: { value: baseStrength * scale },
    uRswRimPower: { value: Math.max(1, Number(opts.power) || 3.1) },
    uRswRimBase: { value: baseStrength },
    uRswRimScale: { value: scale },
  };
  mat.userData[RIM] = uniforms;

  const prevCompile = mat.onBeforeCompile;
  mat.onBeforeCompile = function (shader, renderer) {
    if (prevCompile) prevCompile.call(this, shader, renderer);
    shader.uniforms.uRswRimColor = uniforms.uRswRimColor;
    shader.uniforms.uRswRimSky = uniforms.uRswRimSky;
    shader.uniforms.uRswRimStrength = uniforms.uRswRimStrength;
    shader.uniforms.uRswRimPower = uniforms.uRswRimPower;
    shader.fragmentShader = shader.fragmentShader.replace(
      '#include <common>',
      '#include <common>\nuniform vec3 uRswRimColor;\nuniform vec3 uRswRimSky;\nuniform float uRswRimStrength;\nuniform float uRswRimPower;'
    );
    shader.fragmentShader = shader.fragmentShader.replace(
      '#include <opaque_fragment>',
      [
        '{',
        '  vec3 rswN = normalize( normal );',
        '  vec3 rswViewDir = normalize( vViewPosition );',
        '  float rswNdv = clamp( dot( rswN, rswViewDir ), 0.0, 1.0 );',
        '  float rswFresnel = pow( 1.0 - rswNdv, uRswRimPower );',
        // Directional rim + a very soft wrap cel. Uses the existing key light
        // already in the standard shader (no extra light or draw call). The
        // multipliers stay close to 1 so authored shadows and night lift hold.
        '  float rswDir = 1.0;',
        '  float rswCel = 1.0;',
        '  #if NUM_DIR_LIGHTS > 0',
        '  {',
        '    vec3 rswL = directionalLights[ 0 ].direction;',
        '    float rswLen = length( rswL );',
        '    if ( rswLen > 1e-4 ) {',
        '      rswL /= rswLen;',
        '      float rswNdL = clamp( dot( rswN, rswL ), 0.0, 1.0 );',
        '      rswDir = mix( 1.16, 0.64, rswNdL );',
        '      float rswWrap = clamp( rswNdL * 0.5 + 0.5, 0.0, 1.0 );',
        '      rswCel = mix( 0.95, 1.03, smoothstep( 0.34, 0.60, rswWrap ) );',
        '    }',
        '  }',
        '  #endif',
        '  outgoingLight *= rswCel;',
        '  vec3 rswRimTint = mix( uRswRimSky, uRswRimColor, clamp( rswN.y * 0.5 + 0.5, 0.0, 1.0 ) );',
        '  outgoingLight += rswRimTint * ( rswFresnel * rswDir * uRswRimStrength );',
        '}',
        '#include <opaque_fragment>',
      ].join('\n')
    );
  };
  const prevKey = mat.customProgramCacheKey;
  mat.customProgramCacheKey = function () {
    return 'rsw-rim-v2|' + (prevKey ? prevKey.call(this) : '');
  };
  mat.needsUpdate = true;
  return mat;
}

// --------------------------------------------------------------- outline ----

// Inverted-hull outline: one extra SkinnedMesh per opaque skinned mesh, sharing
// the original geometry and skeleton. A small normal offset in the vertex shader
// keeps the line even on thin limbs. Player-only by default.
function addOutline(riderClone, opts = {}) {
  const width = Math.max(0.001, Number(opts.width) || 0.008);
  const color = opts.color || '#2a1c14';
  const mat = new THREE.MeshBasicMaterial({
    color,
    side: THREE.BackSide,
    fog: true,
    toneMapped: false,
    depthWrite: true,
    depthTest: true,
  });
  mat.name = 'rsw_outline';
  mat.userData.rswLookOwned = true;
  mat.onBeforeCompile = function (shader) {
    shader.uniforms.uRswOutlineWidth = { value: width };
    shader.vertexShader = shader.vertexShader.replace(
      '#include <common>',
      '#include <common>\nuniform float uRswOutlineWidth;'
    );
    shader.vertexShader = shader.vertexShader.replace(
      '#include <skinning_vertex>',
      '#include <skinning_vertex>\n\ttransformed += normalize( objectNormal ) * uRswOutlineWidth;'
    );
  };
  mat.customProgramCacheKey = () => 'rsw-outline-v1';
  rememberMaterial(riderClone, mat);

  const outlines = [];
  // Collect first: adding a SkinnedMesh during traverse() would make the new
  // outline a child of the same parent and traverse it again (recursive hulls).
  // Only the silhouette parts get a hull. The GLB splits a rider into ~26
  // skinned meshes; outlining every hand/eye/cuff would add ~26 draw calls for
  // a line nobody can see. Head, torso, pelvis, thighs, shins, upper arms and
  // the cap crown give the readable silhouette for nine extra draws.
  const OUTLINE_PART = /(^|_)(head|torso|pelvis|thigh[LR]?|shin[LR]?|upper_arm[LR]?|cap_top)(_|$)/i;
  const originals = [];
  riderClone.traverse(o => {
    if (!o.isSkinnedMesh || !o.visible || !o.skeleton) return;
    const srcMat = Array.isArray(o.material) ? o.material[0] : o.material;
    if (!srcMat || srcMat.transparent || (srcMat.opacity !== undefined && srcMat.opacity < 1)) return;
    if (o.userData && o.userData[DETAIL_FLAG]) return;
    if (!OUTLINE_PART.test(o.name || '')) return;
    originals.push(o);
  });
  // Safety: a renamed rig still gets one hull on its largest visible part.
  if (!originals.length) {
    let best = null, bestR = -1;
    riderClone.traverse(o => {
      if (!o.isSkinnedMesh || !o.visible || !o.skeleton) return;
      const srcMat = Array.isArray(o.material) ? o.material[0] : o.material;
      if (!srcMat || srcMat.transparent || (srcMat.opacity !== undefined && srcMat.opacity < 1)) return;
      if (o.userData && o.userData[DETAIL_FLAG]) return;
      const r = o.geometry && o.geometry.boundingSphere ? o.geometry.boundingSphere.radius : 0;
      if (r > bestR) { bestR = r; best = o; }
    });
    if (best) originals.push(best);
  }
  for (const o of originals) {
    const outline = new THREE.SkinnedMesh(o.geometry, mat);
    outline.name = (o.name || 'rider') + '_outline';
    outline.userData[OUTLINE_FLAG] = true;
    outline.bindMode = o.bindMode;
    outline.bind(o.skeleton, o.bindMatrix);
    outline.position.copy(o.position);
    outline.quaternion.copy(o.quaternion);
    outline.scale.copy(o.scale);
    outline.matrixAutoUpdate = o.matrixAutoUpdate;
    outline.frustumCulled = o.frustumCulled;
    outline.castShadow = false;
    outline.receiveShadow = false;
    outline.renderOrder = -1;
    outline.visible = o.visible;
    if (o.parent) o.parent.add(outline);
    outlines.push(outline);
  }
  riderClone.userData[OUTLINE_MESHES] = outlines;
  return outlines;
}

// ------------------------------------------------------------- detail mesh --

// A "part" is a simple primitive already converted to non-indexed geometry,
// transformed into rest-pose armature space, and tinted with a vertex colour.
function makePart(geometry, color, position, rotation) {
  const g = geometry.index ? geometry.toNonIndexed() : geometry.clone();
  if (geometry !== g) geometry.dispose();
  const m = new THREE.Matrix4();
  const q = new THREE.Quaternion();
  if (rotation) q.setFromEuler(new THREE.Euler(rotation[0] || 0, rotation[1] || 0, rotation[2] || 0));
  m.compose(new THREE.Vector3(position[0], position[1], position[2]), q, new THREE.Vector3(1, 1, 1));
  g.applyMatrix4(m);
  return { geo: g, color: new THREE.Color(color) };
}

function boxPart(w, h, d, x, y, z, color, rx = 0, ry = 0, rz = 0) {
  return makePart(new THREE.BoxGeometry(w, h, d), color, [x, y, z], [rx, ry, rz]);
}

function torusPart(radius, tube, x, y, z, color, rx = 0, ry = 0, rz = 0, radialSeg = 5, tubularSeg = 12) {
  return makePart(new THREE.TorusGeometry(radius, tube, radialSeg, tubularSeg), color, [x, y, z], [rx, ry, rz]);
}

// Merge parts into one vertex-coloured BufferGeometry (one draw call per bone).
function mergeParts(parts) {
  let total = 0;
  for (const p of parts) total += p.geo.attributes.position.count;
  const position = new Float32Array(total * 3);
  const normal = new Float32Array(total * 3);
  const color = new Float32Array(total * 3);
  let offset = 0;
  for (const p of parts) {
    const pos = p.geo.attributes.position;
    const nor = p.geo.attributes.normal;
    const n = pos.count;
    position.set(pos.array, offset * 3);
    if (nor) normal.set(nor.array, offset * 3);
    for (let i = 0; i < n; i++) {
      const k = (offset + i) * 3;
      color[k] = p.color.r;
      color[k + 1] = p.color.g;
      color[k + 2] = p.color.b;
    }
    offset += n;
    p.geo.dispose();
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(position, 3));
  geo.setAttribute('normal', new THREE.BufferAttribute(normal, 3));
  geo.setAttribute('color', new THREE.BufferAttribute(color, 3));
  geo.computeBoundingBox();
  geo.computeBoundingSphere();
  return geo;
}

function makeDetailMesh(parts, material, name) {
  const geo = mergeParts(parts);
  const mesh = new THREE.Mesh(geo, material);
  mesh.name = name;
  mesh.userData[DETAIL_FLAG] = true;
  mesh.castShadow = false;  // tiny accessories: no extra shadow-pass draws
  mesh.receiveShadow = false;
  mesh.frustumCulled = true;
  mesh.matrixAutoUpdate = true;
  return mesh;
}

// GLTFLoader sanitizes node names (three's PropertyBinding strips dots, so
// `hand.L` becomes `handL`). Match bones by their punctuation-free name so the
// detail lookup works with both GLB-sanitized and raw bone names.
function findBone(root, boneName) {
  const exact = root.getObjectByName(boneName);
  if (exact && exact.isBone) return exact;
  const wanted = String(boneName).replace(/[^a-z0-9]/gi, '').toLowerCase();
  let hit = null;
  root.traverse(o => {
    if (hit || !o.isBone) return;
    if (String(o.name).replace(/[^a-z0-9]/gi, '').toLowerCase() === wanted) hit = o;
  });
  return hit;
}

// Convert a rest-pose detail mesh into a child of `boneName`, so it follows the
// existing animations. Returns false (and disposes the mesh) if the bone is
// missing, keeping the whole upgrade failure-safe.
function attachToBone(root, boneName, mesh) {
  const bone = findBone(root, boneName);
  if (!bone) {
    mesh.geometry.dispose();
    return false;
  }
  root.add(mesh);                 // rest-pose coordinates = root-local space
  root.updateMatrixWorld(true);
  bone.attach(mesh);              // keeps world pose, switches to bone-local
  if (!root.userData[DETAIL_MESHES]) root.userData[DETAIL_MESHES] = [];
  root.userData[DETAIL_MESHES].push(mesh);
  if (!root.userData[OWNED_GEOS]) root.userData[OWNED_GEOS] = [];
  root.userData[OWNED_GEOS].push(mesh.geometry);
  return true;
}

// --------------------------------------------------------------- face/head ---

function headParts(info, skinShade) {
  const parts = [];
  // Nose — a small blocky wedge that reads in profile and close-up.
  parts.push(boxPart(0.032, 0.048, 0.040, 0, 1.527, -0.154, skinShade));
  // Ears (skipped when hair/headphones cover them).
  if (info.ears) {
    for (const sx of [-1, 1]) {
      parts.push(boxPart(0.034, 0.064, 0.044, sx * 0.160, 1.531, -0.004, skinShade, 0, sx * 0.10, 0));
    }
  }
  // Mouth — a thin smile bar with two lifted corner strokes. C uses an
  // asymmetric smirk so the variants read as different people.
  const mouthY = 1.474;
  parts.push(boxPart(0.034, 0.011, 0.014, 0, mouthY, -0.139, info.mouth));
  const angles = info.smirks || [info.smile, info.smile];
  for (const side of [-1, 1]) {
    const lift = (info.smileLift || 0.005) * (side === 1 ? 1 : (info.smirks ? 0.35 : 1));
    parts.push(boxPart(0.023, 0.010, 0.014, side * 0.029, mouthY + lift, -0.1355,
      info.mouth, 0, 0, side * (side === 1 ? angles[0] : angles[1])));
  }
  // Brows — skipped where hair/sunglasses cover the forehead.
  if (info.brows) {
    for (const side of [-1, 1]) {
      parts.push(boxPart(0.054, 0.012, 0.016, side * 0.061, info.browY + (side === 1 ? 0.002 : -0.001),
        -0.140, info.brow, 0, 0, side * info.browTilt));
    }
  }
  // Eye catchlights: one small warm-white glint on the upper-left of each eye.
  // The eye boxes are 0.028 x 0.045 x 0.020 at x ±0.06, y 1.565, z -0.135;
  // the glint sits just in front of the dark box. Sunglasses skip it.
  if (!info.sunglasses) {
    for (const side of [-1, 1]) {
      parts.push(boxPart(0.008, 0.008, 0.004, side * 0.06 - 0.006, 1.572, -0.147, '#fff6df'));
    }
  }
  // Cap front patch for the cap variants (Slate, Workwear).
  if (info.badge) {
    parts.push(boxPart(info.badgeW, 0.030, 0.014, 0, info.badgeY, -0.154, info.badge));
    parts.push(boxPart(info.badgeW * 0.52, 0.008, 0.006, 0, info.badgeY - 0.001, -0.162,
      info.badge === '#eef0e8' ? '#c65a28' : '#2f5d8a'));
  }
  return parts;
}

// --------------------------------------------------------------- eyelids ----

// Two skin-coloured lids in one mesh. The geometry hangs down from y=0, so a
// shader-side Y scale closes both lids around the eye centre without moving
// them. The mesh auto-blinks in onBeforeRender; setRiderBlink() takes manual
// control for a scripted blink or a photo pose.
function blinkParts(skinShade) {
  const parts = [];
  for (const side of [-1, 1]) {
    parts.push(boxPart(0.032, 0.050, 0.006, side * 0.06, -0.025, -0.147, skinShade));
  }
  return parts;
}

function makeBlinkMesh(parts, material, name, phase) {
  const geo = mergeParts(parts);
  const mesh = new THREE.Mesh(geo, material);
  mesh.name = name;
  mesh.userData[DETAIL_FLAG] = true;
  mesh.userData[BLINK_MESH] = true;
  mesh.userData.rswBlinkPhase = phase;
  mesh.castShadow = false;
  mesh.receiveShadow = false;
  // Tiny and bone-attached: skip culling so the shader compiles on the first
  // frame and the lids never pop out at the edge of the view.
  mesh.frustumCulled = false;
  mesh.position.y = 1.585; // lids hang from the top of the eye boxes
  mesh.onBeforeRender = function () {
    const u = material.userData.rswBlinkUniform;
    if (!u) return;
    if (mesh.userData[BLINK_MANUAL]) {
      u.value = mesh.userData[BLINK_VALUE] !== undefined ? mesh.userData[BLINK_VALUE] : 0;
      return;
    }
    const now = (typeof performance !== 'undefined' ? performance.now() : Date.now()) / 1000;
    const cycle = 4.6 + (phase % 2.3);
    const t = ((now + phase) % cycle) / cycle;
    let blink = 0;
    if (t > 0.95) blink = Math.sin(((t - 0.95) / 0.05) * Math.PI);
    u.value = 0.08 + 0.92 * Math.max(0, Math.min(1, blink));
  };
  return mesh;
}

// ------------------------------------------------------------------ watch ----

function watchParts(info) {
  const parts = [];
  // Wrist band: torus ring around the hand.L / wrist rest position, axis Y.
  parts.push(torusPart(0.047, 0.0085, 0.303, 0.864, -0.074, info.watchBand,
    Math.PI / 2, 0, 0, 5, 12));
  // Watch face on the outer side of the left wrist (+X in rest pose).
  parts.push(boxPart(0.014, 0.040, 0.038, 0.354, 0.864, -0.074, info.watchFace));
  parts.push(boxPart(0.016, 0.010, 0.044, 0.354, 0.864, -0.074, info.watchBand));
  return parts;
}

// --------------------------------------------------------------- footwear ----

function footParts(sx, info) {
  const parts = [];
  // Toe cap: a contrasting bumper over the front of the shoe box.
  parts.push(boxPart(0.123, 0.070, 0.044, sx * 0.12, 0.067, -0.196, info.toeCap));
  // Laces on the low sneakers only; the tall boots (B, D) already have shafts.
  if (info.laces) {
    for (const z of [-0.108, -0.072]) {
      parts.push(boxPart(0.098, 0.013, 0.016, sx * 0.12, 0.117, z, info.laces));
    }
  }
  return parts;
}

// ------------------------------------------------------- hoodie chest detail --

function hoodieParts(info, torsoColor) {
  const parts = [];
  const pocket = torsoColor.clone().multiplyScalar(0.72);
  // Kangaroo pocket panel on the lower front torso (chest-skinned, like torso).
  parts.push(makePart(new THREE.BoxGeometry(0.190, 0.082, 0.020), pocket, [0, 1.055, -0.114]));
  // Two drawstrings from the neckline, with small aglets.
  for (const sx of [-1, 1]) {
    parts.push(boxPart(0.012, 0.105, 0.014, sx * 0.044, 1.307, -0.123, info.strings));
    parts.push(boxPart(0.018, 0.024, 0.018, sx * 0.044, 1.247, -0.124, '#d6d3ca'));
  }
  return parts;
}

// ------------------------------------------------------------------ public ---

/**
 * Upgrade one rider clone in place. Safe to call before the clone is added to
 * a scene; idempotent; never throws for missing bones or materials.
 *
 * @param {THREE.Object3D} riderClone
 * @param {{
 *   variant?: 'A'|'B'|'C'|'D'|'E'|string,
 *   pedestrian?: boolean,
 *   detail?: boolean,
 *   rim?: boolean,
 *   outline?: boolean,
 *   rimStrength?: number,
 *   rimPower?: number,
 *   rimColor?: string,
 *   rimSkyColor?: string,
 *   outlineWidth?: number,
 *   outlineColor?: string,
 * }} [opts]
 * @returns {THREE.Object3D} riderClone
 */
export function enhanceRider(riderClone, opts = {}) {
  if (!riderClone || !riderClone.traverse || riderClone.userData[ENHANCED]) return riderClone;
  riderClone.userData[ENHANCED] = true;

  const variant = normalizeVariant(opts.variant) || inferVariant(riderClone);
  const info = VARIANT_DETAILS[variant] || VARIANT_DETAILS.A;
  const pedestrian = !!opts.pedestrian;
  const rimOn = opts.rim !== false;
  const rimStrength = Math.max(0, Number(opts.rimStrength) || (pedestrian ? 0.10 : 0.16));
  const rimPower = Math.max(1, Number(opts.rimPower) || 3.1);
  const rimColor = opts.rimColor || '#ffd2a0';
  const rimSky = opts.rimSkyColor || '#9fc7ff';
  // Player-only by default. Pedestrians can opt in, but the extra hull is not
  // worth the draw calls for eight walkers.
  const wantOutline = opts.outline !== undefined ? !!opts.outline : !pedestrian;

  let skinColor = null;
  let torsoColor = null;
  try {
    // 1. Per-clone materials + shadows. Clone every material so template
    //    materials shared with other clones are never mutated.
    riderClone.traverse(o => {
      if (!o.isMesh || o.userData[DETAIL_FLAG]) return;
      // Keep the template material so disposeRiderLook() can restore it. Without
      // this, a re-enhance would clone the already-enhanced material and carry
      // stale rim uniforms into the new clone.
      if (!o.userData.rswOriginalMaterial) {
        o.userData.rswOriginalMaterial = Array.isArray(o.material) ? o.material.slice() : o.material;
        o.userData.rswOriginalShadow = { cast: o.castShadow, receive: o.receiveShadow };
      }
      o.castShadow = true;
      o.receiveShadow = true;
      const mapOne = (m) => {
        if (!m) return m;
        const c = tuneMaterial(m.clone());
        c.userData = { ...(c.userData || {}), rswLookOwned: true };
        rememberMaterial(riderClone, c);
        const kind = materialKind(c.name);
        if (rimOn) {
          const look = MATERIAL_LOOK[kind] || DEFAULT_LOOK;
          applyRim(c, {
            color: rimColor, skyColor: rimSky,
            strength: rimStrength, scale: look.rim || 1, power: rimPower,
          });
        }
        if (kind === 'skin' && c.color && !skinColor) skinColor = c.color.clone();
        if (kind === 'torso' && c.color && !torsoColor) torsoColor = c.color.clone();
        return c;
      };
      if (Array.isArray(o.material)) {
        o.material = o.material.map(mapOne);
      } else if (o.material) {
        o.material = mapOne(o.material);
      }
    });

    // 2. Optional inverted-hull outline. It is created before the detail
    //    early-return so `detail:false` still keeps the silhouette upgrade.
    if (wantOutline) {
      try {
        addOutline(riderClone, { width: opts.outlineWidth, color: opts.outlineColor });
      } catch (e) { /* outline is optional */ }
    }

    if (opts.detail === false) return riderClone;

    // 3. Detail materials: one for cloth/skin/face details, one glossier for
    //    the watch. Both are owned by this clone only.
    const detailMat = new THREE.MeshStandardMaterial({
      vertexColors: true, roughness: 0.72, metalness: 0.0,
    });
    detailMat.name = 'rsw_look_detail';
    detailMat.userData.rswLookOwned = true;
    if (rimOn) applyRim(detailMat, { color: rimColor, skyColor: rimSky, strength: rimStrength, scale: 0.55, power: rimPower });
    rememberMaterial(riderClone, detailMat);

    const watchMat = new THREE.MeshStandardMaterial({
      vertexColors: true, roughness: 0.46, metalness: pedestrian ? 0.08 : 0.14,
    });
    watchMat.name = 'rsw_look_watch';
    watchMat.userData.rswLookOwned = true;
    if (rimOn) applyRim(watchMat, { color: rimColor, skyColor: rimSky, strength: rimStrength, scale: 0.80, power: rimPower });
    rememberMaterial(riderClone, watchMat);

    // Derive a shaded skin tone from the real skin material when present.
    const skinShadeColor = skinColor ? skinColor.clone().multiplyScalar(0.82)
      : new THREE.Color('#a8754f');

    // 4. Head details (nose, ears, mouth, brows, cap badge, catchlights) on
    //    the head bone.
    try {
      const head = makeDetailMesh(headParts(info, skinShadeColor), detailMat, 'rsw_face_detail');
      attachToBone(riderClone, 'head', head);
    } catch (e) { /* skip face detail, keep materials */ }

    // 5. Eyelids: one mesh, shader-scaled for a cheap auto blink. The lids sit
    //    just in front of the eye boxes and are skin-coloured when open.
    if (!info.sunglasses) {
      try {
        const blinkMat = new THREE.MeshStandardMaterial({
          vertexColors: true, roughness: 0.70, metalness: 0.0,
        });
        blinkMat.name = 'rsw_look_blink';
        blinkMat.userData.rswLookOwned = true;
        blinkMat.onBeforeCompile = function (shader) {
          shader.uniforms.uRswBlink = { value: 0.08 };
          blinkMat.userData.rswBlinkUniform = shader.uniforms.uRswBlink;
          shader.vertexShader = shader.vertexShader.replace(
            '#include <common>',
            '#include <common>\nuniform float uRswBlink;'
          );
          shader.vertexShader = shader.vertexShader.replace(
            '#include <begin_vertex>',
            '#include <begin_vertex>\n\ttransformed.y *= uRswBlink;'
          );
        };
        blinkMat.customProgramCacheKey = () => 'rsw-blink-v1';
        if (rimOn) applyRim(blinkMat, { color: rimColor, skyColor: rimSky, strength: rimStrength, scale: 0.35, power: rimPower });
        rememberMaterial(riderClone, blinkMat);
        const blink = makeBlinkMesh(blinkParts(skinShadeColor), blinkMat, 'rsw_eyelid_detail', Math.random() * 10);
        blink.position.y = 1.585;
        attachToBone(riderClone, 'head', blink);
        riderClone.userData[BLINK_MAT] = blinkMat;
        riderClone.userData[BLINK_MESH] = blink;
      } catch (e) { /* blink is optional */ }
    }

    // 6. Wristwatch on the left hand bone.
    try {
      const watch = makeDetailMesh(watchParts(info), watchMat, 'rsw_watch_detail');
      attachToBone(riderClone, 'hand.L', watch);
    } catch (e) { /* skip watch */ }

    // 7. Shoe toe caps / laces, one merged mesh per foot bone.
    for (const [boneName, sx] of [['foot.L', 1], ['foot.R', -1]]) {
      try {
        const foot = makeDetailMesh(footParts(sx, info), detailMat, 'rsw_foot_detail.' + boneName);
        attachToBone(riderClone, boneName, foot);
      } catch (e) { /* skip that shoe detail */ }
    }

    // 8. Variant-specific clothing detail (Hoodie: kangaroo pocket + strings).
    if (info.hoodie) {
      try {
        const chest = makeDetailMesh(hoodieParts(info, torsoColor || new THREE.Color('#1b1f45')),
          detailMat, 'rsw_chest_detail');
        attachToBone(riderClone, 'chest', chest);
      } catch (restore) { /* skip hoodie detail */ }
    }

    riderClone.updateMatrixWorld(true);
  } catch (err) {
    // Look polish is optional: never let it break clone creation.
  }
  return riderClone;
}

/**
 * Generic look upgrade for a new model loaded through the new-model render
 * path: any GLB scene (rider, prop, building) with opaque MeshStandardMaterial
 * or MeshPhysicalMaterial meshes. Per-clone material clones convert physical
 * specular materials to MeshStandardMaterial, lock a matte watercolor PBR
 * response, and get the same emissive lift + directional rim/cel as the old
 * rider; template materials are never mutated; transparent/glass/basic/shader
 * materials are left as authored. Adds no lights and no draw calls.
 * Idempotent; never throws.
 *
 * @param {THREE.Object3D} modelClone
 * @param {{
 *   pedestrian?: boolean,
 *   lift?: number,
 *   nightLift?: number,
 *   inkLift?: number,
 *   inkNightLift?: number,
 *   night?: number,
 *   rim?: boolean,
 *   rimStrength?: number,
 *   rimPower?: number,
 *   rimColor?: string,
 *   rimSkyColor?: string,
 * }} [opts]
 * @returns {THREE.Object3D} modelClone
 */
export function enhanceModelLook(modelClone, opts = {}) {
  if (!modelClone || typeof modelClone.traverse !== 'function' || !modelClone.userData) return modelClone;
  if (modelClone.userData[MODEL_ENHANCED]) return modelClone;
  modelClone.userData[MODEL_ENHANCED] = true;
  const pedestrian = !!opts.pedestrian;
  const lift = opts.lift !== undefined ? Math.max(0, Number(opts.lift) || 0)
    : (pedestrian ? MODEL_LOOK.pedestrianLift : MODEL_LOOK.playerLift);
  const nightLift = opts.nightLift !== undefined ? Math.max(0, Number(opts.nightLift) || 0)
    : (pedestrian ? MODEL_LOOK.pedestrianNightLift : MODEL_LOOK.playerNightLift);
  const inkLift = opts.inkLift !== undefined ? Math.max(0, Number(opts.inkLift) || 0)
    : MODEL_LOOK.inkLift;
  const inkNightLift = opts.inkNightLift !== undefined ? Math.max(0, Number(opts.inkNightLift) || 0)
    : MODEL_LOOK.inkNightLift;
  const startNight = opts.night !== undefined ? opts.night : modelNight;
  const rimOn = opts.rim !== false;
  const rimStrength = Math.max(0, Number(opts.rimStrength)
    || (pedestrian ? MODEL_LOOK.pedestrianRim : MODEL_LOOK.playerRim));
  const rimPower = Math.max(1, Number(opts.rimPower) || MODEL_LOOK.rimPower);
  const rimColor = opts.rimColor || MODEL_LOOK.rimColor;
  const rimSky = opts.rimSkyColor || MODEL_LOOK.rimSkyColor;
  try {
    modelClone.traverse(o => {
      if (!o.isMesh || (o.userData && o.userData[DETAIL_FLAG])) return;
      if (!o.userData.rswOriginalMaterial) {
        o.userData.rswOriginalMaterial = Array.isArray(o.material) ? o.material.slice() : o.material;
        o.userData.rswOriginalShadow = { cast: o.castShadow, receive: o.receiveShadow };
      }
      o.castShadow = !pedestrian;
      o.receiveShadow = true;
      const mapOne = (m) => {
        if (!m || (!m.isMeshStandardMaterial && !m.isMeshPhysicalMaterial)) return m;
        if (m.transparent || (m.opacity !== undefined && m.opacity < 1)
          || /glass/i.test(m.name || '')) return m;
        const c = cloneLookMaterial(m);
        c.userData = { ...(c.userData || {}), rswLookOwned: true };
        rememberMaterial(modelClone, c);
        const isInk = isInkSurface(c, o);
        tuneWatercolorMaterial(c, isInk);
        applyModelLift(c, isInk ? inkLift : lift, isInk ? inkNightLift : nightLift, startNight);
        // The ink shell is an inverted hull: its rendered back faces have a
        // negative view-dot-normal, so a Fresnel rim would light the whole
        // outline instead of just the silhouette. Keep the ink line dark.
        if (rimOn && !isInk) {
          applyRim(c, { color: rimColor, skyColor: rimSky,
            strength: rimStrength, scale: 1, power: rimPower });
        }
        return c;
      };
      if (Array.isArray(o.material)) o.material = o.material.map(mapOne);
      else if (o.material) o.material = mapOne(o.material);
    });
    MODEL_ROOTS.add(modelClone);
    modelNightApplied = -1; // let the next setModelLookNight() apply to this clone
  } catch (err) {
    // Look polish is optional: never let it break clone creation.
  }
  return modelClone;
}

/**
 * Follow the game's night amount (0 day, 1 full night) on every material
 * owned by enhanced models. Called once per frame with the value returned by
 * lighting.setNight(); it does nothing when the amount is unchanged, so the
 * steady-state cost is one comparison. Updates only emissiveIntensity values
 * (uniform writes), never lights, textures or draw calls.
 *
 * @param {number} nightAmount 0..1
 * @returns {number} clamped night amount
 */
export function setModelLookNight(nightAmount) {
  const raw = Number(nightAmount);
  const n = Number.isFinite(raw) ? Math.max(0, Math.min(1, raw)) : 0;
  modelNight = n;
  if (modelNightApplied === n) return n;
  modelNightApplied = n;
  for (const root of MODEL_ROOTS) {
    if (!root || !root.userData || !root.userData[MODEL_ENHANCED]) {
      MODEL_ROOTS.delete(root);
      continue;
    }
    for (const m of (root.userData[OWNED_MATS] || [])) {
      const l = m && m.userData && m.userData.rswModelLift;
      if (l) m.emissiveIntensity = l.day + (l.night - l.day) * n;
    }
  }
  return n;
}

/**
 * Update the rim uniforms on every material owned by this clone. Useful for
 * time-of-day tinting or for turning the rim down on pedestrians.
 *
 * @param {THREE.Object3D} riderClone
 * @param {{color?: string, skyColor?: string, strength?: number, power?: number}} [opts]
 * @returns {boolean} true when at least one rim material was updated
 */
export function setRiderRim(riderClone, opts = {}) {
  if (!riderClone || !riderClone.userData) return false;
  let hit = false;
  for (const mat of (riderClone.userData[OWNED_MATS] || [])) {
    const u = mat && mat.userData && mat.userData[RIM];
    if (!u) continue;
    if (opts.color && u.uRswRimColor) u.uRswRimColor.value.set(opts.color);
    if (opts.skyColor && u.uRswRimSky) u.uRswRimSky.value.set(opts.skyColor);
    if (opts.strength !== undefined && u.uRswRimStrength) {
      const scale = u.uRswRimScale ? u.uRswRimScale.value : 1;
      u.uRswRimStrength.value = Math.max(0, Number(opts.strength) || 0) * scale;
    }
    if (opts.power !== undefined && u.uRswRimPower) {
      u.uRswRimPower.value = Math.max(1, Number(opts.power) || 3.1);
    }
    hit = true;
  }
  return hit;
}

/**
 * Show or hide the inverted-hull outline. No-op when the clone was enhanced
 * with `outline:false` or is a pedestrian.
 *
 * @param {THREE.Object3D} riderClone
 * @param {boolean} enabled
 * @returns {boolean} true when outline meshes exist
 */
export function setRiderOutline(riderClone, enabled) {
  if (!riderClone || !riderClone.userData) return false;
  const outlines = riderClone.userData[OUTLINE_MESHES] || [];
  for (const mesh of outlines) mesh.visible = !!enabled;
  return outlines.length > 0;
}

/**
 * Set a manual blink amount (0 open, 1 closed). Pass null to return to the
 * automatic blink cycle. No-op for sunglasses variants.
 *
 * @param {THREE.Object3D} riderClone
 * @param {number|null} amount
 * @returns {boolean} true when a blink mesh exists
 */
export function setRiderBlink(riderClone, amount) {
  if (!riderClone || !riderClone.userData) return false;
  const mesh = riderClone.userData[BLINK_MESH];
  if (!mesh) return false;
  if (amount === null || amount === undefined) {
    mesh.userData[BLINK_MANUAL] = false;
    return true;
  }
  mesh.userData[BLINK_MANUAL] = true;
  mesh.userData[BLINK_VALUE] = Math.max(0, Math.min(1, Number(amount) || 0));
  return true;
}

let shadowTexture = null;

function getShadowTexture() {
  if (shadowTexture) return shadowTexture;
  const size = 128;
  if (typeof document !== 'undefined' && document.createElement) {
    try {
      const canvas = document.createElement('canvas');
      canvas.width = size;
      canvas.height = size;
      const ctx = canvas.getContext('2d');
      if (ctx) {
        const g = ctx.createRadialGradient(size / 2, size / 2, 0, size / 2, size / 2, size / 2);
        g.addColorStop(0.00, 'rgba(0,0,0,1.0)');
        g.addColorStop(0.38, 'rgba(0,0,0,0.72)');
        g.addColorStop(0.68, 'rgba(0,0,0,0.28)');
        g.addColorStop(0.88, 'rgba(0,0,0,0.06)');
        g.addColorStop(1.00, 'rgba(0,0,0,0.0)');
        ctx.fillStyle = g;
        ctx.fillRect(0, 0, size, size);
        const tex = new THREE.CanvasTexture(canvas);
        tex.name = 'rsw_contact_shadow';
        tex.minFilter = THREE.LinearFilter;
        tex.magFilter = THREE.LinearFilter;
        tex.generateMipmaps = false;
        tex.wrapS = THREE.ClampToEdgeWrapping;
        tex.wrapT = THREE.ClampToEdgeWrapping;
        shadowTexture = tex;
        return tex;
      }
    } catch (e) { /* fall through to DataTexture */ }
  }
  // Headless fallback: the same soft falloff computed per pixel.
  const data = new Uint8Array(size * size * 4);
  for (let y = 0; y < size; y++) {
    for (let x = 0; x < size; x++) {
      const dx = (x + 0.5) / size * 2 - 1;
      const dy = (y + 0.5) / size * 2 - 1;
      const r = Math.min(1, Math.hypot(dx, dy));
      const a = r >= 0.88 ? Math.max(0, 1 - (r - 0.88) / 0.12) * 0.06
        : r >= 0.68 ? 0.06 + (0.88 - r) / 0.20 * 0.22
        : r >= 0.38 ? 0.28 + (0.68 - r) / 0.30 * 0.44
        : 0.72 + (0.38 - r) / 0.38 * 0.28;
      const i = (y * size + x) * 4;
      data[i] = 0; data[i + 1] = 0; data[i + 2] = 0;
      data[i + 3] = Math.round(Math.max(0, Math.min(1, a)) * 255);
    }
  }
  const tex = new THREE.DataTexture(data, size, size, THREE.RGBAFormat);
  tex.name = 'rsw_contact_shadow';
  tex.minFilter = THREE.LinearFilter;
  tex.magFilter = THREE.LinearFilter;
  tex.generateMipmaps = false;
  tex.needsUpdate = true;
  shadowTexture = tex;
  return tex;
}

/**
 * Soft circular contact shadow on a horizontal plane. Position it at ground
 * height + ~0.03 m and scale it for crouch/jump/airborne states. The plane lies
 * in the local XZ plane (rotate.x = -PI/2), so put it in a root that only
 * follows ground position (not a tilting/jumping character root).
 *
 * @param {number} [radius=0.55] world-space radius in metres
 * @param {number} [opacity=0.28] 0..1 depth of the shadow
 * @returns {THREE.Mesh}
 */
export function createContactShadow(radius = 0.55, opacity = 0.28) {
  const r = Math.max(0.05, Number(radius) || 0.55);
  const op = Math.max(0, Math.min(1, Number.isFinite(opacity) ? opacity : 0.28));
  const geo = new THREE.PlaneGeometry(r * 2, r * 2);
  const mat = new THREE.MeshBasicMaterial({
    map: getShadowTexture(),
    transparent: true,
    opacity: op,
    depthWrite: false,
    color: 0x000000,
    toneMapped: false,
    fog: false,
    polygonOffset: true,
    polygonOffsetFactor: -2,
    polygonOffsetUnits: -2,
    side: THREE.DoubleSide,
  });
  const mesh = new THREE.Mesh(geo, mat);
  mesh.name = 'rsw-contact-shadow';
  mesh.rotation.x = -Math.PI / 2;
  mesh.renderOrder = 2;
  mesh.userData.radius = r;
  mesh.userData.baseOpacity = op;
  mesh.castShadow = false;
  mesh.receiveShadow = false;
  return mesh;
}

/**
 * Remove and dispose the detail meshes and materials owned by this clone.
 * Template geometry and materials are untouched. The clone can be enhanced
 * again after disposal.
 *
 * @param {THREE.Object3D} riderClone
 */
export function disposeRiderLook(riderClone) {
  if (!riderClone || !riderClone.userData) return;
  const ud = riderClone.userData;
  const details = ud[DETAIL_MESHES] || [];
  for (const mesh of [...details]) {
    if (mesh.parent) mesh.parent.remove(mesh);
  }
  for (const mesh of (ud[OUTLINE_MESHES] || [])) {
    if (mesh.parent) mesh.parent.remove(mesh);
  }
  // Restore the template materials and shadow flags before disposing the
  // clones, so the same clone can be enhanced again with different flags.
  riderClone.traverse(o => {
    if (!o.isMesh) return;
    if (o.userData.rswOriginalMaterial) {
      o.material = o.userData.rswOriginalMaterial;
      delete o.userData.rswOriginalMaterial;
    }
    if (o.userData.rswOriginalShadow) {
      o.castShadow = !!o.userData.rswOriginalShadow.cast;
      o.receiveShadow = !!o.userData.rswOriginalShadow.receive;
      delete o.userData.rswOriginalShadow;
    }
  });
  for (const geo of (ud[OWNED_GEOS] || [])) {
    try { geo.dispose(); } catch (e) { /* already gone */ }
  }
  for (const mat of (ud[OWNED_MATS] || [])) {
    try { mat.dispose(); } catch (e) { /* already gone */ }
  }
  ud[DETAIL_MESHES] = [];
  ud[OUTLINE_MESHES] = [];
  ud[OWNED_GEOS] = [];
  ud[OWNED_MATS] = [];
  ud[BLINK_MESH] = null;
  ud[BLINK_MAT] = null;
  ud[ENHANCED] = false;
  ud[MODEL_ENHANCED] = false;
  MODEL_ROOTS.delete(riderClone);
}
