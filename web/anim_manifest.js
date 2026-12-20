// Shared 19-bone animation pack contract for Rogersville Skate World.
// Pure data: no three.js, no DOM. Runtime loading lives in anim_pack.js.

export const ANIM_PACK_ID = 'anim-pack-19';
export const ANIM_PACK_PATH = 'models/anim-pack-19/anim-pack-19.glb';
export const ANIM_PACK_MAX_BYTES = 1_400_000;

export const BONE_NAMES_19 = Object.freeze([
  'hips', 'spine', 'chest', 'neck', 'head',
  'shoulder.L', 'shoulder.R',
  'upper_arm.L', 'upper_arm.R',
  'lower_arm.L', 'lower_arm.R',
  'hand.L', 'hand.R',
  'upper_leg.L', 'upper_leg.R',
  'lower_leg.L', 'lower_leg.R',
  'foot.L', 'foot.R',
]);

export const CLIP_ALIAS = Object.freeze({
  SkateCruise: 'SkateGlide',
  Ollie: 'SkateOllie',
  Fall: 'Bail',
  Brake: 'SkateBrake',
  Pivot: 'Turn',
  Sneak: 'CrouchWalk',
});

// Every clip the shared pack must carry. Categories match the Game Bible
// action inventory (locomotion, skate, survival, story, combat).
export const PACK_CLIPS = Object.freeze([
  // Core locomotion / traversal
  'Idle', 'IdleLook', 'Walk', 'Run', 'Sprint',
  'CrouchIdle', 'CrouchWalk', 'Turn',
  'Jump', 'Vault', 'Climb', 'Fall', 'Land',
  // Skateboarding
  'SkatePush', 'SkateCruise', 'SkateGlide',
  'SkateCarveLeft', 'SkateCarveRight',
  'SkateOllie', 'Ollie', 'SkateBrake', 'Brake',
  'SkatePickupBoard', 'SkateDropBoard', 'Bail',
  // Vehicle
  'BikePedal', 'CarDrive', 'Sit',
  // Doors and entry
  'OpenDoor', 'UnlockDoor', 'Lockpick',
  'BarricadeDoor', 'HammerBoard', 'KnockDoor', 'ForceDoor',
  // Looting
  'SearchContainer', 'PickupGround', 'PickupTable',
  'OpenBackpack', 'InventoryCheck',
  // Crafting and repairs
  'CraftTable', 'RepairTech', 'PlaceFurniture', 'CarryBox',
  'SetTrap', 'CheckTrap',
  // Resting
  'SitDown', 'StandUp', 'SitIdleTalk', 'Sleep', 'Rest',
  'EatDrink', 'BandageHeal',
  // Story / social / faction
  'TalkGesture', 'ListenNod', 'HandOverItem',
  'ReadNote', 'CheckLedger', 'UseRadio',
  'BartendWipe', 'GuardIdle', 'PatrolLookout',
  'TiedCapturedIdle', 'EmoteWave', 'Point', 'Victory',
  // Combat / stealth / danger
  'MeleeSwing', 'MeleeHeavy', 'BlockGuard', 'DodgeStep',
  'HitReact', 'ThrowItem', 'SurrenderHandsUp',
  'HallowStalk', 'HallowLunge',
]);

export const LOOP_CLIPS = Object.freeze(new Set([
  'Idle', 'IdleLook', 'Walk', 'Run', 'Sprint',
  'CrouchIdle', 'CrouchWalk',
  'SkatePush', 'SkateCruise', 'SkateGlide',
  'SkateCarveLeft', 'SkateCarveRight', 'SkateBrake', 'Brake',
  'BikePedal', 'CarDrive', 'Sit', 'SitIdleTalk', 'Sleep', 'Rest',
  'Lockpick', 'SearchContainer', 'CraftTable', 'RepairTech',
  'CarryBox', 'BartendWipe', 'GuardIdle', 'PatrolLookout',
  'TiedCapturedIdle', 'UseRadio', 'TalkGesture', 'ListenNod',
  'BlockGuard', 'HallowStalk', 'SurrenderHandsUp',
]));

export const ONE_SHOT_CLIPS = Object.freeze(new Set(
  PACK_CLIPS.filter((name) => !LOOP_CLIPS.has(name)),
));

// Gameplay action -> clip. Missing clips fall back through FALLBACK_CLIP.
export const ACTION_CLIP = Object.freeze({
  idle: 'Idle',
  idleLook: 'IdleLook',
  walk: 'Walk',
  run: 'Run',
  sprint: 'Sprint',
  crouchIdle: 'CrouchIdle',
  crouchWalk: 'CrouchWalk',
  turn: 'Turn',
  jump: 'Jump',
  vault: 'Vault',
  climb: 'Climb',
  fall: 'Fall',
  land: 'Land',
  skatePush: 'SkatePush',
  skateCruise: 'SkateCruise',
  skateGlide: 'SkateGlide',
  skateCarveLeft: 'SkateCarveLeft',
  skateCarveRight: 'SkateCarveRight',
  skateOllie: 'SkateOllie',
  skateBrake: 'SkateBrake',
  skatePickupBoard: 'SkatePickupBoard',
  skateDropBoard: 'SkateDropBoard',
  bail: 'Bail',
  bikePedal: 'BikePedal',
  carDrive: 'CarDrive',
  sit: 'Sit',
  openDoor: 'OpenDoor',
  unlockDoor: 'UnlockDoor',
  lockpick: 'Lockpick',
  barricadeDoor: 'BarricadeDoor',
  hammerBoard: 'HammerBoard',
  knockDoor: 'KnockDoor',
  forceDoor: 'ForceDoor',
  searchContainer: 'SearchContainer',
  pickupGround: 'PickupGround',
  pickupTable: 'PickupTable',
  openBackpack: 'OpenBackpack',
  inventoryCheck: 'InventoryCheck',
  craftTable: 'CraftTable',
  repairTech: 'RepairTech',
  placeFurniture: 'PlaceFurniture',
  carryBox: 'CarryBox',
  setTrap: 'SetTrap',
  checkTrap: 'CheckTrap',
  sitDown: 'SitDown',
  standUp: 'StandUp',
  sitIdleTalk: 'SitIdleTalk',
  sleep: 'Sleep',
  rest: 'Rest',
  eatDrink: 'EatDrink',
  bandageHeal: 'BandageHeal',
  talkGesture: 'TalkGesture',
  listenNod: 'ListenNod',
  handOverItem: 'HandOverItem',
  readNote: 'ReadNote',
  checkLedger: 'CheckLedger',
  useRadio: 'UseRadio',
  bartendWipe: 'BartendWipe',
  guardIdle: 'GuardIdle',
  patrolLookout: 'PatrolLookout',
  tiedCapturedIdle: 'TiedCapturedIdle',
  emoteWave: 'EmoteWave',
  point: 'Point',
  victory: 'Victory',
  meleeSwing: 'MeleeSwing',
  meleeHeavy: 'MeleeHeavy',
  blockGuard: 'BlockGuard',
  dodgeStep: 'DodgeStep',
  hitReact: 'HitReact',
  throwItem: 'ThrowItem',
  surrenderHandsUp: 'SurrenderHandsUp',
  hallowStalk: 'HallowStalk',
  hallowLunge: 'HallowLunge',
});

export const FALLBACK_CLIP = Object.freeze({
  Run: 'Walk',
  Sprint: 'Run',
  CrouchIdle: 'Idle',
  CrouchWalk: 'Walk',
  Turn: 'Idle',
  Jump: 'SkateOllie',
  Vault: 'Jump',
  Climb: 'Jump',
  Land: 'Idle',
  SkateCruise: 'SkateGlide',
  SkateCarveLeft: 'SkateGlide',
  SkateCarveRight: 'SkateGlide',
  SkateBrake: 'SkateGlide',
  Brake: 'SkateBrake',
  Ollie: 'SkateOllie',
  Fall: 'Bail',
  SkatePickupBoard: 'Idle',
  SkateDropBoard: 'Idle',
  OpenDoor: 'Idle',
  UnlockDoor: 'OpenDoor',
  Lockpick: 'Idle',
  BarricadeDoor: 'CraftTable',
  HammerBoard: 'BarricadeDoor',
  KnockDoor: 'OpenDoor',
  ForceDoor: 'MeleeHeavy',
  SearchContainer: 'Idle',
  PickupGround: 'Idle',
  PickupTable: 'PickupGround',
  OpenBackpack: 'Idle',
  InventoryCheck: 'OpenBackpack',
  CraftTable: 'Idle',
  RepairTech: 'CraftTable',
  PlaceFurniture: 'CarryBox',
  CarryBox: 'Walk',
  SetTrap: 'CrouchIdle',
  CheckTrap: 'CrouchIdle',
  SitDown: 'Sit',
  StandUp: 'Idle',
  SitIdleTalk: 'Sit',
  Sleep: 'Sit',
  Rest: 'Sleep',
  EatDrink: 'Idle',
  BandageHeal: 'Idle',
  TalkGesture: 'IdleLook',
  ListenNod: 'IdleLook',
  HandOverItem: 'TalkGesture',
  ReadNote: 'Idle',
  CheckLedger: 'ReadNote',
  UseRadio: 'Idle',
  BartendWipe: 'Idle',
  GuardIdle: 'Idle',
  PatrolLookout: 'IdleLook',
  TiedCapturedIdle: 'CrouchIdle',
  MeleeSwing: 'Point',
  MeleeHeavy: 'MeleeSwing',
  BlockGuard: 'Idle',
  DodgeStep: 'Walk',
  HitReact: 'Idle',
  ThrowItem: 'MeleeSwing',
  SurrenderHandsUp: 'Idle',
  HallowStalk: 'Walk',
  HallowLunge: 'MeleeSwing',
});

export const CLIP_FADE = Object.freeze({
  Bail: 0.08, Fall: 0.08, SkateOllie: 0.08, Ollie: 0.08,
  Jump: 0.1, Land: 0.12, HitReact: 0.08, DodgeStep: 0.1,
  MeleeSwing: 0.08, MeleeHeavy: 0.1, HallowLunge: 0.08,
  EmoteWave: 0.2, Point: 0.16, Victory: 0.2,
  Walk: 0.22, Run: 0.18, Sprint: 0.16, Idle: 0.24, IdleLook: 0.3,
  CrouchIdle: 0.22, CrouchWalk: 0.2,
  SkatePush: 0.16, SkateGlide: 0.16, SkateCruise: 0.16,
  SkateCarveLeft: 0.14, SkateCarveRight: 0.14, SkateBrake: 0.12,
  BikePedal: 0.18, CarDrive: 0.22, Sit: 0.24,
});

export function clipFadeFor(name) {
  return CLIP_FADE[name] !== undefined ? CLIP_FADE[name] : 0.18;
}

export function resolveClipName(name, actions) {
  if (!name) return null;
  const table = actions || {};
  if (table[name]) return name;
  const alias = CLIP_ALIAS[name];
  if (alias && table[alias]) return alias;
  const reverse = Object.keys(CLIP_ALIAS).find((k) => CLIP_ALIAS[k] === name && table[k]);
  if (reverse) return reverse;
  const fb = FALLBACK_CLIP[name];
  if (fb && fb !== name) return resolveClipName(fb, table);
  return table.Idle ? 'Idle' : null;
}

export function clipForAction(action, actions) {
  const want = ACTION_CLIP[action] || action;
  return resolveClipName(want, actions);
}

export function locomotionClip(state = {}) {
  const speed = Math.abs(Number(state.speed) || 0);
  const crouch = !!state.crouch;
  const moving = speed > 0.12 || !!state.gas;
  if (crouch) return moving ? 'CrouchWalk' : 'CrouchIdle';
  if (!moving) return (state.idleT || 0) > 3 ? 'IdleLook' : 'Idle';
  if (speed >= 1.85) return 'Sprint';
  if (speed >= 1.45) return 'Run';
  return 'Walk';
}

export function skateClip(state = {}) {
  if (state.bail) return 'Bail';
  if (state.ollie) return 'SkateOllie';
  if (state.air) return 'Fall';
  const v = Math.abs(Number(state.speed) || 0);
  if (state.brake && v > 0.35) return 'SkateBrake';
  if (v < 0.6 && !state.gas) return (state.idleT || 0) > 3 ? 'IdleLook' : 'Idle';
  if (state.steer < 0 && v > 1.2) return 'SkateCarveLeft';
  if (state.steer > 0 && v > 1.2) return 'SkateCarveRight';
  if (state.gas && v < 3) return 'SkatePush';
  if (v >= 6) return 'SkateCruise';
  return 'SkateGlide';
}
