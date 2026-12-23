// Shared frozen IDs for the Survival base and loot loop.
// Lead-owned. Workers import from here and never redefine these values.

export const RESOURCE_IDS = Object.freeze([
  'wood', 'metal', 'cloth', 'parts', 'food', 'water', 'fuel', 'junk', 'chits',
]);

export const LEGACY_RESOURCE_ALIASES = Object.freeze({
  scrap: 'metal',
  meds: 'cloth',
});

export const TIER_IDS = Object.freeze([1, 2, 3, 4, 5]);
export const TIER_NAMES = Object.freeze({
  1: 'Lash', 2: 'Timber', 3: 'Block', 4: 'Sheet', 5: 'Plate',
});
export const TIER_HP_MULT = Object.freeze([1, 1.5, 2, 2.5, 3]);

export const RARITY_ORDER = Object.freeze(['common', 'uncommon', 'rare', 'legendary']);
export const RARITY_LABEL = Object.freeze({
  common: 'Common', uncommon: 'Uncommon', rare: 'Rare', legendary: 'Legendary',
});

export const PIECE_TYPES = Object.freeze([
  'floor', 'wall', 'door', 'roof', 'campfire', 'bedroll', 'stash', 'fence',
  'gate', 'workbench', 'water_collector', 'garden_plot',
]);

export const RECIPE_IDS = Object.freeze(['bandage', 'field_repair', 'harden']);

export const LOOT_KINDS = Object.freeze([
  'crate', 'fridge', 'toolbox', 'duffel', 'fuelcan',
]);

export const PLACE_TYPES = Object.freeze([
  'container', 'house', 'store', 'shed', 'wreck',
]);

export const ACCESS_TYPES = Object.freeze(['ground', 'roof', 'interior']);

export const POI_IDS = Object.freeze([
  'ledger', 'vault', 'archive', 'gym', 'diamond',
  'first_light', 'strip', 'redrock', 'lockers', 'broken_span',
  'north_gate', 'long_mile', 'orchard', 'shallows', 'stones',
]);

export const KEY_IDS = Object.freeze(POI_IDS.map((id) => 'key_' + id));

export const SITE_IDS = Object.freeze([
  'lee-st-house',
  'us72-strip-placeholder',
  'survey-downtown-edge',
  'survey-us72-strip-east',
  'survey-us72-strip-west',
  'survey-turner-lindsey',
  'survey-leemid',
  'survey-wheeler-lake-shore',
  'survey-north-terminus',
]);

export const EVENT_NAMES = Object.freeze({
  base: Object.freeze([
    'base:claimed', 'base:site-changed', 'piece:placed', 'piece:removed',
    'piece:selected', 'piece:upgraded', 'piece:repaired', 'piece:damaged',
    'piece:destroyed',
  ]),
  build: Object.freeze([
    'build:enter', 'build:exit', 'build:invalid', 'build:repair-all',
    'goal:changed', 'feedback:cue', 'onboarding:step',
  ]),
  loot: Object.freeze([
    'loot:search-start', 'loot:searched', 'loot:found', 'loot:jackpot',
    'loot:broadcast-drop', 'loot:refill', 'key:found',
  ]),
  siege: Object.freeze([
    'raid:forecast', 'raid:warn', 'raid:start', 'raid:hit', 'raid:breached',
    'raid:stolen', 'raid:end', 'raid:report', 'hollow:alert',
    'trap:triggered', 'heat:changed', 'decay:applied',
  ]),
  risk: Object.freeze([
    'poi:discovered', 'poi:entered', 'poi:cleared', 'hazard:hit',
    'key:used', 'route:set', 'beacon:progress', 'faction:changed',
  ]),
  economy: Object.freeze([
    'resource:gained', 'resource:spent', 'recipe:learned',
    'economy:crafted', 'salvage:done', 'chits:changed',
  ]),
  system: Object.freeze(['error:hud', 'save:migrated', 'save:failed']),
});

// Shared save keys. Only Lead-owned web/survival_save.js writes these.
export const SAVE_KEY = 'rsw.survival.v2';
export const SAVE_BAK_KEY = 'rsw.survival.v2.bak';
export const SAVE_VERSION = 2;
// F16: copies kept when a save cannot be loaded (never wiped silently).
export const SAVE_BROKEN_KEY = SAVE_KEY + '.broken';
export const SAVE_NEWER_KEY = SAVE_KEY + '.newer';
