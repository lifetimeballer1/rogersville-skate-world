// B2 claim inference (F1 fix 2): a fresh profile must claim the 1205 lot.
// The legacy profile default base (lee-st-house) is auto-saved with no pieces;
// that layout is not a claim. An old save that really built at Lee St stays
// claimed. Run: node tests/js/base_claim_test.mjs
import assert from 'node:assert';
import { readFileSync } from 'node:fs';
import { inferClaim, LEGACY_DEFAULT_SITE_ID, CLAIM_KEY } from '../../web/base_build.js';
import { defaultProfile, normalizeProfile, claimRecordFromProfile } from '../../web/survival_save.js';

const SITES = [
  { id: 'lee-st-house', name: 'Lee Street house' },
  { id: 'turner-1205-white-house', name: '1205 Turner Lindsey white house' },
  { id: 'us72-strip-placeholder', name: 'US-72 strip placeholder site' },
];
const LAYOUT_KEY = 'rsw.base.v1';
const memStore = (obj) => {
  const m = new Map(Object.entries(obj || {}));
  return { getItem: (k) => (m.has(k) ? m.get(k) : null), setItem: (k, v) => m.set(k, String(v)) };
};
const layout = (siteId, extra = {}) => JSON.stringify({ version: 1, siteId, wild: false, pieces: [], hearth: null, ...extra });
const piece = { t: 'wall', x: 4, y: 4, r: 0, hp: 100, tier: 1 };
const claim = (siteId) => JSON.stringify({ version: 1, siteId, at: 1 });

let checks = 0;
const ok = (cond, msg) => { checks += 1; assert.ok(cond, msg); };

ok(LEGACY_DEFAULT_SITE_ID === 'lee-st-house', 'legacy default site id is lee-st-house');
ok(CLAIM_KEY === 'rsw.base.claim.v1', 'claim key unchanged');

// 1. Fresh profile: profile default writes an empty Lee St layout -> no claim yet.
ok(inferClaim(memStore({ [LAYOUT_KEY]: layout('lee-st-house') }), SITES) === null,
  'fresh profile with the empty default Lee St layout is NOT claimed');
ok(inferClaim(memStore({ [LAYOUT_KEY]: layout('lee-st-house', { pieces: undefined }) }), SITES) === null,
  'layout without a pieces array is not a claim');
ok(inferClaim(memStore({}), SITES) === null, 'empty storage has no claim');
ok(inferClaim(memStore({ [LAYOUT_KEY]: 'not json' }), SITES) === null, 'broken layout JSON has no claim');

// 2. Old save that really built at Lee St keeps Lee St (layout fallback, no claim key).
ok(inferClaim(memStore({ [LAYOUT_KEY]: layout('lee-st-house', { pieces: [piece] }) }), SITES) === 'lee-st-house',
  'old save with Lee St pieces stays claimed at lee-st-house');
ok(inferClaim(memStore({ [LAYOUT_KEY]: layout('lee-st-house', { hearth: { x: 2, y: 2 } }) }), SITES) === 'lee-st-house',
  'old save with a Lee St hearth stays claimed at lee-st-house');
// 3. Old save with the claim store set stays claimed.
ok(inferClaim(memStore({ [CLAIM_KEY]: claim('lee-st-house'), [LAYOUT_KEY]: layout('lee-st-house') }), SITES) === 'lee-st-house',
  'saved Lee St claim with an empty layout stays claimed');
// 4. The 1205 lot is claimed by the claim store, with or without pieces.
ok(inferClaim(memStore({ [CLAIM_KEY]: claim('turner-1205-white-house'), [LAYOUT_KEY]: layout('turner-1205-white-house') }), SITES) === 'turner-1205-white-house',
  'claim store 1205 wins');
ok(inferClaim(memStore({ [LAYOUT_KEY]: layout('turner-1205-white-house', { pieces: [piece] }) }), SITES) === 'turner-1205-white-house',
  'saved 1205 layout with pieces is claimed');
ok(inferClaim(memStore({ [CLAIM_KEY]: claim('turner-1205-white-house'), [LAYOUT_KEY]: layout('lee-st-house', { pieces: [piece] }) }), SITES) === 'turner-1205-white-house',
  'claim store 1205 wins over an old Lee St layout');
// 5. Unknown site ids never claim.
ok(inferClaim(memStore({ [LAYOUT_KEY]: layout('no-such-site', { pieces: [piece] }) }), SITES) === null,
  'unknown site id is ignored');
ok(inferClaim(memStore({ [CLAIM_KEY]: claim('no-such-site') }), SITES) === null,
  'unknown claim id is ignored');

// 6. Profile route (the game's profileStorageShim): a fresh v2 profile has no
// claim record, and inferClaim over a shim built from it returns null.
const shimFromProfile = (profile) => ({
  getItem(k) {
    if (k === CLAIM_KEY) { const c = claimRecordFromProfile(profile); return c ? JSON.stringify(c) : null; }
    if (k === LAYOUT_KEY) return JSON.stringify(profile.base || null);
    return null;
  },
});
const fresh = defaultProfile(5);
ok(fresh.base.siteId === 'lee-st-house', 'fresh profile still starts on the legacy Lee St base');
ok(fresh.base.claimSiteId === null, 'fresh profile base has no claim');
ok(claimRecordFromProfile(fresh) === null, 'fresh profile reports no claim record');
ok(inferClaim(shimFromProfile(fresh), SITES) === null, 'fresh profile: inferClaim over the profile shim is null (Claim this lot on 1205)');
const freshAgain = normalizeProfile(JSON.parse(JSON.stringify(fresh)), 5);
ok(freshAgain.base.claimSiteId === null, 'reload keeps claimSiteId null (save round trip)');
ok(inferClaim(shimFromProfile(freshAgain), SITES) === null, 'reloaded fresh profile is still unclaimed');
// A saved claim (tapping the pill on 1205) becomes the claim record.
const claimed = JSON.parse(JSON.stringify(fresh));
claimed.base.siteId = 'turner-1205-white-house';
claimed.base.claimSiteId = 'turner-1205-white-house';
const claimedAgain = normalizeProfile(claimed, 5);
ok(claimedAgain.base.claimSiteId === 'turner-1205-white-house', 'claim round-trips through normalizeProfile');
ok(inferClaim(shimFromProfile(claimedAgain), SITES) === 'turner-1205-white-house', 'claimed 1205 profile reports 1205');
// Old save that really built at Lee St: claimSiteId survives reload and is kept.
const oldLee = JSON.parse(JSON.stringify(fresh));
oldLee.base.pieces = [{ t: 'wall', x: 4, y: 4, r: 0, hp: 100, tier: 1 }];
oldLee.base.claimSiteId = 'lee-st-house';
const oldLeeAgain = normalizeProfile(oldLee, 5);
ok(oldLeeAgain.base.claimSiteId === 'lee-st-house', 'old built Lee St claim survives reload');
ok(inferClaim(shimFromProfile(oldLeeAgain), SITES) === 'lee-st-house', 'old save that built at Lee St stays claimed there');

// 7. The shipped shim must not fabricate a claim from base.siteId.
const game = readFileSync(new URL('../../web/game.js', import.meta.url), 'utf8');
const claimBranch = game.match(/if \(key === 'rsw\.base\.claim\.v1'\) \{[\s\S]{0,420}?\}/)?.[0] || '';
ok(claimBranch.includes('claimRecordFromProfile'), 'profile shim reports the claim record, not base.siteId');
ok(!/if \(key === 'rsw\.base\.claim\.v1'\) \{\s*return survivalProfile\.base\.siteId/.test(game), 'profile shim does not turn base.siteId into a claim');

console.log(`base_claim PASS (${checks} checks)`);
