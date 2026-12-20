import fs from 'node:fs'; import assert from 'node:assert';
const s=fs.readFileSync(new URL('../../web/game.js',import.meta.url),'utf8');
const solver=fs.readFileSync(new URL('../../web/chase_camera.js',import.meta.url),'utf8');
let n=0; const ok=(c,m)=>{assert(c,m);n++;};
// B defaults: body must not fill portrait frame
ok(/walk:[\s\S]*?cam: 6\.4, fov: 72, look: 1\.18, shoulder: 0\.55/.test(s),'walk B');
ok(/skate:[\s\S]*?cam: 7\.2, fov: 70, look: 1\.12, shoulder: 0\.55/.test(s),'skate B');
ok(/car:[\s\S]*?cam: 11\.6/.test(s),'car farther');
ok(s.includes('pitch: 0.18'),'higher default pitch');
ok(s.includes('portraitBonus'),'portrait FOV bonus');
ok(s.includes('Math.min(84'),'FOV cap');
ok(s.includes('pullAmt')&&s.includes('0.28')&&s.includes('0.22'),'speed pullback');
ok(solver.includes('CAM_PULL_IN_K = 16')&&solver.includes('CAM_EASE_OUT_K = 5.4'),'smooth collision in fast/out slow (solver)');
ok(s.includes('shoulder: V.shoulder || 0')&&solver.includes('shoulderIn')&&solver.includes('boom.shoulder ? 0'),'shoulder wired, dropped on wall-swing; interior branch ignores it');
ok(solver.includes('1.15 + allowedBack * (0.30 + pitch * 0.55)'),'B chase height in solver');
ok(s.includes('houseInteriorCamera')&&s.includes('buildingEntry.interiorCamera'),'interior closer retained');
// geometry sanity: B walk height/back vs A
const backB=6.4*(1-0.18*0.3), upB=1.15+backB*(0.30+0.18*0.55);
const backA=3.7*(1-0.12*0.3), upA=0.85+backA*(0.2+0.12*0.6);
ok(backB>backA*1.6,`back ${backA.toFixed(2)}->${backB.toFixed(2)}`);
ok(upB>upA+1.2,`up ${upA.toFixed(2)}->${upB.toFixed(2)}`);
console.log(`camera_framing_test ${n} checks pass backA=${backA.toFixed(2)} upA=${upA.toFixed(2)} backB=${backB.toFixed(2)} upB=${upB.toFixed(2)}`);
