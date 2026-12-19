// Slice 1 grade: desaturate/cooler/darker, warmth blooms only, fog blue-grey,
// zone tints, readability clamps. Run: node tests/js/visual_grade_test.mjs
import assert from 'node:assert';
import { GRADE_PRESETS, GRADE_BY_NAME, ZONE_TINTS, gradeAtProgress, composeGrade, blendHex } from '../../web/visual_grade.js';

let n = 0; const ok = (c, m) => { assert.ok(c, m); n++; };

// Darker + desaturated vs the old warm defaults (exp .94-1.04, sat .80).
for (const g of GRADE_PRESETS) {
  ok(g.post.saturation <= 0.72, `${g.name} desaturated`);
  ok(g.post.bloomThreshold >= 1.0, `${g.name} bloom only fire/lamps`);
  ok(g.fogFar >= 420, `${g.name} visibility stays good`);
}
// Readability floors (2026-12-17 re-inspection of PR #194 screenshots):
// dusk/night crushed to pure-black ground, so exposure/hemi/lift have
// floors and contrast/vignette ceilings. Tension then judged the first
// readable night too bright (2026-12-18), so night also has ceilings:
// darker than that pass, still above the crushed PR #194 values.
ok(GRADE_BY_NAME.Dusk.exposure >= 0.97 && GRADE_BY_NAME.Night.exposure >= 0.94, 'dusk/night exposure floor');
ok(GRADE_BY_NAME.Night.exposure <= 0.99, 'night exposure ceiling: darker night');
ok(GRADE_BY_NAME.Dusk.hemiI >= 1.15 && GRADE_BY_NAME.Night.hemiI >= 1.2, 'dusk/night ambient fill floor');
ok(GRADE_BY_NAME.Night.hemiI <= 1.3, 'night ambient fill ceiling: darker night');
ok(GRADE_BY_NAME.Dusk.post.lift >= 0.02 && GRADE_BY_NAME.Night.post.lift >= 0.02, 'shadow lift floor: no pure-black ground');
ok(GRADE_BY_NAME.Night.post.lift <= 0.025, 'night shadow lift ceiling: darker night');
ok(GRADE_BY_NAME.Dusk.post.contrast <= 1.05 && GRADE_BY_NAME.Night.post.contrast <= 1.06, 'contrast pivot must not crush shadows');
ok(GRADE_BY_NAME.Night.post.vignette <= 0.35, 'night vignette ceiling');
ok(GRADE_BY_NAME.Night.sunI >= 1.65 && GRADE_BY_NAME.Night.sunI <= 1.8, 'moonlight carries silhouettes without daylighting night');
ok(GRADE_BY_NAME.Night.post.saturation <= 0.46, 'night grass stays muted');
ok(GRADE_BY_NAME.Night.post.saturation < GRADE_BY_NAME.Noon.post.saturation, 'night near-monochrome');
ok(GRADE_BY_NAME.Night.post.bloomStrength > GRADE_BY_NAME.Noon.post.bloomStrength, 'warm points carry night');
// Fog cools toward blue-grey at dusk/night (blue channel >= red).
for (const name of ['Dusk', 'Night']) {
  const f = GRADE_BY_NAME[name].fog;
  ok((f & 255) >= ((f >> 16) & 255), `${name} fog blue-grey`);
}
// Interpolation is continuous and endpoints exact.
ok(gradeAtProgress(0).fog === GRADE_BY_NAME.Dawn.fog, 'dawn exact');
ok(gradeAtProgress(1).exposure === GRADE_BY_NAME.Night.exposure, 'night exact');
const mid = gradeAtProgress(0.625);
// Exposure compensates as light falls (auto-exposure), sun does the darkening.
ok(mid.exposure > GRADE_BY_NAME.Golden.exposure && mid.exposure < GRADE_BY_NAME.Dusk.exposure, 'golden->dusk exposure compensates');
ok(gradeAtProgress(0.625).sunI < GRADE_BY_NAME.Golden.sunI, 'golden->dusk sun falls');
ok(blendHex(0x000000, 0xffffff, 0.5) === 0x808080, 'blendHex');
// Zone tints: homestead warmest, woods/lake cooler, all bounded.
ok(ZONE_TINTS.homestead.temperatureAdd > ZONE_TINTS['north-woods'].temperatureAdd, 'homestead warmest');
for (const z of Object.values(ZONE_TINTS)) ok(z.fogMix <= 0.3, 'zone tint is a lean, not a repaint');
// Composer clamps: max dread+wet+zone still readable, fog never soup.
const worst = composeGrade({
  progress: 1, zone: 'north-woods',
  wet: { saturationMul: 0.84, temperatureAdd: -0.1, contrastMul: 1.05, vignetteAdd: 0.05, bloomThresholdMul: 0.82, fogGreyAdd: 0.22, exposureMul: 0.96 },
  dread: { fog: { nearMul: 0.75, farMul: 0.72, coolShift: 0.45 }, grade: { saturationMul: 0.72, temperatureAdd: -0.18, contrastAdd: 0.1, exposureMul: 0.93 }, vignette: 0.42, static: { grain: 0.014 } },
});
ok(worst.fogFar >= 320, 'fog far floor');
ok(worst.post.vignette <= 0.36 && worst.post.saturation >= 0.35, 'HUD readable clamps');
ok(worst.post.lift >= 0.02, 'dread/wet never shed the shadow lift');
ok(worst.post.bloomThreshold >= 0.85, 'bloom threshold floor');
ok(worst.exposure >= 0.55, 'exposure floor');
// Flash opens the frame (lightning), never strobes exposure past cap.
const flash = composeGrade({ progress: 1, flash: 0.5 });
ok(flash.exposure > composeGrade({ progress: 1 }).exposure && flash.exposure <= 1.25, 'flash lifts, capped');
// Null-safe leans.
ok(composeGrade({}).phase === 'Noon', 'defaults noon');
ok(composeGrade({ progress: NaN, zone: 'nope', wet: null, dread: null }).fogFar > 0, 'garbage safe');
// Century canopy lean: greener/dimmer at noon, ~none at night, bounded.
const openNoon = composeGrade({ progress: 0.25 });
const canopyNoon = composeGrade({ progress: 0.25, canopy: 1 });
ok(canopyNoon.exposure < openNoon.exposure && canopyNoon.exposure > openNoon.exposure * 0.9, 'canopy dims a little');
ok(canopyNoon.hemiI < openNoon.hemiI, 'canopy hemi dims');
ok(canopyNoon.fogFar >= 320 && canopyNoon.fogFar < openNoon.fogFar, 'canopy fog closer, floor kept');
ok(((canopyNoon.fog >> 8) & 255) > ((openNoon.fog >> 8) & 255) - 40, 'canopy fog greener lean');
ok(canopyNoon.post.shadowTint[1] > openNoon.post.shadowTint[1], 'canopy shadow tint greener');
const canopyNight = composeGrade({ progress: 1, canopy: 1 });
ok(Math.abs(canopyNight.exposure - composeGrade({ progress: 1 }).exposure) < 0.01, 'canopy ~none at night');
ok(composeGrade({ progress: 0.25, canopy: 99 }).canopy <= 1, 'canopy clamped');
console.log(`visual_grade_test: ${n} checks passed`);
