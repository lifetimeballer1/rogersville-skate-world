// Night raider telegraph readability, chase/escape fairness, and cleanup.
// Run: node tests/js/night_raider_feel_test.mjs
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import * as THREE from '../../web/three.module.js';
import {
  RAIDER_TELEGRAPH, RAIDER_CHASE_SPEED, RAIDER_DEAGGRO_SLACK,
  DODGE_DURATION, DETECT_RANGE_OPEN, raiderShouldAggro,
} from '../../web/combat_feel.js';
import { createNightRaid } from '../../web/night_raid.js';

let n = 0;
const ok = (c, m) => { assert.ok(c, m); n++; };

ok(RAIDER_TELEGRAPH >= 0.55 && RAIDER_TELEGRAPH <= 0.75, 'telegraph is long enough for a phone dodge');
ok(RAIDER_TELEGRAPH > DODGE_DURATION, 'dodge can finish inside the wind-up');
ok(RAIDER_CHASE_SPEED > 2.1, 'raiders still catch a walking Eli');
ok(RAIDER_CHASE_SPEED < 8, 'a skating Eli can still break away');
ok(RAIDER_DEAGGRO_SLACK >= 4, 'escape slack is wider than the old 3.5 m');
ok(raiderShouldAggro(DETECT_RANGE_OPEN + 4.0, false, true), 'hunt holds through a short skate burst');
ok(!raiderShouldAggro(DETECT_RANGE_OPEN + RAIDER_DEAGGRO_SLACK + 0.2, false, true),
  'clearing detect+slack drops the hunt');

const player = { x: 2, y: 2, crouch: false };
const hits = [];
const raid = createNightRaid({
  THREE,
  scene: new THREE.Scene(),
  getPieces: () => [{ index: 0, type: 'wall', hp: 40, label: 'Wall' }],
  footprintOf: () => ({ cx: 0, cy: 0, hw: 2, hd: 2 }),
  maxHpOf: () => 40,
  getSite: () => ({ id: 'site', polygon_m: [[-4, -4], [4, -4], [4, 4], [-4, 4]] }),
  getClaimedSiteId: () => 'site',
  getPlayer: () => player,
  onPlayerHit: (hit) => hits.push(hit),
  applyDamage: () => ({ ok: true, hp: 40, maxHp: 40, amount: 0 }),
  onBanner: () => {},
});

ok(raid.start(2, { wave: 1, hitDamage: 1, interval: 2.5 }), 'raid starts');
const spawned = raid.listActors()[0];
ok(spawned, 'one raider spawned');
player.x = spawned.x + 1.2;
player.y = spawned.y;
raid.update(0.05);
const hunting = raid.state().actors[0];
ok(hunting && (hunting.state === 'hunting' || hunting.state === 'telegraph'),
  'nearby Eli pulls the raider off the wall');
ok(/Raider/.test(raid.hudLine()), 'HUD names the hunt');

const live = raid.group.getObjectByName('night-raider-0');
const ring = live && live.getObjectByName('raider-telegraph');
ok(ring, 'telegraph ring is parented to the raider');

// Close the gap so the wind-up starts, then confirm the hit waits for the telegraph.
player.x = hunting.x + 1.1;
player.y = hunting.y;
raid.update(0.05);
ok(raid.state().actors[0].state === 'telegraph', 'close range starts the wind-up');
ok(raid.hudLine().includes('winding up'), 'HUD calls the wind-up');
ok(ring.visible, 'wind-up shows the ground ring');
raid.update(RAIDER_TELEGRAPH * 0.4);
ok(hits.length === 0, 'hit does not land mid-telegraph');
raid.update(RAIDER_TELEGRAPH);
ok(hits.length >= 1, 'hit lands after the telegraph');

// Skate clear: leave detect+slack and the raider returns to the wall.
player.x = raid.state().actors[0].x + DETECT_RANGE_OPEN + RAIDER_DEAGGRO_SLACK + 2;
player.y = raid.state().actors[0].y;
raid.update(0.05);
ok(raid.state().actors[0].state === 'walking' || raid.state().actors[0].state === 'attacking',
  'breaking range ends the hunt');

raid.clear();
ok(!raid.group.getObjectByName('night-raider-0'), 'clear removes the actor');
ok(raid.hudLine() === '', 'clear drops the hunt line');

const raidSrc = readFileSync(new URL('../../web/night_raid.js', import.meta.url), 'utf8');
ok(raidSrc.includes('raider-telegraph'), 'raid builds a telegraph marker');
ok(raidSrc.includes('Raider winding up'), 'raid HUD names the wind-up');
ok(raidSrc.includes('face(a, prey.x, prey.y, step, true)'), 'hunt facing eases toward Eli');

console.log('PASS night raider feel: telegraph, chase/escape, cleanup (' + n + ' checks)');
