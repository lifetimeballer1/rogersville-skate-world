// VFX slice 4: screen pass. Small hand-inked wavy edge (luma + depth), light
// paper grain fixed to the screen, soft vignette, gentle bloom only on warm
// emitters (fire, lamps, sun). Source guards + pure math; no GL needed.
// Run: node tests/js/vfx_screen_pass_test.mjs
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import {
  GRADE_PRESETS, gradeAtProgress, composeGrade, PHONE_PASS,
} from '../../web/visual_grade.js';

let checks = 0;
const ok = (cond, msg) => { assert.ok(cond, msg); checks++; };
const eq = (a, b, msg) => { assert.equal(a, b, msg); checks++; };
const clamp = (v, lo, hi) => Math.min(hi, Math.max(lo, v));

const postSrc = readFileSync(new URL('../../web/visual_post.js', import.meta.url), 'utf8').replace(/\r\n/g, '\n');
const gradeSrc = readFileSync(new URL('../../web/visual_grade.js', import.meta.url), 'utf8').replace(/\r\n/g, '\n');
const gameSrc = readFileSync(new URL('../../web/game.js', import.meta.url), 'utf8').replace(/\r\n/g, '\n');
const shader = postSrc.slice(postSrc.indexOf('const COMPOSITE_FRAG'), postSrc.indexOf('function clampQuality'));
const bright = postSrc.slice(postSrc.indexOf('const BRIGHT_FRAG'), postSrc.indexOf('const BLUR_FRAG'));

function num(src, key) {
  const m = src.match(new RegExp('\\b' + key + ':\\s*([0-9.]+)'));
  return m ? Number(m[1]) : NaN;
}
const ink = num(postSrc, 'ink');
const inkWidth = num(postSrc, 'inkWidth');
const inkDepth = num(postSrc, 'inkDepth');
const wobble = num(postSrc, 'wobble');
const paper = num(postSrc, 'paper');

// --- small numbers, phone-cheap -------------------------------------------
ok(Number.isFinite(ink) && ink > 0 && ink <= 0.6, 'ink strength is small');
ok(Number.isFinite(inkWidth) && inkWidth > 0 && inkWidth <= 1.5, 'ink width is small');
ok(Number.isFinite(inkDepth) && inkDepth > 0 && inkDepth <= 0.04, 'depth edge threshold is small');
ok(Number.isFinite(wobble) && wobble > 0 && wobble <= 0.5, 'wobble is tiny');
ok(Number.isFinite(paper) && paper > 0 && paper <= 0.05, 'paper grain is light');

// --- hand-inked wavy edge: luma + depth + tiny noise wobble ----------------
ok(shader.includes('uniform sampler2D tDepth'), 'composite samples depth');
ok(shader.includes('float linearDepth(vec2 uv)'), 'depth is linearised');
ok(shader.includes('uniform float uInkDepth'), 'depth ink uniform exists');
ok(shader.includes('uniform float uWobble'), 'wobble uniform exists');
ok(shader.includes('uniform float uInkDepthOn'), 'depth ink switch exists');
ok(/float rel = abs\(lN \* 0\.25 - lC\) \/ \(0\.22 \+ lC\)/.test(shader), 'luma edge uses relative luma');
ok(shader.includes('smoothstep(0.14, 0.55, rel)'), 'luma edge stays in the old soft range');
ok(shader.includes('texture2D(tDepth, uv).x'), 'linearDepth reads depth texture');
ok(shader.includes('smoothstep(uInkDepth * dC, uInkDepth * dC * 2.2 + 1e-3, dz)'), 'depth edge uses relative depth');
ok(shader.includes('1.0 - smoothstep(uFar * 0.35, uFar * 0.9, dC)'), 'depth edge fades at the horizon');
ok(shader.includes('edge = max(edge, edgeD)'), 'luma and depth edges combine');
ok(shader.includes('uWobble * 0.003'), 'wobble amplitude is tiny');
ok(/valueNoise\(uv \* 22\.0 \+ uTime \* 0\.22\)/.test(shader), 'wobble uses slow noise');
const wobbleMaxPx = 0.5 * wobble * 0.003 * 390;
ok(wobbleMaxPx > 0 && wobbleMaxPx < 0.5, 'wobble under half a pixel on a 390 wide screen');
ok(/ink = edge \* 0\.\d+ \* uInk;/.test(shader), 'ink strength is scaled down');

// --- depth prepass only at Q2 (phone/Q1 keeps luma only) -------------------
const depthAlloc = postSrc.indexOf('depthRT = makeDepthTarget');
const highGuard = postSrc.lastIndexOf('if (quality >= QUALITY_HIGH)', depthAlloc);
ok(depthAlloc !== -1 && highGuard !== -1 && depthAlloc - highGuard < 120,
  'depth target allocated only at Q2');
ok(/if \(quality >= QUALITY_HIGH && depthRT\)/.test(postSrc), 'depth pass gated to Q2');
ok(postSrc.includes("inkFrom: quality >= QUALITY_HIGH && depthRT ? 'depth+luma' : 'luma'"),
  'debug reports luma-only on Q1');
ok(postSrc.includes('depthActive:') && postSrc.includes('wobbleActive:') && postSrc.includes('paperActive:'),
  'debug reports screen pass state');

// --- light paper grain fixed to the screen ---------------------------------
const paperAt = shader.indexOf('Light paper grain fixed to the screen');
const paperBlock = shader.slice(paperAt, shader.indexOf('color += tooth', paperAt));
ok(paperAt !== -1 && !paperBlock.includes('uTime'), 'paper grain has no time term');
ok(paperBlock.includes('hash12(qp + 5.3)'), 'paper grain has fine screen-fixed fibre');
ok(paperBlock.includes('valueNoise(qp * 0.09)'), 'paper grain keeps soft mottle');

// --- soft vignette ----------------------------------------------------------
ok(shader.includes('float vig = 1.0 - uVignette * smoothstep(0.35, 0.85, length(q) * 1.25);'),
  'vignette is a soft smoothstep');
for (const g of GRADE_PRESETS) {
  ok(g.post.vignette > 0 && g.post.vignette <= 0.36, `${g.name} vignette stays soft and readable`);
}
eq(composeGrade({ progress: 1 }).post.vignette, GRADE_PRESETS[4].post.vignette, 'night vignette exact');

// --- gentle bloom only on warm emitters (fire, lamps, sun) -----------------
ok(bright.includes('uThreshold') && bright.includes('uKnee'), 'bright pass keeps threshold and knee');
ok(bright.includes('smoothstep(0.20, 0.48, (c.r - c.b) / max(br, 1e-4))'), 'warm gate is strong-warm only');
ok(bright.includes('float warmTh = 0.30 + max(0.0, uThreshold - 1.05) * 1.8;'), 'warm cutoff rises with daylight');
ok(bright.includes('float th = mix(uThreshold, warmTh, warm);'), 'warm pixels use the lowered cutoff');
ok(!bright.includes('tDepth') && bright.includes('tap(vUv + uTexel * vec2(-0.5, -0.5))'),
  'bright pass adds no extra texture tap');

function warmthRatio(r, g, b) { return (r - b) / Math.max(r, Math.max(g, b), 1e-4); }
function warmGate(r, g, b) {
  const t = clamp((warmthRatio(r, g, b) - 0.20) / (0.48 - 0.20), 0, 1);
  return t * t * (3 - 2 * t);
}
function warmCutoff(threshold) { return 0.30 + Math.max(0, threshold - 1.05) * 1.8; }
const skyBeige = [191 / 255, 187 / 255, 174 / 255]; // Noon fog/sky colour
eq(warmGate(...skyBeige), 0, 'warm beige sky is not a warm emitter');
ok(warmGate(1.0, 0.55, 0.25) > 0.95, 'orange fire is a warm emitter');
ok(warmGate(1.0, 0.82, 0.63) > 0.2, 'sun colour 0xffd2a0 passes the warm gate');
ok(warmCutoff(1.03) < 0.40, 'night warm cutoff is low enough for lamps');
ok(warmCutoff(1.40) > 0.85, 'noon warm cutoff ignores sunlit sand');
ok(warmCutoff(1.40) - warmCutoff(1.03) > 0.5, 'day/night warm cutoff separation');
for (const g of GRADE_PRESETS) {
  ok(g.post.bloomThreshold >= 1.0 && g.post.bloomThreshold <= 1.5, `${g.name} bloom threshold bounded`);
  ok(g.post.bloomStrength > 0 && g.post.bloomStrength <= 0.26, `${g.name} bloom stays gentle`);
  ok(g.post.saturation <= 0.72, `${g.name} still filmic, not heavy filter`);
}
ok(gradeAtProgress(1).post.bloomStrength <= 0.26, 'interpolated bloom stays gentle');
ok(composeGrade({ progress: 0.25 }).post.bloomThreshold >= 1.0, 'composed noon bloom threshold high');
ok(composeGrade({ progress: 1 }).post.bloomThreshold >= 0.85, 'composed night bloom threshold floor');

// --- no chromatic aberration ------------------------------------------------
ok(/chromaticAberration:\s*0\.0/.test(postSrc), 'CA default is zero');
ok(!/chromaticAberration/.test(gradeSrc), 'grade presets never enable CA');
ok(!/chromaticAberration/.test(gameSrc), 'game never enables CA');
ok(/if \(uCA > 0\.0001\)/.test(shader), 'CA branch is skipped at zero');

// --- phone-cheap: no extra post pass beyond the depth prepass --------------
const passes = (postSrc.match(/renderer\.render\(quadScene, quadCamera\)/g) || []).length;
eq(passes, 4, 'composite chain still has 4 fullscreen quad draws');
ok(postSrc.includes('if (!enabled || quality === QUALITY_OFF)'), 'Q0 stays direct render');
ok(postSrc.includes('smoothstep(0.35, 0.85, length(q) * 1.25)'), 'no heavy filter curve');

// --- S8 phone screen pass: one HDR target, one composite, no prepass/bloom --
const phoneFrag = postSrc.slice(postSrc.indexOf('const PHONE_COMPOSITE_FRAG'), postSrc.indexOf('function clampQuality'));
ok(phoneFrag.length > 200, 'phone composite shader exists');
eq(PHONE_PASS.bands, 4, 'four value bands');
eq(PHONE_PASS.bandSoftness, 0.75, 'band softness 0.75');
ok(PHONE_PASS.vignetteMax === 0.36, 'phone vignette clamp stays 0.36');
ok(phoneFrag.includes('uBands') && phoneFrag.includes('uBandSoftness'), 'phone shader reads band uniforms');
ok(phoneFrag.includes('float rel = abs(lN * 0.25 - lC) / (0.22 + lC);'), 'phone ink uses the existing Q1 luma ink math');
ok(phoneFrag.includes('smoothstep(0.14, 0.55, rel)'), 'phone ink uses the existing soft range');
ok(phoneFrag.includes('uPlayer') && phoneFrag.includes('smoothstep(uPlayer.z * 0.85, uPlayer.z * 1.25, length(dp))'),
  'value bands are masked off the player');
ok(phoneFrag.includes('nearFade') && phoneFrag.includes('uFogColor'), 'far horizon (fog-coloured pixels) gets no ink');
ok(!phoneFrag.includes('uTime'), 'phone composite has no time term (no grain/wobble animation)');
ok(!phoneFrag.includes('tBloom') && !phoneFrag.includes('tDepth') && !phoneFrag.includes('uInkDepth'),
  'phone composite has no bloom or depth texture');
ok(phoneFrag.includes('Light paper') || phoneFrag.includes('paper tooth'), 'phone composite keeps the screen-fixed paper tooth');
ok(/quality >= QUALITY_HIGH\) \{\n      depthRT = makeDepthTarget/.test(postSrc), 'depth target still Q2 only');
ok(postSrc.includes('sceneRT = makeTarget(width, height, true, 0);'), 'phone Q1 target has no MSAA');
ok(gradeSrc.includes('PHONE_PASS'), 'grade module exports the phone pass tint and bands');

// --- Wave B: phone Q1 boot behind the boot frame probe + auto-shed ---------
const vql = gameSrc.slice(gameSrc.indexOf('function visualQualityLevel'), gameSrc.indexOf('let atmosphereShed'));
const resetGov = gameSrc.slice(gameSrc.indexOf('function resetGovernor'), gameSrc.indexOf('function tickGovernor'));
ok(gameSrc.includes('const PHONE_POST_BOOT = true;'), 'phones boot at Q1 behind the boot frame probe');
ok(gameSrc.includes("import { createPhonePostProbe, parsePhonePostForce } from './phone_post_probe.js';"),
  'game imports the pure phone post probe');
ok(gameSrc.includes('const phonePostProbe = createPhonePostProbe({ forced: PHONE_POST_FORCE });'),
  'boot probe is created with the optional QA force');
ok(vql.includes('if (postShed) return 0;'), 'postShed forces Q0');
ok(/if \(PHONE_SUSTAINED\) \{\s*\n\s*if \(!PHONE_POST_BOOT\) return 0;\s*\n\s*return govStep >= 2 \? 0 : 1;/.test(vql),
  'phone quality is Q1 until postShed');
ok(gameSrc.includes('beginPhonePostProbe();') && gameSrc.includes('tickPhonePostProbe(t, rawDt);'),
  'probe begins at load ready and samples the frame loop');
ok(/postShed = true;\s*\n\s*applyVisualQuality\(\);/.test(gameSrc),
  'probe failure sheds post to Q0');
ok(/if \(!PHONE_SUSTAINED\) \{\s*\n\s*atmosphereShed = false;\s*\n\s*postShed = false;/.test(resetGov),
  'vehicle changes keep the phone look state');
ok(resetGov.includes("postShed ? 'shed' : 'Q1'"), 'reset log names the phone post state');
ok(gameSrc.includes('setRiderOutline(activeRig.riderClone, q >= 1);'),
  'rider outline follows the quality tier');
ok(gameSrc.includes('phonePost: {') && gameSrc.includes('probe: phonePostProbe.state()'),
  'diagnostics report the phone post probe');
ok(gameSrc.includes('atmosphereShed') && gameSrc.includes('postShed'), 'governor sheds atmosphere then post');
ok(gameSrc.indexOf("} else if (!postShed)") > 0
  && gameSrc.indexOf("atmosphere shed first") < gameSrc.indexOf("post shed second"),
  'post shed is the second rung, after atmosphere');
ok(postSrc.includes('inkFrom: quality >= QUALITY_HIGH && depthRT ? \'depth+luma\' : \'luma\''),
  'phone ink reports luma-only');

console.log(`vfx_screen_pass_test PASS (${checks} checks)`);
