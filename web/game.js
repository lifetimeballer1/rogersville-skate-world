// Rogersville Skate World: the game.
//
// A two-minute skate run through the real Rogersville, Alabama (town.json,
// exported from OpenStreetMap + Census + the elevation grid). Ollie, spin and
// grind the storefront ledges for points; bail and you lose the combo. Free
// skate drops the clock. Compare parks the camera at the numbered photo spots.
//
// The town is drawn from data/world/: buildings by their OSM kind, names and
// levels; businesses by their record (original game names, never brand art).
// The player kit is the Blender kit ported from src/rogersville_world: the same
// numbers, kept in the Blender local frame (+X forward, Y left, Z up) and mapped
// once on the way in.
//
// Camera: third person, behind and above the player, drag to look round.

import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshoptimizer/meshoptimizer_decoder.module.js';
import { PHOTO_SPOTS, EYE_HEIGHT_M } from './photo_spots.js';
import { BUSINESSES } from './businesses.js';
import { createEntrance, ENTRANCE } from './entrance.js';
import { START_1295, HOME_1205_SITE_ID, blueprintGate, dawnYield } from './start_route.js';
import { nearestPickup, takePickup, normalizePickupState, createBlueprintPickupMarkers } from './blueprint_pickups.js';
import { createSurvivalHud } from './survival_hud.js';
import { createDayNight } from './daynight.js';
import { GRADE_BY_NAME, composeGrade, progressForPhase } from './visual_grade.js';
import { VARIANT_IDS, variantSample, rainLookFor } from './atmosphere_variants.js';
import { createAmbientAir } from './ambient_air.js';
import { createAtmosphereMist, mistFogFarCap } from './atmosphere_mist.js';
import { createWeatherTeeth, splashVisual } from './weather_teeth.js';
import { createDreadController } from './dread.js';
import { createComicLook } from './comic_look.js';
import { createNoirToggle } from './noir_toggle.js';
import { createGraphicBlack } from './graphic_black.js';
import { groundTintAt } from './vfx_ground_tint.js';
import { createScavenge, planRouteNodes } from './scavenge.js';
import { createObjectives } from './objectives.js';
import { createGuidedStart } from './guided_start.js';
import {
  createTeach, teachCss, createOptionsPanel, optionsCss, sanitizeOptions, toggleOption,
  applyOptionClasses, haptic, helpAnswer, pickTeach, OPTIONS_KEY,
} from './f12_tutorial.js';
import { phoneUiCss as f13PhoneUiCss, layoutAudit as f13LayoutAudit, reachableTargets as f13ReachableTargets } from './f13_phone_ui.js';
import { DISCOVERIES, F15_FIXED_PLACES, f15IsFound, f15WeaponTaken, f15JournalInfo, markFound, markWeaponTaken, normalizeF15State, unlockForDay, unlocksUpTo, wakingCard, weaponSpawnsOpen, tenDaysJournal, ROUTE_CACHE, LEANING_OAK, F15_WEAPON_SPAWNS } from './f15_pacing.js';
import { SOUND_EVENTS, EVENT_KEYS, eventFor, cueGainDb, playbackSpec, isImportant, PRIORITY_DUCK_MS, createEventGate, hapticFor, mixState as f14MixState } from './f14_sound.js';
import { f16Css, fullResetStorage } from './f16_polish.js';
import {
  normalizeMissions, missionHud, missionForStage, findMission, completeMission,
  addLedger, choiceLedgerText, journalModel,
} from './missions.js';
import { createJournalUi } from './journal_ui.js';
import {
  migrateChoiceLedger, normalizeChoiceLedger, recordChoice, catalogChoice, consequences,
  sideJobCard, sideOfferCard, sideJobPrompt, sideJobTargetSite, sideJobEffects,
  applySideChoice, normalizeSideState, boardModel, combinedFailureSummary, walkCombinedFailureAllChoices,
  chalkboardJobForDay,
} from './f10_choices.js';
import { defaultChoiceLedger } from './f10_choices.js';
import { defaultMidLateState } from './mid_late_arcs.js';
import {
  endingInputs, resolveEnding, endingCardModel, epilogueCardModel, creditsCardModel,
  defaultPostGame, normalizePostGame, beginPostGame, shouldPlayLastCall, markLastCallPlayed, markReturnedToLot,
} from './f11_endings.js';
import { instanceRepeatedMeshes } from './instancing.js';
import { createBaseSystem } from './base.js';
import { createHouseKit } from './base_house.js';
import { createBaseHouseSite, HOME_1205_HOUSE_SPEC, HOUSE_SPEC as BASE_HOUSE_SPEC, HOUSE_RAID_INDEX_BASE, OPENING_IDS, houseRaidPieces, housePathObstacles } from './base_house_site.js';
import { createRoadRouter } from './road_route.js';
import { densifyRoadPts, terrainTriangleHeight, roadStyleFor, ROAD_LAYER_H, createRoadSurfaceSampler } from './road_geometry.js';
import { createBaseBuildController } from './base_build.js';
import { TIER_MAX, tierOf, tierLabel, tierMaxHp, tierLook, damageLook, upgradeCost, totalInvested, refundFor, repairCostFor } from './base_tiers.js';
import { STASH_RES_KEYS, recipeById, stashForSite, setStashForSite, highestStashKey, normalizeStash } from './base_storage.js';
import { createNightRaid, raidWaveSize } from './night_raid.js';
import { nightProfile, isRaidNightRamp, lootSearchAttracts, canSleep, sleepNeedsDrain, SLEEP_BED_RADIUS_M, createNight3Event, eveningPrompt, nightfallLine, NIGHT3_EVENT_LINE, NIGHT3_GONE_LINE } from './night_ramp.js';
import { nightKindFor, nightSpawnPlan, duskWarning, goldenWarning, homesteadCard, HOMESTEAD_FLAG, SHEPHERD_NIGHT_LINE, SHEPHERD_NIGHT_TITLE } from './f7_nights.js';
import { createWeaponSystem, hollowMaxHp, raiderDropFor, hitImpact, moveBodyWithCollision, FIREARM_IDS, findHandR, attachFirearmToHandR, WEAPON_DEFS } from './weapons.js';
import { createGameJuice } from './game_juice.js';
import {
  SKATE_FEEL, ollieChargeForPop, ollieAirSpeed, canStartOllie,
  leftCurb, followGroundZ, easeGrindLift, landingDipOffset,
} from './skate_feel.js';
import { createTownSchedules, adapterScheduleCtx, SCHEDULE_NPCS } from './town_schedules.js';
import { createReputationWanted, mergeWantedIntoStory, adapterCrimeContext, bountyHunterActive } from './reputation_wanted.js';
import {
  createMidLateArcs, adapterFromStoryState as adapterMidLateFromStory, mergeArcIntoStory,
  midLateObjective, midLateTarget, failForwardLead, HOME_SITE as MID_HOME_SITE,
  GLIMPSE_SITE, SAM_GATE, SAM_DOOR_SITE, SAM_YARD_SITE, SAM_TRACKS, SAM_DEFENSE_PLAN, SAM_CLUES,
  SHEPHERD_COUNT, SHEPHERD_APPROACH, SHEPHERD_SEARCH_CARD, SHEPHERD_SEARCH_LINE,
  samOutcome, samPresence, shepherdSearch, midChoiceCard, samJournal,
  SAM_BARN_SITE, SAM_TRUST_KINSHIP, SAM_YARD_JOBS,
  BOUNTY_MARKER, LEDGER_MARKER, TOLL_SEALS, TOLL_CHECKPOINT, PIKE_SITE, BOUNTY_SITE,
  LEDGER_SITE, RELAY_SITE, HIGHWAY_72_WEST, HIGHWAY_72_EAST, RUN_SPEED_MIN, TOLL_COST,
  tollCostFor, lateChoiceCard, canTellNathan, RUTH_DEATH, LEDGER_ENTRIES,
  LATE_DONE_CARD, TOLL_SEAL_CARD, CHECKPOINT_CARD, PIKE_CARD, PIKE_SIGN_CARD,
  COUNCIL_NOTICE_CARD, BOUNTY_CARD, LEDGER_CARD, RESOLVE_CARD,
  tollChoiceLabel,
} from './mid_late_arcs.js';
import { createLandmarks } from './landmarks.js';
import { enhanceRider, enhanceModelLook, setModelLookNight, createContactShadow, disposeRiderLook, setRiderOutline } from './player_look.js';
import { createRiderMotion } from './rider_motion.js';
import { createCharacterSocial } from './character_social.js';
import { createAtmosphere } from './visual_atmosphere.js';
import { createVisualPost } from './visual_post.js';
import { createVisualLighting } from './visual_lighting.js';
import { createVisualDressing } from './visual_dressing.js';
import { createWorldDressing } from './world_dressing.js';
import { createRoadInfrastructure } from './road_infrastructure.js';
import { createOvergrowth } from './overgrowth.js';
import { buildWaterGeometry, normalizeWaterRecords, resolveWaterStyle } from './water_geometry.js';
import { MODEL_IDS, createModelPack } from './model_pack.js';
import { resolveBasePieceTemplate } from './base_piece_models.js';
import { nearestDoorPrompt, poseDoorTemplate, stepDoorAngle, DOOR_OPEN_RAD } from './doors.js';
import { loadBuildingPlacements, createBuildingOverrides } from './building_overrides.js';
import { loadProfile, saveProfile, claimRecordFromProfile } from './survival_save.js';
import { RESOURCE_IDS } from './ids.js';
import { streamRng } from './prng.js';
import { planLootPlaces, createLootDirector, ROUTE_STOPS, DEFAULT_TABLES } from './loot_director.js';
import { placeTell, haulAtRisk, bankedFlash, packUpgradeCost, ammoRow, AMMO_LINE } from './haul_f5.js';
import { baseGroundAt, yardStatus, buildHintStep } from './base_f6.js';
import { createSiegeDirector } from './siege.js';
import { createRiskMap } from './risk_map.js';
import { createRiskMapUi } from './risk_map_ui.js';
import { createGoalStrip, createOnboarding, feedbackFor } from './build_feel.js';
import { createFieldKit } from './field_kit.js';
import { scrapJunk as economyScrapJunk, sellToChits, sellPrice } from './economy.js';
import { slideResponse, createStuckEscape, turnFactor } from './collision_slide.js';
import { createGroundAuthority } from './ground_authority.js';
import { createPlacementConsumer } from './placement_consumer.js';
import { pruneBlenderMap } from './prune_old_assets.js';
import { createZoneScatterConsumer, zoneFor } from './zone_scatter.js';
import { sanitizeCorridor, zoneCounts } from './layout_corridor.js';
import { createLayoutVisualConsumer, LAYOUT_MOBILE_VIEW_RADIUS_M, LAYOUT_MOBILE_INK_RADIUS_M, LAYOUT_MOBILE_GOVERNOR_RADIUS_M, LAYOUT_MOBILE_GOVERNOR_INK_RADIUS_M } from './layout_visual_consumer.js';
import { createInteriorsProximity, INTERIOR_PROP_IDS } from './interiors_proximity.js';
import { createBuildingEntry, canWalkIntoBuildings, collideAlongMove } from './building_entry.js';
import { relocateLootIndoors } from './loot_interiors.js';
import { carGrounding, buildingGrounding, lampGrounding, FLOAT_TOLERANCE_M } from './terrain_grounding.js';
import {
  createDoorBook, doorPromptLabel, bashDoor, tryLockpick, lockpickWindow,
  openUnlockedDoor, DOOR_BARRICADED, DOOR_LOCKED, DOOR_NOISE_RADIUS_M,
} from './building_doors.js';
import { doorAssistDelta, houseCameraZone, houseInteriorCamera } from './house_interior.js';
import { createChaseCameraSolver, footprintPoly, cameraCrossesShell, cameraClearance, cameraInsideAny, playerInsideAny, pushCameraClearOfAabbs, pointInCollider } from './chase_camera.js';
import { cloneSkinnedScene } from './skinned_clone.js';
import { attachStoryRig, playBoundClip, rebindStoryPack, storyClipFor } from './story_actors.js';
import {
  yawToward, easeYaw, shouldFacePlayer, talkOrbLabel, dialogueBlocksPlay, dialogueInputLocked,
  DIALOGUE_INPUT_LOCK_MS,
} from './story_talk.js';
import {
  createCombatState, tickCombat, tryDodge, incomingDamage, dodgeOffset,
  HALLOW_LUNGE_RANGE, HALLOW_TELEGRAPH,
} from './combat_feel.js';
import {
  PHONE_FEEL, ENEMY_KINDS, createDrillFight, aimLock, aimTurn, edgeFlash, downState,
  windupTell, reloadButton, kindCue,
} from './combat_f4.js';
import {
  loadAnimPack, bindAnimPack, peekAnimPack, animPackReport,
} from './anim_pack.js';
import {
  resolveClipName, locomotionClip, skateClip, clipFadeFor as packClipFadeFor,
  ONE_SHOT_CLIPS as PACK_ONE_SHOT, ACTION_CLIP,
} from './anim_manifest.js';
import { NEED_RATES, clockCredit, createHazardTelegraph, hazardSuppressedAtBase, hazardWarningLine, HAZARD_WARN_BUFFER_M } from './hazard_needs.js';
import { createSurfaceSampler } from './sound_layers.js';
import { createGameAudio, loadAudioPrefs } from './game_audio.js?v=audio5';
import { dayLengthFor as dayCycleLengthFor, NIGHT_AT, resolveDeath, sanitizeDeathRespawn, deathRespawnRecord } from './day_cycle.js';
import { createWeatherSystems, createWeatherSceneApplier } from './weather_systems.js';
import { createRainHook } from './rain_hook.js';
import { createEffects, selectNearestFires } from './vfx.js';
import { createComicSprites } from './comic_sprites.js';
import { composeRaidCards } from './raid_light_cards.js';
import { interestBandForScore } from './mend_building.js';
import { PALE_FIELDS_PALETTE, rainWindDrift, rainCapForQuality } from './rain_particles.js';
import { createRainShaft } from './rain_shaft.js';
import { createTouchHud } from './touch_hud.js';
import { createPadTracker, padToInput, createMenuNav, createNavRepeater, padLoadGate } from './gamepad.js';
import {
  normalizeStarterCar, serializeStarterCar, starterCarFootprint,
  canEnterStarterCar, canExitStarterCar, enterStarterCar, exitStarterCar,
  burnFuel, fuelRangeM, isLowFuel, LOW_FUEL, FUEL_CAN_GAIN,
  CAR_PARTS, nearStarterCar, nearestCarPart, takeCarPart, installCarPart,
  carriedCarParts, missingCarParts, carPartGuideLine,
} from './starter_car.js';
import {
  normalizeStorageWiring, serializeStorageWiring, addLoot, leftoverFor,
  reconcileCrates, depositToCrates, withdrawFromCrates, loadTrunk, unloadTrunk,
  pourFuelCan, nextPackUpgrade, applyPackUpgrade, stockCounts, payFromStock,
  raidStealCrates, storageHud, cratesForSite,
} from './storage_wiring.js';
import { encumbrance as packEncumbrance, itemsTotal, crateBankItems } from './storage_system.js';
import { initLoadScreen } from './load_screen.js';
import {
  createChunkStreamer, radiiForDevice, CHUNK_SIZE_M,
} from './chunk_stream.js';
import { applySurface, surfaceTexture } from './surface_textures.js';
import {
  normalizeStoryState, maybeOfferNathanContact, applyNathanChoice,
  storyObjective, RUTH_LETTER, INTRO_LINES, NATHAN_CHOICES, CREST_SVG, ELI_HOLDS_BACK,
  advanceEarlyStory, NPC_DIALOGUES, applyNpcDialogue, applyHunterMeleeHit, HELP_SITE, TOWN_SITE, NATHAN_SITE, DELLA_SITE, GENERATOR_SITE, HOME_SITE, EARLY_LINES, earlyTarget, earlyObjective,
  WATCHER_SITE, WATCHER_CARD, WATCHER_SHOW_SECS, SABOTAGE_NOTE_TITLE, SABOTAGE_NOTE_LINE,
  ARRIVAL_CARD, shouldShowArrival, markArrivalSeen, markLetterRead, helpCardFor, radioReplayFor, weekCounter,
} from './story_state.js';
import { createMapChunkLayer } from './map_chunks.js';
import { batchStaticMeshes, collapseStaticClone } from './static_batch.js';

// One versioned Survival profile. It loads (and migrates old keys once) before
// any subsystem reads state; only survival_save.js writes rsw.survival.v2.
let profileStore = null;
try { profileStore = window.localStorage; } catch (e) { profileStore = null; }
const profileLoadResult = loadProfile({ storage: profileStore });
let survivalProfile = profileLoadResult.profile;
let profileLoadErrors = Array.isArray(profileLoadResult.errors) ? profileLoadResult.errors.slice() : [];
let profileMigrated = !!profileLoadResult.migrated;
// Starter sedan (2026-12-18): one physical car on the 1295 drive, locked
// until its three parts are found in nearby buildings and installed
// (skateboard-first). Pose/fuel/parts persist in profile flags (the
// baseHouse/blueprints pattern); web/starter_car.js owns the pure logic,
// the parts gate, the legacy-save migration and the fuel math.
let starterCar = normalizeStarterCar(
  survivalProfile.flags && survivalProfile.flags.starterCar);
// Game Bible story layer (slices 1+2): Eli + Ruth's letter + Postage Due.
// Flags live in profile.flags.story; old saves default cleanly, and a sedan
// already unlocked in an old save still gets Nathan's radio contact.
import { radioLog, radioLockedLine, edgeHallowTurns, EDGE_HALLOW, EDGE_STAGES, EDGE_SIGN, EDGE_BAIT_NOTE,
  ESCORT_ROAD, patrolPose, patrolSpots, HIDE_SPOT, HUNTER_HITS, e5DeadStep, watcherLeaves, nathanRadioOpen,
  hollowHud, TOWN_FOLK, TOWN_FOLK_HP, repairCost, repairCostLabel, yardBuildNext, homeLitFromPieces, RADIO_VOICE } from './early_scenes.js';
let storyState = maybeOfferNathanContact(
  normalizeStoryState(survivalProfile.flags && survivalProfile.flags.story),
  starterCar.unlocked);
const reputationWanted = createReputationWanted(
  (survivalProfile.flags && survivalProfile.flags.reputation)
    || { wanted: storyState.wanted || 0 });
const midLateArcs = createMidLateArcs(
  survivalProfile.flags && survivalProfile.flags.midLate);
const townSchedules = createTownSchedules();
storyState = mergeWantedIntoStory(storyState, reputationWanted.getState());
storyState = mergeArcIntoStory(storyState, midLateArcs.getState());
// F10: the choice ledger (choice id, label, day, two payoffs). Old saves
// rebuild it from the arc + story fields on first load.
let choiceLedger = migrateChoiceLedger(
  survivalProfile.flags && survivalProfile.flags.choiceLedger, storyState, midLateArcs.getState(), 1);
// F11: post-game flag. Free roam keeps the world state after the ending;
// nothing resets on reload. New game resets story state only.
let postGame = normalizePostGame(survivalProfile.flags && survivalProfile.flags.postGame);
// F15: discoveries found and route weapon spawns taken (world progress).
let f15State = normalizeF15State(survivalProfile.flags && survivalProfile.flags.f15);
function persistStory() {
  if (!survivalProfile.flags) survivalProfile.flags = {};
  storyState = mergeWantedIntoStory(storyState, reputationWanted.getState());
  storyState = mergeArcIntoStory(storyState, midLateArcs.getState());
  survivalProfile.flags.story = { ...storyState };
  survivalProfile.flags.reputation = reputationWanted.getState();
  survivalProfile.flags.midLate = midLateArcs.getState();
  survivalProfile.flags.choiceLedger = normalizeChoiceLedger(choiceLedger);
  survivalProfile.flags.postGame = normalizePostGame(postGame);
  survivalProfile.flags.f15 = normalizeF15State(f15State);
  return saveProfileNow();
}
// Storage wiring (slice 2): backpack = scavenge haul, trunk = starter
// sedan, crates = intact stash pieces. Wallet stays base stock.
let storageState = normalizeStorageWiring(survivalProfile.storage);
let storageLootReady = false; // true once the backpack is mirrored into loot
let starterDriving = false;
let starterCarObj = null;
let starterLowWarned = isLowFuel(starterCar.fuel);
let starterSaveT = 0;
let vehGateBypass = false; // true only while entering the unlocked starter sedan
let carPartMarkers = null; // { group, byId } part props in their buildings
const starterCollider = { pts: starterCarFootprint(starterCar) };
const WILD_CLAIMS = (() => {
  try { return new URLSearchParams(window.location.search).get('wild') === '1'; }
  catch (e) { return false; }
})();

// Boot timestamps for the phone baseline (B0-baseline needs real device stages:
// the shim-owned array is the primary store; performance.mark is the enhancement).
// dump() derives the endpoints on demand so a healthy boot pays for nothing.
const __bootTimes = (() => {
  const t0 = performance.now(), wall0 = Date.now(), marks = [];
  const at = name => { const m = marks.find(e => e[0] === name); return m ? Math.round(m[1]) : null; };
  function mark(name) {
    if (!marks.some(e => e[0] === name)) marks.push([name, performance.now() - t0]);
    try { performance.mark(name); } catch (e) {}
  }
  const bt = {
    t0, wall0, marks,
    dump: () => ({
      schema: 1, wall0,
      marks: marks.map(m => [m[0], Math.round(m[1])]),
      T_title: at('rsw:title'), T_peds: at('rsw:peds-done'), T_world: at('rsw:glb-instanced'),
    }),
  };
  window.__rswBoot = bt;
  window.__rswMark = mark;
  mark('rsw:shim');
  return bt;
})();
if (window.__rsw) window.__rsw.bootTimes = __bootTimes;
// Load screen A+C: needle driven by real boot stages (see load_screen.js).
const loadScreen = initLoadScreen();
window.__rswLoadScreen = loadScreen;
// Count real per-model completion for a gate set (load() dedupes with
// ensure(), parse cap still applies, missing models resolve null = done).
function countGateModels(stage, ids, onPart) {
  const unique = [...new Set((ids || []).filter(Boolean))];
  if (!unique.length) { if (onPart) onPart(1, 1); else loadScreen.complete(stage); return; }
  let done = 0;
  for (const id of unique) {
    modelPack.load(id).then(() => {
      done += 1;
      if (onPart) onPart(done, unique.length);
      else loadScreen.tick(stage, done, unique.length);
    });
  }
}
// Layout stage = layout templates + building overrides, combined honestly.
const layoutParts = { layout: [0, 1], overrides: [0, 1] };
function paintLayoutStage() {
  const [ld, lt] = layoutParts.layout, [od, ot] = layoutParts.overrides;
  loadScreen.set('layout', (ld + od) / Math.max(1, lt + ot));
}

const hudVeh = document.getElementById('hud-veh');
const hudSpeed = document.getElementById('hud-speed');
const hudScore = document.getElementById('hud-score');
const hudTime = document.getElementById('hud-time');
const hudCombo = document.getElementById('hud-combo');
const toastEl = document.getElementById('toast');
const pauseBtn = document.getElementById('pause-btn');
const titleScreen = document.getElementById('title');
// Start menu shares the load screen's exact noir art (clone the picture so
// the data URIs ship once): load -> menu is a crossfade on the same scene,
// and the opaque menu never shows the world loading behind it.
try {
  const lsBg = document.querySelector('#load-screen .ls-bg');
  if (lsBg && titleScreen) {
    const bg = lsBg.cloneNode(true);
    bg.className = 'title-bg';
    const img = bg.querySelector('img');
    if (img) { img.classList.add('in'); img.removeAttribute('fetchpriority'); }
    titleScreen.prepend(bg);
  }
} catch (e) { /* menu keeps its opaque black ground */ }
const pauseScreen = document.getElementById('pause');
const overScreen = document.getElementById('over');
const overTitle = document.getElementById('over-title');
const overLine = document.getElementById('over-line');
const overScore = document.getElementById('over-score');
const overBest = document.getElementById('over-best');
const overSpots = document.getElementById('over-spots');
const titleBest = document.getElementById('title-best');
const spotHint = document.getElementById('spot-hint');
const spotArrow = document.getElementById('spot-arrow');
const spotDist = document.getElementById('spot-dist');
const hint = document.getElementById('hint');
const canvas = document.getElementById('c');

// Per-run trick log on the results panel (JS-built, like the minimap): discrete
// awards land in state.trickLog, continuous trick scoring (manuals/grinds)
// aggregates into state.trickBuckets. Skipped entirely in survival runs.
const trickLogEl = document.createElement('div');
trickLogEl.id = 'trick-log';
trickLogEl.style.cssText = 'display:none;margin:8px 0 4px;padding:8px 10px;' +
  'border:1px solid rgba(255,255,255,.14);border-radius:10px;background:rgba(255,255,255,.05);' +
  'max-height:150px;overflow-y:auto;font-size:12.5px;line-height:1.55;text-align:left;';
{
  const panel = overScreen.querySelector('.panel');
  const again = document.getElementById('again-btn');
  if (panel && again) panel.insertBefore(trickLogEl, again);
}
function renderTrickLog() {
  if (state.survival) { trickLogEl.style.display = 'none'; trickLogEl.textContent = ''; return; }
  const agg = new Map();
  const add = (label, pts, count) => {
    const a = agg.get(label) || { label, pts: 0, count: 0 };
    a.pts += pts; a.count += count; agg.set(label, a);
  };
  for (const e of state.trickLog || []) add(e.label, e.pts, 1);
  for (const [label, b] of Object.entries(state.trickBuckets || {})) add(label, b.pts, b.count);
  const rows = [...agg.values()].sort((a, b) => b.pts - a.pts);
  // Photo Tour progress line: the award row covers completion; an unfinished
  // tour still reports n/10 here (timed expiry banks lifetime stamps only).
  const photoDone = [...agg.keys()].some(l => l.includes('Photo Tour'));
  const photoLine = (!photoDone && photoRunVisited.size > 0)
    ? 'Photo Tour ' + photoRunVisited.size + '/10' : '';
  if (!rows.length && !photoLine) { trickLogEl.style.display = 'none'; trickLogEl.textContent = ''; return; }
  trickLogEl.style.display = '';
  trickLogEl.innerHTML = '<div style="font-weight:800;margin-bottom:2px">Tricks</div>' + rows.map(r =>
    '<div style="display:flex;justify-content:space-between;gap:8px"><span>' +
    r.label.replace(/</g, '') + ' ×' + r.count + '</span><strong>' +
    Math.round(r.pts).toLocaleString() + '</strong></div>').join('')
    + (photoLine ? '<div style="display:flex;justify-content:space-between;gap:8px"><span>'
      + photoLine + '</span><strong></strong></div>' : '');
}

// ------------------------------------------------------------ game state ----
// loading -> title -> play <-> paused -> over. A run is two minutes; free skate
// has no clock. Points come from air tricks and grinds; a bail drops the combo.
const RUN_SECONDS = 120;
const RUN_TARGET = 2500;
// Survival is an untimed sandbox: a day/night cycle that GROWS with the
// game (slice 5, web/day_cycle.js owns the table + travel math: 360 s
// Day 1 up to 600 s Day 5+, never shrinking — the old 120 s Day 5+ cycle
// was shorter than the one-way drive to the Strip). Progress fractions are
// unchanged (dusk 0.75, night/swarm/raid 0.8, dawn 1.0), so every system
// keyed off day01 keeps its semantics; only the seconds behind them grow.
// The timed skate run keeps RUN_SECONDS.
const dayLengthFor = dayCycleLengthFor;
const SWARM_NIGHT_AT = NIGHT_AT;
const state = {
  mode: 'loading', timed: true, time: RUN_SECONDS, score: 0, combo: 0,
  comboTimer: 0, spots: new Set(), best: 0, messageTimer: 0, frames: 0,
  survival: false,
  health: 100, stamina: 100, hunger: 80, thirst: 80,
  fuel: 60, needWarned: false,
  trickLog: [], trickBuckets: {},
};
let ollieWas = false;
let gasWas = false;
let brakeWas = false; // rising-edge check for the in-air shove-it press
let revEngaged = false; // reverse gear latched (brake held near standstill; see update)
let camDipT = 0; // seconds of landing-dip left (set by landTrick)
let rideGroundWas = NaN; // previous ground sample, for curb-drop coyote
let fpsEma = 0; // smoothed frame rate, shown in the HUD speed line
let fpsTimeEma = 0; // EMA of frame time (s); fpsEma = 1/this
let overSurvival = false; // the over screen is a survival result (again restart uses it)

const BEST_ERA = 'e3';
function bestKey(bucket) { return 'rsw.best.' + bucket + '.' + BEST_ERA; }
function loadBestBucket(bucket) {
  try {
    const raw = localStorage.getItem(bestKey(bucket));
    if (raw !== null) {
      const n = parseInt(raw, 10);
      return Number.isFinite(n) && n > 0 ? n : 0;
    }
    const legacy = parseInt(localStorage.getItem('rsw.best') || '0', 10);
    const seed = Number.isFinite(legacy) && legacy > 0 ? legacy : 0;
    if (seed > 0) { try { localStorage.setItem(bestKey(bucket), String(seed)); } catch (e) {} }
    return seed;
  } catch (e) {
    return 0;
  }
}
function loadBest() { return loadBestBucket('timed'); }
function bestBucket() { return state.timed ? 'timed' : 'free'; }
function paintBest() {
  if (!titleBest) return;
  titleBest.textContent = '2:00 ' + loadBestBucket('timed').toLocaleString()
    + ' · Free ' + loadBestBucket('free').toLocaleString();
}
function saveBest() {
  try {
    localStorage.setItem(bestKey(bestBucket()), String(Math.round(state.best)));
  } catch (e) {
    // private mode: the best score simply does not persist
  }
}

function rememberBest() {
  if (state.survival) return; // survival tracks the haul, not the trick score
  const score = Math.round(state.score);
  if (score > state.best) {
    state.best = score;
    saveBest();
  }
}

const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
const lerp = (a, b, t) => a + (b - a) * t;

// Terrain height: the same bilinear DEM sampler the Blender world grades with
// (terrain_math.ElevationSampler reads these keys), carried in town.json by the exporter.
let groundHeight = () => 0;
let drapeOrigin = null;
let paintHeightFn = null; // road drape: max(DEM, drawn terrain), see road_geometry.js
let proceduralTerrainHeight = null; // drawn-terrain triangle height sampler
let roadSurface = null; // road surface sampler (feet/wheels = drawn asphalt)
// The DEM sampler once town.json loads, and the baked Blender-terrain grid
// (web/ground.bin, tools/bake_blender_ground.py). Once the Blender map is in,
// the painted road and the wheels/loot all use the terrain mesh itself (the
// exact triangle surface the shader paints), with the grid/DEM only as fallback.
let demHeight = () => 0;
let groundGrid = null; // {minx, miny, step, cols, rows, data: Int16Array}
let terrainHeightSampler = null; // exact triangle sampler of the visible terrain mesh
// Slice 1: one authority owns the cascade and reseats seated-once objects
// (parked cars, signs, base pieces, loot, player) on every upgrade, so
// nothing keeps a stale DEM/grid height after a better source arrives.
const groundAuthority = createGroundAuthority();
groundAuthority.register((height) => {
  try { player.z = height(player.x, player.y); } catch (e) { /* player not placed yet */ }
  try { if (survival && survival.loot && survival.loot.refreshGround) survival.loot.refreshGround(); } catch (e) { /* best-effort */ }
  try { if (base && base.refreshModels) base.refreshModels(); } catch (e) { /* base not ready */ }
});

// F6 P1: phone boot skips the baked ground grid, so sampleGroundGrid returned
// NaN and every base placement answered no-ground. Use the grid when it is
// there, else the drawn ground the player already stands on, and kick the
// grid load once for later checks.
let groundGridKick = false;
function baseGroundSample(x, y) {
  const h = baseGroundAt({ grid: sampleGroundGrid, fallback: worldGroundHeight }, x, y);
  if (!groundGridKick && !Number.isFinite(sampleGroundGrid(x, y)) && Number.isFinite(h)) {
    groundGridKick = true;
    try { loadGroundGrid(); } catch (e) { /* the grid is optional */ }
  }
  return h;
}

function sampleGroundGrid(x, y) {
  if (!groundGrid) return NaN;
  const g = groundGrid;
  const fx = (x - g.minx) / g.step - 0.5;
  const fy = (y - g.miny) / g.step - 0.5;
  const c0 = Math.floor(fx), r0 = Math.floor(fy);
  if (c0 < 0 || r0 < 0 || c0 + 1 >= g.cols || r0 + 1 >= g.rows) return NaN;
  const tx = fx - c0, ty = fy - r0;
  const i = r0 * g.cols + c0;
  const v00 = g.data[i], v10 = g.data[i + 1];
  const v01 = g.data[i + g.cols], v11 = g.data[i + g.cols + 1];
  if (v00 === -32768 || v10 === -32768 || v01 === -32768 || v11 === -32768) return NaN;
  return ((v00 * (1 - tx) + v10 * tx) * (1 - ty)
        + (v01 * (1 - tx) + v11 * tx) * ty) / 100;
}

// One height authority for the whole game: the visible terrain mesh when it is
// loaded, then the baked grid, then the DEM. Wheels, loot and painted roads all
// call this, so there is no second road height.
function worldGroundHeight(x, y) {
  return groundAuthority.height(x, y);
}

// Procedural-town ground authority (phone final world): drawn terrain
// off-road, drawn road surface on-road. DEM is NOT used — it diverges
// from the coarse drawn triangles by metres, which floated the road
// ribbon over the fields and sank the player under the asphalt.
function surfaceGroundHeight(x, y) {
  if (roadSurface) {
    const h = roadSurface.sample(x, y);
    if (h !== null) return h;
  }
  return proceduralTerrainHeight ? proceduralTerrainHeight(x, y) : demHeight(x, y);
}

function sampleElevation(grid, x, y) {
  const step = grid.step_m;
  let fx = (x - grid.grid_min_m) / step;
  let fy = (y - grid.grid_min_m) / step;
  fx = Math.max(0, Math.min(grid.cols - 1.000001, fx));
  fy = Math.max(0, Math.min(grid.rows - 1.000001, fy));
  const ix = Math.floor(fx);
  const iy = Math.floor(fy);
  const tx = fx - ix;
  const ty = fy - iy;
  const row0 = grid.heights_m[iy];
  const row1 = grid.heights_m[iy + 1];
  const h00 = row0[ix], h10 = row0[ix + 1];
  const h01 = row1[ix], h11 = row1[ix + 1];
  return (h00 * (1 - tx) + h10 * tx) * (1 - ty) + (h01 * (1 - tx) + h11 * tx) * ty;
}

// ---------------------------------------------------------------- vehicles --

// maxV m/s, accel/brake m/s^2, turn rad/s, cam chase distance in metres, fov degrees.
const VEH = {
  // On foot is a real mode, not a ride: no vehicle, no gravity roll, no tricks.
  // accel/drag meet at ~2.1 m/s (a brisk walk); turn works even at a standstill.
  walk:   { name: 'On foot',    maxV: 2.1, accel: 7.4, brake: 12.0, drag: 3.52, turn: 3.6,
            len: 0.5, w: 0.5, cam: 6.4, fov: 72, look: 1.18, shoulder: 0.55 },
  skate:  { name: 'Skateboard', maxV: 8,  accel: 7.0, brake: 7.0,  drag: 0.40, turn: 2.7,
            len: 0.88, w: 0.26, cam: 7.2, fov: 70, look: 1.12, shoulder: 0.55 },
  bike:   { name: 'Bicycle',    maxV: 11, accel: 4.2, brake: 8.0,  drag: 0.35, turn: 1.9,
            len: 1.72, w: 0.70, cam: 8.0, fov: 66, look: 1.05, shoulder: 0.45 },
  car:    { name: 'Sedan',      maxV: 22, accel: 5.2, brake: 13.0, drag: 0.16, turn: 1.5,
            len: 4.90, w: 1.85, cam: 11.6, fov: 60, look: 1.0, shoulder: 0.35 },
  pickup: { name: 'Pickup',     maxV: 21, accel: 4.8, brake: 12.0, drag: 0.17, turn: 1.38,
            len: 5.90, w: 2.02, cam: 12.6, fov: 60, look: 1.0, shoulder: 0.35 },
  suv:    { name: 'SUV',        maxV: 20, accel: 4.6, brake: 12.0, drag: 0.18, turn: 1.42,
            len: 5.20, w: 2.05, cam: 12.0, camH: 0.82, fov: 60, look: 1.0, shoulder: 0.35 },
  // Variants copy their base type's params verbatim (same GLB rig nodes).
  police: { name: 'Police',     maxV: 22, accel: 5.2, brake: 13.0, drag: 0.16, turn: 1.5,
            len: 4.90, w: 1.85, cam: 11.6, fov: 60, look: 1.0, shoulder: 0.35 },
  taxi:   { name: 'Taxi',       maxV: 22, accel: 5.2, brake: 13.0, drag: 0.16, turn: 1.5,
            len: 4.90, w: 1.85, cam: 11.6, fov: 60, look: 1.0, shoulder: 0.35 },
  farm:   { name: 'Farm Pickup', maxV: 21, accel: 4.8, brake: 12.0, drag: 0.17, turn: 1.38,
            len: 5.90, w: 2.02, cam: 12.6, fov: 60, look: 1.0, shoulder: 0.35 },
  trail:  { name: 'Trail SUV',  maxV: 20, accel: 4.6, brake: 12.0, drag: 0.18, turn: 1.42,
            len: 5.20, w: 2.05, cam: 12.0, camH: 0.82, fov: 60, look: 1.0, shoulder: 0.35 },
  // New types: copy nearest base, adjusted only where GLB dims force it.
  longboard: { name: 'Longboard', maxV: 8,  accel: 7.0, brake: 7.0,  drag: 0.40, turn: 2.7,
               len: 1.00, w: 0.27, cam: 7.2, fov: 70, look: 1.12, shoulder: 0.55 },
  ebike:     { name: 'E-Bike',    maxV: 12, accel: 4.9, brake: 8.0,  drag: 0.35, turn: 1.9,
               len: 1.72, w: 0.70, cam: 8.0, fov: 66, look: 1.05, shoulder: 0.45 },
  atv:       { name: 'ATV',       maxV: 18, accel: 3.6, brake: 12.0, drag: 0.18, turn: 1.42,
               len: 2.10, w: 1.15, cam: 10.2, camH: 0.85, fov: 60, look: 1.0, shoulder: 0.35 },
};

// Every selectable type maps to a rig category: player.type stays the category
// (all trick/ollie/camera logic keys off it), player.vehType is the selected
// file type (GLB template, VEH params, rigs key).
const VEH_CAT = {
  police: 'car', taxi: 'car', farm: 'pickup', trail: 'suv',
  longboard: 'skate', ebike: 'bike', atv: 'car',
};
function rigCat(t) { return VEH_CAT[t] || t; }

// Road width in metres by OSM highway class, as in the Blender road cross-sections.
const ROAD_W = {
  motorway: 14, trunk: 12, primary: 11, secondary: 9, tertiary: 7.5, residential: 6.5,
  living_street: 5, service: 4, unclassified: 6, track: 3.5, path: 2.5, footway: 2,
};

// Sun-bleached palette, taken from the trim atlas the Blender build paints with
// (src/rogersville_world/trim_atlas.py): pale asphalt, brick, siding, shingle.
const MAT = {
  body: '#8d979e', glass: '#283a48', tire: '#161a1c', dark: '#23272a', chrome: '#c7ccd1',
  deck: '#c2452a', grip: '#26262a', hub: '#7d858b', truck: '#8d9499',
  frame: '#1f6f73', seat: '#3a2f28',
  hoodie: '#2f5d8a', jeans: '#3b4a5a', skin: '#c99a72', shoe: '#e8e4da', cap: '#c4473a',
  asphalt: '#707276', asphaltWide: '#6a6c70', dash: '#c9aa56', dashFaded: '#b6a368',
  sidewalk: '#b6b4ae', kerb: '#a09e98',
  water: '#3f6d84', roof: '#444244', roofMetal: '#707c84',
};
// Brick red, brick tan, white siding, grey siding, concrete wall, wood deck.
const WALLS = ['#984436', '#c2a884', '#e4e2dc', '#949ca4', '#a8a6a0', '#8e6642'];
const WINDOW_GLASS = '#40607c';
const WINDOW_FRAME = '#f2f2f0';

// ------------------------------------------------------ renderer and scene --

// iPhone 14 and newer stay smooth for the first minute, then the GPU clocks
// down and the same settings hitch. ProMotion models also run the page at
// 120 Hz, which doubles fill rate until the phone thermally throttles.
// Sustained profile: no MSAA, no shadow-map pass, 1.25x resolution, 60 fps
// cap that can drop to 30 instead of climbing back into the hot settings.
const COARSE_POINTER = window.matchMedia('(pointer: coarse)').matches;
const IOS_DEVICE = /iPhone|iPad|iPod/i.test(navigator.userAgent || '')
  || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
const PHONE_SUSTAINED = IOS_DEVICE || (COARSE_POINTER && (window.devicePixelRatio || 1) >= 2.5);
const PHONE_PIXEL_CAP = PHONE_SUSTAINED ? 1.25 : (COARSE_POINTER ? 1.5 : 2);

const renderer = new THREE.WebGLRenderer({
  canvas,
  antialias: !PHONE_SUSTAINED,
  alpha: false,
  stencil: false,
  powerPreference: PHONE_SUSTAINED ? 'default' : 'high-performance',
});
let contextLostAt = 0;
canvas.addEventListener('webglcontextlost', e => {
  e.preventDefault(); // allow the browser to restore instead of a dead canvas
  contextLostAt = performance.now();
  if (window.__rsw) window.__rsw.contextLost = true;
  const el = document.getElementById('toast');
  if (el) { el.textContent = 'Graphics reset — recovering…'; el.style.opacity = '1'; }
  // iOS may never auto-restore: ask explicitly, then one guarded reload.
  setTimeout(() => {
    try {
      const ext = renderer.getContext().getExtension('WEBGL_lose_context');
      if (ext && renderer.getContext().isContextLost()) ext.restoreContext();
    } catch (err) { /* reload guard below */ }
  }, 800);
  setTimeout(() => {
    if (!renderer.getContext().isContextLost()) return;
    try {
      if (sessionStorage.getItem('rsw.ctxReload') === '1') return;
      sessionStorage.setItem('rsw.ctxReload', '1');
    } catch (err) { return; }
    window.location.reload();
  }, 4000);
});
canvas.addEventListener('webglcontextrestored', () => {
  if (window.__rsw) { window.__rsw.contextLost = false; window.__rsw.contextRestoredMs = Math.round(performance.now() - contextLostAt); }
  const el = document.getElementById('toast');
  if (el) el.style.opacity = '0';
});
// Phones start inside the sustained budget. Framebuffer memory scales with
// the square of pixel ratio; iPhone 14+ at 1.5x plus MSAA is what falls
// over after the phone warms up. The governor can still step 1.25 -> 1.
renderer.setPixelRatio(Math.min(PHONE_PIXEL_CAP, window.devicePixelRatio || 1));
renderer.shadowMap.enabled = !PHONE_SUSTAINED;
renderer.shadowMap.type = THREE.PCFShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 0.95;

const scene = new THREE.Scene();
scene.fog = new THREE.Fog(0xcfd6d2, PHONE_SUSTAINED ? 110 : 260, PHONE_SUSTAINED ? 520 : 1500);
// Slice 3: clear colour and sky horizon share the live fog colour object, so
// far terrain, the horizon band and any clear area use one colour.
scene.background = scene.fog.color;

// Far plane just past the fog (max preset fogFar 760): at 6000 the whole
// 5.3M-tri town stayed in the frustum down the US-72 sightline and the
// phone tab crashed skating the highway. Sky dome sits inside this.
const CAMERA_FAR = 950;
const camera = new THREE.PerspectiveCamera(VEH.skate.fov, 1, 0.1, CAMERA_FAR);
// Perf probe for headless audits: renderer.info gives submitted tris/calls.
window.__rsw = { renderer, scene, camera, phoneSustained: PHONE_SUSTAINED };
const chunkRadii = radiiForDevice(COARSE_POINTER);
if (PHONE_SUSTAINED) {
  // Start where the old governor eventually landed, so riding into town
  // does not pile on another ring of buildings after the session is warm.
  chunkRadii.load = 200;
  chunkRadii.unload = 250;
  chunkRadii.high = 64;
  chunkRadii.mid = 120;
  chunkRadii.low = 200;
}
const chunkStream = createChunkStreamer({
  cellSize: CHUNK_SIZE_M,
  loadRadiusM: chunkRadii.load,
  unloadRadiusM: chunkRadii.unload,
  lodHighM: chunkRadii.high,
  lodMidM: chunkRadii.mid,
  lodLowM: chunkRadii.low,
  frameBudget: PHONE_SUSTAINED ? 2 : (COARSE_POINTER ? 3 : 6),
});
window.__rsw.chunkStream = chunkStream;
let mapChunkLayer = null;

// New models from the repo's models/ folder. Every slot falls back to its old
// asset when the new GLB is absent or fails to load. The world items (loot,
// base pieces, entrance props, the Hollow) preload in parallel with town.json.
// Phone boot diet (2026-12-18 "crashing loading in"): the town gate used to
// wait on EVERY item/override/layout GLB parsed in parallel (~88 models,
// 33 MB, 39 MP of textures) plus ground.bin and the 41 MB Blender map
// starting together — peak heap before first frame jetsammed the tab.
// Phones now gate first frame on near-spawn essentials only, cap GLB parse
// concurrency at 3, and trickle the rest in idle time after the title is
// up. Desktop loads exactly as before.
const PHONE_BOOT = COARSE_POINTER;
// S8: phones boot at Q1 (single composite post) only after the frame-time
// check passes on the iPhone test device. That check has not run, so phones
// stay on Q0 (true off path) until it does. Flip to true only with numbers.
const PHONE_POST_BOOT = false;
const BOOT_SPAWN = [26, -630]; // 1295 Turner Lindsey
const bootNear = (anchor, radiusM) => Array.isArray(anchor)
  && Math.hypot(anchor[0] - BOOT_SPAWN[0], anchor[1] - BOOT_SPAWN[1]) <= radiusM;
const anchorNear = (anchor, x, y, radiusM) => Array.isArray(anchor)
  && Math.hypot(anchor[0] - x, anchor[1] - y) <= radiusM;
const bootTrickleQueue = [];
let bootTrickleStarted = false;
const SHADER_WARM_BUDGET_MS = PHONE_SUSTAINED ? 2 : 8;
const shaderWarmQueue = [];
const shaderWarmSeen = new Set();
function enqueueShaderWarm(root) {
  if (!root || typeof root.traverse !== 'function') return;
  root.traverse((obj) => {
    if (!obj || !obj.isMesh || shaderWarmSeen.has(obj.uuid)) return;
    shaderWarmSeen.add(obj.uuid);
    shaderWarmQueue.push(obj);
  });
}
function tickShaderWarm() {
  if (!shaderWarmQueue.length || !renderer || !camera) return 0;
  const t0 = performance.now();
  let n = 0;
  while (shaderWarmQueue.length && (performance.now() - t0) < SHADER_WARM_BUDGET_MS) {
    const mesh = shaderWarmQueue.shift();
    if (!mesh) continue;
    try { renderer.compile(mesh, camera); } catch (e) { /* optional warm */ }
    n++;
  }
  if (window.__rsw) {
    window.__rsw.shaderWarmLeft = shaderWarmQueue.length;
    window.__rsw.shaderPrograms = renderer.info && renderer.info.programs
      ? renderer.info.programs.length : null;
  }
  return n;
}
function yieldTrickleFrame() {
  return new Promise((resolve) => {
    if (typeof requestAnimationFrame === 'function') requestAnimationFrame(() => resolve());
    else setTimeout(resolve, 16);
  });
}
function queueBootTrickle(label, fn) {
  if (!PHONE_BOOT) return;
  bootTrickleQueue.push({ label, fn });
}
function startBootTrickle() {
  if (!PHONE_BOOT || bootTrickleStarted) return;
  bootTrickleStarted = true;
  const step = () => {
    const job = bootTrickleQueue.shift();
    if (!job) {
      enqueueShaderWarm(scene);
      return;
    }
    Promise.resolve()
      .then(job.fn)
      .then(() => { try { enqueueShaderWarm(scene); } catch (e) {} })
      .catch(err => { window.__rsw.bootTrickleError = job.label + ': ' + ((err && err.message) || err); })
      .finally(() => {
        // One trickle job per idle slice, then a frame yield so shader
        // compiles stay inside the 8 ms warm budget instead of jumping
        // 46 → 72 programs on a single spawn frame.
        const resume = () => { tickShaderWarm(); step(); };
        if (window.requestIdleCallback) requestIdleCallback(resume, { timeout: 2000 });
        else setTimeout(resume, 250);
      });
  };
  // Let the title render and settle before the first deferred parse.
  setTimeout(step, 1200);
}
const modelPack = createModelPack({ GLTFLoader, ...(PHONE_BOOT ? { maxConcurrent: 3 } : {}) });
const modelSources = {};
window.__rsw.modelPack = modelPack;
window.__rsw.modelSources = modelSources;
function recordModelGroupSources(prefix, map) {
  if (!map) return;
  for (const [slot, id] of Object.entries(map)) {
    modelSources[prefix + '.' + slot] = modelPack.peek(id) ? 'new:' + id : 'old';
  }
}
// Gate essentials: what spawn/1205/base building can show immediately.
// Hollow, raiders, weapons, tools and night props are first needed hours
// in (night/raid/pickup), so on phones they trickle after the title.
const bootItemModelIds = [
  MODEL_IDS.baseHouse,
  ...Object.values(MODEL_IDS.loot),
  ...Object.values(MODEL_IDS.base),
  ...Object.values(MODEL_IDS.entrance),
];
const deferredItemModelIds = [
  MODEL_IDS.hollow,
  ...Object.values(MODEL_IDS.raiders),
  ...Object.values(MODEL_IDS.weapons),
  ...Object.values(MODEL_IDS.tools),
  ...Object.values(MODEL_IDS.nightProps),
  // Firearms stay off this list: weapons.js lazy-loads them on first pickup.
];
const itemModelIds = PHONE_BOOT ? bootItemModelIds
  : [...bootItemModelIds, ...deferredItemModelIds];
const variantModelIds = [
  [MODEL_IDS.base.barricade, 2],
  [MODEL_IDS.base.barricade, 3],
  [MODEL_IDS.base.door, 2],
  [MODEL_IDS.base.door, 3],
];
countGateModels('items', itemModelIds);
const itemModelsReady = modelPack.ensure(itemModelIds)
  .then(() => {
    if (PHONE_BOOT) {
      // Deferred items + tier variants + drop-in probes trickle in after
      // the title; the gate above only waited on spawn essentials.
      queueBootTrickle('deferred-items', async () => {
        for (const id of deferredItemModelIds) {
          await modelPack.ensure([id]);
          await yieldTrickleFrame();
        }
        for (const [id, tier] of variantModelIds) {
          await modelPack.loadTier(id, tier);
          await yieldTrickleFrame();
        }
      });
      return [];
    }
    // Drop-in path: a base-piece folder can land before models/manifest.json
    // is refreshed. Probe the canonical URL once for any base id the manifest
    // does not list yet; misses are quiet and do not appear in report.failed.
    const listed = modelPack.report().listed;
    if (!listed) return [];
    const listedSet = new Set(listed);
    const probes = [...new Set(Object.values(MODEL_IDS.base))]
      .filter(id => !listedSet.has(id))
      .map(async (id) => {
        const gltf = await modelPack.loadDirect(id);
        if (gltf && (id === MODEL_IDS.base.barricade || id === MODEL_IDS.base.door)) {
          await modelPack.loadTierDirect(id, 2);
          await modelPack.loadTierDirect(id, 3);
        }
        return gltf;
      });
    return Promise.all(probes);
  })
  .then(() => PHONE_BOOT ? [] : Promise.all(variantModelIds.map(([id, tier]) => {
    const listed = modelPack.report().listed;
    if (listed && !listed.includes(id)) return null; // direct probe handled it
    return modelPack.loadTier(id, tier);
  })));

// Building overrides: data/game/building_overrides.json + models/<id>/<id>.glb.
// Only loaded models become active; a missing or broken file keeps the old
// building in both the procedural fallback and the merged Blender map.
const buildingOverrides = createBuildingOverrides({
  modelPack, scene, groundHeight: (x, y) => groundHeight(x, y),
});
window.__rsw.buildingOverrides = buildingOverrides;
const OVERRIDE_PRELOAD_RADIUS_M = 700;
const OVERRIDE_LOAD_RADIUS_M = 800;
const OVERRIDE_MOBILE_LOAD_RADIUS_M = 320;
let overridePlacementList = [];
const overrideRequested = new Set();
let overrideLoading = false;
let overrideNearCheck = null;
const buildingOverridesReady = loadBuildingPlacements()
  .then(({ placements, error }) => {
    if (error) {
      modelPack.warn('building-overrides', `could not load placements: ${error}`);
      buildingOverrides.setPlacements([]);
      return { active: [], inactive: [], error };
    }
    overridePlacementList = placements;
    // Preload only the override models the spawn can see. The rest load on
    // approach (updateBuildingOverridesNear), so the preloaded texture count
    // stays well under the 24 MP phone budget as new buildings are added.
    const gateIds = [...new Set(placements
      .filter(p => bootNear(p.anchor, OVERRIDE_PRELOAD_RADIUS_M))
      .map(p => p.id))];
    for (const id of gateIds) overrideRequested.add(id);
    window.__rsw.buildingOverridesPreload = {
      preloadRadiusM: OVERRIDE_PRELOAD_RADIUS_M,
      loadRadiusM: PHONE_BOOT ? OVERRIDE_MOBILE_LOAD_RADIUS_M : OVERRIDE_LOAD_RADIUS_M,
      ids: gateIds,
    };
    countGateModels('layout', gateIds, (d, t) => { layoutParts.overrides = [d, t]; paintLayoutStage(); });
    return modelPack.ensure(gateIds).then(() => {
      layoutParts.overrides = [gateIds.length || 1, gateIds.length || 1]; paintLayoutStage();
      const res = buildingOverrides.setPlacements(placements);
      for (const id of buildingOverrides.allIds()) {
        modelSources['building.' + id] = buildingOverrides.isActive(id) ? 'new:' + id : 'old';
      }
      window.__rsw.buildingOverridesSet = res;
      return res;
    });
  })
  .catch(err => {
    const text = String((err && err.message) || err);
    modelPack.warn('building-overrides', text);
    buildingOverrides.setPlacements([]);
    return { active: [], inactive: [], error: text };
  });

// Proximity stream for building overrides: load the models near the player
// as they approach, activate them, add colliders and cut the old map mass.
// Missing or broken GLBs stay fail-soft (old building stays; no hole).
function updateBuildingOverridesNear(x, y) {
  if (overrideLoading || !overridePlacementList.length) return;
  if (!Number.isFinite(x) || !Number.isFinite(y)) return;
  if (overrideNearCheck && Math.hypot(x - overrideNearCheck[0], y - overrideNearCheck[1]) < 20) return;
  overrideNearCheck = [x, y];
  const radius = PHONE_BOOT ? OVERRIDE_MOBILE_LOAD_RADIUS_M : OVERRIDE_LOAD_RADIUS_M;
  const ids = [];
  for (const p of overridePlacementList) {
    if (overrideRequested.has(p.id)) continue;
    if (!anchorNear(p.anchor, x, y, radius)) continue;
    overrideRequested.add(p.id);
    ids.push(p.id);
  }
  if (!ids.length) return;
  overrideLoading = true;
  modelPack.ensure(ids).then(() => {
    buildingOverrides.setPlacements(overridePlacementList);
    for (const id of buildingOverrides.allIds()) {
      modelSources['building.' + id] = buildingOverrides.isActive(id) ? 'new:' + id : 'old';
    }
    window.__rsw.buildingOverridesSet = {
      active: buildingOverrides.activeIds(),
      inactive: buildingOverrides.report().inactive,
    };
    try { buildingOverrides.placeModels(); } catch (e) { /* old stays */ }
    try {
      if (typeof town !== 'undefined' && town) {
        window.__rsw.buildingColliders = buildingOverrides.applyColliders(town);
        rebuildCollisionGrid();
      }
    } catch (e) { /* kept */ }
    try {
      if (blenderMap) window.__rsw.buildingRemoval = buildingOverrides.applyToMap(blenderMap);
    } catch (e) { /* old mass stays under new model */ }
  }).catch(err => {
    for (const id of ids) overrideRequested.delete(id);
    window.__rsw.buildingOverridesStreamingError = String((err && err.message) || err);
  }).finally(() => {
    overrideLoading = false;
    overrideNearCheck = null;
  });
}

function skyTexture() {
  const c = document.createElement('canvas');
  c.width = 4; c.height = 256;
  const g = c.getContext('2d');
  const grad = g.createLinearGradient(0, 0, 0, 256);
  grad.addColorStop(0.00, '#5b86ac');
  grad.addColorStop(0.42, '#a7c2d5');
  grad.addColorStop(0.60, '#dde5e3');
  grad.addColorStop(0.74, '#e2e4d2');
  grad.addColorStop(1.00, '#c3c8ac');
  g.fillStyle = grad;
  g.fillRect(0, 0, 4, 256);
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

const sky = new THREE.Mesh(
  new THREE.SphereGeometry(830, 24, 16),
  new THREE.MeshBasicMaterial({ map: skyTexture(), side: THREE.BackSide, depthWrite: false, fog: false })
);
scene.add(sky);

const hemi = new THREE.HemisphereLight(0xd6e6f4, 0x6b7050, 0.5);
scene.add(hemi);

const sun = new THREE.DirectionalLight(0xfff2dc, 3.1);
sun.castShadow = !PHONE_SUSTAINED;
sun.shadow.mapSize.set(PHONE_SUSTAINED ? 512 : 1024, PHONE_SUSTAINED ? 512 : 1024);
renderer.shadowMap.autoUpdate = false;
renderer.shadowMap.needsUpdate = true;
sun.shadow.camera.left = -48;
sun.shadow.camera.right = 48;
sun.shadow.camera.top = 48;
sun.shadow.camera.bottom = -48;
sun.shadow.camera.near = 1;
sun.shadow.camera.far = 240;
sun.shadow.bias = -0.0005;
sun.shadow.normalBias = 0.035;
scene.add(sun);
scene.add(sun.target);
// A high sun from the south-west, the way the world build lights it.
const SUN_OFFSET = new THREE.Vector3(-70, 118, 55);

// Visual upgrade modules. Each one is optional: a failure leaves the shipped
// look in place and records the reason for the debug probe, never a console
// error. The post chain is created before resize() so its targets follow the
// first pixel ratio.
let atmosphere = null, lighting = null, post = null, dressing = null, worldDressing = null, overgrowth = null, filmicPost = null;
try { atmosphere = createAtmosphere({ scene, renderer, sun, sky, camera }); }
catch (err) { window.__rsw.visualError = 'atmosphere: ' + err.message; }
// Keep the sky dome, clouds and moon centred on the camera that draws the
// frame. update(dt, camera) runs once per tick, so any camera that moves for
// the draw itself (probe views, render hooks) would leave the dome off-centre;
// its far side then passes CAMERA_FAR and is clipped, showing the pale scene
// background as a huge curved dome over the sky.
if (atmosphere) {
  const rswSkyRenderBase = renderer.render.bind(renderer);
  renderer.render = function (rswScene, rswCam) {
    if (rswScene === scene && rswCam === camera && rswCam.position) atmosphere.update(0, rswCam);
    return rswSkyRenderBase(rswScene, rswCam);
  };
}
try { lighting = createVisualLighting({ scene, renderer, sun, hemi, camera, groundHeight: (x, y) => groundHeight(x, y) }); }
catch (err) { window.__rsw.visualError = 'lighting: ' + err.message; }
try {
  filmicPost = createVisualPost({ renderer, scene, camera });
  post = createNoirToggle({
    filmic: filmicPost,
    createNoir: () => createComicLook({ renderer, scene, camera }),
    storage: profileStore,
    quality: 1,
    noirFloor: PHONE_SUSTAINED ? 0 : (COARSE_POINTER ? 1 : 0),
    onChange: () => { if (typeof refreshNoirBtn === 'function') refreshNoirBtn(); },
  });
} catch (err) { window.__rsw.visualError = 'post: ' + err.message; }

// Walking Dead Graphic Black: distance ink in the existing fog chunk,
// alpha-flat sun/moon shafts, loot cue, and a DOM damage vignette.
// Optional like the other visual modules. Phone quality 0 still gets the
// fog ink and vignette; shafts stay at the Q0 cap of 2 cards.
let graphicBlack = null;
try {
  graphicBlack = createGraphicBlack({
    THREE, scene, camera, renderer,
    storage: profileStore,
    quality: COARSE_POINTER ? 0 : 2,
  });
  window.__rsw.graphicBlack = () => graphicBlack.debug();
} catch (err) { window.__rsw.visualError = 'graphicBlack: ' + err.message; }

// Event particles (vfx.js, slice 2): landing/bail dust + gravel, grind
// sparks, creek/lake splash, search dust, Hollow/raider hit puff + ring,
// campfire smoke/embers (nearest 2 fires), build dust. Optional like the
// other visual modules: a failure leaves the shipped look in place.
// vfx.js points are THREE-frame (x, up, z=-mapY) and its ground sampler is
// called ground(x, z), hence the -z flip into the map-frame groundHeight.
// Quality comes from the governor (applyVisualQuality): phone quality 1
// caps live particles at 900 total, quality 0 at 360 (vfx.js caps table).
let vfx = null;
try {
  vfx = createEffects({ scene, camera, ground: (x, z) => groundHeight(x, -z) });
  vfx.setPreset('Noon');
  window.__rsw.vfx = () => vfx.debug();
} catch (err) { window.__rsw.visualError = 'vfx: ' + err.message; }

const gameJuice = createGameJuice({
  reducedMotion: !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches),
});
window.__rsw.gameJuice = () => ({
  cam: gameJuice.sampleCamera(),
  particles: gameJuice.particles.live(),
  hitStop: gameJuice.hitStop.isFrozen(),
});
function juiceNow() { return performance.now(); }
function juiceBurstLive(kind, x, y, lift, dirX, dirY) {
  const pt = vfxPoint(x, y, lift == null ? 0.08 : lift);
  // S6 one owner per event: when comic sprites are live they own the dust
  // for landings, bail, footsteps/skate push and steer. vfx keeps the kinds
  // with no comic sprite (ink, grind sparks, speed lines).
  const comicOwns = !!comicVfx && (kind === 'land' || kind === 'bail' || kind === 'push' || kind === 'asphalt');
  try {
    if (!comicOwns && vfx && typeof vfx.juiceBurst === 'function') {
      vfx.juiceBurst(kind, pt, { dirX: dirX || 0, dirZ: -(dirY || 0), dir: { x: dirX || 0, z: -(dirY || 1) } });
    }
  } catch (e) { /* juice vfx optional */ }
  try {
    gameJuice.particles.burst(
      null, x, (player.z || 0) + (lift || 0.08), -y, dirX || 0, dirY || 1,
    );
  } catch (e) { /* pool optional */ }
}
function juiceImpactLive(kind, opts = {}) {
  const flash = gameJuice.impact(kind, {
    x: opts.x != null ? opts.x : player.x,
    y: opts.y != null ? opts.y : player.y,
    z: opts.z != null ? opts.z : -(opts.y != null ? opts.y : player.y),
    dirX: opts.dirX, dirY: opts.dirY, impact: opts.impact, heavy: opts.heavy,
    quality: COARSE_POINTER ? 1 : 2,
  });
  const burstKind = kind === 'grind' ? 'grind'
    : (kind === 'hallow' ? 'hallow' : (kind === 'melee' || kind === 'crowbar' || kind === 'gun' ? 'ink' : 'land'));
  juiceBurstLive(burstKind, opts.x != null ? opts.x : player.x, opts.y != null ? opts.y : player.y,
    opts.lift, opts.dirX, opts.dirY);
  if (flash && flash.intensity && typeof actionFlash === 'function') {
    try { actionFlash(`rgba(${Math.round(flash.r * 255)},${Math.round(flash.g * 255)},${Math.round(flash.b * 255)},${flash.intensity})`, flash.durationMs); } catch (e) {}
  }
  return flash;
}

let landmarks = null;
try {
  landmarks = createLandmarks({
    scene, groundHeight: (x, y) => groundHeight(x, y), quality: COARSE_POINTER ? 1 : 2,
  });
  window.__rsw.landmarks = () => landmarks.debug();
} catch (err) { window.__rsw.visualError = 'landmarks: ' + err.message; }

// Comic sprite VFX (comic_sprites.js, slice 5): one 256 px sheet, one pooled
// instanced billboard mesh, one draw call. Footstep/landing dust, impact star,
// muzzle flash, hit sparks, campfire smoke/embers, raid dust, rain splashes.
// Optional like the other visual modules: a failure leaves the shipped look in
// place. Quality steps with the governor: phone quality 1 caps the pool at 420
// sprites total (quality 0 at 180, quality 2 at 900).
let comicVfx = null;
try {
  comicVfx = createComicSprites({ scene, camera, ground: (x, z) => groundHeight(x, -z) });
  comicVfx.setPreset('Noon');
  window.__rsw.comicVfx = () => comicVfx.debug();
  // QA probe: fire the real event owner for the bail event (bail()).
  window.__rsw.comicEvent = (kind) => {
    if (kind === 'bail') { bail(); return true; }
    return false;
  };
  // QA probe: fire any comic sprite kind at a map point (x, y map frame, lift).
  window.__rsw.comicBurst = (kind, x, y, lift = 0.1) => {
    if (!comicVfx || !Number.isFinite(x) || !Number.isFinite(y)) return null;
    const gy = groundHeight(x, y) + lift;
    const wz = -y;
    if (kind === 'footstep') comicVfx.footstep(x, gy, wz, 1);
    else if (kind === 'landing') comicVfx.landingDust(x, gy, wz, 1.4);
    else if (kind === 'star') comicVfx.impactStar(x, gy + 0.5, wz, 1.3);
    else if (kind === 'muzzle') comicVfx.muzzleFlash(x, gy + 1.05, wz, 0.35, -1);
    else if (kind === 'sparks') comicVfx.hitSparks(x, gy + 0.9, wz, 8, 1.2);
    else if (kind === 'raid') comicVfx.raidDust(x, gy, wz, 1.5);
    else if (kind === 'smoke') {
      const em = comicVfx.fireSmoke(x, gy + 0.3, wz, 1.1);
      for (let i = 0; i < 16; i++) em.update(0.05);
      em.stop();
    } else if (kind === 'embers') {
      const em = comicVfx.fireEmbers(x, gy + 0.2, wz, 1.1);
      for (let i = 0; i < 12; i++) em.update(0.05);
      em.stop();
    } else if (kind === 'blood') {
      comicVfx.bloodSplatter(x, gy + 0.8, wz, 1.2);
    } else if (kind === 'rain') {
      for (let i = 0; i < 12; i++) {
        const a = i * 2.4, r = 0.25 + (i % 4) * 0.28;
        const sx = x + Math.cos(a) * r, sy = y + Math.sin(a) * r * 0.8;
        comicVfx.rainSplash(sx, groundHeight(sx, sy) + 0.04, -sy, 0.18 + (i % 3) * 0.05);
      }
    } else if (kind === 'all') {
      comicVfx.landingDust(x, gy, wz, 1.3);
      comicVfx.impactStar(x + 0.8, gy + 0.5, wz - 0.4, 1.2);
      comicVfx.muzzleFlash(x - 0.8, gy + 1.0, wz, 0.35, -1);
      comicVfx.hitSparks(x, gy + 0.9, wz, 8, 1.2);
      comicVfx.raidDust(x - 0.4, gy, wz + 0.8, 1.1);
      for (let i = 0; i < 12; i++) {
        const a = i * 2.4, r = 0.25 + (i % 4) * 0.28;
        const sx = x + Math.cos(a) * r, sy = y + Math.sin(a) * r * 0.8;
        comicVfx.rainSplash(sx, groundHeight(sx, sy) + 0.04, -sy, 0.2);
      }
    }
    return comicVfx.debug();
  };
} catch (err) { window.__rsw.visualError = 'comicVfx: ' + err.message; window.__rsw.comicVfx = () => null; }
const _vfxPts = [
  { x: 0, y: 0, z: 0 }, { x: 0, y: 0, z: 0 },
  { x: 0, y: 0, z: 0 }, { x: 0, y: 0, z: 0 },
];
let _vfxPtI = 0;
function vfxPoint(x, y, lift = 0) {
  const p = _vfxPts[_vfxPtI++ & 3];
  p.x = x;
  p.y = groundHeight(x, y) + lift;
  p.z = -y;
  return p;
}
const _speedDir = { x: 0, z: 1 };
let vfxBailAt = 0;
function vfxBailFx() {
  if (!vfx && !comicVfx) return;
  const now = performance.now();
  if (now - vfxBailAt < 400) return; // bail() can re-fire on wall contact
  vfxBailAt = now;
  const pt = vfxPoint(player.x, player.y, 0.05);
  // S6 one owner per event: comic sprites draw the dust ring and impact
  // star; vfx keeps only extras with no comic sprite (gravel, ring).
  if (vfx) {
    vfx.gravel(pt, { count: 18, power: 2.8 });
    vfx.ring(pt, { radius: 1.15 });
  }
  if (comicVfx) {
    comicVfx.landingDust(pt.x, pt.y, pt.z, 1.4);
    comicVfx.impactStar(pt.x, pt.y + 0.35, pt.z, 1.3);
  }
}
function vfxLandingFx(fallV) {
  if (!vfx && !comicVfx) return;
  const pt = vfxPoint(player.x, player.y, 0.05);
  if (vfxInWater(player.x, player.y)) {
    // S6: the comic rain ring owns the water splash; no doubled vfx.splash.
    if (comicVfx) comicVfx.rainSplash(pt.x, pt.y, pt.z, 0.26 + Math.min(0.3, fallV * 0.03));
    return;
  }
  const hard = Math.min(1, fallV / 7);
  // S6: comic sprites own landing dust + impact star; vfx keeps the
  // physics extras only (gravel chips, hard-fall ring).
  if (vfx) {
    if (fallV > 3.2) vfx.gravel(pt, { count: 12, power: 2.2 });
    if (fallV > 4.5) vfx.ring(pt, { radius: 0.9 + hard * 0.5 });
  }
  if (comicVfx) {
    comicVfx.landingDust(pt.x, pt.y, pt.z, 0.65 + hard * 1.1);
    if (fallV > 3.2) comicVfx.impactStar(pt.x, pt.y + 0.22, pt.z, 0.95);
  }
}
function vfxBuildDust(x, y) {
  if (!vfx || !Number.isFinite(x) || !Number.isFinite(y)) return;
  const pt = vfxPoint(x, y, 0.08);
  vfx.dust(pt, { count: 24, power: 1.2, radius: 0.85, life: 1.3 });
  vfx.ring(pt, { radius: 1.25 });
}
function vfxHitFx(x, y) {
  if (!vfx || !Number.isFinite(x) || !Number.isFinite(y)) return;
  const pt = vfxPoint(x, y, 1.0);
  vfx.dust(pt, { count: 16, power: 0.9, radius: 0.3, color: 0x8a7f72, life: 0.8 });
  // Ring faces the player so the hit reads as one drawn beat.
  const dx = player.x - x, dy = player.y - y, dl = Math.hypot(dx, dy) || 1;
  vfx.ring(pt, { radius: 0.75, normal: { x: dx / dl, y: 0.25, z: -dy / dl } });
}
// Is a map point in mapped water? Areas by polygon, lines by distance to
// the centreline within the styled half-width (data/game/water.json, so
// the Tennessee/Elk ribbons splash across their real width).
// Bboxes cached per waterRecords array so the per-tick check stays cheap.
let vfxWaterCache = null;
function vfxInWater(x, y) {
  if (!waterRecords || !waterRecords.length) return false;
  if (!vfxWaterCache || vfxWaterCache.src !== waterRecords) {
    vfxWaterCache = { src: waterRecords, boxes: waterRecords.map(r => {
      let minx = 1e9, miny = 1e9, maxx = -1e9, maxy = -1e9;
      for (const pt of r.pts) {
        if (pt[0] < minx) minx = pt[0]; if (pt[0] > maxx) maxx = pt[0];
        if (pt[1] < miny) miny = pt[1]; if (pt[1] > maxy) maxy = pt[1];
      }
      return { r, minx, miny, maxx, maxy };
    }) };
  }
  for (const b of vfxWaterCache.boxes) {
    const r = b.r;
    const half = r.kind === 'water_area' ? 0
      : (resolveWaterStyle(r, waterConfig).width || 5) / 2;
    const pad = Math.max(8, half);
    if (x < b.minx - pad || x > b.maxx + pad || y < b.miny - pad || y > b.maxy + pad) continue;
    if (r.kind === 'water_area') { if (pointInPoly(x, y, r.pts)) return true; continue; }
    for (let i = 1; i < r.pts.length; i++) {
      const ax = r.pts[i - 1][0], ay = r.pts[i - 1][1];
      const bx = r.pts[i][0], by = r.pts[i][1];
      const abx = bx - ax, aby = by - ay;
      const t = Math.max(0, Math.min(1,
        ((x - ax) * abx + (y - ay) * aby) / (abx * abx + aby * aby || 1)));
      if (Math.hypot(x - (ax + abx * t), y - (ay + aby * t)) <= half) return true;
    }
  }
  return false;
}
// Continuous emitters + throttled event checks, ticked once per frame.
const vfxFireEmitters = new Map(); // key -> { smoke, embers }
let vfxFireT = 0, vfxSearchT = 0, vfxSplashT = 0;
let comicRaidT = 0, comicRaidWas = false;
function tickVfx(dt) {
  if (!vfx) {
    if (comicVfx) { try { comicVfx.update(dt); } catch (e) {} }
    tickGraphicBlack(dt);
    return;
  }
  try {
    // Campfires: smoke + embers on the nearest 2 lit fires within 60 m,
    // re-picked twice a second; handles read quality/preset live.
    vfxFireT -= dt;
    if (vfxFireT <= 0) {
      vfxFireT = 0.5;
      const fires = [];
      if (base) {
        for (const pc of base.listPieces()) {
          if (pc.type !== 'campfire' || pc.hp <= 0) continue;
          const fp = base.footprint(pc.type, pc.cell, pc.rot);
          if (fp) fires.push({ x: fp.cx, y: fp.cy, key: Math.round(fp.cx) + ',' + Math.round(fp.cy) });
        }
      }
      const chosen = selectNearestFires(fires, player.x, player.y, 2, 60);
      const keep = new Set(chosen.map(f => f.key));
      for (const [key, e] of vfxFireEmitters) {
        if (!keep.has(key)) {
          if (e.smoke) e.smoke.stop();
          if (e.embers) e.embers.stop();
          if (e.comicSmoke) e.comicSmoke.stop();
          if (e.comicEmbers) e.comicEmbers.stop();
          vfxFireEmitters.delete(key);
        }
      }
      for (const f of chosen) {
        if (!vfxFireEmitters.has(f.key)) {
          const cp = vfxPoint(f.x, f.y, 0.55);
          const cep = vfxPoint(f.x, f.y, 0.3);
          // S6 one owner: the existing comic fireSmoke/fireEmbers handles draw
          // campfire smoke + embers on the nearest two fires; vfx smoke/embers
          // stay only as the fallback when comic sprites are unavailable.
          vfxFireEmitters.set(f.key, {
            smoke: comicVfx ? null : vfx.smoke(cp, { rate: 5, life: 3.2 }),
            embers: comicVfx ? null : vfx.embers(cep, { rate: 10, life: 1.4 }),
            comicSmoke: comicVfx ? comicVfx.fireSmoke(cp.x, cp.y, cp.z, 1) : null,
            comicEmbers: comicVfx ? comicVfx.fireEmbers(cep.x, cep.y, cep.z, 1) : null,
          });
        }
      }
      window.__rsw.vfxFires = vfxFireEmitters.size;
    }
    for (const e of vfxFireEmitters.values()) {
      if (e.smoke) e.smoke.update(dt);
      if (e.embers) e.embers.update(dt);
      if (e.comicSmoke) e.comicSmoke.update(dt);
      if (e.comicEmbers) e.comicEmbers.update(dt);
    }
    // Raid dust: a burst when raiders arrive, then small puffs as they move.
    if (comicVfx) {
      const raid = survival && survival.nightRaid;
      const raidOn = !!(raid && raid.isActive && raid.isActive());
      if (raidOn) {
        comicRaidT -= dt;
        if (comicRaidT <= 0) {
          comicRaidT = 0.14;
          const acts = raid.listActors ? raid.listActors() : null;
          if (acts) {
            for (let i = 0; i < acts.length; i++) {
              const a = acts[i];
              if (!a || a.hp <= 0 || a.state === 'dead' || a.state === 'dying') continue;
              if (Math.abs(a.x - player.x) + Math.abs(a.y - player.y) > 70) continue;
              comicVfx.raidDust(a.x, groundHeight(a.x, a.y) + 0.06, -a.y, 0.55);
            }
          }
        }
        if (!comicRaidWas) {
          const acts = raid.listActors ? raid.listActors() : null;
          if (acts) {
            for (let i = 0; i < acts.length; i++) {
              const a = acts[i];
              if (!a) continue;
              comicVfx.raidDust(a.x, groundHeight(a.x, a.y) + 0.08, -a.y, 1.5);
            }
          }
        }
      }
      comicRaidWas = raidOn;
    }
    // Search dust: a small puff off the node while the channel runs.
    vfxSearchT -= dt;
    if (state.survival && survival && survival.loot
        && survival.loot.isSearching && survival.loot.isSearching()
        && vfxSearchT <= 0) {
      vfxSearchT = 0.22;
      const node = survival.loot.nearby && survival.loot.nearby();
      if (node) vfx.dust(vfxPoint(node.x, node.y, 0.15),
        { count: 7, power: 0.55, radius: 0.4, life: 0.9 });
    }
    // Splash: riding/walking through mapped creek/lake water.
    vfxSplashT -= dt;
    if (state.mode === 'play' && Math.abs(player.v) > 1.4
        && trick.air <= 0.0001 && player.lift < 0.2 && vfxSplashT <= 0) {
      vfxSplashT = 0.16;
      if (vfxInWater(player.x, player.y)) {
        vfx.splash(vfxPoint(player.x, player.y, 0.05),
          { count: 12, power: 1.2 + Math.abs(player.v) * 0.12 });
      }
    }
    if (comicVfx) comicVfx.update(dt);
    vfx.update(dt);
    tickGraphicBlack(dt);
  } catch (e) { /* particles are atmosphere, never a requirement */ }
}

let gbSkateDustT = 0;
function tickGraphicBlack(dt) {
  if (!graphicBlack) return;
  try {
    gbSkateDustT -= dt;
    const type = player.vehType || player.type;
    if (comicVfx && state.mode === 'play' && type === 'skate'
        && Math.abs(player.v) > 1.6 && (player.lift || 0) < 0.15 && gbSkateDustT <= 0) {
      gbSkateDustT = 0.18;
      comicVfx.footstep(player.x, groundHeight(player.x, player.y) + 0.04, -player.y,
        0.45 + 0.40 * Math.min(1, Math.abs(player.v) / 8));
    }
    let loot = null;
    if (state.survival && survival && survival.loot) {
      const node = (survival.loot.cueNode && survival.loot.cueNode())
        || (survival.loot.nearby && survival.loot.nearby());
      if (node) {
        loot = {
          x: node.x, y: node.y, empty: !!node.empty,
          groundY: groundHeight(node.x, node.y),
        };
      }
    }
    const progress = typeof atmoProgress === 'function' ? atmoProgress() : 0.25;
    graphicBlack.update(dt, {
      progress,
      health: state.survival ? state.health : 100,
      dead: state.mode === 'over' && state.survival && state.health <= 0,
      player: { x: player.x, y: player.y, z: player.z },
      loot,
      sun,
      camera,
      night01: Math.max(0, Math.min(1, (progress - 0.62) / 0.30)),
    });
  } catch (e) { /* Graphic Black is optional polish */ }
}

// Seeded weather: a few systems per phase gathering in over time. It leans
// on the fog/sun the day/night presets write (never replaces them) and
// exposes its state for the sky lane and the sound layers' wind.
let weather = null, weatherApplier = null, weatherState = null;
try {
  weather = createWeatherSystems({ seed: survivalProfile.seed });
  weatherApplier = createWeatherSceneApplier({ fog: scene.fog, sun });
  weatherState = weather.state();
  window.__rsw.weather = () => weatherState;
} catch (err) { window.__rsw.visualError = 'weather: ' + err.message; }
window.__rsw.visual = { atmosphere, lighting, post, dressing, filmic: () => filmicPost };

// Minimal seeded rain (rain_hook.js): line streaks around the player, driven
// by __rsw.setRainRate override, else PR #18 weather state if present
// (__rsw.weather() -> { rainRate }), else the seeded schedule. Optional like
// the other visual modules: a failure leaves the shipped look in place.
let rainHook = null, rainLines = null, rainPosAttr = null, rainShaft = null;
let atmoRainLook = null, atmoWindBoost = 0;
try {
  rainHook = createRainHook({ seed: survivalProfile.seed });
  const max = rainHook.state.maxParticles;
  const geo = new THREE.BufferGeometry();
  rainPosAttr = new THREE.BufferAttribute(new Float32Array(max * 2 * 3), 3);
  rainPosAttr.setUsage(THREE.DynamicDrawUsage);
  geo.setAttribute('position', rainPosAttr);
  geo.setDrawRange(0, 0);
  rainLines = new THREE.LineSegments(geo, new THREE.LineBasicMaterial({
    color: PALE_FIELDS_PALETTE.rain, transparent: true,
    opacity: PALE_FIELDS_PALETTE.rainOpacity, depthWrite: false,
  }));
  rainLines.name = 'rain-lines';
  rainLines.frustumCulled = false;
  rainLines.visible = false;
  scene.add(rainLines);
  // S5 rain shaft: one tall curved card under the nimbus base (off at Q0,
  // only while rainRate > 0.4). One draw call when visible.
  try {
    rainShaft = createRainShaft({ THREE, scene, seed: survivalProfile.seed, quality: COARSE_POINTER ? 0 : 2 });
    window.__rsw.rainShaft = () => rainShaft.debug();
  } catch (e) { rainShaft = null; }
  window.__rsw.setRainRate = (v) => rainHook.setRainRate(v);
  window.__rsw.rain = () => ({
    ...rainHook.summary(),
    look: atmoRainLook ? { ...atmoRainLook } : null,
    lineDrawCalls: rainLines && rainLines.visible ? 1 : 0,
  });
} catch (err) { window.__rsw.visualError = 'rain: ' + err.message; }
function tickRain(dt) {
  if (!rainHook || !rainLines) return;
  try {
    const day01 = (survival && survival.cycle != null)
      ? Math.max(0, Math.min(1, survival.cycle / dayLengthFor(raidDayNow()))) : 0;
    // S5 slant: drop drift = 0.35 x wind (wind = windBoost x 12 m/s).
    rainHook.update(dt, {
      weather: window.__rsw.weather, day: raidDayNow(), day01,
      center: { x: player.x, y: player.y },
      wind: rainWindDrift(atmoWindBoost),
    });
    const st = rainHook.state;
    // S5 per-variant rain colour and opacity, read from the variant data
    // (atmosphere_variants rainLookFor), never hard-coded here.
    if (atmoRainLook) {
      rainLines.material.color.setHex(atmoRainLook.color);
      const fade = Math.min(1, 0.3 + 0.7 * Math.max(0, Math.min(1, st.intensity / 0.3)));
      rainLines.material.opacity = atmoRainLook.opacity * fade;
    }
    rainLines.visible = st.activeCount > 0;
    if (!rainLines.visible) return;
    const arr = rainPosAttr.array, pos = st.positions, ground = player.z || 0;
    const driftX = st.windX || 0, driftY = st.windY || 0; // m/s, map frame
    for (let i = 0; i < st.activeCount; i++) {
      const i3 = i * 3, o = i * 6;
      // Streak tail sits up and upwind of the drop: the line follows the
      // fall velocity (-speed up, +drift), so rain slants with the wind.
      const k = st.lengths[i] / Math.max(1, st.speeds[i]);
      arr[o] = pos[i3] + driftX * k;
      arr[o + 1] = ground + pos[i3 + 1] + st.lengths[i];
      arr[o + 2] = -pos[i3 + 2] - driftY * k;
      arr[o + 3] = pos[i3]; arr[o + 4] = ground + pos[i3 + 1]; arr[o + 5] = -pos[i3 + 2];
    }
    rainLines.geometry.setDrawRange(0, st.activeCount * 2);
    rainPosAttr.needsUpdate = true;
  } catch (e) { /* rain is atmosphere, never a requirement */ }
}


// ------------------------------------------------- atmosphere integration --
// Slices 1+3+4+5+7 wired as one system. Rain audio, thunder and sparse
// dread events play through the game audio engine when a context exists.
// One grade composer writes fog/exposure/hemi/post; the weather applier
// leans on fog/sun after it (tickUi runs after tickAtmosphere). Governor
// sheds this whole layer first (atmosphereShed in applyVisualQuality).
let air = null, mist = null, mistRoadGrid = null, teeth = null, dreadCtl = null;
let splashMesh = null, debrisMesh = null;
const atmoForce = { progress: null, rain: null, storm: null, variant: null, weather: null, holdQuality: false, quality: null };
const atmoGradeOut = {};
let atmoLastLook = null;
let atmoT = 0, atmoGradeT = 0, atmoInterest = 0, atmoInterestT = 0, atmoCanopy = 0;
let atmoMistVariant = null, atmoMistFogAmount = 0.1;
let atmoWaterSrc = null, atmoDreadOut = null, atmoTeethOut = null;
try {
  air = createAmbientAir({
    THREE, scene,
    ground: (x, mapY) => groundHeight(x, mapY),
    seed: survivalProfile.seed,
    quality: COARSE_POINTER ? 0 : 1,
  });
} catch (err) { window.__rsw.visualError = 'ambient-air: ' + err.message; }
// Atmosphere S3: ground / town mist cards (L2/L3/L4). One InstancedMesh, one
// draw call. Spots sit on the ground sampler over fields and the road ahead,
// never on the lane within 6 m ahead (8 m with margin), never inside a
// building footprint, and wake around the player every 25 m.
function mistRoadDist(x, y, maxR) {
  const roads = town && town.roads ? town.roads : null;
  if (!roads || !roads.length) return Infinity;
  if (!mistRoadGrid) {
    const g = new Grid(32);
    for (const r of roads) for (const pt of (r.pts || [])) g.add(pt[0], pt[1], [pt[0], pt[1]]);
    mistRoadGrid = g;
  }
  let bd = maxR;
  mistRoadGrid.forNear(x, y, maxR, (pt) => {
    const d = Math.hypot(pt[0] - x, pt[1] - y);
    if (d < bd) bd = d;
  });
  return bd;
}
function mistBlocked(x, y) {
  if (!buildingClearGrid) return false;
  return !clearOfBuildings(buildingClearGrid, x, y, 1.6);
}
try {
  mist = createAtmosphereMist({
    THREE, scene,
    ground: (x, mapY) => groundHeight(x, mapY),
    roadDist: mistRoadDist,
    blocked: mistBlocked,
    seed: survivalProfile.seed,
    quality: COARSE_POINTER ? 0 : 2,
  });
} catch (err) { window.__rsw.visualError = 'mist: ' + err.message; }
try {
  teeth = createWeatherTeeth({ seed: survivalProfile.seed, quality: COARSE_POINTER ? 0 : 1 });
  dreadCtl = createDreadController({ seed: survivalProfile.seed });
  // Splash rings + debris cards: two instanced draws, fixed caps (Q1
  // 120+48, inside the 900-particle phone budget with air<=150 + vfx).
  const splashGeo = new THREE.RingGeometry(0.68, 1, 18);
  splashGeo.rotateX(-Math.PI / 2);
  splashMesh = new THREE.InstancedMesh(splashGeo, new THREE.MeshBasicMaterial({
    color: 0xc7d3d8, transparent: true, opacity: 0.45, depthWrite: false,
  }), 220);
  splashMesh.name = 'weather-splashes';
  splashMesh.frustumCulled = false;
  splashMesh.count = 0;
  scene.add(splashMesh);
  debrisMesh = new THREE.InstancedMesh(
    new THREE.PlaneGeometry(0.12, 0.085),
    new THREE.MeshBasicMaterial({ transparent: true, opacity: 0.75, side: THREE.DoubleSide, depthWrite: false }),
    90);
  debrisMesh.name = 'weather-debris';
  debrisMesh.frustumCulled = false;
  debrisMesh.count = 0;
  scene.add(debrisMesh);
} catch (err) { window.__rsw.visualError = 'weather-teeth: ' + err.message; }

const _atmoM = new THREE.Matrix4();
const _atmoP = new THREE.Vector3();
const _atmoQ = new THREE.Quaternion();
const _atmoE = new THREE.Euler();
const _atmoS = new THREE.Vector3();
const _atmoC = new THREE.Color();
const atmoEnv = { player: { x: 0, y: 0, z: 0 }, progress: 0.25, weather: null, dread: 0, shelter: 0 };

function atmoProgress() {
  if (atmoForce.progress !== null) return atmoForce.progress;
  if (state.survival && survival && survival.night) return survival.night.getProgress();
  return progressForPhase(TOD_ORDER[todIdx] || 'Noon');
}

// Forced weather (QA/screenshots) builds the same state shape as the seeded
// weather system, so the fog applier and particles read one shared state.
function atmoForcedWeather() {
  // QA weather force (S2): weather:'clear' pins a clear state so the live rain
  // and storm particles stop and the cloud/sky layers see a dry sky. rain:0
  // alone still reports kind 'rain' with a zero rate.
  if (atmoForce.weather === 'clear') {
    return {
      kind: 'clear', nextKind: 'clear', gather: 0, intensity: 0,
      cloudCover: 0.08, rainRate: 0, windBoost: 0,
      fogNearScale: 1, fogFarScale: 1, fogGrey: 0, lightDim: 0,
    };
  }
  if (atmoForce.rain === null) return null;
  const storm = !!atmoForce.storm;
  const kind = storm ? 'storm' : 'rain';
  return {
    kind, nextKind: kind, gather: 1, intensity: storm ? 1 : 0.6,
    rainRate: atmoForce.rain, windBoost: storm ? 0.9 : 0.45,
    fogNearScale: 0.55, fogFarScale: storm ? 0.45 : 0.65, fogGrey: 0.7, lightDim: 0.35,
  };
}

// S7 raid lighting adapter (game side; night_raid.js stays pure logic).
// Reads the gate/fence pieces, the raid actor list, the boarded base-house
// openings and the night factor, then hands flat card descriptors to
// visual_lighting.setRaidCards() (one instanced mesh, no real lights).
let raidLightT = 0;
let raidLightLast = null;
const raidLightOut = { cards: [], counts: {} };
function raidGateAnchor() {
  let gate = null;
  const posts = [];
  try {
    if (base && base.isLoaded && base.isLoaded()) {
      const pieces = base.listPieces();
      for (const p of pieces) {
        if (!p || !(p.hp > 0)) continue;
        if (p.type === 'gate' && !gate) {
          const fp = base.footprint(p.type, p.cell, p.rot);
          if (fp) gate = { x: fp.cx, y: fp.cy };
        }
      }
      if (gate) {
        for (const p of pieces) {
          if (!p || p.type !== 'fence' || !(p.hp > 0)) continue;
          const fp = base.footprint(p.type, p.cell, p.rot);
          if (fp && Math.hypot(fp.cx - gate.x, fp.cy - gate.y) < 7) posts.push({ x: fp.cx, y: fp.cy });
        }
      }
    }
  } catch (e) { /* base is optional */ }
  if (!gate) {
    let d = null;
    try { d = baseHouse && baseHouse.worldDoor ? baseHouse.worldDoor() : null; } catch (e) { d = null; }
    gate = d ? { x: d.x + 1.6, y: d.y } : { x: 2196.6, y: -2446 };
    if (!posts.length) posts.push({ x: gate.x - 0.25, y: gate.y - 1.4 }, { x: gate.x - 0.25, y: gate.y + 1.4 });
  }
  return { gate, posts };
}
function tickRaidLights(step, night01) {
  raidLightT -= step;
  if (raidLightT > 0) return;
  raidLightT = 0.08;
  try {
    const an = raidGateAnchor();
    const raid = survival && survival.nightRaid;
    const on = !!(raid && raid.isActive && raid.isActive());
    const actors = on && raid.listActors ? (raid.listActors() || []) : [];
    let spec = BASE_HOUSE_SPEC.openings;
    try { if (baseHouse && baseHouse.spec && baseHouse.spec.openings) spec = baseHouse.spec.openings; } catch (e) { /* default spec */ }
    let openings = [];
    try { if (baseHouse && baseHouse.getOpenings) openings = baseHouse.getOpenings() || []; } catch (e) { openings = []; }
    // Cool road smear: on the road under the moon, just ahead of the player.
    let cool = null;
    try {
      if (player && Number.isFinite(player.x) && Number.isFinite(player.y)) {
        const h = Number(player.h) || 0;
        cool = { x: player.x + Math.sin(h) * 8.5, y: player.y + Math.cos(h) * 8.5 };
      }
    } catch (e) { cool = null; }
    // Q0 moon card: the crescent is folded into the card batch so the phone
    // pays no separate moon draw (visual_atmosphere hides its moon quad at Q0).
    let moon = null;
    try {
      const ad = atmosphere && atmosphere.debug ? atmosphere.debug() : null;
      if (ad && ad.moon && ad.moonWorld && ad.quality === 0) {
        moon = { x: ad.moonWorld[0], y: ad.moonWorld[1], z: ad.moonWorld[2], size: ad.moonSize || 18, opacity: ad.moonOpacity };
      }
    } catch (e) { moon = null; }
    const out = composeRaidCards({
      now: atmoT, gate: an.gate, posts: an.posts, actors, openings, spec,
      groundAt: (x, y) => groundHeight(x, y), night: night01, cool, moon,
    }, raidLightOut);
    let lit = null;
    if (lighting && lighting.setRaidCards) lit = lighting.setRaidCards(out.cards);
    // S7 Q0 phone budget: while the card batch is on screen at Q0, hide the
    // faint cloud band so the batch pays for itself (total stays <= base).
    try {
      if (atmosphere && atmosphere.setPhoneCloudBudget) atmosphere.setPhoneCloudBudget(!!(lit && lit.total > 0));
    } catch (e) { /* budget swap is optional */ }
    if (roadsBuilt()) setRoadNightLook(night01, an.gate);
    raidLightLast = {
      night: out.night, flicker: out.flicker,
      flood: out.counts.flood, beams: out.counts.beams, gaps: out.counts.gaps, road: out.counts.road, sky: out.counts.sky,
      total: out.counts.total, maxAlpha: out.counts.maxAlpha,
      gate: [ +an.gate.x.toFixed(2), +an.gate.y.toFixed(2) ], posts: an.posts.length,
      raidActive: on,
      visible: lit ? !!lit.total : false,
      drawCalls: lit ? 1 : 0,
    };
  } catch (e) { raidLightLast = { error: String(e && e.message || e) }; }
}
function roadsBuilt() { return roadWetRecords.length > 0; }

function tickAtmosphere(dt) {
  try {
    const step = Math.min(0.1, Math.max(0, dt || 0));
    atmoT += step;
    // Forced variant (QA/screenshots, S1): the sample feeds the same
    // variantLook path the live clock + weather use, so the capture is real.
    const forcedSample = atmoForce.variant ? variantSample(atmoForce.variant) : null;
    const progress = forcedSample ? forcedSample.progress : atmoProgress();
    const night01 = Math.max(0, Math.min(1, (progress - 0.62) / 0.30));
    const zone = zoneFor(player.x, player.y);
    // Weather for visuals: forced variant sample, forced weather, or the
    // seeded state. composeGrade() blends the weather rows itself (S1), so
    // tickWeather() no longer re-scales fog/sun after the grade writer.
    const wx = forcedSample
      ? (forcedSample.weather || { kind: 'clear', nextKind: 'clear', gather: 0, intensity: 0, cloudCover: 0.08, rainRate: 0 })
      : (atmoForcedWeather() || weatherState);
          const wxLook = forcedSample ? forcedSample.weather : (atmoForcedWeather() || weatherState);
      // S5 rain shaft: shown only while rainRate > 0.4 and quality >= 1
      // (atmoForce.quality overrides like mist); off at Q0.
      if (rainShaft) {
        try {
          const sq = atmoForce.quality !== null ? atmoForce.quality : (atmosphereShed ? 0 : visualQualityLevel());
          // Rain rate the shaft follows: the forced rain override when set
          // (same number the rain lines use), else the sample / weather state.
          const rr = atmoForce.rain !== null ? atmoForce.rain
            : (forcedSample
              ? ((forcedSample.weather && forcedSample.weather.rainRate) || 0)
              : (atmoForcedWeather() ? atmoForcedWeather().rainRate : (weatherState ? weatherState.rainRate : 0)));
          rainShaft.update(camera, player.h, rr, sq);
        } catch (e) { /* shaft is optional */ }
      }
    // Dread inputs at 2 Hz for the expensive interest score.
    atmoInterestT -= step;
    if (atmoInterestT <= 0) {
      atmoInterestT = 0.5;
      try { atmoInterest = duskInterest().score || 0; } catch (e) { atmoInterest = 0; }
    }
    let hollowDist = Infinity, hollowCount = 0;
    const swarm = survival && survival.swarm;
    if (swarm && swarm.enemies && swarm.enemies.length) {
      hollowCount = swarm.enemies.length;
      for (const e of swarm.enemies) {
        const d = Math.hypot(e.x - player.x, e.y - player.y);
        if (d < hollowDist) hollowDist = d;
      }
    }
    if (dreadCtl) {
      atmoDreadOut = dreadCtl.update(step, {
        night: night01,
        interestScore: atmoInterest,
        hollowDist, hollowCount,
        storm: wx ? Math.max(wx.intensity || 0, (wx.rainRate || 0) * 0.9) : 0,
        health01: Math.max(0, Math.min(1, (state.health || 100) / 100)),
      });
      if (atmoDreadOut.event && gameAudio) {
        try { gameAudio.playDreadEvent(atmoDreadOut.event.kind); } catch (e) { /* optional */ }
      }
      if (dressing && dressing.setDread) dressing.setDread(atmoDreadOut.dread);
      if (lighting && lighting.setDread) lighting.setDread(atmoDreadOut.dread);
    }
    // Weather teeth: visuals plus rain/thunder through the audio engine.
    let flash = 0, wetGrade = null;
    if (teeth) {
      atmoTeethOut = teeth.update(step, {
        weather: wx || {},
        center: { x: player.x, y: player.y },
        windDir: { x: 0.8, y: 0.6 },
        day: typeof raidDayNow === 'function' ? raidDayNow() : 1,
        phase: window.__rsw.timeOfDay || 'Noon',
        roof01: playerIndoor() ? 1 : 0,
        surface: surfaceSampler.sample(player.x, player.y).surface,
        surfaceAt: (x, y) => surfaceSampler.sample(x, y).surface,
        speed: player.v, mode: player.type,
        muted, playing: state.mode === 'play',
      });
      flash = atmoTeethOut.flash || 0;
      wetGrade = atmoTeethOut.grade;
      // Splash rings near the player.
      if (splashMesh) {
        const sp = atmoTeethOut.splashes;
        if (comicVfx) {
          // Splash rings come from the pooled comic sprite sheet.
          comicVfx.rainSplashes(sp, groundHeight);
          splashMesh.count = 0;
          splashMesh.visible = false;
        } else {
          splashMesh.count = Math.min(sp.activeCount, 220);
          for (let i = 0; i < splashMesh.count; i++) {
            const v = splashVisual(sp.life[i] ? sp.age[i] / sp.life[i] : 1, sp.maxRadius[i]);
            _atmoP.set(sp.x[i], groundHeight(sp.x[i], sp.y[i]) + 0.04, -sp.y[i]);
            _atmoQ.identity();
            _atmoS.set(v.radiusM, 1, v.radiusM);
            _atmoM.compose(_atmoP, _atmoQ, _atmoS);
            splashMesh.setMatrixAt(i, _atmoM);
          }
          splashMesh.instanceMatrix.needsUpdate = true;
          splashMesh.visible = splashMesh.count > 0;
        }
      }
      if (debrisMesh) {
        const db = atmoTeethOut.debris;
        debrisMesh.count = Math.min(db.activeCount, 90);
        for (let i = 0; i < debrisMesh.count; i++) {
          _atmoP.set(db.x[i], groundHeight(db.x[i], db.y[i]) + db.h[i], -db.y[i]);
          _atmoE.set(db.rot[i], db.flutter[i], db.rot[i] * 0.7);
          _atmoQ.setFromEuler(_atmoE);
          _atmoS.set(1, 1, 1);
          _atmoM.compose(_atmoP, _atmoQ, _atmoS);
          debrisMesh.setMatrixAt(i, _atmoM);
          debrisMesh.setColorAt(i, _atmoC.setHex(db.kind[i] ? 0xd8d2c2 : 0x7a7a52));
        }
        debrisMesh.instanceMatrix.needsUpdate = true;
        if (debrisMesh.instanceColor) debrisMesh.instanceColor.needsUpdate = true;
        debrisMesh.visible = debrisMesh.count > 0;
      }
    }
    // Ambient air: light ash, leaves, moths at live lamps, creek mist.
    if (air) {
      if (atmoWaterSrc !== waterRecords) {
        atmoWaterSrc = waterRecords;
        // Real water records only; empty until town loads = no mist, ever.
        try { air.setWaterRecords(waterRecords && waterRecords.length ? waterRecords : null); } catch (e) {}
      }
      atmoEnv.player.x = player.x;
      atmoEnv.player.y = (player.z || 0) + 1.6;
      atmoEnv.player.z = -player.y;
      atmoEnv.progress = progress;
      atmoEnv.weather = wx;
      atmoEnv.dread = atmoDreadOut ? atmoDreadOut.dread : 0;
      air.update(step, atmoEnv);
    }
    // Single grade writer (throttled; every frame while flashing).
    atmoGradeT -= step;
    if (atmoGradeT <= 0 || flash > 0.01) {
      atmoGradeT = 0.12;
      // Century canopy shade: smoothed real tree density at the player.
      // Noir owns its grade, so the lean is bypassed there entirely.
      const noirOn = !!(post && post.isNoir && post.isNoir());
      const canopyTarget = (!noirOn && overgrowth && overgrowth.canopyAt)
        ? overgrowth.canopyAt(player.x, player.y) : 0;
      atmoCanopy += (canopyTarget - atmoCanopy) * Math.min(1, step * 2.2 + 0.18);
      const g = composeGrade({
        progress, zone, wet: wetGrade, dread: atmoDreadOut, flash,
        canopy: atmoCanopy, weather: wxLook || null,
      }, atmoGradeOut);
      scene.fog.color.setHex(g.fog);
      scene.fog.near = g.fogNear;
      scene.fog.far = g.fogFar;
      renderer.toneMappingExposure = g.exposure;
      // S1 variant look writes the light and sky too (one writer per frame):
      // sheet sun/moon path, hemisphere colours, cloud/sky tint.
      sun.color.setHex(g.sun);
      // S5 rain colour/opacity from the variant data, plus wind slant.
      const rl = rainLookFor(g.progress, wxLook || weatherState || null, g.variant);
      atmoRainLook = rl ? { id: rl.id, color: rl.color, opacity: rl.opacity } : null;
      atmoWindBoost = Math.max(0, Math.min(1, (wxLook || wx || {}).windBoost || 0));
      // S6: comic sprite tints follow the variant (storm dust dark, night
      // smoke slate) and rain rings follow the S5 variant rain colour.
      if (comicVfx) {
        comicVfx.setVariant(g.variant);
        comicVfx.setRainLook(atmoRainLook ? atmoRainLook.color : null);
      }
      // S5 wet road (Storm): vertex colours on the existing road paint mesh.
      // Darken + wet seam line follow wetGrade(); no new pass, no puddles.
      const wetW = wetGrade ? wetGrade.wetness : 0;
      if (Math.abs(wetW - roadWetLastW) > 0.02 || (wetW !== roadWetLastW && (wetW <= 0 || wetW >= 1))) {
        roadWetLastW = wetW;
        setRoadWetness(wetW, wetGrade ? wetGrade.roadDarken01 : 0, wetGrade ? wetGrade.roadSeam01 : 0);
      }
      sun.intensity = g.sunI;
      SUN_OFFSET.set(g.sunPos[0], g.sunPos[1], g.sunPos[2]);
      hemi.color.setHex(g.hemiSky);
      hemi.groundColor.setHex(g.hemiGround);
      hemi.intensity = g.hemiI;
      if (sky && sky.material && sky.material.color) sky.material.color.setHex(g.sky);
      if (atmosphere && atmosphere.setVariant) atmosphere.setVariant(g.variant, g);
      // S7 night raid lighting (hatch gate pool/cone/wedge, raider flashlights,
      // boarded-window gaps) + night road vertex colours. Driven by the same
      // night factor (0 in day, 1 at night) so every card hides in daylight.
      tickRaidLights(step, night01);
      // S3 mist: L3/L4 variants close the far town (~200-250 m). Runtime cap
      // only; the variant table numbers stay as tested.
      const mistCap = mistFogFarCap(g.variant);
      if (mistCap && scene.fog.far > mistCap) scene.fog.far = mistCap;
      if (mist) { atmoMistVariant = g.variant; atmoMistFogAmount = g.fogAmount; }
      const hex6 = (v) => '#' + ((v >>> 0) & 0xffffff).toString(16).padStart(6, '0');
      atmoLastLook = {
        id: g.variant, name: g.variantName, phase: g.phase,
        forced: !!atmoForce.variant, progress: +g.progress.toFixed(3),
        fog: hex6(g.fog), fogNear: Math.round(g.fogNear), fogFar: Math.round(scene.fog.far),
        cloudCover: +(g.cloudCover || 0).toFixed(3),
        visibilityM: Math.round(g.visibilityM), fogAmount: +g.fogAmount.toFixed(2),
        exposure: +g.exposure.toFixed(3), sun: hex6(g.sun), sunI: +g.sunI.toFixed(2),
        sunPos: [Math.round(g.sunPos[0]), Math.round(g.sunPos[1]), Math.round(g.sunPos[2])],
        hemiSky: hex6(g.hemiSky), hemiGround: hex6(g.hemiGround), hemiI: +g.hemiI.toFixed(2),
        cloudCover: +g.cloudCover.toFixed(2), cloudNature: g.cloudNature,
        layers: g.layers ? g.layers.slice() : [],
        weights: { mist: +g.weights.mist.toFixed(2), gather: +g.weights.gather.toFixed(2), storm: +g.weights.storm.toFixed(2) },
      };
      // Noir owns its own grade (comic_look STYLES.noir); the filmic
      // patch would crush it (real-screenshot finding).
      if (post && post.setGrade && !(post.isNoir && post.isNoir())) post.setGrade(g.post);
      window.__rsw.grade = {
        phase: g.phase, variant: g.variant, zone, fogFar: Math.round(g.fogFar),
        visibilityM: Math.round(g.visibilityM), canopy: +(g.canopy || 0).toFixed(3),
        exposure: +g.exposure.toFixed(3),
        saturation: +g.post.saturation.toFixed(3),
        vignette: +g.post.vignette.toFixed(3),
      };
    }
  } catch (e) { /* atmosphere is never a requirement */ }
}

// QA probe (S7): raid light cards + night road readback.
window.__rsw.raidLight = () => raidLightLast;
window.__rsw.roadNight = () => roadNightApplied;
window.__rsw.raidEvent = (kind, dayArg) => {
  const raid = survival && survival.nightRaid;
  if (kind === 'start' && raid && raid.start) {
    return !!raid.start(Math.max(4, Number(raidDayNow && raidDayNow()) || 4), { wave: 4 });
  }
  // F7: start the normal night scene for a day: 'night' (auto kind), 'hallow'
  // (night 1 bump), 'shepherd' (deadline night), 'raider'.
  if ((kind === 'night' || kind === 'hallow' || kind === 'shepherd' || kind === 'raider') && raid && raid.start) {
    const day = Math.max(1, Math.round(Number(dayArg) || (raidDayNow && raidDayNow()) || 1));
    const deadlineNight = kind === 'shepherd' ? day : deadlineNightNow();
    return !!raid.start(day, nightSpawnPlan(day, { deadlineNight, ramp: nightProfile(day) }));
  }
  if (kind === 'stop' && raid && raid.cancel) {
    return !!raid.cancel();
  }
  return false;
};
// F7 probes: night kind, dusk line, Shepherd night arming, homestead card, banked line.
window.__rsw.nightKindFor = (day, deadlineNight) => nightKindFor(day === undefined ? raidDayNow() : day, { deadlineNight: deadlineNight === undefined ? deadlineNightNow() : deadlineNight });
window.__rsw.deadlineNight = () => deadlineNightNow();
window.__rsw.duskWarning = (day, opts) => duskWarning(day === undefined ? raidDayNow() : day, { barricaded: homeBarricaded(), lit: homeLit(), deadlineNight: deadlineNightNow(), raidCount: (nightProfile(raidDayNow()).raidCount || 0), ...(opts || {}) });
window.__rsw.armShepherdNight = (day) => {
  const d = Math.max(1, Math.round(Number(day) || (raidDayNow && raidDayNow()) || 1));
  storyState = { ...storyState, hunterDeadline: d, weekExpired: false, weekExpiredDay: 0 };
  persistStory();
  return { deadlineNight: deadlineNightNow(), day: d };
};
window.__rsw.homestead = () => ({ day: survivalDay, flag: !!(survivalProfile.flags && survivalProfile.flags[HOMESTEAD_FLAG]), card: homesteadCard(survivalDay, { shown: !!(survivalProfile.flags && survivalProfile.flags[HOMESTEAD_FLAG]) }) });
window.__rsw.showHomestead = () => showHomesteadCard();
window.__rsw.bankLine = () => bankedLineNow();
// QA/screenshot probe: force phase/weather, read the whole layer back.
window.__rsw.atmosphere = {
  // QA probe (S1): the active variant look, the numbers actually written.
  variant() {
    if (!atmoLastLook) return null;
    return { ...atmoLastLook, sunPos: atmoLastLook.sunPos.slice(), layers: atmoLastLook.layers.slice(), weights: { ...atmoLastLook.weights } };
  },
  variants: () => VARIANT_IDS.slice(),
  // QA probe (S2): the cloud picture actually written to the pool this frame.
  clouds() {
    const d = (atmosphere && atmosphere.debug) ? atmosphere.debug() : null;
    if (!d) return null;
    return {
      variant: d.variant, quality: d.quality,
      cover: d.cloudCover, lookCover: atmoLastLook ? atmoLastLook.cloudCover : null,
      count: d.clouds, nimbus: d.cloudNimbus, cap: d.cloudCap, quads: d.cloudQuads,
      virga: d.cloudVirga, birds: d.cloudBirds, atlas: d.cloudAtlas,
    };
  },
  // QA probe (S3): the mist layer actually drawn this frame.
  mist() {
    if (!mist || !mist.debug) return null;
    const d = mist.debug();
    return {
      variant: d.variant, quality: d.quality,
      layers: d.layers.slice(), activeLayers: d.activeLayers.slice(),
      count: d.count, target: d.target, cap: d.cap, max: d.max,
      alphaMax: +d.alphaMax.toFixed(3), quads: d.quads, cards: d.cards,
      far: d.far, fogFarCap: d.fogFarCap, wake: d.wake,
      color: d.color, texture: d.texture,
      fogFar: scene.fog && scene.fog.far ? Math.round(scene.fog.far) : null,
    };
  },
  force(patch = {}) {
    if ('quality' in patch) {
      atmoForce.quality = patch.quality === null ? null : Math.max(0, Math.min(2, patch.quality | 0));
    }
    if ('variant' in patch) {
      atmoForce.variant = typeof patch.variant === 'string' && VARIANT_IDS.includes(patch.variant)
        ? patch.variant : null;
    }
    if ('progress' in patch) {
      atmoForce.progress = patch.progress === null ? null
        : Math.max(0, Math.min(1, patch.progress));
      if (atmoForce.progress !== null) {
        const names = ['Dawn', 'Noon', 'Golden', 'Dusk', 'Night'];
        const name = names[Math.round(atmoForce.progress * 4)];
        if (typeof applyTimeOfDay === 'function') applyTimeOfDay(name, true);
      }
    }
    if ('weather' in patch) {
      atmoForce.weather = patch.weather === 'clear' ? 'clear' : null;
      // weather:'clear' also stops the rain line layer unless rain is given.
      if (atmoForce.weather === 'clear' && !('rain' in patch)) {
        atmoForce.rain = 0;
        if (window.__rsw.setRainRate) window.__rsw.setRainRate(0);
      }
    }
    if ('rain' in patch) {
      atmoForce.rain = patch.rain === null ? null : Math.max(0, Math.min(1, patch.rain));
      if (window.__rsw.setRainRate) window.__rsw.setRainRate(atmoForce.rain);
    }
    // QA: rate 0 stops new drops, but drops already in the air keep falling
    // for their whole lifetime. Flush them at once so a forced shot is dry.
    if (atmoForce.rain === 0 && rainHook && rainLines) {
      try {
        rainHook.state.activeCount = 0;
        rainLines.visible = false;
        if (rainLines.geometry) rainLines.geometry.setDrawRange(0, 0);
      } catch (e) { /* rain is optional */ }
    }
    if ('storm' in patch) atmoForce.storm = !!patch.storm;
    if (patch.flash && teeth && teeth._armFlash) teeth._armFlash(0);
    // QA: set Storm wetness directly (same wetGrade path a long storm drives).
    if ('wet' in patch && teeth && teeth._setWetness) teeth._setWetness(patch.wet);
    if ('holdQuality' in patch) {
      atmoForce.holdQuality = !!patch.holdQuality;
      if (atmoForce.holdQuality) {
        atmosphereShed = false;
        if (post && post.resetShed) post.resetShed();
        applyVisualQuality();
      }
    }
    atmoGradeT = 0;
    return { ...atmoForce };
  },
  teleport(x, y, h) {
    player.x = x; player.y = y;
    if (Number.isFinite(h)) player.h = h;
    player.v = 0; player.z = groundHeight(x, y);
    // Snap the chase camera too (QA teleports would otherwise lerp
    // through the ground on slow GPUs).
    snapChaseCamera();
    return { x: player.x, y: player.y, h: player.h };
  },
  compareSpot(n) {
    if (typeof compareSpot !== 'function') return false;
    compare.index = Math.max(0, (n | 0) - 1);
    compareSpot();
    return compare.spot ? compare.spot.name : true;
  },
  leaveCompare() { if (typeof leaveCompare === 'function') leaveCompare(); return true; },
    setNoir(on) { const r = post && post.setNoir ? post.setNoir(!!on) : false; if (typeof refreshNoirBtn === 'function') refreshNoirBtn(); return r; },
    setGraphicBlack(level) { const r = graphicBlack && graphicBlack.setLevel ? graphicBlack.setLevel(level) : null; if (typeof refreshGbBtn === 'function') refreshGbBtn(); return r; },
  debug: () => ({
    force: { ...atmoForce },
    grade: window.__rsw.grade || null,
    dread: atmoDreadOut ? { dread: +atmoDreadOut.dread.toFixed(3), band: atmoDreadOut.band } : null,
    air: air ? air.debug() : null,
    teeth: teeth ? teeth.state() : null,
    rain: rainHook ? { ...rainHook.summary(), look: atmoRainLook ? { ...atmoRainLook } : null } : null,
    shaft: rainShaft ? rainShaft.debug() : null,
    roadWet: roadWetApplied,
    noir: post && post.debug ? post.debug() : null,
    shed: typeof atmosphereShed !== 'undefined' ? atmosphereShed : null,
    quality: window.__rsw.visualQuality,
    pixelRatio: renderer.getPixelRatio(),
  }),
};


function resize() {
  const w = window.innerWidth;
  const h = window.innerHeight;
  renderer.setSize(w, h, false);
  if (post) post.setSize(w, h);
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
}
window.addEventListener('resize', resize);
resize();

// ------------------------------------------------- the Blender-frame kit ----

// Blender local frame: +X forward, Y left, Z up. Three: X forward, Y up, Z right.
const to3 = (x, y, z) => [x, z, -y];

function unit(v) {
  const l = Math.hypot(v[0], v[1], v[2]) || 1e-9;
  return [v[0] / l, v[1] / l, v[2] / l];
}
function cross(a, b) {
  return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
}

// Triangles grouped by colour, so one vehicle is a handful of meshes.
class Kit {
  constructor() { this.parts = new Map(); }
  add(colour, x, y, z) {
    let a = this.parts.get(colour);
    if (!a) { a = []; this.parts.set(colour, a); }
    a.push(x, y, z);
  }
  tri(colour, p0, p1, p2) {
    this.add(colour, p0[0], p0[1], p0[2]);
    this.add(colour, p1[0], p1[1], p1[2]);
    this.add(colour, p2[0], p2[1], p2[2]);
  }
  quad(colour, p0, p1, p2, p3) {
    this.tri(colour, p0, p1, p2);
    this.tri(colour, p0, p2, p3);
  }
  build(roughness) {
    const group = new THREE.Group();
    for (const [colour, arr] of this.parts) {
      const geo = new THREE.BufferGeometry();
      geo.setAttribute('position', new THREE.Float32BufferAttribute(arr, 3));
      geo.computeVertexNormals();
      const mat = new THREE.MeshStandardMaterial({
        color: new THREE.Color(colour),
        roughness: roughness === undefined ? 0.72 : roughness,
        metalness: 0.08,
        side: THREE.DoubleSide,
      });
      const mesh = new THREE.Mesh(geo, mat);
      mesh.castShadow = true;
      mesh.receiveShadow = true;
      group.add(mesh);
    }
    return group;
  }
}

// Extruded XZ side profile across Y with per-point half-widths, as vehicles.py.
function extrude(kit, colour, profile, widths) {
  const n = profile.length;
  const ring = [];
  for (const side of [-1, 1]) {
    for (let i = 0; i < n; i++) {
      ring.push(to3(profile[i][0], side * widths[i], profile[i][1]));
    }
  }
  for (let i = 0; i < n; i++) {
    const j = (i + 1) % n;
    kit.quad(colour, ring[i], ring[n + i], ring[n + j], ring[j]);
  }
  for (const end of [0, 1]) {
    let cx = 0, cz = 0;
    for (let k = 0; k < n; k++) { cx += profile[k][0]; cz += profile[k][1]; }
    cx /= n; cz /= n;
    const off = end * n;
    const sy = end === 0 ? -widths[0] : widths[0];
    const centre = to3(cx, sy, cz);
    for (let i = 0; i < n; i++) {
      const j = (i + 1) % n;
      if (end === 0) kit.tri(colour, centre, ring[j], ring[i]);
      else kit.tri(colour, centre, ring[n + i], ring[n + j]);
    }
  }
}

// Cylinder wheel (axis Y), tire tread, dark annulus and chrome hub disc, as vehicles.py.
function wheelAt(kit, colourTire, colourHub, cx, cy, cz, radius, width) {
  const seg = 14;
  const ring = [[], []];
  for (let s = 0; s < 2; s++) {
    const side = s === 0 ? -1 : 1;
    for (let k = 0; k < seg; k++) {
      const a = 2 * Math.PI * k / seg;
      ring[s].push(to3(cx + radius * Math.cos(a), cy + side * width / 2, cz + radius * Math.sin(a)));
    }
  }
  for (let k = 0; k < seg; k++) {
    const j = (k + 1) % seg;
    kit.quad(colourTire, ring[0][k], ring[1][k], ring[1][j], ring[0][j]);
  }
  for (let s = 0; s < 2; s++) {
    const sy = s === 0 ? cy - width / 2 : cy + width / 2;
    const inner = [];
    for (let k = 0; k < seg; k++) {
      const a = 2 * Math.PI * k / seg;
      inner.push(to3(cx + 0.52 * radius * Math.cos(a), sy, cz + 0.52 * radius * Math.sin(a)));
    }
    const hub = to3(cx, sy, cz);
    for (let k = 0; k < seg; k++) {
      const j = (k + 1) % seg;
      if (s === 0) {
        kit.quad(colourTire, ring[0][k], ring[0][j], inner[j], inner[k]);
        kit.tri(colourHub, hub, inner[j], inner[k]);
      } else {
        kit.quad(colourTire, ring[1][k], inner[k], inner[j], ring[1][j]);
        kit.tri(colourHub, hub, inner[k], inner[j]);
      }
    }
  }
}

// Round capped tube, as player_transport.py: frame tubes, limbs, axles.
function tube(kit, colour, p0, p1, radius, sides) {
  const n = sides || 8;
  const d = unit([p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]]);
  const ref = Math.abs(d[2]) < 0.95 ? [0, 0, 1] : [0, 1, 0];
  const u = unit(cross(d, ref));
  const v = cross(d, u);
  const rings = [];
  for (const end of [p0, p1]) {
    const pts = [];
    for (let k = 0; k < n; k++) {
      const a = 2 * Math.PI * k / n;
      const c = radius * Math.cos(a);
      const s = radius * Math.sin(a);
      pts.push(to3(end[0] + c * u[0] + s * v[0],
                   end[1] + c * u[1] + s * v[1],
                   end[2] + c * u[2] + s * v[2]));
    }
    rings.push(pts);
  }
  for (let k = 0; k < n; k++) {
    const j = (k + 1) % n;
    kit.quad(colour, rings[0][k], rings[0][j], rings[1][j], rings[1][k]);
  }
  const c0 = to3(p0[0], p0[1], p0[2]);
  const c1 = to3(p1[0], p1[1], p1[2]);
  for (let k = 0; k < n; k++) {
    const j = (k + 1) % n;
    kit.tri(colour, c0, rings[0][j], rings[0][k]);
    kit.tri(colour, c1, rings[1][k], rings[1][j]);
  }
}

// Low-poly latitude/longitude ball: heads, hands, knees, cap crowns.
function ball(kit, colour, c, radius, seg, rings) {
  const cols = seg || 8;
  const rows = [];
  for (let i = 1; i < (rings || 5); i++) {
    const th = Math.PI * i / (rings || 5);
    const rr = radius * Math.sin(th);
    const zz = c[2] + radius * Math.cos(th);
    const row = [];
    for (let k = 0; k < cols; k++) {
      const ph = 2 * Math.PI * k / cols;
      row.push(to3(c[0] + rr * Math.cos(ph), c[1] + rr * Math.sin(ph), zz));
    }
    rows.push(row);
  }
  const top = to3(c[0], c[1], c[2] + radius);
  const bot = to3(c[0], c[1], c[2] - radius);
  for (let k = 0; k < cols; k++) {
    const j = (k + 1) % cols;
    kit.tri(colour, top, rows[0][k], rows[0][j]);
  }
  for (let i = 0; i < rows.length - 1; i++) {
    for (let k = 0; k < cols; k++) {
      const j = (k + 1) % cols;
      kit.quad(colour, rows[i][k], rows[i + 1][k], rows[i + 1][j], rows[i][j]);
    }
  }
  const last = rows[rows.length - 1];
  for (let k = 0; k < cols; k++) {
    const j = (k + 1) % cols;
    kit.tri(colour, bot, last[j], last[k]);
  }
}

// Axis-aligned box: centre and full sizes, as skate_kit._add_box.
function box(kit, colour, cx, cy, cz, sx, sy, sz) {
  const hx = sx / 2, hy = sy / 2, hz = sz / 2;
  const P = (x, y, z) => to3(cx + x * hx, cy + y * hy, cz + z * hz);
  const p = [];
  for (const z of [-1, 1]) {
    for (const y of [-1, 1]) {
      for (const x of [-1, 1]) p.push(P(x, y, z));
    }
  }
  // p order: z=-1: (-,-) (+,-) (-,+) (+,+) then z=+1 the same.
  kit.quad(colour, p[0], p[1], p[3], p[2]);
  kit.quad(colour, p[4], p[5], p[7], p[6]);
  kit.quad(colour, p[0], p[1], p[5], p[4]);
  kit.quad(colour, p[2], p[3], p[7], p[6]);
  kit.quad(colour, p[0], p[2], p[6], p[4]);
  kit.quad(colour, p[1], p[3], p[7], p[5]);
}

// ------------------------------------------------------- the player kit -----

function skateboardKit(kit) {
  // 0.88 m street deck with kicked nose and tail, from player_transport.py.
  const profile = [[-0.44, 0.12], [-0.36, 0.075], [0.36, 0.075], [0.44, 0.12],
                   [0.36, 0.105], [-0.36, 0.105]];
  const widths = [0.05, 0.09, 0.10, 0.05, 0.10, 0.10];
  extrude(kit, MAT.deck, profile, widths);
  box(kit, MAT.grip, 0.0, 0.0, 0.105, 0.72, 0.19, 0.002);
  for (const sx of [-0.25, 0.25]) {
    box(kit, MAT.truck, sx, 0.0, 0.058, 0.10, 0.20, 0.017);
    box(kit, MAT.truck, sx, 0.0, 0.030, 0.05, 0.18, 0.028);
    tube(kit, MAT.chrome, [sx, -0.12, 0.027], [sx, 0.12, 0.027], 0.007);
  }
}

function bicycleKit(kit) {
  // 1.72 m cruiser, 26 in wheels, diamond frame with riser bars.
  const radius = 0.34;
  const rear = [-0.52, 0.0, radius];
  const front = [0.52, 0.0, radius];
  const bb = [-0.02, 0.0, 0.30];
  const seatTop = [-0.20, 0.0, 0.92];
  const headLow = [0.42, 0.0, 0.90];
  const headTop = [0.40, 0.0, 1.02];

  tube(kit, MAT.frame, bb, seatTop, 0.017);
  tube(kit, MAT.frame, seatTop, headTop, 0.017);
  tube(kit, MAT.frame, bb, headLow, 0.019);
  tube(kit, MAT.frame, headTop, headLow, 0.024);
  for (const sy of [-0.04, 0.04]) {
    tube(kit, MAT.frame, [bb[0], sy, bb[2]], [rear[0], sy, rear[2]], 0.016);
    tube(kit, MAT.frame, [seatTop[0], sy, 0.88], [rear[0], sy, rear[2]], 0.014);
    tube(kit, MAT.frame, [headLow[0], sy, headLow[2]], [front[0], sy, front[2]], 0.016);
  }
  tube(kit, MAT.chrome, [rear[0], -0.04, rear[2]], [rear[0], 0.04, rear[2]], 0.012);
  tube(kit, MAT.chrome, [front[0], -0.04, front[2]], [front[0], 0.04, front[2]], 0.012);

  tube(kit, MAT.chrome, headTop, [0.42, 0.0, 1.12], 0.018);
  tube(kit, MAT.chrome, [0.42, -0.30, 1.12], [0.42, 0.30, 1.12], 0.014);
  for (const sy of [-1, 1]) {
    tube(kit, MAT.dark, [0.42, sy * 0.22, 1.12], [0.42, sy * 0.31, 1.12], 0.022);
  }
  box(kit, MAT.seat, seatTop[0], 0.0, seatTop[2], 0.26, 0.11, 0.05);

  tube(kit, MAT.chrome, [bb[0], -0.10, bb[2]], [bb[0], 0.10, bb[2]], 0.014);
  tube(kit, MAT.dark, [bb[0], 0.10, bb[2]], [0.15, 0.12, bb[2]], 0.012);
  tube(kit, MAT.dark, [bb[0], -0.10, bb[2]], [-0.19, -0.12, bb[2]], 0.012);
  box(kit, MAT.dark, 0.15, 0.12, 0.29, 0.10, 0.12, 0.02);
  box(kit, MAT.dark, -0.19, -0.12, 0.29, 0.10, 0.12, 0.02);
}

// Joint positions per pose, straight from player_transport._RIDER_POSES.
const RIDER_POSES = {
  skate: {
    hip: [0.0, 0.0, 0.98], chest: [0.0, 0.0, 1.40], head: [0.0, 0.0, 1.56],
    shoulder: { 1: [0.0, 0.20, 1.36], '-1': [0.0, -0.20, 1.36] },
    elbow: { 1: [0.08, 0.32, 1.16], '-1': [0.08, -0.32, 1.16] },
    hand: { 1: [0.14, 0.36, 1.00], '-1': [0.14, -0.36, 1.00] },
    hipSide: { 1: [0.0, 0.10, 0.98], '-1': [0.0, -0.10, 0.98] },
    knee: { 1: [0.08, 0.11, 0.58], '-1': [0.08, -0.11, 0.58] },
    ankle: { 1: [0.02, 0.11, 0.20], '-1': [0.02, -0.11, 0.20] },
    footZ: 0.13,
  },
  bike: {
    hip: [-0.16, 0.0, 1.02], chest: [0.08, 0.0, 1.34], head: [0.16, 0.0, 1.50],
    shoulder: { 1: [0.06, 0.20, 1.30], '-1': [0.06, -0.20, 1.30] },
    elbow: { 1: [0.26, 0.22, 1.16], '-1': [0.26, -0.22, 1.16] },
    hand: { 1: [0.40, 0.26, 1.10], '-1': [0.40, -0.26, 1.10] },
    hipSide: { 1: [-0.16, 0.10, 1.02], '-1': [-0.16, -0.10, 1.02] },
    knee: { 1: [0.10, 0.12, 0.72], '-1': [0.00, -0.12, 0.72] },
    ankle: { 1: [0.15, 0.12, 0.40], '-1': [-0.19, -0.12, 0.40] },
    footZ: 0.33,
  },
};

function riderKit(pose, kit) {
  const p = RIDER_POSES[pose];
  const hip = p.hip, chest = p.chest, head = p.head;

  tube(kit, MAT.jeans, p.hipSide[1], p.hipSide['-1'], 0.12);
  tube(kit, MAT.hoodie, hip, chest, 0.16);
  tube(kit, MAT.hoodie, p.shoulder[1], p.shoulder['-1'], 0.07);
  tube(kit, MAT.skin, chest, [head[0], head[1], head[2] - 0.12], 0.05);
  ball(kit, MAT.skin, head, 0.11);
  ball(kit, MAT.cap, [head[0] - 0.02, head[1], head[2] + 0.035], 0.118);
  box(kit, MAT.cap, head[0] + 0.07, head[1], head[2] + 0.05, 0.09, 0.16, 0.015);

  for (const side of [1, -1]) {
    const key = String(side);
    const sh = p.shoulder[key], el = p.elbow[key], hd = p.hand[key];
    tube(kit, MAT.hoodie, sh, el, 0.055);
    tube(kit, MAT.hoodie, el, hd, 0.05);
    ball(kit, MAT.skin, hd, 0.055, 6, 4);

    const hs = p.hipSide[key], kn = p.knee[key], an = p.ankle[key];
    tube(kit, MAT.jeans, hs, kn, 0.085);
    tube(kit, MAT.jeans, kn, an, 0.07);
    ball(kit, MAT.jeans, kn, 0.075);
    tube(kit, MAT.shoe, [an[0] - 0.06, an[1], p.footZ], [an[0] + 0.12, an[1], p.footZ], 0.045);
  }
}

function sedanKit(kit) {
  // Camry-class sedan, 4.9 x 1.85 x 1.44 m, from vehicles.build_sedan.
  const lower = [[2.45, 0.22], [2.47, 0.52], [2.30, 0.68], [1.30, 0.78],
                 [-1.60, 0.76], [-2.30, 0.68], [-2.47, 0.52], [-2.45, 0.22],
                 [-2.30, 0.18], [-1.86, 0.18], [-1.74, 0.46], [-1.50, 0.58],
                 [-1.26, 0.46], [-1.14, 0.18], [1.14, 0.18], [1.26, 0.46],
                 [1.50, 0.58], [1.74, 0.46], [1.86, 0.18], [2.30, 0.18]];
  const widths = [0.84, 0.92, 0.90, 0.88, 0.88, 0.90, 0.92, 0.84, 0.80, 0.80,
                  0.80, 0.80, 0.80, 0.80, 0.80, 0.80, 0.80, 0.80, 0.80, 0.80];
  extrude(kit, MAT.body, lower, widths);

  const cabin = [[1.35, 0.78], [0.95, 1.22], [0.45, 1.42], [-0.45, 1.38],
                 [-0.88, 1.12], [-1.15, 0.76]];
  extrude(kit, MAT.glass, cabin, [0.80, 0.70, 0.66, 0.66, 0.70, 0.80]);

  for (const px of [-0.45, 0.45]) {
    for (const sy of [-1, 1]) {
      box(kit, MAT.body, px, sy * 0.70, 1.02, 0.09, 0.07, 0.38);
    }
  }
  box(kit, MAT.body, 0.0, 0.0, 1.40, 1.05, 1.30, 0.07);
  for (const sy of [-1, 1]) {
    box(kit, MAT.body, 0.98, sy * 0.84, 1.08, 0.08, 0.12, 0.12);
  }

  const hl = 2.45, width = 1.85;
  box(kit, MAT.dark, hl - 0.02, 0.0, 0.34, 0.16, width * 0.92, 0.20);
  box(kit, MAT.dark, -hl + 0.02, 0.0, 0.34, 0.16, width * 0.92, 0.20);
  box(kit, MAT.dark, hl + 0.03, 0.0, 0.58, 0.06, width * 0.45, 0.20);
  for (const sy of [-1, 1]) {
    box(kit, MAT.chrome, hl + 0.02, sy * width * 0.30, 0.60, 0.06, width * 0.24, 0.15);
    box(kit, MAT.dark, -hl - 0.02, sy * width * 0.30, 0.62, 0.06, width * 0.24, 0.14);
  }
}

// ---------------------------------------------------------- the car kits ----

// Crew-cab pickup, 5.9 x 2.02 x 1.90 m, from vehicles.build_pickup: open bed
// behind the cab, body-color bed walls and tailgate.
function pickupKit(kit) {
  const lower = [[2.97, 0.38], [2.90, 0.75], [2.35, 0.92], [1.55, 1.02],
                 [-0.60, 1.05], [-2.80, 1.02], [-2.97, 0.85], [-2.95, 0.30],
                 [-2.80, 0.24], [-2.32, 0.24], [-2.18, 0.52], [-1.85, 0.62],
                 [-1.52, 0.52], [-1.38, 0.24], [1.38, 0.24], [1.52, 0.52],
                 [1.85, 0.62], [2.18, 0.52], [2.32, 0.24], [2.80, 0.24]];
  const widths = [0.94, 1.0, 1.01, 1.0, 1.0, 1.0, 1.0, 0.94,
                  0.90, 0.90, 0.90, 0.90, 0.90, 0.90, 0.90, 0.90, 0.90, 0.90, 0.90, 0.90];
  extrude(kit, MAT.body, lower, widths);

  const cab = [[2.25, 1.02], [2.05, 1.55], [1.85, 1.85], [0.75, 1.82],
               [0.35, 1.55], [0.15, 1.02]];
  extrude(kit, MAT.glass, cab, [0.92, 0.84, 0.80, 0.80, 0.84, 0.92]);
  for (const px of [0.95, 1.70]) {
    for (const sy of [-1, 1]) box(kit, MAT.body, px, sy * 0.84, 1.38, 0.10, 0.07, 0.42);
  }
  box(kit, MAT.body, 1.30, 0.0, 1.83, 1.15, 1.58, 0.07);
  for (const sy of [-1, 1]) box(kit, MAT.body, 2.02, sy * 0.94, 1.48, 0.08, 0.12, 0.13);

  // Open bed: dark floor, body-color walls and tailgate.
  box(kit, MAT.dark, -1.42, 0.0, 1.03, 2.85, 1.62, 0.06);
  for (const sy of [-1, 1]) box(kit, MAT.body, -1.42, sy * 0.93, 1.20, 2.95, 0.09, 0.40);
  box(kit, MAT.body, -2.92, 0.0, 1.20, 0.09, 1.86, 0.40);

  const hl = 2.95, width = 2.02;
  box(kit, MAT.dark, hl - 0.02, 0.0, 0.34, 0.16, width * 0.92, 0.20);
  box(kit, MAT.dark, -hl + 0.02, 0.0, 0.34, 0.16, width * 0.92, 0.20);
  box(kit, MAT.dark, hl + 0.03, 0.0, 0.58, 0.06, width * 0.45, 0.20);
  for (const sy of [-1, 1]) {
    box(kit, MAT.chrome, hl + 0.02, sy * width * 0.30, 0.60, 0.06, width * 0.24, 0.15);
    box(kit, MAT.dark, -hl - 0.02, sy * width * 0.30, 0.62, 0.06, width * 0.24, 0.14);
  }
}

// Full-size SUV, 5.2 x 2.05 x 1.90 m, from vehicles.build_suv: long glasshouse.
function suvKit(kit) {
  const lower = [[2.60, 0.32], [2.58, 0.62], [2.30, 0.95], [1.60, 1.10],
                 [-2.45, 1.08], [-2.62, 0.95], [-2.60, 0.25], [-2.40, 0.20],
                 [-2.15, 0.20], [-2.02, 0.46], [-1.70, 0.56], [-1.38, 0.46],
                 [-1.25, 0.20], [1.25, 0.20], [1.38, 0.46], [1.70, 0.56],
                 [2.02, 0.46], [2.15, 0.20], [2.40, 0.20]];
  const widths = [0.95, 1.02, 1.0, 0.99, 0.99, 1.02, 0.95,
                  0.90, 0.90, 0.90, 0.90, 0.90, 0.90, 0.90, 0.90, 0.90, 0.90, 0.90, 0.90];
  extrude(kit, MAT.body, lower, widths);

  const glass = [[2.35, 1.10], [2.05, 1.45], [1.55, 1.82], [-1.95, 1.80],
                 [-2.30, 1.62], [-2.35, 1.08]];
  extrude(kit, MAT.glass, glass, [0.92, 0.84, 0.82, 0.82, 0.86, 0.92]);
  for (const px of [-1.20, 0.20, 1.50]) {
    for (const sy of [-1, 1]) box(kit, MAT.body, px, sy * 0.84, 1.42, 0.10, 0.07, 0.38);
  }
  box(kit, MAT.body, -0.20, 0.0, 1.81, 3.60, 1.62, 0.07);
  for (const sy of [-1, 1]) box(kit, MAT.body, 1.98, sy * 0.94, 1.45, 0.08, 0.12, 0.13);

  const hl = 2.60, width = 2.05;
  box(kit, MAT.dark, hl - 0.02, 0.0, 0.34, 0.16, width * 0.92, 0.20);
  box(kit, MAT.dark, -hl + 0.02, 0.0, 0.34, 0.16, width * 0.92, 0.20);
  box(kit, MAT.dark, hl + 0.03, 0.0, 0.58, 0.06, width * 0.45, 0.20);
  for (const sy of [-1, 1]) {
    box(kit, MAT.chrome, hl + 0.02, sy * width * 0.30, 0.60, 0.06, width * 0.24, 0.15);
    box(kit, MAT.dark, -hl - 0.02, sy * width * 0.30, 0.62, 0.06, width * 0.24, 0.14);
  }
}

// Axles, wheels and rear-light position per drivable car, from vehicles._wheels.
const CAR_SPECS = {
  car:    { kit: sedanKit,  axleX: 1.50, trackY: 0.80, radius: 0.33, width: 0.24,
            hl: 2.45, bodyW: 1.85 },
  pickup: { kit: pickupKit, axleX: 1.85, trackY: 0.86, radius: 0.40, width: 0.28,
            hl: 2.95, bodyW: 2.02 },
  suv:    { kit: suvKit,    axleX: 1.70, trackY: 0.88, radius: 0.38, width: 0.27,
            hl: 2.60, bodyW: 2.05 },
};

// --------------------------------------------------------------- the rigs ---

// One spinning wheel: its own group so it turns about the axle (three +Z).
function spinningWheel(radius, width, tire, hub, spokes) {
  const kit = new Kit();
  wheelAt(kit, tire, hub, 0, 0, 0, radius, width);
  if (spokes) {
    for (const sy of [-width * 0.45, width * 0.45]) {
      for (let k = 0; k < 12; k++) {
        const a = 2 * Math.PI * k / 12;
        tube(kit, hub, [0, sy, 0],
             [radius * 0.88 * Math.cos(a), sy, radius * 0.88 * Math.sin(a)], 0.004, 4);
      }
    }
  }
  return { group: kit.build(0.62), radius };
}

// Thadberry crest (crescent moon with a tree, Annie's paint) on the deck
// underside: one small canvas texture, no preload, 2 triangles.
let crestPlaneTpl = null;
function thadberryCrestPlane() {
  if (!crestPlaneTpl) {
    const cv = document.createElement('canvas'); cv.width = 256; cv.height = 96;
    const g = cv.getContext('2d');
    g.fillStyle = '#8a3b26'; g.fillRect(0, 0, 256, 96);
    g.fillStyle = '#e8d9a8';
    g.beginPath(); g.arc(128, 48, 34, 0, Math.PI * 2); g.fill();
    g.fillStyle = '#8a3b26';
    g.beginPath(); g.arc(142, 40, 30, 0, Math.PI * 2); g.fill();
    g.strokeStyle = '#5d7d4a'; g.lineWidth = 5; g.lineCap = 'round';
    g.beginPath(); g.moveTo(118, 82); g.lineTo(118, 52);
    g.moveTo(118, 62); g.lineTo(106, 50); g.moveTo(118, 58); g.lineTo(130, 46);
    g.stroke();
    g.fillStyle = '#7fae6d';
    for (const [x, y, r] of [[106, 44, 10], [130, 40, 11], [118, 32, 12]]) {
      g.beginPath(); g.arc(x, y, r, 0, Math.PI * 2); g.fill();
    }
    const tex = new THREE.CanvasTexture(cv);
    crestPlaneTpl = new THREE.Mesh(
      new THREE.PlaneGeometry(0.52, 0.17),
      new THREE.MeshBasicMaterial({ map: tex, side: THREE.DoubleSide }));
    crestPlaneTpl.rotation.x = Math.PI / 2; // face down, deck underside
    crestPlaneTpl.position.set(0, 0.068, 0);
    crestPlaneTpl.name = 'thadberry-crest';
  }
  return crestPlaneTpl.clone();
}

function makeRig(type) {
  const root = new THREE.Group();
  const lean = new THREE.Group();
  root.add(lean);
  const wheels = [];
  const steerWheels = [];
  const brakeLights = [];
  let deck = null;
  let board = null; // skate board subgroup (board + wheels, not the rider)
  let rider = null;
  let cranks = null;

  const addWheel = (parent, x, y, z, radius, width, tire, hub, spokes, steer) => {
    const w = spinningWheel(radius, width, tire, hub, spokes);
    w.group.position.set(...to3(x, y, z));
    parent.add(w.group);
    wheels.push(w);
    if (steer) steerWheels.push(w);
  };

  if (type === 'walk') {
    // Procedural fallback for on foot: the standing rider only, no deck/bike/car.
    // Replaced by the rider GLB rig in initPlayerVehicles when the assets load.
    rider = new THREE.Group();
    const riderBuf = new Kit();
    riderKit('skate', riderBuf);
    rider.add(riderBuf.build(0.9));
    rider.position.y = -0.09; // plant the fallback's soles on the ground
    lean.add(rider);
  } else if (type === 'skate') {
    // The deck and the rider on it tilt for a carve and an ollie; the wheels
    // belong to the deck, so they tilt with it instead of floating.
    deck = new THREE.Group();
    lean.add(deck);
    board = new THREE.Group();
    deck.add(board);
    const kit = new Kit();
    skateboardKit(kit);
    board.add(kit.build(0.55));
    board.add(thadberryCrestPlane());
    rider = new THREE.Group();
    const riderBuf = new Kit();
    riderKit('skate', riderBuf);
    rider.add(riderBuf.build(0.9));
    deck.add(rider);
    for (const sx of [-0.25, 0.25]) {
      for (const sy of [-0.11, 0.11]) {
        addWheel(board, sx, sy, 0.027, 0.027, 0.032, MAT.tire, MAT.hub, false, false);
      }
    }
  } else if (type === 'bike') {
    const kit = new Kit();
    bicycleKit(kit);
    lean.add(kit.build(0.6));
    rider = new THREE.Group();
    const riderBuf = new Kit();
    riderKit('bike', riderBuf);
    rider.add(riderBuf.build(0.9));
    lean.add(rider);
    // Cranks and pedals turn about the bottom bracket with the wheels.
    cranks = new THREE.Group();
    cranks.position.set(...to3(-0.02, 0.0, 0.30));
    lean.add(cranks);
    const crankKit = new Kit();
    tube(crankKit, MAT.chrome, [0, -0.10, 0], [0, 0.10, 0], 0.014);
    tube(crankKit, MAT.dark, [0, 0.10, 0], [0.17, 0.12, 0], 0.012);
    box(crankKit, MAT.dark, 0.17, 0.12, -0.01, 0.10, 0.12, 0.02);
    tube(crankKit, MAT.dark, [0, -0.10, 0], [-0.17, -0.12, 0], 0.012);
    box(crankKit, MAT.dark, -0.17, -0.12, -0.01, 0.10, 0.12, 0.02);
    cranks.add(crankKit.build(0.6));
    addWheel(lean, -0.52, 0, 0.34, 0.34, 0.05, MAT.tire, MAT.chrome, true, false);
    addWheel(lean, 0.52, 0, 0.34, 0.34, 0.05, MAT.tire, MAT.chrome, true, false);
  } else {
    const spec = CAR_SPECS[type] || CAR_SPECS.car;
    const kit = new Kit();
    spec.kit(kit);
    lean.add(kit.build(0.45));
    for (const sx of [spec.axleX, -spec.axleX]) {
      for (const sy of [-spec.trackY, spec.trackY]) {
        addWheel(lean, sx, sy, spec.radius, spec.radius, spec.width,
                 MAT.tire, MAT.chrome, false, sx > 0);
      }
    }
    // Brake lights: two red lenses at the tail, lit only while braking.
    const lensGeo = new THREE.BoxGeometry(0.05, 0.20, 0.11);
    for (const sy of [-1, 1]) {
      const lens = new THREE.Mesh(lensGeo, new THREE.MeshBasicMaterial({ color: '#ff3a26' }));
      lens.position.set(...to3(-spec.hl - 0.02, sy * spec.bodyW * 0.30, 0.62));
      lens.visible = false;
      lean.add(lens);
      brakeLights.push(lens);
    }
  }

  root.visible = false;
  scene.add(root);
  return { root, lean, wheels, steerWheels, brakeLights, deck, board, rider, cranks };
}

const rigs = {
  walk: makeRig('walk'),
  skate: makeRig('skate'),
  bike: makeRig('bike'),
  car: makeRig('car'),
  pickup: makeRig('pickup'),
  suv: makeRig('suv'),
};

// ------------------------------------ the Blender player + vehicles (GLB) ---
// Built in Blender, exported plain glTF: forward is -Z in three (front wheels /
// headlights sit at -Z), up is +Y, axle is X. The rig frame is +X forward,
// +Y up, +Z right, so a holder yaw of -PI/2 maps GLB -Z onto rig +X (and GLB
// +X onto rig +Z). Verified in the headless screenshots (see task report).
const GLB_YAW_TO_RIG = -Math.PI / 2;
const PLAYER_VEH_FILES = {
  skate: 'assets/player/vehicles/skateboard.glb',
  bike: 'assets/player/vehicles/bicycle.glb',
  car: 'assets/player/vehicles/sedan.glb',
  pickup: 'assets/player/vehicles/pickup.glb',
  suv: 'assets/player/vehicles/suv.glb',
  police: 'assets/player/vehicles/sedan_police.glb',
  taxi: 'assets/player/vehicles/sedan_taxi.glb',
  farm: 'assets/player/vehicles/pickup_farm.glb',
  trail: 'assets/player/vehicles/suv_trail.glb',
  longboard: 'assets/player/vehicles/longboard.glb',
  ebike: 'assets/player/vehicles/ebike.glb',
  atv: 'assets/player/vehicles/atv.glb',
};
// Variants reuse their base radius via the rigCat fallback in makeGlbRig;
// new types carry their measured GLB wheel radius.
const GLB_WHEEL_RADIUS = { skate: 0.027, bike: 0.34, car: 0.33, pickup: 0.40, suv: 0.38,
                           longboard: 0.035, ebike: 0.33, atv: 0.28 };
// Every player rig initPlayerVehicles replaces with a GLB build. `walk` has no
// vehicle GLB: it reuses the current rider template and drops the vehicle mesh.
const PLAYER_RIG_TYPES = [...Object.keys(PLAYER_VEH_FILES), 'walk'];
// Rider-root offsets in vehicle glTF coords [x, y, z], from the clip hips
// translations: BikePedal hips y~0.57,z-0.04 -> saddle (y~0.97,z~0.30) puts
// hips at y~1.03; CarDrive hips y0.50,z0.03 -> seat hip point per car below
// (driver side x<0); skate feet-origin on the deck top (y~0.095). The bike
// offset sits forward/down of the saddle-centre solve (hips on the saddle
// nose): the clip's hands then reach the grips and its feet orbit the
// bottom bracket instead of floating behind/above the bars and cranks.
const GLB_RIDER_OFFSET = {
  walk: [0, 0, 0], // feet are the rig origin: no deck or seat to clear
  skate: [0, 0.095, 0],
  bike: [0, 0.39, 0.19],
  // Seat heights trimmed per body so the head top (cap) clears the cabin roof
  // inner surface with a real gap (see the rider alignment PR numbers):
  // sedan headliner 1.368 -> head top 1.310 (0.058 gap),
  // taxi roof panel underside 1.407 -> head top 1.350 (0.057 gap),
  // police roof inner 1.393 -> head top 1.330 (0.063 gap).
  car: [-0.35, -0.08, -0.35],
  pickup: [-0.38, 0.28, -1.03],
  // The SUV offset sits 0.35 m back (not -0.93): the old value parked the
  // driver at the windshield base with the head above the cowl; at z -0.35 the
  // head is under the cabin roof (1.815) with a 0.146 m gap.
  suv: [-0.38, 0.28, -0.35],
  // Variants: identical seats to their base type.
  police: [-0.35, -0.06, -0.35],
  taxi: [-0.35, -0.04, -0.35],
  farm: [-0.38, 0.28, -1.03],
  trail: [-0.38, 0.28, -0.93],
  // Longboard deck top y=0.128 in its GLB (skateboard 0.120 at offset 0.095).
  longboard: [0, 0.103, 0],
  // E-bike saddle/cranks match the bicycle GLB (saddle y 0.912-0.972).
  ebike: [0, 0.39, 0.19],
  // ATV single seat centred (mesh x ±0.26, cushion y~0.68, z centre ~0.20):
  // hips land at y~0.80, z~0.20 with the CarDrive clip's local hips offset.
  atv: [0, 0.30, 0.17],
};
// Procedural fallback rigs for variant/new types (category builds), replaced
// by their GLB rig in initPlayerVehicles when the template loads.
for (const t of Object.keys(PLAYER_VEH_FILES)) {
  if (!rigs[t]) rigs[t] = makeRig(rigCat(t));
}
// BikePedal is one pedal rev per 2 s loop; update() turns the procedural
// cranks at 0.6*v/0.34 rad/s, so match the clip to that: timeScale =
// 0.6*v/(0.34*pi) (effective gear wheel/crank = 1/0.6 ~= 1.67).
const BIKE_TS_PER_V = 0.6 / (0.34 * Math.PI);
// rig.cranks.rotation.z base: the BikePedal clip's foot ring is centred 0.11 m
// ahead of the bottom bracket and reaches only ~0.10 m against the 0.173 m
// crank radius, so no phase alone lands the feet on the pedals. The best-fit
// phase for the baked swing is 0 rad (was -2.18, a 125 deg lag). The runtime
// 2-bone leg IK in solveBikeRiderIK() then pins each sole to its pedal through
// the full turn, so the phase only has to start the cranks in the clip's
// left/right pose at t=0.
let BIKE_CRANK_PHASE = 0.0;

let playerTemplate = null; // {scene, animations} from player_a_slate.glb (variant A alias)
const vehicleTemplates = {}; // type -> gltf.scene template
// Rider variants: A Slate / B Flannel / C Hoodie (those two also feed
// pedestrians via pedTemplates) / D Workwear / E Summer (player only).
const RIDER_VARIANTS = {
  A: { file: 'assets/player/player_a_slate.glb', label: 'Slate' },
  B: { file: 'assets/player/player_b_flannel.glb', label: 'Flannel' },
  C: { file: 'assets/player/player_c_hoodie.glb', label: 'Hoodie' },
  D: { file: 'assets/player/player_d_workwear.glb', label: 'Workwear' },
  E: { file: 'assets/player/player_e_summer.glb', label: 'Summer' },
};
// Rider variant -> digit key (6/7/8 were hardcoded ternaries before D/E).
const RIDER_KEYS = { A: '6', B: '7', C: '8', D: '9', E: '0' };
const riderTemplates = {}; // 'A'..'E' -> gltf (missing = that load failed)
function loadRiderVariant() {
  try {
    const v = localStorage.getItem('rsw.rider');
    return RIDER_VARIANTS[v] ? v : 'A';
  } catch (e) { return 'A'; }
}
function saveRiderVariant(v) {
  try { localStorage.setItem('rsw.rider', v); } catch (e) { /* private mode: choice does not persist */ }
}
let currentRider = loadRiderVariant(); // may fall back in initPlayerVehicles if its GLB failed

// Old riders get the look upgrade (tuned materials + face/cloth detail on the
// old rig bones). A new model from models/ keeps its authored meshes and
// skin clips, and gets the generic new-model lift + rim (player_look.js) so
// it stays readable at night; no extra lights or draw calls. Fail-soft to
// plain shadows in both cases.
function enhanceRiderClone(riderClone, tpl, variant, opts = {}) {
  const pedestrian = !!opts.pedestrian;
  const isNew = !!(tpl && tpl.scene && tpl.scene.userData && tpl.scene.userData.rswNewModel);
  if (isNew) {
    try {
      enhanceModelLook(riderClone, { pedestrian });
    } catch (err) {
      riderClone.traverse(o => {
        if (o.isMesh) { o.castShadow = !pedestrian; o.receiveShadow = true; }
      });
    }
    return;
  }
  try {
    enhanceRider(riderClone, { variant: variant || currentRider, pedestrian });
  } catch (err) {
    riderClone.traverse(o => {
      if (o.isMesh) { o.castShadow = !pedestrian; o.receiveShadow = true; }
    });
  }
}

// One rider group (offset + yaw holder + skinned clone + mixer/actions) for a
// vehicle type. Shared by makeGlbRig and the pause-menu rider swap, so both
// attach at exactly the same place with the same GLB_RIDER_OFFSET.
function buildGlbRider(type, tpl, variant, vehicle) {
  const rider = new THREE.Group();
  const off = GLB_RIDER_OFFSET[type] || GLB_RIDER_OFFSET[rigCat(type)] || [0, 0, 0];
  rider.position.set(-off[2], off[1], off[0]); // glTF [x,y,z] -> rig [-z,y,x]
  const rHolder = new THREE.Group();
  rHolder.rotation.y = GLB_YAW_TO_RIG;
  rider.add(rHolder);
  const riderClone = cloneSkinnedScene(tpl.scene);
  // Look upgrade (old riders) or plain authored materials (new models).
  enhanceRiderClone(riderClone, tpl, variant || currentRider, { pedestrian: false });
  rHolder.add(riderClone);
  // New riders have no bones or clips: animate their existing part nodes.
  const riderMotion = createRiderMotion(riderClone, { type, vehicle: vehicle || null });
  const mixer = new THREE.AnimationMixer(riderClone);
  const actions = {};
  // A newly rigged rider can spell the shared clips differently. Map those
  // names onto the keys the player state machine already asks for.
  const CLIP_ALIAS = { SkateCruise: 'SkateGlide', Ollie: 'SkateOllie', Fall: 'Bail', Brake: 'SkateBrake' };
  for (const clip of tpl.animations || []) {
    const action = mixer.clipAction(clip);
    action.setLoop(THREE.LoopRepeat, Infinity);
    actions[clip.name] = action;
    const alias = CLIP_ALIAS[clip.name];
    if (alias && !actions[alias]) actions[alias] = action;
  }
  const pack = peekAnimPack();
  if (pack && pack.clips) bindAnimPack(mixer, actions, pack.clips);
  // Start a live clip immediately so a freshly built rider never rests in bind T-pose.
  const start = actions.Idle || actions.Walk || actions.SkateGlide || null;
  if (start) {
    start.reset().play();
    mixer.update(0.016);
  }
  const newRider = !!(tpl && tpl.scene && tpl.scene.userData && tpl.scene.userData.rswNewModel);
  return { rider, mixer, actions, riderClone, riderMotion, newRider };
}

// Release the per-clone look resources when a rider rig is replaced (rider
// swap or the async GLB rig replacing the procedural rig at boot). The shared
// template geometry and materials are never disposed.
function disposeRigRider(rig) {
  if (rig && rig.riderMotion) {
    try { rig.riderMotion.dispose(); } catch (e) { /* motion already gone */ }
    rig.riderMotion = null;
  }
  const clone = rig && rig.riderClone;
  if (!clone) return;
  try { disposeRiderLook(clone); } catch (e) { /* look polish already gone */ }
  clone.traverse(o => {
    if (o.isSkinnedMesh && o.skeleton && typeof o.skeleton.dispose === 'function') {
      try { o.skeleton.dispose(); } catch (e) { /* template data stays shared */ }
    }
  });
  rig.riderClone = null;
}

function makeGlbRig(type) {
  const root = new THREE.Group();
  const lean = new THREE.Group();
  root.add(lean);
  scene.add(root);
  root.visible = false;

  let deck = null;
  let board = null; // skate board subgroup: GLB deck mesh + wheels, not the rider
  let cranks = null;
  let rider = null;
  let riderClone = null;
  let riderMotion = null;
  let newRider = false;
  let vehicleClone = null;
  let vehicleParent = lean;
  const cat = rigCat(type);
  if (cat === 'skate') {
    deck = new THREE.Group();
    lean.add(deck);
    board = new THREE.Group();
    deck.add(board);
    vehicleParent = board;
  }

  const brakeLightMats = [];
  const wheels = [];
  const steerWheels = [];
  // On foot has no vehicle template and no vehicle mesh: only the rider is built.
  if (cat !== 'walk') {
    const vehHolder = new THREE.Group();
    vehHolder.rotation.y = GLB_YAW_TO_RIG;
    vehicleParent.add(vehHolder);
    const vehClone = vehicleTemplates[type].clone(true);
    vehicleClone = vehClone;
    vehHolder.add(vehClone);
    if (cat === 'skate' && board) board.add(thadberryCrestPlane());

    const isCarType = cat === 'car' || cat === 'pickup' || cat === 'suv';
    vehClone.traverse(o => {
      if (!o.isMesh) return;
      o.castShadow = true;
      o.receiveShadow = true;
      const mats = Array.isArray(o.material) ? o.material : [o.material];
      const mapped = mats.map(m => {
        if (!m || !m.name) return m;
        if (m.name.includes('glass')) {
          // Opaque glass would hide the seated rider entirely; tint it clear.
          // The SUV's tall glasshouse washes out to invisibility against the
          // sky at 0.38 (floating roof), so it carries a denser tint.
          const g = m.clone();
          g.transparent = true;
          g.opacity = cat === 'suv' ? 0.55 : 0.38;
          g.depthWrite = false;
          o.castShadow = false;
          return g;
        }
        if (isCarType && m.name.includes('taillight')) {
          const t = m.clone();
          if (t.emissive) t.emissive.setRGB(1, 0.08, 0.03);
          t.emissiveIntensity = 0.12;
          brakeLightMats.push(t);
          return t;
        }
        return m;
      });
      o.material = Array.isArray(o.material) ? mapped : mapped[0];
    });

    // Wheels/cranks: pull each GLB node out into a rig-space pivot positioned at
    // its centre, so update()'s rotation.z (spin) and rotation.y (steer) act in
    // rig axes exactly as for the procedural wheels.
    const addGlbWheel = (name, steer) => {
      const node = vehClone.getObjectByName(name);
      if (!node) return;
      root.updateMatrixWorld(true);
      const centre = new THREE.Vector3();
      node.getWorldPosition(centre);
      const spin = new THREE.Group();
      spin.position.copy(centre);
      vehicleParent.add(spin);
      const holder = new THREE.Group();
      holder.rotation.y = GLB_YAW_TO_RIG;
      spin.add(holder);
      vehicleParent.updateMatrixWorld(true);
      holder.attach(node);
      const w = { group: spin, radius: GLB_WHEEL_RADIUS[type] || GLB_WHEEL_RADIUS[cat] || 0.33 };
      wheels.push(w);
      if (steer) steerWheels.push(w);
    };
    if (cat === 'bike') {
      addGlbWheel('wheel_F', false);
      addGlbWheel('wheel_R', false);
      // Cranks pivot on the bottom bracket (glTF 0,0.27,0.05 -> rig -0.05,0.27,0;
      // the e-bike's bracket sits at glTF z 0.06).
      cranks = new THREE.Group();
      cranks.position.set(type === 'ebike' ? -0.06 : -0.05, 0.27, 0);
      lean.add(cranks);
      const holder = new THREE.Group();
      holder.rotation.y = GLB_YAW_TO_RIG;
      cranks.add(holder);
      lean.updateMatrixWorld(true);
      for (const name of ['crank_L', 'crank_R']) {
        const node = vehClone.getObjectByName(name);
        if (node) holder.attach(node);
      }
      cranks.rotation.z = BIKE_CRANK_PHASE;
    } else if (cat === 'skate') {
      for (const n of ['wheel_FL', 'wheel_FR', 'wheel_RL', 'wheel_RR']) addGlbWheel(n, false);
    } else {
      addGlbWheel('wheel_FL', true);
      addGlbWheel('wheel_FR', true);
      addGlbWheel('wheel_RL', false);
      addGlbWheel('wheel_RR', false);
    }
    // Wheels stay separate so they can spin; leftover body meshes collapse
    // by shading class so the skateboard/car is a handful of draws.
    try { collapseStaticClone(vehClone, { castShadow: true, receiveShadow: true }); } catch (e) {}
    for (const w of wheels) {
      try { collapseStaticClone(w.group, { castShadow: true, receiveShadow: true }); } catch (e) {}
    }
  }

  let mixer = null;
  let actions = {};
  const riderKey = riderTemplates[currentRider] ? currentRider
    : (riderTemplates.A ? 'A' : Object.keys(riderTemplates)[0] || 'A');
  const riderTpl = riderTemplates[riderKey] || playerTemplate;
  if (riderTpl) {
    const built = buildGlbRider(type, riderTpl, riderKey, vehicleClone);
    rider = built.rider;
    riderClone = built.riderClone;
    riderMotion = built.riderMotion;
    newRider = built.newRider;
    mixer = built.mixer;
    actions = built.actions;
    // Skate rider stays on deck so board flips roll under the feet, not the rider.
    (cat === 'skate' ? deck : vehicleParent).add(rider);
  }

  return { root, lean, wheels, steerWheels, brakeLights: [], brakeLightMats,
           deck, board, rider, riderClone, riderMotion, newRider, vehicleClone, cranks,
           mixer, actions, currentAnim: null, glb: true };
}

// Required animation-node names for a new player vehicle GLB. Missing nodes
// do not stop the swap (the model still rides), but wheels/cranks then stay
// fixed, so the status report records a warning for the model team.
function warnVehicleNodes(id, scene, type) {
  const cat = rigCat(type);
  const need = cat === 'bike' ? ['wheel_F', 'wheel_R', 'crank_L', 'crank_R']
    : ['wheel_FL', 'wheel_FR', 'wheel_RL', 'wheel_RR'];
  const names = new Set();
  scene.traverse(o => { if (o.name) names.add(o.name); });
  const missing = need.filter(n => !names.has(n));
  if (missing.length) modelPack.warn(id, 'missing nodes: ' + missing.join(', '));
}

// New model first (models/<id>/<id>.glb), then the old asset. A missing new
// model is cached as absent by the pack, so the old path costs no retries.
async function loadRiderTemplate(key, loader) {
  const id = MODEL_IDS.riders[key];
  const fresh = id ? await modelPack.load(id) : null;
  if (fresh) {
    modelSources['rider.' + key] = 'new:' + id;
    if (!Array.isArray(fresh.animations) || !fresh.animations.length) {
      modelPack.warn(id, 'no animation clips; rider stays in its rest pose');
    }
    return fresh;
  }
  try {
    const gltf = await loader.loadAsync(RIDER_VARIANTS[key].file);
    modelSources['rider.' + key] = 'old';
    return gltf;
  } catch (err) {
    modelSources['rider.' + key] = 'missing';
    return null;
  }
}

async function loadPlayerVehicleTemplate(type, loader) {
  const id = MODEL_IDS.playerVehicles[type];
  const fresh = id ? await modelPack.load(id) : null;
  if (fresh && fresh.scene) {
    modelSources['playerVehicle.' + type] = 'new:' + id;
    warnVehicleNodes(id, fresh.scene, type);
    return fresh.scene;
  }
  try {
    const gltf = await loader.loadAsync(PLAYER_VEH_FILES[type]);
    modelSources['playerVehicle.' + type] = 'old';
    return gltf.scene;
  } catch (err) {
    modelSources['playerVehicle.' + type] = 'missing';
    return null;
  }
}

// Load the player + vehicles in parallel; any single failure keeps that
// asset's old fallback (whole rig for a vehicle, no rider for the player).
// Never throws, never breaks boot.
async function initPlayerVehicles() {
  try {
    const loader = new GLTFLoader();
    // Phone boot diet: only the chosen rider + skateboard + sedan (starter
    // car) parse up front; the other 4 riders and 9 vehicles trickle in
    // after the title, each swapping its procedural rig as it lands.
    const riderKeys = PHONE_BOOT ? [currentRider] : Object.keys(RIDER_VARIANTS);
    const vehTypes = PHONE_BOOT ? ['skate', 'car'] : Object.keys(PLAYER_VEH_FILES);
    const jobs = [];
    for (const key of riderKeys) {
      // Per-asset catch: one failed variant keeps the current rider for it.
      jobs.push(loadRiderTemplate(key, loader)
        .then(gltf => {
          if (!gltf) return;
          riderTemplates[key] = gltf;
          if (key === 'A') playerTemplate = gltf;
          pedTemplates[key] = gltf; // every rider variant can walk the town
        }));
    }
    for (const type of vehTypes) {
      jobs.push(loadPlayerVehicleTemplate(type, loader)
        .then(scene => { if (scene) vehicleTemplates[type] = scene; }));
    }
    await Promise.all(jobs);
    // Persisted variant failed to load: fall back in memory only (a transient
    // failure must not overwrite the saved choice). A is the usual fallback.
    if (!riderTemplates[currentRider]) {
      currentRider = riderTemplates.A ? 'A'
        : riderTemplates.B ? 'B' : riderTemplates.C ? 'C'
        : riderTemplates.D ? 'D' : riderTemplates.E ? 'E' : currentRider;
    }
    const haveRider = !!(riderTemplates[currentRider] || riderTemplates.A || playerTemplate);
    for (const type of PLAYER_RIG_TYPES) {
      // `walk` needs a rider template only; every ride also needs its vehicle GLB.
      if (type === 'walk' ? !haveRider : !vehicleTemplates[type]) continue;
      try {
        const oldRig = rigs[type];
        const fresh = makeGlbRig(type);
        scene.remove(oldRig.root);
        disposeRigRider(oldRig);
        rigs[type] = fresh;
      } catch (err) { /* keep the procedural rig for this type */ }
    }
    try { initPedestrians(); } catch (err) { /* no pedestrians: game unaffected */ }
    updateRiderButtons();
    setVeh(player.vehType || player.type);
    if (PHONE_BOOT) {
      queueBootTrickle('riders+vehicles', async () => {
        for (const key of Object.keys(RIDER_VARIANTS)) {
          if (riderTemplates[key]) continue;
          const gltf = await loadRiderTemplate(key, loader);
          if (!gltf) continue;
          riderTemplates[key] = gltf;
          if (key === 'A') playerTemplate = gltf;
          pedTemplates[key] = gltf;
          await yieldTrickleFrame();
        }
        for (const type of Object.keys(PLAYER_VEH_FILES)) {
          if (vehicleTemplates[type]) continue;
          const tpl = await loadPlayerVehicleTemplate(type, loader);
          if (!tpl) continue;
          vehicleTemplates[type] = tpl;
          // Swap this rig now unless the player is riding it this second.
          if ((player.vehType || player.type) === type) continue;
          try {
            const oldRig = rigs[type];
            const fresh = makeGlbRig(type);
            scene.remove(oldRig.root);
            disposeRigRider(oldRig);
            rigs[type] = fresh;
            enqueueShaderWarm(fresh.root);
          } catch (err) { /* keep the procedural rig for this type */ }
          await yieldTrickleFrame();
        }
        updateRiderButtons();
      });
    }
    startAnimPackLoad(loader);
  } catch (err) { /* procedural rigs remain as fallback */ }
}

function applyAnimPackEverywhere() {
  const pack = peekAnimPack();
  if (!pack || !pack.clips) return;
  for (const type of Object.keys(rigs)) {
    const rig = rigs[type];
    if (rig && rig.mixer && rig.actions) {
      bindAnimPack(rig.mixer, rig.actions, pack.clips);
      // bindAnimPack replaces action objects; restart the live clip so the
      // rider does not freeze in bind pose after the pack lands.
      const resume = rig.currentAnim || 'Idle';
      rig.currentAnim = '';
      playClip(rig, resume, { restart: true, fade: 0 });
      rig.mixer.update(0.016);
    }
  }
  for (const ped of pedestrians) {
    if (ped && ped.mixer && ped.actions) {
      bindAnimPack(ped.mixer, ped.actions, pack.clips);
      const walk = ped.actions.Walk || ped.actions.Idle;
      if (walk) { walk.reset().play(); ped.mixer.update(0.016); }
    }
  }
  for (const fig of [earlyHunter, earlyNathan, earlyDella, earlyRed, earlySam, earlyPike, ...earlyCouncil, ...hallowFight.map((h) => h && h.fig)]) {
    if (fig && fig.userData && fig.userData.mixer && fig.userData.actions) {
      bindAnimPack(fig.userData.mixer, fig.userData.actions, pack.clips);
      fig.userData.currentAnim = '';
      playBoundClip(fig, fig.userData.idleClip || 'Idle', 0.016, THREE);
    } else if (fig) rebindStoryPack(fig);
  }
}

function startAnimPackLoad(loader) {
  const job = async () => {
    const pack = await loadAnimPack(loader);
    if (!pack) return;
    applyAnimPackEverywhere();
    window.__rsw.animPack = animPackReport();
  };
  // Phone keeps the trickle label for the boot budget, and also starts the
  // small pack immediately so spawn / firearm / NPC clips are live at once.
  if (PHONE_BOOT) queueBootTrickle('anim-pack', job);
  job();
}

// Per-clip crossfade length: quick for tricks/falls, gentle for locomotion and
// emotes. Longer blends hide the gap between very different poses (standing ->
// stride, seated -> jump) without slowing the trick timing timers.
const CLIP_FADE = {
  Bail: 0.08, SkateOllie: 0.08, EmoteWave: 0.2, Point: 0.16, Victory: 0.2,
  Walk: 0.26, Idle: 0.24, IdleLook: 0.3,
  SkatePush: 0.16, SkateGlide: 0.16, BikePedal: 0.18, CarDrive: 0.22,
};
const ONE_SHOT_CLIPS = new Set(['Bail', 'SkateOllie', 'EmoteWave', 'Point', 'Victory', ...PACK_ONE_SHOT]);
function clipFadeFor(name) {
  if (CLIP_FADE[name] !== undefined) return CLIP_FADE[name];
  return packClipFadeFor(name);
}

function resetRigTimers(rig) {
  if (!rig) return;
  rig.emoteT = 0; rig.emoteName = ''; rig.pendingVictory = false;
  rig.bailT = 0; rig.ollieT = 0; rig.idleT = 0; rig._airPrev = 0; rig.walkSpeed = 0;
  rig.actionT = 0; rig.actionName = '';
  rig.enterT = 0; rig.enterDur = 0;
  if (rig.lean) rig.lean.scale.setScalar(1);
}

// Hand a clip to a rig with a crossfade. Emotes, Bail and SkateOllie are
// one-shots (clamp on the last frame); locomotion loops. Calling it with the
// active clip is a no-op unless opts.restart is set. The old action fades out
// while the new one fades in, so handoffs blend in the mixer instead of snapping.
function playClip(rig, name, opts = {}) {
  const resolved = resolveClipName(name, rig && rig.actions) || name;
  const next = rig.actions && rig.actions[resolved];
  if (!next) return false;
  name = resolved;
  const restart = !!opts.restart;
  if (rig.currentAnim === name && !restart) return false;
  const prev = rig.currentAnim && rig.currentAnim !== name && rig.actions
    ? rig.actions[rig.currentAnim] : null;
  const once = opts.once !== undefined ? !!opts.once : ONE_SHOT_CLIPS.has(name);
  const fade = opts.fade !== undefined ? Math.max(0, opts.fade) : clipFadeFor(name);
  next.reset();
  next.setLoop(once ? THREE.LoopOnce : THREE.LoopRepeat, once ? 1 : Infinity);
  next.clampWhenFinished = once;
  next.setEffectiveWeight(1);
  next.setEffectiveTimeScale(1);
  next.play();
  if (prev && prev !== next) {
    if (fade > 0) {
      next.fadeIn(fade);
      prev.fadeOut(fade);
    } else prev.stop();
  } else if (fade > 0 && !rig.currentAnim) {
    next.fadeIn(Math.min(fade, 0.12));
  }
  rig.currentAnim = name;
  return true;
}

// Mount/dismount settle: a short scale-in on the new rig's visual group (never
// on the root, so world position stays exact). update() keeps writing rotations
// and offsets while this eases from 0.86 to 1 over about 0.28 s.
function tickRigSettle(rig, dt) {
  if (!rig || !rig.lean) return;
  if (!(rig.enterT > 0)) {
    if (rig.enterDur) { rig.enterT = 0; rig.enterDur = 0; rig.lean.scale.setScalar(1); }
    return;
  }
  rig.enterT = Math.max(0, rig.enterT - dt);
  const dur = rig.enterDur || 0.28;
  const k = clamp(1 - rig.enterT / dur, 0, 1);
  const e = 1 - Math.pow(1 - k, 3);
  rig.lean.scale.setScalar(lerp(0.86, 1, e));
  if (rig.enterT <= 0) { rig.enterDur = 0; rig.lean.scale.setScalar(1); }
}

// Swap the rider mesh inside every built GLB rig, in place (no restart).
// Pedestrians are separate clones with their own mixers: untouched. The old
// rider group comes off the same parent makeGlbRig used (deck for skate,
// lean otherwise — vehicleParent); bailT/ollieT/idleT live on the rig, so
// they survive; the previous clip (name, time, timeScale) is replayed on the
// new mixer, and if the new variant lacks that clip, currentAnim stays null
// and tickPlayerAnimations re-selects on the next tick.
function swapRiderVariant(variant) {
  if (!RIDER_VARIANTS[variant] || !riderTemplates[variant]) return false;
  const tpl = riderTemplates[variant];
  for (const type of Object.keys(rigs)) {
    const rig = rigs[type];
    if (!rig || !rig.glb || !rig.rider) continue;
    const prevAnim = rig.currentAnim;
    const prevAction = prevAnim && rig.actions ? rig.actions[prevAnim] : null;
    const prevTime = prevAction ? prevAction.time : 0;
    const prevTS = prevAction ? prevAction.timeScale : 1;
    if (rig.mixer) { try { rig.mixer.stopAllAction(); } catch (e) { /* old mesh goes away anyway */ } }
    if (rig.rider.parent) rig.rider.parent.remove(rig.rider);
    disposeRigRider(rig);
    const built = buildGlbRider(type, tpl, variant, rig.vehicleClone);
    (rigCat(type) === 'skate' ? rig.deck : rig.lean).add(built.rider);
    rig.rider = built.rider;
    rig.riderClone = built.riderClone;
    rig.riderMotion = built.riderMotion;
    rig.newRider = built.newRider;
    rig.bikeIK = null;
    try { setRiderOutline(built.riderClone, visualQualityLevel() >= 1); } catch (e) { /* optional */ }
    rig.mixer = built.mixer;
    rig.actions = built.actions;
    rig.currentAnim = null;
    if (prevAnim && built.actions[prevAnim]) {
      // While paused the mixer does not tick: show the new rider at full weight
      // in the held pose right away instead of leaving it in the rest pose.
      playClip(rig, prevAnim, state.mode === 'play' ? {} : { fade: 0 });
      const action = built.actions[prevAnim];
      action.time = prevTime;
      if (prevTS) action.timeScale = prevTS;
      if (state.mode !== 'play') rig.mixer.update(0);
    }
  }
  currentRider = variant;
  saveRiderVariant(variant);
  updateRiderButtons();
  window.__rsw.riderVariant = variant;
  return true;
}

function updateRiderButtons() {
  document.querySelectorAll('[data-rider]').forEach(b => {
    const key = b.dataset.rider;
    b.classList.toggle('on', key === currentRider);
    b.setAttribute('aria-pressed', String(key === currentRider));
    // Failed/absent GLB: disable that variant instead of breaking the others.
    b.disabled = !riderTemplates[key];
  });
}

// Pause-menu Rider row, built in JS (index.html untouched): an h2 + a .row of
// three buttons, so the existing .panel button/.row/button.on styles (46px)
// apply unchanged. Inserted after the last vehicle row.
function buildRiderMenu() {
  const panel = pauseScreen ? pauseScreen.querySelector('.panel') : null;
  if (!panel || panel.querySelector('[data-rider]')) return;
  const head = document.createElement('h2');
  head.className = 'free-skate-only';
  head.textContent = 'Rider';
  const row = document.createElement('div');
  row.className = 'row free-skate-only';
  for (const key of Object.keys(RIDER_VARIANTS)) {
    const b = document.createElement('button');
    b.dataset.rider = key;
    b.textContent = RIDER_VARIANTS[key].label;
    b.setAttribute('aria-label', 'Rider: ' + RIDER_VARIANTS[key].label + ' (' + RIDER_KEYS[key] + ')');
    b.addEventListener('click', () => swapRiderVariant(key));
    row.appendChild(b);
  }
  const vehRow = panel.querySelector('[data-v="atv"]') || panel.querySelector('[data-v="suv"]');
  const anchor = vehRow ? vehRow.closest('.row') : panel.querySelector('.row');
  if (anchor && anchor.parentNode === panel) {
    anchor.after(head);
    head.after(row);
  } else {
    panel.appendChild(head);
    panel.appendChild(row);
  }
  updateRiderButtons();
  // #hint already lists keys; document rider/extra-vehicle keys (game.js only).
  if (hint && !/6\/7\/8\/9\/0/.test(hint.textContent || '')) {
    hint.textContent += ' · 6/7/8/9/0 rider · Shift+1-7 Police/Taxi/Farm/Trail/Longboard/E-Bike/ATV';
  }
}
buildRiderMenu();
window.__rsw.riderVariant = currentRider;
window.__rsw.setRiderVariant = swapRiderVariant;
window.__rsw.riderTemplates = riderTemplates;

// Pause-panel diagnostics (phone baseline): one tap builds a compact plain-text
// snapshot from live state only. Fixed allowlist — no store contents, no
// identifiers — and it never sends anything anywhere.
const __diagErrors = [];
window.addEventListener('error', e => {
  if (__diagErrors.length < 5) __diagErrors.push(String((e && e.message) || 'error').slice(0, 160));
});
window.addEventListener('unhandledrejection', e => {
  if (__diagErrors.length < 5) __diagErrors.push(('promise: ' + String((e && e.reason && e.reason.message) || (e && e.reason) || '')).slice(0, 160));
});

function diagnosticsText() {
  const bt = (window.__rswBoot && window.__rswBoot.dump) ? window.__rswBoot.dump() : null;
  const meta = (window.__rsw.guardCensus && window.__rsw.guardCensus.meta) || {};
  const inst = window.__rsw.instancing || {};
  const info = (renderer.info && renderer.info.render) || {};
  const out = {
    schema: 1,
    build: 'unknown', // export-time stamp (diagnostics M-slice) not shipped yet
    took_at: new Date().toISOString(),
    device: {
      ua: navigator.userAgent,
      platform: navigator.platform || '',
      dpr: window.devicePixelRatio,
      viewport: [window.innerWidth, window.innerHeight],
      screen: [screen.width, screen.height],
      cores: navigator.hardwareConcurrency || null,
      memory_gb: navigator.deviceMemory || null,
      touch: (navigator.maxTouchPoints || 0) > 0,
    },
    fps_ema: Math.round(fpsEma * 10) / 10, // smoothed (optimistic), not a benchmark
    governor: { step: govStep, shadowOff: govShadowOff, lampOff: govLampOff, pixelRatio: renderer.getPixelRatio(), atmosphereShed: atmosphereShed, postShed: postShed },
    renderer: { calls: info.calls ?? null, tris: info.triangles ?? null, programs: (renderer.info.programs || []).length },
    world: {
      mode: state.mode, survival: !!state.survival, day: window.__rsw.survivalDay ?? null,
      rectsLoaded: meta.rectsLoaded ?? null, rectsN: meta.rectsN ?? null, rectsSource: meta.rectsSource ?? null,
      osmN: meta.osmN ?? null, bGridN: meta.bGridN ?? null,
      instanced: !!inst.enabled, instancing: { before: inst.before ?? null, after: inst.after ?? null, fallback: !!inst.fallback },
      blenderMap: !!window.__rsw.blenderMap, collisionDropped: window.__rsw.collisionDropped ?? null,
    },
    boot: bt,
    errors: __diagErrors.slice(0, 5),
  };
  return JSON.stringify(out, null, 1);
}

function buildDiagnosticsMenu() {
  const panel = pauseScreen ? pauseScreen.querySelector('.panel') : null;
  if (!panel || panel.querySelector('[data-diag]')) return;
  const head = document.createElement('h2');
  head.className = 'free-skate-only';
  head.textContent = 'Diagnostics';
  const btn = document.createElement('button');
  btn.dataset.diag = 'copy';
  btn.className = 'big free-skate-only';
  btn.textContent = 'Copy diagnostics';
  const ta = document.createElement('textarea');
  ta.className = 'free-skate-only';
  ta.readOnly = true;
  ta.hidden = true;
  ta.setAttribute('aria-label', 'Game diagnostics (select and copy)');
  ta.style.cssText = 'width:100%;height:150px;margin-top:6px;font:11px/1.35 monospace;';
  btn.addEventListener('click', async () => {
    const text = diagnosticsText();
    ta.value = text;
    ta.hidden = false;
    try {
      await navigator.clipboard.writeText(text);
      toast('Diagnostics copied', 2.5);
    } catch (e) {
      try {
        ta.focus(); ta.select(); document.execCommand('copy');
        toast('Diagnostics copied (fallback)', 2.5);
      } catch (e2) {
        toast('Copy blocked — long-press the text below', 3);
      }
    }
  });
  panel.appendChild(head);
  panel.appendChild(btn);
  panel.appendChild(ta);
}
buildDiagnosticsMenu();
window.__rsw.diagnostics = diagnosticsText;

// Session challenges (JS-built pause section after the Rider row, like the
// Rider menu above). Per-run progress resets in startRun(); the best value
// per challenge persists in localStorage 'rsw.challenges'. Completion pays
// its bonus through award() (combo multiplier + toast apply as usual).
const CHALLENGES = [
  { id: 'firstBlood', label: 'First Blood — score 500', target: 500, bonus: 300 },
  { id: 'kickflip', label: 'Kickflip ×3', target: 3, bonus: 250 },
  { id: 'shove', label: 'Shove-it ×3', target: 3, bonus: 250 },
  { id: 'grind', label: 'Grind 50 m total', target: 50, bonus: 300, fmt: v => Math.round(v) + ' m' },
  { id: 'manualT', label: 'Manual 5 s total', target: 5, bonus: 250, fmt: v => (+v).toFixed(1) + ' s' },
  { id: 'airT', label: 'Airtime 10 s total', target: 10, bonus: 250, fmt: v => (+v).toFixed(1) + ' s' },
  { id: 'dodge', label: 'Traffic Dodge ×5', target: 5, bonus: 400 },
  { id: 'topSpeed', label: 'Top Speed 40+ mph', target: 40, bonus: 300, fmt: v => Math.round(v) + ' mph' },
  { id: 'photoTour', label: 'Photo Tour — all 10 spots', target: 10, bonus: 500 },
];
const CHAL = Object.fromEntries(CHALLENGES.map(c => [c.id, c]));
let chalRun = {}; // this run's value per challenge id
let chalDone = new Set(); // completed this run (bonus paid once per run)
let chalBest = {}; // lifetime best per id, persisted
function loadChalBest() {
  try {
    const o = JSON.parse(localStorage.getItem('rsw.challenges') || '{}');
    return o && typeof o === 'object' ? o : {};
  } catch (e) { return {}; }
}
function saveChalBest() {
  try { localStorage.setItem('rsw.challenges', JSON.stringify(chalBest)); } catch (e) { /* private mode */ }
}
chalBest = loadChalBest();
// Photo Tour lifetime layer (spec §1): stations stamped in any non-survival
// run bank forever in 'rsw.photo.v1'; the per-run set feeds chalSet('photoTour').
// cosmeticUnlocked = the ★ Photo Tourist star (knob: star marker v1, no variant lock).
const PHOTO_TOUR_RADIUS = 25;
let photoLife = { visited: [], tourRuns: 0, cosmeticUnlocked: false };
let photoRunVisited = new Set();
function loadPhotoTour() {
  try {
    const o = JSON.parse(localStorage.getItem('rsw.photo.v1') || 'null');
    if (!o || typeof o !== 'object') return;
    const seen = new Set();
    for (const n of Array.isArray(o.visited) ? o.visited : []) {
      if (Number.isInteger(n) && PHOTO_SPOTS.some(s => s.n === n)) seen.add(n);
    }
    photoLife = {
      visited: [...seen],
      tourRuns: Math.max(0, Math.round(+o.tourRuns) || 0),
      cosmeticUnlocked: !!o.cosmeticUnlocked,
    };
  } catch (e) { /* private mode: tour starts empty */ }
}
function savePhotoTour() {
  try { localStorage.setItem('rsw.photo.v1', JSON.stringify(photoLife)); } catch (e) { /* private mode */ }
}
loadPhotoTour();
// Visit-only stamp (spec §1): own-motion proximity in play mode only. Compare
// pauses + teleports, so its frames never stamp; survival never stamps.
function photoTourStampCheck() {
  if (state.mode !== 'play' || state.survival || compare.active) return;
  for (const s of PHOTO_SPOTS) {
    if (photoRunVisited.has(s.n)) continue;
    if (Math.hypot(player.x - s.x, player.y - s.y) > PHOTO_TOUR_RADIUS) continue;
    photoRunVisited.add(s.n);
    if (!photoLife.visited.includes(s.n)) photoLife.visited.push(s.n);
    let starJustEarned = false;
    if (!photoLife.cosmeticUnlocked && photoLife.visited.length >= PHOTO_SPOTS.length) {
      photoLife.cosmeticUnlocked = true;
      starJustEarned = true;
    }
    savePhotoTour();
    const wasDone = chalDone.has('photoTour');
    chalSet('photoTour', photoRunVisited.size); // completion pays via award() once per run
    const justCompleted = !wasDone && chalDone.has('photoTour');
    if (justCompleted) {
      photoLife.tourRuns += 1;
      savePhotoTour();
    }
    // Award toast wins on a completing stamp (§2); the ★ toast covers a
    // lifetime completion banked across runs (§4.6), the stamp toast else.
    if (starJustEarned && !justCompleted) toast('★ Photo Tourist — all 10 spots stamped', 3.5);
    else if (!justCompleted)
      toast('Photo spot ' + s.n + ' ✓ (' + photoRunVisited.size + '/10) — press C to compare', 3);
    break; // one stamp per frame; a neighbouring station stamps next frame
  }
}
function chalFmt(def, v) { return def.fmt ? def.fmt(v) : String(Math.round(v)); }
function refreshChalRow(id) {
  const el = document.getElementById('chal-' + id);
  const def = CHAL[id];
  if (!el || !def) return;
  const v = chalRun[id] || 0, best = chalBest[id] || 0;
  el.textContent = ((id === 'photoTour' && photoLife.cosmeticUnlocked) ? '★ ' : '')
    + (chalDone.has(id) ? '✓ ' : '') + chalFmt(def, v) + '/' + chalFmt(def, def.target)
    + (best ? ' · best ' + chalFmt(def, best) : '');
}
function refreshChallengesMenu() { for (const c of CHALLENGES) refreshChalRow(c.id); }
function chalSet(id, v) {
  // Survival tracks the haul, not trick scores or challenge bests.
  if (state.survival) return;
  const def = CHAL[id];
  if (!def) return;
  v = Math.max(0, +v || 0);
  const old = chalRun[id] || 0, nv = Math.max(old, v);
  chalRun[id] = nv;
  if (nv > (chalBest[id] || 0)) { chalBest[id] = nv; saveChalBest(); }
  if (nv >= def.target && !chalDone.has(id)) {
    chalDone.add(id);
    award(def.bonus, 'Challenge ✓ ' + def.label);
    // Completion celebrates with Victory: now if clean and grounded, else
    // queued for the first clean grounded frame (tickPlayerAnimations) so it
    // never fights manual/grind/air/bail. Cleared by bail/restart/setVeh.
    if (!startEmote('Victory')) {
      const rig = rigs[player.vehType || player.type];
      if (rig) rig.pendingVictory = true;
    }
  }
  if (nv !== old) refreshChalRow(id);
}
function chalAdd(id, d) { chalSet(id, (chalRun[id] || 0) + d); }
function resetChallenges() {
  chalRun = {};
  chalDone = new Set();
  photoRunVisited = new Set(); // per-run tour layer; lifetime photoLife never resets
  for (const c of CHALLENGES) chalRun[c.id] = 0;
  refreshChallengesMenu();
}
// Best-score snapshot for First Blood: its live value is only sampled on
// completion (per frame in update), so refresh it at pause/finish/start.
function chalSyncScore() { chalSet('firstBlood', state.score); }
function buildChallengesMenu() {
  const panel = pauseScreen ? pauseScreen.querySelector('.panel') : null;
  if (!panel || panel.querySelector('[data-chal]')) return;
  const head = document.createElement('h2');
  head.className = 'free-skate-only';
  head.textContent = 'Challenges';
  const list = document.createElement('div');
  list.className = 'free-skate-only';
  for (const c of CHALLENGES) {
    const row = document.createElement('div');
    row.className = 'stat';
    row.dataset.chal = c.id;
    const name = document.createElement('span');
    name.textContent = c.label;
    const val = document.createElement('strong');
    val.id = 'chal-' + c.id;
    val.textContent = chalFmt(c, 0) + '/' + chalFmt(c, c.target);
    row.append(name, val);
    list.appendChild(row);
  }
  const riderBtn = panel.querySelector('[data-rider="C"]');
  const anchor = riderBtn ? riderBtn.closest('.row') : null;
  if (anchor && anchor.parentNode === panel) {
    anchor.after(head);
    head.after(list);
  } else {
    panel.appendChild(head);
    panel.appendChild(list);
  }
}
buildChallengesMenu();
resetChallenges();

// Emotes (Wave/Point/Victory rider clips): a temporary mixer override, like
// the Bail hold in tickPlayerAnimations — dt-driven like bailT (no setTimeout
// or wall clock), so it never jumps or double-fires across a pause. Guards
// keep emotes out of manual/grind/
// bail/air; trick engagement cancels back to locomotion (tickPlayerAnimations
// + keydown/pad below). Victory is on-foot by design: it plays on the current
// rig as-is, even in a car (no transform invented for the absurd cases).
const EMOTE_DUR = { EmoteWave: 2, Victory: 1.5, Point: 1 };
function startEmote(name) {
  const rig = rigs[player.vehType || player.type];
  if (!rig || !rig.mixer || !rig.actions || !rig.actions[name]) return false;
  if (state.mode !== 'play' || manual || grind || trick.air > 0.0001 || rig.bailT > 0) return false;
  if (rig.currentAnim === name && rig.emoteT > 0) return true; // already waving/pointing
  playClip(rig, name, { once: true, restart: rig.currentAnim === name });
  rig.emoteName = name;
  rig.emoteT = EMOTE_DUR[name] || 1;
  // A wave is also a greeting: the nearest walker waves back and says hello.
  if (name === 'EmoteWave' && social && !state.survival) {
    try { social.playerWave(); } catch (e) { /* social is optional polish */ }
  }
  return rig.currentAnim === name;
}
function cancelEmote() {
  const rig = rigs[player.vehType || player.type];
  if (rig) rig.emoteT = 0;
}
window.__rsw.startEmote = startEmote; // headless probes force emotes via this

function playActionClip(name, opts = {}) {
  const rig = rigs[player.vehType || player.type];
  if (!rig || !rig.mixer || !rig.actions) return false;
  const resolved = resolveClipName(name, rig.actions);
  if (!resolved) return false;
  const once = opts.once !== undefined ? !!opts.once : ONE_SHOT_CLIPS.has(resolved);
  if (!playClip(rig, resolved, { once, restart: true, fade: opts.fade })) return false;
  const action = rig.actions[resolved];
  const clip = action && action.getClip ? action.getClip() : null;
  rig.actionName = resolved;
  rig.actionT = opts.dur != null ? opts.dur : (once ? ((clip && clip.duration) || 0.8) : (opts.hold || 1.1));
  rig.emoteT = 0;
  return true;
}
window.__rsw.playActionClip = playActionClip;
window.__rsw.animActionClip = ACTION_CLIP;
// F4a: one damage path for a hit on Eli. Applies dodge i-frames / block via
// combat_feel, flashes the screen edge from the hit direction, and starts the
// two-second down state instead of a sudden death card.
function hitEdgeFlash(sx, sy) {
  if (!Number.isFinite(Number(sx)) || !Number.isFinite(Number(sy))) return null;
  const f = edgeFlash(Number(sx), Number(sy), player.x, player.y, player.h);
  lastHitEdge = { ...f, at: performance.now() / 1000 };
  if (!f16ReducedMotion() && survival && survival.hud && survival.hud.hitEdge) survival.hud.hitEdge(f);
  return f;
}
function hurtPlayer(amount, sx, sy) {
  if (state.mode !== 'play') return { damage: 0, dodged: false, blocked: false };
  if (playerDownT > 0) return { damage: 0, dodged: false, blocked: false, down: true };
  const res = incomingDamage(combat, amount);
  if (res.damage > 0) {
    state.health = Math.max(0, state.health - res.damage);
    if (Number.isFinite(Number(sx)) && Number.isFinite(Number(sy))) hitEdgeFlash(sx, sy);
    lastHurt = { amount: res.damage, x: Number(sx), y: Number(sy), at: performance.now() / 1000 };
    try { f14Haptic('hit'); } catch (e) {}
    if (state.health <= 0 && !playerDownFired) {
      playerDownT = PHONE_FEEL.downSec;
      playerDownFired = true;
      if (survival && survival.hud && survival.hud.setDown) survival.hud.setDown(downState(playerDownT));
      sound('hurt');
    }
  }
  return res;
}
function playerDodge() {
  if (state.mode !== 'play' || buildMode || playerDownT > 0) return false;
  const now = juiceNow();
  gameJuice.press('dodge', now);
  if (!gameJuice.tryDodge(now)) return false;
  if (!tryDodge(combat)) return false;
  const steer = input.steer != null ? input.steer : ((input.right ? 1 : 0) - (input.left ? 1 : 0));
  const off = dodgeOffset(player.h, steer);
  player.x += off.dx; player.y += off.dy;
  playActionClip('DodgeStep');
  gameJuice.kick('damage', off.dx, off.dy, 0.55);
  juiceBurstLive('asphalt', player.x, player.y, 0.06, off.dx, off.dy);
  return true;
}
function playerReload() {
  if (state.mode !== 'play' || !state.survival || !weapons || playerDownT > 0) return false;
  return !!weapons.reload();
}
function playerCycleWeapon(dir = 1) {
  if (state.mode !== 'play' || !state.survival || !weapons || playerDownT > 0) return false;
  return !!weapons.cycle(dir);
}
function playerSwing() {
  if (state.mode !== 'play' || !state.survival || playerDownT > 0) return false;
  const now = juiceNow();
  const def = weapons && weapons.activeDef ? weapons.activeDef() : null;
  const gun = !!(def && def.kind === 'gun');
  // F4a: a fire tap on an empty gun reloads it on touch (no digging for the orb).
  if (gun && weapons && typeof weapons.activeAmmo === 'function') {
    const am = weapons.activeAmmo();
    if (am && am.cur <= 0 && typeof weapons.reload === 'function' && weapons.reload()) return true;
  }
  if (!gun) {
    gameJuice.press('melee', now);
    const swinging = !!(weapons && weapons.isHitStopping && weapons.isHitStopping());
    if (!gameJuice.tryMelee(now, swinging) && swinging) return false;
  }
  // A drawn firearm fires; it does not fall back to Point/MeleeSwing, which
  // reads as a T-pose while the pistol is in hand.
  if (!gun) playActionClip(input.block ? 'MeleeHeavy' : 'MeleeSwing');
  else {
    const holdRig = rigs[player.vehType || player.type];
    if (holdRig) playClip(holdRig, 'Idle', { fade: 0.08 });
  }
  if (weapons) weapons.attack();
  if (!gun) {
    gameJuice.kick('melee', Math.sin(player.h), Math.cos(player.h), 0.7);
    if (storyState.early === 'defend') earlyStoryAction('swing-hallow');
    tryHunterMelee();
  } else {
    gameJuice.kick('melee', Math.sin(player.h), Math.cos(player.h), 0.85);
    tryHunterGunshot(); // a shot on the hunter kills him -> Shepherd slate fallback
  }
  return true;
}
window.__rsw.playerDodge = playerDodge;
window.__rsw.playerSwing = playerSwing;
window.__rsw.playerReload = playerReload;
window.__rsw.playerCycleWeapon = playerCycleWeapon;
window.__rsw.tryHunterMelee = tryHunterMelee;
window.__rsw.combatState = () => ({ ...combat });
window.__rsw.playerAnim = () => {
  const rig = rigs[player.vehType || player.type];
  return rig ? { clip: rig.currentAnim || '', actionT: rig.actionT || 0, onFoot: player.type === 'walk' } : null;
};
window.__rsw.debugSlice = {
  setStory( partial ) {
    storyState = normalizeStoryState({ ...storyState, ...partial });
    persistStory();
    try { ensureEarlyWorld(); } catch (e) {}
    if (['town','silent','week','nathan','della','defend','council'].includes(storyState.early)) {
      standHunterInTown();
    }
    if (storyState.early === 'defend' && !hallowFight.length) {
      const hx = Number.isFinite(player.x) ? player.x : DELLA_SITE.x;
      const hy = Number.isFinite(player.y) ? player.y : DELLA_SITE.y;
      const fx = Math.sin(player.h || 0), fy = Math.cos(player.h || 0);
      const rx = Math.cos(player.h || 0), ry = -Math.sin(player.h || 0);
      for (let i = 0; i < 3; i++) {
        const f = makeHallowFigure(); scene.add(f);
        const side = (i - 1) * 1.5;
        hallowFight.push({
          fig: f,
          x: hx + fx * 4.2 + rx * side,
          y: hy + fy * 4.2 + ry * side,
          hp: 2, walk: i * 2, hitT: 0, telegraphT: 0, lunge: false,
        });
      }
    }
    return { ...storyState };
  },
  teleport(x, y, faceX, faceY) {
    player.x = x; player.y = y;
    player.z = groundHeight(x, y);
    if (Number.isFinite(faceX) && Number.isFinite(faceY)) {
      player.h = Math.atan2(faceX - x, faceY - y);
    }
    try { chaseCam.reset(); } catch (e) {}
    return { x: player.x, y: player.y, h: player.h };
  },
  hunter: () => ({ ...hunterPos, hits: storyState.hunterHits || 0 }),
  beatHunter: () => tryHunterMelee(),
  cast() {
    const dump = (f) => {
      if (!f) return null;
      let meshes = 0, visibleMeshes = 0;
      f.traverse((o) => {
        if (!o.isMesh && !o.isSkinnedMesh) return;
        meshes += 1;
        if (o.visible) visibleMeshes += 1;
      });
      return {
        visible: !!f.visible,
        parent: !!f.parent,
        x: f.position.x,
        y: -f.position.z,
        z: f.position.y,
        upgraded: !!f.userData.storyUpgraded,
        clip: f.userData.currentAnim || '',
        skinned: !!f.userData.skinned,
        meshes, visibleMeshes,
        scale: f.scale.x,
      };
    };
    return {
      nathan: dump(earlyNathan),
      della: dump(earlyDella),
      hunter: dump(earlyHunter),
      council: earlyCouncil.map(dump),
      hallows: hallowFight.map((h) => h && ({ ...dump(h.fig), hx: h.x, hy: h.y, hp: h.hp })),
      player: { x: player.x, y: player.y, h: player.h, type: player.type },
    };
  },
  hideMarker() {
    debugHideStoryMarker = true;
    if (earlyMarker) earlyMarker.visible = false;
    return true;
  },
};

// Walk-up greeting prompt: a clickable HUD pill that appears only when a
// walker is close enough to answer a wave. The V key / Wave pause button still
// work without it; this makes the interaction discoverable on touch screens.
const greetBtn = document.createElement('button');
greetBtn.id = 'greet-btn';
greetBtn.type = 'button';
greetBtn.textContent = 'Wave (V)';
const greetStyle = document.createElement('style');
greetStyle.textContent =
  '#greet-btn { position: fixed; left: 50%; top: calc(92px + env(safe-area-inset-top, 0px));' +
  ' transform: translateX(-50%); min-height: 44px; padding: 0 16px; border-radius: 22px;' +
  ' z-index: 7; display: none; font-size: 13px; font-weight: 800; color: #201a10;' +
  ' background: rgba(255,190,70,.94); border: 2px solid rgba(255,255,255,.55);' +
  ' box-shadow: 0 4px 14px rgba(0,0,0,.32); white-space: nowrap; cursor: pointer;' +
  ' -webkit-tap-highlight-color: transparent; }' +
  ' body.survival-mode #greet-btn { top: auto; bottom: calc(270px + env(safe-area-inset-bottom, 0px)); }' +
  ' body.photo-mode #greet-btn, body.build-mode #greet-btn { display: none !important; }';
document.head.appendChild(greetStyle);
document.body.appendChild(greetBtn);
let greetLabel = '';
greetBtn.addEventListener('click', () => {
  if (state.mode === 'paused') resumeGame();
  startEmote('EmoteWave');
});
function updateGreetPrompt() {
  const hit = (social && state.mode === 'play' && !photoMode && !buildMode && !state.survival)
    ? social.nearestTarget(7) : null;
  if (!hit) {
    if (greetBtn.style.display !== 'none') greetBtn.style.display = 'none';
    greetLabel = '';
    return;
  }
  const label = 'Wave to ' + hit.name + ' (V)';
  if (label !== greetLabel) {
    greetLabel = label;
    greetBtn.textContent = label;
    greetBtn.setAttribute('aria-label', 'Wave to ' + hit.name);
  }
  if (greetBtn.style.display !== 'block') greetBtn.style.display = 'block';
}
window.__rsw.updateGreetPrompt = updateGreetPrompt;

// ------------------------------------------- new-rider bicycle pose solver --
// The new rider GLBs ship a frozen BikePedal clip whose arms hold the hands
// 0.94-1.06 m apart (the grips are 0.59 m apart at +/-0.295 m) and whose leg
// swing is a small sinusoid around a ring 0.10 m wide, while the real pedals
// orbit a 0.17 m crank. Re-solve the limb chains after the mixer plays:
//   arms: 2-bone IK from each upper arm to the Bicycle_Grip_L/R centre, wrist
//         set 2 cm back along the closure direction so the fist wraps the bar;
//   legs: 2-bone IK from each hip so the level shoe sole sits on the
//         Bicycle_Pedal_L/R centre plus 12 mm.
// Bone lengths come from the skeleton itself and the elbows/knees use natural
// down-back / forward poles, so this also works for rider variants B-E. No
// model file or node placement is changed.
const BIKE_HAND_LOCAL = new THREE.Vector3(0.78, -0.62, 0).normalize();
const BIKE_HAND_BACK = 0.02;
const BIKE_SOLE_LIFT = 0.012;
const BIKE_SOLE_LOCAL = new THREE.Vector3(0, 0.101, -0.095);
// Foot bone rest orientation in rig space: rHolder yaw (-pi/2) times the leg
// rest (upper_leg 180 deg X, foot 57.1 deg X), so the shoe stays level.
const BIKE_FOOT_FLAT = new THREE.Quaternion()
  .setFromAxisAngle(new THREE.Vector3(0, 1, 0), GLB_YAW_TO_RIG)
  .multiply(new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(1, 0, 0),
    Math.PI + 2 * Math.acos(0.8784)));

const _bikeP = new THREE.Vector3(), _bikeS = new THREE.Vector3(), _bikeQ = new THREE.Quaternion();
const _bikeP2 = new THREE.Vector3(), _bikeQ2 = new THREE.Quaternion();
const _bikeQ3 = new THREE.Quaternion(), _bikeWorldQ = new THREE.Quaternion();
const _bikeRootQ = new THREE.Quaternion();
const _bikeY = new THREE.Vector3(0, 1, 0);
const _bikeA = new THREE.Vector3(), _bikeTo = new THREE.Vector3();
const _bikePerp = new THREE.Vector3(), _bikeElbow = new THREE.Vector3();
const _bikeEnd = new THREE.Vector3(), _bikeL = new THREE.Vector3(), _bikeDir = new THREE.Vector3();
const _bikeFwd = new THREE.Vector3(), _bikeUp = new THREE.Vector3(), _bikeRight = new THREE.Vector3();
const _bikeHand = new THREE.Vector3(), _bikeWrist = new THREE.Vector3(), _bikePole = new THREE.Vector3();
const _bikeFootQ = new THREE.Quaternion(), _bikeSole = new THREE.Vector3(), _bikeAnkle = new THREE.Vector3();
const _bikeSoleOff = new THREE.Vector3();
function bikeBoneWorldQuat(bone, out) {
  bone.matrixWorld.decompose(_bikeP, out || _bikeQ, _bikeS);
  return out || _bikeQ;
}
function bikeSetBoneWorldQuat(bone, worldQ) {
  _bikeWorldQ.copy(worldQ);
  bone.parent.matrixWorld.decompose(_bikeP2, _bikeQ2, _bikeS);
  bone.quaternion.copy(_bikeQ2.invert()).multiply(_bikeWorldQ);
  bone.updateWorldMatrix(true, true);
}
function bikeAimBoneY(bone, dirWorld) {
  bone.updateWorldMatrix(true, false);
  bikeBoneWorldQuat(bone, _bikeQ3);
  const curY = _bikeY.set(0, 1, 0).applyQuaternion(_bikeQ3);
  _bikeQ2.setFromUnitVectors(curY, dirWorld);
  bikeSetBoneWorldQuat(bone, _bikeQ2.multiply(_bikeQ3));
}
function bikeSolveTwoBone(chain, target, pole, scale) {
  const l1 = chain.l1 * scale, l2 = chain.l2 * scale;
  chain.u.updateWorldMatrix(true, false);
  const A = _bikeA.setFromMatrixPosition(chain.u.matrixWorld);
  const toT = _bikeTo.subVectors(target, A);
  const d = toT.length();
  if (d < 1e-5) return;
  const dir = _bikeDir.copy(toT).multiplyScalar(1 / d);
  const dc = Math.min(l1 + l2 - 0.002, Math.max(Math.abs(l1 - l2) + 0.002, d));
  const a1 = (l1 * l1 - l2 * l2 + dc * dc) / (2 * dc);
  const h = Math.sqrt(Math.max(0, l1 * l1 - a1 * a1));
  const perp = _bikePerp.copy(pole);
  perp.addScaledVector(dir, -perp.dot(dir));
  if (perp.lengthSq() < 1e-8) perp.set(0, -1, 0).addScaledVector(dir, dir.y);
  perp.normalize();
  const elbow = _bikeElbow.copy(A).addScaledVector(dir, a1).addScaledVector(perp, h);
  bikeAimBoneY(chain.u, elbow.sub(A).normalize());
  const end = _bikeEnd.copy(A).addScaledVector(dir, dc);
  chain.l.updateWorldMatrix(true, false);
  const L = _bikeL.setFromMatrixPosition(chain.l.matrixWorld);
  bikeAimBoneY(chain.l, end.sub(L).normalize());
}
function bikeMeshCenter(mesh, cacheMap) {
  let c = cacheMap.get(mesh);
  if (!c) {
    mesh.geometry.computeBoundingBox();
    c = mesh.geometry.boundingBox.getCenter(new THREE.Vector3());
    cacheMap.set(mesh, c);
  }
  return _bikeP.copy(c).applyMatrix4(mesh.matrixWorld);
}
function bikeRiderChains(rig) {
  let ik = rig.bikeIK;
  if (ik && ik.riderClone !== rig.riderClone) ik = null;
  if (!ik) {
    const bones = {};
    rig.rider.traverse(o => {
      if (!o.isBone) return;
      const k = String(o.name || '').replace(/[._]/g, '').toLowerCase();
      if (k && !bones[k]) bones[k] = o;
    });
    const need = ['upperarml', 'lowerarml', 'handl', 'upperarmr', 'lowerarmr', 'handr',
      'upperlegl', 'lowerlegl', 'footl', 'upperlegr', 'lowerlegr', 'footr'];
    if (!need.every(k => bones[k])) {
      rig.bikeIK = { riderClone: rig.riderClone, ok: false };
      return null;
    }
    const b = bones;
    ik = rig.bikeIK = {
      riderClone: rig.riderClone, ok: true, centers: new WeakMap(),
      armL: { u: b.upperarml, l: b.lowerarml, h: b.handl, l1: b.lowerarml.position.length(), l2: b.handl.position.length() },
      armR: { u: b.upperarmr, l: b.lowerarmr, h: b.handr, l1: b.lowerarmr.position.length(), l2: b.handr.position.length() },
      legL: { u: b.upperlegl, l: b.lowerlegl, f: b.footl, l1: b.lowerlegl.position.length(), l2: b.footl.position.length() },
      legR: { u: b.upperlegr, l: b.lowerlegr, f: b.footr, l1: b.lowerlegr.position.length(), l2: b.footr.position.length() },
    };
  }
  if (!ik.ok) return null;
  for (const name of ['gripL', 'gripR', 'pedalL', 'pedalR']) {
    if (ik[name]) continue;
    const meshName = name === 'gripL' ? 'Bicycle_Grip_L' : name === 'gripR' ? 'Bicycle_Grip_R'
      : name === 'pedalL' ? 'Bicycle_Pedal_L' : 'Bicycle_Pedal_R';
    const m = rig.root.getObjectByName(meshName);
    if (!m) return null;
    ik[name] = m;
  }
  return ik;
}
function solveBikeRiderIK(rig) {
  if (!rig || !rig.newRider || !rig.cranks || !rig.rider || !rig.riderClone) return;
  const ik = bikeRiderChains(rig);
  if (!ik) return;
  rig.root.updateMatrixWorld(true);
  const e = rig.root.matrixWorld.elements;
  const fwd = _bikeFwd.set(e[0], e[1], e[2]).normalize();
  const up = _bikeUp.set(e[4], e[5], e[6]).normalize();
  const right = _bikeRight.set(e[8], e[9], e[10]).normalize();
  const rootQ = _bikeRootQ.copy(bikeBoneWorldQuat(rig.root));
  const scale = rig.rider.getWorldScale(_bikeS).x || 1;
  const handDir = _bikeHand.copy(BIKE_HAND_LOCAL).applyQuaternion(rootQ).normalize();
  const arms = [[ik.armL, ik.gripL, -1], [ik.armR, ik.gripR, 1]];
  for (const [arm, gripMesh, outSign] of arms) {
    const grip = bikeMeshCenter(gripMesh, ik.centers);
    const wrist = _bikeWrist.copy(grip).addScaledVector(handDir, -BIKE_HAND_BACK);
    const pole = _bikePole.copy(fwd).multiplyScalar(-0.35)
      .addScaledVector(up, -0.85).addScaledVector(right, outSign * 0.45);
    bikeSolveTwoBone(arm, wrist, pole, scale);
    arm.h.updateWorldMatrix(true, false);
    bikeBoneWorldQuat(arm.h, _bikeQ3);
    const hy = _bikeY.set(0, 1, 0).applyQuaternion(_bikeQ3);
    bikeSetBoneWorldQuat(arm.h, _bikeQ2.setFromUnitVectors(hy, handDir).multiply(_bikeQ3));
  }
  const footFlatW = _bikeFootQ.copy(rootQ).multiply(BIKE_FOOT_FLAT);
  const legs = [[ik.legL, ik.pedalL, -1], [ik.legR, ik.pedalR, 1]];
  for (const [leg, pedalMesh, outSign] of legs) {
    const pedal = bikeMeshCenter(pedalMesh, ik.centers);
    const sole = _bikeSole.copy(pedal).addScaledVector(up, BIKE_SOLE_LIFT);
    const ankle = _bikeAnkle.copy(sole).sub(_bikeSoleOff.copy(BIKE_SOLE_LOCAL).applyQuaternion(footFlatW));
    const pole = _bikePole.copy(fwd).multiplyScalar(0.8)
      .addScaledVector(up, 0.25).addScaledVector(right, outSign * 0.15);
    bikeSolveTwoBone(leg, ankle, pole, scale);
    bikeSetBoneWorldQuat(leg.f, footFlatW);
  }
}

// Animation selection from the same state update() reads. Cars loop CarDrive;
// the bike's clip timeScale tracks the crank cadence in update(); the skate
// clip follows gas/speed per the task (push under power at low speed, glide
// rolling, idle standing).
function firearmIsHeld() {
  const def = weapons && weapons.activeDef ? weapons.activeDef() : null;
  return !!(def && def.kind === 'gun');
}

function tickPlayerAnimations(dt) {
  // Freeze timers and mixers outside play: pause keeps the current pose, and an
  // active bail/emote/ollie never burns down behind the pause/over menu.
  if (state.mode !== 'play') return;
  const rig = rigs[player.vehType || player.type];
  if (!rig) return;
  if (dt <= 0) {
    // Hit-stop can zero sim dt. Keep the mixer posed so Eli never drops to bind T-pose.
    if (rig.mixer) {
      if (!rig.currentAnim) playClip(rig, firearmIsHeld() || player.type === 'walk' ? 'Idle' : 'SkateGlide', { fade: 0 });
      rig.mixer.update(0.016);
    }
    return;
  }
  tickRigSettle(rig, dt);
  if (!rig.mixer) return;
  if (player.type === 'walk') {
    const fs = Math.abs(player.v);
    rig.walkSpeed = lerp(rig.walkSpeed === undefined ? fs : rig.walkSpeed, fs,
      1 - Math.exp(-dt * 10));
  }
  tickCombat(combat, dt, {
    crouch: !!(input.crouch || (player.type === 'walk' && input.brake && Math.abs(player.v) < 1.15)),
    block: !!input.block,
  });
  if (combat.hitReactT > 0 && rig.actions && rig.actions.HitReact) {
    playClip(rig, 'HitReact', { once: true });
    rig.mixer.update(dt);
    return;
  }
  if (combat.dodgeT > 0 && rig.actions && rig.actions.DodgeStep) {
    playClip(rig, 'DodgeStep', { once: true });
    rig.mixer.update(dt);
    return;
  }
  if (combat.blocking && rig.actions && rig.actions.BlockGuard) {
    playClip(rig, 'BlockGuard');
    rig.mixer.update(dt);
    return;
  }
  // Emote override: hold the emote clip until its dt timer runs out (or a
  // trick state cancels it), then fall through to the normal per-frame
  // selection below so locomotion resumes cleanly in every rig category.
  if (rig.emoteT > 0) {
    if (manual || grind || trick.air > 0.0001 || rig.bailT > 0 || input.ollie) {
      rig.emoteT = 0;
    } else {
      rig.emoteT -= dt;
      rig.mixer.update(dt);
      return;
    }
  }
  if (rig.pendingVictory && state.mode === 'play' && !manual && !grind
      && trick.air <= 0.0001 && !(rig.bailT > 0)) {
    rig.pendingVictory = false;
    startEmote('Victory');
    if (rig.emoteT > 0) { rig.mixer.update(dt); return; }
  }
  if (rig.actionT > 0) {
    if (manual || grind || trick.air > 0.0001 || rig.bailT > 0 || input.ollie) {
      rig.actionT = 0;
    } else {
      rig.actionT -= dt;
      rig.mixer.update(dt);
      if (rig.actionT > 0) return;
    }
  }
  if (player.type === 'skate') {
    if (rig.bailT > 0) { // bail() is showing the Bail clip; hold it 1.2 s
      rig.bailT -= dt;
      rig.idleT = 0;
      rig._airPrev = trick.air;
      rig.mixer.update(dt);
      return;
    }
    // Ollie: play the pop clip on takeoff, scaled to the jump's airtime.
    const airNow = trick.air;
    if (rig.ollieT === undefined) rig.ollieT = 0;
    if (airNow > 0.0001 && (rig._airPrev || 0) <= 0.0001 && player.v > 0.3) {
      rig.ollieT = Math.min(1.1, Math.max(0.4, 2 * trick.airV / 9.81));
      playClip(rig, 'SkateOllie');
      const oa = rig.actions && rig.actions.SkateOllie;
      if (oa) oa.timeScale = 1.0 / rig.ollieT;
    }
    rig._airPrev = airNow;
    if (rig.ollieT > 0) {
      rig.ollieT -= dt;
    } else {
      // IdleLook only after 3 s standing still with no gas; playClip guards
      // missing clips and procedural rigs never reach here (no mixer).
      // A small rolling speed still reads as standing: use Idle below 0.6 m/s
      // so the rider never holds the wide SkateGlide balance pose at rest.
      if (player.v < 0.6 && !input.gas) rig.idleT = (rig.idleT || 0) + dt;
      else rig.idleT = 0;
      const steer = (input.right ? 1 : 0) - (input.left ? 1 : 0);
      playClip(rig, skateClip({
        speed: player.v, gas: !!input.gas, brake: !!input.brake, steer,
        idleT: rig.idleT, air: trick.air > 0.0001,
      }));
    }
  } else if (player.type === 'bike') {
    playClip(rig, 'BikePedal');
    const action = rig.actions.BikePedal;
    if (action) {
      const effV = Math.max(player.v, input.gas ? 1.6 : 0);
      action.setEffectiveTimeScale(effV * BIKE_TS_PER_V);
    }
  } else if (player.type === 'walk') {
    const speed = Math.abs(player.v);
    const smoothed = rig.walkSpeed || 0;
    const moving = speed > 0.12 || smoothed > 0.16 || !!input.gas;
    const crouch = !!(input.crouch || input.brake) && speed < 1.15;
    if (trick.air > 0.0001 || (player.lift || 0) > 0.12) {
      playClip(rig, (player.lift || 0) > 0.35 || trick.airV > 0.4 ? 'Jump' : 'Fall');
      rig.mixer.update(dt);
      return;
    }
    if (!moving) {
      if (speed < 0.05 && !input.gas) rig.idleT = (rig.idleT || 0) + dt;
      else rig.idleT = 0;
      // Holding a firearm keeps a live Idle (or crouch idle), never bind pose.
      const idleClip = firearmIsHeld() && !crouch
        ? 'Idle'
        : locomotionClip({ speed, crouch, idleT: rig.idleT, gas: !!input.gas });
      playClip(rig, idleClip);
    } else {
      rig.idleT = 0;
      const clip = locomotionClip({ speed: Math.max(speed, smoothed), crouch, gas: !!input.gas });
      playClip(rig, clip);
      const action = rig.actions[clip] || rig.actions.Walk;
      if (action) {
        // Walk clip is ~1.0 s / ~1.1 m/s at 1x: tie cadence to real ground speed.
        const base = clip === 'Sprint' ? 1.7 : clip === 'Run' ? 1.35 : clip === 'CrouchWalk' ? 0.7 : 1.05;
        const cadence = clamp(Math.max(smoothed, input.gas ? 1.05 : 0.95) / base, 0.85, 2.4);
        action.setEffectiveTimeScale(cadence);
      }
    }
  } else {
    playClip(rig, 'CarDrive');
  }
  rig.mixer.update(dt);
  if (player.type === 'bike') solveBikeRiderIK(rig);
  if (rig.riderMotion) {
    const steer = (input.right ? 1 : 0) - (input.left ? 1 : 0);
    rig.riderMotion.update(dt, player.vehType || player.type, player.v, steer,
      !!input.gas, !!input.brake, trick.air, trick.charge,
      rig.cranks ? rig.cranks.rotation.z : 0);
  }
}

// ------------------------------------------- the Kenney cars (CC0, GLB) ------

// The repo's own car models, placed from the lot records in data/world/ (the old
// Street View positions were not evidence and are being re-derived from photos):
// Turner Lindsey Rd (build_stage_imported_assets) and the US-72 downtown lots. Positions,
// headings and body colours are the Blender stage's numbers, so the fleet lands in the
// same spots in both builds. Kenney models face local -Y, which is +Z once exported.

const CAR_COLORS = [
  [0.82, 0.82, 0.80], [0.30, 0.31, 0.33], [0.05, 0.05, 0.06],
  [0.16, 0.03, 0.025], [0.02, 0.03, 0.07], [0.58, 0.59, 0.61],
];
const CAR_FILES = {
  sedan: 'sedan.glb', truck: 'truck.glb', suv: 'suv.glb',
  luxury: 'suv-luxury.glb', van: 'van.glb', hatch: 'hatchback-sports.glb',
};
const CAR_LEN = { sedan: 4.9, truck: 5.9, suv: 5.2, luxury: 5.2, van: 5.4, hatch: 4.5 };
const CAR_KINDS = ['sedan', 'truck', 'suv'];

function svCars() {
  const cars = [];
  const add = (model, x, y, heading, rgb) => cars.push({ model, x, y, heading, rgb });

  // Turner Lindsey Rd yards, from the 1205/1295 lot records (class D until a photo).
  add('truck', 26.0, -578.0, 180, [0.03, 0.03, 0.035]);              // N1 black truck
  const a779 = -93.8 * Math.PI / 180;
  add('sedan',
      779.1 + (-3.0) * Math.cos(a779) - (-(26.3 / 2 + 2.6)) * Math.sin(a779),
      -884.1 + (-3.0) * Math.sin(a779) + (-(26.3 / 2 + 2.6)) * Math.cos(a779),
      -93.8, [0.32, 0.34, 0.37]);                                     // 779 carport sedan
  add('truck', 120.0, -698.0, Math.atan2(-1, 0.15) * 180 / Math.PI, [0.82, 0.83, 0.82]);
  add('suv', 167.0, -752.0, Math.atan2(0.85, -0.3) * 180 / Math.PI, [0.84, 0.84, 0.82]);
  add('suv', 22.0, -668.0, Math.atan2(0.15, 1.0) * 180 / Math.PI, [0.85, 0.85, 0.83]);
  add('truck', 2.0, -652.0, Math.atan2(1.0, 0.2) * 180 / Math.PI, [0.26, 0.035, 0.03]);
  add('truck', 547.0, -826.0, Math.atan2(0.1, -1.0) * 180 / Math.PI, [0.05, 0.05, 0.055]);
  add('luxury', -18.0, -556.0, Math.atan2(0.2, -1.0) * 180 / Math.PI, [0.12, 0.12, 0.13]);

  // US-72 downtown lots: stall rows, market, motels, pumps and tenants.
  for (let i = 0; i < 11; i++) {
    add(CAR_KINDS[i % 3], 2068.7 + 5.4 * i, -2556.0, 180, CAR_COLORS[i % 6]);
  }
  for (let i = 0; i < 6; i++) {
    add(CAR_KINDS[(i + 1) % 3], 2071.4 + 5.4 * i, -2544.0, 0, CAR_COLORS[(i + 3) % 6]);
  }
  for (let i = 0; i < 9; i++) {
    add(CAR_KINDS[i % 3], 2094.7 + 5.4 * i, -2666.0, 0, CAR_COLORS[(i + 2) % 6]);
  }
  add('sedan', 2055.0, -2620.0, 0, [0.16, 0.03, 0.025]);
  add('truck', 2070.0, -2620.0, 180, [0.82, 0.82, 0.80]);
  add('sedan', 1892.0, -2548.0, 90, [0.62, 0.63, 0.65]);
  add('truck', 1892.0, -2572.0, 90, [0.10, 0.10, 0.12]);
  add('suv', 1892.0, -2596.0, 90, [0.82, 0.82, 0.80]);
  add('sedan', 2252.0, -2682.0, 90, [0.35, 0.36, 0.38]);
  add('truck', 2268.0, -2682.0, 270, [0.82, 0.82, 0.80]);
  add('sedan', 2468.0, -2702.0, 180, [0.02, 0.03, 0.07]);
  add('truck', 1992.0, -2592.0, 0, [0.10, 0.10, 0.12]);
  add('sedan', 2005.0, -2592.0, 0, [0.58, 0.59, 0.61]);
  add('sedan', 2200.0, -2676.0, 0, [0.58, 0.59, 0.61]);
  return cars;
}

const carTemplates = new Map();

// Scale a car to its real length and stand it on the ground, centred on its origin.
function fitCar(holder, targetLen) {
  const box = new THREE.Box3().setFromObject(holder);
  const size = box.getSize(new THREE.Vector3());
  const s = targetLen / Math.max(size.x, size.z, 0.001);
  holder.scale.multiplyScalar(s);
  const fitted = new THREE.Box3().setFromObject(holder);
  const mid = fitted.getCenter(new THREE.Vector3());
  holder.position.set(-mid.x, -fitted.min.y, -mid.z);
}

// Tint a car copy by its recorded body colour. Old Kenney GLBs have one
// colormap material, so the whole mesh tints. New models have separate
// materials: only body/paint materials tint, so glass, tyres, racks and props
// keep their authored look. Shared non-body materials are left untouched.
function tintCarCopy(copy, rgb, newModel) {
  copy.traverse(o => {
    if (!o.isMesh) return;
    o.castShadow = false;
    o.receiveShadow = true;
    const src = Array.isArray(o.material) ? o.material : [o.material];
    const mats = src.map(m => {
      if (!m) return m;
      if (newModel && !/(^|_)(body|paint)(_|$)/i.test(m.name || '')) return m;
      const c = m.clone();
      if (c.color) c.color.setRGB(rgb[0], rgb[1], rgb[2]);
      return c;
    });
    o.material = Array.isArray(o.material) ? mats : mats[0];
  });
}

// New models only (sedan / pickup / suv from models/); old Kenney pruned.
// New models use the shared convention (front -Z); the old Kenney cars face +Z,
// so the new scene is rotated 180 deg before fitCar and every placement reuses
// the same heading math. New pickup replaces the old truck template, and the
// old luxury template uses the new SUV.
async function loadCarTemplate(name, loader) {
  const id = MODEL_IDS.parkedCars[name];
  const fresh = id ? await modelPack.load(id) : null;
  if (fresh && fresh.scene) {
    const holder = new THREE.Group();
    holder.userData.rswNewModel = true;
    const inner = fresh.scene.clone(true);
    inner.rotation.y = Math.PI;
    holder.add(inner);
    fitCar(holder, CAR_LEN[name]);
    carTemplates.set(name, holder);
    modelSources['car.' + name] = 'new:' + id;
    return;
  }
  // Pruned: no old Kenney fallback. Missing new model = no car spawns.
  modelSources['car.' + name] = 'missing-new-model';
}

function loadCars() {
  const loader = new GLTFLoader();
  return Promise.all(Object.keys(CAR_FILES).map(name => loadCarTemplate(name, loader)));
}

// Clone a template, tint its body by the recorded colour and park it on a stall pad.
function placeCars() {
  const group = new THREE.Group();
  const pads = new Paint();
  for (const car of svCars()) {
    const template = carTemplates.get(car.model) || carTemplates.get('sedan');
    if (!template) continue;
    const copy = template.clone(true);
    tintCarCopy(copy, car.rgb, !!template.userData.rswNewModel);
    seatCarOnTerrain(copy, car.x, car.y, car.heading * Math.PI / 180, 0.012);
    copy.userData.rswSeat = { x: car.x, y: car.y, heading: car.heading * Math.PI / 180, offset: 0.012 };
    group.add(copy);
    lbox(pads, COL.asphalt, car.x, car.y,
         car.heading * Math.PI / 180, 0, 0, 0.004, 5.4, 2.7, 0.004);
  }
  groundAuthority.register(() => {
    for (const copy of group.children) {
      const seat = copy.userData && copy.userData.rswSeat;
      if (seat) seatCarOnTerrain(copy, seat.x, seat.y, seat.heading || 0, seat.offset);
    }
  });
  parkedPadsMesh = pads.mesh(paintMat);
  scene.add(parkedPadsMesh);
  scene.add(group);
  return group;
}

// ------------------------------------------ the starter sedan (parts gate) --
// One physical car, parked on the 1295 drive, locked until the spare
// tire, battery and fuel can are found in nearby buildings and installed
// via the context Use prompt; then drivable. While driven, the player
// sedan rig is the car and the parked mesh hides; parked, it is a real obstacle (extraColliders)
// seated on the ground authority like the rest of the fleet. Pose and
// fuel persist in profile flags so it stays where you left it.
function persistStarterCar() {
  if (!survivalProfile.flags || typeof survivalProfile.flags !== 'object') survivalProfile.flags = {};
  survivalProfile.flags.starterCar = serializeStarterCar(starterCar);
  return saveProfileNow();
}
function refreshStarterCarVisual() {
  starterCollider.pts = starterDriving ? [] : starterCarFootprint(starterCar);
  if (!starterCarObj) return;
  starterCarObj.visible = !starterDriving;
  seatCarOnTerrain(starterCarObj, starterCar.x, starterCar.y, starterCar.h, 0.012);
  starterCarObj.userData.rswSeat = { x: starterCar.x, y: starterCar.y, heading: starterCar.h, offset: 0.012 };
}
function placeStarterCar() {
  if (starterCarObj) { refreshStarterCarVisual(); return true; }
  const template = carTemplates.get('sedan');
  if (!template) return false; // missing new model = no car, never an old stand-in
  const copy = template.clone(true);
  tintCarCopy(copy, [0.16, 0.34, 0.38], !!template.userData.rswNewModel);
  collapseStaticClone(copy, { castShadow: false, receiveShadow: true });
  copy.name = 'starter-car';
  starterCarObj = copy;
  scene.add(copy);
  if (!extraColliders.includes(starterCollider)) extraColliders.push(starterCollider);
  groundAuthority.register((height) => {
    if (starterCarObj && !starterDriving) {
      seatCarOnTerrain(starterCarObj, starterCar.x, starterCar.y, starterCar.h, 0.012);
    }
  });
  refreshStarterCarVisual();
  window.__rsw.starterCar = () => ({ ...serializeStarterCar(starterCar), driving: starterDriving });
  window.__rsw.carParts = () => ({
    parts: { ...starterCar.parts }, unlocked: starterCar.unlocked,
    legacyUnlocked: starterCar.legacyUnlocked, guide: carPartGuideLine(starterCar),
    locations: CAR_PARTS.map((q) => ({ id: q.id, x: q.x, y: q.y, place: q.place })),
  });
  window.__rsw.starterCarObj = starterCarObj;
  return true;
}
// Part props inside their buildings, reusing the boot-loaded loot models
// (crate/toolbox/fuelcan): peek only, never a new preload. A missing
// template spawns nothing — the guide marker and Use prompt still work.
function placeCarPartMarkers() {
  if (carPartMarkers) { refreshCarPartMarkers(); return true; }
  const group = new THREE.Group();
  group.name = 'car-part-pickups';
  const byId = new Map();
  for (const part of CAR_PARTS) {
    const tpl = modelPack.peek(part.modelId);
    if (!tpl || typeof tpl.clone !== 'function') continue;
    const copy = collapseStaticClone(tpl.clone(true));
    copy.name = 'car-part-' + part.id;
    copy.position.set(part.x, groundHeight(part.x, part.y) + 0.02, -part.y);
    copy.userData.rswSeat = { x: part.x, y: part.y, offset: 0.02 };
    group.add(copy);
    byId.set(part.id, copy);
  }
  scene.add(group);
  groundAuthority.register((height) => {
    for (const copy of byId.values()) {
      const seat = copy.userData && copy.userData.rswSeat;
      if (seat) copy.position.y = height(seat.x, seat.y) + seat.offset;
    }
  });
  carPartMarkers = { group, byId };
  refreshCarPartMarkers();
  window.__rsw.carPartMarkers = carPartMarkers;
  return true;
}
function refreshCarPartMarkers() {
  if (!carPartMarkers) return;
  for (const [id, copy] of carPartMarkers.byId) {
    copy.visible = starterCar.parts[id] === 'missing';
  }
}
function carPartSay(line, secs) {
  toast(line, secs || 3);
  if (survival && survival.hud) survival.hud.toast(line, secs || 3);
}
function takeCarPartHere(id) {
  const r = takeCarPart(starterCar, id);
  if (!r.ok) return false;
  starterCar = r.car;
  persistStarterCar();
  refreshCarPartMarkers();
  carPartSay(r.message, 3.4);
  sound('point');
  syncUseButton();
  return true;
}
function installCarPartHere() {
  if (!nearStarterCar(starterCar, player)) return false;
  const r = installCarPart(starterCar);
  if (!r.ok) return false;
  starterCar = r.car;
  state.fuel = starterCar.fuel;
  starterLowWarned = isLowFuel(state.fuel);
  persistStarterCar();
  refreshCarPartMarkers();
  carPartSay(r.message, r.unlockedNow ? 4.5 : 3.4);
  if (r.unlockedNow) {
    const before = storyState.nathanContact;
    storyState = maybeOfferNathanContact(storyState, true);
    if (storyState.nathanContact === 'pending' && before !== 'pending') {
      persistStory();
      setTimeout(() => { radioStaticBurst(2); carPartSay('Bag radio crackles — a voice: “Transmitter’s nearly live. Who’s out there?” Pause to answer.', 5); }, 4800);
    }
  }
  sound('point');
  syncUseButton();
  return true;
}
function inspectStarterCarHere() {
  if (!nearStarterCar(starterCar, player)) return false;
  const missing = missingCarParts(starterCar);
  const line = starterCar.unlocked
    ? 'Sedan — fuel ' + Math.round(starterCar.fuel) + '. She runs.'
    : 'Sedan will not run. Needs: '
      + missing.map((q) => q.name + ' (' + q.place + ')').join('; ') + '.';
  carPartSay(line, 4.5);
  return true;
}
function syncStarterCarFromPlayer() {
  starterCar = normalizeStarterCar({
    ...starterCar, x: player.x, y: player.y, h: player.h, fuel: state.fuel,
  });
}
// Park wherever the car stopped and step out beside it. Used by exit,
// vehicle switches, death/dawn and leaving survival, so the car can
// never duplicate or vanish with the rig.
function parkStarterCarHere() {
  if (!starterDriving) return false;
  syncStarterCarFromPlayer();
  const exited = exitStarterCar(starterCar, player);
  starterCar = exited.car;
  starterDriving = false;
  starterCollider.pts = []; // do not collide with ourselves while stepping out
  let spot = exited.player;
  for (const cand of exited.candidates) {
    const push = pushOut(cand.x, cand.y, 0.35);
    const push2 = pushOutExtra(cand.x, cand.y, 0.35);
    if (!push[2] && !push2[2]) { spot = cand; break; }
  }
  player.x = spot.x;
  player.y = spot.y;
  player.h = exited.player.h;
  player.v = 0;
  player.z = groundHeight(player.x, player.y);
  refreshStarterCarVisual();
  persistStarterCar();
  return true;
}
function enterStarterCarHere() {
  if (!state.survival || buildMode || starterDriving) return false;
  const entered = enterStarterCar(starterCar, player);
  if (!entered.ok) return false;
  starterCar = entered.car;
  player.x = entered.player.x;
  player.y = entered.player.y;
  player.h = entered.player.h;
  player.v = 0;
  player.z = groundHeight(player.x, player.y);
  state.fuel = entered.player.fuel;
  starterLowWarned = isLowFuel(state.fuel);
  // The parts gate is the unlock for this car; it overrides the Day-5
  // menu gate for this car only, scoped to this one setVeh call. A
  // locked sedan never reaches here (enterStarterCar refuses).
  vehGateBypass = true;
  const okSet = setVeh('car');
  vehGateBypass = false;
  if (okSet === false) return false;
  starterDriving = true;
  starterSaveT = 0;
  sound('car-door');
  refreshStarterCarVisual();
  const line = 'Sedan — fuel ' + Math.round(state.fuel)
    + ' (about ' + (fuelRangeM(state.fuel) / 1000).toFixed(1) + ' km). Use when stopped to park.';
  toast(line, 3);
  if (survival && survival.hud) survival.hud.toast(line, 3);
  syncUseButton();
  return true;
}
function exitStarterCarHere() {
  if (!starterDriving || !canExitStarterCar({ driving: true, speed: player.v })) return false;
  parkStarterCarHere();
  setVeh('walk');
  sound('car-door');
  const line = 'Parked. Fuel ' + Math.round(starterCar.fuel) + ' left in the sedan.';
  toast(line, 2.4);
  if (survival && survival.hud) survival.hud.toast(line, 2.4);
  syncUseButton();
  return true;
}
function starterUseAction() {
  if (!state.survival) return null;
  if (starterDriving) {
    return canExitStarterCar({ driving: true, speed: player.v })
      ? { kind: 'exit-car', label: 'Park sedan' } : null;
  }
  const motor = rigCat(player.type) === 'car' || rigCat(player.type) === 'pickup'
    || rigCat(player.type) === 'suv';
  if (motor || !nearStarterCar(starterCar, player)) return null;
  if (starterCar.unlocked) return { kind: 'drive-car', label: 'Drive sedan' };
  const carried = carriedCarParts(starterCar);
  if (carried.length) {
    return { kind: 'install-car-part', label: 'Install ' + carried[0].name };
  }
  return { kind: 'inspect-car', label: 'Check sedan' };
}

// --------------------------------------- ambient traffic, minimap, governor --
// Traffic: a graph snapped from the town.roads polylines (vertices within 2 m
// share a node, each polyline segment is an edge). Cars random-walk it, taking
// a random non-U-turn edge at junctions. The minimap is a JS-created canvas;
// the governor steps pixel ratio (then shadows) down if fps stays low, and
// only steps back up on a vehicle change (setVeh -> resetGovernor).

const TRAFFIC_N = 12;
const TRAFFIC_COLORS = [...CAR_COLORS,
  [0.55, 0.10, 0.07], [0.07, 0.24, 0.42], [0.62, 0.52, 0.18], [0.15, 0.35, 0.22]];
const trafficCars = [];
let trafficGraph = null; // {nodes: [{x,y,edges}], edges: [{a,b,len}]}
let trafficGroup = null;
let trafficStats = null;

function buildTrafficGraph() {
  const nodes = [], edges = [], byKey = new Map(), grid = new Map();
  const nodeFor = (x, y) => {
    const cx = Math.floor(x / 2), cy = Math.floor(y / 2);
    for (let gx = cx - 1; gx <= cx + 1; gx++) for (let gy = cy - 1; gy <= cy + 1; gy++) {
      const cell = grid.get(gx + ',' + gy);
      if (!cell) continue;
      for (const id of cell) {
        const n = nodes[id], dx = n.x - x, dy = n.y - y;
        if (dx * dx + dy * dy <= 4) return id;
      }
    }
    const id = nodes.length;
    nodes.push({ x, y, edges: [] });
    const k = cx + ',' + cy;
    if (!grid.has(k)) grid.set(k, []);
    grid.get(k).push(id);
    return id;
  };
  for (const r of town.roads || []) {
    if (r.highway === 'path' || r.highway === 'footway' || r.highway === 'track') continue;
    const pts = r.pts || r;
    if (!pts || pts.length < 2) continue;
    let prev = nodeFor(pts[0][0], pts[0][1]);
    for (let i = 1; i < pts.length; i++) {
      const cur = nodeFor(pts[i][0], pts[i][1]);
      if (cur !== prev) {
        const a = nodes[prev], b = nodes[cur];
        const len = Math.hypot(b.x - a.x, b.y - a.y);
        const key = prev < cur ? prev + '_' + cur : cur + '_' + prev;
        if (len > 0.05 && !byKey.has(key)) {
          const ei = edges.length;
          edges.push({ a: prev, b: cur, len });
          byKey.set(key, ei);
          a.edges.push(ei);
          b.edges.push(ei);
        }
      }
      prev = cur;
    }
  }
  return { nodes, edges };
}

function trafficEdgeDir(e, dir) {
  const a = trafficGraph.nodes[e.a], b = trafficGraph.nodes[e.b], s = dir > 0 ? 1 : -1;
  return [(b.x - a.x) / e.len * s, (b.y - a.y) / e.len * s];
}

function placeTrafficCar(car, ei, dir, s) {
  const e = trafficGraph.edges[ei];
  car.edge = ei; car.dir = dir; car.s = clamp(s, 0, e.len); car.farT = 0;
  const a = trafficGraph.nodes[e.a], b = trafficGraph.nodes[e.b];
  const t = dir > 0 ? car.s / e.len : 1 - car.s / e.len;
  car.x = a.x + (b.x - a.x) * t;
  car.y = a.y + (b.y - a.y) * t;
  const d = trafficEdgeDir(e, dir);
  car.dx = d[0]; car.dy = d[1];
  car.yaw = Math.PI - Math.atan2(d[0], d[1]);
}

function seatCarOnTerrain(obj, x, y, headingRad, offset) {
  if (!obj) return;
  const g = carGrounding(x, y, headingRad || 0, (px, py) => groundHeight(px, py));
  obj.position.set(x, g.seatY + (offset || 0), -y);
  obj.rotation.order = 'YXZ';
  obj.rotation.y = Math.PI - (headingRad || 0);
  obj.rotation.x = g.pitch;
  obj.rotation.z = g.roll;
}

function applyTrafficTransform(car) {
  const heading = Math.atan2(car.dx || 0, car.dy || 1);
  seatCarOnTerrain(car.obj, car.x, car.y, heading, 0.02);
  car.obj.rotation.y = car.yaw;
}

function randomEdgeNear(x, y, minD, maxD, tries) {
  const es = trafficGraph.edges;
  if (!es.length) return -1;
  for (let i = 0; i < (tries || 60); i++) {
    const ei = (Math.random() * es.length) | 0, e = es[ei];
    const a = trafficGraph.nodes[e.a], b = trafficGraph.nodes[e.b];
    const d = Math.hypot((a.x + b.x) / 2 - x, (a.y + b.y) / 2 - y);
    if (d >= minD && d <= maxD) return ei;
  }
  return -1;
}

function initTraffic() {
  if (trafficGroup || !carTemplates.size) return;
  trafficGraph = buildTrafficGraph();
  if (!trafficGraph.edges.length) return;
  const ref = town.spawn || player;
  const near = [];
  trafficGraph.edges.forEach((e, ei) => {
    const a = trafficGraph.nodes[e.a], b = trafficGraph.nodes[e.b];
    const d = Math.hypot((a.x + b.x) / 2 - ref.x, (a.y + b.y) / 2 - ref.y);
    if (d >= 35 && d < 600) near.push({ ei, d });
  });
  near.sort((p, q) => p.d - q.d);
  // Bias the first cars ahead of spawn so traffic is in the opening view.
  const fwd = { x: Math.sin(ref.h || 0), y: Math.cos(ref.h || 0) };
  const aheadNear = near.filter(o => {
    const a = trafficGraph.nodes[trafficGraph.edges[o.ei].a];
    const b = trafficGraph.nodes[trafficGraph.edges[o.ei].b];
    return o.d < 300 && ((a.x + b.x) / 2 - ref.x) * fwd.x + ((a.y + b.y) / 2 - ref.y) * fwd.y > 0;
  });
  trafficGroup = new THREE.Group();
  trafficGroup.name = 'traffic'; // probe handle: teardown restores its visibility
  scene.add(trafficGroup);
  const kinds = ['sedan', 'truck', 'suv'];
  for (let i = 0; i < TRAFFIC_N; i++) {
    const tpl = carTemplates.get(kinds[i % 3]) || carTemplates.get('sedan');
    if (!tpl) continue;
    const obj = tpl.clone(true);
    const rgb = TRAFFIC_COLORS[i % TRAFFIC_COLORS.length];
    tintCarCopy(obj, rgb, !!tpl.userData.rswNewModel);
    collapseStaticClone(obj, { castShadow: false, receiveShadow: true });
    trafficGroup.add(obj);
    const car = { obj, edge: 0, dir: 1, s: 0, x: 0, y: 0, dx: 0, dy: 0, yaw: 0,
                  speed: 0, cruise: 7 + Math.random() * 5, farT: 0,
                  halfLen: (CAR_LEN[kinds[i % 3]] || 4.9) / 2 };
    let ei;
    if (i < 4 && aheadNear.length) {
      const wantD = [55, 100, 160, 240][i];
      let bestAhead = aheadNear[0];
      for (const o of aheadNear) if (Math.abs(o.d - wantD) < Math.abs(bestAhead.d - wantD)) bestAhead = o;
      ei = bestAhead.ei;
    } else if (near.length && i < 4) ei = near[Math.min(near.length - 1, 2 + i * 10)].ei;
    else if (near.length) ei = near[(Math.random() * near.length) | 0].ei;
    else ei = (Math.random() * trafficGraph.edges.length) | 0;
    const e = trafficGraph.edges[ei];
    placeTrafficCar(car, ei, Math.random() < 0.5 ? -1 : 1, e.len * (0.25 + Math.random() * 0.5));
    car.speed = car.cruise * 0.6;
    applyTrafficTransform(car);
    trafficCars.push(car);
  }
  trafficStats = { nodes: trafficGraph.nodes.length, edges: trafficGraph.edges.length,
                   cars: trafficCars.length,
                   speeds: trafficCars.map(c => +c.cruise.toFixed(1)) };
  console.log('[rsw] ambient traffic: ' + trafficStats.nodes + ' nodes, ' +
    trafficStats.edges + ' edges, ' + trafficStats.cars + ' cars');
  Object.assign(window.__rsw, { trafficCars, trafficGraph, trafficStats });
  drawMinimap();
}

function lerpAngle(a, b, t) {
  let d = (b - a) % (Math.PI * 2);
  if (d > Math.PI) d -= Math.PI * 2;
  if (d < -Math.PI) d += Math.PI * 2;
  return a + d * t;
}

function updateTraffic(dt) {
  if (!trafficGraph || !trafficCars.length || dt <= 0) return;
  const nodes = trafficGraph.nodes, edges = trafficGraph.edges;
  for (const car of trafficCars) {
    let e = edges[car.edge];
    if (!e) continue;
    let d = trafficEdgeDir(e, car.dir);
    // Player-as-obstacle (traffic side): project the player (any vehType, via
    // VEH dims) into the car's frame; inside the forward corridor the car
    // follows a braking profile to a standstill gap instead of driving into
    // them (the old flat 6 m centre-distance stop overshot: braking from
    // cruise needs up to ~18 m). Vehicles: 1.2 m gap, 3.2 m/s^2 profile.
    // Skate/bike riders: gentler 2.2 m/s^2 profile, larger 2.0 m gap (cars
    // slow earlier and wait further back). Player behind (ahead<=0) never
    // brakes the car — no brake-checks. Uses the smoothed heading (dx,dy),
    // not the current edge dir, so braking survives node/edge changes.
    // Lanes do not exist in the centreline graph, so this is brake-only.
    let target = car.cruise;
    {
      const pdx = car.dx || d[0], pdy = car.dy || d[1];
      const prx = player.x - car.x, pry = player.y - car.y;
      const ahead = prx * pdx + pry * pdy;
      if (ahead > 0) {
        const pvx = Math.sin(player.h || 0), pvy = Math.cos(player.h || 0);
        const ca = Math.abs(pvx * pdx + pvy * pdy), sa = Math.abs(pvx * pdy - pvy * pdx);
        const PV = VEH[player.vehType || player.type] || VEH.skate;
        const phAlong = ca * PV.len / 2 + sa * PV.w / 2;
        const phLat = sa * PV.len / 2 + ca * PV.w / 2;
        const lat = Math.abs(prx * pdy - pry * pdx);
        if (lat < 1.35 + phLat + 0.25) {
          const gap = ahead - car.halfLen - phAlong;
          const small = player.type === 'skate' || player.type === 'bike' || player.type === 'walk';
          const stopGap = small ? 2.0 : 1.2, profA = small ? 2.2 : 3.2;
          const pvAlong = (player.v || 0) * (pvx * pdx + pvy * pdy);
          const slack = Math.max(0, gap - stopGap);
          target = clamp(pvAlong + Math.sqrt(2 * profA * slack), 0, car.cruise);
        }
      }
    }
    car.speed += clamp(target - car.speed, -4 * dt, 2.5 * dt);
    car.s += car.speed * dt;
    let guard = 0;
    while (car.s >= e.len && guard++ < 8) {
      car.s -= e.len;
      const nodeId = car.dir > 0 ? e.b : e.a;
      const opts = nodes[nodeId].edges.filter(x => x !== car.edge);
      if (!opts.length) { // dead end: turn around on the same edge
        car.dir *= -1;
        car.s = e.len - car.s;
      } else {
        const ne = opts[(Math.random() * opts.length) | 0];
        car.dir = edges[ne].a === nodeId ? 1 : -1;
        car.edge = ne;
        e = edges[ne];
      }
    }
    if (car.s > e.len) car.s = e.len * 0.99;
    if (car.s < 0) car.s = 0;
    const a = nodes[e.a], b = nodes[e.b];
    const t = car.dir > 0 ? car.s / e.len : 1 - car.s / e.len;
    car.x = a.x + (b.x - a.x) * t;
    car.y = a.y + (b.y - a.y) * t;
    d = trafficEdgeDir(e, car.dir);
    car.dx = d[0]; car.dy = d[1];
    car.yaw = lerpAngle(car.yaw, Math.PI - Math.atan2(d[0], d[1]), 1 - Math.exp(-dt * 7));
    applyTrafficTransform(car);
    // Respawn far cars near the player (shortcut: random edge search, <=80 tries).
    const pd = Math.hypot(player.x - car.x, player.y - car.y);
    const trafficView = COARSE_POINTER ? 140 : 520;
    if (car.obj) car.obj.visible = pd <= trafficView;
    if (pd > 900) {
      car.farT += dt;
      if (car.farT > 20) {
        const ei = randomEdgeNear(player.x, player.y, 300, 500, 80);
        if (ei >= 0) {
          placeTrafficCar(car, ei, Math.random() < 0.5 ? -1 : 1,
                          edges[ei].len * Math.random());
          car.speed = car.cruise * 0.6;
          applyTrafficTransform(car);
        }
        car.farT = 0;
      }
    } else car.farT = 0;
    // Player push-out in the car's frame (oriented box ~2.2m circle scale: a
    // plain 2.2m centre circle embeds the player in a 5-6m body head-on);
    // a hit at speed bails (existing scoring path).
    const rx = player.x - car.x, ry = player.y - car.y;
    const along = rx * car.dx + ry * car.dy;
    const plat = -rx * car.dy + ry * car.dx;
    const hl = car.halfLen + 0.35, hw = 1.35;
    if (Math.abs(along) < hl && Math.abs(plat) < hw) {
      const sp = player.v;
      let na = along, nl = plat;
      if (hl - Math.abs(along) < hw - Math.abs(plat)) na = (along >= 0 ? 1 : -1) * hl;
      else nl = (plat >= 0 ? 1 : -1) * hw;
      // perp axis (-dy, dx): pos = car + dir*na + perp*nl
      player.x = car.x + car.dx * na - car.dy * nl;
      player.y = car.y + car.dy * na + car.dx * nl;
      if (sp > 3) bail();
    }
    // Near miss (Traffic Dodge challenge): passing within 1.5 m of this car's
    // body box at speed, without being inside it (inside = the hit above).
    // Per-car 4 s cooldown so one pass counts once. dt-driven: pause-safe.
    car.nearCd = Math.max(0, (car.nearCd || 0) - dt);
    if (player.v > 6 && car.nearCd <= 0) {
      const ex = Math.max(Math.abs(along) - car.halfLen, 0);
      const ey = Math.max(Math.abs(plat) - 1.35, 0);
      const edgeD = Math.hypot(ex, ey);
      const inside = Math.abs(along) < car.halfLen && Math.abs(plat) < 1.35;
      if (!inside && edgeD > 0.05 && edgeD < 1.5) {
        car.nearCd = 4;
        chalAdd('dodge', 1);
      }
    }
  }
}

// Downtown pedestrians: all five rider variants on their Walk clip, walking
// town road polylines offset onto a sidewalk side. Each walker has its own
// AnimationMixer (cloneSkinnedScene) and the same look upgrade as the player.
// Driven from update(), so title/paused/over freezes them exactly like traffic.
// A social layer (character_social.js) pauses them for waves and greetings.
const PED_N = 8, PED_SPEED = 1.4, PED_TS = 1.77, PED_OFFSET = 3.2;
const PED_KINDS = ['B', 'C', 'D', 'E', 'A', 'B', 'C', 'D'];
const PED_NAMES = ['Nell', 'Cole', 'Maya', 'Hank', 'Rosa', 'Beau', 'Ada', 'Willa'];
const PED_ONE_SHOT = new Set(['EmoteWave', 'Point', 'Victory']);
const pedTemplates = {}; // 'A'..'E' -> gltf (all rider variants; loaded in initPlayerVehicles)
const pedestrians = [];
let social = null;
window.__rsw.pedestrians = pedestrians;
let pedPathsAll = [], pedPathsDowntown = []; // {pts, cum, total, minD, highway}

function buildPedPaths() {
  const anchor = town.spawn || player;
  const all = [];
  for (const r of town.roads || []) {
    if (r.highway === 'path' || r.highway === 'footway' || r.highway === 'track') continue;
    const pts = r.pts || r;
    if (!pts || pts.length < 2) continue;
    const cum = [0];
    let minD = Infinity;
    for (let i = 0; i < pts.length; i++) {
      if (i) cum.push(cum[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
      minD = Math.min(minD, Math.hypot(pts[i][0] - anchor.x, pts[i][1] - anchor.y));
    }
    if (cum[cum.length - 1] < 40) continue;
    all.push({ pts, cum, total: cum[cum.length - 1], minD, highway: r.highway || '' });
  }
  all.sort((a, b) => a.minD - b.minD);
  pedPathsAll = all;
  pedPathsDowntown = all.filter(p => p.minD <= 500);
  if (pedPathsDowntown.length < PED_N) pedPathsDowntown = all.slice(0, Math.max(PED_N, all.length));
}

function pedPointAt(path, s) {
  s = clamp(s, 0, path.total);
  let i = 0;
  while (i < path.cum.length - 2 && path.cum[i + 1] < s) i++;
  const a = path.pts[i], b = path.pts[i + 1];
  const segLen = (path.cum[i + 1] - path.cum[i]) || 1e-6, t = (s - path.cum[i]) / segLen;
  return { x: a[0] + (b[0] - a[0]) * t, y: a[1] + (b[1] - a[1]) * t,
           dx: (b[0] - a[0]) / segLen, dy: (b[1] - a[1]) / segLen };
}

function applyPedTransform(ped, dt) {
  const pt = pedPointAt(ped.path, ped.s);
  // Offset on the polyline's fixed sidewalk side (canonical segment perp),
  // so ping-ponging at the ends keeps the walker on the same sidewalk.
  ped.x = pt.x - pt.dy * ped.side * PED_OFFSET;
  ped.y = pt.y + pt.dx * ped.side * PED_OFFSET;
  ped.dx = pt.dx * ped.dir; ped.dy = pt.dy * ped.dir;
  let targetH = Math.atan2(ped.dx, ped.dy);
  let turnRate = 6;
  // Social face target (another walker or the player): turn in place toward
  // them while the path hold is active, then ease back onto the path heading.
  if (Number.isFinite(ped.faceX) && Number.isFinite(ped.faceY)) {
    const fx = ped.faceX - ped.x, fy = ped.faceY - ped.y;
    if (Math.hypot(fx, fy) > 0.08) { targetH = Math.atan2(fx, fy); turnRate = 9; }
  }
  ped.h = (!dt || ped.h === null || ped.h === undefined)
    ? targetH : lerpAngle(ped.h, targetH, 1 - Math.exp(-dt * turnRate));
  ped.obj.position.set(ped.x, groundHeight(ped.x, ped.y) + 0.02, -ped.y);
  ped.obj.rotation.y = Math.PI / 2 - ped.h; // same root yaw as the player rig
}

function placePedestrian(ped, path, s, dir) {
  ped.path = path; ped.s = clamp(s, 0, path.total); ped.dir = dir < 0 ? -1 : 1;
  ped.farT = 0; ped.h = null;
  ped.socialHoldT = 0; ped.faceX = null; ped.faceY = null;
  applyPedTransform(ped, 0);
}

function relocatePedestrian(ped) {
  // shortcut: random point search (<=80 tries), same pattern as traffic respawn.
  const fx = Math.sin(player.h || 0), fy = Math.cos(player.h || 0);
  let best = null;
  for (let i = 0; i < 80; i++) {
    const path = pedPathsAll[(Math.random() * pedPathsAll.length) | 0];
    if (!path) continue;
    const s = Math.random() * path.total, pt = pedPointAt(path, s);
    const x = pt.x - pt.dy * ped.side * PED_OFFSET, y = pt.y + pt.dx * ped.side * PED_OFFSET;
    const d = Math.hypot(x - player.x, y - player.y);
    if (d < 200 || d > 400) continue;
    const ahead = (x - player.x) * fx + (y - player.y) * fy;
    if (ahead > 0) { best = { path, s }; break; }
    if (!best) best = { path, s };
  }
  if (best) {
    placePedestrian(ped, best.path, best.s, Math.random() < 0.5 ? -1 : 1);
    if (ped.actions) playPedClip(ped, 'Walk', { fade: 0 });
  }
}

// One pedestrian's clip handoff: Walk and Idle loop, waves/points play once and
// hold their last frame until social calls Walk again. Missing clips are safe.
function playPedClip(ped, name, opts = {}) {
  const next = ped && ped.actions && ped.actions[name];
  if (!next) return false;
  const prevName = ped.currentAnim;
  const fade = opts.fade !== undefined ? Math.max(0, +opts.fade || 0) : 0.22;
  const once = opts.loop !== undefined ? !opts.loop : PED_ONE_SHOT.has(name);
  const ts = opts.timeScale !== undefined ? +opts.timeScale
    : (name === 'Walk' ? PED_TS : 1);
  if (prevName === name) {
    if (!once) next.setEffectiveTimeScale(Number.isFinite(ts) ? ts : 1);
    return true;
  }
  const prev = prevName ? ped.actions[prevName] : null;
  next.reset();
  next.setLoop(once ? THREE.LoopOnce : THREE.LoopRepeat, once ? 1 : Infinity);
  next.clampWhenFinished = once;
  next.setEffectiveWeight(1);
  next.setEffectiveTimeScale(Number.isFinite(ts) ? ts : 1);
  next.play();
  if (prev && prev !== next) {
    if (fade > 0) { next.fadeIn(fade); prev.fadeOut(fade); }
    else prev.stop();
  } else if (fade > 0 && !prevName) {
    next.fadeIn(Math.min(fade, 0.12));
  }
  ped.currentAnim = name;
  return true;
}

function initSocial() {
  if (social) return social;
  social = createCharacterSocial({
    scene, camera,
    getPeds: () => pedestrians,
    getPlayer: () => ({
      x: player.x, y: player.y, h: player.h, v: player.v,
      onFoot: player.type === 'walk' || player.vehType === 'walk',
      type: player.type,
    }),
    getActive: () => state.mode === 'play' && !buildMode && !photoMode && !state.survival,
    playPedClip,
  });
  window.__rsw.social = social;
  window.__rsw.playPedClip = playPedClip;
  return social;
}

function initPedestrians() {
  initSocial();
  const haveAny = Object.keys(pedTemplates).some(k => pedTemplates[k]);
  if (pedestrians.length || !haveAny) return;
  if (!town.roads || !town.roads.length) return;
  buildPedPaths();
  if (!pedPathsDowntown.length) return;
  const anchor = town.spawn || player;
  for (let i = 0; i < PED_N; i++) {
    let kind = PED_KINDS[i % PED_KINDS.length];
    let tpl = pedTemplates[kind];
    if (!tpl) {
      kind = Object.keys(pedTemplates).find(k => pedTemplates[k]) || kind;
      tpl = pedTemplates[kind];
    }
    if (!tpl) continue;
    const walkClip = (tpl.animations || []).find(c => c.name === 'Walk');
    if (!walkClip) continue;
    const clone = cloneSkinnedScene(tpl.scene);
    enhanceRiderClone(clone, tpl, kind, { pedestrian: true });
    // Walkers stay shadow-cheap: the soft contact shadow grounds them instead.
    clone.traverse(o => { if (o.isMesh) { o.castShadow = false; o.receiveShadow = true; } });
    const holder = new THREE.Group();
    holder.rotation.y = GLB_YAW_TO_RIG; // same orientation wrap as the player rider
    holder.add(clone);
    const obj = new THREE.Group();
    obj.add(holder);
    const shadow = createContactShadow(0.46, 0.25);
    shadow.position.y = 0.006;
    obj.add(shadow);
    scene.add(obj);
    const mixer = new THREE.AnimationMixer(clone);
    const actions = {};
    for (const clip of tpl.animations || []) {
      const a = mixer.clipAction(clip);
      a.setLoop(THREE.LoopRepeat, Infinity);
      actions[clip.name] = a;
    }
    const pack = peekAnimPack();
    if (pack && pack.clips) bindAnimPack(mixer, actions, pack.clips);
    const action = actions.Walk;
    if (!action) { scene.remove(obj); continue; }
    action.timeScale = PED_TS; // clip authored 0.79 m/s at 1x; 1.4/0.79 ~= 1.77
    action.time = Math.random() * (walkClip.duration || 2);
    action.play();
    const ped = { obj, mixer, action, actions, currentAnim: 'Walk', kind,
                  name: PED_NAMES[i % PED_NAMES.length],
                  x: 0, y: 0, dx: 0, dy: 1, h: null,
                  side: i % 2 === 0 ? 1 : -1, s: 0, dir: 1, path: null, farT: 0, speed: PED_SPEED,
                  socialHoldT: 0, faceX: null, faceY: null, socialCooldown: 0 };
    if (i === 0) {
      // First walker on the spawn road, ~35 m past the spawn point.
      const path = pedPathsDowntown[0];
      let bestS = 0, bd = Infinity;
      path.pts.forEach((p, j) => {
        const d = Math.hypot(p[0] - anchor.x, p[1] - anchor.y);
        if (d < bd) { bd = d; bestS = path.cum[j]; }
      });
      placePedestrian(ped, path, clamp(bestS + 35, 5, Math.max(5, path.total - 5)), 1);
    } else {
      const path = pedPathsDowntown[(Math.random() * pedPathsDowntown.length) | 0];
      placePedestrian(ped, path, path.total * (0.15 + Math.random() * 0.7),
                      Math.random() < 0.5 ? -1 : 1);
    }
    pedestrians.push(ped);
  }
  if (state.survival) setPedestriansHidden(true);
  window.__rsw.pedestrians = pedestrians;
  if (window.__rswMark) window.__rswMark('rsw:peds-done');
  const kinds = pedestrians.reduce((m, p) => { m[p.kind] = (m[p.kind] || 0) + 1; return m; }, {});
  console.log('[rsw] pedestrians: ' + pedestrians.length + ' (' +
    Object.entries(kinds).map(([k, n]) => n + ' ' + k).join(', ') + '), downtown paths ' +
    pedPathsDowntown.length + '/' + pedPathsAll.length + ', social ready');
}

// Survival has no pedestrians: hide them and skip their update/social loop.
// Called on mode switches and after late pedestrian creation.
function setPedestriansHidden(hidden) {
  for (const ped of pedestrians) {
    if (ped && ped.obj) ped.obj.visible = !hidden;
  }
}

function updatePedestrians(dt) {
  if (!pedestrians.length || dt <= 0) return;
  for (const ped of pedestrians) {
    if (!ped.path) continue;
    const held = (Number(ped.socialHoldT) || 0) > 0;
    if (!held) {
      ped.s += ped.dir * ped.speed * dt;
      if (ped.s >= ped.path.total) { ped.s = ped.path.total; ped.dir = -1; }
      else if (ped.s <= 0) { ped.s = 0; ped.dir = 1; }
    }
    // Safety net: after a social hold (or a cleared run), any emote/idle that
    // was not handed back to Walk returns here so nobody moonwalks.
    if (!held && ped.currentAnim && ped.currentAnim !== 'Walk') {
      playPedClip(ped, 'Walk', { fade: 0.24 });
    }
    applyPedTransform(ped, dt);
    ped.mixer.update(dt); // keep wave/idle moving while a hold pauses the path
    const pd = Math.hypot(player.x - ped.x, player.y - ped.y);
    // Phone: walkers past the near street stay simulated but stop submitting
    // five skinned draws each. Downtown free skate still shows the close ones.
    if (COARSE_POINTER && ped.obj) ped.obj.visible = pd <= 190;
    if (pd > 700) {
      ped.farT += dt;
      if (ped.farT > 20) { relocatePedestrian(ped); ped.farT = 0; }
    } else ped.farT = 0;
  }
}

// Minimap: ~700 m window centred on the player, north up. Created here (not in
// index.html); pointer-events none so touch buttons underneath still work.
const minimapCanvas = document.createElement('canvas');
minimapCanvas.id = 'minimap';
minimapCanvas.width = 150;
minimapCanvas.height = 150;
minimapCanvas.style.cssText = 'position:fixed;right:calc(10px + env(safe-area-inset-right,0px));bottom:calc(104px + env(safe-area-inset-bottom,0px));width:150px;height:150px;' +
  'z-index:6;pointer-events:none;background:rgba(10,14,18,.72);' +
  'border:1px solid rgba(255,255,255,.28);border-radius:10px;';
document.body.appendChild(minimapCanvas);
window.__rsw.minimap = minimapCanvas;
let minimapT = 1, minimapLX = 1e9, minimapLY = 1e9;

// Minimap landmark labels, derived once from town data (fixed ±350 m window,
// no zoom): Town Hall + downtown church centroids, Turner Lindsey at its
// south-end road point, and the US-72 strip at photo station 8.
let landmarkLabels = null;
function minimapLandmarks() {
  if (landmarkLabels) return landmarkLabels;
  if (!town.roads || !town.roads.length) return []; // town data not in yet; retry next draw
  // Town Hall / Church centroids from town.json building records (OSM
  // way/454893077, way/642669371): the runtime town.buildings arrays strip
  // names/kinds, so these two are constants (re-derive if the data changes).
  landmarkLabels = [
    { label: 'Town Hall', x: 2317.7, y: -2553.1 },
    { label: 'Church', x: 2503.8, y: -2428.7 },
  ];
  for (const r of town.roads || []) {
    if (r.name === 'Turner Lindsey Road' && r.pts && r.pts.length) {
      landmarkLabels.push({ label: 'Turner Lindsey', x: r.pts[0][0], y: r.pts[0][1] });
      break;
    }
  }
  const strip = PHOTO_SPOTS.find(s => s.n === 8);
  if (strip) landmarkLabels.push({ label: 'US-72 strip', x: strip.x, y: strip.y });
  return landmarkLabels;
}

function drawMinimap() {
  const g = minimapCanvas.getContext('2d');
  if (!g) return;
  const S = 150, half = 350, sc = S / 700;
  const X = x => S / 2 + (x - player.x) * sc;
  const Y = y => S / 2 - (y - player.y) * sc;
  g.clearRect(0, 0, S, S);
  g.fillStyle = 'rgba(10,14,18,.72)';
  g.fillRect(0, 0, S, S);
  if (town.roads && town.roads.length) {
    g.strokeStyle = 'rgba(198,205,212,.9)';
    g.lineCap = 'round';
    g.lineJoin = 'round';
    for (const r of town.roads) {
      const pts = r.pts || r;
      if (!pts || pts.length < 2) continue;
      let inside = false;
      for (const p of pts) {
        if (Math.abs(p[0] - player.x) < half + 20 && Math.abs(p[1] - player.y) < half + 20) {
          inside = true; break;
        }
      }
      if (!inside) continue;
      g.lineWidth = clamp((roadWidth(r) || 6) * sc, 0.6, 2.4);
      g.beginPath();
      g.moveTo(X(pts[0][0]), Y(pts[0][1]));
      for (let i = 1; i < pts.length; i++) g.lineTo(X(pts[i][0]), Y(pts[i][1]));
      g.stroke();
    }
  }
  g.fillStyle = '#7ad7ff';
  for (const s of grindSpots) {
    const x = X(s.x), y = Y(s.y);
    if (x >= -3 && x <= S + 3 && y >= -3 && y <= S + 3) {
      g.beginPath(); g.arc(x, y, 2, 0, Math.PI * 2); g.fill();
    }
  }
  g.fillStyle = '#ff7043';
  for (const c of trafficCars) {
    const x = X(c.x), y = Y(c.y);
    if (x >= -3 && x <= S + 3 && y >= -3 && y <= S + 3) {
      g.beginPath(); g.arc(x, y, 2.5, 0, Math.PI * 2); g.fill();
    }
  }
  // Landmark labels: only in-window, decluttered (skip if a label was just
  // drawn within ~34x11 px), 9px with a dark outline so they read on roads.
  {
    const placed = [];
    g.font = '600 9px sans-serif';
    g.textAlign = 'left';
    for (const lm of minimapLandmarks()) {
      const x = X(lm.x), y = Y(lm.y);
      if (x < -6 || x > S + 6 || y < -6 || y > S + 6) continue;
      const w = g.measureText(lm.label).width;
      const tx = Math.min(x + 5, S - w - 2), ty = Math.max(9, y - 4);
      if (placed.some(p => Math.abs(p[0] - tx) < 34 && Math.abs(p[1] - ty) < 11)) continue;
      placed.push([tx, ty]);
      g.fillStyle = '#ffd98a';
      g.beginPath(); g.arc(x, y, 1.8, 0, Math.PI * 2); g.fill();
      g.lineWidth = 2.5; g.strokeStyle = 'rgba(0,0,0,.6)';
      g.strokeText(lm.label, tx, ty);
      g.fillStyle = 'rgba(255,240,200,.95)';
      g.fillText(lm.label, tx, ty);
    }
  }
  g.save();
  g.translate(S / 2, S / 2);
  g.rotate(player.h);
  g.beginPath();
  g.moveTo(0, -8); g.lineTo(5, 6); g.lineTo(0, 2.5); g.lineTo(-5, 6); g.closePath();
  g.fillStyle = '#ffbe46'; g.fill();
  g.strokeStyle = 'rgba(0,0,0,.6)'; g.stroke();
  g.restore();
  g.fillStyle = 'rgba(255,255,255,.75)';
  g.font = '700 10px sans-serif';
  g.fillText('N', S - 13, 12);
  minimapLX = player.x; minimapLY = player.y; minimapT = 0;
}

function tickMinimap(dt) {
  minimapT += dt;
  if (minimapT >= 0.1 || Math.hypot(player.x - minimapLX, player.y - minimapLY) > 5) {
    drawMinimap();
  }
}

// Auto-quality governor: sustained fpsEma < 28 for 4 s (wall clock, so a low
// frame rate still accumulates in real time) steps pixelRatio down, then
// turns sun shadows off. Pixel ratio recovers with hysteresis when fps
// stays comfortably above 48 for 6 s; other rungs still reset on setVeh.
let govStep = 0, govLowT = 0, govHighT = 0, govShadowOff = false, govPrSteps = null, govLastT = 0;
let govRadiusShrunk = false; // governor rung: building/car radius 240 -> 200 m
let campLight = null, govLampOff = false; // pooled campfire light (camplight S) + governor lamp rung
let iosFrameCap = 1 / 60; // ProMotion rAF is 120 Hz; never present faster than this
let govLocked30 = false;

function govSteps() {
  if (!govPrSteps) {
    const init = renderer.getPixelRatio() || 1;
    const cand = [init, 1.5, 1.25, 1].filter(v => v <= init + 1e-6);
    govPrSteps = [...new Set(cand.map(v => Math.round(v * 100) / 100))].sort((a, b) => b - a);
    if (!govPrSteps.length || govPrSteps[0] < 1) govPrSteps = [Math.max(1, init)];
  }
  return govPrSteps;
}

// Map the existing governor to the visual modules. Desktop starts at 2;
// coarse pointers start at 0 via govShadowOff in resetGovernor (post
// targets freed, shadows off — see there), so the `? 1` below is only a
// belt-and-braces default if resetGovernor has not run yet.
function visualQualityLevel() {
  if (govShadowOff || postShed) return 0;
  // S8: phones run the one-composite Q1 path only when the boot frame-time
  // check passed; Q0 (direct render, targets freed) is reached after the
  // governor has shed twice: atmosphere first, post second. Until then the
  // coarse-pointer guard below keeps phones on Q0.
  if (PHONE_POST_BOOT && window.matchMedia('(pointer: coarse)').matches) {
    return govStep >= 2 ? 0 : 1;
  }
  // Phones stay on the cheap direct-render tier even if the governor steps
  // pixel ratio: raising overgrowth/post on a coarse pointer blows the
  // triangle and fill budget. iPhone 14+ uses the same floor even when a
  // desktop audit spoofs the UA without a coarse pointer.
  if (PHONE_SUSTAINED) return 0;
  if (window.matchMedia('(pointer: coarse)').matches) return 0;
  if (govStep >= 2) return 0;
  if (govStep === 1) return 1;
  return 2;
}

let atmosphereShed = false; // governor rung 1: atmosphere before pixels
let postShed = false; // governor rung 2: post off (Q0 direct) before pixels
function applyVisualQuality() {
  const q = visualQualityLevel();
  const aq = atmosphereShed ? 0 : q; // ambient/teeth/event particles first
  if (post) post.setQuality(q);
  if (atmosphere) atmosphere.setQuality(q);
  if (lighting) lighting.setQuality(q);
  if (dressing) dressing.setQuality(q);
  if (worldDressing) worldDressing.setQuality(q);
  if (overgrowth) overgrowth.setQuality(q);
  if (vfx) vfx.setQuality(aq);
  if (comicVfx) comicVfx.setQuality(aq);
  if (graphicBlack) graphicBlack.setQuality(q);
  if (typeof air !== 'undefined' && air) air.setQuality(aq);
  if (typeof mist !== 'undefined' && mist) mist.setQuality(aq);
  if (typeof teeth !== 'undefined' && teeth) teeth.setQuality(aq);
  // S5: rain drops Q0 = 360 / else 900; rain shaft off below quality 1.
  if (typeof rainHook !== 'undefined' && rainHook) rainHook.setMaxActive(rainCapForQuality(aq));
  if (typeof rainShaft !== 'undefined' && rainShaft) rainShaft.setQuality(aq);
  // The player outline is an extra ~9-10 draw calls. Keep it on at quality
  // 1/2 and drop it on the lowest tier (quality 0).
  try {
    const activeRig = rigs[player.vehType || player.type];
    if (activeRig && activeRig.riderClone) {
      setRiderOutline(activeRig.riderClone, q >= 1);
    }
  } catch (e) { /* outline is optional polish */ }
  window.__rsw.visualQuality = q;
}

function resetGovernor() {
  govLowT = 0;
  govHighT = 0;
  govLastT = 0; // do not count paused time toward the next low-fps window
  const steps = govSteps();
  govStep = 0; govLampOff = false;
  // Phones start at the lowest visual tier (govShadowOff -> quality 0:
  // post chain off with its HDR/MSAA render targets freed, sun shadows
  // off). Previously coarse started at quality 1 and only reached tier 0
  // after ~20 s of low fps through every governor rung — Safari could
  // jetsam the tab from memory pressure before that ever happened.
  const coarse = window.matchMedia('(pointer: coarse)').matches;
  govShadowOff = false;
  atmosphereShed = false;
  postShed = false;
  govRadiusShrunk = false;
  if (coarse && layoutVisual) {
    layoutVisual.setViewRadius(
      PHONE_SUSTAINED ? LAYOUT_MOBILE_GOVERNOR_RADIUS_M : LAYOUT_MOBILE_VIEW_RADIUS_M,
      PHONE_SUSTAINED ? LAYOUT_MOBILE_GOVERNOR_INK_RADIUS_M : LAYOUT_MOBILE_INK_RADIUS_M);
  }
  if (coarse && placement) {
    placement.setViewRadius(PHONE_SUSTAINED ? LAYOUT_MOBILE_GOVERNOR_RADIUS_M : LAYOUT_MOBILE_VIEW_RADIUS_M);
  }
  if (post && post.resetShed) post.resetShed();
  renderer.setPixelRatio(steps[0]);
  renderer.setSize(window.innerWidth, window.innerHeight, false);
  // iPhone 14+ keeps the contact blob and skips the sun shadow pass entirely.
  // Re-enabling it on a vehicle change was putting the hot path back on
  // after the phone had already warmed up.
  if (PHONE_SUSTAINED) {
    sun.castShadow = false;
    govShadowOff = true;
    renderer.shadowMap.enabled = false;
  } else {
    sun.castShadow = true;
    govShadowOff = false;
    renderer.shadowMap.needsUpdate = true;
  }
  applyVisualQuality();
  console.log('[rsw] auto-quality reset (vehicle change): pixelRatio=' + steps[0] +
    (coarse ? ' phone tier (post off, shadows throttled)' : ' shadows on'));
}

function tickGovernor() {
  if (typeof atmoForce !== 'undefined' && atmoForce.holdQuality) return; // QA probe only
  const now = performance.now();
  const dt = govLastT ? clamp((now - govLastT) / 1000, 0, 1) : 0;
  govLastT = now;
  if (state.mode !== 'play' || !fpsEma) { govLowT = 0; govHighT = 0; return; }
  const floor = PHONE_SUSTAINED ? (govLocked30 ? 26 : 50) : 28;
  if (fpsEma >= floor) {
    govLowT = 0;
    // Do not restore pixel ratio on iPhone 14+. A recovered 55 fps is the
    // cooled GPU; climbing resolution starts the lag cycle again.
    if (!PHONE_SUSTAINED && govStep > 0 && fpsEma >= 48) {
      govHighT += dt;
      if (govHighT >= 6) {
        govHighT = 0;
        govStep--;
        const steps = govSteps();
        renderer.setPixelRatio(steps[govStep]);
        renderer.setSize(window.innerWidth, window.innerHeight, false);
        console.log('[rsw] auto-quality: fps ' + Math.round(fpsEma) +
          ' recovered, pixelRatio recovered to ' + steps[govStep]);
      }
    } else govHighT = 0;
    return;
  }
  govHighT = 0;
  govLowT += dt;
  if (govLowT < (PHONE_SUSTAINED ? 1.25 : 4)) return;
  govLowT = 0;
  const steps = govSteps();
  if (!atmosphereShed) {
    // Atmosphere is first to shed: ambient air, weather teeth, event
    // particles and the noir floor go before pixel ratio or shadows.
    atmosphereShed = true;
    if (post && post.shedNoir) post.shedNoir();
    applyVisualQuality();
    console.log('[rsw] auto-quality: fps ' + Math.round(fpsEma) +
      ' <28 for 4s, atmosphere shed first');
  } else if (!postShed) {
    // Post is second to shed: Q0 direct render, HDR targets freed. Pixel
    // ratio steps, radius and shadows still follow.
    postShed = true;
    applyVisualQuality();
    console.log('[rsw] auto-quality: fps ' + Math.round(fpsEma) +
      ' <28 for 4s, post shed second');
  } else if (govStep < steps.length - 1) {
    govStep++;
    renderer.setPixelRatio(steps[govStep]);
    renderer.setSize(window.innerWidth, window.innerHeight, false);
    applyVisualQuality();
    console.log('[rsw] auto-quality: fps ' + Math.round(fpsEma) +
      ' <28 for 4s, pixelRatio -> ' + steps[govStep]);
  } else if (!govRadiusShrunk) {
    // Radius rung must come before the shadow rung: phones boot with
    // shadows already off, so a shrink tied to !govShadowOff never ran
    // there. iPhone 14+ already starts at 200 m and steps to 150 m.
    govRadiusShrunk = true;
    const viewR = PHONE_SUSTAINED ? 150 : LAYOUT_MOBILE_GOVERNOR_RADIUS_M;
    const inkR = PHONE_SUSTAINED ? 90 : LAYOUT_MOBILE_GOVERNOR_INK_RADIUS_M;
    if (layoutVisual) layoutVisual.setViewRadius(viewR, inkR);
    if (placement) placement.setViewRadius(viewR);
    if (worldDressing) worldDressing.setViewRadius(viewR);
    if (chunkStream && chunkStream.setRadii) chunkStream.setRadii(viewR, viewR + 40);
    console.log('[rsw] auto-quality: fps ' + Math.round(fpsEma) +
      ' still <' + floor + ', view radius -> ' + viewR + 'm');
  } else if (!govLampOff) {
    govLampOff = true;
    console.log('[rsw] auto-quality: fps ' + Math.round(fpsEma) +
      ' still <28, campfire light off');
  } else if (!govShadowOff) {
    govShadowOff = true;
    sun.castShadow = false;
    applyVisualQuality();
    console.log('[rsw] auto-quality: fps ' + Math.round(fpsEma) +
      ' still <' + floor + ', shadows off');
  } else if (PHONE_SUSTAINED && !govLocked30) {
    govLocked30 = true;
    iosFrameCap = 1 / 30;
    console.log('[rsw] auto-quality: fps ' + Math.round(fpsEma) +
      ' still low, iPhone locked to 30 fps');
  }
}

// Collision follows what is drawn: when the Blender map's building rects are
// loaded (normal), inside the terrain use those rects only — the GLB masses
// (tools/extract_blender_buildings.py) are the drawn buildings. Keeping an OSM
// footprint that merely grazes a rect's bounding box (3 m) left 973 outlines
// with areas outside the drawn buildings, up to 24,484 m² of invisible wall
// over grass (646202434), which pinned riders and pushed the camera. Outside
// the terrain (no GLB mass; backdrop) keep the OSM footprints; with no rects
// loaded the OSM set stays as before.
//
// One more guard: no collision footprint may cover a drivable road centreline.
// The authored UMC at 51 Turner Lindsey Rd sits on Turner Lane (both roof-quad
// rects cover 42 m of centreline) and a service road runs through the
// 642670354 building; those rects are dropped so the road stays rideable.
// Collision is rebuilt from the rects, never the data: the drawn offset is a
// data defect for overrides/rebuild, recorded in window.__rsw.collisionDropped.
function mergeBlenderCollision(rects) {
  const bbOf = pts => {
    let minx = Infinity, maxx = -Infinity, miny = Infinity, maxy = -Infinity;
    for (const [x, y] of pts) {
      if (x < minx) minx = x;
      if (x > maxx) maxx = x;
      if (y < miny) miny = y;
      if (y > maxy) maxy = y;
    }
    return [minx, maxx, miny, maxy];
  };
  const bbs = rects.map(bbOf);
  const inTerrain = bb => bb[1] > -712 && bb[0] < 6100 && bb[3] > -3512 && bb[2] < 4500; // matches TERRAIN_RECT in blender_scene.py
  const polyArea = pts => {
    let s = 0;
    for (let i = 0; i < pts.length; i++) {
      const a = pts[i], c = pts[(i + 1) % pts.length];
      s += a[0] * c[1] - c[0] * a[1];
    }
    return Math.abs(s) / 2;
  };
  const hasRects = rects.length > 0;
  // Road-centreline grid: 32 m cells let each footprint test only the
  // centreline samples inside its own bbox. Centreline only (not shoulders):
  // a building beside a road is legit; one covering the centreline is not.
  const roadCell = 32;
  const roadGrid = new Map();
  for (const r of town.roads || []) {
    for (const p of r.pts || []) {
      const key = Math.floor(p[0] / roadCell) + ',' + Math.floor(p[1] / roadCell);
      let a = roadGrid.get(key);
      if (!a) roadGrid.set(key, a = []);
      a.push([p[0], p[1], r.name || r.highway || 'road']);
    }
  }
  const roadHit = (pts, bb) => {
    if (!roadGrid.size) return null;
    const x0 = Math.floor(bb[0] / roadCell), x1 = Math.floor(bb[1] / roadCell);
    const y0 = Math.floor(bb[2] / roadCell), y1 = Math.floor(bb[3] / roadCell);
    for (let cx = x0; cx <= x1; cx++) {
      for (let cy = y0; cy <= y1; cy++) {
        const a = roadGrid.get(cx + ',' + cy);
        if (!a) continue;
        for (const p of a) {
          if (pointInPoly(p[0], p[1], pts)) return { x: p[0], y: p[1], road: p[2] };
        }
      }
    }
    return null;
  };
  const keptPts = [], keptBB = [], dropped = [];
  let droppedOsm = 0;
  const keep = (pts, bb, index) => {
    const hit = roadHit(pts, bb);
    if (hit) {
      dropped.push({ cx: (bb[0] + bb[1]) / 2, cy: (bb[2] + bb[3]) / 2,
        w: bb[1] - bb[0], h: bb[3] - bb[2], fpArea: polyArea(pts),
        reason: 'road', road: hit.road, x: hit.x, y: hit.y, index });
      return false;
    }
    keptPts.push(pts);
    keptBB.push(bb);
    return true;
  };
  town.buildings.forEach((pts, i) => {
    const bb = town.buildingBB[i];
    const terrain = inTerrain(bb);
    if (hasRects && terrain) { droppedOsm++; return; } // rects are the drawn map
    keep(pts, bb, i);
  });
  rects.forEach((pts, i) => keep(pts, bbs[i], i));
  window.__rsw.collisionDropped = dropped;
  window.__rsw.collisionOsmDropped = droppedOsm;
  town.buildings = keptPts;
  town.buildingBB = keptBB;
  rebuildCollisionGrid();
}

// Layout A draws buildings the Blender rect set can miss (rects timeout,
// road-drop, or a placement with no matching rect). Give every drawn
// footprint a solid collider so the player cannot walk through the model.
function addMissingLayoutColliders() {
  const corridor = window.__rsw && window.__rsw.layoutCorridor;
  const placements = corridor && Array.isArray(corridor.placements) ? corridor.placements : [];
  if (!placements.length || !town || !Array.isArray(town.buildings)) return 0;
  const bbs = Array.isArray(town.buildingBB) ? town.buildingBB : [];
  let added = 0;
  for (const p of placements) {
    if (!p || !Array.isArray(p.anchor) || !Array.isArray(p.footprint)) continue;
    const ax = Number(p.anchor[0]), ay = Number(p.anchor[1]);
    const fw = Number(p.footprint[0]), fd = Number(p.footprint[1]);
    if (![ax, ay, fw, fd].every(Number.isFinite) || fw < 1 || fd < 1) continue;
    const yaw = (Number(p.yaw) || 0) * Math.PI / 180;
    const c = Math.cos(yaw), s = Math.sin(yaw);
    const hw = fw / 2, hd = fd / 2;
    const corners = [[-hw, -hd], [hw, -hd], [hw, hd], [-hw, hd]];
    const pts = corners.map(([lx, ly]) => [ax + lx * c - ly * s, ay + lx * s + ly * c]);
    const samples = pts.concat([[ax, ay]]);
    let coveredHits = 0;
    for (const [sx, sy] of samples) {
      let hit = false;
      for (let i = 0; i < town.buildings.length; i++) {
        const bb = bbs[i];
        if (bb && (sx < bb[0] - 1.2 || sx > bb[1] + 1.2 || sy < bb[2] - 1.2 || sy > bb[3] + 1.2)) continue;
        if (pointInPoly(sx, sy, town.buildings[i])) { hit = true; break; }
      }
      if (hit) coveredHits += 1;
    }
    let covered = coveredHits >= 2;
    if (!covered) {
      for (let i = 0; i < town.buildings.length; i++) {
        const bb = bbs[i];
        if (!bb) continue;
        const cx = (bb[0] + bb[1]) / 2, cy = (bb[2] + bb[3]) / 2;
        if (Math.hypot(cx - ax, cy - ay) < 4) { covered = true; break; }
      }
    }
    if (covered) continue;
    let minx = Infinity, maxx = -Infinity, miny = Infinity, maxy = -Infinity;
    for (const [x, y] of pts) {
      if (x < minx) minx = x;
      if (x > maxx) maxx = x;
      if (y < miny) miny = y;
      if (y > maxy) maxy = y;
    }
    town.buildings.push(pts);
    town.buildingBB.push([minx, maxx, miny, maxy]);
    added += 1;
  }
  window.__rsw.layoutCollidersAdded = added;
  rebuildCollisionGrid();
  return added;
}

// Default instancing for the Blender map when no ?inst mode is given:
// 150 m cells, 100 m for heavy signatures (>=300 uses: trees/brush) —
// the mixed scheme measured within the tris bar at spawn, downtown-east
// AND downtown-west (see docs/INSTANCING_DESIGN.md follow-ups). ?inst=off
// disables; ?inst=150 forces uniform.
const INSTANCING_DEFAULT_OPTS = { cellSize: 150, denseCellSize: 100, denseMinCount: 300 };

// The Blender world map: same scene frame as town.json (the exporter converts
// UTM back to the scene frame), so it drops in at the origin. On load it hides
// the procedural town meshes and the web parked fleet (the Blender map carries
// its own parked cars); on error the procedural town stays as the fallback.
function loadBlenderMap() {
  // Promise resolves true once the map has replaced the procedural town
  // (roads/terrain/buildings swapped): ready gates on it so the swap is
  // never seen loading in (Tension 2026-12-19).
  return new Promise(resolve => {
  const loader = new GLTFLoader();
  loader.setMeshoptDecoder(MeshoptDecoder);
  loader.load('assets/imported/rogersville_blender.glb', async gltf => {
    // Phone path: the map swaps in after reveal (see gate below), so mask
    // the swap itself — fade to black, swap under cover, fade back. On the
    // menu/load screen the opaque noir already covers it; no fade needed.
    let fadeEl = null;
    if (typeof state !== 'undefined' && state.mode === 'play') {
      fadeEl = document.createElement('div');
      fadeEl.id = 'map-swap-fade';
      fadeEl.style.cssText = 'position:fixed;inset:0;background:#020203;'
        + 'opacity:0;transition:opacity .35s ease;z-index:35;pointer-events:none;';
      document.body.appendChild(fadeEl);
      requestAnimationFrame(() => { fadeEl.style.opacity = '1'; });
      // Safety: a throw later in this callback must never leave a black
      // screen over a live game (live-browser black world, 2026-12-19).
      setTimeout(() => { if (fadeEl && fadeEl.isConnected) fadeEl.remove(); }, 8000);
      await new Promise(res => setTimeout(res, 380));
    }
    const map = gltf.scene;
    map.traverse(o => {
      o.updateMatrix();
      o.matrixAutoUpdate = false; // static map: compose local matrices once
      if (!o.isMesh) return;
      o.castShadow = false;
      o.receiveShadow = true;
    });
    // Visual cleanup: the hero stages built drooping US flags as three flat
    // boxes on 9 cm poles. At street distance the pole vanishes and the
    // striped sign texture reads as a floating pink pixel block. Remove every
    // mesh that uses that sign material (Town Hall's 3 flags + Bank x Lee's 1).
    const flagMeshes = [];
    map.traverse(o => {
      if (!o.isMesh || !o.material) return;
      const mats = Array.isArray(o.material) ? o.material : [o.material];
      if (mats.some(m => m && m.name === 'Mat_Sign_us_flag')) flagMeshes.push(o);
    });
    for (const o of flagMeshes) {
      if (o.parent) o.parent.remove(o);
      if (o.geometry) o.geometry.dispose();
    }
    window.__rsw.strippedFlagMeshes = flagMeshes.length;
    // Lee Street base-house lot: the Blender map carries its own rows of brush
    // and oak trees across the lot. Remove only tree meshes whose trunk stands
    // inside the one lot, before instancing so they are not re-instanced.
    // Geometries are shared with every other tree, so remove meshes only.
    const lotTreeMeshes = [];
    map.updateMatrixWorld(true);
    map.traverse(o => {
      if (!o.isMesh || !o.material) return;
      const mats = Array.isArray(o.material) ? o.material : [o.material];
      const treeMat = mats.some(m => m && (/^Mat_Tree/.test(m.name || '')
        || m.name === 'Leaves' || m.name === 'Tree'));
      if (!treeMat) return;
      const e = o.matrixWorld.elements;
      if (inLeeStreetLot(e[12], -e[14], 1.5)) lotTreeMeshes.push(o);
    });
    for (const o of lotTreeMeshes) {
      if (o.parent) o.parent.remove(o);
    }
    window.__rsw.strippedLotTreeMeshes = lotTreeMeshes.length;
    scene.add(map);
    blenderMap = map;
    window.__rsw.blenderMap = map;
    try { if (lighting && lighting.refreshLamps) lighting.refreshLamps(); } catch (e) { /* optional night cards */ }
    applyLoadedNatureModels();
    scheduleNatureModelsLazy();
    // Road painting: remove the separate raised road/bridge ribbons from the
    // Blender map, paint the same roads onto the terrain material, and switch
    // ground height to the visible terrain mesh (one surface for everything).
    try {
      map.updateMatrixWorld(true);
      const terrainMeshes = [];
      map.traverse(o => {
        if (!o.isMesh || !o.geometry) return;
        const mats = Array.isArray(o.material) ? o.material : [o.material];
        if (mats.some(m => m && /^Mat_Terrain/.test(m.name || ''))) terrainMeshes.push(o);
      });
      let strippedMeshes = 0, strippedTriangles = 0;
      const parser = gltf.parser;
      const assoc = parser && parser.associations;
      const nodesJson = parser && parser.json && parser.json.nodes;
      if (assoc && nodesJson) {
        const roadNodes = [];
        map.traverse(o => {
          const a = assoc.get(o);
          if (!a || a.nodes === undefined) return;
          const nd = nodesJson[a.nodes];
          const nm = nd && nd.name;
          if (!nm) return;
          if (/^(Roads_Tier1_Core|Roads_Tier2_Batch_\d+|Bridges_Network)_t\d\d$/.test(nm)
            || /Roads_Details(?:_t\d\d)?$/.test(nm)
            || /Roads_TurnArrowHead$/.test(nm)) roadNodes.push(o);
        });
        for (const o of roadNodes) {
          if (o.visible === false) continue;
          let tris = 0;
          o.traverse(c => {
            if (!c.isMesh || !c.geometry) return;
            const n = c.geometry.index ? c.geometry.index.count : (c.geometry.attributes.position ? c.geometry.attributes.position.count : 0);
            tris += n / 3;
          });
          o.visible = false;
          strippedMeshes++;
          strippedTriangles += tris;
        }
      }
      let sampler = null;
      try { sampler = createTerrainSurfaceSampler(terrainMeshes); } catch (err) {
        modelPack.warn('road-paint', 'terrain height sampler: ' + String((err && err.message) || err));
      }
      if (sampler) {
        terrainHeightSampler = sampler;
        groundHeight = worldGroundHeight;
        window.__rsw.terrainHeight = sampler;
        // Upgrade reseats player/loot/base/cars/signs off grid heights.
        groundAuthority.setMesh((x, y) => sampler.sample(x, y));
        window.__rsw.groundAuthority = groundAuthority;
        try { if (survival && survival.entrance && survival.entrance.refreshGround) survival.entrance.refreshGround(); }
        catch (e) { /* entrance refresh is best-effort */ }
        refreshVisualDressing(false);
        try { if (state.mode !== 'play') settleRigToPlayer(); } catch (e) { /* early */ }
        try { if (base && base.isLoaded && base.isLoaded()) rebuildBaseColliders(); } catch (e) {}
        try { setupStarterGlow(); } catch (e) {}
      }
      if (!roadPaintNetwork) roadPaintNetwork = buildRoadPaintNetwork();
      let groundPaint = null;
      try { groundPaint = paintTerrainVertexColors(terrainMeshes); }
      catch (err) { modelPack.warn('ground-paint', String((err && err.message) || err)); }
      const hooked = applyRoadPaintToTerrain(terrainMeshes, roadPaintNetwork);
      window.__rsw.roadPaint = {
        strippedMeshes, strippedTriangles: Math.round(strippedTriangles),
        terrainMeshes: terrainMeshes.length, materialHooks: hooked,
        segments: roadPaintNetwork ? roadPaintNetwork.segCount : 0,
        maxSegmentsPerCell: roadPaintNetwork ? roadPaintNetwork.maxCount : 0,
        terrainSampler: sampler ? { triangles: sampler.triangles, cells: sampler.cells, buildMs: sampler.buildMs } : null,
        groundPaint,
      };
    } catch (err) {
      modelPack.warn('road-paint', String((err && err.message) || err));
    }
    // Building swap pass: cut or hide old building geometry before the
    // instancing pass so removed pieces are not re-instanced.
    try {
      window.__rsw.buildingRemoval = buildingOverrides.applyToMap(map);
    } catch (err) {
      modelPack.warn('building-overrides', 'map removal: ' + String((err && err.message) || err));
    }
    // Layout A: cut old building geometry where a new modeled building now
    // stands close on the real footprint; roads/terrain are never cut.
    try {
      if (layoutVisual) window.__rsw.layoutRemoval = layoutVisual.applyToMap(map);
    } catch (err) {
      modelPack.warn('layout-visual', 'map removal: ' + String((err && err.message) || err));
    }
    try { window.__rsw.pruneOldAssets = pruneBlenderMap(map); }
    catch (err) { modelPack.warn('prune-old-assets', String((err && err.message) || err)); }
    // Runtime instancing pass over the shared-geometry GLB placements
    // (docs/INSTANCING_DESIGN.md). Modes: ?inst=tile (3x3 chunk tiles,
    // per-cell instanced meshes), ?inst=<metres> (uniform cells),
    // ?inst=<cell>:<dense> (mixed: heavy signatures at dense metres,
    // e.g. ?inst=150:100), ?inst=global (legacy whole-map groups),
    // ?inst=1 (= tile). Runs by default (INSTANCING_DEFAULT_OPTS) unless
    // ?inst=off disables it.
    {
      const mode = new URLSearchParams(location.search).get('inst');
      let instOpts = null;
      const instProbe = { requested: mode, source: 'default', fallback: false, parseError: null, appliedOpts: null, enabled: false };
      if (mode === 'global') { instOpts = {}; instProbe.source = 'global'; }
      else if (mode === 'tile' || mode === '1') { instOpts = { cellTiles: true }; instProbe.source = 'tile'; }
      else if (mode === 'off') { instProbe.source = 'explicit-off'; }
      else if (mode !== null) {
        const m = /^(\d+(?:\.\d+)?)(?::(\d+(?:\.\d+)?))?$/.exec(mode.trim());
        const cell = m ? Number(m[1]) : NaN;
        const dense = m && m[2] !== undefined ? Number(m[2]) : null;
        if (m && cell >= 10 && cell <= 5000 && (dense === null || (dense >= 10 && dense <= 5000))) {
          instOpts = dense !== null ? { cellSize: cell, denseCellSize: dense } : { cellSize: cell };
          instProbe.source = 'url';
        } else {
          instOpts = { ...INSTANCING_DEFAULT_OPTS };
          instProbe.fallback = true; instProbe.parseError = mode;
        }
      }
      else instOpts = INSTANCING_DEFAULT_OPTS;
      instProbe.appliedOpts = instOpts;
      if (instOpts) {
        instProbe.enabled = true;
        try {
          const stats = instanceRepeatedMeshes(map, instOpts);
          window.__rsw.instancing = Object.assign({}, stats, instProbe);
          hudSpeed.textContent = 'Instanced ' + stats.instanced + ' meshes: '
            + stats.before + ' -> ' + stats.after + ' calls';
        } catch (err) {
          instProbe.passError = err.message;
          window.__rsw.instancing = instProbe;
          hudSpeed.textContent = 'Instancing: ' + err.message;
        }
      } else window.__rsw.instancing = instProbe;
      if (window.__rswMark) window.__rswMark('rsw:glb-instanced');
    }
    for (const m of townMeshes) m.visible = false;
    if (parkedCarsGroup) parkedCarsGroup.visible = false;
    if (parkedPadsMesh) parkedPadsMesh.visible = false;
    // Layout A placement layer (named signs, new-asset cars, full
    // driveways on the actual roads) stays visible over the Blender map,
    // like the Layout A buildings; its car colliders stay with it.
    if (zoneScatter) zoneScatter.setVisible(false);
    if (fadeEl) {
      fadeEl.style.opacity = '0';
      setTimeout(() => fadeEl.remove(), 420);
    }
    try {
      mapChunkLayer = createMapChunkLayer(map, { cellSize: CHUNK_SIZE_M });
      mapChunkLayer.registerWith(chunkStream);
      chunkStream.update({ x: player.x, y: player.y, camera, budget: 256 });
      window.__rsw.mapChunks = mapChunkLayer;
    } catch (err) {
      modelPack.warn('map-chunks', String((err && err.message) || err));
    }
    resolve(true);
  }, ev => {
    if (ev.total) {
      hudSpeed.textContent =
        'Blender map ' + Math.round(ev.loaded / ev.total * 100) + '%';
      if (!loadScreen.isReady()) loadScreen.set('world', 0.55 + 0.35 * Math.min(1, ev.loaded / ev.total));
    }
  }, err => {
    hudSpeed.textContent = 'Blender map: ' + err.message;
    resolve(false);
  });
  });
}

// The player's car is the procedural kit (sedan / pickup / SUV), not a parked
// GLB: it has its own spinning wheels, steering front wheels, brake lights and
// suspension, so it animates. The parked fleet still uses the Kenney GLBs.

// ------------------------------------------------------------- the town -----

const player = { x: 0, y: 0, z: 0, h: 0, v: 0, type: 'skate', lift: 0 };
let lastRideType = 'skate'; // G on foot -> G again returns to this ride
// Soft contact shadow under the active player: stays on the ground during
// ollies and shrinks/fades with height. Never parented to the jumping rig.
const playerShadow = createContactShadow(0.55, 0.28);
playerShadow.name = 'player-contact-shadow';
scene.add(playerShadow);
function syncPlayerShadow() {
  const type = player.vehType || player.type || 'skate';
  const cat = rigCat(type);
  let baseScale = 2.05, baseOp = 0.18;
  if (cat === 'walk') { baseScale = 0.95; baseOp = 0.32; }
  else if (cat === 'skate') { baseScale = 0.78; baseOp = 0.20; }
  else if (cat === 'bike') { baseScale = 1.05; baseOp = 0.22; }
  const air = Math.max(0, (trick.air || 0) + (player.lift || 0));
  const airK = air > 0.02 ? Math.max(0.55, 1 - air * 0.22) : 1;
  const fade = air > 0.02 ? Math.max(0.25, 1 - air * 0.7) : 1;
  playerShadow.position.set(player.x, player.z + 0.025, -player.y);
  playerShadow.scale.set(baseScale * airK, baseScale * airK, 1);
  playerShadow.material.opacity = baseOp * fade;
}
window.__rsw.playerShadow = playerShadow;
const input = { left: false, right: false, gas: false, brake: false, ollie: false, use: false,
                steer: null, crouch: false, dodge: false, block: false, swing: false };
const combat = createCombatState();
// F4a: player down state (2 s hold before the death card), last hit direction
// (red edge flash) and the gun aim lock.
let playerDownT = 0, playerDownFired = false, lastHitEdge = null, lastHurt = null;
const town = { roads: [], water: [], buildings: [], buildingBB: [], spawn: null };
// Filled by buildWorld so post-town dressing (Wave 6 street furniture) can
// keep the same merged footprint guard the road painter uses.
let buildingClearGrid = null;
// Survival modules, built once the town data is in. The entrance set piece and
// its barricades are gameplay additions, not map data, so they live outside
// town.buildings and get their own collision list.
let survival = null;
let weapons = null;
let weaponUseWas = false;
let lastSurvivalHudAt = 0;
const extraColliders = [];
const buildingEntry = createBuildingEntry();
let buildingWallColliders = [];
let doorBook = createDoorBook(1);
let lockpickCount = 0;
let lockpickGame = null; // { index, t, window }
let doorShakeT = 0;
const lockpickHud = document.createElement('div');
lockpickHud.id = 'lockpick-hud';
lockpickHud.style.cssText = 'display:none;position:fixed;left:50%;bottom:calc(168px + env(safe-area-inset-bottom,0px));transform:translateX(-50%);width:min(280px,78vw);padding:10px 12px;background:rgba(12,16,20,.88);border:2px solid rgba(255,190,70,.7);border-radius:12px;z-index:20;pointer-events:none;color:#f6f3ec;font:700 13px/1.3 -apple-system,system-ui,sans-serif;text-align:center;';
lockpickHud.innerHTML = '<div data-lp="label">Pick the lock</div>'
  + '<div style="position:relative;height:14px;margin-top:8px;background:#1b2228;border-radius:7px;overflow:hidden;">'
  + '<span data-lp="sweet" style="position:absolute;top:0;bottom:0;background:rgba(255,190,70,.55);"></span>'
  + '<span data-lp="marker" style="position:absolute;top:-2px;width:4px;height:18px;background:#fff;border-radius:2px;"></span>'
  + '</div><div data-lp="hint" style="margin-top:6px;opacity:.8;font-weight:600;">Tap Use in the gold zone</div>';
if (document.body) document.body.appendChild(lockpickHud);
// The Blender world map (assets/imported/rogersville_blender.glb, meshopt-packed
// from rogersville_skate_world.glb): when it loads it replaces the procedural
// town meshes above; the town.json DEM still drives ground height and the
// building collision, and the player rigs / skate extras stay untouched.
let townMeshes = [];
let groundTiles = [];
const GROUND_TILE_VIEW_M = PHONE_SUSTAINED ? 280 : 780;
let groundTileFocusX = Infinity, groundTileFocusY = Infinity;
function updateGroundTiles() {
  if (Math.hypot(player.x - groundTileFocusX, player.y - groundTileFocusY) < 12) return;
  groundTileFocusX = player.x;
  groundTileFocusY = player.y;
  if (groundTiles.length) {
    const r2 = GROUND_TILE_VIEW_M * GROUND_TILE_VIEW_M;
    for (const tile of groundTiles) {
      const dx = (tile.userData.cx || 0) - player.x;
      const dy = (tile.userData.cy || 0) - player.y;
      tile.visible = dx * dx + dy * dy <= r2;
    }
  }
  if (PHONE_BOOT && waterGroup) {
    const wr2 = 420 * 420;
    for (const mesh of waterGroup.children) {
      const s = mesh.geometry && mesh.geometry.boundingSphere;
      if (!s) continue;
      const dx = s.center.x - player.x;
      const dy = -s.center.z - player.y;
      mesh.visible = dx * dx + dy * dy <= wr2 + s.radius * s.radius;
    }
  }
}
let parkedCarsGroup = null;
let placement = null; // placement_consumer layer (signs/cars/aprons)
let placementDoc = null; // raw placement.json, also feeds overgrowth reclaim
let zoneScatter = null; // Lane 2 Layout A zone density + scatter (new assets only)
let layoutVisual = null; // Layout A visual consumer (new buildings, close placement)
let interiors = null; // Layout A interiors, proximity-loaded (web/interiors_proximity.js)
let parkedPadsMesh = null;
let blenderMap = null;
// Extended perf/collision probe for headless runtime audits.
Object.assign(window.__rsw, {
  player, town, pushOut, pushOutExtra, rigs, state, input,
  ground: (x, y) => groundHeight(x, y),
});

// Skateable rails/ledges (gameplay extras): position, direction, length, height.
// Recorded when the extras are built, so the game knows what can be ground.
const grindSpots = [];
const entranceStarterSpots = [];
let grind = null;
let contactWas = false; // wall contact last frame: impact loss is edge-triggered
const stuckEscape = createStuckEscape(); // gas+hit+slow for 2s -> nudge out
const trick = { air: 0, airV: 0, airTime: 0, spin: 0, charge: 0, flip: 0, shove: 0, shoveTarget: 0,
                popBonus: 0, popKind: '' };
// Tail manual (skate: hold Down/Brake) or wheelie (bike: hold Up/Go) while
// rolling grounded: pitch is the balance deviation in degrees from the
// ~25 deg (20 bike) pose; past +/-35 deg is a bail. See update().
let manual = null; // {kind:'tail'|'wheelie', pitch, vel, t}
// Balance meter under the speed line (JS-built; index.html untouched).
const manualHud = document.createElement('div');
manualHud.id = 'manual-meter';
manualHud.style.cssText = 'display:none;align-items:center;gap:6px;font-size:11px;font-weight:700;letter-spacing:.04em;text-shadow:0 1px 3px rgba(0,0,0,.8);pointer-events:none;';
manualHud.innerHTML = '<span data-m="label">MANUAL</span>'
  + '<span style="position:relative;width:110px;height:8px;background:rgba(10,14,18,.55);border:1px solid rgba(255,255,255,.65);border-radius:4px;">'
  + '<span data-m="needle" style="position:absolute;top:-3px;left:50%;width:4px;height:12px;background:#ffbe46;border-radius:2px;"></span></span>'
  + '<span data-m="deg">0°</span>';
if (hudSpeed && hudSpeed.parentNode) hudSpeed.after(manualHud);
const manualNeedle = manualHud.querySelector('[data-m="needle"]');
const manualDegEl = manualHud.querySelector('[data-m="deg"]');
const manualLabelEl = manualHud.querySelector('[data-m="label"]');

// Merged geometry with per-vertex colour and UV: roads, water, buildings, props.
const UV0 = [0, 0];

class Paint {
  constructor() { this.pos = []; this.col = []; this.uv = []; this.seam = []; }
  tri(a, b, c, colour, ua, ub, uc) {
    // Everything drapes onto the DEM: a building sets one height for all its faces.
    const drape = paintHeightFn || ((x, y) => groundHeight(x, y));
    const ya = a[1] + (drapeOrigin !== null ? drapeOrigin : drape(a[0], -a[2]));
    const yb = b[1] + (drapeOrigin !== null ? drapeOrigin : drape(b[0], -b[2]));
    const yc = c[1] + (drapeOrigin !== null ? drapeOrigin : drape(c[0], -c[2]));
    this.pos.push(a[0], ya, a[2], b[0], yb, b[2], c[0], yc, c[2]);
    const u0 = ua || UV0, u1 = ub || UV0, u2 = uc || UV0;
    this.col.push(colour.r, colour.g, colour.b, colour.r, colour.g, colour.b,
                  colour.r, colour.g, colour.b);
    this.uv.push(u0[0], u0[1], u1[0], u1[1], u2[0], u2[1]);
    this.seam.push(0, 0, 0);
  }
  quad(a, b, c, d, colour, ua, ub, uc, ud) {
    this.tri(a, b, c, colour, ua, ub, uc);
    this.tri(a, c, d, colour, ua, uc, ud);
  }
  // Per-vertex colour triangle/quad (S4 wear band + rust shoulder tint).
  // S5: optional per-vertex seam flag (1 = wet seam line vertex).
  triVC(a, b, c, cA, cB, cC, sA = 0, sB = 0, sC = 0) {
    const drape = paintHeightFn || ((x, y) => groundHeight(x, y));
    const ya = a[1] + (drapeOrigin !== null ? drapeOrigin : drape(a[0], -a[2]));
    const yb = b[1] + (drapeOrigin !== null ? drapeOrigin : drape(b[0], -b[2]));
    const yc = c[1] + (drapeOrigin !== null ? drapeOrigin : drape(c[0], -c[2]));
    this.pos.push(a[0], ya, a[2], b[0], yb, b[2], c[0], yc, c[2]);
    this.col.push(cA.r, cA.g, cA.b, cB.r, cB.g, cB.b, cC.r, cC.g, cC.b);
    this.uv.push(UV0[0], UV0[1], UV0[0], UV0[1], UV0[0], UV0[1]);
    this.seam.push(sA ? 1 : 0, sB ? 1 : 0, sC ? 1 : 0);
  }
  quadVC(a, b, c, d, cA, cB, cC, cD, sA = 0, sB = 0, sC = 0, sD = 0) {
    this.triVC(a, b, c, cA, cB, cC, sA, sB, sC);
    this.triVC(a, c, d, cA, cC, cD, sA, sC, sD);
  }
  mesh(material) {
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.Float32BufferAttribute(this.pos, 3));
    geo.setAttribute('color', new THREE.Float32BufferAttribute(this.col, 3));
    // World-space UVs so shared asphalt/concrete maps tile across ribbons.
    const uv = this.uv;
    let uvZero = true;
    for (let i = 0; i < uv.length; i++) { if (uv[i]) { uvZero = false; break; } }
    if (uvZero) {
      for (let i = 0; i < this.pos.length; i += 3) {
        uv[i / 3 * 2] = this.pos[i] * 0.18;
        uv[i / 3 * 2 + 1] = this.pos[i + 2] * 0.18;
      }
    }
    geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
    geo.computeVertexNormals();
    const mesh = new THREE.Mesh(geo, material);
    mesh.castShadow = true;
    mesh.receiveShadow = true;
    return mesh;
  }
}

// Map metres (x east, y north) to three: X east, Z south, Y up.
const P = (x, y, h) => [x, h, -y];

const paintMat = new THREE.MeshStandardMaterial({
  vertexColors: true, roughness: 0.92, metalness: 0.0, side: THREE.DoubleSide,
});
const roadMat = new THREE.MeshStandardMaterial({
  vertexColors: true, roughness: 0.90, metalness: 0.0, side: THREE.DoubleSide,
  polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2,
});
try { applySurface(roadMat, 'asphalt', { size: 256, repeat: 1, bumpScale: 0.045 }); } catch (e) { /* boot without canvas */ }
roadMat.vertexColors = true;
const sidewalkMat = new THREE.MeshStandardMaterial({
  vertexColors: true, roughness: 0.92, metalness: 0.0, side: THREE.DoubleSide,
  polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3,
});
try { applySurface(sidewalkMat, 'concrete', { size: 256, repeat: 1, bumpScale: 0.03 }); } catch (e) { /* boot without canvas */ }
sidewalkMat.vertexColors = true;
const waterMat = new THREE.MeshStandardMaterial({
  vertexColors: true, roughness: 0.14, metalness: 0.4, side: THREE.DoubleSide,
});

function ribbon(paint, rawPts, width, colour, height, opts = {}) {
  const pts = densifyRoadPts(rawPts, opts.step || 6);
  const half = width / 2;
  const left = [], right = [];
  for (let i = 0; i < pts.length; i++) {
    const a = pts[Math.max(0, i - 1)];
    const b = pts[Math.min(pts.length - 1, i + 1)];
    let dx = b[0] - a[0], dy = b[1] - a[1];
    const l = Math.hypot(dx, dy) || 1e-6;
    dx /= l; dy /= l;
    const nx = -dy, ny = dx;
    left.push([pts[i][0] + nx * half, pts[i][1] + ny * half]);
    right.push([pts[i][0] - nx * half, pts[i][1] - ny * half]);
  }
  const resolve = typeof paint === 'function' ? paint : () => paint;
  for (let i = 0; i < pts.length - 1; i++) {
    const mid = [(pts[i][0] + pts[i + 1][0]) / 2, (pts[i][1] + pts[i + 1][1]) / 2];
    const target = resolve(mid[0], mid[1]);
    // Deterministic per-segment shade variation: patched, sun-worn asphalt
    // instead of one flat pale strip (no texture preload needed).
    let col = colour;
    if (opts.vary && colour && colour.isColor) {
      col = colour.clone().offsetHSL(0, 0, (((i * 37 + (opts.seed || 0)) % 5) - 2) * 0.014);
    }
    target.quad(P(left[i][0], left[i][1], height), P(right[i][0], right[i][1], height),
               P(right[i + 1][0], right[i + 1][1], height), P(left[i + 1][0], left[i + 1][1], height),
               col);
    if (opts.skirt) {
      const skirtCol = opts.skirtColour || colour;
      const drop = height - opts.skirt;
      target.quad(P(left[i][0], left[i][1], height), P(left[i + 1][0], left[i + 1][1], height),
                 P(left[i + 1][0], left[i + 1][1], drop), P(left[i][0], left[i][1], drop), skirtCol);
      target.quad(P(right[i + 1][0], right[i + 1][1], height), P(right[i][0], right[i][1], height),
                 P(right[i][0], right[i][1], drop), P(right[i + 1][0], right[i + 1][1], drop), skirtCol);
    }
  }
}

// S4 ragged-edge paint (vertex colour only, same Paint mesh / draw call):
// the ribbon is built as across-columns so the asphalt edge can carry a
// dark/cream wear band and the gravel shoulder a rust-brown outer tint.
const WEAR_COL = {
  dark: new THREE.Color('#2b2723'),
  cream: new THREE.Color('#b3a689'),
  rustA: new THREE.Color('#8a5a3a'),
  rustB: new THREE.Color('#6e4630'),
  dirtRust: new THREE.Color('#7d5238'),
  tmp: new THREE.Color(),
};
function wearHash(a, b, c) {
  const s = Math.sin(a * 12.9898 + b * 78.233 + c * 37.719) * 43758.5453;
  return s - Math.floor(s);
}
// kind: 'core' (plain base + per-segment shade), 'edge' (dark/cream wear
// band on the asphalt edge), 'rust' (rust-brown shoulder tint).
function wearColour(kind, col, u, i, vary, baseCol) {
  const t = wearHash(i * 0.73, u < 0 ? 1.3 : 4.7, baseCol.r * 9.1 + (col.seed || 0));
  const outer = Math.abs(u) > 0.999;
  const c = WEAR_COL.tmp;
  c.copy(baseCol).offsetHSL(0, 0, vary);
  if (kind === 'edge') {
    const band = WEAR_COL.dark.clone().lerp(WEAR_COL.cream, Math.pow(t, 1.5));
    if (!outer) band.lerp(baseCol, 0.55); else band.lerp(WEAR_COL.rustB, 0.12);
    c.copy(band);
  } else if (kind === 'rust') {
    const rust = WEAR_COL.rustB.clone().lerp(WEAR_COL.rustA, t);
    if (outer) c.copy(rust).lerp(baseCol, 0.18);
    else c.copy(rust).lerp(baseCol, 0.62);
  }
  return c;
}
// cols: [{ u0, u1, kind, seed }] in half-width units (-1..1). Flat paint:
// no per-vertex height offsets beyond the layer height.
function wearRibbon(paint, rawPts, width, height, baseCol, cols, opts = {}) {
  const pts = densifyRoadPts(rawPts, opts.step || 6);
  const half = width / 2;
  const resolve = typeof paint === 'function' ? paint : () => paint;
  const us = [];
  for (const col of cols) {
    if (!us.includes(col.u0)) us.push(col.u0);
    if (!us.includes(col.u1)) us.push(col.u1);
  }
  const edge = new Map();
  for (const u of us) {
    const arr = [];
    for (let i = 0; i < pts.length; i++) {
      const a = pts[Math.max(0, i - 1)], b = pts[Math.min(pts.length - 1, i + 1)];
      let dx = b[0] - a[0], dy = b[1] - a[1];
      const l = Math.hypot(dx, dy) || 1e-6;
      dx /= l; dy /= l;
      arr.push([pts[i][0] - dy * half * u, pts[i][1] + dx * half * u]);
    }
    edge.set(u, arr);
  }
  for (let i = 0; i < pts.length - 1; i++) {
    const mid = [(pts[i][0] + pts[i + 1][0]) / 2, (pts[i][1] + pts[i + 1][1]) / 2];
    const target = resolve(mid[0], mid[1]);
    const vary = opts.vary ? (((i * 37 + (opts.seed || 0)) % 5) - 2) * 0.014 : 0;
    for (const col of cols) {
      const L = edge.get(col.u0), R = edge.get(col.u1);
      const cL0 = wearColour(col.kind, col, col.u0, i, vary, baseCol);
      const cL1 = cL0.clone();
      const cR0 = wearColour(col.kind, col, col.u1, i, vary, baseCol);
      const cR1 = cR0.clone();
      // S5: vertices on the column's inner edge (col.seamU) are the wet
      // seam line of the road ribbon (vertex flag only, no new geometry).
      const sL = col.seamU !== undefined && col.u0 === col.seamU ? 1 : 0;
      const sR = col.seamU !== undefined && col.u1 === col.seamU ? 1 : 0;
      target.quadVC(
        P(L[i][0], L[i][1], height), P(R[i][0], R[i][1], height),
        P(R[i + 1][0], R[i + 1][1], height), P(L[i + 1][0], L[i + 1][1], height),
        cL0, cR0, cR1, cL1, sL, sR, sR, sL);
    }
  }
}

// S5 wet road: per road chunk, a compact dry copy (Uint8 RGB) and seam flags
// (Uint8) so Storm wetness can darken the road and lift the wet seam line as
// vertex colours on the existing paint mesh (no new pass, no new mesh).
let roadWetRecords = [];
let roadWetVerts = 0;
let roadWetLastW = -1;
let roadWetApplied = { w: 0, darken01: 0, seam01: 0, verts: 0, records: 0 };
const ROAD_WET_SEAM = Object.freeze({ r: 0.60, g: 0.67, b: 0.74, mix: 0.85 });
// S7 night road: wet asphalt #3A4448, a weak warm streak under the gate pool
// and a weak cool streak toward the moon (NW). Vertex colours on the same
// road mesh (no new pass, no planar reflection).
const ROAD_NIGHT = Object.freeze({
  asphalt: Object.freeze({ r: 0x3A / 255, g: 0x44 / 255, b: 0x48 / 255 }),
});
let roadNight01 = 0;
let roadNightGateX = NaN, roadNightGateY = NaN;
let roadNightApplied = { night: 0, gate: null, asphalt: true, streaks: 'cards', verts: 0 };
let roadWetNow = { w: 0, dark: 0, seamK: 0 };
function applyRoadVertexColours() {
  const ww = roadWetNow.w, dark = roadWetNow.dark, seamK = roadWetNow.seamK;
  const nv = roadNight01;
  const N = ROAD_NIGHT;
  if (roadWetRecords.length) {
    for (const rec of roadWetRecords) {
      const attr = rec.mesh.geometry.getAttribute('color');
      if (!attr) continue;
      const arr = attr.array, dry = rec.dry, seam = rec.seam, pos = rec.pos, n = rec.verts;
      for (let i = 0; i < n; i++) {
        const i3 = i * 3;
        const r0 = dry[i3] / 255, g0 = dry[i3 + 1] / 255, b0 = dry[i3 + 2] / 255;
        // Wet asphalt: darker, slightly cooler (red lost faster than blue).
        const r1 = r0 * (1 - dark), g1 = g0 * (1 - dark * 0.94), b1 = b0 * (1 - dark * 0.82);
        let r = r0 + (r1 - r0) * ww, g = g0 + (g1 - g0) * ww, b = b0 + (b1 - b0) * ww;
        if (seam[i]) {
          const k = seamK * ww;
          r += (ROAD_WET_SEAM.r - r) * k;
          g += (ROAD_WET_SEAM.g - g) * k;
          b += (ROAD_WET_SEAM.b - b) * k;
        }
        if (nv > 0.002) {
          // Night wet asphalt base only (#3A4448). The warm smear at the gate
          // and the cool smear under the moon are soft painted road cards in
          // the raid card batch, not vertex colours: vertex colours on this
          // mesh gave hard diagonal bands across the lane.
          const nk = nv * 0.62;
          r += (N.asphalt.r - r) * nk; g += (N.asphalt.g - g) * nk; b += (N.asphalt.b - b) * nk;
        }
        arr[i3] = r; arr[i3 + 1] = g; arr[i3 + 2] = b;
      }
      attr.needsUpdate = true;
    }
  }
  let seamVerts = 0;
  for (const rec of roadWetRecords) seamVerts += rec.hasSeam;
  roadWetApplied = { w: +ww.toFixed(3), darken01: +dark.toFixed(3), seam01: +(seamK * ww).toFixed(3), verts: roadWetVerts, records: roadWetRecords.length, seamVerts };
  roadNightApplied = { night: +nv.toFixed(3), gate: Number.isFinite(roadNightGateX) ? [+roadNightGateX.toFixed(1), +roadNightGateY.toFixed(1)] : null, asphalt: true, streaks: 'cards', verts: roadWetVerts };
  return roadWetApplied;
}
function setRoadWetness(w, darken01, seam01) {
  roadWetNow = {
    w: Math.max(0, Math.min(1, Number(w) || 0)),
    dark: Math.max(0, Math.min(0.6, Number(darken01) || 0)),
    seamK: Math.max(0, Math.min(1, Number(seam01) || 0)) * ROAD_WET_SEAM.mix,
  };
  return applyRoadVertexColours();
}
function setRoadNightLook(night, gate) {
  const nv = Math.max(0, Math.min(1, Number(night) || 0));
  const gx = gate && Number.isFinite(gate.x) ? gate.x : NaN;
  const gy = gate && Number.isFinite(gate.y) ? gate.y : NaN;
  const sameGate = (Number.isFinite(gx) && Number.isFinite(roadNightGateX))
    ? (Math.hypot(gx - roadNightGateX, gy - roadNightGateY) < 0.4)
    : (gx === roadNightGateX && gy === roadNightGateY);
  if (sameGate && Math.abs(nv - roadNight01) < 0.008) return roadNightApplied;
  roadNight01 = nv; roadNightGateX = gx; roadNightGateY = gy;
  applyRoadVertexColours();
  return roadNightApplied;
}

// A ribbon offset sideways from a centreline: kerbs, sidewalks, shoulders.
function offsetRibbon(paint, rawPts, width, offset, colour, height) {
  const pts = densifyRoadPts(rawPts, 6);
  const half = width / 2;
  const left = [], right = [];
  for (let i = 0; i < pts.length; i++) {
    const a = pts[Math.max(0, i - 1)];
    const b = pts[Math.min(pts.length - 1, i + 1)];
    let dx = b[0] - a[0], dy = b[1] - a[1];
    const l = Math.hypot(dx, dy) || 1e-6;
    dx /= l; dy /= l;
    const nx = -dy, ny = dx;
    left.push([pts[i][0] + nx * (offset + half), pts[i][1] + ny * (offset + half)]);
    right.push([pts[i][0] + nx * (offset - half), pts[i][1] + ny * (offset - half)]);
  }
  const resolve = typeof paint === 'function' ? paint : () => paint;
  for (let i = 0; i < pts.length - 1; i++) {
    const target = resolve((pts[i][0] + pts[i + 1][0]) / 2, (pts[i][1] + pts[i + 1][1]) / 2);
    target.quad(P(left[i][0], left[i][1], height), P(right[i][0], right[i][1], height),
               P(right[i + 1][0], right[i + 1][1], height), P(left[i + 1][0], left[i + 1][1], height),
               colour);
  }
}

function pointAt(pts, cum, d) {
  let i = 1;
  while (i < cum.length && cum[i] < d) i++;
  if (i >= pts.length) return pts[pts.length - 1];
  const span = cum[i] - cum[i - 1];
  const t = span > 1e-6 ? (d - cum[i - 1]) / span : 0;
  const a = pts[i - 1], b = pts[i];
  return [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t];
}

// Lane dashes along the centreline of the wide roads, every 6 m.
function centreDashes(paint, pts, colour, height, offset = 0) {
  const cum = [0];
  for (let i = 1; i < pts.length; i++) {
    cum.push(cum[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
  }
  const total = cum[cum.length - 1];
  if (total < 8) return;
  const STEP = 6, DASH = 2.8, HALF = 0.09;
  for (let d = 2.5; d + DASH < total; d += STEP) {
    const a = pointAt(pts, cum, d);
    const b = pointAt(pts, cum, d + DASH);
    let dx = b[0] - a[0], dy = b[1] - a[1];
    const l = Math.hypot(dx, dy) || 1e-6;
    dx /= l; dy /= l;
    const nx = -dy * HALF, ny = dx * HALF;
    const ox = -dy * offset, oy = dx * offset;
    const target = typeof paint === 'function' ? paint(a[0], a[1]) : paint;
    target.quad(P(a[0] + ox + nx, a[1] + oy + ny, height), P(a[0] + ox - nx, a[1] + oy - ny, height),
               P(b[0] + ox - nx, b[1] + oy - ny, height), P(b[0] + ox + nx, b[1] + oy + ny, height), colour);
  }
}

function grassTexture() {
  try {
    const rec = surfaceTexture('grass', 128);
    rec.map.repeat.set(1, 1);
    return rec.map;
  } catch (e) {
    const size = 128;
    const c = document.createElement('canvas');
    c.width = c.height = size;
    const g = c.getContext('2d');
    g.fillStyle = '#607a3e';
    g.fillRect(0, 0, size, size);
    const tex = new THREE.CanvasTexture(c);
    tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
    tex.colorSpace = THREE.SRGBColorSpace;
    tex.generateMipmaps = true;
    tex.minFilter = THREE.LinearMipmapLinearFilter;
    tex.anisotropy = 2;
    return tex;
  }
}

// ------------------------------------------------- world detail -------------

// Colours for the detail the world build gets from its trim atlas, the CC0 trees and the
// skate kit: the same family, flat, so they read at skate speed.
const COL = {
  trunk: new THREE.Color('#5b4632'), bark: new THREE.Color('#7a5b3e'),
  barkDark: new THREE.Color('#553f2d'), ink: new THREE.Color('#1f1b18'),
  cypress: new THREE.Color('#698454'), cypressLight: new THREE.Color('#98aa6c'),
  cypressDark: new THREE.Color('#4b6545'), oak: new THREE.Color('#698454'),
  oakLight: new THREE.Color('#98aa6c'), oakDark: new THREE.Color('#4b6545'),
  oakUnder: new THREE.Color('#3c503b'),
  oakUnder: new THREE.Color('#2f3a30'),
  steel: new THREE.Color('#8d9499'), dark: new THREE.Color('#4a4d52'),
  wood: new THREE.Color('#8a6b4a'), lamp: new THREE.Color('#f3e2b0'),
  concrete: new THREE.Color('#b9b4a8'),
  glass: new THREE.Color(WINDOW_GLASS), frame: new THREE.Color(WINDOW_FRAME),
  lit: new THREE.Color('#e8c98c'), cornice: new THREE.Color('#c8c6c0'),
  roof: new THREE.Color(MAT.roof), roofMetal: new THREE.Color(MAT.roofMetal),
  asphalt: new THREE.Color(MAT.asphalt), sidewalk: new THREE.Color(MAT.sidewalk),
  awning: [new THREE.Color('#9c3d33'), new THREE.Color('#3f6b52'), new THREE.Color('#37566f')],
};

// Shop boards where no business record names the building. Generic words only:
// no real brand, no sound-alike, no chain colour layout.
const FASCIA_NAMES = ['MARKET', 'HARDWARE', 'CAFE', 'SHOES', 'FEED & SEED', 'FLORIST',
  'BAKERY', 'PHARMACY', 'BARBER', 'RESALE', 'LAUNDRY', 'DINER'];
const STREET_SIGNS = ['street_sign_lee.png', 'street_sign_hannah.png', 'street_sign_co92.png',
  'street_sign_spring.png', 'street_sign_thornton.png', 'street_sign_townview.png',
  'street_sign_church.png'];

let seedState = 1;
function rnd() {
  seedState = (seedState * 16807) % 2147483647;
  return seedState / 2147483647;
}

// Coarse uniform grid, so placement can ask "what is within r metres?" cheaply.
class Grid {
  constructor(cell) { this.cell = cell; this.cells = new Map(); }
  _key(i, j) { return i * 73856093 + j * 19349663; }
  add(x, y, item) {
    const k = this._key(Math.floor(x / this.cell), Math.floor(y / this.cell));
    let a = this.cells.get(k);
    if (!a) { a = []; this.cells.set(k, a); }
    a.push(item);
  }
  forNear(x, y, r, cb) {
    const c = this.cell;
    const i0 = Math.floor((x - r) / c), i1 = Math.floor((x + r) / c);
    const j0 = Math.floor((y - r) / c), j1 = Math.floor((y + r) / c);
    for (let i = i0; i <= i1; i++) {
      for (let j = j0; j <= j1; j++) {
        const a = this.cells.get(this._key(i, j));
        if (a) for (const it of a) cb(it);
      }
    }
  }
  addBB(bb, item) {
    if (!bb) return;
    const c = this.cell;
    const i0 = Math.floor(bb[0] / c), i1 = Math.floor(bb[1] / c);
    const j0 = Math.floor(bb[2] / c), j1 = Math.floor(bb[3] / c);
    for (let i = i0; i <= i1; i++) {
      for (let j = j0; j <= j1; j++) this.add((i + 0.5) * c, (j + 0.5) * c, item);
    }
  }
}

function bboxDist(bb, x, y) {
  const dx = Math.max(bb[0] - x, 0, x - bb[1]);
  const dy = Math.max(bb[2] - y, 0, y - bb[3]);
  return Math.hypot(dx, dy);
}

// Placement guard from AGENTS.md: keep trees and props >11 m from a building footprint.
function clearOfBuildings(index, x, y, r) {
  let clear = true;
  index.forNear(x, y, r, bb => { if (clear && bboxDist(bb, x, y) < r) clear = false; });
  return clear;
}

// Guard census probe (permanent inert instrument): min bboxDist over exactly the cells clearOfBuildings scans.
function clearDist(index, x, y, r) {
  let d = Infinity;
  index.forNear(x, y, r, bb => { const v = bboxDist(bb, x, y); if (v < d) d = v; });
  return d;
}

// Nearest road sample within maxR: [x, y, width, distance], or null.
function nearestRoadPoint(index, x, y, maxR) {
  let best = null;
  let bd = maxR;
  index.forNear(x, y, maxR, p => {
    const d = Math.hypot(p[0] - x, p[1] - y);
    if (d < bd) { bd = d; best = p; }
  });
  return best ? [best[0], best[1], best[2], bd] : null;
}

// OSM building kinds, grouped the way the world build's archetypes group them. Each
// building is built as the kind it is: a shed is not a shop, a barn is not a house.
const KIND_SETS = {
  garage: ['garage', 'garages', 'shed', 'carport', 'storage', 'hangar', 'silo',
           'greenhouse', 'roof'],
  barn: ['barn', 'farm_auxiliary', 'stable', 'cowshed', 'sty'],
  church: ['church', 'chapel', 'cathedral', 'mosque', 'shrine', 'religious'],
  civic: ['school', 'college', 'university', 'civic', 'public', 'government',
          'townhall', 'museum', 'library', 'hospital', 'community_centre',
          'fire_station', 'police', 'courthouse'],
  retail: ['retail', 'commercial', 'shop', 'supermarket', 'convenience', 'restaurant',
           'fast_food', 'fuel', 'kiosk', 'hotel', 'motel', 'office', 'bank',
           'pharmacy', 'department_store', 'mall', 'marketplace', 'bakery', 'cafe',
           'bar', 'warehouse'],
  industrial: ['industrial', 'factory', 'works', 'manufacture', 'storage_tank',
               'shed_industrial'],
  house: ['house', 'residential', 'detached', 'semidetached_house', 'apartments',
          'terrace', 'bungalow', 'cabin', 'hut', 'yes', 'roof_line', 'static_caravan',
          'mobile_home', 'trailer', 'dormitory', 'farm'],
};

// Public-place words in the OSM building name, for places with no business record.
const NAME_CLASSES = [
  ['town hall', 'civic'], ['city hall', 'civic'], ['school', 'civic'],
  ['library', 'civic'], ['church', 'church'], ['chapel', 'church'],
  ['cemetery', 'church'],
];

// Buildings named after a real business are matched to the inventory record
// (data/world/businesses.json) by name; the record supplies the original game
// name for the board and the kind for the building class. Matching ignores
// case and punctuation ("McDonald's" == "mcdonald s").
function normaliseName(name) {
  return (name || '').toLowerCase().replace(/[^a-z0-9]+/g, ' ').trim();
}

const BUSINESS_INDEX = BUSINESSES.map(b => ({ ...b, key: normaliseName(b.real) }))
  .filter(b => b.key.length >= 4)
  .sort((a, b) => b.key.length - a.key.length);

function businessFor(name) {
  const n = normaliseName(name);
  if (n.length < 4) return null;
  for (const biz of BUSINESS_INDEX) {
    if (n.indexOf(biz.key) >= 0 || biz.key.indexOf(n) >= 0) return biz;
  }
  return null;
}

// Business kinds that are civic or religious buildings rather than shops.
const BIZ_CLASS = {
  bank: 'civic', library: 'civic', townhall: 'civic', school: 'civic',
  park: 'civic', state_park: 'civic', church: 'church', cemetery: 'church',
};

function kindClass(kind, name) {
  const biz = businessFor(name);
  if (biz) return BIZ_CLASS[biz.kind] || 'retail';
  const n = (name || '').toLowerCase();
  if (n) {
    for (const [needle, cls] of NAME_CLASSES) {
      if (n.indexOf(needle) >= 0) return cls;
    }
  }
  const k = (kind || '').toLowerCase();
  for (const cls of Object.keys(KIND_SETS)) {
    if (KIND_SETS[cls].indexOf(k) >= 0) return cls;
  }
  return 'house';
}

// US-72 through town is the world build's 17 m ribbon, not the generic highway width.
function isUS72(name) {
  const toks = String(name || '').toLowerCase().replace(/\./g, ' ').split(/[^a-z0-9]+/).filter(Boolean);
  return toks.indexOf('72') >= 0 && (toks.indexOf('us') >= 0 || toks.indexOf('united') >= 0);
}
function roadWidth(road) {
  const name = (road.name || '').toLowerCase();
  if (isUS72(name)) return 17;
  return ROAD_W[road.highway] || 6;
}

// ---------------------------------------------------------- painted roads ---
// Roads are painted ON the terrain mesh by its material shader. No ribbon
// geometry sits above the ground: the terrain triangle surface is the road,
// the wheels, the player and the loot (one height sampler: the mesh itself).
let roadPaintSpecs = [];
let roadPaintNetwork = null;
let roadPaintSource = null;

// Exact triangle sampler for the visible Blender terrain tiles. Positions stay
// in their existing typed arrays; a 96 m bucket grid narrows each query to the
// few triangles that can contain the point.
function createTerrainSurfaceSampler(meshes) {
  const CELL = 96;
  const started = performance.now();
  const entries = [];
  let minX = Infinity, maxX = -Infinity, minY = Infinity, maxY = -Infinity;
  for (const mesh of meshes) {
    const geo = mesh && mesh.geometry;
    const pos = geo && geo.attributes && geo.attributes.position;
    if (!pos || !pos.array) continue;
    const arr = pos.array;
    const stride = pos.itemSize || 3;
    const index = geo.index;
    const idx = index ? index.array : null;
    const triCount = index ? (index.count / 3) | 0 : (pos.count / 3) | 0;
    const m = mesh.matrixWorld ? mesh.matrixWorld.elements : null;
    const identity = !m || (Math.abs(m[0] - 1) < 1e-6 && Math.abs(m[5] - 1) < 1e-6
      && Math.abs(m[10] - 1) < 1e-6 && Math.abs(m[12]) < 1e-6 && Math.abs(m[13]) < 1e-6
      && Math.abs(m[14]) < 1e-6 && Math.abs(m[1]) < 1e-6 && Math.abs(m[2]) < 1e-6
      && Math.abs(m[4]) < 1e-6 && Math.abs(m[6]) < 1e-6 && Math.abs(m[8]) < 1e-6
      && Math.abs(m[9]) < 1e-6);
    entries.push({ arr, stride, idx, triCount, m: identity ? null : m });
    for (let i = 0; i < pos.count; i++) {
      const o = i * stride;
      let x, y, h;
      if (identity) {
        x = arr[o]; h = arr[o + 1]; y = -arr[o + 2];
      } else {
        const a = arr[o], b = arr[o + 1], c = arr[o + 2];
        x = m[0] * a + m[4] * b + m[8] * c + m[12];
        h = m[1] * a + m[5] * b + m[9] * c + m[13];
        y = -(m[2] * a + m[6] * b + m[10] * c + m[14]);
      }
      if (x < minX) minX = x; if (x > maxX) maxX = x;
      if (y < minY) minY = y; if (y > maxY) maxY = y;
    }
  }
  if (!entries.length) return null;
  const cols = Math.max(1, Math.ceil((maxX - minX) / CELL) + 1);
  const rows = Math.max(1, Math.ceil((maxY - minY) / CELL) + 1);
  const buckets = new Array(cols * rows);
  let nTris = 0;
  for (let mi = 0; mi < entries.length; mi++) {
    const e = entries[mi];
    const arr = e.arr, stride = e.stride, idx = e.idx, m = e.m, triCount = e.triCount;
    for (let t = 0; t < triCount; t++) {
      const ia = idx ? idx[t * 3] : t * 3;
      const ib = idx ? idx[t * 3 + 1] : t * 3 + 1;
      const ic = idx ? idx[t * 3 + 2] : t * 3 + 2;
      let ax, ay, bx, by, cx, cy;
      if (!m) {
        let o = ia * stride; ax = arr[o]; ay = -arr[o + 2];
        o = ib * stride; bx = arr[o]; by = -arr[o + 2];
        o = ic * stride; cx = arr[o]; cy = -arr[o + 2];
      } else {
        let o = ia * stride; ax = m[0] * arr[o] + m[4] * arr[o + 1] + m[8] * arr[o + 2] + m[12]; ay = -(m[2] * arr[o] + m[6] * arr[o + 1] + m[10] * arr[o + 2] + m[14]);
        o = ib * stride; bx = m[0] * arr[o] + m[4] * arr[o + 1] + m[8] * arr[o + 2] + m[12]; by = -(m[2] * arr[o] + m[6] * arr[o + 1] + m[10] * arr[o + 2] + m[14]);
        o = ic * stride; cx = m[0] * arr[o] + m[4] * arr[o + 1] + m[8] * arr[o + 2] + m[12]; cy = -(m[2] * arr[o] + m[6] * arr[o + 1] + m[10] * arr[o + 2] + m[14]);
      }
      if (ax !== ax || bx !== bx || cx !== cx || ay !== ay || by !== by || cy !== cy) continue;
      const x0 = Math.max(0, Math.floor((Math.min(ax, bx, cx) - minX) / CELL));
      const x1 = Math.min(cols - 1, Math.floor((Math.max(ax, bx, cx) - minX) / CELL));
      const y0 = Math.max(0, Math.floor((Math.min(ay, by, cy) - minY) / CELL));
      const y1 = Math.min(rows - 1, Math.floor((Math.max(ay, by, cy) - minY) / CELL));
      if (x0 > x1 || y0 > y1) continue;
      const packed = mi * 1048576 + t;
      for (let gy = y0; gy <= y1; gy++) {
        let k = gy * cols + x0;
        for (let gx = x0; gx <= x1; gx++, k++) {
          const b = buckets[k];
          if (b) b.push(packed); else buckets[k] = [packed];
        }
      }
    }
    nTris += triCount;
  }

  function sample(x, y) {
    if (!(x >= minX && x <= maxX && y >= minY && y <= maxY)) return NaN;
    const gx = Math.floor((x - minX) / CELL), gy = Math.floor((y - minY) / CELL);
    if (gx < 0 || gy < 0 || gx >= cols || gy >= rows) return NaN;
    const list = buckets[gy * cols + gx];
    if (!list) return NaN;
    let best = NaN;
    for (let k = 0; k < list.length; k++) {
      const packed = list[k];
      const mi = Math.floor(packed / 1048576);
      const tri = packed - mi * 1048576;
      const e = entries[mi];
      const arr = e.arr, stride = e.stride, idx = e.idx, m = e.m;
      const ia = idx ? idx[tri * 3] : tri * 3;
      const ib = idx ? idx[tri * 3 + 1] : tri * 3 + 1;
      const ic = idx ? idx[tri * 3 + 2] : tri * 3 + 2;
      let ax, ay, ah, bx, by, bh, cx, cy, ch;
      if (!m) {
        let o = ia * stride; ax = arr[o]; ah = arr[o + 1]; ay = -arr[o + 2];
        o = ib * stride; bx = arr[o]; bh = arr[o + 1]; by = -arr[o + 2];
        o = ic * stride; cx = arr[o]; ch = arr[o + 1]; cy = -arr[o + 2];
      } else {
        let o = ia * stride; ax = m[0] * arr[o] + m[4] * arr[o + 1] + m[8] * arr[o + 2] + m[12]; ah = m[1] * arr[o] + m[5] * arr[o + 1] + m[9] * arr[o + 2] + m[13]; ay = -(m[2] * arr[o] + m[6] * arr[o + 1] + m[10] * arr[o + 2] + m[14]);
        o = ib * stride; bx = m[0] * arr[o] + m[4] * arr[o + 1] + m[8] * arr[o + 2] + m[12]; bh = m[1] * arr[o] + m[5] * arr[o + 1] + m[9] * arr[o + 2] + m[13]; by = -(m[2] * arr[o] + m[6] * arr[o + 1] + m[10] * arr[o + 2] + m[14]);
        o = ic * stride; cx = m[0] * arr[o] + m[4] * arr[o + 1] + m[8] * arr[o + 2] + m[12]; ch = m[1] * arr[o] + m[5] * arr[o + 1] + m[9] * arr[o + 2] + m[13]; cy = -(m[2] * arr[o] + m[6] * arr[o + 1] + m[10] * arr[o + 2] + m[14]);
      }
      const den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy);
      if (Math.abs(den) < 1e-12) continue;
      const w0 = ((by - cy) * (x - cx) + (cx - bx) * (y - cy)) / den;
      if (w0 < -1e-5 || w0 > 1 + 1e-5) continue;
      const w1 = ((cy - ay) * (x - cx) + (ax - cx) * (y - cy)) / den;
      if (w1 < -1e-5 || w1 > 1 + 1e-5) continue;
      const w2 = 1 - w0 - w1;
      if (w2 < -1e-5 || w2 > 1 + 1e-5) continue;
      const h = w0 * ah + w1 * bh + w2 * ch;
      if (!(h <= best)) best = h;
    }
    return best;
  }
  return { sample, minX, maxX, minY, maxY, cell: CELL, triangles: nTris, cells: buckets.length,
    buildMs: Math.round(performance.now() - started) };
}

// Pack the road network into three small float textures: cell start/count,
// a flat segment-index list, and two texels per segment. The terrain shader
// reads only the cell for its pixel, so grass pixels pay one lookup and no
// loop; road pixels test only the handful of centreline segments nearby.
function buildRoadPaintNetwork() {
  const CELL = 16;
  const X0 = -712, Y0 = -3512, X1 = 6100, Y1 = 4500;
  const cols = Math.ceil((X1 - X0) / CELL), rows = Math.ceil((Y1 - Y0) / CELL);
  const segs = [];
  for (let ri = 0; ri < roadPaintSpecs.length; ri++) {
    const spec = roadPaintSpecs[ri];
    if (!spec || !spec.pts || spec.pts.length < 2) continue;
    const code = ri * 8 + (spec.sidewalk ? 4 : 0) + spec.style;
    const shoulderW = Number.isFinite(spec.shoulderWidth) ? spec.shoulderWidth : 0.55;
    let s0 = 0;
    for (let i = 0; i < spec.pts.length - 1; i++) {
      const a = spec.pts[i], b = spec.pts[i + 1];
      const dx = b[0] - a[0], dy = b[1] - a[1];
      const len = Math.hypot(dx, dy);
      if (len < 0.05) continue;
      if (!(Math.max(a[0], b[0]) < X0 - 12 || Math.min(a[0], b[0]) > X1 + 12
        || Math.max(a[1], b[1]) < Y0 - 12 || Math.min(a[1], b[1]) > Y1 + 12)) {
        segs.push(a[0], a[1], b[0], b[1], spec.width * 0.5, s0, code, shoulderW);
      }
      s0 += len;
    }
  }
  const segCount = (segs.length / 8) | 0;
  const buckets = new Map();
  for (let si = 0; si < segCount; si++) {
    const o = si * 8;
    const ax = segs[o], ay = segs[o + 1], bx = segs[o + 2], by = segs[o + 3];
    const hw = segs[o + 4], code = segs[o + 6] | 0, shoulderW = segs[o + 7];
    const sidewalk = (code & 4) !== 0;
    const pad = hw + (sidewalk ? 1.5 : shoulderW) + 0.8;
    const c0 = Math.max(0, Math.floor((Math.min(ax, bx) - pad - X0) / CELL));
    const c1 = Math.min(cols - 1, Math.floor((Math.max(ax, bx) + pad - X0) / CELL));
    const r0 = Math.max(0, Math.floor((Math.min(ay, by) - pad - Y0) / CELL));
    const r1 = Math.min(rows - 1, Math.floor((Math.max(ay, by) + pad - Y0) / CELL));
    for (let cy = r0; cy <= r1; cy++) {
      for (let cx = c0; cx <= c1; cx++) {
        const k = cy * cols + cx;
        let arr = buckets.get(k);
        if (!arr) { arr = []; buckets.set(k, arr); }
        arr.push(si);
      }
    }
  }
  const cellData = new Float32Array(cols * rows * 4);
  const listArr = [];
  let maxCount = 0;
  for (const [k, arr] of buckets) {
    cellData[k * 4] = listArr.length;
    cellData[k * 4 + 1] = arr.length;
    for (const si of arr) listArr.push(si);
    if (arr.length > maxCount) maxCount = arr.length;
  }
  const TW = 1024;
  const listRows = Math.max(1, Math.ceil(listArr.length / TW));
  const listData = new Float32Array(TW * listRows * 4);
  for (let i = 0; i < listArr.length; i++) listData[i * 4] = listArr[i];
  const dataRows = Math.max(1, Math.ceil((segCount * 2) / TW));
  const data = new Float32Array(TW * dataRows * 4);
  for (let si = 0; si < segCount; si++) {
    const o = si * 8, d = si * 8;
    data[d] = segs[o]; data[d + 1] = segs[o + 1]; data[d + 2] = segs[o + 2]; data[d + 3] = segs[o + 3];
    data[d + 4] = segs[o + 4]; data[d + 5] = segs[o + 5]; data[d + 6] = segs[o + 6]; data[d + 7] = segs[o + 7];
  }
  function makeTex(dataArr, w, h) {
    const tex = new THREE.DataTexture(dataArr, w, h, THREE.RGBAFormat, THREE.FloatType);
    tex.minFilter = THREE.NearestFilter;
    tex.magFilter = THREE.NearestFilter;
    tex.wrapS = THREE.ClampToEdgeWrapping;
    tex.wrapT = THREE.ClampToEdgeWrapping;
    tex.generateMipmaps = false;
    tex.needsUpdate = true;
    return tex;
  }
  return {
    grid: new THREE.Vector4(X0, Y0, CELL, cols), rows, cols, segCount, maxCount,
    listLen: listArr.length,
    cellTex: makeTex(cellData, cols, rows),
    listTex: makeTex(listData, TW, listRows),
    dataTex: makeTex(data, TW, dataRows),
  };
}

// Shape-painted ground (VFX slice 1): store terrain colour by elevation and
// slope as vertex colours. Rock on steep faces, deep green low/wet ground, a
// sand shore band at the bottom, straw uplands; low-frequency world noise keeps
// the transitions soft. One pass at map load, one extra vec3 per vertex.
function paintTerrainVertexColors(terrainMeshes) {
  const started = performance.now();
  let minY = Infinity, maxY = -Infinity, vertices = 0, paintedMeshes = 0;
  for (const mesh of terrainMeshes) {
    const geo = mesh.geometry;
    if (!geo || !geo.attributes || !geo.attributes.position) continue;
    mesh.updateWorldMatrix(true, false);
    const e = mesh.matrixWorld.elements;
    const pos = geo.attributes.position;
    for (let i = 0; i < pos.count; i++) {
      const y = e[1] * pos.getX(i) + e[5] * pos.getY(i) + e[9] * pos.getZ(i) + e[13];
      if (y < minY) minY = y;
      if (y > maxY) maxY = y;
    }
  }
  if (!Number.isFinite(minY) || !Number.isFinite(maxY) || maxY - minY < 0.5) return null;
  const nm = new THREE.Matrix3();
  for (const mesh of terrainMeshes) {
    const geo = mesh.geometry;
    if (!geo || !geo.attributes || !geo.attributes.position || !geo.attributes.normal) continue;
    if (geo.userData.rswGroundPaint) continue;
    mesh.updateWorldMatrix(true, false);
    const e = mesh.matrixWorld.elements;
    nm.getNormalMatrix(mesh.matrixWorld);
    const nme = nm.elements;
    const pos = geo.attributes.position, nor = geo.attributes.normal;
    const count = pos.count;
    const col = new Float32Array(count * 3);
    for (let i = 0; i < count; i++) {
      const x = pos.getX(i), y = pos.getY(i), z = pos.getZ(i);
      const wx = e[0] * x + e[4] * y + e[8] * z + e[12];
      const wy = e[1] * x + e[5] * y + e[9] * z + e[13];
      const wz = e[2] * x + e[6] * y + e[10] * z + e[14];
      const nx0 = nor.getX(i), ny0 = nor.getY(i), nz0 = nor.getZ(i);
      const nx = nme[0] * nx0 + nme[3] * ny0 + nme[6] * nz0;
      const ny = nme[1] * nx0 + nme[4] * ny0 + nme[7] * nz0;
      const nz = nme[2] * nx0 + nme[5] * ny0 + nme[8] * nz0;
      const nl = Math.hypot(nx, ny, nz) || 1;
      const tint = groundTintAt(wx, wz, wy, ny / nl, minY, maxY);
      col[i * 3] = tint.r;
      col[i * 3 + 1] = tint.g;
      col[i * 3 + 2] = tint.b;
    }
    geo.setAttribute('color', new THREE.BufferAttribute(col, 3));
    geo.userData.rswGroundPaint = true;
    vertices += count;
    paintedMeshes++;
  }
  const mats = new Set();
  for (const mesh of terrainMeshes) {
    const list = Array.isArray(mesh.material) ? mesh.material : [mesh.material];
    for (const mat of list) if (mat && mat.isMeshStandardMaterial) mats.add(mat);
  }
  for (const mat of mats) {
    mat.vertexColors = true;
    mat.needsUpdate = true;
  }
  return {
    meshes: paintedMeshes, vertices,
    minY: +minY.toFixed(1), maxY: +maxY.toFixed(1),
    ms: Math.round(performance.now() - started),
  };
}

// Night factor for the road lift: the same 0..1 night amount visual_lighting
// uses (Noon 0, Dusk 0.68, Night 1). Shared uniform so every road material
// reads one value; set again whenever the time-of-day preset or survival day
// clock changes.
let rswRoadNightU = null;
function rswSetRoadNight(v) {
  if (rswRoadNightU) rswRoadNightU.value = Math.max(0, Math.min(1, Number(v) || 0));
}

function applyRoadPaintToTerrain(terrainMeshes, net) {
  if (!net || !terrainMeshes || !terrainMeshes.length) return 0;
  const mats = new Set();
  for (const mesh of terrainMeshes) {
    const list = Array.isArray(mesh.material) ? mesh.material : [mesh.material];
    for (const mat of list) if (mat && mat.isMeshStandardMaterial) mats.add(mat);
  }
  const maxSeg = Math.max(1, net.maxCount | 0);
  const roadGlsl = `
uniform vec4 uRoadGrid;
uniform sampler2D uRoadCellTex;
uniform sampler2D uRoadListTex;
uniform sampler2D uRoadDataTex;
uniform vec3 uRoadAsphalt;
uniform vec3 uRoadAsphaltWide;
uniform vec3 uRoadYellow;
uniform vec3 uRoadWhite;
uniform vec3 uRoadShoulder;
uniform vec3 uRoadSidewalk;
uniform vec3 uRoadTrack;
uniform vec3 uRoadTar;
uniform vec3 uRoadInk;
uniform vec3 uRoadJoint;
uniform vec3 uRoadGutter;
uniform float uRoadNight;
uniform vec3 uGrassSage;
uniform vec3 uGrassGold;
uniform vec3 uGrassPine;
float rswRoadMask;
float rswRoadWet;
vec3 rswLift;
vec3 rswGrassLift;

float rswHash12(vec2 q) {
  return fract(sin(dot(q, vec2(127.1, 311.7))) * 43758.5453);
}
float rswNoise2(vec2 q) {
  vec2 i = floor(q), f = fract(q);
  f = f * f * (3.0 - 2.0 * f);
  return mix(mix(rswHash12(i), rswHash12(i + vec2(1.0, 0.0)), f.x),
             mix(rswHash12(i + vec2(0.0, 1.0)), rswHash12(i + vec2(1.0, 1.0)), f.x), f.y);
}
// Sin-free hash and value noise for the road reskin only: same look as
// rswNoise2, about four ALU ops per corner instead of a sin(). The existing
// terrain wash, edge and tuft noise stay on rswNoise2 so ground outside the
// road is unchanged.
float rswHash12b(vec2 q) {
  vec2 p = fract(q * vec2(0.1031, 0.1030));
  p += dot(p, p.yx + 33.33);
  return fract((p.x + p.y) * p.x);
}
float rswNoise2b(vec2 q) {
  vec2 i = floor(q), f = fract(q);
  f = f * f * (3.0 - 2.0 * f);
  return mix(mix(rswHash12b(i), rswHash12b(i + vec2(1.0, 0.0)), f.x),
             mix(rswHash12b(i + vec2(0.0, 1.0)), rswHash12b(i + vec2(1.0, 1.0)), f.x), f.y);
}

// Grass groundcover: the same hand-painted rules as the road, from the hills
// sheet swatches (Sage, Dry Grass Gold, Pine Green). Reuses the terrain wash
// already in hand (streak, washB); no extra noise call, no texture fetch.
vec3 rswPaintGrassFar(vec2 p, float washB, float streak, float fieldK, vec3 mid) {
  // Three value bands from streak and washB (breaks the axis-aligned grid).
  float band = streak * 0.62 + washB * 0.38;
  float b1 = clamp((band - 0.24) * 5.56, 0.0, 1.0);
  float b2 = clamp((band - 0.64) * 5.0, 0.0, 1.0);
  // Dark band: pine green damp shade on the lawn; darker olive gold in the field.
  vec3 dark = mix(uGrassPine * 0.95, mid * 0.74, fieldK);
  vec3 col = mix(dark, mid, b1);
  // Light band: sun-cured highlight; one hatching pass broken by the wash.
  float hatch = step(0.45, fract(p.x * 1.6 + p.y * 0.7)) * step(0.40, washB);
  col *= 0.94 + 0.07 * hatch + 0.16 * b2;
  return col;
}

// Near-field dry grass (field only, first ~8 m): three clear value bands on
// the ground itself (low x0.68, mid x1, high x1.32), warm gold near the sheet
// hue (#C9A86A), tapered blade strokes (~50% of small cells, dark base to
// light tip) and sparse dry tufts (~7%). One hash per cell; no new draw,
// program or texture fetch.
vec3 rswPaintGrassNear(vec2 p, float washA, vec3 mid) {
  float bandN = 1.0 - abs(2.0 * fract(p.x * 1.20 + p.y * 0.60 + washA * 0.9) - 1.0);
  float b1 = step(0.33, bandN);
  float b2 = step(0.74, bandN);
  // Soft value bands (low x0.84, high x1.16) support the blades; they are
  // not the main read.
  float nb = 0.84 + 0.16 * (b1 + b2);
  vec3 col = mid * vec3(0.635, 0.596, 0.508) * nb;
  // Short strokes: about one per 0.16 m cell; each stroke takes its own
  // angle (3 directions) and colour from the one cell hash. About 58% of
  // cells carry a gold blade, 30% a green-olive blade (sage/pine), and ~7%
  // of cells are dry straw tufts.
  vec2 g = p * 6.0;
  vec2 i = floor(g);
  vec2 f = fract(g) - 0.5;
  float sh = rswHash12b(i + 17.0);
  vec2 dir = sh < 0.33 ? vec2(0.94, 0.34) : (sh < 0.66 ? vec2(0.34, -0.94) : vec2(0.62, 0.78));
  float u = dot(f, dir);
  float v = dot(f, vec2(-dir.y, dir.x));
  float au = abs(u);
  float on = step(au, 0.38) * step(abs(v), 0.10 * (1.0 - au * 1.9));
  float cov = fract(sh * 7.31);
  float blade = on * step(cov, 0.58);
  float st = step(0.93, sh);
  float green = step(cov, 0.174);
  float t = u * 1.3 + 0.5;
  col *= 1.0 - blade * (1.0 - green) * (0.34 - 0.40 * t);
  col = mix(col, mix(uGrassSage, uGrassPine, 0.35) * (0.62 + 0.25 * t), blade * green * 0.75);
  col *= 1.0 + 0.55 * on * st;
  return col;
}

vec3 rswPaintGrass(vec2 p, float washA, float washB, float streak, float fieldK, float aa) {
  // Lawn (town) sage; field dry gold.
  vec3 mid = mix(uGrassSage, uGrassGold, fieldK);
  vec3 col = rswPaintGrassFar(p, washB, streak, fieldK, mid);
  float nearK = fieldK * clamp((0.085 - aa) * 20.0, 0.0, 1.0);
  if (nearK > 0.01) {
    col = mix(col, rswPaintGrassNear(p, washA, mid), nearK);
  }
  return col;
}

void rswPaintRoad(inout vec3 col) {
  rswRoadMask = 0.0;
  rswRoadWet = 0.0;
  rswLift = vec3(0.0);
  rswGrassLift = vec3(0.0);
  vec2 p = vRoadMapPos;
  // Town vs field: paint region from map position (town centre downtown).
  vec2 gp2 = p - vec2(2260.0, -2450.0);
  float fieldK = smoothstep(90000.0, 230400.0, dot(gp2, gp2));
  // Hand-painted terrain wash: cut saturated greens, warm the whole surface
  // and break the smooth tiling with two world-stable brush washes and a
  // long streak. No texture fetch, no extra pass; three value-noise checks
  // (12 sin hashes) per terrain pixel.
  float washA = rswNoise2(p * 0.085);
  float washB = rswNoise2(p * 0.31 + 11.7);
  float streak = rswNoise2(vec2(p.x * 0.055, p.y * 0.42) + 3.1);
  float lum0 = dot(col, vec3(0.299, 0.587, 0.114));
  col = mix(vec3(lum0), col, 0.88);
  col *= vec3(1.03, 1.0, 0.93);
  col *= 0.90 + washA * 0.15 + washB * 0.09;
  col += vec3(0.030, 0.024, 0.012) * (streak - 0.5);
  vec3 groundBase = col;
  // Edge width from the screen-space footprint, sampled once in uniform flow
  // (fwidth inside a per-pixel-size loop is undefined on mobile GPUs).
  float aa = clamp(length(fwidth(p)) * 0.75, 0.03, 0.4);
  vec2 gp = (p - uRoadGrid.xy) / uRoadGrid.z;
  ivec2 cell = ivec2(floor(gp));
  ivec2 cs = textureSize(uRoadCellTex, 0);
  int start = 0;
  int count = 0;
  if (cell.x >= 0 && cell.y >= 0 && cell.x < cs.x && cell.y < cs.y) {
    vec2 info = texelFetch(uRoadCellTex, cell, 0).rg;
    start = int(info.x + 0.5);
    count = int(info.y + 0.5);
  }
  // 10-30 cm ragged edge at two world-space scales, computed once only when
  // the cell holds road segments. Same amplitude and scales as before; the
  // road-only sin-free noise keeps 8 sin() calls off road pixels.
  float rag = 0.0;
  if (count > 0) {
    rag = (rswNoise2b(p * 4.6) - 0.5) * 0.24
        + (rswNoise2b(p * 10.5 + 3.7) - 0.5) * 0.12;
  }
  float asphalt = 0.0, shoulder = 0.0, sidewalk = 0.0;
  float bestNorm = 1e9, bestW = 0.0, bestRawW = 0.0, bestDist = 0.0, bestS = 0.0, bestCode = 0.0, bestShoulder = 0.55;
  float coverId = -1.0, otherCover = 0.0;
  for (int k = 0; k < ${maxSeg}; k++) {
    if (k >= count) break;
    int li = start + k;
    int seg = int(texelFetch(uRoadListTex, ivec2(li & 1023, li >> 10), 0).r + 0.5);
    int t0 = seg * 2;
    vec4 d0 = texelFetch(uRoadDataTex, ivec2(t0 & 1023, t0 >> 10), 0);
    int t1 = t0 + 1;
    vec4 d1 = texelFetch(uRoadDataTex, ivec2(t1 & 1023, t1 >> 10), 0);
    vec2 a = d0.xy;
    vec2 ab = d0.zw - a;
    float len2 = max(dot(ab, ab), 1e-6);
    float t = clamp(dot(p - a, ab) / len2, 0.0, 1.0);
    float dist = length(p - (a + ab * t));
    float hw = d1.x;
    float code = d1.z;
    float rid = floor(code / 8.0);
    float sAlong = d1.y + t * sqrt(len2);
    // Low-frequency 2-5 m width swell along the road (two cheap sines, stable
    // per road id); dEff below applies the shared 10-30 cm ragged edge.
    float widthWob = sin(sAlong * 0.085 + rid * 1.7) * 0.62 + sin(sAlong * 0.031 + rid * 4.3) * 0.38;
    float hwEff = max(0.55, hw + widthWob * 1.35);
    float dEff = dist - rag;
    float aMask = 1.0 - smoothstep(hwEff - aa * 0.5, hwEff + aa * 0.5, dEff);
    asphalt = max(asphalt, aMask);
    float sw = mod(floor(code / 4.0), 2.0);
    float shoulderW = d1.w > 0.01 ? d1.w : 0.55;
    float outer = hwEff + (sw > 0.5 ? 1.5 : shoulderW);
    float band = 1.0 - smoothstep(outer - aa * 0.5, outer + aa * 0.5, dEff);
    if (sw > 0.5) sidewalk = max(sidewalk, band);
    else shoulder = max(shoulder, band);
    if (dEff < hwEff + 0.05) {
      if (coverId < -0.5) coverId = rid;
      else if (abs(rid - coverId) > 0.5) otherCover = 1.0;
    }
    float norm = max(dEff, 0.0) / max(hwEff, 0.1);
    if (norm < bestNorm) {
      bestNorm = norm; bestW = hwEff; bestRawW = hw; bestDist = dEff;
      bestS = sAlong; bestCode = code; bestShoulder = shoulderW;
    }
  }
  // Ground grass under the road paint (one call site per pixel): the road
  // colours then cover their own pixels.
  vec3 grassCol = rswPaintGrass(p, washA, washB, streak, fieldK, aa);
  vec3 base = grassCol;
  // Road reskin: colours from Jesce's road sheet, painted in road space
  // (s along the road, d across it, metres). Two cheap two-hash noises: broad
  // value bands across the road and vertical brush streaks. No texture fetch,
  // no new pass, only what reads at phone size.
  float rid0 = floor(bestCode / 8.0);
  float bD = bestDist * 0.33;
  float bF = fract(bD);
  float bS = floor(bestS * 0.13 + rid0 * 4.1);
  float bandN = mix(rswHash12b(vec2(floor(bD), bS)), rswHash12b(vec2(floor(bD) + 1.0, bS)), bF);
  float brushN = rswHash12b(vec2(floor(bestDist * 3.2), floor(bestS * 0.16 + rid0 * 3.1)));
  float latN = clamp(bestDist / max(bestW, 0.1), 0.0, 1.0);
  // Surface class from the road geometry only: wide road (the white edge
  // lines live at 7.9 m+ half width), rural road (no sidewalk, 0.6 m dirt
  // shoulder, not the wide highway), otherwise town street.
  float wideK = step(7.9, bestRawW);
  float ruralK = (1.0 - step(0.5, sidewalk)) * (1.0 - wideK) * step(0.4, bestShoulder);
  float wearMix = brushN * 0.6 + bandN * 0.4;
  float chips = clamp((wearMix - 0.34) * 3.6, 0.0, 1.0);
  // Asphalt: sheet base colour, soft value bands and vertical brush streaks,
  // worn tyre tracks, dark tar patch and ink cracks.
  vec3 asphaltCol = mix(uRoadAsphalt, uRoadAsphaltWide, wideK);
  float band = smoothstep(0.36, 0.74, bandN);
  asphaltCol *= 0.80 + band * 0.36;
  asphaltCol *= 0.92 + (brushN - 0.5) * 0.22;
  float track = max(0.0, 1.0 - abs(latN - 0.52) * 8.0);
  asphaltCol = mix(asphaltCol, uRoadTrack, track * (0.36 + 0.16 * chips));
  // Dark tar patch: peak of the broad noise, softened on rural.
  float blob = clamp((bandN - 0.70) * 8.0, 0.0, 1.0) * (1.0 - ruralK * 0.35);
  asphaltCol = mix(asphaltCol, uRoadTar, blob * 0.85);
  // Ink cracks: dark contour lines where the broad noise crosses levels,
  // faded with the pixel footprint so they never shimmer far away.
  float ink = max(0.0, 1.0 - abs(fract(bandN * 3.0 + 0.25) - 0.5) * 55.0)
            * clamp(1.0 - aa * 4.0, 0.0, 1.0);
  asphaltCol = mix(asphaltCol, uRoadInk, ink * 0.80);
  // Shoulder: dusty pale dirt with wash.
  vec3 shoulderCol = uRoadShoulder * (0.90 + bandN * 0.18);
  // Sidewalk: pale grey slabs with ink joints every 1.5 m along the road and
  // a joint down the middle of the walk.
  vec3 sidewalkCol = uRoadSidewalk * (0.92 + bandN * 0.13);
  float jAlong = abs(fract(bestS * 0.6667 + 0.37) - 0.5) * 1.5;
  float jDist = min(jAlong, abs(bestDist - bestW - 0.75));
  float joint = 1.0 - smoothstep(0.022, 0.022 + aa * 1.6, jDist);
  sidewalkCol = mix(sidewalkCol, uRoadJoint, joint * 0.82);
  base = mix(base, shoulderCol, shoulder);
  base = mix(base, sidewalkCol, sidewalk);
  base = mix(base, asphaltCol, asphalt);
  float white = 0.0, yellow = 0.0;
  if (bestNorm < 1.5 && otherCover < 0.5) {
    float style = mod(bestCode, 4.0);
    if (bestW >= 7.9) {
      float inset = min(0.5, max(0.18, bestW * 0.12));
      float edgeDist = abs(bestDist - (bestW - inset));
      float lw = 0.075;
      white = (1.0 - smoothstep(lw - aa * 0.5, lw + aa * 0.5, edgeDist)) * asphalt;
    }
    if (style > 1.5) {
      float yd = abs(bestDist - 0.18);
      float lw = 0.06;
      yellow = (1.0 - smoothstep(lw - aa * 0.5, lw + aa * 0.5, yd)) * asphalt;
    } else if (style > 0.5) {
      float dash = step(mod(bestS, 7.5), 3.2);
      float lw = 0.085;
      yellow = (1.0 - smoothstep(lw - aa * 0.5, lw + aa * 0.5, bestDist)) * dash * asphalt;
    }
  }
  // Chipped line paint: worn patches fade toward the asphalt and break into
  // chips from the same brush and band noise. Rural yellow lines chip
  // sparser; wide-road white edge lines wear a little more.
  float keep = 0.32 + 0.68 * chips;
  float yKeep = keep * mix(1.0, 0.22 + 0.78 * chips, ruralK);
  float wKeep = keep * (1.0 - wideK * 0.18 * wearMix);
  base = mix(base, uRoadWhite, white * wKeep);
  base = mix(base, uRoadYellow, yellow * yKeep);
  // Painted road patina: same wash data, dunks the asphalt and markings into
  // one hand-painted value family without adding draws or samples.
  // Sunken-bed read (no geometry change): the sheet gutter colour in a band
  // just inside the asphalt edge and a dusty dirt lip outside it, then grass
  // tufts overhang the outer edge so grass meets the road instead of stopping
  // at it.
  float edgeIn = smoothstep(bestW - 0.85, bestW - 0.04, bestDist) * asphalt;
  base = mix(base, uRoadGutter, edgeIn * 0.80);
  rswRoadWet = edgeIn;
  float lip = (1.0 - smoothstep(bestW + 0.02, bestW + 0.48, bestDist)) * (1.0 - asphalt) * step(bestNorm, 2.2);
  base = mix(base, uRoadShoulder * 0.94, lip * 0.45);
  float sideEdge = bestW + (sidewalk > 0.5 ? 1.5 : bestShoulder);
  float tuftH = 0.0;
  if (bestNorm < 2.6) {
    tuftH = rswNoise2(vec2(p.x * 2.3, p.y * 2.3) + 7.4) * 0.55
          + rswNoise2(vec2(p.x * 5.7, p.y * 5.7) + 1.1) * 0.45;
  }
  float tuft = smoothstep(0.42, 0.72, tuftH);
  // Lush tufts push the ground front inward over the shoulder/asphalt rim
  // (overhang); bare spots pull it back outside the edge.
  float fringeFront = sideEdge + 0.18 - tuft * 0.50;
  float fringe = smoothstep(fringeFront - 0.12, fringeFront + 0.12, bestDist) * tuft * step(bestNorm, 2.6);
  vec3 tuftCol = mix(grassCol * 0.96, mix(grassCol * 1.06, uGrassGold, 0.35), smoothstep(0.55, 0.92, tuftH));
  base = mix(base, tuftCol, clamp(fringe, 0.0, 1.0) * 0.78);
  base *= 0.92 + washA * 0.14 + washB * 0.08;
  col = base;
  rswRoadMask = clamp(max(max(asphalt, shoulder), sidewalk), 0.0, 1.0);
  // Ambient lift on the road surface only: the street sits in deep shade, so
  // the paint is also added as unlit light (emissive) to read like the sheet.
  rswLift = base * rswRoadMask * 1.05 * (1.0 - 0.62 * uRoadNight);
  // Grass groundcover lift: same ambient lift rule, capped harder at night so
  // the lawn keeps its value bands and stays dim (no glow at Night).
  rswGrassLift = grassCol * ((1.0 - 0.95 * uRoadNight) * 1.03) * (1.0 - rswRoadMask);
}
`;
  // Jesce's road sheet palette: the base colours of every road surface.
  const colors = {
    uRoadAsphalt: new THREE.Color('#6d635b'),
    uRoadAsphaltWide: new THREE.Color('#5d544e'),
    uRoadYellow: new THREE.Color('#d6b254'),
    uRoadWhite: new THREE.Color('#e4dcd0'),
    uRoadShoulder: new THREE.Color('#c8b8a2'),
    uRoadSidewalk: new THREE.Color('#c2bab0'),
    uRoadTrack: new THREE.Color('#524841'),
    uRoadTar: new THREE.Color('#3d332d'),
    uRoadInk: new THREE.Color('#2b211c'),
    uRoadJoint: new THREE.Color('#4a403a'),
    uRoadGutter: new THREE.Color('#4e433c'),
    uGrassSage: new THREE.Color('#8a9a7b'),
    uGrassGold: new THREE.Color('#c9a86a'),
    uGrassPine: new THREE.Color('#4f6653'),
  };
  let hooked = 0;
  for (const mat of mats) {
    if (mat.userData && mat.userData.rswRoadPaint) continue;
    mat.userData = mat.userData || {};
    mat.userData.rswRoadPaint = true;
    mat.onBeforeCompile = (shader) => {
      shader.uniforms.uRoadGrid = { value: net.grid };
      shader.uniforms.uRoadCellTex = { value: net.cellTex };
      shader.uniforms.uRoadListTex = { value: net.listTex };
      shader.uniforms.uRoadDataTex = { value: net.dataTex };
      if (!rswRoadNightU) rswRoadNightU = { value: lighting && lighting.debug ? lighting.debug().night : 0 };
      shader.uniforms.uRoadNight = rswRoadNightU;
      for (const [k, v] of Object.entries(colors)) shader.uniforms[k] = { value: v };
      shader.vertexShader = shader.vertexShader
        .replace('#include <common>', '#include <common>\nvarying vec2 vRoadMapPos;')
        .replace('#include <begin_vertex>', `#include <begin_vertex>
          vec4 rswWp = modelMatrix * vec4(transformed, 1.0);
          vRoadMapPos = vec2(rswWp.x, -rswWp.z);`);
      shader.fragmentShader = shader.fragmentShader
        .replace('#include <common>', `#include <common>\nvarying vec2 vRoadMapPos;\n${roadGlsl}`)
        .replace('#include <map_fragment>', `#include <map_fragment>
          float rswMapLum = 0.5;
          #ifdef USE_MAP
            rswMapLum = dot(sampledDiffuseColor.rgb, vec3(0.299, 0.587, 0.114));
          #endif`)
        .replace('#include <color_fragment>', `#include <color_fragment>
          {
            #ifdef USE_COLOR
              diffuseColor.rgb = vColor * (0.86 + 0.45 * clamp(rswMapLum * 2.2, 0.0, 1.0));
            #endif
            vec3 rswCol = diffuseColor.rgb; rswPaintRoad(rswCol); diffuseColor.rgb = clamp(rswCol, 0.0, 1.0);
          }`)
        .replace('#include <roughnessmap_fragment>', `#include <roughnessmap_fragment>
          roughnessFactor = mix(roughnessFactor, mix(0.88, 0.56, rswRoadWet), rswRoadMask);`)
        .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
          totalEmissiveRadiance += rswLift + rswGrassLift;`);
    };
    mat.customProgramCacheKey = () => 'rsw-road-paint-v6';
    mat.needsUpdate = true;
    hooked++;
  }
  return hooked;
}

// Gameplay extras mesh (skate ledges + grind rails), built by buildTown().
// It is a gameplay addition, never a real object: the HUD switch hides it.
let extrasMesh = null;

// Compare stations: the numbered photo spots from data/photo_spots.json (exported to
// web/photo_spots.js). Compare parks the camera at the station's project metres and
// yaw, at eye height, so a photo taken there overlays the render frame for frame.
// There is no Street View here and nothing is fetched: the list is local.
const compare = { active: false, index: 0, spot: PHOTO_SPOTS[0], saved: null, origin: null };

// Leave the compare camera, restore the pose saved on first entry, and snap
// the chase camera back behind the player. startRun calls this BEFORE
// placePlayer() so a restart from compare respawns instead of restoring.
function leaveCompare() {
  if (!compare.active) return;
  compare.active = false;
  compare.origin = null;
  if (compare.saved) {
    player.x = compare.saved.x;
    player.y = compare.saved.y;
    player.h = compare.saved.h;
    player.v = 0;
    player.z = groundHeight(player.x, player.y);
    compare.saved = null;
    const rig = rigs[player.vehType || player.type];
    if (rig) {
      rig.root.position.set(player.x, player.z, -player.y);
      rig.root.rotation.y = Math.PI / 2 - player.h;
    }
  }
  camera.fov = VEH[player.vehType || player.type].fov;
  camera.updateProjectionMatrix();
  camReady = false;
  const info = document.getElementById('cmp-info');
  if (info) info.style.display = 'none';
}

// Park the camera exactly at the photo station: same place, same yaw, eye height,
// and say which station and which way to face, so the photo lines up. Compare is
// an inspection tool: it pauses the run and leaves the camera free of the overlay.
function compareSpot() {
  if (state.mode === 'loading') return;
  if (buildMode) { toast('Exit build mode for photo spots', 1.7); return; }
  // Save the ride pose on FIRST entry only — advancing stations while already
  // comparing must not overwrite it with a station pose.
  if (!compare.active) {
    compare.saved = { x: player.x, y: player.y, h: player.h };
    // Bug-sweep F2/F3: remember where compare was entered from. resumeGame
    // returns there instead of always entering play.
    compare.origin = state.mode;
  }
  if (state.mode === 'play') {
    state.mode = 'paused';
  } else if (state.mode === 'title') {
    state.mode = 'paused';
  } else if (state.mode === 'over') {
    state.mode = 'paused';
    overScreen.classList.remove('open');
  }
  // The pause button is the touch exit from compare; show it on every entry
  // path (entering from pause left it hidden - playthrough QA audit).
  pauseBtn.hidden = false;
  titleScreen.classList.remove('open');
  pauseScreen.classList.remove('open');
  const spot = PHOTO_SPOTS[compare.index % PHOTO_SPOTS.length];
  compare.index += 1;
  compare.active = true;
  compare.spot = spot;
  player.x = spot.x;
  player.y = spot.y;
  player.h = spot.yaw * Math.PI / 180;
  player.v = 0;
  camLook.yaw = 0;
  camera.fov = 75;
  camera.updateProjectionMatrix();
  const info = document.getElementById('cmp-info');
  if (info) {
    info.textContent = 'Photo spot ' + spot.n + ' \u00b7 ' + spot.name +
      ' \u00b7 yaw ' + spot.yaw + ' \u2014 ' + spot.face + ' \u00b7 ' +
      (state.survival ? 'inspection only'
        : photoLife.visited.includes(spot.n) ? '\u2713 stamped' : 'not stamped \u2014 ride here to stamp');
    info.style.display = 'block';
  }
  toast('Photo spot ' + spot.n + ': ' + spot.face + '. Tap II to leave.', 3.0);
}

// Downtown: the wide-road point with the most buildings FRONTING it — footprint
// edge within 18 m of the centreline (half the 11 m primary carriageway + pavement
// + a zero-setback facade; houses set back in their lots fall outside it). The old
// 55 m radius counted every house in dense residential streets and seeded the
// spawn ~490 m south of Town Hall; at frontage distance the Wheeler Street
// storefront block by Town Hall wins. Seeds the spawn and the shop fronts.
function findDowntown(index, data) {
  let best = null;
  let bestCount = 0;
  for (const r of data.roads) {
    const width = roadWidth(r);
    if (width < 9 || r.pts.length < 3) continue;
    for (let i = 1; i < r.pts.length - 1; i++) {
      const p = r.pts[i];
      let count = 0;
      // Candidate radius 80 m (building-centre cells), frontage filter 18 m.
      index.forNear(p[0], p[1], 80, bb => { if (bboxDist(bb, p[0], p[1]) < 18) count++; });
      if (count > bestCount) {
        bestCount = count;
        best = { road: r, i };
      }
    }
  }
  if (!best) return null;
  const a = best.road.pts[best.i - 1];
  const b = best.road.pts[best.i + 1];
  const p = best.road.pts[best.i];
  return { x: p[0], y: p[1], h: Math.atan2(b[0] - a[0], b[1] - a[1]), count: bestCount };
}

// Local prop frame: (along the wall, out from it) to map metres.
function at(x, y, ang, lx, ly) {
  const c = Math.cos(ang), s = Math.sin(ang);
  return [x + lx * c - ly * s, y + lx * s + ly * c];
}

function lbox(paint, colour, x, y, ang, lx, ly, z0, sx, sy, sz) {
  const hx = sx / 2, hy = sy / 2, z1 = z0 + sz;
  const c = [at(x, y, ang, lx - hx, ly - hy), at(x, y, ang, lx + hx, ly - hy),
             at(x, y, ang, lx + hx, ly + hy), at(x, y, ang, lx - hx, ly + hy)];
  const top = c.map(([px, py]) => P(px, py, z1));
  const bot = c.map(([px, py]) => P(px, py, z0));
  paint.quad(bot[0], bot[1], bot[2], bot[3], colour);
  paint.quad(top[0], top[1], top[2], top[3], colour);
  for (let k = 0; k < 4; k++) {
    const j = (k + 1) % 4;
    paint.quad(bot[k], bot[j], top[j], top[k], colour);
  }
}

// Round tube between two map points at heights z0/z1: poles, rails, bare branches.
function benchProp(paint, x, y, ang) {
  for (const lx of [-0.7, 0.7]) lbox(paint, COL.dark, x, y, ang, lx, 0, 0, 0.08, 0.45, 0.41);
  lbox(paint, COL.wood, x, y, ang, 0, 0, 0.41, 1.8, 0.5, 0.04);
  lbox(paint, COL.wood, x, y, ang, 0, 0.23, 0.45, 1.8, 0.05, 0.36);
}

// Skate kit: a ledge with metal coping, and a grind handrail on two posts.
function ledgeProp(paint, x, y, ang, len) {
  lbox(paint, COL.concrete, x, y, ang, 0, 0, 0, len, 0.8, 0.43);
  lbox(paint, COL.steel, x, y, ang, 0, 0, 0.43, len + 0.04, 0.84, 0.03);
}

function handrailProp(paint, x, y, ang, len) {
  for (const lx of [-len / 2 + 0.3, len / 2 - 0.3]) {
    lbox(paint, COL.steel, x, y, ang, lx, 0, 0, 0.07, 0.07, 0.72);
  }
  lbox(paint, COL.steel, x, y, ang, 0, 0, 0.72, len, 0.06, 0.06);
}

// A quad on a wall: centred on the wall point, facing outward along its normal. UVs are
// passed in, so a tiled wall or a single window tile both work.
function facadeQuad(paint, colour, wx, wy, ux, uy, nx, ny, off, half, z0, z1, u0, u1, v0, v1) {
  const x0 = wx + nx * off - ux * half, y0 = wy + ny * off - uy * half;
  const x1 = wx + nx * off + ux * half, y1 = wy + ny * off + uy * half;
  paint.quad(P(x0, y0, z0), P(x1, y1, z0), P(x1, y1, z1), P(x0, y0, z1), colour,
             [u0 || 0, v0 || 0], [u1 || 0, v0 || 0], [u1 || 0, v1 || 0], [u0 || 0, v1 || 0]);
}

// Storefront awning: sloped cloth out from the wall with a short front lip.
function awning(paint, colour, wx, wy, ux, uy, nx, ny, half, z0) {
  const i0 = [wx - ux * half, wy - uy * half];
  const i1 = [wx + ux * half, wy + uy * half];
  const o0 = [i0[0] + nx * 1.05, i0[1] + ny * 1.05];
  const o1 = [i1[0] + nx * 1.05, i1[1] + ny * 1.05];
  paint.quad(P(i0[0], i0[1], z0), P(i1[0], i1[1], z0),
             P(o1[0], o1[1], z0 - 0.34), P(o0[0], o0[1], z0 - 0.34), colour);
  paint.quad(P(o0[0], o0[1], z0 - 0.46), P(o1[0], o1[1], z0 - 0.46),
             P(o1[0], o1[1], z0 - 0.34), P(o0[0], o0[1], z0 - 0.34), colour);
}

// A band on the outside of one wall edge: plinth, cornice, parapet.
function edgeBand(paint, colour, a, c, nx, ny, off, z0, z1) {
  const len = Math.hypot(c[0] - a[0], c[1] - a[1]);
  if (len < 1e-3) return;
  const ux = (c[0] - a[0]) / len, uy = (c[1] - a[1]) / len;
  facadeQuad(paint, colour, (a[0] + c[0]) / 2, (a[1] + c[1]) / 2, ux, uy, nx, ny,
             off, len / 2, z0, z1);
}

// --- the trim atlases: assets/textures/trim_*.png, the same tiles the Blender build
// paints walls, roofs and ground with (src/rogersville_world/trim_atlas.py).

const ATLAS_FILES = {
  trim_arch: 'assets/textures/trim_arch.png',
  trim_roads: 'assets/textures/trim_roads.png',
};

// Tile pixel boxes (x0, y0, x1, y1), y measured from the top.
const TILE_BOXES = {
  trim_arch: {
    brick_red: [0, 0, 256, 102], brick_tan: [256, 0, 512, 102],
    siding_white: [0, 102, 256, 204], siding_gray: [256, 102, 512, 204],
    window_storefront: [0, 204, 256, 306], window_residential: [256, 204, 512, 306],
    roof_shingle: [0, 306, 256, 408], roof_metal: [256, 306, 512, 408],
    concrete_wall: [0, 408, 256, 512], wood_deck: [256, 408, 512, 512],
  },
  trim_roads: {
    asphalt_plain: [0, 0, 512, 64], asphalt_dashed_yellow: [0, 64, 512, 128],
    asphalt_double_yellow: [0, 128, 512, 192], asphalt_white_edge: [0, 192, 512, 256],
    crosswalk: [0, 256, 512, 320], parking_stall: [0, 320, 512, 384],
    sidewalk_concrete: [0, 384, 512, 448], curb_concrete: [0, 448, 512, 512],
  },
};

// Metres of wall/roof/ground that one tile covers, so the courses and laps read real.
const TILE_METRES = {
  brick_red: [4.0, 3.2], brick_tan: [4.0, 3.2],
  siding_white: [3.0, 3.0], siding_gray: [3.0, 3.0],
  concrete_wall: [3.0, 3.0], wood_deck: [3.0, 2.4],
  roof_shingle: [3.0, 3.0], roof_metal: [3.0, 3.0],
  asphalt_plain: [6.0, 6.0], sidewalk_concrete: [3.0, 3.0],
};

const atlasImages = new Map();
const tileTextures = new Map();

function atlasImage(atlas) {
  let img = atlasImages.get(atlas);
  if (!img) {
    img = new Image();
    img.src = ATLAS_FILES[atlas];
    atlasImages.set(atlas, img);
  }
  return img;
}

// One texture per tile: the atlas sub-rect drawn into its own small canvas, so it can
// repeat freely without bleeding into the neighbouring tiles.
function tileTexture(atlas, tile) {
  const key = atlas + '/' + tile;
  let tex = tileTextures.get(key);
  if (tex) return tex;
  const box = TILE_BOXES[atlas][tile];
  const w = box[2] - box[0];
  const h = box[3] - box[1];
  const canvas = document.createElement('canvas');
  canvas.width = w;
  canvas.height = h;
  tex = new THREE.CanvasTexture(canvas);
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.RepeatWrapping;
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.generateMipmaps = true;
  tex.minFilter = THREE.LinearMipmapLinearFilter;
  tex.anisotropy = 2;
  // A flat base colour, so a missing atlas shows plain walls rather than black ones.
  const base = canvas.getContext('2d');
  base.fillStyle = '#c8c2b6';
  base.fillRect(0, 0, w, h);
  const metres = TILE_METRES[tile];
  if (metres) tex.repeat.set(1 / metres[0], 1 / metres[1]);
  const draw = img => {
    if (!img.complete || !img.naturalWidth) return;
    const g = canvas.getContext('2d');
    g.drawImage(img, box[0], box[1], w, h, 0, 0, w, h);
    tex.needsUpdate = true;
  };
  const img = atlasImage(atlas);
  if (img.complete && img.naturalWidth) draw(img);
  else img.addEventListener('load', () => draw(img));
  tileTextures.set(key, tex);
  return tex;
}

// One merged mesh per tile, each with its own tiled texture.
class TileSet {
  constructor(atlas) { this.atlas = atlas; this.paints = new Map(); }
  paint(tile) {
    let paint = this.paints.get(tile);
    if (!paint) {
      paint = new Paint();
      this.paints.set(tile, paint);
    }
    return paint;
  }
  build() {
    for (const [tile, paint] of this.paints) {
      if (!paint.pos.length) continue;
      const mat = new THREE.MeshStandardMaterial({
        map: tileTexture(this.atlas, tile),
        vertexColors: true,
        roughness: tile.indexOf('roof') === 0 ? 0.85 : 0.92,
        metalness: 0,
        side: THREE.DoubleSide,
      });
      scene.add(paint.mesh(mat));
    }
  }
}

// Flat roof, UVs in map metres so the tile repeats across it.
function roofFan(paint, pts, height, colour) {
  let mx = 0, my = 0;
  for (const [x, y] of pts) { mx += x; my += y; }
  mx /= pts.length;
  my /= pts.length;
  for (let k = 0; k < pts.length; k++) {
    const a = pts[k], c = pts[(k + 1) % pts.length];
    paint.tri(P(mx, my, height), P(a[0], a[1], height), P(c[0], c[1], height), colour,
              [mx, my], [a[0], a[1]], [c[0], c[1]]);
  }
}

// Gabled roof over the footprint's own longest edge: ranch, farmhouse, cabin, barn.
function gableRoof(paint, gablePaint, pts, eaveH, roofCol, gableCol) {
  let best = 0, dir = [1, 0];
  for (let i = 0; i < pts.length; i++) {
    const a = pts[i], c = pts[(i + 1) % pts.length];
    const l = Math.hypot(c[0] - a[0], c[1] - a[1]);
    if (l > best) { best = l; dir = [(c[0] - a[0]) / l, (c[1] - a[1]) / l]; }
  }
  const nx = -dir[1], ny = dir[0];
  let cx = 0, cy = 0;
  for (const [x, y] of pts) { cx += x; cy += y; }
  cx /= pts.length;
  cy /= pts.length;
  let a0 = Infinity, a1 = -Infinity, b0 = Infinity, b1 = -Infinity;
  for (const [x, y] of pts) {
    const u = (x - cx) * dir[0] + (y - cy) * dir[1];
    const v = (x - cx) * nx + (y - cy) * ny;
    if (u < a0) a0 = u;
    if (u > a1) a1 = u;
    if (v < b0) b0 = v;
    if (v > b1) b1 = v;
  }
  const uMid = (a0 + a1) / 2, vMid = (b0 + b1) / 2;
  const L = (a1 - a0) / 2 + 0.3, W = (b1 - b0) / 2 + 0.3;
  const ridge = Math.min(2.6, W * 0.62);
  const rc = [cx + dir[0] * uMid + nx * vMid, cy + dir[1] * uMid + ny * vMid];
  const at = (u, v) => [rc[0] + dir[0] * u + nx * v, rc[1] + dir[1] * u + ny * v];
  const e0 = at(-L, -W), e1 = at(L, -W), e2 = at(L, W), e3 = at(-L, W);
  const r0 = at(-L, 0), r1 = at(L, 0);
  const hi = eaveH + ridge;
  paint.quad(P(e0[0], e0[1], eaveH), P(e1[0], e1[1], eaveH), P(r1[0], r1[1], hi),
             P(r0[0], r0[1], hi), roofCol, e0, e1, r1, r0);
  paint.quad(P(e3[0], e3[1], eaveH), P(e2[0], e2[1], eaveH), P(r1[0], r1[1], hi),
             P(r0[0], r0[1], hi), roofCol, e3, e2, r1, r0);
  gablePaint.tri(P(e1[0], e1[1], eaveH), P(e2[0], e2[1], eaveH), P(r1[0], r1[1], hi),
                 gableCol, [0, 0], [3, 0], [1.5, 2]);
  gablePaint.tri(P(e0[0], e0[1], eaveH), P(e3[0], e3[1], eaveH), P(r0[0], r0[1], hi),
                 gableCol, [0, 0], [3, 0], [1.5, 2]);
}

// Hipped roof: four slopes, the ridge pulled in from both ends (Town Hall, the halls).
function hipRoof(paint, pts, eaveH, roofCol) {
  let best = 0, dir = [1, 0];
  for (let i = 0; i < pts.length; i++) {
    const a = pts[i], c = pts[(i + 1) % pts.length];
    const l = Math.hypot(c[0] - a[0], c[1] - a[1]);
    if (l > best) { best = l; dir = [(c[0] - a[0]) / l, (c[1] - a[1]) / l]; }
  }
  const nx = -dir[1], ny = dir[0];
  let cx = 0, cy = 0;
  for (const [x, y] of pts) { cx += x; cy += y; }
  cx /= pts.length;
  cy /= pts.length;
  let a0 = Infinity, a1 = -Infinity, b0 = Infinity, b1 = -Infinity;
  for (const [x, y] of pts) {
    const u = (x - cx) * dir[0] + (y - cy) * dir[1];
    const v = (x - cx) * nx + (y - cy) * ny;
    if (u < a0) a0 = u;
    if (u > a1) a1 = u;
    if (v < b0) b0 = v;
    if (v > b1) b1 = v;
  }
  const uMid = (a0 + a1) / 2, vMid = (b0 + b1) / 2;
  const L = (a1 - a0) / 2 + 0.4, W = (b1 - b0) / 2 + 0.4;
  const ridge = Math.min(2.8, W * 0.7);
  const rc = [cx + dir[0] * uMid + nx * vMid, cy + dir[1] * uMid + ny * vMid];
  const at = (u, v) => [rc[0] + dir[0] * u + nx * v, rc[1] + dir[1] * u + ny * v];
  const e0 = at(-L, -W), e1 = at(L, -W), e2 = at(L, W), e3 = at(-L, W);
  const r0 = at(-L + W, 0), r1 = at(L - W, 0);
  const hi = eaveH + ridge;
  paint.quad(P(e0[0], e0[1], eaveH), P(e1[0], e1[1], eaveH), P(r1[0], r1[1], hi),
             P(r0[0], r0[1], hi), roofCol, e0, e1, r1, r0);
  paint.quad(P(e3[0], e3[1], eaveH), P(e2[0], e2[1], eaveH), P(r1[0], r1[1], hi),
             P(r0[0], r0[1], hi), roofCol, e3, e2, r1, r0);
  paint.tri(P(e0[0], e0[1], eaveH), P(e3[0], e3[1], eaveH), P(r0[0], r0[1], hi),
            roofCol, e0, e3, r0);
  paint.tri(P(e1[0], e1[1], eaveH), P(e2[0], e2[1], eaveH), P(r1[0], r1[1], hi),
            roofCol, e1, e2, r1);
}

const signLoader = new THREE.TextureLoader();
const signCache = new Map();
const signTextCache = new Map();

function signTexture(name) {
  let tex = signCache.get(name);
  if (!tex) {
    tex = signLoader.load('assets/textures/signs/' + name);
    tex.colorSpace = THREE.SRGBColorSpace;
    signCache.set(name, tex);
  }
  return tex;
}

// Business boards are DRAWN from the data, never loaded from a brand image: a
// canvas in a colour pair for the business kind, with the original game name.
// Same colour layout per kind, so a row of shops reads as a row of shops.
const SIGN_STYLES = {
  fuel: ['#16305c', '#f2f2ee'], convenience: ['#f2f2ee', '#16305c'],
  grocery: ['#ece5d8', '#145654'], discount: ['#3a1e34', '#f6c460'],
  fast_food: ['#b4581f', '#faf2e4'], restaurant: ['#5b2320', '#f7e9d8'],
  bank: ['#22344e', '#f6f6f2'], church: ['#eee7d8', '#1e1e22'],
  school: ['#1e1e22', '#f5f5f5'], park: ['#1d3b28', '#eef2e6'],
  civic: ['#3d3a34', '#f4f1e6'], car_parts: ['#182a4e', '#fafaf6'],
  default: ['#23252a', '#f2f2ee'],
};

function signTextTexture(text, kind) {
  const key = kind + '|' + text;
  let tex = signTextCache.get(key);
  if (tex) return tex;
  const style = SIGN_STYLES[kind] || SIGN_STYLES.default;
  const c = document.createElement('canvas');
  c.width = 512;
  c.height = 96;
  const g = c.getContext('2d');
  g.fillStyle = style[0];
  g.fillRect(0, 0, 512, 96);
  g.strokeStyle = style[1];
  g.lineWidth = 5;
  g.strokeRect(3, 3, 506, 90);
  g.fillStyle = style[1];
  g.textAlign = 'center';
  g.textBaseline = 'middle';
  g.font = 'bold 46px -apple-system, system-ui, sans-serif';
  g.fillText(text, 256, 51, 462);
  tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.generateMipmaps = true;
  tex.minFilter = THREE.LinearMipmapLinearFilter;
  tex.anisotropy = 2;
  signTextCache.set(key, tex);
  return tex;
}

// Sign boards: fascia signs over storefronts and street-name blades on their poles.
// One material per texture, shared by every board that uses it. A board is either
// a drawn business name (spot.text) or a committed PNG (spot.tex).
function addSigns(spots) {
  const group = new THREE.Group();
  const mats = new Map();
  for (const spot of spots) {
    const key = spot.text ? 'text|' + (spot.kind || '') + '|' + spot.text : 'file|' + spot.tex;
    let mat = mats.get(key);
    if (!mat) {
      const map = spot.text ? signTextTexture(spot.text, spot.kind) : signTexture(spot.tex);
      mat = new THREE.MeshStandardMaterial({
        map, roughness: 0.76, metalness: 0.04, side: THREE.DoubleSide,
      });
      mats.set(key, mat);
    }
    const mesh = new THREE.Mesh(new THREE.PlaneGeometry(spot.w, spot.h), mat);
    mesh.position.set(...P(spot.x, spot.y, spot.z));
    mesh.userData.rswSeat = { x: spot.x, y: spot.y, groundAtBuild: groundHeight(spot.x, spot.y) };
    mesh.rotation.y = Math.PI / 2 + spot.ang;
    group.add(mesh);
  }
  groundAuthority.register((height) => {
    for (const mesh of group.children) {
      const seat = mesh.userData && mesh.userData.rswSeat;
      if (!seat) continue;
      const now = height(seat.x, seat.y);
      mesh.position.y += now - seat.groundAtBuild;
      seat.groundAtBuild = now;
    }
  });
  scene.add(group);
}

function dataBounds(data) {
  let minx = Infinity, maxx = -Infinity, miny = Infinity, maxy = -Infinity;
  const hit = pts => {
    for (const [x, y] of pts) {
      if (x < minx) minx = x;
      if (x > maxx) maxx = x;
      if (y < miny) miny = y;
      if (y > maxy) maxy = y;
    }
  };
  for (const r of data.roads) hit(r.pts);
  for (const w of normalizeWaterRecords(data.water)) hit(w.pts);
  for (const b of data.buildings) hit(Array.isArray(b) ? b : b.pts);
  if (!isFinite(minx)) {
    const f = data.focus_rect || [-700, 3900, -3500, 1900];
    return { minx: f[0], maxx: f[1], miny: f[2], maxy: f[3] };
  }
  return { minx, maxx, miny, maxy };
}

// Lee Street base-house lot (16x16 m, centre 2196,-2446). Roadside tree
// planting keeps this one lot clear; no other trees or props move.
function inLeeStreetLot(x, y, pad = 0) {
  return x >= 2188 - pad && x <= 2204 + pad && y >= -2454 - pad && y <= -2438 + pad;
}
let waterConfig = null; // data/game/water.json, fetched beside the town
// Phone water is one town-wide mesh (~50k tris). Split it into 160 m cells
// so the camera only submits the creek in front of the player.
function splitWaterBuffer(buf, cellM) {
  const buckets = new Map();
  const pos = buf.positions, col = buf.colors;
  const triCount = Math.floor((pos.length / 9));
  for (let t = 0; t < triCount; t++) {
    const i = t * 9;
    const cx = (pos[i] + pos[i + 3] + pos[i + 6]) / 3;
    const cz = (pos[i + 2] + pos[i + 5] + pos[i + 8]) / 3;
    const key = Math.floor(cx / cellM) + ',' + Math.floor(-cz / cellM);
    let b = buckets.get(key);
    if (!b) { b = { positions: [], colors: [], triangles: 0 }; buckets.set(key, b); }
    for (let k = 0; k < 9; k++) b.positions.push(pos[i + k]);
    const ci = t * 9;
    for (let k = 0; k < 9; k++) b.colors.push(col[ci + k]);
    b.triangles++;
  }
  return [...buckets.values()];
}
let waterGroup = null;
let waterRecords = [];
function buildWaterLayer(records) {
  waterRecords = normalizeWaterRecords(records);
  if (!waterGroup) {
    waterGroup = new THREE.Group();
    waterGroup.name = 'water-geometry';
    scene.add(waterGroup);
  }
  const built = buildWaterGeometry(waterRecords, waterConfig,
    (x, y) => groundHeight(x, y));
  for (const child of [...waterGroup.children]) {
    waterGroup.remove(child);
    if (child.geometry) child.geometry.dispose();
  }
  const bankMat = new THREE.MeshStandardMaterial({
    vertexColors: true, roughness: 0.96, metalness: 0.0, side: THREE.DoubleSide,
  });
  for (const [buf, mat, name] of [
    [built.bank, bankMat, 'water-banks'],
    [built.water, waterMat, 'water-surface'],
  ]) {
    if (!buf.triangles) continue;
    const chunks = PHONE_BOOT ? splitWaterBuffer(buf, 480) : [buf];
    for (const chunk of chunks) {
      if (!chunk.triangles) continue;
      const geo = new THREE.BufferGeometry();
      geo.setAttribute('position', new THREE.Float32BufferAttribute(chunk.positions, 3));
      geo.setAttribute('color', new THREE.Float32BufferAttribute(chunk.colors, 3));
      geo.computeVertexNormals();
      geo.computeBoundingSphere();
      const mesh = new THREE.Mesh(geo, mat);
      mesh.name = name;
      mesh.receiveShadow = true;
      mesh.frustumCulled = true;
      waterGroup.add(mesh);
    }
  }
  window.__rsw.water = {
    group: waterGroup,
    records: built.stats,
    waterTriangles: built.water.triangles,
    bankTriangles: built.bank.triangles,
    configLoaded: !!waterConfig,
  };
  return waterGroup;
}
// Reseat on every ground upgrade, same cascade as player/loot/base.
groundAuthority.register(() => {
  if (waterGroup && waterRecords.length) buildWaterLayer(waterRecords);
});

function buildWorld(data, rects) {
  grindSpots.length = 0;
  const b = dataBounds(data);
  town.bounds = b;
  const pad = 260;
  const w = b.maxx - b.minx + pad * 2;
  const d = b.maxy - b.miny + pad * 2;
  const cx = (b.minx + b.maxx) / 2;
  const cy = (b.miny + b.maxy) / 2;

  // Buildings arrive with their OSM levels, kind and name; an older export carried bare
  // footprints, so both shapes are accepted.
  const buildings = data.buildings.map(rec => (Array.isArray(rec)
    ? { id: '', pts: rec, levels: 0, kind: 'yes', name: '' }
    : { id: rec.id || '', pts: rec.pts, levels: rec.levels || 0, kind: rec.kind || 'yes', name: rec.name || '' }));

  const grass = grassTexture();
  grass.repeat.set(w / 9, d / 9);
  if (data.elevation) {
    const grid = data.elevation;
    demHeight = (x, y) => sampleElevation(grid, x, y);
    groundAuthority.setDem(demHeight);
    if (!terrainHeightSampler && !groundGrid) groundHeight = demHeight;
  }
  // The terrain mesh: the DEM sampled across the same extent the world grades, about
  // a 24 m grid, so the hills, creek valleys and lake beds are the real ones.
  const segX = Math.min(220, Math.max(60, Math.round(w / 24)));
  const segY = Math.min(220, Math.max(60, Math.round(d / 24)));
  const groundGeo = new THREE.PlaneGeometry(w, d, segX, segY);
  groundGeo.rotateX(-Math.PI / 2);
  // Node heights kept: road ribbons drape on max(DEM, these drawn
  // triangles) or the coarse terrain (cells ~59x82 m) buries them —
  // spawn stood on dirt over the centreline (played 2026-12-19).
  const terrainHeights = [];
  for (let j = 0; j <= segY; j++) {
    const row = [];
    for (let i = 0; i <= segX; i++) {
      row.push(groundHeight(cx - w / 2 + (i * w) / segX, cy + d / 2 - (j * d) / segY));
    }
    terrainHeights.push(row);
  }
  const terrainGrid = { cx, cy, w, d, segX, segY, heights: terrainHeights };
  proceduralTerrainHeight = (x, y) => terrainTriangleHeight(terrainGrid, x, y);
  roadSurface = createRoadSurfaceSampler(
    data.roads.map(r => ({ pts: r.pts, width: roadWidth(r), surface: roadStyleFor(r.highway, roadWidth(r)).surface })),
    proceduralTerrainHeight);
  if (!terrainHeightSampler) groundHeight = surfaceGroundHeight;
  const groundPos = groundGeo.attributes.position;
  for (let j = 0; j <= segY; j++) {
    for (let i = 0; i <= segX; i++) {
      groundPos.setY(j * (segX + 1) + i, terrainHeights[j][i]);
    }
  }
  groundGeo.computeVertexNormals();
  const groundMat = new THREE.MeshStandardMaterial({
    map: grass, color: 0xffffff, roughness: 0.95,
  });
  try { applySurface(groundMat, 'grass', { repeat: 1, bumpScale: 0.04 }); groundMat.map = grass; } catch (e) {}
  groundTiles = [];
  if (PHONE_BOOT) {
    // Keep the 24 m height grid for roads/feet, but draw it as 192 m tiles
    // and hide tiles past the fog so the phone does not submit the whole
    // town's ground every frame.
    const tileSeg = 8;
    const uv = groundGeo.attributes.uv;
    const nrm = groundGeo.attributes.normal;
    const pos = groundGeo.attributes.position;
    for (let j0 = 0; j0 < segY; j0 += tileSeg) {
      for (let i0 = 0; i0 < segX; i0 += tileSeg) {
        const sx = Math.min(tileSeg, segX - i0);
        const sy = Math.min(tileSeg, segY - j0);
        const geo = new THREE.BufferGeometry();
        const cols = sx + 1, rows = sy + 1;
        const pArr = new Float32Array(cols * rows * 3);
        const nArr = new Float32Array(cols * rows * 3);
        const uArr = new Float32Array(cols * rows * 2);
        for (let j = 0; j < rows; j++) {
          for (let i = 0; i < cols; i++) {
            const src = (j0 + j) * (segX + 1) + (i0 + i);
            const dst = j * cols + i;
            pArr[dst * 3] = pos.getX(src);
            pArr[dst * 3 + 1] = pos.getY(src);
            pArr[dst * 3 + 2] = pos.getZ(src);
            nArr[dst * 3] = nrm.getX(src);
            nArr[dst * 3 + 1] = nrm.getY(src);
            nArr[dst * 3 + 2] = nrm.getZ(src);
            uArr[dst * 2] = uv.getX(src);
            uArr[dst * 2 + 1] = uv.getY(src);
          }
        }
        const idx = [];
        for (let j = 0; j < sy; j++) {
          for (let i = 0; i < sx; i++) {
            const a = j * cols + i, b = a + 1, c = a + cols, d = c + 1;
            idx.push(a, c, b, b, c, d);
          }
        }
        geo.setAttribute('position', new THREE.BufferAttribute(pArr, 3));
        geo.setAttribute('normal', new THREE.BufferAttribute(nArr, 3));
        geo.setAttribute('uv', new THREE.BufferAttribute(uArr, 2));
        geo.setIndex(idx);
        geo.computeBoundingSphere();
        const tile = new THREE.Mesh(geo, groundMat);
        const tcx = cx - w / 2 + ((i0 + sx / 2) * w) / segX;
        const tcy = cy + d / 2 - ((j0 + sy / 2) * d) / segY;
        tile.position.set(cx, 0, -cy);
        tile.userData.cx = tcx;
        tile.userData.cy = tcy;
        tile.name = 'procedural-ground';
        tile.receiveShadow = true;
        tile.matrixAutoUpdate = false;
        tile.updateMatrix();
        scene.add(tile);
        groundTiles.push(tile);
      }
    }
    groundGeo.dispose();
    updateGroundTiles();
  } else {
    const ground = new THREE.Mesh(groundGeo, groundMat);
    ground.position.set(cx, 0, -cy);
    ground.receiveShadow = true;
    scene.add(ground);
  }

  // Building collision in map metres.
  town.roads = data.roads;
  town.water = data.water;
  town.buildings = buildings.map(rec => rec.pts);
  town.buildingBB = town.buildings.map(pts => {
    let minx = Infinity, maxx = -Infinity, miny = Infinity, maxy = -Infinity;
    for (const [x, y] of pts) {
      if (x < minx) minx = x;
      if (x > maxx) maxx = x;
      if (y < miny) miny = y;
      if (y > maxy) maxy = y;
    }
    return [minx, maxx, miny, maxy];
  });

  // Placement indexes: building footprints (guards) and road samples (frontages).
  // The grid holds the MERGED footprint set mergeBlenderCollision will install
  // (kept OSM + blender rects; filter mirrors that function): findDowntown
  // judges the storefront block by the footprints that actually line Wheeler
  // Street — on OSM footprints alone the Town Hall block has only 2 buildings
  // within 18 m and a residential street 490 m south wins the spawn.
  const bGrid = new Grid(28);
  let gridBBs = town.buildingBB;
  if (rects) {
    const bbOf = pts => {
      let minx = Infinity, maxx = -Infinity, miny = Infinity, maxy = -Infinity;
      for (const [x, y] of pts) {
        if (x < minx) minx = x;
        if (x > maxx) maxx = x;
        if (y < miny) miny = y;
        if (y > maxy) maxy = y;
      }
      return [minx, maxx, miny, maxy];
    };
    const rectBBs = rects.map(bbOf);
    const inTerrain = bb => bb[1] > -712 && bb[0] < 6100 && bb[3] > -3512 && bb[2] < 4500;
    gridBBs = town.buildingBB.filter(bb => !inTerrain(bb) || rectBBs.some(b =>
      b[0] <= bb[1] + 3 && b[1] >= bb[0] - 3 && b[2] <= bb[3] + 3 && b[3] >= bb[2] - 3));
    gridBBs = gridBBs.concat(rectBBs);
  }
  for (const bb of gridBBs) bGrid.add((bb[0] + bb[1]) / 2, (bb[2] + bb[3]) / 2, bb);
  buildingClearGrid = bGrid;
  const fcMeta = { rectsLoaded: !!rects, rectsN: rects ? rects.length : 0, rectsSource: window.__rswRectsSource || 'unknown', osmN: town.buildingBB.length, bGridN: gridBBs.length, cell: 28, seedBeforeFrontage: null, seedAfterFrontage: null };
  const fcByName = {};
  const rGrid = new Grid(28);
  for (const r of data.roads) {
    const width = roadWidth(r);
    for (let i = 0; i < r.pts.length; i += 2) {
      rGrid.add(r.pts[i][0], r.pts[i][1], [r.pts[i][0], r.pts[i][1], width]);
    }
  }

  // Downtown: the storefront block, which seeds both the spawn and the shop fronts.
  const anchor = findDowntown(bGrid, data);
  town.spawn = anchor;
  const dc = anchor || { x: 0, y: 0 };
  const DOWNTOWN_R = 420;
  const downtownAt = (x, y) => Math.hypot(x - dc.x, y - dc.y) < DOWNTOWN_R;
  if (roadPaintSource && Array.isArray(roadPaintSource.roads)) {
    roadPaintSpecs = roadPaintSource.roads.map(r => ({
      pts: r[4], width: r[0], style: r[1],
      sidewalk: r[2] > 0, shoulderWidth: r[3],
    }));
  } else {
    roadPaintSpecs = data.roads.map(r => {
      const width = roadWidth(r);
      const mid = r.pts[(r.pts.length / 2) | 0];
      return {
        pts: r.pts, width,
        style: width >= 11 ? 2 : (width >= 8.5 ? 1 : 0),
        sidewalk: !!(width >= 9 && mid && downtownAt(mid[0], mid[1])),
        shoulderWidth: width >= 9 ? 0.8 : 0.55,
      };
    });
  }
  roadPaintNetwork = null;

  // Water: actual creek/river channel geometry from the mapped centrelines
  // and shorelines (web/water_geometry.js, editable data/game/water.json).
  // The group is named and excluded from the townMeshes hide set below: the
  // Blender map only carries water polygons, so hiding this layer with the
  // procedural town would delete every creek again. It rebuilds whenever
  // the ground authority upgrades (DEM -> baked grid -> terrain mesh) so
  // banks stay seated on the visible ground.
  buildWaterLayer(data.water);

  // Roads: FINISHED procedural asphalt, built inside the ready gate
  // (buildWorld completes before tap-to-start; Tension 2026-12-19: the
  // road must already be loaded when entering, that is the load
  // screen's job). Dark asphalt on a gravel shoulder with skirt, white
  // edge lines, yellow centre dashes — draped on max(DEM, drawn
  // terrain) so coarse terrain triangles never bury it, chunked into
  // 800 m cells so phones frustum-cull the rest of town. No textures,
  // no preloads: vertex colour only.
  const roadChunks = new Map();
  const sidewalkChunks = new Map();
  const roadPaintFor = (x, y) => {
    const key = Math.floor(x / 800) + ',' + Math.floor(y / 800);
    let paint = roadChunks.get(key);
    if (!paint) { paint = new Paint(); roadChunks.set(key, paint); }
    return paint;
  };
  const sidewalkPaintFor = (x, y) => {
    const key = Math.floor(x / 800) + ',' + Math.floor(y / 800);
    let paint = sidewalkChunks.get(key);
    if (!paint) { paint = new Paint(); sidewalkChunks.set(key, paint); }
    return paint;
  };
  // Warm weathered Alabama Ink-and-Watercolor road & sidewalk palette
  const asphaltCol = new THREE.Color('#53504c');
  const asphaltWideCol = new THREE.Color('#4a4743');
  const gravelCol = new THREE.Color('#b6a587');
  const dirtCol = new THREE.Color('#8e7c5f');
  const edgeCol = new THREE.Color('#f2ebdc');
  const dashYellow = new THREE.Color('#e6b338');
  const sidewalkCol = new THREE.Color('#e2dacb');
  const curbCol = new THREE.Color('#c8bfb0');
  const curbInkCol = new THREE.Color('#28221e');
  const drawCrosswalk = (pts, idxA, idxB, width) => {
    const a = pts[idxA], b = pts[idxB];
    if (!a || !b) return;
    const dx = b[0] - a[0], dy = b[1] - a[1];
    const len = Math.hypot(dx, dy);
    if (len < 3.5) return;
    const ux = dx / len, uy = dy / len;
    const nx = -uy, ny = ux;
    const cx = a[0] + ux * 2.2, cy = a[1] + uy * 2.2;
    const target = roadPaintFor(cx, cy);
    const span = Math.max(3.6, width - 1.2);
    const stripes = Math.max(4, Math.min(8, Math.floor(span / 0.85)));
    const halfLen = 0.85;
    const halfW = 0.21;
    for (let s = 0; s < stripes; s++) {
      const off = -span / 2 + (s + 0.5) * (span / stripes);
      const sx = cx + nx * off, sy = cy + ny * off;
      const p0 = [sx - ux * halfLen - nx * halfW, sy - uy * halfLen - ny * halfW];
      const p1 = [sx - ux * halfLen + nx * halfW, sy - uy * halfLen + ny * halfW];
      const p2 = [sx + ux * halfLen + nx * halfW, sy + uy * halfLen + ny * halfW];
      const p3 = [sx + ux * halfLen - nx * halfW, sy + uy * halfLen - ny * halfW];
      target.quad(
        P(p0[0], p0[1], ROAD_LAYER_H.paint),
        P(p1[0], p1[1], ROAD_LAYER_H.paint),
        P(p2[0], p2[1], ROAD_LAYER_H.paint),
        P(p3[0], p3[1], ROAD_LAYER_H.paint),
        edgeCol
      );
    }
  };
  paintHeightFn = (x, y) => proceduralTerrainHeight(x, y); // drape on drawn terrain: no floating slab
  let roadSegments = 0;
  for (let ri = 0; ri < data.roads.length; ri++) {
    const r = data.roads[ri];
    const width = roadWidth(r);
    const style = roadStyleFor(r.highway, width);
    roadSegments += Math.max(0, r.pts.length - 1);
    // Phone budget: full markings/skirt within 1.6 km of spawn (1295,
    // 1205, the curve, route into town); farther roads still build
    // finished dark asphalt + shoulder in the gate, just without paint
    // geometry — nothing loads in later either way. Full treatment
    // town-wide measured 520k tris / heap spike in replay.
    let minSpawnDist = Infinity;
    for (const pt of r.pts) {
      const dd = Math.hypot(pt[0] - BOOT_SPAWN[0], pt[1] - BOOT_SPAWN[1]);
      if (dd < minSpawnDist) minSpawnDist = dd;
    }
    const fullDetail = minSpawnDist < 1600;
    const step = fullDetail ? 6 : 12;
    if (style.surface === 'gravel') {
      ribbon(roadPaintFor, r.pts, width, dirtCol, ROAD_LAYER_H.gravel,
        { vary: fullDetail, seed: ri, step, skirt: fullDetail ? 0.25 : 0, skirtColour: dirtCol });
      continue;
    }
    const roadBase = width >= 9 ? asphaltWideCol : asphaltCol;
    if (style.shoulder) {
      // Blend apron: wide, near-flush dirt/gravel feathering the road
      // into the field so there is no slab edge (full detail only).
      if (fullDetail) {
        // S4: the outer apron ring carries a rust-brown shoulder tint
        // (vertex colours, same mesh).
        const apH = width / 2 + 1.7, apBand = 0.8 / apH;
        wearRibbon(roadPaintFor, r.pts, width + 3.4, ROAD_LAYER_H.apron, dirtCol, [
          { u0: -1, u1: -1 + apBand, kind: 'rust', seed: 13 },
          { u0: -1 + apBand, u1: 1 - apBand, kind: 'core', seed: 13 },
          { u0: 1 - apBand, u1: 1, kind: 'rust', seed: 13 },
        ], { vary: true, seed: ri + 13, step });
      }
      // Gravel shoulder: outer 0.55 m band rust-brown, inner gravel.
      const shH = width / 2 + 0.9;
      if (fullDetail) {
        const shBand = 0.55 / shH;
        wearRibbon(roadPaintFor, r.pts, width + 1.8, ROAD_LAYER_H.shoulder, gravelCol, [
          { u0: -1, u1: -1 + shBand, kind: 'rust', seed: 7 },
          { u0: -1 + shBand, u1: 1 - shBand, kind: 'core', seed: 7 },
          { u0: 1 - shBand, u1: 1, kind: 'rust', seed: 7 },
        ], { vary: true, seed: ri + 7, step });
      } else {
        ribbon(roadPaintFor, r.pts, width + 1.8, gravelCol, ROAD_LAYER_H.shoulder,
          { vary: false, seed: ri + 7, step });
      }
    }
    if (fullDetail && style.edgeLines) {
      // S4 wear strip: 0.55 m dark/cream worn band along both asphalt edges
      // (vertex colours on the same road mesh, no extra draw call).
      const asH = width / 2, asBand = 0.55 / asH;
              // S5: the inner edge of each wear band is the wet seam line vertex.
        wearRibbon(roadPaintFor, r.pts, width, ROAD_LAYER_H.asphalt, roadBase, [
          { u0: -1, u1: -1 + asBand, kind: 'edge', seed: 1, seamU: -1 + asBand },
          { u0: -1 + asBand, u1: 1 - asBand, kind: 'core', seed: 1 },
          { u0: 1 - asBand, u1: 1, kind: 'edge', seed: 1, seamU: 1 - asBand },
        ], { vary: true, seed: ri, step });
    } else {
      ribbon(roadPaintFor, r.pts, width, roadBase,
        ROAD_LAYER_H.asphalt, { vary: fullDetail, seed: ri, step });
    }
    if (style.edgeLines && fullDetail) {
      offsetRibbon(roadPaintFor, r.pts, 0.14, width / 2 - 0.28, edgeCol, ROAD_LAYER_H.paint);
      offsetRibbon(roadPaintFor, r.pts, 0.14, -(width / 2 - 0.28), edgeCol, ROAD_LAYER_H.paint);
    }
    if (style.centre === 'yellow-dashes' && fullDetail) {
      centreDashes(roadPaintFor, r.pts, dashYellow, ROAD_LAYER_H.paint);
    } else if (style.centre === 'double-yellow' && fullDetail) {
      // Solid Alabama double-yellow highway centerline
      offsetRibbon(roadPaintFor, r.pts, 0.12, 0.16, dashYellow, ROAD_LAYER_H.paint);
      offsetRibbon(roadPaintFor, r.pts, 0.12, -0.16, dashYellow, ROAD_LAYER_H.paint);
    }
    const mid = r.pts[(r.pts.length / 2) | 0];
    if (width >= 9 && mid && downtownAt(mid[0], mid[1])) {
      // Jointed sandstone-concrete sidewalks + concrete curb + dark ink shadow lip
      offsetRibbon(sidewalkPaintFor, r.pts, 1.9, width / 2 + 1.12, sidewalkCol, ROAD_LAYER_H.sidewalk);
      offsetRibbon(sidewalkPaintFor, r.pts, 1.9, -(width / 2 + 1.12), sidewalkCol, ROAD_LAYER_H.sidewalk);
      offsetRibbon(sidewalkPaintFor, r.pts, 0.24, width / 2 + 0.10, curbCol, ROAD_LAYER_H.sidewalk + 0.015);
      offsetRibbon(sidewalkPaintFor, r.pts, 0.24, -(width / 2 + 0.10), curbCol, ROAD_LAYER_H.sidewalk + 0.015);
      offsetRibbon(sidewalkPaintFor, r.pts, 0.05, width / 2 - 0.02, curbInkCol, ROAD_LAYER_H.sidewalk + 0.018);
      offsetRibbon(sidewalkPaintFor, r.pts, 0.05, -(width / 2 - 0.02), curbInkCol, ROAD_LAYER_H.sidewalk + 0.018);
      if (fullDetail && r.pts.length >= 2) {
        drawCrosswalk(r.pts, 0, 1, width);
        drawCrosswalk(r.pts, r.pts.length - 1, r.pts.length - 2, width);
      }
    }
  }
  paintHeightFn = null;
  let roadTris = 0;
  roadWetRecords = [];
  roadWetVerts = 0;
  roadWetLastW = -1;
  for (const paint of roadChunks.values()) {
    const mesh = paint.mesh(roadMat);
    mesh.name = 'procedural-roads';
    mesh.castShadow = false;
    roadTris += paint.pos.length / 9;
    scene.add(mesh);
    // S5: compact dry copy + seam flags for the wet road vertex colours.
    const colAttr = mesh.geometry.getAttribute('color');
    if (colAttr && paint.seam.length === colAttr.count) {
      const n = colAttr.count;
      const dry = new Uint8Array(n * 3);
      const seam = new Uint8Array(n);
      const carr = colAttr.array;
      // S7: map-space x/y per vertex (position z = -map y) for the night streaks.
      const posAttr = mesh.geometry.getAttribute('position');
      let pos = null;
      if (posAttr && posAttr.count === n) {
        pos = new Float32Array(n * 2);
        const parr = posAttr.array;
        for (let i = 0; i < n; i++) { pos[i * 2] = parr[i * 3]; pos[i * 2 + 1] = -parr[i * 3 + 2]; }
      }
      let hasSeam = 0;
      for (let i = 0; i < n; i++) {
        dry[i * 3] = Math.round(Math.max(0, Math.min(1, carr[i * 3])) * 255);
        dry[i * 3 + 1] = Math.round(Math.max(0, Math.min(1, carr[i * 3 + 1])) * 255);
        dry[i * 3 + 2] = Math.round(Math.max(0, Math.min(1, carr[i * 3 + 2])) * 255);
        seam[i] = paint.seam[i] ? 1 : 0;
        hasSeam += seam[i];
      }
      roadWetRecords.push({ mesh, dry, seam, pos, verts: n, hasSeam });
      roadWetVerts += n;
    }
  }
  setRoadWetness(0, 0, 0);
  window.__rsw.roadWet = (w) => {
    if (Number.isFinite(w)) {
      const ww = Math.max(0, Math.min(1, w));
      roadWetLastW = ww;
      return setRoadWetness(ww, 0.30 * ww, Math.pow(ww, 1.5));
    }
    return roadWetApplied;
  };
  for (const paint of sidewalkChunks.values()) {
    const mesh = paint.mesh(sidewalkMat);
    mesh.name = 'procedural-roads';
    mesh.castShadow = false;
    roadTris += paint.pos.length / 9;
    scene.add(mesh);
  }
  window.__rsw.proceduralRoads = {
    built: true, chunks: roadChunks.size, triangles: Math.round(roadTris),
    roads: data.roads.length, segments: roadSegments, gated: true,
  };
  // Stream the 800 m road cells: far ribbons stay in memory for a cheap
  // re-show, but they leave the draw list outside the unload radius.
  for (const mesh of scene.children.filter(o => o.name === 'procedural-roads')) {
    if (!mesh.geometry.boundingSphere) mesh.geometry.computeBoundingSphere();
    const sph = mesh.geometry.boundingSphere;
    if (!sph) continue;
    const mx = sph.center.x, my = -sph.center.z;
    const key = 'road-' + Math.round(mx) + ',' + Math.round(my);
    chunkStream.register(key, {
      centre: [mx, my],
      radius: Math.max(40, sph.radius),
      activate() { mesh.visible = true; },
      deactivate() { mesh.visible = false; },
      setVisible(vis) { mesh.visible = vis; },
    });
    mesh.visible = false;
  }

  const city = new Paint();
  const arch = new TileSet('trim_arch');
  const props = new Paint();
  // Gameplay extras (skate ledges and grind rails) are additions, not real
  // objects: they get their own paint buffer and their own mesh so the HUD can
  // switch them off without hiding benches, lights or mailboxes.
  const extras = new Paint();
  // A starter skate spot at the spawn block: two ledges and a rail on the road
  // side, as gameplay extras, so the very first run has something to grind in
  // sight. Skipped wherever a building footprint already fills the spot.
  if (anchor) {
    const fdx = Math.sin(anchor.h), fdy = Math.cos(anchor.h);
    const rdx = Math.cos(anchor.h), rdy = -Math.sin(anchor.h);
    let placed = 0;
    for (const along of [10, 18, 26, -8]) {
      for (const side of [1, -1]) {
        if (placed >= 3) break;
        const x = anchor.x + fdx * along + rdx * 6.8 * side;
        const y = anchor.y + fdy * along + rdy * 6.8 * side;
        if (!clearOfBuildings(bGrid, x, y, 2.4)) continue;
        const len = placed === 1 ? 4.5 : 4.0;
        if (placed === 1) handrailProp(extras, x, y, anchor.h, len);
        else ledgeProp(extras, x, y, anchor.h, len);
        grindSpots.push({
          x, y, ang: anchor.h,
          dx: Math.cos(anchor.h), dy: Math.sin(anchor.h),
          len, lift: 0.47,
        });
        placed += 1;
      }
    }
  }
  // Survival spawn line: a readable rail and ledge just left of the entrance.
  {
    const eh = ENTRANCE.h, efx = Math.sin(eh), efy = Math.cos(eh);
    const erx = Math.cos(eh), ery = -Math.sin(eh);
    const defs = [
      { along: 11.0, side: -4.8, kind: 'rail', len: 5.0 },
      { along: 19.5, side: -4.8, kind: 'ledge', len: 4.0 },
      { along: 27.0, side: 4.8, kind: 'ledge', len: 4.0 },
    ];
    for (const d of defs) {
      const x = ENTRANCE.x + efx * d.along + erx * d.side;
      const y = ENTRANCE.y + efy * d.along + ery * d.side;
      if (!clearOfBuildings(bGrid, x, y, 2.4)) continue;
      if (d.kind === 'rail') handrailProp(extras, x, y, eh, d.len);
      else ledgeProp(extras, x, y, eh, d.len);
      const spot = { x, y, ang: eh, dx: Math.cos(eh), dy: Math.sin(eh), len: d.len, lift: 0.47, starter: true };
      grindSpots.push(spot);
      entranceStarterSpots.push(spot);
    }
  }
  const signSpots = [];
  const white = new THREE.Color('#ffffff');
  // Rogersville's walls: siding and brick houses, brick and concrete shops.
  const HOUSE_WALLS = ['siding_white', 'siding_gray', 'brick_tan', 'siding_white', 'brick_red'];
  const SHOP_WALLS = ['siding_white', 'siding_white', 'brick_tan'];
  let signIndex = 0;

  for (let i = 0; i < buildings.length; i++) {
    const rec = buildings[i];
    const biz = businessFor(rec.name);
    const pts = rec.pts;
    if (pts.length < 3) continue;
    let signed = 0, mx = 0, my = 0;
    for (let k = 0; k < pts.length; k++) {
      const a = pts[k], c = pts[(k + 1) % pts.length];
      signed += a[0] * c[1] - c[0] * a[1];
      mx += a[0];
      my += a[1];
    }
    signed /= 2;
    const area = Math.abs(signed);
    mx /= pts.length;
    my /= pts.length;
    // Pruned: old procedural buildings never spawn; new Layout A /
    // override models are the buildings. Colliders remain from town data.
    continue;
    let cls = kindClass(rec.kind, rec.name);
    // OSM types only 87 of these 1,518 buildings (the rest are "yes"), so where the tag is
    // silent the footprint and the frontage decide: sheds are small, the wide-road frontage
    // is the commercial strip, halls are large, everything else is a house.
    if (!rec.kind || rec.kind === 'yes' || rec.kind === 'roof') {
      const near = nearestRoadPoint(rGrid, mx, my, 45);
      const onStrip = near && near[2] >= 9 && near[3] < 45;
      if (onStrip && area > 120) cls = 'retail';
      else if (area > 900) cls = 'civic';
      else if (area < 55) cls = 'garage';
      else cls = 'house';
    }
    const downtown = downtownAt(mx, my);
    // Storeys: the OSM levels tag is the real building; otherwise the kind's own rule.
    const tagged = rec.levels > 0 && rec.levels < 8;
    let storeys = tagged ? Math.min(rec.levels, 4) : (downtown ? 1 : area > 700 ? 2 : 1);
    if (cls === 'garage') storeys = 1;
    const storeyH = (cls === 'civic' || cls === 'retail') ? 3.7 : 3.3;
    const eaveH = (cls === 'garage' ? 2.7 : cls === 'barn' ? 4.6
                    : cls === 'church' ? 5.6 : cls === 'industrial' ? 5.4
                    : storeys * storeyH) + ((i * 37) % 7) * 0.08;
    // Roof shape: what that kind of building has — shops flat, barns gabled, halls hipped.
    const roofKind = cls === 'garage' ? 'flat'
                   : (cls === 'barn' || cls === 'church') ? 'gable'
                   : cls === 'civic' ? 'hip'
                   : (cls === 'retail' || cls === 'industrial' || downtown) ? 'flat'
                   : (area > 45 && area < 900 ? 'gable' : 'hip');
    const gable = roofKind === 'gable';
    const topH = gable ? (cls === 'church' ? 4.4 : 3.4) : eaveH;
    const base = Math.min(0.55, topH * 0.13);
    const sgn = signed > 0 ? 1 : -1;
    const windows = cls !== 'garage' && cls !== 'industrial';
    const wallPaint = arch.paint(cls === 'barn' ? 'wood_deck'
                   : cls === 'industrial' ? 'concrete_wall'
                   : cls === 'garage' ? ((i % 2) ? 'concrete_wall' : 'siding_gray')
                   : cls === 'church' ? ((i % 2) ? 'siding_white' : 'brick_tan')
                   : cls === 'retail' ? SHOP_WALLS[i % SHOP_WALLS.length]
                   : HOUSE_WALLS[i % HOUSE_WALLS.length]);
    const plinthPaint = arch.paint('concrete_wall');
    const roofPaint = arch.paint((cls === 'barn' || cls === 'industrial') ? 'roof_metal'
                                 : (i % 3 === 0) ? 'roof_metal' : 'roof_shingle');
    // One ground height for the whole building, so its walls stay true on a slope.
    const g0 = groundHeight(mx, my);
    drapeOrigin = g0;

    // Brick, siding and concrete, tiled in metres; the plinth band is concrete.
    for (let k = 0; k < pts.length; k++) {
      const a = pts[k], c = pts[(k + 1) % pts.length];
      const len = Math.hypot(c[0] - a[0], c[1] - a[1]);
      if (len < 1e-3) continue;
      plinthPaint.quad(P(a[0], a[1], 0), P(c[0], c[1], 0),
                       P(c[0], c[1], base), P(a[0], a[1], base), white,
                       [0, 0], [len, 0], [len, base], [0, base]);
      wallPaint.quad(P(a[0], a[1], base), P(c[0], c[1], base),
                     P(c[0], c[1], topH), P(a[0], a[1], topH), white,
                     [0, base], [len, base], [len, topH], [0, topH]);
    }

    // A window grid on every facade; downtown keeps its ground floor for shops.
    let street = null;
    for (let k = 0; k < pts.length; k++) {
      const a = pts[k], c = pts[(k + 1) % pts.length];
      const ex = c[0] - a[0], ey = c[1] - a[1];
      const len = Math.hypot(ex, ey);
      if (len < 1.8) continue;
      const ux = ex / len, uy = ey / len;
      const nx = sgn * uy, ny = -sgn * ux;
      const bays = Math.max(1, Math.round(len / 3.4));
      const bayW = len / bays;

      if ((downtown || cls === 'retail') && area > 70) {
        const road = nearestRoadPoint(rGrid, (a[0] + c[0]) / 2, (a[1] + c[1]) / 2, 42);
        if (road && (!street || road[3] < street.gap)) {
          street = { a, c, ux, uy, nx, ny, len, bayW, bays, gap: road[3] };
        }
      }

      const first = downtown ? base + 2.9 : base + 1.0;
      for (let b = 0; b < bays; b++) {
        const t = (b + 0.5) / bays;
        const wx = a[0] + ex * t, wy = a[1] + ey * t;
        const half = Math.min(0.62, bayW * 0.27);
        for (let s = 0; s < storeys; s++) {
          const z0 = first + s * 3.3;
          if (!windows || z0 + 1.35 > topH - 0.25) continue;
          const lit = ((i * 31 + k * 17 + b * 7 + s * 3) % 11) === 0;
          facadeQuad(arch.paint('window_residential'), lit ? COL.lit : white,
                     wx, wy, ux, uy, nx, ny, 0.05, half, z0, z0 + 1.35,
                     0, 1, 0, 1);
        }
      }
    }

    // Storefront glass, awnings, a fascia sign and street furniture on the road side.
    if (street) {
      const a = street.a, c = street.c;
      const mid = [(a[0] + c[0]) / 2, (a[1] + c[1]) / 2];
      for (let b = 0; b < street.bays; b++) {
        const t = (b + 0.5) / street.bays;
        const wx = a[0] + (c[0] - a[0]) * t, wy = a[1] + (c[1] - a[1]) * t;
        const half = street.bayW * 0.4;
        facadeQuad(arch.paint('window_storefront'), white, wx, wy, street.ux, street.uy,
                   street.nx, street.ny, 0.05, half, base + 0.35, base + 2.7,
                   0, 1, 0, 1);
        // The white fascia band over the shop fronts (estimated from NAIP; photos pending).
        facadeQuad(arch.paint('siding_white'), white, wx, wy, street.ux, street.uy,
                   street.nx, street.ny, 0.05, half + 0.08, base + 2.74, base + 3.5,
                   0, 1, 0, 1);
        if (cls !== 'retail') {
          awning(city, COL.awning[i % COL.awning.length], wx, wy, street.ux, street.uy,
                 street.nx, street.ny, half, base + 2.95);
        }
      }
      // A named building gets its own board (the original name from
      // data/world/businesses.json); an unnamed shop gets a generic one.
      const board = biz ? biz.game : FASCIA_NAMES[signIndex++ % FASCIA_NAMES.length];
      signSpots.push({
        text: board,
        kind: biz ? biz.kind : 'default',
        x: mid[0] + street.nx * 0.09, y: mid[1] + street.ny * 0.09,
        ang: Math.atan2(street.ny, street.nx),
        w: Math.min(biz ? 4.4 : 3.2, street.len * (biz ? 0.72 : 0.55)),
        h: biz ? 0.7 : 0.62, z: base + 3.45 + g0,
      });
      if (rnd() < 0.34) {
        const ang = Math.atan2(street.uy, street.ux) + (sgn > 0 ? 0 : Math.PI);
        benchProp(props, mid[0] + street.nx * 2.3, mid[1] + street.ny * 2.3, ang);
      }
      if (rnd() < 0.16) {
        const sx = mid[0] + street.nx * 2.6, sy = mid[1] + street.ny * 2.6;
        const ang = Math.atan2(street.uy, street.ux);
        if (rnd() < 0.5) handrailProp(extras, sx, sy, ang, 4.0);
        else ledgeProp(extras, sx, sy, ang, 4.0);
        grindSpots.push({
          x: sx, y: sy, ang,
          dx: Math.cos(ang), dy: Math.sin(ang),
          len: 4.0, lift: 0.47,
        });
      }
    }

    if (roofKind === 'gable') {
      gableRoof(roofPaint, wallPaint, pts, topH, white, white);
    } else if (roofKind === 'hip') {
      hipRoof(roofPaint, pts, topH, white);
    } else {
      roofFan(roofPaint, pts, topH, white);
      for (let k = 0; k < pts.length; k++) {
        const a = pts[k], c = pts[(k + 1) % pts.length];
        const ex = c[0] - a[0], ey = c[1] - a[1];
        const len = Math.hypot(ex, ey);
        if (len < 1.8) continue;
        const nx = sgn * (ey / len), ny = -sgn * (ex / len);
        edgeBand(city, COL.cornice, a, c, nx, ny, 0.08, topH - 0.34, topH + 0.26);
      }
    }
    drapeOrigin = null;
  }
  scene.add(city.mesh(paintMat));
  arch.build();

  // --- the environment: trees along the roadsides, lights along the arterials and
  // street-name blades downtown, sparse and placed with the world's guards ---
  let streetSign = 0;
  for (const r of data.roads) {
    const width = roadWidth(r);
    if (r.pts.length < 2) continue;
    const cum = [0];
    for (let i = 1; i < r.pts.length; i++) {
      cum.push(cum[i - 1] + Math.hypot(r.pts[i][0] - r.pts[i - 1][0], r.pts[i][1] - r.pts[i - 1][1]));
    }
    const total = cum[cum.length - 1];
    if (total < 40) continue;
    // Roadside trees and road lamps are built once by world_dressing.js
    // (one tree builder, one lamp system). Keep the same rnd() draw sequence
    // so the downtown street-sign blades below keep their positions.
    const plant = width < 12;
    for (let along = 14; along < total; along += 30) {
      const p = pointAt(r.pts, cum, along);
      const q = pointAt(r.pts, cum, Math.min(total, along + 2));
      let dx = q[0] - p[0], dy = q[1] - p[1];
      const l = Math.hypot(dx, dy) || 1e-6;
      dx /= l;
      dy /= l;
      const nx = -dy, ny = dx;
      const side = ((along / 30) | 0) % 2 === 0 ? 1 : -1;
      if (plant) {
        if (rnd() < 0.34) continue;
        const off = width / 2 + 4.2 + rnd() * 6;
        const tx = p[0] + nx * off * side, ty = p[1] + ny * off * side;
        if (!clearOfBuildings(bGrid, tx, ty, 11)) continue;
        const s = 0.85 + rnd() * 0.55;
        const kind = rnd();
        if (inLeeStreetLot(tx, ty, 2.0)) continue;
        void s; void kind; void tx; void ty;
      }
    }

    const ends = [r.pts[0], r.pts[r.pts.length - 1]];
    const midRoad = [(ends[0][0] + ends[1][0]) / 2, (ends[0][1] + ends[1][1]) / 2];
    if (Math.hypot(midRoad[0] - dc.x, midRoad[1] - dc.y) < DOWNTOWN_R && total > 60) {
      for (let along = 30; along < total; along += 150) {
        if (rnd() < 0.45) continue;
        const p = pointAt(r.pts, cum, along);
        const q = pointAt(r.pts, cum, Math.min(total, along + 2));
        let dx = q[0] - p[0], dy = q[1] - p[1];
        const l = Math.hypot(dx, dy) || 1e-6;
        dx /= l;
        dy /= l;
        const side = rnd() < 0.5 ? 1 : -1;
        const off = width / 2 + 1.2;
        const sx = p[0] - dy * off * side, sy = p[1] + dx * off * side;
        const ang = Math.atan2(dx, dy);
        lbox(props, COL.steel, sx, sy, ang, 0, 0, 0, 0.06, 0.06, 2.3);
        signSpots.push({
          tex: STREET_SIGNS[streetSign++ % STREET_SIGNS.length],
          x: sx, y: sy, ang: ang + Math.PI / 2, w: 1.3, h: 0.34, z: 2.35,
        });
      }
    }
  }
  // The strip's frontage trees: the big broadleaf row along US-72 (SV yaw0 canopies).
  fcMeta.seedBeforeFrontage = seedState;
  for (let fcRi = 0; fcRi < data.roads.length; fcRi++) {
    const r = data.roads[fcRi];
    if (!isUS72(r.name) || r.pts.length < 2) continue;
    const fcRec = { index: fcRi, name: r.name || '', highway: r.highway || '', stations: 0, passFlags: '', fails: [] };
    const fcName = r.name || '';
    if (!fcByName[fcName]) fcByName[fcName] = { stations: 0, pass: 0, fail: 0, records: [] };
    fcByName[fcName].records.push(fcRec);
    const cum = [0];
    for (let i = 1; i < r.pts.length; i++) {
      cum.push(cum[i - 1] + Math.hypot(r.pts[i][0] - r.pts[i - 1][0], r.pts[i][1] - r.pts[i - 1][1]));
    }
    const total = cum[cum.length - 1];
    for (let along = 22; along < total; along += 34) {
      const p = pointAt(r.pts, cum, along);
      const q = pointAt(r.pts, cum, Math.min(total, along + 2));
      let dx = q[0] - p[0], dy = q[1] - p[1];
      const l = Math.hypot(dx, dy) || 1e-6;
      dx /= l;
      dy /= l;
      const side = (((along / 34) | 0) % 2) ? 1 : -1;
      const off = 17 / 2 + 3.5;
      const tx = p[0] - dy * off * side, ty = p[1] + dx * off * side;
      fcRec.stations++; fcByName[fcName].stations++;
      const fcD = clearDist(bGrid, tx, ty, 9);
      if (fcD < 9) { fcRec.fails.push({ along: along, side: side, x: +tx.toFixed(1), y: +ty.toFixed(1), minDist: +fcD.toFixed(2) }); fcRec.passFlags += '0'; fcByName[fcName].fail++; continue; }
      fcRec.passFlags += '1'; fcByName[fcName].pass++;
      // Seed draw kept so the layout census stays stable; trees come from
      // world_dressing.js only.
      void (1.5 + rnd() * 0.7);
    }
  }
  fcMeta.seedAfterFrontage = seedState;
  window.__rsw.guardCensus = { complete: true, meta: fcMeta, byName: fcByName };
  scene.add(props.mesh(paintMat));
  extrasMesh = extras.mesh(paintMat);
  scene.add(extrasMesh);
  addSigns(signSpots);

  return { cx, cy };
}

// ------------------------------------------------------------- collision ----

function pointInPoly(x, y, pts) {
  let inside = false;
  for (let i = 0, j = pts.length - 1; i < pts.length; j = i++) {
    const xi = pts[i][0], yi = pts[i][1];
    const xj = pts[j][0], yj = pts[j][1];
    if ((yi > y) !== (yj > y) && x < (xj - xi) * (y - yi) / (yj - yi) + xi) inside = !inside;
  }
  return inside;
}

// Push a circle of radius r out of every building it overlaps: [dx, dy, hit].
let collisionGrid = null;
const collisionSeen = new Set();
function rebuildCollisionGrid() {
  collisionGrid = new Grid(32);
  camBoxCache = null;
  if (!town || !Array.isArray(town.buildings) || !Array.isArray(town.buildingBB)) return;
  for (let b = 0; b < town.buildings.length; b++) {
    collisionGrid.addBB(town.buildingBB[b], b);
  }
}

function pushOut(x, y, r) {
  let dx = 0, dy = 0, hit = false;
  if (!Number.isFinite(x) || !Number.isFinite(y) || !Number.isFinite(r)) return [0, 0, false];
  if (!collisionGrid) rebuildCollisionGrid();
  collisionSeen.clear();
  const consider = [];
  collisionGrid.forNear(x, y, r + 2, b => {
    if (collisionSeen.has(b)) return;
    collisionSeen.add(b);
    consider.push(b);
  });
  for (let n = 0; n < consider.length; n++) {
    const b = consider[n];
    if (buildingEntry.isOpenIndex(b)) continue; // walk-in: walls replace the solid footprint
    const bb = town.buildingBB[b];
    const pts = town.buildings[b];
    // A stale spatial cell can name a collider that rebuildBaseColliders
    // already dropped. Skip it instead of throwing out of the frame loop.
    if (!bb || !Array.isArray(pts) || pts.length < 3) continue;
    const cx = x + dx, cy = y + dy;
    if (cx < bb[0] - r || cx > bb[1] + r || cy < bb[2] - r || cy > bb[3] + r) continue;
    const inside = pointInPoly(cx, cy, pts);
    let bx = 0, by = 0, bd = Infinity;
    for (let i = 0; i < pts.length; i++) {
      const a = pts[i], c = pts[(i + 1) % pts.length];
      const ex = c[0] - a[0], ey = c[1] - a[1];
      const l2 = ex * ex + ey * ey || 1e-9;
      const t = clamp(((cx - a[0]) * ex + (cy - a[1]) * ey) / l2, 0, 1);
      const qx = a[0] + ex * t, qy = a[1] + ey * t;
      const dist = Math.hypot(cx - qx, cy - qy);
      if (dist < bd) { bd = dist; bx = qx; by = qy; }
    }
    if (inside || bd < r) {
      hit = true;
      let nx = cx - bx, ny = cy - by;
      const nl = Math.hypot(nx, ny) || 1e-9;
      let push = r - bd;
      if (inside) { nx = -nx; ny = -ny; push = bd + r; }
      dx += nx / nl * push;
      dy += ny / nl * push;
    }
  }
  return [dx, dy, hit];
}

// Entrance set pieces (barricades, burned cars) are not part of the town data:
// their convex footprints live in extraColliders and push the player like a
// building does. Only a few pieces, so a linear test is enough.
function colliderBB(c) {
  if (c && c._bb) return c._bb;
  const pts = c && c.pts;
  if (!pts || pts.length < 3) return null;
  let minx = Infinity, maxx = -Infinity, miny = Infinity, maxy = -Infinity;
  for (const [px, py] of pts) {
    if (px < minx) minx = px;
    if (px > maxx) maxx = px;
    if (py < miny) miny = py;
    if (py > maxy) maxy = py;
  }
  const bb = [minx, maxx, miny, maxy];
  if (c && typeof c === 'object') c._bb = bb;
  return bb;
}

function pushOutExtraList(list, x, y, r, dx, dy, hit) {
  for (const c of list) {
    const pts = c && c.pts;
    if (!pts || pts.length < 3) continue;
    const bb = colliderBB(c);
    if (!bb) continue;
    const minx = bb[0], maxx = bb[1], miny = bb[2], maxy = bb[3];
    const cx = x + dx, cy = y + dy;
    if (cx < minx - r || cx > maxx + r || cy < miny - r || cy > maxy + r) continue;
    const inside = pointInPoly(cx, cy, pts);
    let bx = 0, by = 0, bd = Infinity;
    for (let i = 0; i < pts.length; i++) {
      const a = pts[i], c2 = pts[(i + 1) % pts.length];
      const ex = c2[0] - a[0], ey = c2[1] - a[1];
      const l2 = ex * ex + ey * ey || 1e-9;
      const t = clamp(((cx - a[0]) * ex + (cy - a[1]) * ey) / l2, 0, 1);
      const qx = a[0] + ex * t, qy = a[1] + ey * t;
      const d = Math.hypot(cx - qx, cy - qy);
      if (d < bd) { bd = d; bx = qx; by = qy; }
    }
    if (inside || bd < r) {
      hit = true;
      let nx = cx - bx, ny = cy - by;
      const nl = Math.hypot(nx, ny) || 1e-9;
      let push = r - bd;
      if (inside) { nx = -nx; ny = -ny; push = bd + r; }
      dx += nx / nl * push;
      dy += ny / nl * push;
    }
  }
  return [dx, dy, hit];
}

function pushOutExtra(x, y, r) {
  let dx = 0, dy = 0, hit = false;
  let pass = pushOutExtraList(extraColliders, x, y, r, dx, dy, hit);
  dx = pass[0]; dy = pass[1]; hit = pass[2];
  pass = pushOutExtraList(buildingWallColliders, x + dx, y + dy, r, 0, 0, false);
  return [dx + pass[0], dy + pass[1], hit || pass[2]];
}

// One body-vs-world resolve: town buildings plus entrance/placement colliders.
// A second pass closes outside corners where one push feeds the other set.
function collideBodyPush(x, y, r) {
  let dx = 0, dy = 0, hit = false;
  for (let pass = 0; pass < 2; pass++) {
    const b = pushOut(x + dx, y + dy, r);
    if (b[2]) { dx += b[0]; dy += b[1]; hit = true; }
    const e = pushOutExtra(x + dx, y + dy, r);
    if (e[2]) { dx += e[0]; dy += e[1]; hit = true; }
    if (!b[2] && !e[2]) break;
  }
  return [dx, dy, hit];
}

// --------------------------------------------------------------- playing ----

// E2 T6 survival vehicle unlock days (SURVIVAL_DESIGN.md:192 Vehicles row:
// bike day 2, sedan day 5, pickup day 7, SUV day 8; the :145 "day-5" bike
// stray resolves to Day 2 per E3 spec §2.2 + ten-day curve :200). Variants
// follow their rig category's design row (ebike=bike, police/taxi/atv=sedan,
// farm=pickup, trail=SUV, longboard=skate). Keyed off raidDayNow()
// (persisted store day / probe bridge); days only advance in real play
// (dawn +1, death same-day), so an active vehicle can never become locked
// by time passing. Returns a refusal message naming the unlock day, else
// null. Timed/free skate: never locked.
const SURVIVAL_VEH_UNLOCK_DAY = {
  skate: 1, longboard: 1,
  bike: 2, ebike: 2,
  car: 5, police: 5, taxi: 5, atv: 5,
  pickup: 7, farm: 7,
  suv: 8, trail: 8,
};
const SURVIVAL_VEH_CAT_UNLOCK_DAY = { skate: 1, bike: 2, car: 5, pickup: 7, suv: 8 };
// Objective-linked unlocks on top of the day gates (docs/
// OBJECTIVES_DAYGATING_SPEC.md §2.1): 'or-complete' = the day gate OR a
// completed objective chain opens the vehicle early. Absent = day-only
// (all cars). Bike only for now: an AND gate would strand Day 2+ (120 s
// cycles) at skate speed (spec §3), so the day path always opens it.
const SURVIVAL_VEH_OBJ_MODE = { bike: 'or-complete', ebike: 'or-complete' };
function survivalVehBlock(type) {
  if (!state.survival) return null;
  // The physical starter sedan, once its parts are installed; menu cars keep gates.
  if (vehGateBypass && type === 'car') return null;
  const unlock = SURVIVAL_VEH_UNLOCK_DAY[type] ?? SURVIVAL_VEH_CAT_UNLOCK_DAY[rigCat(type)] ?? 1;
  if (raidDayNow() >= unlock) return null;
  const name = VEH[type] ? VEH[type].name : type;
  if (SURVIVAL_VEH_OBJ_MODE[type] === 'or-complete' && survival && survival.objectives &&
      survival.objectives.progress() >= 1) return null; // chain complete: early unlock
  if (SURVIVAL_VEH_OBJ_MODE[type] === 'or-complete')
    return name + ' unlocks on Day ' + unlock + ' — or reach Town Hall today.';
  return name + ' unlocks on Day ' + unlock + '.';
}
function survivalVehRefuse(type) {
  const msg = survivalVehBlock(type);
  if (!msg) return false;
  toast(msg, 2.5);
  if (survival && survival.hud && survival.hud.toast) survival.hud.toast(msg, 2.5);
  document.querySelectorAll('[data-v]').forEach(b => {
    b.classList.toggle('on', b.dataset.v === player.vehType);
  });
  return true;
}
// Dim (but keep clickable, so a tap still refuses with a toast) locked
// pause-panel vehicles in survival; clears outside survival.
function syncVehButtons() {
  document.querySelectorAll('[data-v]').forEach(b => {
    const msg = survivalVehBlock(b.dataset.v);
    b.style.opacity = msg ? '0.45' : '';
    b.title = msg || '';
    b.classList.toggle('locked', !!msg);
    if (b.dataset.v === 'walk') b.textContent = state.survival ? 'Walk' : 'Walk (G)';
    b.setAttribute('aria-disabled', msg ? 'true' : 'false');
  });
}

function setVeh(type) {
  if (!VEH[type]) return;
  const prevType = player.vehType || player.type || 'skate';
  // Same-type refresh (the async GLB load finishing mid-build) is always safe.
  if (buildMode && type !== prevType) { toast('Exit build mode to change rides', 1.7); return; }
  // Survival vehicle gates (day/objective unlocks) apply to pause-menu, digit
  // keys and G alike; on foot (walk) is always allowed.
  if (survivalVehRefuse(type)) return false;
  // Switching away from the starter sedan parks it where it stopped
  // (menu, digit keys, G) instead of teleporting the car with the rig.
  if (starterDriving && type !== 'car') parkStarterCarHere();
  if (type !== 'walk') lastRideType = type; // remember the ride for G toggle
  resetGovernor();
  player.vehType = type;
  player.type = rigCat(type); // category drives trick/ollie/camera logic
  window.__rsw.vehType = type;
  window.__rsw.rigCat = player.type;
  window.__rsw.onFoot = type === 'walk';
  // Mount/dismount starts from a standstill; same-mode refresh and other ride
  // swaps keep momentum.
  if (prevType !== type && (type === 'walk' || prevType === 'walk')) player.v = 0;
  if (prevType !== type && type === 'walk') playActionClip('SkatePickupBoard');
  if (prevType === 'walk' && type !== 'walk') playActionClip('SkateDropBoard');
  else player.v = Math.min(player.v, VEH[type].maxV);
  // Only a board or a bike grinds and hops: switching clears any carry-over.
  if (player.type !== 'skate') grind = null;
  manual = null;
  revEngaged = false;
  trick.popBonus = 0;
  trick.popKind = '';
  player.lift = 0;
  trick.air = 0;
  trick.airV = 0;
  trick.airTime = 0;
  trick.spin = 0;
  trick.charge = 0;
  trick.flip = 0;
  trick.shove = 0;
  trick.shoveTarget = 0;
  camDipT = 0;
  rideGroundWas = NaN;
  for (const key of Object.keys(rigs)) {
    const r = rigs[key];
    resetRigTimers(r); // clears emote/bail/ollie/idle timers and any old settle
    if (r.riderMotion) r.riderMotion.reset(key);
    r.root.visible = key === type;
    if (r.lean) { r.lean.scale.setScalar(1); r.lean.rotation.set(0, 0, 0); r.lean.position.set(0, 0, 0); }
    if (r.deck) { r.deck.rotation.set(0, 0, 0); r.deck.position.y = 0; }
    if (r.board) { r.board.rotation.x = 0; r.board.rotation.y = 0; }
  }
  // Short settle on a real mode change: the new rig eases from 0.86 to 1.
  if (prevType !== type && rigs[type]) {
    rigs[type].enterDur = 0.28;
    rigs[type].enterT = 0.28;
  }
  // Outside play, the mixer is frozen so timers and poses hold. Put the target
  // rig into its neutral clip at t=0 once, so the title/pause screen never shows
  // a bind-pose mannequin after a mode switch.
  const shownRig = rigs[type];
  if (state.mode !== 'play' && shownRig && shownRig.mixer && shownRig.actions) {
    const idleClip = player.type === 'skate' || player.type === 'walk' ? 'Idle'
      : player.type === 'bike' ? 'BikePedal' : 'CarDrive';
    if (shownRig.actions[idleClip]) {
      shownRig.mixer.stopAllAction();
      shownRig.currentAnim = null;
      playClip(shownRig, idleClip, { fade: 0 });
      shownRig.mixer.update(0);
    }
  }
  camera.fov = VEH[type].fov;
  camera.updateProjectionMatrix();
  document.querySelectorAll('[data-v]').forEach(b => {
    b.classList.toggle('on', b.dataset.v === type);
  });
  const walkBtn = document.getElementById('walk-btn');
  if (walkBtn) {
    walkBtn.classList.toggle('on', type === 'walk');
    walkBtn.setAttribute('aria-pressed', String(type === 'walk'));
  }
  return true;
}

function toggleOnFoot() {
  if (state.mode === 'loading') return;
  const cur = player.vehType || player.type || 'skate';
  // In survival only foot and skateboard are allowed, so leaving foot must
  // not try to restore a bike/car from an earlier free-skate session.
  const back = state.survival ? 'skate' : (lastRideType || 'skate');
  setVeh(cur === 'walk' ? back : 'walk');
}
window.__rsw.toggleOnFoot = toggleOnFoot;
window.__rsw.pressUse = pressUse;

const KEYS = {
  ArrowLeft: 'left', a: 'left', A: 'left',
  ArrowRight: 'right', d: 'right', D: 'right',
  ArrowUp: 'gas', w: 'gas', W: 'gas',
  ArrowDown: 'brake', s: 'brake', S: 'brake',
  ' ': 'ollie',
  e: 'use', E: 'use',
};

window.addEventListener('keydown', e => {
  if (KEYS[e.key]) {
    // Movement/trick keys never tick while paused, over or building.
    if (state.mode === 'paused' || state.mode === 'over' || buildMode || npcDialogueOpen) { e.preventDefault(); return; }
    input[KEYS[e.key]] = true; cancelEmote(); e.preventDefault();
  }
  if ((e.key === 'e' || e.key === 'E') && !e.repeat) pressUse();
});
window.addEventListener('keydown', e => {
  if (!npcDialogueOpen) return;
  if (e.key === 'Escape' || e.key === 'Backspace') {
    e.preventDefault();
    closeNpcDialogue();
  }
});
// Context Use edge (E key / pad X): starter sedan first when its prompt is
// up (Drive/Park), then the walk-up door prompt wins over loot at the spot.
function pressUse() {
  if (npcDialogueOpen) return;
  if (state.mode === 'play' && !buildMode && state.survival && survival) {
    const starterAct = survivalUseAction();
    if (starterAct && starterAct.kind && starterAct.kind.startsWith('story-')) earlyStoryAction(starterAct.kind.slice(6));
    else if (starterAct && starterAct.kind === 'drive-car') enterStarterCarHere();
    else if (starterAct && starterAct.kind === 'exit-car') exitStarterCarHere();
    else if (starterAct && starterAct.kind === 'car-part') takeCarPartHere(starterAct.partId);
    else if (starterAct && starterAct.kind === 'install-car-part') installCarPartHere();
    else if (starterAct && starterAct.kind === 'inspect-car') inspectStarterCarHere();
    else if (starterAct && starterAct.kind && (starterAct.kind.startsWith('stash-')
        || starterAct.kind.startsWith('trunk-') || starterAct.kind === 'pack-upgrade')) {
      storageUseHere(starterAct.kind);
    }
    else if (!toggleNearestDoor()
        && survival.loot && survival.loot.nearby && survival.loot.nearby()) {
      survival.loot.tap();
    }
    else if (enterOrLeaveBuilding()) {
      /* stepped in or out */
    }
  }
}
window.addEventListener('keydown', e => {
  if ((e.key === 'q' || e.key === 'Q') && !e.repeat && state.mode === 'play' && !buildMode
      && state.survival && weapons) {
    e.preventDefault();
    const doorHit = nearestBuildingDoorHere();
    if (doorHit && doorHit.index != null) {
      const d = doorBook.get(doorHit.index);
      if (d && d.state === DOOR_BARRICADED && !d.broken) {
        enterOrLeaveBuilding();
        return;
      }
    }
    playerSwing();
  }
  if ((e.key === 'x' || e.key === 'X') && !e.repeat && state.mode === 'play' && !buildMode
      && state.survival && weapons) {
    e.preventDefault();
    playerCycleWeapon(1);
  }
  if (e.key === '1') setVeh('skate');
  if (e.key === '2') setVeh('bike');
  if (e.key === '3') setVeh('car');
  if (e.key === '4') setVeh('pickup');
  if (e.key === '5') setVeh('suv');
  if (e.key === 'g' || e.key === 'G') { toggleOnFoot(); e.preventDefault(); }
  if ((e.key === 'Shift') && !e.repeat && state.mode === 'play' && !buildMode) { playerDodge(); e.preventDefault(); }
  if (e.key === 'Control') { input.block = true; e.preventDefault(); }
  if ((e.key === 'q' || e.key === 'Q') && state.survival) { /* existing attack path below still runs */ }
  // Extra vehicles on Shift+digits (plain digits 1-5 are base types, 6-0 riders).
  if (e.shiftKey) {
    const extraVeh = { Digit1: 'police', Digit2: 'taxi', Digit3: 'farm', Digit4: 'trail',
                       Digit5: 'longboard', Digit6: 'ebike', Digit7: 'atv' };
    if (extraVeh[e.code]) setVeh(extraVeh[e.code]);
  }
  for (const rk of Object.keys(RIDER_KEYS)) {
    if (e.key === RIDER_KEYS[rk]) swapRiderVariant(rk);
  }
  if (e.key === 'm' || e.key === 'M') toggleMute();
  if (e.key === 'f' || e.key === 'F') togglePhotoMode();
  if ((e.key === 't' || e.key === 'T') && !state.survival) cycleTimeOfDay();
  if (e.key === 'v' || e.key === 'V') startEmote('EmoteWave');
  if (e.key === 'b' || e.key === 'B') toggleBuildMode();
  if (e.key === 'c' || e.key === 'C') compareSpot();
  if (e.key === 'Escape' && photoMode) setPhotoMode(false);
  else if (e.key === 'p' || e.key === 'P' || e.key === 'Escape') {
    if (state.mode === 'play') pauseGame();
    else if (state.mode === 'paused') resumeGame();
  }
  if (e.key === 'r' || e.key === 'R') {
    const gunOut = !!(state.survival && weapons && weapons.activeDef && weapons.activeDef()
      && weapons.activeDef().kind === 'gun' && state.mode === 'play');
    if (gunOut) { e.preventDefault(); playerReload(); }
    else if (state.mode === 'play' || state.mode === 'paused' || state.mode === 'over') {
      startRun(state.timed, state.mode === 'over' ? (overSurvival || state.survival) : state.survival);
    }
  }
  if (e.key === 'Enter' && (state.mode === 'title' || state.mode === 'over')) {
    startRun(state.mode === 'title' ? true : state.timed,
             state.mode === 'title' ? true : (overSurvival || state.survival));
  }
});
window.addEventListener('keyup', e => {
  if (KEYS[e.key]) input[KEYS[e.key]] = false;
  if (e.key === 'Control') input.block = false;
});

document.querySelectorAll('[data-k]').forEach(b => {
  const on = e => { e.preventDefault(); input[b.dataset.k] = true; cancelEmote(); b.classList.add('on'); };
  const off = e => { e.preventDefault(); input[b.dataset.k] = false; b.classList.remove('on'); };
  b.addEventListener('pointerdown', on);
  b.addEventListener('pointerup', off);
  b.addEventListener('pointercancel', off);
  b.addEventListener('pointerleave', off);
});
// Touch search: one tap starts the quick 0.4 s loot search and it finishes
// without holding the finger (docs/LOOT_AND_BASE_DESIGN.md). Holding Use still
// works for keyboard/controller players. A tap away from a node is kept one
// frame longer so it still counts as a Use edge for the night swarm.
let useLatch = false;   // legacy tail variable; one-tap no longer needs it
let useTapKeep = 0;     // frames left where a released tap still reads as held
let useTapCancel = false;
let usePointerDown = false;
let useConsumed = false; // this press was a bandage/eat/drink/refuel tap
const useBtn = document.getElementById('use-btn');
if (useBtn) {
  const on = e => {
    e.preventDefault();
    // Context Use: a tap that bandages, eats, drinks or refuels resolves at
    // once and does not also start a search or a swing.
    const act = state.survival && survival ? survivalUseAction() : { kind: null };
    if (act.kind === 'bandage' || act.kind === 'eat' || act.kind === 'drink' || act.kind === 'refuel'
        || act.kind === 'salvage' || act.kind === 'claim' || act.kind === 'blueprint'
        || act.kind === 'door' || act.kind === 'enter-building' || act.kind === 'drive-car' || act.kind === 'exit-car'
        || act.kind === 'car-part' || act.kind === 'install-car-part'
        || act.kind === 'inspect-car'
        || act.kind === 'stash-deposit' || act.kind === 'stash-withdraw'
        || act.kind === 'trunk-load' || act.kind === 'trunk-unload' || act.kind === 'trunk-pour'
        || act.kind === 'pack-upgrade' || act.kind === 'sleep' || (act.kind && act.kind.startsWith('story-'))) {
      useConsumed = true;
      useLatch = false;
      useTapCancel = false;
      if (act.kind === 'salvage') salvageJunkHere();
      else if (act.kind === 'claim') claimWildSiteHere();
      else if (act.kind === 'blueprint') takeBlueprintHere(act.blueprintId);
      else if (act.kind === 'door') toggleNearestDoor();
      else if (act.kind === 'enter-building') enterOrLeaveBuilding();
      else if (act.kind === 'drive-car') enterStarterCarHere();
      else if (act.kind === 'exit-car') exitStarterCarHere();
      else if (act.kind === 'car-part') takeCarPartHere(act.partId);
      else if (act.kind === 'install-car-part') installCarPartHere();
      else if (act.kind === 'inspect-car') inspectStarterCarHere();
      else if (act.kind.startsWith('stash-') || act.kind.startsWith('trunk-')
          || act.kind === 'pack-upgrade') storageUseHere(act.kind);
      else if (act.kind === 'sleep') sleepUntilMorning();
      else if (act.kind.startsWith('story-')) earlyStoryAction(act.kind.slice(6));
      else survivalConsume(act.kind);
      useBtn.classList.add('on');
      cancelEmote();
      return;
    }
    useConsumed = false;
    useTapCancel = false;
    useLatch = false;
    usePointerDown = true;
    input.use = true;
    cancelEmote();
    useBtn.classList.add('on');
  };
  const off = e => {
    e.preventDefault();
    useBtn.classList.remove('on');
    usePointerDown = false;
    if (useConsumed) {
      useConsumed = false;
      useTapCancel = false;
      useTapKeep = 0;
      return;
    }
    // One tap: start the search for the nearest loot node if one is in reach.
    if (!useTapCancel && state.survival && survival && survival.loot
        && typeof survival.loot.nearby === 'function' && survival.loot.nearby()) {
      survival.loot.tap();
    }
    if (input.use) useTapKeep = 1; // one more update() sees the press, then it clears
    useTapCancel = false;
  };
  useBtn.addEventListener('pointerdown', on);
  useBtn.addEventListener('pointerup', off);
  useBtn.addEventListener('pointercancel', off);
  useBtn.addEventListener('pointerleave', off);
}
document.querySelectorAll('[data-v]').forEach(b => {
  b.addEventListener('click', () => setVeh(b.dataset.v));
});
const walkBtn = document.getElementById('walk-btn');
if (walkBtn) walkBtn.addEventListener('click', () => toggleOnFoot());
// Emote buttons resume first (the touch path: pause menu is the only way in
// on a phone), then startEmote's guards decide whether it may play.
document.querySelectorAll('[data-emote]').forEach(b => {
  b.addEventListener('click', () => {
    if (state.mode === 'paused') resumeGame();
    startEmote(b.dataset.emote);
  });
});
document.querySelectorAll('[data-cmp]').forEach(b => {
  b.addEventListener('click', () => compareSpot());
});

// Phone HUD: an analog stick and two thumb buttons replace the six-button bar,
// and the HUD keeps only what is needed on screen (see web/touch_hud.js). It
// writes the same `input` object the buttons above do, so gameplay is unaware
// of it. Mounted here, after the [data-k] handlers, so a failure leaves the old
// controls exactly as they were.
let touchHud = null;
try {
  // Desktop / fine pointer keeps the keyboard bar. Touch orbs stay on phones.
  if (COARSE_POINTER) {
    touchHud = createTouchHud({
      input,
      // The stick's speed ring reads the same numbers the speed line shows.
      status: () => ({ mph: Math.abs(player.v) * 2.237, v: player.v }),
    });
  }
  window.__rsw.touchHud = touchHud;
} catch (err) {
  window.__rsw.touchHudError = err.message;
}
// The skate rails and ledges are gameplay extras, not real objects: this switch
// hides them, so the world can also be seen exactly as the data describes it.
document.querySelectorAll('[data-extra]').forEach(b => {
  b.addEventListener('click', () => {
    if (!extrasMesh) return;
    extrasMesh.visible = !extrasMesh.visible;
    b.classList.toggle('on', extrasMesh.visible);
  });
});


// ------------------------------------------------------- controller ----
// Xbox-first standard mapping (web/gamepad.js owns the pure logic + map).
// Polled once per frame before update(); held fields merge into `input`
// without clobbering keyboard/touch, edges fire actions, and menus plus
// NPC dialogue get D-pad/stick focus navigation with A confirm / B back.
const padTracker = createPadTracker();
let padPrevInput = null;
let padMenuKey = '';
const padNavRepeater = createNavRepeater();
const padNavRepeaterX = createNavRepeater();
function padMenuContainer() {
  const dlg = document.getElementById('npc-dialogue');
  if (dlg && dlg.classList.contains('open')) return { key: 'dialogue', el: dlg };
  const credits = document.getElementById('credits');
  if (credits && credits.classList.contains('open')) return { key: 'credits', el: credits };
  for (const id of ['pause', 'title', 'over']) {
    const el = document.getElementById(id);
    if (el && el.classList.contains('open')) return { key: id, el };
  }
  if (buildMode) {
    const pal = document.getElementById('build-palette');
    if (pal && pal.style.display !== 'none') return { key: 'build', el: pal };
  }
  return null;
}
const padMenuNav = createMenuNav(() => {
  const c = padMenuContainer();
  if (!c) return [];
  return [...c.el.querySelectorAll('button, input[type="range"]')]
    .filter(el => !el.hidden && el.getClientRects().length
      && getComputedStyle(el).display !== 'none'
      && getComputedStyle(el).visibility !== 'hidden');
});
{
  const st = document.createElement('style');
  st.id = 'pad-focus-style';
  st.textContent = '.pad-focus{outline:3px solid #ffbe46 !important;outline-offset:2px;}';
  document.head.appendChild(st);
}
window.addEventListener('gamepadconnected', e => {
  toast('Controller connected: ' + String(e.gamepad.id || '').slice(0, 40), 2.4);
});
window.addEventListener('gamepaddisconnected', () => {
  padPrevInput = null;
  if (state.mode === 'play') pauseGame();
  toast('Controller disconnected', 2.4);
});
function pollGamepad(dt) {
  const snap = padTracker.poll();
  if (!snap.connected) {
    if (padPrevInput) { // pad vanished mid-hold: release what it owned
      for (const k of ['left', 'right', 'gas', 'brake', 'ollie', 'use']) {
        if (padPrevInput[k]) input[k] = false;
      }
      if (padPrevInput.steer !== null) input.steer = null;
      padPrevInput = null;
    }
    return;
  }
  // The opaque load screen covers the already-open title menu: route A/X
  // to dismiss() (tap-to-start / retry; no-op while loading) and swallow
  // the rest, so no pad press activates Begin invisibly behind it. The
  // press edge is consumed here, so holding A through dismissal cannot
  // fall through to the menu on the next frame either.
  const loadGate = padLoadGate(loadScreen.state, snap.pressed);
  if (loadGate) {
    if (loadGate === 'dismiss') loadScreen.dismiss();
    return;
  }
  const driving = starterDriving || player.type === 'car'
    || player.type === 'pickup' || player.type === 'suv' || player.type === 'atv';
  const now = padToInput(snap, { driving });
  const menu = padMenuContainer();
  const mapOpen = !!(riskUi && riskUi.isOpen && riskUi.isOpen());
  const inMenu = !!menu || mapOpen;

  // Held merge: pad sets its fields; releasing only clears fields the pad
  // itself had set, so a held keyboard/touch input is never stomped.
  for (const k of ['left', 'right', 'gas', 'brake', 'ollie', 'use']) {
    if (now[k] && !inMenu && state.mode === 'play' && !buildMode) {
      input[k] = true; cancelEmote();
    } else if (padPrevInput && padPrevInput[k] && !now[k]) input[k] = false;
  }
  if (now.steer !== null && !inMenu && state.mode === 'play' && !buildMode) input.steer = now.steer;
  else if (padPrevInput && padPrevInput.steer !== null && now.steer === null) input.steer = null;
  padPrevInput = now;

  // Right stick camera (same clamps as drag-look).
  if (!inMenu && state.mode === 'play' && (now.cameraX || now.cameraY)) {
    camLook.yaw -= now.cameraX * 2.4 * dt;
    camLook.pitch = clamp(camLook.pitch + now.cameraY * 1.6 * dt, -0.12, 0.85);
  }

  const p = snap.pressed;
  // Menu / dialogue navigation.
  if (menu) {
    if (padMenuKey !== menu.key) { padMenuKey = menu.key; padMenuNav.reset(); }
    const wantY = (snap.held.dDown || snap.ly > 0.55) ? 1
      : (snap.held.dUp || snap.ly < -0.55) ? -1 : 0;
    const stepY = padNavRepeater.update(wantY, performance.now());
    if (stepY) padMenuNav.move(stepY);
    const wantX = (snap.held.dRight || snap.lx > 0.55) ? 1
      : (snap.held.dLeft || snap.lx < -0.55) ? -1 : 0;
    const stepX = padNavRepeaterX.update(wantX, performance.now());
    if (stepX && !padMenuNav.adjust(stepX)) padMenuNav.move(stepX);
    if (p.a || p.x) padMenuNav.activate();
    if (p.b) {
      if (menu.key === 'dialogue') {
        const close = [...menu.el.querySelectorAll('button')]
          .find(b => b.textContent === 'Walk away');
        if (close) close.click();
      } else if (menu.key === 'credits') {
        const close = document.getElementById('credits-close');
        if (close) close.click();
      } else if (menu.key === 'pause') resumeGame();
      else if (menu.key === 'build') exitBuildMode();
    }
    if (p.menu && menu.key === 'pause') resumeGame();
    return;
  }
  padMenuKey = '';
  if (mapOpen) {
    if (p.b || p.view || p.menu) riskUi.hide();
    return;
  }
  if (p.menu) {
    if (state.mode === 'play') pauseGame();
    else if (state.mode === 'paused') resumeGame();
    return;
  }
  if (state.mode !== 'play') {
    if (p.a && (state.mode === 'title' || state.mode === 'over')) {
      startRun(state.mode === 'title' ? true : state.timed,
               state.mode === 'title' ? true : (overSurvival || state.survival));
    }
    return;
  }
  if (p.view && riskUi) riskUi.toggle();
  if (buildMode) { if (p.b || p.lb) exitBuildMode(); return; }
  if (p.x) pressUse();
  if (p.b) toggleOnFoot();
  if (p.y || p.rb) { playerCycleWeapon(1); }
  if (p.lb) toggleBuildMode();
  if (p.rt && !driving && state.survival && weapons) {
    const doorHit = nearestBuildingDoorHere();
    const d = doorHit && doorHit.index != null ? doorBook.get(doorHit.index) : null;
    if (d && d.state === DOOR_BARRICADED && !d.broken) enterOrLeaveBuilding();
    else playerSwing();
  }
  if (p.ls) startEmote('EmoteWave');
  if (p.rs) togglePhotoMode();
}
if (window.__rsw) window.__rsw.gamepad = () => padTracker.current;

// The run: Play, free skate, pause, restart, and the end screen.
const onClick = (id, fn) => {
  const el = document.getElementById(id);
  if (el) el.addEventListener('click', fn);
};
onClick('survive-btn', () => startRun(true, true));
onClick('play-btn', () => startRun(true, false));
onClick('free-btn', () => startRun(false, false));
onClick('resume-btn', () => resumeGame());
// F6: "Move base here — archives your current lot" lives in the pause panel,
// never on the health bar, and never on the home lot.
function syncPauseBaseBtn() {
  const btn = document.getElementById('move-base-btn');
  if (!btn) return;
  let opt = { show: false, text: '' };
  try {
    opt = (state.survival && baseBuildUi && baseBuildUi.getMoveOption)
      ? baseBuildUi.getMoveOption() : { show: false, text: '' };
  } catch (e) { opt = { show: false, text: '' }; }
  btn.hidden = !opt.show;
  if (opt.show) btn.textContent = opt.text;
}
onClick('move-base-btn', () => {
  if (!baseBuildUi || !baseBuildUi.moveBaseHere) return;
  if (baseBuildUi.moveBaseHere()) { syncPauseBaseBtn(); resumeGame(); }
});
onClick('restart-btn', () => startRun(state.timed, state.survival));
onClick('again-btn', () => startRun(state.timed, overSurvival || state.survival));
onClick('over-free-btn', () => startRun(false, false));
onClick('quit-btn', () => quitToTitle());
onClick('over-quit-btn', () => quitToTitle());
onClick('mute-btn', () => toggleMute()); // touch path for M (pause panel)
{
  const vol = document.getElementById('vol-slider');
  if (vol) vol.addEventListener('input', () => setAudioVolume(vol.value));
  const mus = document.getElementById('music-slider');
  if (mus) mus.addEventListener('input', () => setMusicVolume(mus.value));
}
// Story panel (pause): Ruth's letter always readable; Nathan's radio choice
// appears here once the sedan runs (Postage Due). Choice never soft-locks.
function renderStoryPanel() {
  const panel = document.getElementById('story-panel');
  const btn = document.getElementById('story-btn');
  if (!panel) return;
  if (btn) btn.textContent = storyState.nathanContact === 'pending' ? 'Bag radio — answer Nathan'
    : 'Ruth\u2019s letter';
  panel.textContent = '';
  const crest = document.createElement('span');
  crest.className = 'crest'; crest.innerHTML = CREST_SVG;
  panel.appendChild(crest);
  const h = document.createElement('h2'); h.textContent = RUTH_LETTER.title;
  panel.appendChild(h);
  for (const line of RUTH_LETTER.lines) {
    const el = document.createElement('p'); el.textContent = line; panel.appendChild(el);
  }
  // F3 (E2): the Radio log. Day 1 shows the Day 3 call as a locked line.
  for (const e of radioLog(storyState, raidDayNow())) {
    const el = document.createElement('p');
    el.className = 'story-radio-line'; el.dataset.radioStatus = e.status; el.dataset.radioId = e.id;
    el.textContent = 'BAG RADIO \u2014 ' + e.label + (e.status === 'locked' ? ' \u00b7 Locked \u2014 Day ' + e.day : e.status === 'live' ? ' \u00b7 on air' : ' \u00b7 heard');
    panel.appendChild(el);
  }

  if (storyState.nathanContact === 'pending') {
    const ask = document.createElement('p');
    const held = document.createElement('p');
    held.textContent = ELI_HOLDS_BACK; panel.appendChild(held);
    ask.textContent = 'The bag radio crackles. A man\u2019s voice: \u201cTransmitter\u2019s nearly live. Who\u2019s out there?\u201d How much does Eli tell him?';
    panel.appendChild(ask);
    for (const c of NATHAN_CHOICES) {
      const b = document.createElement('button');
      b.textContent = c.label; b.dataset.storyChoice = c.id;
      b.addEventListener('click', () => {
        const r = applyNathanChoice(storyState, c.id);
        storyState = r.state; persistStory();
        if (r.choice) noteLedger('choice:nathan-radio:' + c.id, choiceLedgerText('nathan-radio', r.choice));
        renderStoryPanel();
        if (r.choice && survival && survival.hud) survival.hud.toast(r.choice.reply, 6);
      });
      panel.appendChild(b);
    }
  } else if (storyState.nathanContact === 'done') {
    const done = document.createElement('p');
    const c = NATHAN_CHOICES.find((x) => x.id === storyState.toldNathan);
    done.textContent = c ? c.reply : '';
    panel.appendChild(done);
  }
}
onClick('story-btn', () => {
  const panel = document.getElementById('story-panel');
  if (!panel) return;
  const opening = !panel.classList.contains('open');
  panel.classList.toggle('open', opening);
  if (opening) {
    if (!storyState.letterRead) { storyState = markLetterRead(storyState); persistStory(); }
    if (storyState.nathanContact === 'pending') playActionClip('UseRadio', { once: false, hold: 1.6 });
    else playActionClip('ReadNote', { once: false, hold: 1.6 });
    renderStoryPanel();
  }
});
if (window.__rsw) {
  window.__rsw.lateWorld = () => ({ late: midLateArcs.getState().late, sealsVisible: lateWorld.seals.filter(g => g.visible).length, roadblock: !!(lateWorld.roadblock && lateWorld.roadblock.visible), notice: !!(lateWorld.notice && lateWorld.notice.visible), posters: lateWorld.posters.filter(g => g.visible).length, signs: lateWorld.signs.filter(g => g.visible).length, ledger: !!(lateWorld.ledger && lateWorld.ledger.visible), pikeVisible: !!(earlyPike && earlyPike.visible) }); window.__rsw.lateChoiceCard = () => lateChoiceCard(midLateArcs.getState(), midLateWorldCtx()); window.__rsw.storyState = () => ({ ...storyState }); window.__rsw.samWorld = () => ({ mid: midLateArcs.getState().mid, outcome: samOutcome(midLateArcs.getState()), presence: samPresence(midLateArcs.getState()), search: shepherdSearch(midLateArcs.getState()), shepherdsVisible: earlyShepherds.filter(f => f.visible).length, samVisible: !!(earlySam && earlySam.visible), tracks: !!(samWorld.tracks && samWorld.tracks.visible), gate: SAM_GATE, defense: samWorld.lastDefense, clues: SAM_CLUES, searchT: samWorld.searchT }); window.__rsw.earlyStoryAction = earlyStoryAction; window.__rsw.openNpcDialogue=openNpcDialogue; window.__rsw.npcDialogueOpen=()=>npcDialogueOpen; window.__rsw.earlyWorld=()=>({stage:storyState.early,hunter:{...hunterPos},marker:!!(earlyMarker&&earlyMarker.visible),hunterVisible:!!(earlyHunter&&earlyHunter.visible),hallows:hallowFight.filter(e=>e.hp>0).length,nathan:!!(earlyNathan&&earlyNathan.visible),della:!!(earlyDella&&earlyDella.visible),lights:!!(earlyTownLights&&earlyTownLights.visible),watcher:!!(earlyWatcher&&earlyWatcher.visible),power:!!storyState.powerRestored,council:earlyCouncil.filter(f=>f.visible).length});
  window.__rsw.openStoryPanel = () => {
    // Slice 1: on the phone HUD the Radio button opens the in-game letter
    // sheet (full Ruth letter + replay of the first "help" call).
    if (state.mode === 'play' && state.survival && survival && survival.hud && survival.hud.letter) {
      if (storyCardOpen()) return;
      openLetterCard();
      return;
    }
    const b = document.getElementById('story-btn');
    const panel = document.getElementById('story-panel');
    if (panel && !panel.classList.contains('open') && b) b.click();
    else renderStoryPanel();
  };
  window.__rsw.openArrivalCard = () => openArrivalCard();
  window.__rsw.replayRadioCall = () => replayRadioCall();
  window.__rsw.radioLog = () => radioLog(storyState, raidDayNow());
  window.__rsw.earlyScenes = () => ({ stage: storyState.early, radio: radioLog(storyState, raidDayNow()),
    edgeHallow:{ visible: !!(edgeHallow&&edgeHallow.visible), turning: edgeHallowTurnT>0 },
    hideSpot:{ visible: !!(earlyHideSpot&&earlyHideSpot.visible) },
    hunterCone:{ visible: !!(hunterCone&&hunterCone.visible) },
    patrol:{ visible: !!(earlyPatrol&&earlyPatrol.visible), clock: patrolClock, spotT: patrolSpotT, pose: patrolPose(patrolClock) },
    watcher:{ visible: !!(earlyWatcher&&earlyWatcher.visible), day: watcherDay, t: watcherT },
    hollow: hollowHud({ hallows: hallowFight.filter(e=>e.hp>0).length, folk: townFolk }),
    townFolk: townFolk.map(t=>({hp:t.hp, visible:!!(t.fig&&t.fig.visible)})),
    repair: repairCost(repairStockNow()), repairLabel: repairCostLabel(repairStockNow()),
    yard: { barricaded: homeBarricaded(), lit: homeLit(), next: (yardBuildNext({barricaded:homeBarricaded(),lit:homeLit()})||{}).id||null },
    buildHint: !!(buildHintUntil&&performance.now()<buildHintUntil&&document.getElementById('build-btn')&&document.getElementById('build-btn').classList.contains('sh-hint-pulse')),
    readSign: earlyReadSign, readBait: earlyReadBait });
  window.__rsw.weekHud = () => weekCounter(storyState, raidDayNow());
  window.__rsw.syncWeekHud = () => { lastWeekHudKey=''; syncWeekHud(); return window.__rsw.weekHud(); };
  window.__rsw.tryHunterGunshot = () => tryHunterGunshot();
  window.__rsw.showHelpCard = (ev) => showRadioCallCard(ev || 'help1');
  window.__rsw.closeStoryCards = () => { if (survival && survival.hud && survival.hud.closeCards) survival.hud.closeCards(); };
}
if (pauseBtn) pauseBtn.addEventListener('click', () => {
  if (state.mode === 'play') pauseGame();
  else if (state.mode === 'paused') resumeGame();
});
// Leaving the app pauses the run: the clock never runs off screen.
document.addEventListener('visibilitychange', () => {
  if (document.hidden && state.mode === 'play') pauseGame();
  else if (!document.hidden && gameAudio) gameAudio.resume();
});

// Drag to look round the player, wheel/pinch to zoom (also in photo mode).
const camLook = { yaw: 0, pitch: 0.18, zoom: 1 };
let dragAt = null;
let buildTap = null;
const activePointers = new Map();
let pinchD = 0;
canvas.addEventListener('pointerdown', e => {
  if (baseBuildUi && baseBuildUi.capturesPointer()) return;
  activePointers.set(e.pointerId, { x: e.clientX, y: e.clientY });
  if (activePointers.size === 2) {
    const [a, b] = [...activePointers.values()];
    pinchD = Math.hypot(a.x - b.x, a.y - b.y);
    dragAt = null;
    buildTap = null; // pinch wins over a pending build tap
  } else {
    dragAt = { x: e.clientX, y: e.clientY, button: e.button || 0 };
    buildTap = buildMode ? { id: e.pointerId, x: e.clientX, y: e.clientY, t: performance.now(), button: e.button || 0 } : null;
  }
  canvas.setPointerCapture(e.pointerId);
  if (hint) hint.style.opacity = '0';
});
canvas.addEventListener('pointermove', e => {
  if (baseBuildUi && baseBuildUi.capturesPointer()) return;
  if (activePointers.has(e.pointerId)) {
    activePointers.set(e.pointerId, { x: e.clientX, y: e.clientY });
  }
  if (activePointers.size === 2) {
    const [a, b] = [...activePointers.values()];
    const d = Math.hypot(a.x - b.x, a.y - b.y);
    if (pinchD > 0 && d > 0) camLook.zoom = clamp(camLook.zoom * pinchD / d, 0.7, 1.6);
    pinchD = d;
    return;
  }
  if (buildMode && base && e.pointerType === 'mouse' && activePointers.size === 0) {
    const gp = aimGroundPoint(e.clientX, e.clientY);
    if (gp) base.setGhostWorld(gp.x, gp.y);
    return;
  }
  if (!dragAt) return;
  if (buildMode && dragAt.button !== 2 && base) {
    // Build mode: single-pointer drag aims the ghost; orbit only on right-drag.
    const gp = aimGroundPoint(e.clientX, e.clientY);
    if (gp) base.setGhostWorld(gp.x, gp.y);
    dragAt.x = e.clientX; dragAt.y = e.clientY;
    return;
  }
  camLook.yaw -= (e.clientX - dragAt.x) * 0.005;
  camLook.pitch = clamp(camLook.pitch + (e.clientY - dragAt.y) * 0.0032, -0.12, 0.85);
  dragAt = { x: e.clientX, y: e.clientY, button: dragAt.button };
});
const endPointer = e => {
  if (baseBuildUi && baseBuildUi.capturesPointer()) return;
  if (buildMode && buildTap && e.pointerId === buildTap.id && activePointers.size === 1 && buildTap.button !== 2) {
    const dx = e.clientX - buildTap.x, dy = e.clientY - buildTap.y;
    if (dx * dx + dy * dy <= 100 && performance.now() - buildTap.t <= 350) {
      const gp = aimGroundPoint(e.clientX, e.clientY);
      if (gp && base) {
        if (base.getGhostType()) basePlaceAt(gp.x, gp.y);
        else {
          const was = base.getSelected();
          const sel = base.selectAt(gp.x, gp.y);
          if (sel && sel.type === 'gate' && was && was.index === sel.index) toggleGateAt(gp.x, gp.y);
          else if (sel && sel.type === 'gate') toast('Gate: tap again to ' + (isGateOpen(sel) ? 'close' : 'open'), 1.7);
          else if (!sel && was && base.moveSelectedTo) {
            // Re-select the piece we were holding, then move it to the tap.
            const again = base.listPieces().find((p) => p.index === was.index);
            if (again) {
              const fp = base.footprint(again.type, again.cell, again.rot) || {};
              base.selectAt(fp.cx, fp.cy);
              let mx = gp.x, my = gp.y;
              if (baseHouse && typeof baseHouse.snapAnchor === 'function') {
                const snap = baseHouse.snapAnchor(again.type, mx, my, again.rot);
                if (snap) { mx = snap.x; my = snap.y; }
              }
              const moved = base.moveSelectedTo(mx, my);
              if (moved && moved.ok) { rebuildBaseColliders(); toast('Moved ' + again.type, 1.4); sound('build-place'); }
            }
          }
          refreshPalette();
        }
      }
    }
    buildTap = null;
  }
  activePointers.delete(e.pointerId);
  pinchD = 0;
  const rest = [...activePointers.values()][0];
  dragAt = rest ? { x: rest.x, y: rest.y } : null;
};
canvas.addEventListener('pointerup', endPointer);
canvas.addEventListener('pointercancel', endPointer);
canvas.addEventListener('wheel', e => {
  e.preventDefault();
  camLook.zoom = clamp(camLook.zoom * (1 + e.deltaY * 0.0012), 0.7, 1.6);
}, { passive: false });

// ------------------------------------------------- photo mode + time of day --
// UI built from JS (index.html untouched), like the minimap. F / the camera
// button toggles photo mode: a body class hides every HUD overlay, leaving
// only the camera button (exit) and Save shot; drag-orbit and wheel/pinch
// zoom above keep working. T / the sun button cycles Dawn/Noon/Golden/Dusk;
// Noon is the shipped default look, the rest stay clearly readable.
// Slice 1 grade table (visual_grade.js) is the single source for TOD,
// daynight, sky and post: desaturated/cooler/darker, warmth = safety.
const TOD_PRESETS = {
  Dawn: GRADE_BY_NAME.Dawn, Noon: GRADE_BY_NAME.Noon,
  Golden: GRADE_BY_NAME.Golden, Dusk: GRADE_BY_NAME.Dusk,
  Night: GRADE_BY_NAME.Night,
};
const TOD_ORDER = ['Dawn', 'Noon', 'Golden', 'Dusk', 'Night'];
let todIdx = 1; // Noon, the default
let photoMode = false;

const photoStyle = document.createElement('style');
photoStyle.textContent =
  'body.photo-mode #hud, body.photo-mode #hud-combo, body.photo-mode #spot-hint,' +
  'body.photo-mode #toast, body.photo-mode #hint, body.photo-mode #credit,' +
  'body.photo-mode #cmp-info, body.photo-mode #pad, body.photo-mode #minimap,' +
  'body.photo-mode #title, body.photo-mode #pause, body.photo-mode #over,' +
  'body.photo-mode #credits, body.photo-mode #pause-btn,' +
  'body.photo-mode #tod-btn, body.photo-mode #build-btn,' +
  'body.photo-mode #build-palette { display: none !important; }' +
  '#save-shot-btn { display: none; }' +
  'body.photo-mode #save-shot-btn { display: block; }' +
  // Never let the photo Save button float over a pause/result/credits panel.
  'body:has(.overlay.open) #save-shot-btn { display: none !important; }';
document.head.appendChild(photoStyle);

function cornerButton(id, text, right, label) {
  const b = document.createElement('button');
  b.id = id;
  b.textContent = text;
  b.setAttribute('aria-label', label);
  // Below the pause row: the HUD score/time block owns the top-right corner.
  b.style.cssText = 'position:fixed;top:calc(62px + env(safe-area-inset-top,0px));right:calc(' + right + 'px + env(safe-area-inset-right,0px));width:44px;height:44px;' +
    'border-radius:22px;font-size:20px;z-index:7;';
  document.body.appendChild(b);
  return b;
}
const photoBtn = cornerButton('photo-btn', '📷', 60, 'Photo mode (F)');
const todBtn = cornerButton('tod-btn', '☀️', 112, 'Time of day (T)');
const noirBtn = cornerButton('noir-btn', '◐', 164, 'Noir ink look');
noirBtn.style.right = 'auto';
noirBtn.style.left = 'calc(12px + env(safe-area-inset-left,0px))';
noirBtn.style.top = 'calc(118px + env(safe-area-inset-top,0px))';
function refreshNoirBtn() {
  const on = !!(post && post.isNoir && post.isNoir());
  noirBtn.classList.toggle('on', on);
  noirBtn.setAttribute('aria-pressed', String(on));
  noirBtn.title = 'Noir ink: ' + (on ? 'on' : 'off');
}
noirBtn.addEventListener('click', () => {
  if (!post || !post.toggle) return;
  const on = post.toggle();
  refreshNoirBtn();
  toast(on ? 'Noir ink on' : 'Noir ink off', 1.6);
});
refreshNoirBtn();
const gbBtn = cornerButton('gb-btn', '▣', 164, 'Graphic Black VFX');
gbBtn.style.right = 'auto';
gbBtn.style.left = 'calc(12px + env(safe-area-inset-left,0px))';
gbBtn.style.top = 'calc(170px + env(safe-area-inset-top,0px))';
function refreshGbBtn() {
  const level = graphicBlack && graphicBlack.getLevel ? graphicBlack.getLevel() : 'full';
  gbBtn.classList.toggle('on', level !== 'off');
  gbBtn.setAttribute('aria-pressed', String(level !== 'off'));
  gbBtn.title = 'Graphic Black: ' + level;
  gbBtn.textContent = level === 'off' ? '▢' : (level === 'low' ? '▤' : '▣');
}
gbBtn.addEventListener('click', () => {
  if (!graphicBlack || !graphicBlack.cycle) return;
  const level = graphicBlack.cycle();
  refreshGbBtn();
  toast('Graphic Black: ' + level, 1.6);
});
refreshGbBtn();
const saveBtn = document.createElement('button');
saveBtn.id = 'save-shot-btn';
saveBtn.textContent = 'Save shot';
saveBtn.setAttribute('aria-label', 'Save shot');
saveBtn.style.cssText = 'position:fixed;left:50%;bottom:calc(26px + env(safe-area-inset-bottom,0px));transform:translateX(-50%);' +
  'height:44px;padding:0 18px;font-size:15px;z-index:9;';
document.body.appendChild(saveBtn);

// ------------------------------------------------------------- build mode --
// Overlay flag inside free-skate play (docs/SURVIVAL_SHELL_DESIGN.md §1):
// never a state.mode, never in timed runs or survival (Phase A/C scope).
// Inventory lives shell-side (rsw.inventory.v1); the module only places
// ghosts. Deduct/refund key off tryPlace/remove RETURN values (§3).
let base = null, baseReady = false, buildMode = false;
let baseBuildUi = null, houseKit = null;
let baseHouse = null, roadRouter = null, blueprintMarkers = null;

// Guide route through the entrance gap: the road polyline clips the corner of
// the quarantine barrier by 8 cm. Add the gap centre as a waypoint so the
// arrow and route pass straight through the 1.2 m opening.
function entranceGapPoint(entrance) {
  const cols = (entrance && entrance.colliders) || [];
  let barrierSouth = Infinity, carNorth = -Infinity, bx = null;
  for (const c of cols) {
    const pts = c && c.pts;
    if (!pts || pts.length < 4) continue;
    let minx = Infinity, maxx = -Infinity, miny = Infinity, maxy = -Infinity;
    for (const p of pts) {
      if (p[0] < minx) minx = p[0];
      if (p[0] > maxx) maxx = p[0];
      if (p[1] < miny) miny = p[1];
      if (p[1] > maxy) maxy = p[1];
    }
    const w = maxx - minx, h = maxy - miny;
    if (w > 0.6 && w < 1.2 && h > 2.6 && h < 3.4) {
      if (miny < barrierSouth) { barrierSouth = miny; bx = (minx + maxx) / 2; }
    } else if (w > 1.6 && w < 2.2 && h > 4.2 && h < 5.0) {
      if (maxy > carNorth) carNorth = maxy;
    }
  }
  if (bx === null || !Number.isFinite(barrierSouth) || !Number.isFinite(carNorth)
      || barrierSouth <= carNorth) return null;
  return { x: bx, y: (barrierSouth + carNorth) / 2 };
}

function routeThroughEntranceGap(route, entrance, from, to) {
  if (!route || !Array.isArray(route.path) || route.path.length < 2) return route;
  const gap = entranceGapPoint(entrance);
  if (!gap) return route;
  const path = route.path;
  let bestJ = -1, bestD = Infinity;
  for (let i = 1; i < path.length; i++) {
    const a = path[i - 1], b = path[i];
    const ex = b.x - a.x, ey = b.y - a.y;
    const l2 = ex * ex + ey * ey || 1e-9;
    const t = clamp(((gap.x - a.x) * ex + (gap.y - a.y) * ey) / l2, 0, 1);
    const d = Math.hypot(gap.x - (a.x + ex * t), gap.y - (a.y + ey * t));
    if (d < bestD) { bestD = d; bestJ = i; }
  }
  if (bestD > 1.2 || bestJ < 0) return route;
  const a = path[bestJ - 1], b = path[bestJ];
  if (Math.hypot(a.x - gap.x, a.y - gap.y) < 0.12
      || Math.hypot(b.x - gap.x, b.y - gap.y) < 0.12) return route;
  const newPath = path.slice(0, bestJ).concat([{ x: gap.x, y: gap.y }], path.slice(bestJ));
  let distance = 0;
  for (let i = 1; i < newPath.length; i++) {
    distance += Math.hypot(newPath[i].x - newPath[i - 1].x, newPath[i].y - newPath[i - 1].y);
  }
  const targetDist = Math.hypot(to.x - from.x, to.y - from.y);
  let next = { x: to.x, y: to.y };
  if (targetDist > 3) {
    for (let i = 0; i < newPath.length; i++) {
      const p = newPath[i];
      if (Math.hypot(p.x - from.x, p.y - from.y) <= 4.0) continue;
      const lastStub = i === newPath.length - 2
        && Math.hypot(newPath[newPath.length - 1].x - to.x, newPath[newPath.length - 1].y - to.y) < 0.05;
      if (!(lastStub && targetDist < Math.hypot(to.x - p.x, to.y - p.y))) next = p;
      break;
    }
  }
  return Object.assign({}, route, { path: newPath, distance, next });
}
let baseUndoStack = [];
let baseHistoryBusy = false;
let lootDirector = null, lootDirectorReady = false;
let siegeDirector = null, siegeDirectorReady = false;
let riskMap = null, riskMapReady = false, riskUi = null, riskBtn = null;
let fieldKit = null, kitBtn = null, lastFieldKitUpdate = 0;
let roofAccessGroup = null, trapGroup = null;
const roofAccessSpots = [];
const trapVisuals = new Map();
let goalStrip = null, onboarding = null, buildSfx = null, lastRiskUiUpdate = 0, lastGoalKey = '';
const hazardTelegraph = createHazardTelegraph(); // warn-before-damage state per POI
const INV_KEY = 'rsw.inventory.v1';
let inventory = { wood: 10, metal: 2, cloth: 6, parts: 0, food: 0, water: 0, fuel: 0, junk: 0, chits: 0 }; // starting kit (D4)
// Phase D tail (§5): autosave indicator state. Only verified outcomes are
// reported: wrappers set it from the same D6 storage-failure delta that
// gates charging (plus the wallet save result), never optimistically — a
// failed save must read "Not saved", and the failure toast already fired.
let lastSaveOk = null; // null = no verified save outcome yet this session
let saveLineEl = null;
function noteSaveOutcome(ok) {
  lastSaveOk = !!ok;
  if (saveLineEl) {
    saveLineEl.textContent = ok ? 'Saved ✓' : '✗ Not saved — storage unavailable';
    saveLineEl.style.color = ok ? '#9db8a4' : '#e08a7a';
  }
}
let lastProfileFailAt = 0;
function syncBaseToProfile() {
  if (!base || !baseReady || typeof base.serialize !== 'function') return;
  try {
    const b = base.serialize();
    const pb = survivalProfile.base;
    pb.version = 2;
    pb.siteId = b.siteId;
    pb.wild = !!b.wild;
    pb.pieces = b.pieces;
    pb.hearth = b.hearth || null;
  } catch (e) { /* keep last good base slice */ }
}
function storageSiteId() {
  try {
    const claimed = claimedBaseId();
    if (claimed) return claimed;
  } catch (e) { /* base UI not up yet */ }
  try {
    if (base && base.getSite && base.getSite()) return base.getSite().id;
  } catch (e) { /* keep profile site */ }
  return survivalProfile.base.siteId || null;
}
function syncLootHaulToProfile() {
  try {
    if (storageLootReady && survival && survival.loot
        && typeof survival.loot.inventory === 'function') {
      const h = survival.loot.inventory() || {};
      const items = {};
      for (const k of RESOURCE_IDS) items[k] = Math.max(0, Math.round(Number(h[k]) || 0));
      storageState = { ...storageState, backpack: { ...storageState.backpack, items } };
    }
    const haul = {};
    for (const k of ['wood', 'metal', 'cloth', 'parts', 'food', 'water', 'fuel', 'junk']) {
      haul[k] = Math.max(0, Math.round(Number(storageState.backpack.items[k]) || 0));
    }
    survivalProfile.haul = haul;
    survivalProfile.storage = serializeStorageWiring(storageState);
    const siteId = storageSiteId();
    if (siteId && storageState.cratesBySite[siteId]) {
      if (!survivalProfile.base.stash) survivalProfile.base.stash = {};
      survivalProfile.base.stash[siteId] = crateBankItems(storageState.cratesBySite[siteId]);
    }
  } catch (e) { /* keep last storage slice */ }
}
// Mirror the authoritative backpack into the scavenge haul after a
// transfer (deposit/withdraw/trunk/pack upgrade), preserving empties.
function mirrorBackpackToLoot() {
  if (!survival || !survival.loot) return;
  try {
    const empties = survival.loot.serialize().empty;
    const inv = {};
    for (const k of ['wood', 'metal', 'cloth', 'parts', 'food', 'water', 'fuel', 'junk']) {
      inv[k] = Math.max(0, Math.round(Number(storageState.backpack.items[k]) || 0));
    }
    survival.loot.load({ inventory: inv, empty: empties });
    lastHaulSeen = survival.loot.inventory();
    storageLootReady = true;
  } catch (e) { /* haul mirror is best effort; storageState is truth */ }
}
function intactStashCount() {
  if (!base || !base.listPieces) return 0;
  try { return base.listPieces().filter((p) => p.type === 'stash' && p.hp > 0).length; }
  catch (e) { return 0; }
}
function syncStorageCrates() {
  const siteId = storageSiteId();
  if (!siteId || !base || !baseReady) return false;
  const r = reconcileCrates(storageState, siteId, intactStashCount());
  if (!r.changed) return false;
  storageState = r.state;
  if (itemsTotal(r.spilled) > 0) {
    mirrorBackpackToLoot();
    const line = storageState.lastCue || 'Crate lost — haul spilled into your pack';
    toast(line, 2.6);
    if (survival && survival.hud) survival.hud.toast(line, 2.6);
  }
  saveProfileNow();
  refreshPalette();
  return true;
}
function saveProfileNow() {
  syncBaseToProfile();
  syncLootHaulToProfile();
  if (lootDirector && lootDirectorReady) {
    try { survivalProfile.loot = lootDirector.serialize(); } catch (e) { /* keep last loot */ }
  }
  if (siegeDirector && siegeDirectorReady) {
    try { survivalProfile.siege = siegeDirector.serialize(); } catch (e) { /* keep last siege */ }
  }
  if (riskMap && riskMapReady) {
    try { survivalProfile.risk = riskMap.serialize(); } catch (e) { /* keep last risk */ }
  }
  const r = saveProfile(survivalProfile, { storage: profileStore });
  if (r && r.ok === false) {
    noteSaveOutcome(false);
    const now = performance.now();
    if (now - lastProfileFailAt > 2500) {
      lastProfileFailAt = now;
      const msg = r.message || 'Save failed: storage is unavailable';
      try { toast(msg, 3); } catch (e) {}
      try { if (survival && survival.hud) survival.hud.toast(msg, 3); } catch (e) {}
    }
    return false;
  }
  return true;
}
function saveInventory() {
  for (const k of RESOURCE_IDS) survivalProfile.wallet[k] = Math.max(0, Math.round(Number(inventory[k]) || 0));
  const ok = saveProfileNow();
  if (!ok) noteSaveOutcome(false);
  return ok;
}
function loadInventory() {
  const w = survivalProfile.wallet || {};
  for (const k of RESOURCE_IDS) inventory[k] = Math.max(0, Math.round(Number(w[k]) || 0));
}
// The build UI and stash helpers expect localStorage-like objects. Map their
// legacy keys onto the v2 profile so only survival_save.js writes storage.
const profileStorageShim = {
  getItem(key) {
    try {
      if (key === 'rsw.base.claim.v1') {
        // B2: only a real claim (claimSiteId) is reported. The legacy
        // lee-st-house default base.siteId is not a claim.
        const claim = claimRecordFromProfile(survivalProfile);
        return claim ? JSON.stringify(claim) : null;
      }
      if (key === 'rsw.base.v1') return JSON.stringify(survivalProfile.base || null);
      if (key === 'rsw.base.stash.v1') {
        return JSON.stringify({ version: 1, sites: survivalProfile.base.stash || {} });
      }
      if (key === INV_KEY) {
        const w = { version: 1 };
        for (const k of RESOURCE_IDS) w[k] = survivalProfile.wallet[k] || 0;
        return JSON.stringify(w);
      }
      return profileStore ? profileStore.getItem(key) : null;
    } catch (e) { return null; }
  },
  setItem(key, value) {
    try {
      if (key === 'rsw.base.claim.v1') {
        const p = typeof value === 'string' ? JSON.parse(value) : value;
        if (p && typeof p.siteId === 'string' && p.siteId) {
          survivalProfile.base.siteId = p.siteId;
          survivalProfile.base.claimSiteId = p.siteId;
          saveProfileNow();
        }
        return;
      }
      if (key === 'rsw.base.stash.v1') {
        const p = typeof value === 'string' ? JSON.parse(value) : value;
        if (p && p.sites && typeof p.sites === 'object') {
          const next = {};
          for (const [id, val] of Object.entries(p.sites)) {
            const out = {};
            for (const rk of RESOURCE_IDS) out[rk] = Math.max(0, Math.round(Number(val && val[rk]) || 0));
            next[id] = out;
          }
          survivalProfile.base.stash = next;
          saveProfileNow();
        }
        return;
      }
      if (key === INV_KEY) {
        const p = typeof value === 'string' ? JSON.parse(value) : value;
        if (p && typeof p === 'object') {
          for (const rk of RESOURCE_IDS) {
            if (p[rk] !== undefined) survivalProfile.wallet[rk] = Math.max(0, Math.round(Number(p[rk]) || 0));
          }
          saveProfileNow();
        }
        return;
      }
      if (key === 'rsw.base.v1' || key === 'rsw.survival.v1' || key === 'rsw.base.sites.v1' || key === 'rsw.base.gates.v1') return;
      if (profileStore) profileStore.setItem(key, value);
    } catch (e) { /* storage failures surface through saveProfileNow callers */ }
  },
  removeItem(key) {
    try { if (profileStore) profileStore.removeItem(key); } catch (e) { /* ignore */ }
  },
};
// Pull base_build's claim state from the profile before its controller boots.
try {
  if (!survivalProfile.base.siteId) survivalProfile.base.siteId = HOME_1205_SITE_ID;
} catch (e) { /* default profile already has a site */ }
const SURV_KEY = 'rsw.survival.v1';
// Phase E2 (SURVIVAL_E2_SPEC §4): {version:1, day, emptied:[nodeIndex...]} —
// day-locks scavenge respawn (T2) and persists the dawn-incremented day.
// Phase E3a (§1.1): additive lastReport on the same v1 key (no bump) so the
// dawn report survives reload; old v1 saves without it load as null.
// Objective day-gating (§2.3): additive objIndex (banked chain steps) likewise.
// Missing/corrupt store -> {day: current, emptied: [], lastReport: null}.
function sanitizeSurvivalReport(r) {
  if (!r || typeof r !== 'object') return null;
  const day = Math.round(Number(r.day));
  if (!Number.isFinite(day) || day < 1) return null;
  if (!Array.isArray(r.lines)) return null;
  const lines = r.lines.filter(s => typeof s === 'string').map(s => s.slice(0, 500)).slice(0, 50);
  const num = v => { const n = Number(v); return Number.isFinite(n) ? Math.max(0, n) : 0; };
  const damaged = (Array.isArray(r.damaged) ? r.damaged : []).map(e => {
    if (!e || typeof e !== 'object') return null;
    const index = Math.round(Number(e.index));
    if (!Number.isFinite(index) || index < 0) return null;
    return {
      index, type: String(e.type || ''), label: String(e.label || e.type || '').slice(0, 80),
      amount: num(e.amount), hp: num(e.hp), maxHp: num(e.maxHp),
      tier: Math.max(1, Math.min(5, Math.round(Number(e.tier) || 1))), destroyed: !!e.destroyed,
    };
  }).filter(Boolean);
  let stolen = null;
  if (r.stolen && typeof r.stolen === 'object' && RESOURCE_IDS.includes(r.stolen.res)) {
    stolen = { res: r.stolen.res, amount: Math.round(num(r.stolen.amount)) };
    if (r.stolen.notSaved) stolen.notSaved = true;
  }
  return {
    ok: r.ok !== false,
    reason: typeof r.reason === 'string' && r.reason ? r.reason.slice(0, 32) : 'raid',
    day, forced: !!r.forced, damaged, stolen, lines,
  };
}
// Objective-chain progress (OBJECTIVES_DAYGATING_SPEC §2.3): banked step
// index 0..3 (chain length today; restore clamps to the live step list).
// Absent/corrupt -> 0: the chain restarts, day/emptied/lastReport intact.
function sanitizeObjIndex(v) {
  const n = Math.round(Number(v));
  return Number.isFinite(n) ? Math.max(0, Math.min(3, n)) : 0;
}
function loadSurvivalStore() {
  const p = survivalProfile;
  const lastReport = sanitizeSurvivalReport(p.survival && p.survival.lastReport);
  return {
    version: 1,
    day: Math.max(1, Math.round(Number(p.day)) || 1),
    emptied: [],
    lastReport,
    objIndex: sanitizeObjIndex(p.survival && p.survival.objIndex),
  };
}
// Patch-style save into the v2 profile. Typed loot places refill by director
// state, so the old emptied-index array is no longer stored.
function saveSurvivalStore(patch) {
  const p = survivalProfile;
  if (patch && typeof patch === 'object') {
    if ('day' in patch) p.day = Math.max(1, Math.round(Number(patch.day)) || 1);
    if ('lastReport' in patch) {
      const r = sanitizeSurvivalReport(patch.lastReport);
      p.survival.lastReport = r;
      if (siegeDirector && siegeDirectorReady) {
        try {
          const sr = siegeDirector.makeReport ? siegeDirector.makeReport(r) : r;
          p.siege.lastReport = sr || r;
        } catch (e) { p.siege.lastReport = r; }
      }
    }
    if ('objIndex' in patch) p.survival.objIndex = sanitizeObjIndex(patch.objIndex);
  }
  const ok = saveProfileNow();
  if (!ok) noteSaveOutcome(false);
  return ok;
}
function grantResources(res) {
  for (const [k, v] of Object.entries(res || {})) inventory[k] = (inventory[k] || 0) + v;
  const ok = saveInventory();
  refreshPalette();
  return ok;
}
// D6 (design §3 hazard): the module saves BEFORE emitting ok, so a placement
// can report ok while its save failed (storage quota/private mode). Track
// storage-error messages seen during a place/remove call: if the counter
// moved, the piece did not persist — never charge for it, and never refund
// a removal that may resurrect on reload.
let baseStorageFailures = 0;
let lastHaulSeen = null;
// Storage wiring: loot stays in the backpack (capacity-gated in
// scavenge.js via lootGate). No instant haul->wallet conversion and no
// auto fuel pour: banking happens at a crate, pouring at the trunk.
// This sync only reports the pickup, tracks the banked score and saves.
function syncHaulToInventory() {
  if (!survival) return;
  const loot = survival.loot;
  const cur = loot.inventory();
  const found = loot.takeFound ? loot.takeFound() : null;
  const hadDelta = !!lastHaulSeen && Object.keys(cur).some(k => (cur[k] || 0) !== (lastHaulSeen[k] || 0));
  if (lastHaulSeen && (hadDelta || (found && found.lockpick))) {
    const bits = [];
    for (const k of Object.keys(cur)) {
      const d = (cur[k] || 0) - (lastHaulSeen[k] || 0);
      if (d > 0) bits.push(d + ' ' + k);
    }
    if (found && found.lockpick) {
      setLockpickTotal(lockpickTotal() + found.lockpick);
      bits.push(found.lockpick + ' lockpick');
    }
    if (bits.length) {
      survival.banked = (survival.banked || 0)
        + bits.reduce((sum, b) => sum + (parseInt(b, 10) || 0), 0);
      const rareBit = found && found.rarityLabel ? ' · ' + found.rarityLabel : '';
      const line = 'Found ' + bits.join(', ') + rareBit
        + (found && found.packFull ? ' · Pack full — leftover stays here' : '');
      toast(line, found && found.packFull ? 2.6 : 1.8);
      if (survival.hud) survival.hud.toast(line, found && found.packFull ? 2.6 : 1.8);
    } else if (found && found.packFull) {
      const line = 'Pack full — leftover stays here';
      toast(line, 2.6);
      if (survival.hud) survival.hud.toast(line, 2.6);
    }
    saveSurvivalStore({ day: raidDayNow(), emptied: loot.serialize().empty });
  }
  lastHaulSeen = loot.inventory();
}
function baseCostOf(type) {
  if (!base) return {};
  const rec = base.listTypes().find(r => r.type === type);
  return rec ? rec.cost : {};
}
// Base stock = wallet + claimed site's crates. Deposited stock builds.
function stockNow() { return stockCounts(storageState, storageSiteId(), inventory); }
function canAfford(cost) {
  const stock = stockNow();
  return Object.entries(cost || {}).every(([k, v]) => (stock[k] || 0) >= v);
}
function missingCost(cost) {
  const stock = stockNow();
  return Object.entries(cost || {}).filter(([k, v]) => (stock[k] || 0) < v)
    .map(([k, v]) => v + ' ' + k).join(', ');
}
// Pay from wallet first, then crates. Returns {ok, restore()} so
// save-failure paths can roll the exact pre-pay state back.
function payCost(cost) {
  const prevState = storageState;
  const prevWallet = { ...inventory };
  const r = payFromStock(storageState, storageSiteId(), inventory, cost);
  if (!r.ok) return { ok: false, missing: r.missing, restore() {} };
  storageState = r.state;
  for (const k of RESOURCE_IDS) inventory[k] = r.wallet[k] || 0;
  return {
    ok: true,
    restore() {
      storageState = prevState;
      for (const k of RESOURCE_IDS) inventory[k] = prevWallet[k] || 0;
    },
  };
}
// Blueprint gating (slice 4): learned ids live in two stores — pickups in
// flags.blueprints, salvage-learned recipes in economy.learned — gate on
// the union so either path unlocks. Basics/barricade are never gated.
function learnedBlueprintIds() {
  const a = normalizePickupState(survivalProfile.flags && survivalProfile.flags.blueprints).learned;
  const b = (survivalProfile.economy && Array.isArray(survivalProfile.economy.learned))
    ? survivalProfile.economy.learned : [];
  return [...new Set([...a, ...b])];
}
function gateFor(id) { return blueprintGate(id, learnedBlueprintIds()); }
function basePlaceAt(x, y) {
  if (!base) return { ok: false };
  const type = base.getGhostType();
  if (type) {
    const gate = gateFor(type);
    if (!gate.ok) { toast(gate.message, 2.6); sound('build-error'); return { ok: false, reason: 'blueprint-locked', message: gate.message }; }
  }
  if (type && !canAfford(baseCostOf(type))) { toast(type + ' needs ' + missingCost(baseCostOf(type)), 2); sound('build-error'); return { ok: false }; }
  if (type && baseHouse && typeof baseHouse.snapAnchor === 'function') {
    const snap = baseHouse.snapAnchor(type, x, y, base.getGhostRot ? base.getGhostRot() : 0);
    if (snap) { x = snap.x; y = snap.y; }
  }
  const fails0 = baseStorageFailures;
  pushBaseUndo();
  let r;
  try { r = base.tryPlaceAt(x, y); } catch (e) { baseUndoStack.pop(); toast('Place failed: ' + e.message, 2); sound('build-error'); return { ok: false }; }
  if (r && !r.ok) { baseUndoStack.pop(); sound('build-error'); } // invalid placement refusal (module toast explains)
  if (r && r.ok) rebuildBaseColliders();
  if (r && r.ok) playActionClip(type === 'barricade' || type === 'door' ? 'BarricadeDoor' : 'PlaceFurniture');
  if (r && r.ok && type) {
    if (baseStorageFailures > fails0) {
      toast('Placement not saved — not charged', 2.5);
      sound('build-error');
      noteSaveOutcome(false);
      refreshPalette();
    } else {
      payCost(baseCostOf(type));
      noteSaveOutcome(saveInventory());
      sound('build-place');
      vfxBuildDust(x, y);
      refreshPalette();
      syncBaseStash();
    }
  }
  return r;
}
// Base phase refund: before Dusk, removing a piece returns every resource paid
// for it (build + upgrades), so players can mend the layout freely. After
// Dusk it falls back to the fair HP-scaled refund.
function inBasePhase() {
  if (!state.survival || !survival) return false;
  const p = survival.night && survival.night.getProgress ? survival.night.getProgress() : 1;
  return p < 0.75;
}
function refundOf(piece) {
  const rec = base ? base.listTypes().find(r => r.type === piece.type) : null;
  if (inBasePhase()) return totalInvested(rec || { hp: 100, cost: {} }, tierOf(piece));
  return refundFor(rec || { hp: 100, cost: {} }, tierOf(piece), piece.hp);
}
function baseRefundRemoved(r, saveFailed) {
  if (r && !r.ok) sound('build-error');
  if (r && r.ok) rebuildBaseColliders();
  if (r && r.ok && r.removed) {
    if (saveFailed) {
      toast('Removal not saved — no refund', 2.5);
      sound('build-error');
      noteSaveOutcome(false);
    } else {
      const refund = refundOf(r.removed);
      for (const [k, v] of Object.entries(refund)) inventory[k] = (inventory[k] || 0) + v;
      noteSaveOutcome(saveInventory());
      sound('build-remove');
      const rStr = Object.entries(refund).map(([k, v]) => v + ' ' + k).join(' ');
      if (rStr) toast('Refunded ' + rStr, 1.7);
    }
    refreshPalette();
    syncBaseStash();
  }
  return r;
}
function baseRemoveSelected() {
  if (!base) return { ok: false };
  const fails0 = baseStorageFailures;
  pushBaseUndo();
  const r = baseRefundRemoved(base.removeSelected(), baseStorageFailures > fails0);
  if (!r || !r.ok) baseUndoStack.pop();
  return r;
}
// ---- Undo snapshot (layout + wallet + house barricades) --------------------
function baseSnapshot() {
  if (!base) return null;
  const site = base.getSite();
  return {
    siteId: site ? site.id : null,
    layout: base.serialize(),
    house: baseHouse ? baseHouse.serialize() : null,
    inventory: { ...inventory },
  };
}
function pushBaseUndo() {
  if (!base || baseHistoryBusy) return;
  const s = baseSnapshot();
  if (!s) return;
  baseUndoStack.push(s);
  if (baseUndoStack.length > 24) baseUndoStack.shift();
}
function saveBaseHouseState() {
  if (!baseHouse) return false;
  if (!survivalProfile.flags || typeof survivalProfile.flags !== 'object') survivalProfile.flags = {};
  survivalProfile.flags.baseHouse = baseHouse.serialize();
  return saveProfileNow();
}
function restoreBaseSnapshot(s) {
  if (!s || !base) return false;
  baseHistoryBusy = true;
  try {
    const cur = base.getSite();
    if (s.siteId && (!cur || cur.id !== s.siteId) && base.selectSite) base.selectSite(s.siteId);
    if (s.layout) base.load(s.layout);
    for (const k of Object.keys(inventory)) delete inventory[k];
    Object.assign(inventory, s.inventory || {});
    if (baseHouse && s.house) baseHouse.load(s.house);
    saveBaseHouseState();
    saveInventory();
    if (base.save) base.save();
    rebuildBaseColliders();
    refreshPalette();
    syncBaseStash();
    if (baseBuildUi && baseBuildUi.refresh) baseBuildUi.refresh();
    return true;
  } finally {
    baseHistoryBusy = false;
  }
}
function baseUndo() {
  if (!baseUndoStack.length) { toast('Nothing to undo', 1.7); sound('build-error'); return false; }
  const s = baseUndoStack.pop();
  const ok = restoreBaseSnapshot(s);
  if (ok) { toast('Undone', 1.5); sound('build-remove'); }
  return ok;
}
// ---- Lee Street house openings (Makeshift -> Mended -> Proper) -------------
function baseHouseBarricade(id) {
  if (!baseHouse) return false;
  const cost = baseHouse.costFor(id);
  const spec = BASE_HOUSE_SPEC.openings[id];
  const label = (spec && spec.label) || id;
  if (!cost) { toast(label + ' is already Proper', 1.8); sound('build-error'); return false; }
  if (!canAfford(cost)) { toast('Barricade needs ' + missingCost(cost), 2); sound('build-error'); return false; }
  pushBaseUndo();
  const r = baseHouse.barricade(id);
  if (!r || !r.ok) { baseUndoStack.pop(); toast((r && r.message) || 'Barricade failed', 2); sound('build-error'); return false; }
  payCost(cost);
  saveInventory();
  saveBaseHouseState();
  rebuildBaseColliders();
  refreshPalette();
  syncBaseStash();
  sound('build-place');
  if (spec && spec.scene) vfxBuildDust(spec.scene[0], spec.scene[1]);
  toast(label + ' barricaded: ' + r.name + ' (' + r.hp + ' HP)', 2.2);
  if (baseBuildUi && baseBuildUi.refresh) baseBuildUi.refresh();
  return true;
}
function baseHouseRepair(id) {
  if (!baseHouse) return false;
  const op = baseHouse.getOpening(id);
  const spec = BASE_HOUSE_SPEC.openings[id];
  const label = (spec && spec.label) || id;
  if (!op || op.tier <= 0) { toast(label + ' is not barricaded', 1.8); sound('build-error'); return false; }
  if (op.hp >= op.maxHp) { toast(label + ' is undamaged', 1.8); sound('build-error'); return false; }
  const cost = baseHouse.repairCost(id);
  if (!canAfford(cost)) { toast('Repair needs ' + missingCost(cost), 2); sound('build-error'); return false; }
  pushBaseUndo();
  const r = baseHouse.repair(id);
  if (!r || !r.ok) { baseUndoStack.pop(); toast((r && r.message) || 'Repair failed', 2); sound('build-error'); return false; }
  payCost(cost);
  saveInventory();
  saveBaseHouseState();
  rebuildBaseColliders();
  refreshPalette();
  toast('Repaired ' + label + ' (' + r.hp + ' HP)', 1.8);
  sound('build-repair');
  if (baseBuildUi && baseBuildUi.refresh) baseBuildUi.refresh();
  return true;
}
function baseHouseSetDoor(open) {
  if (!baseHouse) return false;
  const r = baseHouse.setDoorOpen(!!open);
  if (!r || !r.ok) { toast((r && r.message) || 'Cannot open the door', 2); sound('build-error'); return false; }
  saveBaseHouseState();
  rebuildBaseColliders();
  refreshPalette();
  toast('Front door ' + (r.open ? 'open' : 'closed'), 1.6);
  sound(r.open ? 'door-open' : 'door-close');
  if (baseBuildUi && baseBuildUi.refresh) baseBuildUi.refresh();
  return true;
}
// ---- Slice 2: base stash ledger, tier upgrades, repair all, workbench ------
// The stash holds what the player carries home: while on the claimed lot with
// an intact stash, the carried wallet/haul is mirrored into rsw.base.stash.v1
// per site. Raiders steal from this ledger; an empty or missing stash is safe.
function claimedBaseId() {
  const st = baseBuildUi && baseBuildUi.getState ? baseBuildUi.getState() : null;
  return st ? (st.claimedSiteId || null) : null;
}

// ---- Field Kit: traps, Beacon/broadcast and the chit loop ------------------
const CHIT_SHOP = Object.freeze([
  // F5: ammo sink. Rounds go to the reserve of the gun you carry (reload draws from it).
  { ...ammoRow(), gain: { ammo: AMMO_LINE.rounds } },
  { id: 'parts', label: 'Relay part', cost: 10, gain: { parts: 1 }, desc: 'One part for the Beacon relay.' },
  { id: 'fuel', label: 'Fuel can', cost: 12, gain: { fuel: 1 }, desc: 'Fuel for the Beacon power step.' },
  { id: 'cloth', label: 'Cloth bundle', cost: 8, gain: { cloth: 2 }, desc: 'Cloth for repairs and the Beacon.' },
]);

function trapDef(type) {
  if (!siegeDirector || !siegeDirectorReady) return null;
  try { return (siegeDirector.listTrapDefs() || []).find((d) => d.type === type) || null; } catch (e) { return null; }
}
function trapSiteId() {
  const id = claimedBaseId();
  if (id) return id;
  try { return base && base.getSite() ? base.getSite().id : null; } catch (e) { return null; }
}
function trapList() {
  const siteId = trapSiteId();
  if (!siteId || !siegeDirector || !siegeDirectorReady) return [];
  try { return siegeDirector.getTraps(siteId) || []; } catch (e) { return []; }
}
function pickTrapPiece() {
  if (!base || !base.isLoaded()) return null;
  const pieces = base.listPieces().filter((p) => p && p.hp > 0);
  if (!pieces.length) return null;
  const occupied = new Set(trapList().map((t) => t.index));
  const barriers = pieces.filter((p) => ['gate', 'wall', 'fence', 'door'].includes(p.type) && !occupied.has(p.index));
  const pool = barriers.length ? barriers : pieces.filter((p) => !occupied.has(p.index));
  if (!pool.length) return null;
  // Match the raiders' target order: lowest hp first, then lowest fraction.
  pool.sort((a, b) => {
    const ar = a.hp / Math.max(1, maxHpOf(a.type, tierOf(a)));
    const br = b.hp / Math.max(1, maxHpOf(b.type, tierOf(b)));
    return (a.hp - b.hp) || (ar - br) || (a.index - b.index);
  });
  return pool[0];
}
function trapPieceLabel(index) {
  if (!base || !base.isLoaded()) return 'base piece';
  const p = base.listPieces().find((x) => x.index === index);
  return p ? recLabel(p.type) : 'base piece';
}
function ensureTrapGroup() {
  if (trapGroup) return trapGroup;
  trapGroup = new THREE.Group();
  trapGroup.name = 'base-traps';
  scene.add(trapGroup);
  return trapGroup;
}
function refreshTrapVisuals() {
  if (!trapGroup) ensureTrapGroup();
  for (const g of trapVisuals.values()) {
    try { trapGroup.remove(g); } catch (e) {}
    g.traverse((o) => {
      if (o.isMesh && o.geometry) { try { o.geometry.dispose(); } catch (e) {} }
      if (o.isMesh && o.material) { try { o.material.dispose(); } catch (e) {} }
    });
  }
  trapVisuals.clear();
  if (!base || !base.isLoaded() || !siegeDirector || !siegeDirectorReady) return;
  const siteId = trapSiteId();
  if (!siteId) return;
  const pieces = base.listPieces();
  for (const t of trapList()) {
    const piece = pieces.find((p) => p.index === t.index);
    if (!piece) continue;
    const fp = base.footprint(piece.type, piece.cell, piece.rot);
    if (!fp) continue;
    const g = new THREE.Group();
    g.position.set(fp.cx, groundHeight(fp.cx, fp.cy) + 0.06, -fp.cy);
    const colour = t.type === 'spike' ? 0xb9c0c6 : t.type === 'alarm' ? 0xd7a24a : 0x9a6b3f;
    const mat = new THREE.MeshStandardMaterial({ color: colour, metalness: t.type === 'spike' ? 0.7 : 0.15, roughness: 0.55 });
    const plate = new THREE.Mesh(new THREE.BoxGeometry(1.15, 0.08, 0.72), mat);
    plate.position.y = 0.04;
    g.add(plate);
    if (t.type === 'spike') {
      for (let i = 0; i < 5; i++) {
        const spike = new THREE.Mesh(new THREE.ConeGeometry(0.07, 0.34, 5), mat);
        spike.position.set(-0.4 + i * 0.2, 0.22, 0);
        g.add(spike);
      }
    } else if (t.type === 'alarm') {
      const bell = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.22, 0.22, 10), mat);
      bell.position.y = 0.2;
      g.add(bell);
    } else {
      const loop = new THREE.Mesh(new THREE.TorusGeometry(0.24, 0.035, 6, 14), mat);
      loop.rotation.x = Math.PI / 2;
      loop.position.y = 0.14;
      g.add(loop);
    }
    g.userData.trapIndex = t.index;
    g.userData.flash = 0;
    g.userData.baseY = g.position.y;
    trapGroup.add(g);
    trapVisuals.set(t.index, g);
  }
}
function flashTrap(index) {
  const g = trapVisuals.get(index);
  if (!g) return;
  g.userData.flash = 1;
  if (!g.userData.burst) {
    const ring = new THREE.Mesh(
      new THREE.TorusGeometry(0.62, 0.075, 8, 20),
      new THREE.MeshBasicMaterial({ color: 0xffb066, transparent: true, opacity: 0.95 })
    );
    ring.rotation.x = -Math.PI / 2;
    ring.position.y = 0.28;
    g.add(ring);
    g.userData.burst = ring;
  }
  actionFlash('#ff9a5a', 320);
}
function refundCost(cost) {
  for (const [k, v] of Object.entries(cost || {})) inventory[k] = Math.max(0, (inventory[k] || 0) + Number(v || 0));
}
function placeTrap(type) {
  if (!base || !base.isLoaded()) return { ok: false, message: 'Claim a base first.' };
  if (!siegeDirector || !siegeDirectorReady) return { ok: false, message: 'Trap plans are not loaded.' };
  const siteId = trapSiteId();
  if (!siteId) return { ok: false, message: 'Claim a base first.' };
  const def = trapDef(type);
  if (!def) return { ok: false, message: 'Unknown trap type.' };
  const piece = pickTrapPiece();
  if (!piece) return { ok: false, message: 'No intact piece to guard.' };
  const check = siegeDirector.canPlaceTrap({ siteId, index: piece.index, type, pieces: base.listPieces() });
  if (!check.ok) return check;
  if (!canAfford(def.cost)) return { ok: false, message: 'Trap needs ' + missingCost(def.cost) };
  const paidTrap = payCost(def.cost || {});
  if (!saveInventory()) {
    paidTrap.restore();
    return { ok: false, message: 'Trap not saved - storage unavailable.' };
  }
  const r = siegeDirector.addTrap({ siteId, index: piece.index, type, pieces: base.listPieces() });
  if (!r.ok) {
    paidTrap.restore();
    saveInventory();
    return r;
  }
  refreshTrapVisuals();
  saveProfileNow();
  try { if (buildSfx) buildSfx.play('trap-place'); } catch (e) {}
  return { ok: true, message: (def.label || type) + ' armed on ' + recLabel(piece.type) + '.' };
}
function removeTrap(index) {
  const siteId = trapSiteId();
  if (!siteId || !siegeDirector || !siegeDirectorReady) return { ok: false, message: 'No base trap to remove.' };
  const r = siegeDirector.removeTrap({ siteId, index });
  if (!r.ok) return r;
  refreshTrapVisuals();
  saveProfileNow();
  try { if (buildSfx) buildSfx.play('build-remove'); } catch (e) {}
  return { ok: true, message: r.removed ? 'Trap removed.' : 'That trap was already gone.' };
}
function sellResource(resource, amount) {
  const r = sellToChits({ wallet: stockNow(), resource, amount });
  if (!r.ok) return r;
  const sold = Math.max(0, -(r.walletDelta && r.walletDelta[resource]) || 0);
  const paidSell = sold > 0 ? payCost({ [resource]: sold }) : { restore() {} };
  for (const [k, v] of Object.entries(r.walletDelta || {})) {
    if (k === resource) continue; // paid from stock above
    inventory[k] = Math.max(0, (inventory[k] || 0) + Number(v || 0));
  }
  if (!saveInventory()) {
    paidSell.restore();
    for (const [k, v] of Object.entries(r.walletDelta || {})) {
      if (k === resource) continue;
      inventory[k] = Math.max(0, (inventory[k] || 0) - Number(v || 0));
    }
    return { ok: false, message: 'Sale not saved - storage unavailable.' };
  }
  try { if (buildSfx) buildSfx.play('chit-sell'); } catch (e) {}
  return { ok: true, message: r.message };
}
function buyChitItem(id) {
  const item = CHIT_SHOP.find((x) => x.id === id);
  if (!item) return { ok: false, message: 'Unknown trade.' };
  if ((inventory.chits || 0) < item.cost) return { ok: false, message: 'Need ' + item.cost + ' chits.' };
  if (item.id === 'ammo') {
    const added = weapons && typeof weapons.addReserve === 'function' ? weapons.addReserve(item.gain.ammo) : { ok: false };
    if (!added || !added.ok) return { ok: false, message: 'No gun to load — carry a gun first.' };
    inventory.chits = Math.max(0, (inventory.chits || 0) - item.cost);
    if (!saveInventory()) {
      inventory.chits = (inventory.chits || 0) + item.cost;
      try { weapons.addReserve(-added.added); } catch (e) { /* best effort */ }
      return { ok: false, message: 'Trade not saved - storage unavailable.' };
    }
    try { if (buildSfx) buildSfx.play('chit-buy'); } catch (e) {}
    return { ok: true, message: 'Bought ' + item.label + ': +' + added.added + ' ' + added.item + ' reserve (' + added.reserve + ').' };
  }
  inventory.chits = Math.max(0, (inventory.chits || 0) - item.cost);
  grantResources(item.gain);
  if (!saveInventory()) {
    inventory.chits = (inventory.chits || 0) + item.cost;
    for (const [k, v] of Object.entries(item.gain)) inventory[k] = Math.max(0, (inventory[k] || 0) - v);
    return { ok: false, message: 'Trade not saved - storage unavailable.' };
  }
  try { if (buildSfx) buildSfx.play('chit-buy'); } catch (e) {}
  return { ok: true, message: 'Bought ' + item.label + '.' };
}
function advanceBeacon() {
  if (!riskMap || !riskMapReady) return { ok: false, message: 'Beacon data is not loaded.' };
  const st = riskMap.beaconState({ wallet: stockNow() });
  if (st.powered) return { ok: false, message: 'The Beacon is already lit.' };
  const snapshot = riskMap.serialize();
  const r = riskMap.advanceBeacon(st.stage, {
    wallet: stockNow(),
    hearth: !!(base && base.getSite && base.getSite() && base.getSite().hearth),
  });
  if (!r.ok) return r;
  const paidBeacon = payCost(r.cost || {});
  if (!saveInventory()) {
    paidBeacon.restore();
    try { riskMap.load(snapshot); } catch (e) {}
    return { ok: false, message: 'Beacon step not saved - storage unavailable.' };
  }
  saveProfileNow();
  try { if (buildSfx) buildSfx.play('beacon'); } catch (e) {}
  actionFlash('#ffcf87', 260);
  return { ok: true, message: r.message || 'Beacon step complete.' };
}
function startBroadcast() {
  if (!lootDirector || !lootDirectorReady) return { ok: false, message: 'Loot places are not loaded.' };
  const r = lootDirector.startBroadcast(raidDayNow());
  if (!r.ok) return r;
  saveProfileNow();
  try { if (buildSfx) buildSfx.play('goal-pop'); } catch (e) {}
  const place = (lootDirector.listPlaces() || []).find((p) => p.id === r.broadcast.placeId);
  return { ok: true, message: 'Broadcast drop marked at ' + (place ? (place.label || place.kind) : 'a loot place') + '.' };
}
function claimBroadcast() {
  if (!lootDirector || !lootDirectorReady) return { ok: false, message: 'Loot places are not loaded.' };
  const day = raidDayNow();
  const bc = lootDirector.currentBroadcast(day);
  if (!bc) return { ok: false, message: 'No broadcast drop is active.' };
  const place = (lootDirector.listPlaces() || []).find((p) => p.id === bc.placeId);
  if (!place) return { ok: false, message: 'The drop place is gone.' };
  const d = Math.hypot(Number(place.x) - player.x, Number(place.y) - player.y);
  if (d > 6) return { ok: false, message: 'Move to the drop: ' + Math.round(d) + ' m away.' };
  const lootSnap = lootDirector.serialize();
  const sr = lootDirector.search(bc.placeId, {
    day,
    keys: (survivalProfile.risk && survivalProfile.risk.keys) || [],
    wallet: inventory,
    needs: {
      food: Math.max(0, 1 - state.hunger / 100),
      water: Math.max(0, 1 - state.thirst / 100),
      cloth: Math.max(0, 1 - state.health / 100),
    },
  });
  if (!sr.ok) return sr;
  const bundle = (sr.found && sr.found.bundle) || {};
  const prevStorage = storageState;
  const gated = addLoot(storageState, bundle, bc.placeId);
  storageState = gated.state;
  mirrorBackpackToLoot();
  if (!saveProfileNow()) {
    storageState = prevStorage;
    mirrorBackpackToLoot();
    try { lootDirector.load(lootSnap); } catch (e) {}
    return { ok: false, message: 'Drop not saved - storage unavailable.' };
  }
  try { lootDirector.claimBroadcast(bc.placeId, day); } catch (e) {}
  saveProfileNow();
  try { if (buildSfx) buildSfx.play('goal-pop'); } catch (e) {}
  actionFlash('#ffcf87', 260);
  return { ok: true, message: 'Drop claimed: ' + ((sr.found && sr.found.label) || 'loot')
    + (gated.packFull ? ' · Pack full — leftover stays here' : '') };
}
function buildFieldKitContext() {
  const siteId = trapSiteId();
  const traps = trapList().map((t) => {
    const def = trapDef(t.type);
    return { ...t, label: def ? def.label : t.type, pieceLabel: trapPieceLabel(t.index) };
  });
  let beacon = null;
  if (riskMap && riskMapReady) {
    try { beacon = riskMap.beaconState({ wallet: inventory }); } catch (e) { beacon = null; }
  }
  let broadcast = null;
  if (lootDirector && lootDirectorReady) {
    try {
      const bc = lootDirector.currentBroadcast(raidDayNow());
      if (bc) {
        const place = (lootDirector.listPlaces() || []).find((p) => p.id === bc.placeId);
        const d = place ? Math.hypot(Number(place.x) - player.x, Number(place.y) - player.y) : Infinity;
        broadcast = {
          ...bc,
          placeName: place ? (place.label || place.kind) : bc.placeId,
          distanceM: d,
          canClaim: d <= 6,
        };
      }
    } catch (e) { broadcast = null; }
  }
  return {
    baseReady: !!(base && base.isLoaded() && siteId),
    chits: Math.max(0, Math.round(Number(inventory.chits) || 0)),
    trapDefs: siegeDirector && siegeDirectorReady ? siegeDirector.listTrapDefs() : [],
    traps,
    canPlaceTrap: !!pickTrapPiece(),
    beacon,
    lootReady: !!(lootDirector && lootDirectorReady),
    broadcast,
    sell: RESOURCE_IDS.filter((k) => k !== 'chits').map((k) => ({
      id: k, label: k.charAt(0).toUpperCase() + k.slice(1),
      have: Math.max(0, Math.round(Number(stockNow()[k]) || 0)), value: sellPrice(k),
    })),
    shop: CHIT_SHOP.map((item) => ({ ...item, canBuy: (inventory.chits || 0) >= item.cost })),
    stageText: beacon ? (beacon.powered ? 'Beacon lit' : 'Beacon ' + beacon.stage + '/3') : 'Base kit',
  };
}
function handleFieldKitAction(name, payload = {}) {
  if (name === 'place-trap') return placeTrap(payload.type);
  if (name === 'remove-trap') return removeTrap(payload.index);
  if (name === 'advance-beacon') return advanceBeacon();
  if (name === 'start-broadcast') return startBroadcast();
  if (name === 'claim-broadcast') return claimBroadcast();
  if (name === 'sell') return sellResource(payload.resource, payload.amount);
  if (name === 'buy') return buyChitItem(payload.item);
  return { ok: false, message: 'Unknown Field Kit action.' };
}
function initFieldKit() {
  if (!fieldKit) {
    fieldKit = createFieldKit({
      getContext: buildFieldKitContext,
      onAction: handleFieldKitAction,
      toast: (msg) => { try { if (survival && survival.hud) survival.hud.toast(String(msg), 2.4); else toast(String(msg), 2.4); } catch (e) {} },
    });
  }
  if (!kitBtn) {
    kitBtn = document.createElement('button');
    kitBtn.id = 'rsw-kit-btn';
    kitBtn.type = 'button';
    kitBtn.textContent = 'Kit';
    kitBtn.setAttribute('aria-label', 'Open Field Kit');
    kitBtn.style.cssText = 'position:fixed;right:calc(12px + env(safe-area-inset-right,0px));'
      + 'top:calc(244px + env(safe-area-inset-top,0px));min-width:64px;min-height:44px;'
      + 'padding:0 12px;border-radius:11px;border:1px solid #4d5b55;background:rgba(20,28,26,.9);'
      + 'color:#f2e7cf;font:700 13px system-ui,sans-serif;z-index:14;display:none;pointer-events:auto;';
    document.body.appendChild(kitBtn);
    if (!document.getElementById('rsw-kit-btn-style')) {
      const st = document.createElement('style');
      st.id = 'rsw-kit-btn-style';
      st.textContent = 'body.survival-mode #rsw-kit-btn{display:flex !important;align-items:center;justify-content:center}'
        + ' body:has(.overlay.open) #rsw-kit-btn, body.build-mode #rsw-kit-btn, body.photo-mode #rsw-kit-btn{display:none !important}'
        + ' body:has(.overlay.open) #fk-overlay, body.build-mode #fk-overlay, body.photo-mode #fk-overlay{display:none !important}';
      document.head.appendChild(st);
    }
    kitBtn.addEventListener('click', () => { if (fieldKit) fieldKit.toggle('traps'); });
  }
  refreshTrapVisuals();
}
function siteClaimedHere() {
  if (!base || !baseReady) return false;
  const site = base.getSite();
  return !!(site && claimedBaseId() === site.id);
}
function hasIntactStash() {
  return !!(base && base.listPieces().some(p => p.type === 'stash' && p.hp > 0));
}
// Crates are real storage now: each intact stash piece = one crate at
// the claimed site. The legacy stash ledger mirrors crate contents.
function syncBaseStash() {
  if (!state.survival || !base || !baseReady || !siteClaimedHere()) return null;
  syncStorageCrates();
  const site = base.getSite();
  if (!site) return null;
  const values = normalizeStash(crateBankItems(cratesForSite(storageState, site.id)));
  const prev = stashForSite(profileStorageShim, site.id);
  if (JSON.stringify(prev) !== JSON.stringify(values)) setStashForSite(profileStorageShim, site.id, values);
  return values;
}
function currentStashSummary() {
  if (!base || !baseReady) return '';
  const site = base.getSite();
  if (!site) return '';
  const crates = cratesForSite(storageState, site.id);
  const hud = storageHud(storageState, site.id);
  const parts = STASH_RES_KEYS.filter(k => (crateBankItems(crates)[k] || 0) > 0)
    .map(k => crateBankItems(crates)[k] + ' ' + k);
  return (parts.length ? ('Stash: ' + parts.join(', ')) : 'Stash: empty')
    + ' · ' + hud.line.split(' · ').pop();
}
// Raid break-in loot: steal from the claimed site's crates at the current
// cap (suggested scaling is reported in the result, not applied —
// docs/STORAGE_SYSTEM.md §7.3, Tension's call).
function stealFromBaseStash() {
  if (!base || !baseReady) return { res: null, amount: 0 };
  const site = base.getSite();
  if (!site) return { res: null, amount: 0 };
  if (!hasIntactStash()) return { res: null, amount: 0 };
  syncStorageCrates();
  const r = raidStealCrates(storageState, site.id);
  if (!(r.amount > 0)) return { res: r.res, amount: 0, risk: r.risk };
  const prev = storageState;
  storageState = r.state;
  if (!saveProfileNow()) {
    storageState = prev;
    return { res: r.res, amount: 0, notSaved: true, risk: r.risk };
  }
  refreshPalette();
  return { res: r.res, amount: r.amount, risk: r.risk };
}

// ------------------------------------------------- Phase C: colliders, gates,
// site claiming (docs/SURVIVAL_SHELL_DESIGN.md §§2,4; decisions D1-D3). The
// module stores pieces as {type,cell,rot,hp} — no gate flag, no site-switch
// API — so both live shell-side:
// - gate open/closed in rsw.base.gates.v1, keyed `${type}|${cell}|${rot}`
//   per site: stable across reloads and across piece-index shifts when an
//   earlier piece is removed (index-keyed state would silently retarget).
// - per-site layout archives in rsw.base.sites.v1 ({siteId: serialize()}),
//   written before any switch; the switch itself uses the module's additive
//   selectSite() extension (base.js, Phase C) + load() of the archive.
// Colliders are the tail of town.buildings/buildingBB that pushOut (:3628)
// and the camera clamp iterate: rebuilt from base.footprint() rects ONLY
// when the layout or a gate changes, stripped by array identity first so a
// wholesale town.buildings replacement (mergeBlenderCollision :2179) can
// never duplicate or strand them. Built-in entries are never mutated.
const BASE_WALKTHROUGH = new Set(['campfire', 'bedroll', 'floor', 'roof']); // D3 + house floors/roofs; garden_plot has a 2 x 2 footprint collider
const BASE_OPENABLE = new Set(['gate', 'door']);
const BASE_SITES_KEY = 'rsw.base.sites.v1';
const BASE_GATES_KEY = 'rsw.base.gates.v1';
let baseTailPolys = [];
let houseColliderPolys = new Set();
let gateOpenBySite = {};
let baseSitesList = []; // shell-side copy of data/game/base_sites.json sites[]
function gateKeyOf(p) { return p.type + '|' + Math.round(p.cell[0] * 4) + ',' + Math.round(p.cell[1] * 4) + '|' + (p.rot ? 1 : 0); }
function saveGateState() {
  try {
    survivalProfile.base.gates = JSON.parse(JSON.stringify(gateOpenBySite));
    return saveProfileNow();
  } catch (e) { return false; } // in-memory only
}
function loadGateState() {
  try {
    const g = survivalProfile.base && survivalProfile.base.gates;
    gateOpenBySite = (g && typeof g === 'object') ? JSON.parse(JSON.stringify(g)) : {};
  } catch (e) { gateOpenBySite = {}; }
}
function isGateOpen(piece) {
  const site = base && base.getSite();
  if (!site || !piece) return false;
  const m = gateOpenBySite[site.id];
  return !!(m && m[gateKeyOf(piece)]);
}
function loadSiteArchives() {
  try {
    const arch = survivalProfile.base && survivalProfile.base.archives;
    return (arch && typeof arch === 'object') ? JSON.parse(JSON.stringify(arch)) : {};
  } catch (e) { return {}; }
}
function saveSiteArchives(arch) {
  try {
    survivalProfile.base.archives = JSON.parse(JSON.stringify(arch));
    return saveProfileNow();
  } catch (e) { return false; }
}
function archiveActiveSite() {
  if (!base || !baseReady) return null;
  const site = base.getSite();
  if (!site) return null;
  const arch = loadSiteArchives();
  arch[site.id] = base.serialize();
  saveSiteArchives(arch);
  return site.id;
}
// Rebuild only the base tail of town.buildings/buildingBB from the module's
// footprint rects. Walk-through types (D3) get no rect; a closed gate gets
// one, an open gate passes. Also prunes gate state for pieces now gone.
function rebuildBaseColliders() {
  if (!base || !base.isLoaded()) return;
  if (baseTailPolys.length && town.buildings.length) {
    const oldTail = new Set(baseTailPolys);
    const keptPts = [], keptBB = [];
    town.buildings.forEach((pts, i) => {
      if (!oldTail.has(pts)) { keptPts.push(pts); keptBB.push(town.buildingBB[i]); }
    });
    town.buildings = keptPts;
    town.buildingBB = keptBB;
  }
  baseTailPolys = [];
  let houseColliderCount = 0;
  houseColliderPolys = new Set();
  // The Lee Street house is a world structure: its exact wall/post/woodpile
  // rects collide on every site, and follow the door/barricade state.
  if (baseHouse) {
    for (const c of baseHouse.getColliders()) {
      const pts = c.pts.map(p => [p[0], p[1]]);
      const bb = c.rect;
      town.buildings.push(pts);
      town.buildingBB.push([bb.cx - bb.w / 2, bb.cx + bb.w / 2, bb.cy - bb.d / 2, bb.cy + bb.d / 2]);
      baseTailPolys.push(pts);
      houseColliderPolys.add(pts);
      houseColliderCount++;
    }
    baseHouse.reseat();
  }
  const site = base.getSite();
  const gates = (site && gateOpenBySite[site.id]) || {};
  const liveGateKeys = new Set();
  for (const p of base.listPieces()) {
    if (BASE_OPENABLE.has(p.type)) liveGateKeys.add(gateKeyOf(p));
    if (BASE_WALKTHROUGH.has(p.type)) continue;
    if (!(p.hp > 0)) continue; // Phase E rubble: destroyed pieces never collide
    if (BASE_OPENABLE.has(p.type) && gates[gateKeyOf(p)]) continue; // open gate/door passes
    const fp = base.footprint(p.type, p.cell, p.rot);
    if (!fp) continue;
    const pts = fp.corners.map(c => [c[0], c[1]]);
    town.buildings.push(pts);
    town.buildingBB.push([fp.cx - fp.hw, fp.cx + fp.hw, fp.cy - fp.hd, fp.cy + fp.hd]);
    baseTailPolys.push(pts);
  }
  if (site && gateOpenBySite[site.id]) {
    let pruned = false;
    for (const k of Object.keys(gateOpenBySite[site.id])) {
      if (!liveGateKeys.has(k)) { delete gateOpenBySite[site.id][k]; pruned = true; }
    }
    if (pruned) saveGateState();
  }
  window.__rsw.baseColliders = baseTailPolys.length - houseColliderCount;
  window.__rsw.houseColliders = houseColliderCount;
  // PR #347 looks up colliders through collisionGrid. Door, gate, and base
  // edits rewrite town.buildings, so the grid has to be rebuilt with them.
  rebuildCollisionGrid();
  if (base && typeof base.refreshModels === 'function') base.refreshModels();
  rebuildGateVisuals();
}
// Phase D (§5): the module's gate posts are static; the shell draws the
// moving leaf. A CLOSED gate gets the rust-orange panel across its opening;
// an OPEN gate gets a wood leaf swung about its west post. gateVisualCount()
// still counts closed panels only (the QA probe's contract), so the open
// leaf lives in its own group. Both rebuild with the colliders, never apart.
const gateVisualGroup = new THREE.Group();
gateVisualGroup.name = 'base-gate-visuals';
scene.add(gateVisualGroup);
const gateLeafGroup = new THREE.Group();
gateLeafGroup.name = 'base-gate-open-leaves';
scene.add(gateLeafGroup);
const gatePanelMat = new THREE.MeshLambertMaterial({ color: 0xc65a28, emissive: 0x2a0f02 });
const gateLeafMat = new THREE.MeshLambertMaterial({ color: 0x8a5a33 });
const gateMatCache = new Map();
// Shell-drawn gate panel / open leaf follow the gate's tier tint and damage
// darkening so a damaged closed gate reads the same as the module's pieces.
function gateVisualMat(p, leaf) {
  const tier = tierOf(p);
  const maxHp = maxHpOf(p.type, tier);
  const frac = maxHp > 0 ? Math.max(0, Math.min(1, (Number.isFinite(p.hp) ? p.hp : maxHp) / maxHp)) : 0;
  const bucket = Math.max(0, Math.min(10, Math.round(frac * 10)));
  const key = (leaf ? 'leaf' : 'panel') + '|' + tier + '|' + bucket;
  if (gateMatCache.has(key)) return gateMatCache.get(key);
  const baseMat = leaf ? gateLeafMat : gatePanelMat;
  const mat = baseMat.clone();
  const c = baseMat.color.clone();
  const tl = tierLook(tier);
  if (tl && tl.mix > 0 && tl.target != null) c.lerp(new THREE.Color(tl.target), tl.mix);
  const dl = damageLook(frac);
  if (dl && dl.mix > 0) c.lerp(new THREE.Color(dl.target), dl.mix);
  mat.color.copy(c);
  if (mat.emissive && !leaf) mat.emissiveIntensity = Math.max(0.05, (mat.emissiveIntensity || 1) * (0.35 + 0.65 * frac));
  gateMatCache.set(key, mat);
  return mat;
}
// Shared new-model template for a base piece, or null for the old builder.
// The garden-plot GLB is authored wider than its 2 x 2 m footprint (2.53 x 2.61
// including the beans), so fit it to the footprint once and cache the wrapper.
const baseFitTemplates = new WeakMap();
function fitBaseTemplate(tpl, type) {
  if (type !== 'garden_plot') return tpl;
  let fit = baseFitTemplates.get(tpl);
  if (fit) return fit;
  const box = new THREE.Box3().setFromObject(tpl);
  const size = new THREE.Vector3();
  box.getSize(size);
  fit = new THREE.Group();
  fit.name = 'base-garden-plot-fit';
  const inner = tpl.clone(true);
  inner.position.set(
    -(box.min.x + box.max.x) / 2,
    -box.min.y,
    -(box.min.z + box.max.z) / 2,
  );
  fit.add(inner);
  fit.scale.set(2.0 / Math.max(0.001, size.x), 1, 2.0 / Math.max(0.001, size.z));
  baseFitTemplates.set(tpl, fit);
  return fit;
}
// Posed base-door templates, cached per loaded GLB: closed leaf across the
// edge, open leaf hinged clear of it (web/doors.js). base.js clones the
// returned wrapper per placed piece.
const doorPoseCache = new WeakMap();
function doorPieceTemplate(tier, open) {
  const tpl = basePieceTemplate('door', tier);
  if (!tpl) return null;
  let poses = doorPoseCache.get(tpl);
  if (!poses) { poses = {}; doorPoseCache.set(tpl, poses); }
  const key = open ? 'open' : 'closed';
  if (!poses[key]) poses[key] = poseDoorTemplate(THREE, tpl, open);
  return poses[key];
}
function basePieceTemplate(type, tier = 1) {
  const id = MODEL_IDS.base[type];
  if (!id) return null;
  // Node-contract check: a drifted or legacy multi-material GLB is rejected
  // and the old builder/stand-in stays (warned once per id on modelPack).
  const tpl = resolveBasePieceTemplate({ modelPack, id, tier });
  return tpl ? fitBaseTemplate(tpl, type) : null;
}
function clearGateGroup(g) {
  while (g.children.length) {
    const mesh = g.children[0];
    g.remove(mesh);
    if (mesh.geometry) mesh.geometry.dispose();
  }
}
function rebuildGateVisuals() {
  clearGateGroup(gateVisualGroup);
  clearGateGroup(gateLeafGroup);
  if (!base || !base.isLoaded()) return;
  for (const p of base.listPieces()) {
    if (p.type !== 'gate' || !(p.hp > 0)) continue; // destroyed gate: no panel, no leaf (E1 rubble)
    const fp = base.footprint(p.type, p.cell, p.rot);
    if (!fp) continue;
    const gz = sampleGroundGrid(fp.cx, fp.cy);
    const baseUp = Number.isFinite(gz) ? gz : 0;
    if (isGateOpen(p)) {
      // Hinge on the east end of the 2 m gate, leaf swung ~75 deg south so it
      // reads as an opening from the approach and leaves the gap clear.
      const leafLen = Math.max(0.8, fp.w - 0.14);
      const acrossY = fp.d > fp.w; // rot=1: the gate's width runs north-south
      const hx = acrossY ? fp.cx : fp.cx + fp.hw - 0.07;
      const hy = acrossY ? fp.cy + fp.hw - 0.07 : fp.cy;
      const geo = new THREE.BoxGeometry(leafLen, 1.0, 0.06);
      geo.translate(leafLen / 2, 0, 0);
      const leaf = new THREE.Mesh(geo, gateVisualMat(p, true));
      leaf.name = 'base-gate-open';
      leaf.position.set(hx, baseUp + 0.08 + 0.5, -hy);
      leaf.rotation.y = (acrossY ? -Math.PI / 2 : 0) - Math.PI * 0.42;
      leaf.receiveShadow = true;
      gateLeafGroup.add(leaf);
    } else if (basePieceTemplate('gate')) {
      // The new base-gate GLB is the closed gate. Keep the closed-panel count
      // contract without drawing the old flat panel over the model.
      const marker = new THREE.Object3D();
      marker.name = 'base-gate-closed-new-model';
      marker.visible = false;
      gateVisualGroup.add(marker);
    } else {
      const geo = new THREE.BoxGeometry(Math.max(0.1, fp.w - 0.1), 1.05, Math.max(0.05, fp.d * 0.9));
      const mesh = new THREE.Mesh(geo, gateVisualMat(p, false));
      mesh.name = 'base-gate-closed';
      mesh.position.set(fp.cx, baseUp + 0.08 + 1.05 / 2, -fp.cy);
      mesh.receiveShadow = true;
      gateVisualGroup.add(mesh);
    }
  }
}
function setGateOpen(piece, open) {
  const site = base && base.getSite();
  if (!site || !piece || !BASE_OPENABLE.has(piece.type)) return false;
  if (!gateOpenBySite[site.id]) gateOpenBySite[site.id] = {};
  if (open) gateOpenBySite[site.id][gateKeyOf(piece)] = true;
  else delete gateOpenBySite[site.id][gateKeyOf(piece)];
  if (!saveGateState()) noteSaveOutcome(false); // failure-only: success here does not verify the layout save
  sound(piece.type === 'door' ? (open ? 'door-open' : 'door-close') : 'build-gate');
  rebuildBaseColliders();
  startDoorSwing(piece, open);
  refreshPalette();
  const what = piece.type === 'door' ? 'Door' : 'Gate';
  toast(what + ' ' + (open ? 'open' : 'closed'), 1.7);
  return true;
}
function toggleSelectedGate() {
  const sel = base && base.getSelected();
  if (!sel || !BASE_OPENABLE.has(sel.type)) { toast('Select a gate or door first', 1.7); sound('build-error'); return false; }
  return setGateOpen(sel, !isGateOpen(sel));
}
function toggleGateAt(x, y) {
  if (!base) return false;
  const sel = base.selectAt(x, y);
  if (!sel || !BASE_OPENABLE.has(sel.type)) { toast('No gate or door there', 1.7); sound('build-error'); return false; }
  return setGateOpen(sel, !isGateOpen(sel));
}
// Walk-up door prompt: buildable doors and the house front door offer
// Open/Close on the context-Use button (and E) when the player stands at
// them — no build mode, no selecting the piece first. Toggling goes through
// the same setGateOpen/baseHouseSetDoor paths as the build panel, so leaf
// visual, collider and saved state move together.
function nearestDoorHere() {
  if (buildMode || state.mode !== 'play' || !state.survival) return null;
  const candidates = [];
  if (base && base.isLoaded()) {
    for (const piece of base.listPieces()) {
      if (piece.type !== 'door' || !(piece.hp > 0)) continue;
      const fp = base.footprint(piece.type, piece.cell, piece.rot);
      if (!fp) continue;
      candidates.push({
        kind: 'piece', key: gateKeyOf(piece), x: fp.cx, y: fp.cy,
        open: isGateOpen(piece), blocked: false, label: 'door',
      });
    }
  }
  if (baseHouse) {
    const op = baseHouse.getOpening('front_door');
    const at = baseHouse.worldDoor();
    candidates.push({
      kind: 'house', key: 'front_door', x: at.x, y: at.y,
      open: baseHouse.isDoorOpen(), blocked: !!(op && op.tier > 0),
      label: 'front door',
    });
  }
  return nearestDoorPrompt(player, candidates);
}
function lockpickTotal() {
  return Math.max(0, Math.round(Number(lockpickCount) || 0));
}
function setLockpickTotal(n) {
  lockpickCount = Math.max(0, Math.round(Number(n) || 0));
  if (!survivalProfile.flags || typeof survivalProfile.flags !== 'object') survivalProfile.flags = {};
  survivalProfile.flags.lockpicks = lockpickCount;
}
function syncDoorCollision(index) {
  const door = doorBook.get(index);
  buildingEntry.setDoorOpen(index, !!(door && door.open));
  buildingWallColliders = buildingEntry.wallColliders();
}
function nearestBuildingDoorHere() {
  if (buildMode || state.mode !== 'play' || !state.survival) return null;
  if (!canWalkIntoBuildings(player.type)) return null;
  const hit = buildingEntry.nearestDoor(player.x, player.y);
  if (!hit) return null;
  const door = doorBook.ensure(hit.index, { kind: 'house' });
  if (hit.inside && door.open) {
    return null;
  }
  return {
    kind: 'enter-building',
    label: doorPromptLabel(door, lockpickTotal()),
    inside: hit.inside,
    door: hit.door,
    index: hit.index,
  };
}
function hideLockpickHud() {
  lockpickGame = null;
  lockpickHud.style.display = 'none';
}
function showLockpickHud(index) {
  const win = lockpickWindow((doorBook.get(index) || {}).pickAttempts || 0, survivalProfile.seed, index);
  lockpickGame = { index, t: 0, window: win };
  lockpickHud.style.display = 'block';
  const sweet = lockpickHud.querySelector('[data-lp="sweet"]');
  if (sweet) {
    sweet.style.left = (win.start * 100) + '%';
    sweet.style.width = ((win.end - win.start) * 100) + '%';
  }
}
function tickLockpickHud(dt) {
  if (!lockpickGame) return;
  lockpickGame.t += dt;
  const marker = 0.5 + 0.5 * Math.sin(lockpickGame.t * 5.4);
  const el = lockpickHud.querySelector('[data-lp="marker"]');
  if (el) el.style.left = 'calc(' + (marker * 100) + '% - 2px)';
  lockpickGame.marker = marker;
}
function attractHollowsFromNoise(x, y) {
  if (!survival || !survival.swarm) return;
  try {
    if (survival.swarm.spawnExtra()) {
      if (survival.hud) survival.hud.toast('That noise carried. Something heard it.', 2.6);
    }
  } catch (e) { /* swarm optional */ }
  void x; void y; void DOOR_NOISE_RADIUS_M;
}
function enterOrLeaveBuilding() {
  const act = nearestBuildingDoorHere();
  if (!act || !act.door) return false;
  const door = doorBook.ensure(act.index, { kind: 'house' });
  if (act.inside && door.open) {
    door.open = false;
    syncDoorCollision(act.index);
    sound('door-close');
    toast('Door closed', 1.2);
    return true;
  }
  if (door.open) {
    sound('door-open');
    return true;
  }
  if (door.state === DOOR_BARRICADED && !door.broken) {
    playActionClip('ForceDoor');
    const r = bashDoor(door);
    sound('hit');
    doorShakeT = 0.22;
    attractHollowsFromNoise(act.door.x, act.door.y);
    if (r.opened) {
      syncDoorCollision(act.index);
      sound('door-open');
      toast('Door smashed open', 1.6);
    } else {
      toast('Break door (' + Math.max(0, r.hitsNeeded - r.hits) + ')', 1.1);
    }
    return true;
  }
  if (door.state === DOOR_LOCKED && !door.unlocked) {
    if (lockpickTotal() <= 0) {
      toast('Locked — Need Lockpick', 1.6);
      sound('build-error');
      return true;
    }
    if (!lockpickGame || lockpickGame.index !== act.index) {
      showLockpickHud(act.index);
      playActionClip('Lockpick', { once: false, hold: 2.4 });
      toast('Tap Use in the gold zone', 1.4);
      return true;
    }
    const marker = lockpickGame.marker != null ? lockpickGame.marker : 0.5;
    const r = tryLockpick(door, lockpickTotal(), marker, lockpickGame.window);
    setLockpickTotal(r.lockpicks);
    hideLockpickHud();
    playActionClip(r.unlocked ? 'UnlockDoor' : 'Lockpick', { once: !r.unlocked ? false : true, hold: 0.8 });
    if (r.unlocked) {
      syncDoorCollision(act.index);
      sound('door-open');
      toast('Lock picked', 1.5);
    } else {
      sound(r.broken ? 'hit' : 'build-error');
      toast(r.broken ? 'Lockpick broke' : 'Pick slipped', 1.4);
    }
    saveProfileNow();
    return true;
  }
  const opened = openUnlockedDoor(door);
  if (opened.ok && door.open) {
    playActionClip('OpenDoor');
    syncDoorCollision(act.index);
    sound('door-open');
    toast('Door open — walk in', 1.4);
  }
  return true;
}
function toggleNearestDoor() {
  const act = nearestDoorHere();
  if (!act) return false;
  if (act.doorKind === 'house') {
    playActionClip(act.open ? 'OpenDoor' : 'OpenDoor');
    return baseHouseSetDoor(!act.open);
  }
  if (!base || !base.isLoaded()) return false;
  const piece = base.listPieces().find((p) => p.type === 'door' && gateKeyOf(p) === act.doorKey);
  if (!piece) return false;
  return setGateOpen(piece, !isGateOpen(piece));
}
// Buildable-door swing animation. Toggling rebuilds the piece at its final
// pose; setGateOpen records the swing and tickDoorAnimation steps the placed
// leaf pivot from the old angle to the new one. Collision already follows
// the toggled state.
let doorSwing = null;
function startDoorSwing(piece, open) {
  if (!piece || piece.type !== 'door' || !base) { doorSwing = null; return; }
  const fp = base.footprint(piece.type, piece.cell, piece.rot);
  if (!fp) { doorSwing = null; return; }
  let pivot = null;
  let bestD = 1.6;
  scene.traverse((o) => {
    if (!o || (o.name !== 'base-door-leaf-pivot' && o.name !== 'house-door-leaf-pivot')) return;
    const wp = new THREE.Vector3();
    o.getWorldPosition(wp);
    const d = Math.hypot(wp.x - fp.cx, wp.z + fp.cy);
    if (d < bestD) { bestD = d; pivot = o; }
  });
  if (!pivot) { doorSwing = null; return; }
  const to = open ? DOOR_OPEN_RAD : 0;
  pivot.rotation.y = open ? 0 : DOOR_OPEN_RAD;
  doorSwing = { pivot, to };
}
function tickDoorAnimation(dt) {
  if (!doorSwing) return;
  const pivot = doorSwing.pivot;
  pivot.rotation.y = stepDoorAngle(pivot.rotation.y, doorSwing.to, dt);
  if (pivot.rotation.y === doorSwing.to) doorSwing = null;
}
function baseRotateSelected() {
  const fails0 = baseStorageFailures;
  const r = base.rotateSelected();
  if (r && r.ok) {
    noteSaveOutcome(baseStorageFailures <= fails0);
    rebuildBaseColliders();
    sound('build-rotate');
  }
  return r;
}
// Phase D (§5): piece `hp` is stored but never damaged by the module and the
// design specifies no piece decay rate (SURVIVAL_DESIGN.md only decays
// heat), so no decay timer is invented here — only the repair action the
// design names: pieces "repair with wood and metal", destroyed pieces at
// "half-cost repair" (SURVIVAL_DESIGN.md:326-328). Pro-rata: ceil(cost*missing), capped at half cost,
// (ceil per resource), full hp restore, shell-side via a
// load(serialize()) round-trip with the mutated piece (the module has no
// hp setter). D6 applies: if the save fails, revert and never charge.
function repairCostOf(type, hp, maxHpArg, tierArg) {
  const rec = base ? base.listTypes().find(r => r.type === type) : null;
  const tier = tierOf(tierArg);
  const maxHp = maxHpArg > 0 ? maxHpArg : maxHpOf(type, tier);
  const h = Number.isFinite(Number(hp)) ? Number(hp) : maxHp;
  return repairCostFor(rec || { hp: 100, cost: {} }, tier, h);
}
function repairSelectedPiece() {
  if (!base) return false;
  const sel = base.getSelected();
  if (!sel) { toast('Select a piece to repair', 1.7); sound('build-error'); return false; }
  const rec = base.listTypes().find(r => r.type === sel.type);
  const tier = tierOf(sel);
  const maxHp = maxHpOf(sel.type, tier);
  if (sel.hp >= maxHp) { toast(recLabel(sel.type) + ' is undamaged', 1.7); sound('build-error'); return false; }
  const cost = repairCostOf(sel.type, sel.hp, maxHp, tier);
  if (!canAfford(cost)) { toast('Repair needs ' + missingCost(cost), 2); sound('build-error'); return false; }
  const fails0 = baseStorageFailures;
  const snapshot = base.serialize();
  const data = base.serialize();
  data.pieces[sel.index].hp = maxHp;
  data.pieces[sel.index].tier = tier;
  const lr = base.load(data);
  if (!lr || lr.ok === false) { toast('Repair failed', 2); sound('build-error'); return false; }
  if (baseStorageFailures > fails0 || !base.save()) {
    base.load(snapshot);
    rebuildBaseColliders();
    refreshPalette();
    toast('Repair not saved — not charged', 2.5);
    sound('build-error');
    noteSaveOutcome(false);
    return false;
  }
  payCost(cost);
  noteSaveOutcome(saveInventory());
  sound('build-repair');
  const fp = base.footprint(sel.type, sel.cell, sel.rot);
  if (fp) { base.selectAt(fp.cx, fp.cy); vfxBuildDust(fp.cx, fp.cy); } // load() cleared the selection
  rebuildBaseColliders();
  refreshPalette();
  syncBaseStash();
  toast('Repaired ' + recLabel(sel.type) + ' Tier ' + tier + ' · hp ' + maxHp, 1.8);
  return true;
}
function baseRepairAllInfo() {
  if (!base || !base.isLoaded()) return { count: 0, cost: {}, pieces: [] };
  const cost = {};
  const list = [];
  let lastName = '', lastRubble = false;
  for (const p of base.listPieces()) {
    if (!p || p.index == null) continue;
    const tier = tierOf(p);
    const maxHp = maxHpOf(p.type, tier);
    const hp = Number.isFinite(p.hp) ? p.hp : maxHp;
    if (hp >= maxHp) continue;
    const c = repairCostOf(p.type, hp, maxHp, tier);
    for (const [k, v] of Object.entries(c)) cost[k] = (cost[k] || 0) + v;
    list.push(p.index);
    const rec = base.listTypes().find((r) => r.type === p.type);
    lastName = (rec && rec.label) || p.type;
    lastRubble = hp <= 0;
  }
  return { count: list.length, cost, pieces: list, label: list.length === 1 ? lastName : '', rubble: list.length === 1 && lastRubble };
}
function baseRepairAll() {
  if (!base) return false;
  const info = baseRepairAllInfo();
  if (!info.count) { toast('Nothing to repair', 1.7); sound('build-error'); return false; }
  if (!canAfford(info.cost)) { toast('Repair all needs ' + missingCost(info.cost), 2.2); sound('build-error'); return false; }
  const fails0 = baseStorageFailures;
  const snapshot = base.serialize();
  const data = base.serialize();
  const selBefore = base.getSelected();
  for (const idx of info.pieces) {
    const p = data.pieces[idx];
    if (!p) continue;
    const tier = tierOf(p);
    p.tier = tier;
    p.hp = maxHpOf(p.type, tier);
  }
  const lr = base.load(data);
  if (!lr || lr.ok === false) { toast('Repair all failed', 2); sound('build-error'); return false; }
  if (baseStorageFailures > fails0 || !base.save()) {
    base.load(snapshot);
    rebuildBaseColliders();
    refreshPalette();
    toast('Repair all not saved — not charged', 2.5);
    sound('build-error');
    noteSaveOutcome(false);
    return false;
  }
  payCost(info.cost);
  noteSaveOutcome(saveInventory());
  sound('build-repair');
  if (selBefore) {
    const fp = base.footprint(selBefore.type, selBefore.cell, selBefore.rot);
    if (fp) base.selectAt(fp.cx, fp.cy);
  }
  rebuildBaseColliders();
  refreshPalette();
  syncBaseStash();
  const costStr = Object.entries(info.cost).map(([k, v]) => v + ' ' + k).join(' ');
  toast('Repaired ' + info.count + ' piece' + (info.count === 1 ? '' : 's') + ' for ' + costStr, 2.2);
  return true;
}
function baseUpgradeSelected() {
  if (!base) return false;
  const sel = base.getSelected();
  if (!sel) { toast('Select a piece to upgrade', 1.7); sound('build-error'); return false; }
  const tier = tierOf(sel);
  if (tier >= TIER_MAX) {
    toast(recLabel(sel.type) + ' is already Tier ' + TIER_MAX + ' · ' + tierLabel(TIER_MAX), 1.9);
    sound('build-error');
    return false;
  }
  if (!(sel.hp > 0)) { toast('Repair the rubble before upgrading it', 2); sound('build-error'); return false; }
  const rec = base.listTypes().find(r => r.type === sel.type);
  const cost = upgradeCost(rec, tier + 1);
  if (!canAfford(cost)) { toast('Upgrade needs ' + missingCost(cost), 2); sound('build-error'); return false; }
  const fails0 = baseStorageFailures;
  const snapshot = base.serialize();
  const data = base.serialize();
  const p = data.pieces[sel.index];
  if (!p) return false;
  const oldMax = maxHpOf(sel.type, tier);
  const newMax = maxHpOf(sel.type, tier + 1);
  const oldHp = Number.isFinite(p.hp) ? p.hp : oldMax;
  p.tier = tier + 1;
  p.hp = Math.max(1, Math.min(newMax, Math.round((oldHp / oldMax) * newMax)));
  const lr = base.load(data);
  if (!lr || lr.ok === false) { toast('Upgrade failed', 2); sound('build-error'); return false; }
  if (baseStorageFailures > fails0 || !base.save()) {
    base.load(snapshot);
    rebuildBaseColliders();
    refreshPalette();
    toast('Upgrade not saved — not charged', 2.5);
    sound('build-error');
    noteSaveOutcome(false);
    return false;
  }
  payCost(cost);
  noteSaveOutcome(saveInventory());
  sound('build-place');
  const fp = base.footprint(sel.type, sel.cell, sel.rot);
  if (fp) base.selectAt(fp.cx, fp.cy);
  rebuildBaseColliders();
  refreshPalette();
  syncBaseStash();
  toast(recLabel(sel.type) + ' upgraded to Tier ' + (tier + 1) + ' · ' + tierLabel(tier + 1) + ' · HP ' + newMax, 2.4);
  return true;
}
function baseCraftRecipe(id) {
  if (!base) return false;
  const rec = recipeById(id);
  if (!rec) return false;
  const sel = base.getSelected();
  const benches = base.listPieces().filter(p => p.type === 'workbench' && p.hp > 0 && tierOf(p) >= rec.tier);
  const gate = gateFor(rec.id);
  if (!gate.ok) {
    toast(gate.message + ' (or salvage junk at a workbench)', 2.6);
    sound('build-error');
    return false;
  }
  const bench = (sel && benches.find(p => p.index === sel.index)) || benches[0];
  if (!bench) { toast('Needs an intact Tier ' + rec.tier + ' workbench', 2); sound('build-error'); return false; }
  if (!canAfford(rec.cost)) { toast(rec.name + ' needs ' + missingCost(rec.cost), 2); sound('build-error'); return false; }
  const benchTier = tierOf(bench);
  if (rec.effect === 'heal') {
    if (state.health >= 100) { toast('Health is already full', 1.7); sound('build-error'); return false; }
    const paidHeal = payCost(rec.cost);
    if (!saveInventory()) {
      paidHeal.restore();
      refreshPalette();
      toast('Craft not saved — not charged', 2.5);
      sound('build-error');
      return false;
    }
    const econ = survivalProfile.economy || (survivalProfile.economy = { version: 2, learned: [], crafted: {}, salvaged: 0 });
    econ.crafted[rec.id] = (Math.round(Number(econ.crafted[rec.id]) || 0) + 1);
    saveProfileNow();
    state.health = Math.min(100, state.health + rec.amount);
    noteSaveOutcome(true);
    sound('build-repair');
    refreshPalette();
    syncBaseStash();
    toast(rec.name + ' used · +' + rec.amount + ' health', 2);
    return true;
  }
  // Repair-based crafts share the save-guarded round trip: mutate -> load ->
  // save -> charge wallet; any failure restores the snapshot and charges nothing.
  const fails0 = baseStorageFailures;
  const snapshot = base.serialize();
  let data = base.serialize();
  const selBefore = base.getSelected();
  let summary = '';
  if (rec.effect === 'repair30') {
    const targets = []
      .concat(base.listPieces())
      .filter(p => p.hp < maxHpOf(p.type, tierOf(p)));
    if (!targets.length) { toast('No damaged pieces', 1.7); sound('build-error'); return false; }
    data = base.serialize();
    for (const t of targets) {
      const p = data.pieces[t.index];
      if (!p) continue;
      const tier = tierOf(p);
      const maxHp = maxHpOf(p.type, tier);
      p.tier = tier;
      p.hp = Math.min(maxHp, (Number.isFinite(p.hp) ? p.hp : maxHp) + rec.amount);
    }
    summary = rec.name + ': +' + rec.amount + ' HP to ' + targets.length + ' piece' + (targets.length === 1 ? '' : 's');
  } else if (rec.effect === 'harden') {
    const barriers = base.listPieces()
      .filter(p => ['wall', 'gate', 'door', 'fence'].includes(p.type) && p.hp > 0 && tierOf(p) < TIER_MAX);
    if (!barriers.length) { toast('No barrier can be hardened', 2); sound('build-error'); return false; }
    barriers.sort((a, b) => (a.hp - b.hp)
      || ((a.hp / maxHpOf(a.type, tierOf(a))) - (b.hp / maxHpOf(b.type, tierOf(b)))));
    const t = barriers[0];
    const tier = tierOf(t);
    const p = data.pieces[t.index];
    if (!p) return false;
    const oldMax = maxHpOf(t.type, tier);
    const newMax = maxHpOf(t.type, tier + 1);
    const oldHp = Number.isFinite(p.hp) ? p.hp : oldMax;
    p.tier = tier + 1;
    p.hp = Math.max(1, Math.min(newMax, Math.round((oldHp / oldMax) * newMax)));
    summary = rec.name + ': ' + recLabel(t.type) + ' -> Tier ' + (tier + 1) + ' ' + tierLabel(tier + 1);
  } else {
    return false;
  }
  const lr = base.load(data);
  if (!lr || lr.ok === false) { toast(rec.name + ' failed', 2); sound('build-error'); return false; }
  if (baseStorageFailures > fails0 || !base.save()) {
    base.load(snapshot);
    rebuildBaseColliders();
    refreshPalette();
    toast('Craft not saved — not charged', 2.5);
    sound('build-error');
    noteSaveOutcome(false);
    return false;
  }
  const paidCraft = payCost(rec.cost);
  if (!saveInventory()) {
    paidCraft.restore();
    base.load(snapshot);
    base.save();
    rebuildBaseColliders();
    refreshPalette();
    toast('Craft not saved — not charged', 2.5);
    sound('build-error');
    return false;
  }
  const econ2 = survivalProfile.economy || (survivalProfile.economy = { version: 2, learned: [], crafted: {}, salvaged: 0 });
  econ2.crafted[rec.id] = (Math.round(Number(econ2.crafted[rec.id]) || 0) + 1);
  saveProfileNow();
  noteSaveOutcome(true);
  sound('build-repair');
  if (selBefore) {
    const fp = base.footprint(selBefore.type, selBefore.cell, selBefore.rot);
    if (fp) base.selectAt(fp.cx, fp.cy);
  }
  rebuildBaseColliders();
  refreshPalette();
  syncBaseStash();
  toast(summary + ' (workbench Tier ' + benchTier + ')', 2.4);
  return true;
}
function recLabel(type) {
  if (!base) return type;
  const rec = base.listTypes().find(r => r.type === type);
  return rec && rec.label ? rec.label : type;
}
// ------------------------------------------------- Phase E1: night raid ----
// Abstracted night raid (docs/SURVIVAL_PHASE_E_SPEC.md §§2,5 E1; design
// SURVIVAL_DESIGN.md:318-336): no raider actors in E1 — this resolver is the
// damage contract future raiders call. E-D1 adopted: night-4 gate (day
// increments at the finishSurvival day boundary, consumed at dawn;
// persisted in rsw.survival.v1 (E2 T2); __rsw.survivalDay is the probe
// bridge seeded from that store) plus the __rsw.forceRaidNight probe override. Damage uses the Phase D
// serialize()->mutate->load() round-trip (the module has no hp setter),
// batched into one load and D6-gated like repair: a failed save reverts the
// whole raid (raid damage is not a charge, but a half-saved raid that
// resurrects on reload would be worse).
let survivalDay = 1;
let lastStashSyncAt = 0;
let raidEndedAtDawn = false;
let raidAutoResolved = false;
let raidGoldenWarned = false;
let raidDuskWarned = false;
let raidObjectiveHold = '';
let pendingDawn = null; // dawn UI deferred while building (skyhoist)
let dawnWarned = false; // save-fail dawn warning fired this streak (dawnorder S0)
let lastRaidReport = null;
const RAID_DMG = { gate: 45, fence: 30, fenceChip: 10, stash: 25, workbench: 20, water_collector: 15, campfire: 10, garden_plot: 10, bedroll: 5 };
// E2 T5: S(day) = min(7, 3 + floor((day-4)/2)) — days <=5 floor at S=3 (the
// tier damage table is S=3-based); cadence every 3rd night from day 4. Cap 7
// (pacing audit R2): max gate dmg 105 < 120 hp, so a repaired gate is never
// one-shot.
function raidStrength(day) {
  const d = Math.round(Number(day === undefined ? raidDayNow() : day)) || 1;
  return Math.min(7, 3 + Math.max(0, Math.floor((d - 4) / 2)));
}
function raidDayNow() {
  const d = window.__rsw ? Math.round(Number(window.__rsw.survivalDay)) : NaN;
  return Number.isFinite(d) && d >= 1 ? d : survivalDay;
}
function isRaidNight() {
  // Slice 3 night ramp: nights 1-3 have no raid (quiet, a little quiet,
  // scripted door beat); first raider is night 4. Probe force still works.
  return !!(window.__rsw && window.__rsw.forceRaidNight) || isRaidNightRamp(raidDayNow());
}
function rampRaidCount() {
  return (window.__rsw && window.__rsw.forceRaidNight)
    ? Math.max(1, nightProfile(raidDayNow()).raidCount)
    : nightProfile(raidDayNow()).raidCount;
}
function maxHpOf(type, tier) {
  if (!base) return tierMaxHp(100, tier || 1);
  const rec = base.listTypes().find(r => r.type === type);
  return tierMaxHp(rec || { hp: 100 }, tier || 1);
}
function raidHasBase() {
  if (!base || !baseReady) return false;
  const site = base.getSite();
  return !!(site && claimedBaseId() === site.id);
}
function setRaidWarningUi(on) {
  if (baseBuildUi && typeof baseBuildUi.setRaidWarning === 'function') baseBuildUi.setRaidWarning(!!on);
}
function raidScaled(amount, day, scale) {
  const s = Number.isFinite(Number(scale)) ? Number(scale) : 1;
  return Math.round(amount * raidStrength(day) / 3 * s);
}
// Dusk Interest: stored food and fuel, light, smoke and quiet. It scales raids
// modestly around a neutral score of 4 (0.80x..1.30x), so a rich, lit, noisy
// base draws more raiders and a lean, dark, quiet one draws fewer.
function duskInterest() {
  let food = Math.max(0, Number(stockNow().food) || 0);
  let fuel = Math.max(0, Number(stockNow().fuel) || 0);
  if (survival && survival.loot && typeof survival.loot.inventory === 'function') {
    try {
      const h = survival.loot.inventory() || {};
      food += Math.max(0, Number(h.food) || 0);
      fuel += Math.max(0, Number(h.fuel) || 0);
    } catch (e) { /* haul stays out of the score */ }
  }
  // Crate food/fuel already counted via stockNow() above.
  let light = 0, smoke = 0, quiet = 0;
  if (base && base.isLoaded && base.isLoaded()) {
    const pieces = base.listPieces();
    const has = (t) => pieces.some(p => p.type === t && p.hp > 0);
    if (has('campfire')) { light += 1; smoke += 1; }
    const closed = pieces.some(p => (p.type === 'gate' || p.type === 'door') && p.hp > 0 && !isGateOpen(p));
    if (closed) quiet += 1;
  }
  if (baseHouse) {
    const op = baseHouse.getOpening('front_door');
    if (op && op.tier > 0) quiet += 1;
    if (baseHouse.comfort() >= 4) quiet += 1;
  }
  quiet = Math.min(2, quiet);
  const foodPts = Math.min(4, Math.floor(food / 2));
  const fuelPts = Math.min(3, Math.floor(fuel / 5));
  const score = foodPts + fuelPts + light + smoke + quiet;
  const scale = Math.max(0.8, Math.min(1.3, 1 + (score - 4) * 0.05));
  const band = interestBandForScore(score);
  return { score, scale, food, fuel, foodPts, fuelPts, light, smoke, quiet, band: band.label, bandLine: band.line };
}
// Comfort: a lit, barricaded, rested base gives a next-day skateboard buff.
// Score 3+ (for example one barricaded door + a bedroll, or two barricaded
// openings + a campfire) is enough.
function computeComfort() {
  let score = 0;
  const bits = [];
  if (baseHouse) {
    const hc = baseHouse.comfort();
    if (hc) { score += hc; bits.push('house'); }
  }
  if (base && base.isLoaded && base.isLoaded()) {
    const pieces = base.listPieces();
    const has = (t) => pieces.some(p => p.type === t && p.hp > 0);
    if (has('campfire')) { score += 2; bits.push('fire'); }
    if (has('bedroll')) { score += 1; bits.push('bed'); }
    if (has('garden_plot')) { score += 1; bits.push('garden'); }
    if (has('water_collector')) { score += 1; bits.push('water'); }
    // Mend board comfort (mend_building board_rack: board 2 on its 0..10
    // scale) at this scale, where a bedroll is 1: a racked board counts.
    if (has('board_rack')) { score += 1; bits.push('board rack'); }
  }
  return { score, buff: score >= 3, bits };
}
// Raid telegraph channel (overlap audit H2): raid warnings ride a dedicated
// banner (inline-styled here, visible in survival regardless of the #toast
// CSS) with toast() kept as secondary. Sits below the survival #toast slot
// (index.html body.survival-mode #toast top:172px) so the stack reads
// objective → toast → banner without overlap.
const raidBannerEl = document.createElement('div');
raidBannerEl.id = 'raid-banner';
raidBannerEl.style.cssText = 'position:fixed;left:50%;transform:translateX(-50%);' +
  'top:calc(210px + env(safe-area-inset-top,0px));width:min(92vw,560px);box-sizing:border-box;' +
  'padding:9px 14px;text-align:center;font:800 14px/1.35 system-ui,sans-serif;color:#ffe9d6;' +
  'background:rgba(60,12,8,.92);border:1px solid #e08a5a;border-radius:10px;' +
  'z-index:30;display:none;pointer-events:none;';
document.body.appendChild(raidBannerEl);
let raidBannerTimer = null;
function raidSay(text, seconds) {
  const secs = Math.max(0.3, Number(seconds) || 2);
  // The raid banner owns the top slot: clear a stale toast so the two never stack.
  try { toastEl.style.opacity = '0'; state.messageTimer = 0; } catch (e) {}
  raidBannerEl.textContent = text;
  raidBannerEl.style.display = 'block';
  if (raidBannerTimer) clearTimeout(raidBannerTimer);
  raidBannerTimer = setTimeout(() => { raidBannerEl.style.display = 'none'; }, secs * 1000);
  // In survival the HUD objective line already carries the message, so the
  // banner is the single raid channel (no toast stacking on a phone).
  if (!state.survival) toast(text, secs);
}
function hideRaidBanner() {
  raidBannerEl.style.display = 'none';
  if (raidBannerTimer) { clearTimeout(raidBannerTimer); raidBannerTimer = null; }
}
function applyBaseDamage(entries) {
  if (!base || !base.isLoaded()) return { ok: false, applied: [] };
  const byIndex = new Map();
  for (const e of entries || []) {
    const idx = e && Math.round(Number(e.index));
    const amt = e && Number(e.amount);
    if (!Number.isFinite(idx) || !Number.isFinite(amt) || amt <= 0) continue;
    byIndex.set(idx, (byIndex.get(idx) || 0) + amt);
  }
  if (!byIndex.size) return { ok: true, applied: [] };
  const fails0 = baseStorageFailures;
  const snapshot = base.serialize();
  const selBefore = base.getSelected();
  const data = base.serialize();
  const applied = [];
  for (const [idx, amt] of byIndex) {
    const piece = data.pieces[idx];
    if (!piece) continue;
    const tier = tierOf(piece);
    const maxHp = maxHpOf(piece.type, tier);
    const before = Number.isFinite(piece.hp) ? piece.hp : maxHp;
    const after = Math.max(0, Math.min(maxHp, before - amt));
    piece.hp = after;
    piece.tier = tier;
    applied.push({ index: idx, type: piece.type, label: recLabel(piece.type), amount: Math.round(before - after), hp: after, maxHp, tier, destroyed: after <= 0 });
  }
  if (!applied.length) return { ok: true, applied: [] };
  const lr = base.load(data);
  if (!lr || lr.ok === false) {
    base.load(snapshot);
    rebuildBaseColliders();
    refreshPalette();
    raidSay('Damage not saved — reverted', 2.5);
    sound('build-error');
    noteSaveOutcome(false);
    return { ok: false, applied: [] };
  }
  if (baseStorageFailures > fails0 || !base.save()) {
    base.load(snapshot);
    rebuildBaseColliders();
    refreshPalette();
    raidSay('Damage not saved — reverted', 2.5);
    sound('build-error');
    noteSaveOutcome(false);
    return { ok: false, applied: [] };
  }
  rebuildBaseColliders();
  if (selBefore) {
    const fp = base.footprint(selBefore.type, selBefore.cell, selBefore.rot);
    if (fp) base.selectAt(fp.cx, fp.cy);
  }
  refreshPalette();
  return { ok: true, applied };
}
// Shell-side applyDamage contract (spec §2.6 shape, round-trip mechanism):
// future raider actors call this per hit; the raid resolver batches via
// applyBaseDamage. hp clamps to 0..maxHp; destroyed pieces stay destroyed.
function applyDamage(index, amount) {
  const r = applyBaseDamage([{ index, amount }]);
  const a = r.applied && r.applied[0];
  if (!r.ok || !a) return { ok: false, index, type: null, hp: null, destroyed: false };
  return { ok: true, index: a.index, type: a.type, hp: a.hp, maxHp: a.maxHp, destroyed: a.destroyed, amount: a.amount };
}
// ---- Lee Street house raid bridge -----------------------------------------
// Night raiders and the siege forecast see the real base pieces plus the
// barricaded house openings as pseudo pieces (stable indices >= 100000).
function houseInRaidBase() {
  if (!baseHouse) return false;
  const claimed = claimedBaseId();
  if (claimed === HOME_1205_SITE_ID) return true;
  if (claimed) return false;
  const site = base && base.getSite ? base.getSite() : null;
  return !!(site && site.id === HOME_1205_SITE_ID);
}
function raidDefensePieces() {
  const real = (base && base.isLoaded && base.isLoaded() && base.listPieces) ? base.listPieces() : [];
  if (!houseInRaidBase()) return real;
  return real.concat(houseRaidPieces(baseHouse));
}
function raidFootprintOf(p) {
  if (p && p.houseOpening && p.footprint) return p.footprint;
  return base ? base.footprint(p.type, p.cell, p.rot) : null;
}
function raidMaxHpOf(p) {
  if (p && p.houseOpening) return Number(p.maxHp) > 0 ? Number(p.maxHp) : 100;
  return maxHpOf(p.type, tierOf(p));
}
function raidLabelOf(p) {
  if (p && p.houseOpening) return p.label || p.houseOpening;
  return recLabel(p.type);
}
function raidIsGateOpen(p) {
  return !!(p && !p.houseOpening && isGateOpen(p));
}
function raidApplyDamage(index, amount) {
  if (Number(index) >= HOUSE_RAID_INDEX_BASE) {
    const id = OPENING_IDS[Number(index) - HOUSE_RAID_INDEX_BASE];
    const spec = id ? BASE_HOUSE_SPEC.openings[id] : null;
    if (!baseHouse || !id || !spec) return { ok: false, index, type: null, hp: null, destroyed: false };
    const r = baseHouse.damage(id, amount);
    if (!r || !r.ok) return { ok: false, index, type: spec.kind, hp: null, destroyed: false };
    saveBaseHouseState();
    if (r.destroyed) rebuildBaseColliders();
    if (baseBuildUi && baseBuildUi.refresh) baseBuildUi.refresh();
    return {
      ok: true, index: Number(index), type: spec.kind, hp: r.hp, maxHp: r.maxHp,
      destroyed: !!r.destroyed, amount: r.applied, tier: r.tier,
    };
  }
  return applyDamage(index, amount);
}
// E2 T4 (balance §4.4): steal min(2, floor(largest/2), floor(total/10)) from
// the largest wallet stock — the floor(largest/2) term leaves >=1 behind.
// D6: the deduction only sticks if the wallet save verifies, as a charge.
function stealFromWallet() {
  let best = 'wood';
  for (const k of ['wood', 'cloth', 'metal']) {
    if ((inventory[k] || 0) > (inventory[best] || 0)) best = k;
  }
  const total = ['wood', 'cloth', 'metal'].reduce((s, k) => s + Math.max(0, inventory[k] | 0), 0);
  const amt = Math.min(2, Math.floor(Math.max(0, inventory[best] | 0) / 2), Math.floor(total / 10));
  if (!amt) return { res: best, amount: 0 };
  inventory[best] -= amt;
  if (!saveInventory()) {
    inventory[best] += amt;
    return { res: best, amount: 0, notSaved: true };
  }
  refreshPalette();
  return { res: best, amount: amt };
}
// E3a (§1.2 B+): death penalty is exactly 1 from the largest wallet stock
// (floor 0, only if the wallet is non-empty; ties keep stealFromWallet's
// wood>cloth>metal order), through the same save-verified path: if the
// wallet save fails the deduction rolls back in memory and a toast fires.
function deathPenaltyFromWallet() {
  let best = 'wood';
  for (const k of ['wood', 'cloth', 'metal']) {
    if ((inventory[k] || 0) > (inventory[best] || 0)) best = k;
  }
  if (!((inventory[best] || 0) > 0)) return { res: best, amount: 0 };
  inventory[best] -= 1;
  if (!saveInventory()) {
    inventory[best] += 1;
    toast('Death penalty not saved — no deduction', 2.5);
    return { res: best, amount: 0, notSaved: true };
  }
  refreshPalette();
  return { res: best, amount: 1 };
}
// Allocation (spec §2.2-2.3; amounts scale by raidStrength(day)/3): a closed intact gate absorbs 45 and the
// first intact fence chips 10, nothing interior, no steal. Otherwise the
// first intact fence takes the 30 breach share (overflow past 0 spills to
// the stash) and interior pieces take their shares scaled by defense:
// each intact gate/fence cuts interior damage 25%, floored at 0.25 (§2.2.5).
function resolveRaidNight(reason) {
  if (!base || !base.isLoaded()) return { ok: false, damaged: [], stolen: null, lines: [] };
  const day = raidDayNow();
  const interest = duskInterest();
  const scale = interest.scale;
  const pieces = base.listPieces();
  const intact = p => p.hp > 0;
  const firstOf = type => pieces.find(p => p.type === type && intact(p)) || null;
  const closedGate = pieces.find(p => p.type === 'gate' && intact(p) && !isGateOpen(p)) || null;
  const entries = [];
  const add = (p, amt) => { if (p && amt > 0) entries.push({ index: p.index, amount: amt }); };
  let stealEligible = false;
  if (closedGate) {
    add(closedGate, raidScaled(RAID_DMG.gate, day, scale));
    add(firstOf('fence'), raidScaled(RAID_DMG.fenceChip, day, scale));
  } else {
    const fence = firstOf('fence');
    let spill = 0;
    if (fence) {
      const amt = raidScaled(RAID_DMG.fence, day, scale);
      add(fence, amt);
      if (fence.hp - amt <= 0) spill = amt - fence.hp;
    }
    const intactPerim = pieces.filter(p => (p.type === 'gate' || p.type === 'fence') && intact(p)).length;
    const factor = Math.max(0.25, 1 - 0.25 * intactPerim);
    const stash = firstOf('stash');
    if (stash && spill > 0) add(stash, spill);
    const interior = (type, amt) => add(firstOf(type), Math.round(raidScaled(amt, day, scale) * factor));
    interior('stash', RAID_DMG.stash);
    interior('workbench', RAID_DMG.workbench);
    interior('water_collector', RAID_DMG.water_collector);
    interior('campfire', RAID_DMG.campfire);
    interior('garden_plot', RAID_DMG.garden_plot);
    interior('bedroll', RAID_DMG.bedroll);
    stealEligible = !!stash;
  }
  const res = applyBaseDamage(entries);
  if (!res.ok) return { ok: false, damaged: [], stolen: null, lines: [] };
  const stolen = stealEligible ? stealFromWallet() : null;
  const lines = [];
  // The Lee Street house barricades are raid targets too (door first, then
  // windows). Only an existing barricade has HP; an open/closed bare door is
  // just a door. Weather wear is handled at dawn, never here.
  const houseLines = [];
  if (baseHouse && claimedBaseId() === HOME_1205_SITE_ID) {
    const target = baseHouse.raidTarget();
    if (target) {
      const baseHit = target.kind === 'door' ? RAID_DMG.gate : 20;
      const amt = raidScaled(baseHit, day, scale);
      const hr = baseHouse.damage(target.id, amt);
      if (hr && hr.ok && hr.applied > 0) {
        const spec = BASE_HOUSE_SPEC.openings[target.id];
        saveBaseHouseState();
        houseLines.push((spec ? spec.label : target.id) + ' barricade -' + hr.applied + ' hp (' + hr.hp + '/' + (hr.maxHp || 0) + ')' + (hr.destroyed ? ' BREACHED' : ''));
        if (hr.destroyed) rebuildBaseColliders();
      }
    }
  }
  if (!res.applied.length && !stolen && !houseLines.length) lines.push('Night raid: no base pieces hit.');
  for (const d of res.applied) {
    const costStr = Object.entries(repairCostOf(d.type, d.hp, d.maxHp, d.tier)).map(([k, v]) => v + ' ' + k).join(' ');
    lines.push(d.label + ' -' + d.amount + ' hp (' + d.hp + '/' + d.maxHp + ')' + (d.destroyed ? ' DESTROYED' : '') + (costStr ? ' · repair ' + costStr : ''));
  }
  for (const l of houseLines) lines.push(l);
  if (stolen) lines.push(stolen.amount > 0 ? ('Stolen: ' + stolen.amount + ' ' + stolen.res) : 'Nothing stolen.');
  const outReason = reason === 'death' ? 'died' : (reason || 'raid');
  if (outReason === 'died') lines.push('You went down before dawn. The raid stopped.');
  const report = { ok: true, reason: outReason, day, forced: !!(window.__rsw && window.__rsw.forceRaidNight), damaged: res.applied, stolen, lines, interest };
  lastRaidReport = report;
  saveSurvivalStore({ lastReport: report }); // E3a §1.1: dawn report survives reload
  archiveActiveSite();
  const msg = 'Night raid! ' + lines.join(' ');
  raidSay(msg, state.survival ? 6 : 3.5);
  return report;
}
// Golden/Dusk telegraphs at day-progress crossings on raid nights, plus a
// sound-free flash on the claimed base marker. The HUD objective line stays
// on the warning (and then the live raid line) until dawn. Only players with
// a claimed base get the warning because only their base can be raided.
function raidTelegraphTick(progress) {
  const raid = survival && survival.nightRaid ? survival.nightRaid : null;
  const raidActive = !!(raid && raid.isActive && raid.isActive());
  if (state.survival && raidActive) {
    if (!raidEndedAtDawn) setRaidWarningUi(true);
    return;
  }
  if (!state.survival || !survival || raidAutoResolved) return;
  if (!isRaidNight()) {
    // Quiet/event nights still get evening guidance (slice 3): what tonight
    // is, barricade/bed/sleep — this is what kills the Day-1 dead time.
    const day = raidDayNow();
    const ctx = { hasBed: !!nearBedPiece(true), doorTier: (baseHouse && baseHouse.getOpening('front_door') || {}).tier || 0 };
    if (!raidGoldenWarned && progress >= 0.5) {
      raidGoldenWarned = true;
      survival.hud.toast(eveningPrompt(day, 'golden', ctx), 5);
    }
    if (!raidDuskWarned && progress >= 0.75) {
      raidDuskWarned = true;
      survival.hud.toast(duskWarning(day, { barricaded: homeBarricaded(), lit: homeLit(), deadlineNight: 0, raidCount: 0 }), 5);
    }
    return;
  }
  if (!raidHasBase() && !(window.__rsw && window.__rsw.forceRaidNight)) return;
  const count = rampRaidCount();
  // F7: night 1 (one slow Hallow) and the Shepherd deadline night use their own
  // readable evening lines; raider nights keep the raider text below.
  const kindNow = nightKindFor(raidDayNow(), { deadlineNight: deadlineNightNow() });
  if (kindNow === 'hallow' || kindNow === 'shepherd') {
    const fctx = { barricaded: homeBarricaded(), lit: homeLit(), hasBed: !!nearBedPiece(true), deadlineNight: deadlineNightNow(), raidCount: count };
    if (!raidGoldenWarned && progress >= 0.5) {
      raidGoldenWarned = true;
      const text = goldenWarning(raidDayNow(), fctx);
      raidObjectiveHold = text;
      survival.hud.setObjective(text);
      if (kindNow === 'shepherd') raidSay(SHEPHERD_NIGHT_LINE, 7);
      setRaidWarningUi(true);
    }
    if (!raidDuskWarned && progress >= 0.75) {
      raidDuskWarned = true;
      const text = duskWarning(raidDayNow(), fctx);
      raidObjectiveHold = text;
      survival.hud.setObjective(text);
      survival.hud.toast(text, 6);
      if (kindNow === 'shepherd') raidSay(SHEPHERD_NIGHT_LINE, 7);
      setRaidWarningUi(true);
    }
    if (progress >= 0.5) setRaidWarningUi(true);
    return;
  }
  if (!raidGoldenWarned && progress >= 0.5) {
    raidGoldenWarned = true;
    const text = 'Tonight: ' + count + ' raiders will hit your base. Get home and repair.';
    raidObjectiveHold = text;
    survival.hud.setObjective(text);
    setRaidWarningUi(true);
  }
  if (!raidDuskWarned && progress >= 0.75) {
    raidDuskWarned = true;
    const info = baseRepairAllInfo();
    let text = 'Night falls soon — ' + count + ' raiders coming. Get home and repair!';
    if (info.count) {
      const costStr = Object.entries(info.cost).map(([k, v]) => v + ' ' + k).join(' ');
      text = 'Night falls soon — ' + info.count + ' damaged piece' + (info.count === 1 ? '' : 's')
        + '. Repair all costs ' + costStr + '. Raiders: ' + count + '.';
    }
    text += ' ' + duskInterest().bandLine + ' Sleep in your bed to skip it safely, or hold the door.';
    raidObjectiveHold = text;
    survival.hud.setObjective(text);
    setRaidWarningUi(true);
  }
  if (progress >= 0.5) setRaidWarningUi(true);
}
// Claim/switch flow (§2): archive the active layout first (so a switch can
// never lose it), then — for another site — require the player to be
// standing inside its polygon (the walk-to claim), selectSite() in the
// module, and load() that site's archived payload (empty if never built).
function allBaseSites() {
  return (base && base.listSites) ? base.listSites() : baseSitesList;
}
function switchSite(id, opts) {
  if (!base || !baseReady) { toast('Base data still loading…', 1.7); return false; }
  const cur = base.getSite();
  if (!cur) { toast('No active base site', 1.7); return false; }
  const force = !!(opts && opts.force);
  archiveActiveSite();
  if (id === cur.id) {
    const arch = loadSiteArchives();
    const r = arch[id] ? base.load(arch[id]) : { ok: true };
    if (r && r.ok !== false) base.save(); // module key = active site layout (§2)
    rebuildBaseColliders();
    refreshPalette();
    if (r && r.ok === false) { toast('Site layout failed to restore', 2); return false; }
    toast('Site: ' + cur.name + ' (layout restored)', 2);
    return true;
  }
  const rec = allBaseSites().find(s => s.id === id);
  if (!rec) { toast('Unknown site: ' + id, 2); return false; }
  if (!force && rec.polygon_m && !pointInPoly(player.x, player.y, rec.polygon_m)) {
    toast('Walk to ' + rec.name + ' to claim it', 2);
    return false;
  }
  const sel = base.selectSite ? base.selectSite(id) : { ok: false };
  if (!sel || sel.ok === false) { toast('Site switching unavailable in base module', 2.5); return false; }
  const arch = loadSiteArchives();
  const saved = arch[id];
  const payload = saved && saved.siteId === id ? saved : { ...base.serialize(), pieces: [] };
  const r = base.load(payload);
  if (r && r.ok !== false) base.save(); // module key = active site layout (§2)
  rebuildBaseColliders();
  refreshPalette();
  if (r && r.ok === false) { toast('Site layout failed to restore', 2); return false; }
  toast('Site: ' + rec.name + (saved ? ' (layout restored)' : ' (claimed)'), 2);
  return true;
}
function cycleSite() {
  const sitesNow = allBaseSites();
  if (!sitesNow.length) { toast('No base sites surveyed yet', 1.7); return; }
  const cur = base && base.getSite();
  const idx = cur ? sitesNow.findIndex(s => s.id === cur.id) : -1;
  const next = sitesNow[(idx + 1) % sitesNow.length];
  if (next && cur && next.id === cur.id) {
    toast('Only one surveyed site so far — ' + cur.name, 2);
    return;
  }
  if (next) switchSite(next.id);
}

const buildStyle = document.createElement('style');
buildStyle.textContent =
  'body.build-mode #pad { display: none !important; }' +
  '#build-palette button[aria-disabled="true"] { opacity: .45; }';
document.head.appendChild(buildStyle);

const buildBtn = cornerButton('build-btn', '🔨', 164, 'Build mode (B)');
buildBtn.style.display = 'none';
const paletteEl = document.createElement('div');
paletteEl.id = 'build-palette';
paletteEl.style.cssText = 'position:fixed;left:calc(10px + env(safe-area-inset-left,0px));' +
  'bottom:calc(104px + env(safe-area-inset-bottom,0px));width:216px;max-height:48vh;overflow-y:auto;' +
  'display:none;z-index:7;background:rgba(14,18,22,.92);border:1px solid rgba(255,255,255,.18);' +
  'border-radius:12px;padding:8px;box-sizing:border-box;';
document.body.appendChild(paletteEl);
const invLine = document.createElement('div');
invLine.style.cssText = 'font-size:12.5px;font-weight:700;margin:0 2px 6px;';
// Phase D tail (§5): autosave state line. Fixed min-height so Saved/Not-saved
// flips never shift the palette layout; text written only by noteSaveOutcome.
saveLineEl = document.createElement('div');
saveLineEl.id = 'build-save-state';
saveLineEl.textContent = 'Base autosaves automatically';
saveLineEl.style.cssText = 'min-height:16px;font-size:11.5px;margin:0 2px 6px;color:#8a97a3;';
const siteLine = document.createElement('div');
siteLine.style.cssText = 'font-size:12.5px;font-weight:700;margin:0 2px 6px;';
const siteSwitchBtn = document.createElement('button');
siteSwitchBtn.type = 'button';
siteSwitchBtn.textContent = 'Switch site';
siteSwitchBtn.style.cssText = 'width:100%;min-height:44px;margin-bottom:6px;border-radius:8px;' +
  'border:1px solid rgba(255,255,255,.25);background:#2b333b;color:#f6f3ec;font-size:13px;font-weight:700;';
siteSwitchBtn.addEventListener('click', () => cycleSite());
const palBtns = new Map();
// Phase D tail (§5): geometric-shape icons per piece type (unicode shapes
// only — no emoji, no image assets). Label text stays alongside, so a
// missing glyph degrades to text-only, never to a wrong affordance.
const PALETTE_ICONS = {
  campfire: '▲', bedroll: '▬', stash: '■', fence: '▮',
  gate: '▯', workbench: '▭', water_collector: '●', garden_plot: '▦',
};
let gateBtnEl = null;
let repairBtnEl = null;
let palBuilt = false;
function buildPalette() {
  if (palBuilt || !base) return;
  palBuilt = true;
  paletteEl.appendChild(siteLine);
  paletteEl.appendChild(siteSwitchBtn);
  paletteEl.appendChild(invLine);
  paletteEl.appendChild(saveLineEl);
  // Repair sits above the grid: the palette scrolls at 48vh on phones, and
  // a below-fold repair action would read as missing (Phase D probe).
  repairBtnEl = document.createElement('button');
  repairBtnEl.type = 'button';
  repairBtnEl.textContent = 'Repair';
  repairBtnEl.style.cssText = 'width:100%;min-height:44px;margin-bottom:6px;border-radius:8px;' +
    'border:1px solid rgba(255,255,255,.25);background:#2b333b;color:#f6f3ec;font-size:13px;font-weight:700;';
  repairBtnEl.addEventListener('click', () => repairSelectedPiece());
  paletteEl.appendChild(repairBtnEl);
  const grid = document.createElement('div');
  grid.style.cssText = 'display:grid;grid-template-columns:1fr 1fr;gap:6px;margin-bottom:6px;';
  for (const rec of base.listTypes()) {
    const bt = document.createElement('button');
    bt.type = 'button';
    bt.dataset.type = rec.type;
    bt.style.cssText = 'min-height:44px;padding:6px;border-radius:8px;' +
      'border:1px solid rgba(255,255,255,.25);background:#2b333b;color:#f6f3ec;font-size:12.5px;';
    const costStr = Object.entries(rec.cost || {}).map(([k, v]) => v + ' ' + k).join(' ');
    const icon = document.createElement('span');
    icon.textContent = PALETTE_ICONS[rec.type] || '■';
    icon.setAttribute('aria-hidden', 'true');
    icon.style.cssText = 'display:inline-block;min-width:1.3em;margin-right:4px;text-align:center;';
    bt.appendChild(icon);
    bt.appendChild(document.createTextNode(rec.label + ' · ' + costStr));
    bt.addEventListener('click', () => {
      const gate = gateFor(rec.type);
      if (!gate.ok) { toast(gate.message, 2.6); sound('build-error'); return; }
      if (!canAfford(rec.cost)) { toast(rec.label + ' needs ' + missingCost(rec.cost), 2); sound('build-error'); return; }
      base.setGhostType(rec.type);
      refreshPalette();
    });
    palBtns.set(rec.type, bt);
    grid.appendChild(bt);
  }
  paletteEl.appendChild(grid);
  const row = document.createElement('div');
  row.style.cssText = 'display:flex;gap:6px;';
  const mkBtn = (label, fn) => {
    const b = document.createElement('button');
    b.type = 'button';
    b.textContent = label;
    b.style.cssText = 'flex:1;min-height:44px;border-radius:8px;border:1px solid rgba(255,255,255,.25);' +
      'background:#2b333b;color:#f6f3ec;font-size:13px;font-weight:700;';
    b.addEventListener('click', fn);
    row.appendChild(b);
    return b;
  };
  mkBtn('Rotate', () => base.rotateGhost());
  mkBtn('Remove', () => baseRemoveSelected());
  gateBtnEl = mkBtn('Gate', () => toggleSelectedGate());
  paletteEl.appendChild(row);
}
function refreshPalette() {
  if (baseBuildUi) baseBuildUi.refresh();
  if (!paletteEl) return;
  const stockLine = stockNow();
  invLine.textContent = 'Wood ' + (stockLine.wood || 0) + ' · Cloth ' + (stockLine.cloth || 0) + ' · Metal ' + (stockLine.metal || 0);
  if (!base) return;
  const siteNow = base.getSite();
  siteLine.textContent = siteNow ? ('Site: ' + siteNow.name) : 'Site: …';
  if (gateBtnEl) {
    const selGate = base.getSelected();
    gateBtnEl.textContent = selGate && selGate.type === 'gate'
      ? ('Gate: ' + (isGateOpen(selGate) ? 'Open' : 'Closed')) : 'Gate';
  }
  if (repairBtnEl) {
    const sel = base.getSelected();
    const tier = sel ? tierOf(sel) : 1;
    const maxHp = sel ? maxHpOf(sel.type, tier) : 100;
    const damaged = !!(sel && sel.hp < maxHp);
    const cost = sel ? repairCostOf(sel.type, sel.hp, maxHp, tier) : {};
    repairBtnEl.textContent = !sel ? 'Repair'
      : damaged ? ('Repair ' + Object.entries(cost).map(([k, v]) => k + ' ' + v).join(' ') + ' · hp ' + sel.hp + '/' + maxHp)
      : 'Undamaged · hp ' + (sel ? sel.hp : 0) + '/' + maxHp;
    repairBtnEl.setAttribute('aria-disabled', String(!damaged || !canAfford(cost)));
  }
  const armed = base.getGhostType();
  for (const [type, bt] of palBtns) {
    const gate = gateFor(type);
    bt.title = gate.ok ? '' : gate.message;
    bt.setAttribute('aria-disabled', String(!gate.ok || !canAfford(baseCostOf(type))));
    bt.setAttribute('aria-pressed', String(armed === type));
    bt.style.background = armed === type ? '#7a5b24' : '#2b333b';
  }
}
// Pause-menu entry follows the emote buttons' resume-first pattern.
const pauseBuildBtn = document.createElement('button');
pauseBuildBtn.id = 'pause-build-btn';
pauseBuildBtn.textContent = 'Build base';
pauseBuildBtn.addEventListener('click', () => toggleBuildMode());
const pauseBuildHint = document.createElement('div');
pauseBuildHint.id = 'pause-build-hint';
pauseBuildHint.setAttribute('aria-live', 'polite');
{
  const panel = pauseScreen.querySelector('.panel');
  if (panel) { panel.appendChild(pauseBuildBtn); panel.appendChild(pauseBuildHint); }
}

function zeroInput() {
  for (const k of Object.keys(input)) input[k] = false;
  input.steer = null; // false would mute keyboard steering after build/pause
}
// Clear every live motion/trick timer so a restart, quit or finish never leaks
// a bail, ollie, manual, grind or held key into the next state.
function clearMotionState() {
  grind = null;
  manual = null;
  player.v = 0;
  player.lift = 0;
  trick.air = 0;
  trick.airV = 0;
  trick.airTime = 0;
  trick.spin = 0;
  trick.charge = 0;
  trick.flip = 0;
  trick.shove = 0;
  trick.shoveTarget = 0;
  trick.popBonus = 0;
  rideGroundWas = NaN;
  trick.popKind = '';
  revEngaged = false;
  brakeWas = false;
  ollieWas = false;
  zeroInput();
}
// Put the visible rig back on the ground after a freeze/quit, even if the run
// ended mid-air. update() stops writing the rig outside play.
function settleRigToPlayer() {
  const rig = rigs[player.vehType || player.type];
  if (!rig) return;
  player.z = groundHeight(player.x, player.y);
  rig.root.position.set(player.x, player.z, -player.y);
  rig.root.rotation.y = Math.PI / 2 - player.h;
}
function survivalBuildHere() {
  if (!state.survival) return false;
  if (baseBuildUi) return baseBuildUi.playerAtClaimedLot();
  return false;
}
function enterBuildMode() {
  if (buildMode) return;
  // Slice 4: building is blocked while a Story card or dialogue is open.
  const hudCard = !!(survival && survival.hud && typeof survival.hud.isCardOpen === 'function' && survival.hud.isCardOpen());
  if (storyCardOpen() || npcDialogueOpen || hudCard) {
    toast('Close the story card first', 1.8); sound('build-error');
    return;
  }
  // Validate BEFORE resumeGame: a refused entry must not stealth-resume (buildentry S1).
  const fromPaused = state.mode === 'paused' && !compare.active;
  const buildable = state.survival ? survivalBuildHere() : !state.timed;
  if (!(state.mode === 'play' || fromPaused) || !buildable) {
    const msg = state.survival ? 'Build in survival only at your site' : 'Building is free-skate only';
    if (state.mode === 'paused' && pauseBuildHint) pauseBuildHint.textContent = msg;
    else toast(msg, 1.7);
    return;
  }
  if (!base || !baseReady) { toast('Base data still loading…', 1.7); return; }
  if (state.survival && survival && survival.night.getProgress && survival.night.getProgress() >= SWARM_NIGHT_AT) {
    toast('Night is here — building closed until dawn', 1.7); sound('build-error'); return;
  }
  if (state.mode === 'paused') resumeGame();
  if (photoMode) setPhotoMode(false);
  buildMode = true;
  document.body.classList.add('build-mode');
  clearMotionState(); // freeze the rider before the build palette opens
  base.enter();
  if (baseBuildUi) {
    paletteEl.style.display = 'none';
    baseBuildUi.open();
  } else {
    buildPalette();
    paletteEl.style.display = '';
  }
  refreshPalette();
}
function exitBuildMode() {
  if (!buildMode) return;
  buildMode = false;
  document.body.classList.remove('build-mode');
  zeroInput();
  if (base) base.exit();
  if (baseBuildUi) baseBuildUi.close();
  archiveActiveSite();
  rebuildBaseColliders();
  paletteEl.style.display = 'none';
}
function toggleBuildMode() { if (buildMode) exitBuildMode(); else enterBuildMode(); }
buildBtn.addEventListener('click', () => toggleBuildMode());

let lastBuildBtnVis = null;
let lastPauseBuildVis = null;
function refreshBuildBtn() {
  const atBase = !state.survival || survivalBuildHere();
  // Survival uses the one-tap lot prompt instead of the corner build button.
  const show = state.mode === 'play' && !state.timed && !state.survival && !photoMode && atBase;
  const pbShow = !state.timed && atBase;
  if (pbShow !== lastPauseBuildVis) {
    lastPauseBuildVis = pbShow;
    if (pauseBuildBtn) pauseBuildBtn.style.display = pbShow ? '' : 'none';
  }
  if (show === lastBuildBtnVis) return;
  lastBuildBtnVis = show;
  buildBtn.style.display = show ? '' : 'none';
}

// Ground aiming for build mode: march the camera ray in 2 m steps (max 120 m)
// against groundHeight, then bisect (design §1). Module validation itself
// uses the stricter sampleGroundGrid adapter wired in initBase.
const aimRaycaster = new THREE.Raycaster();
const aimNdc = new THREE.Vector2();
function aimGroundPoint(cx, cy) {
  const rect = canvas.getBoundingClientRect();
  if (!rect.width || !rect.height) return null;
  aimNdc.set(((cx - rect.left) / rect.width) * 2 - 1, -(((cy - rect.top) / rect.height) * 2 - 1));
  aimRaycaster.setFromCamera(aimNdc, camera);
  const o = aimRaycaster.ray.origin, d = aimRaycaster.ray.direction;
  if (d.y >= -1e-6) return null;
  const f = t => (o.y + d.y * t) - groundHeight(o.x + d.x * t, -(o.z + d.z * t));
  let prevT = 0, prevF = f(0), hit = null;
  for (let t = 2; t <= 120; t += 2) {
    const ft = f(t);
    if (prevF > 0 && ft <= 0) { hit = [prevT, t]; break; }
    prevT = t; prevF = ft;
  }
  if (!hit) return null;
  let [a, b] = hit;
  for (let i = 0; i < 16; i++) { const m = (a + b) / 2; if (f(m) > 0) a = m; else b = m; }
  const t = (a + b) / 2;
  return { x: o.x + d.x * t, y: -(o.z + d.z * t) };
}

function loadBaseHouseModel() {
  if (!baseHouse) return;
  const apply = (gltf) => {
    if (!baseHouse || !gltf || !gltf.scene) return;
    if (baseHouse.useModelTemplate(gltf.scene)) {
      modelSources['baseHouse'] = baseHouse.modelSource();
      if (window.__rsw && window.__rsw.modelSources) window.__rsw.modelSources['baseHouse'] = modelSources['baseHouse'];
    }
  };
  const peeked = modelPack.peek(MODEL_IDS.baseHouse);
  if (peeked) { apply({ scene: peeked }); return; }
  const tryDirect = () => {
    // A dropped-in models/base-house/base-house.glb may not be in manifest.json
    // yet; try the canonical path directly before keeping the stand-in.
    try {
      const loader = new GLTFLoader();
      loader.load('models/base-house/base-house.glb', g => apply(g), undefined, () => { /* stand-in stays */ });
    } catch (e) { /* stand-in stays */ }
  };
  modelPack.load(MODEL_IDS.baseHouse).then((gltf) => {
    if (gltf && gltf.scene) apply(gltf);
    else tryDirect();
  }).catch(tryDirect);
}

function initBase() {
  loadInventory();
  loadGateState();
  fetch(new URL('../data/game/base_sites.json', import.meta.url).href)
    .then(r => { if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); })
    .then(d => { if (d && Array.isArray(d.sites)) baseSitesList = d.sites; })
    .catch(() => { /* site line falls back to base.getSite() */ });
    window.__rsw.inventory = inventory;
  for (const [slot, id] of Object.entries(MODEL_IDS.base)) {
    const tpl = resolveBasePieceTemplate({ modelPack, id });
    modelSources['base.' + slot] = tpl ? 'new:' + id : 'old';
  }
  for (const tier of [2, 3]) {
    for (const slot of ['barricade', 'door']) {
      const tpl = resolveBasePieceTemplate({
        modelPack, id: MODEL_IDS.base[slot], tier, allowBaseFallback: false,
      });
      modelSources['base.' + slot + '.t' + tier] = tpl ? 'new:' + MODEL_IDS.base[slot] + '-t' + tier : 'old';
    }
  }
  recordModelGroupSources('raider', MODEL_IDS.raiders);
  recordModelGroupSources('weapon', MODEL_IDS.weapons);
  recordModelGroupSources('tool', MODEL_IDS.tools);
  recordModelGroupSources('nightProp', MODEL_IDS.nightProps);
  houseKit = createHouseKit(THREE);
  // Lee Street boarded base house (world structure + openings + anchors).
  try {
    const savedHouse = survivalProfile.flags && survivalProfile.flags.baseHouse;
    const houseTpl = modelPack.peek(MODEL_IDS.baseHouse);
    const boardRackTpl = resolveBasePieceTemplate({ modelPack, id: MODEL_IDS.base.board_rack }) || null;
    const peekTier = (tier) => resolveBasePieceTemplate({
      modelPack, id: MODEL_IDS.base.barricade, tier, allowBaseFallback: false,
    }) || null;
    const barricadeTpls = {
      1: resolveBasePieceTemplate({ modelPack, id: MODEL_IDS.base.barricade }) || null,
      2: peekTier(2),
      3: peekTier(3),
    };
    baseHouse = createBaseHouseSite({
      THREE, scene, spec: HOME_1205_HOUSE_SPEC,
      groundHeight: (x, y) => groundHeight(x, y),
      state: savedHouse,
      modelTemplate: houseTpl || null,
      boardRackTemplate: boardRackTpl,
      barricadeTemplates: barricadeTpls,
      onEvent: (type, payload) => handleSurvivalEvent(type, payload),
    });
    modelSources['baseHouse'] = baseHouse.modelSource();
    const pieceModels = baseHouse.pieceModelSources ? baseHouse.pieceModelSources() : null;
    if (pieceModels) {
      modelSources['baseHouse.boardRack'] = pieceModels.boardRack;
      for (const t of [1, 2, 3]) modelSources['baseHouse.barricade.t' + t] = pieceModels.barricades[t];
    }
    if (!houseTpl) loadBaseHouseModel();
    const toolboxTpl = modelPack.peek(MODEL_IDS.loot.toolbox);
    const makeMarkers = (tpl) => { blueprintMarkers = createBlueprintPickupMarkers({ THREE, scene, template: tpl, groundHeight: (x,y)=>groundHeight(x,y), taken: normalizePickupState(survivalProfile.flags && survivalProfile.flags.blueprints).taken }); };
    if (toolboxTpl) makeMarkers(toolboxTpl);
    else modelPack.load(MODEL_IDS.loot.toolbox).then(g=>{ if(g?.scene) makeMarkers(g.scene); }).catch(()=>{});
  } catch (e) {
    baseHouse = null;
    toast('Base house failed: ' + e.message, 3);
  }
  placeCarPartMarkers();
  base = createBaseSystem({
    THREE, scene,
    sampleGround: (x, y) => baseGroundSample(x, y), // F6 P1: grid, else the drawn ground the player stands on
    pieceGround: (x, y) => worldGroundHeight(x, y), // visual seat: never 0 while the grid loads
    persist: () => saveProfileNow(),
    siteId: survivalProfile.base.siteId || undefined,
    allowWild: WILD_CLAIMS || !!(survivalProfile.base && survivalProfile.base.wild),
    townBounds: town.bounds ? { minX: town.bounds.minx, maxX: town.bounds.maxx, minY: town.bounds.miny, maxY: town.bounds.maxy } : undefined,
    getPlayerPos: () => ({ x: player.x, y: player.y }),
    onEvent: (type, payload) => handleSurvivalEvent(type, payload),
    // House slice extension hooks (web/base_build.js).
    builders: houseKit.builders,
    overlapAllowed: houseKit.overlapAllowed,
    validateExtra: (type, cell, rot, ctx) => {
      const house = houseKit.validateExtra(type, cell, rot, ctx);
      if (house) return house;
      return baseHouse ? baseHouse.validatePlacement(type, cell, rot, ctx) : null;
    },
    outsidePad: 0.22,
    // New base-piece GLB when present. An open gate keeps the old posts + leaf
    // so the opening stays real; a closed gate uses the new closed-gate model.
    // The door uses its base-door GLB posed open/closed on its hinge when
    // loaded, else the hinged placeholder. Floor, wall and roof still use
    // placeholder meshes (their GLBs are a 4 m kit, not the 2 m grid).
    pieceModel: (type, piece) => {
      if (type === 'door') {
        const posed = doorPieceTemplate(piece && piece.tier, isGateOpen(piece));
        if (posed) return posed;
      }
      const house = houseKit.modelFor(type, piece, isGateOpen);
      if (house !== undefined) return house;
      const tpl = basePieceTemplate(type, piece && piece.tier);
      if (!tpl) return null;
      if (type === 'gate' && isGateOpen(piece)) return null;
      return tpl;
    },
  });
  base.onMessage(m => {
    if (m.reason === 'storage') baseStorageFailures++;
    // Ghost validity is shown in the build panel status line; don't spam the
    // toast every time the ghost moves to a new cell.
    if (m.ghost && baseBuildUi) { baseBuildUi.refresh(); return; }
    // During the guided build step the one confirmation comes from the guide.
    if (survival && survival.guide && survival.guide.isActive() && m.level !== 'error' && /^Placed /.test(m.message || '')) return;
    toast(m.message, m.level === 'error' ? 3 : 1.7);
  });
  window.__rsw.base = base;
  window.__rsw.baseHouse = () => baseHouse;
  window.__rsw.baseHouseInfo = () => (baseHouse ? baseHouse.getUIInfo() : null);
  window.__rsw.baseHouseBarricade = baseHouseBarricade;
  window.__rsw.baseHouseRepair = baseHouseRepair;
  window.__rsw.baseHouseSetDoor = baseHouseSetDoor;
  window.__rsw.baseHouseModel = () => (baseHouse ? {
    source: baseHouse.modelSource(),
    report: baseHouse.getModelNodeReport(),
    pieces: baseHouse.pieceModelSources ? baseHouse.pieceModelSources() : null,
  } : null);
  window.__rsw.raidDefensePieces = raidDefensePieces;
  window.__rsw.baseUndo = baseUndo;
  window.__rsw.baseUndoDepth = () => baseUndoStack.length;
  window.__rsw.duskInterest = () => duskInterest();
  window.__rsw.comfort = () => computeComfort();
  window.__rsw.baseBuild = () => baseBuildUi;
  window.__rsw.buildMode = () => buildMode;
  window.__rsw.toggleBuild = toggleBuildMode;
  window.__rsw.basePlaceAt = basePlaceAt;
  window.__rsw.baseRemoveSelected = baseRemoveSelected;
  window.__rsw.baseRotateSelected = baseRotateSelected;
  window.__rsw.lastSaveOk = () => lastSaveOk;
  window.__rsw.repairSelectedPiece = repairSelectedPiece;
  window.__rsw.repairCostOf = repairCostOf;
  window.__rsw.baseUpgradeSelected = baseUpgradeSelected;
  window.__rsw.baseRepairAllInfo = baseRepairAllInfo;
  window.__rsw.baseRepairAll = baseRepairAll;
  window.__rsw.baseCraftRecipe = baseCraftRecipe;
  window.__rsw.syncBaseStash = syncBaseStash;
  window.__rsw.stealFromBaseStash = stealFromBaseStash;
  window.__rsw.getStash = () => {
    const s = base && base.getSite();
    return s ? stashForSite(profileStorageShim, s.id) : normalizeStash(null);
  };
  window.__rsw.currentStashSummary = currentStashSummary;
  window.__rsw.raidWaveSize = raidWaveSize;
  window.__rsw.maxHpOf = maxHpOf;
  window.__rsw.applyDamage = applyDamage;
  window.__rsw.resolveRaidNight = resolveRaidNight;
  window.__rsw.runRaidNow = () => { const r = resolveRaidNight('probe'); if (r && r.ok) raidAutoResolved = true; return r; };
  window.__rsw.isRaidNight = isRaidNight;
  window.__rsw.lastRaidReport = () => lastRaidReport || loadSurvivalStore().lastReport;
  window.__rsw.raidBanner = () => raidBannerEl;
  if (typeof window.__rsw.survivalDay !== 'number') window.__rsw.survivalDay = loadSurvivalStore().day;
  window.__rsw.survivalStore = () => loadSurvivalStore();
  if (typeof window.__rsw.forceRaidNight !== 'boolean') window.__rsw.forceRaidNight = false;
  window.__rsw.setSurvivalDay = n => {
    window.__rsw.survivalDay = Math.max(1, Math.round(Number(n)) || 1);
    survivalDay = window.__rsw.survivalDay;
    return survivalDay;
  };
  window.__rsw.dayLengthFor = dayLengthFor;
  window.__rsw.nightProfile = nightProfile;
  window.__rsw.sleepUntilMorning = sleepUntilMorning;
  window.__rsw.nearBedPiece = nearBedPiece;
  window.__rsw.deathRespawn = () => peekDeathRespawn(); // slice 5 probe
  window.__rsw.raidTelegraphTick = raidTelegraphTick;
  window.__rsw.refreshSurvivalHud = () => updateSurvivalHud();
  window.__rsw.stepGame = (dt, clockDt) => {
    const simDt = dt === undefined ? 0.05 : dt;
    update(simDt, clockDt === undefined ? 0.05 : clockDt);
    updateCamera(simDt);
  };
  // F7 probe: jump the day clock to a progress (0.5 golden, 0.75 dusk, 0.8 night, 0.86 night-3 beat).
  window.__rsw.setDayProgress = (p) => {
    if (!survival) return 0;
    const q = Math.max(0, Math.min(0.999, Number(p) || 0));
    survival.cycle = dayLengthFor(raidDayNow()) * q;
    return q;
  };
  window.__rsw.objectiveText = () => { try { return (document.getElementById('sh-objective') || {}).textContent || ''; } catch (e) { return ''; } };
  window.__rsw.toastText = () => { try { return (document.getElementById('toast') || {}).textContent || ''; } catch (e) { return ''; } };
  window.__rsw.survivalVehBlock = survivalVehBlock;
  window.__rsw.gateVisualCount = () => gateVisualGroup.children.length;
  window.__rsw.grantResources = grantResources;
  window.__rsw.rebuildBaseColliders = rebuildBaseColliders;
  window.__rsw.toggleGateAt = toggleGateAt;
  window.__rsw.nearestDoorPrompt = nearestDoorHere;
  window.__rsw.toggleNearestDoor = toggleNearestDoor;
  window.__rsw.toggleSelectedGate = toggleSelectedGate;
  window.__rsw.switchSite = switchSite;
  window.__rsw.listSites = () => allBaseSites();
  window.__rsw.siteArchives = () => loadSiteArchives();
  window.__rsw.gateState = () => JSON.parse(JSON.stringify(gateOpenBySite));
  window.__rsw.baseReset = () => { const r = base.reset(); rebuildBaseColliders(); return r; };
  base.ready.then(ok => {
    baseReady = !!ok;
    if (ok) {
      const bootSiteId = survivalProfile.base && survivalProfile.base.siteId;
      const bootSite = base.getSite();
      if (bootSiteId && bootSite && bootSiteId !== bootSite.id) {
        const wm = /^wild-(-?\d+)-(-?\d+)$/.exec(bootSiteId);
        if (wm && base.claimSite) {
          const cr = base.claimSite({ wild: true, playerPos: { x: Number(wm[1]), y: Number(wm[2]) } });
          if (!cr || !cr.ok) { if (base.selectSite) base.selectSite(bootSiteId); }
        } else if (base.selectSite) base.selectSite(bootSiteId);
      }
      const loadRes = base.load(survivalProfile.base);
      if (loadRes && loadRes.ok === false) {
        toast(loadRes.message || 'Saved base could not be loaded', 3);
      }
      rebuildBaseColliders();
      try { refreshTrapVisuals(); } catch (e) {}
      try {
        baseBuildUi = createBaseBuildController({
          THREE, scene, canvas, base, storage: profileStorageShim, player, inventory,
          sites: base.listSites(),
          onEvent: (type, payload) => handleSurvivalEvent(type, payload),
          isNight: () => !!(state.survival && survival && survival.night && survival.night.getProgress() >= SWARM_NIGHT_AT),
          groundHeight: (x, y) => {
            const z = sampleGroundGrid(x, y);
            return Number.isFinite(z) ? z : groundHeight(x, y);
          },
          getPlayerPos: () => ({ x: player.x, y: player.y, h: player.h }),
          costOf: baseCostOf,
          canAfford,
          missingCost,
          isOpen: isGateOpen,
          isBuildMode: () => buildMode,
          canPrompt: () => state.mode === 'play' && state.survival && !photoMode && !buildMode
            && !compare.active
            && !(survival && survival.night && survival.night.getProgress
                 && survival.night.getProgress() >= SWARM_NIGHT_AT)
            && !(document.getElementById('rsw-survival-hud')
                 && (document.getElementById('rsw-survival-hud').classList.contains('sh-intro-on')
                     || document.getElementById('rsw-survival-hud').classList.contains('sh-card-on'))),
          onClaim: (id) => switchSite(id),
          onRestoreSite: (id) => switchSite(id, { force: true }),
          onEnterBuild: () => enterBuildMode(),
          onExitBuild: () => exitBuildMode(),
          onPlace: (x, y) => basePlaceAt(x, y),
          onToggleOpen: () => toggleSelectedGate(),
          onRepairSelected: () => repairSelectedPiece(),
          onUpgradeSelected: () => baseUpgradeSelected(),
          onRepairAll: () => baseRepairAll(),
          repairAllInfo: () => baseRepairAllInfo(),
          stashSummary: () => currentStashSummary(),
          onCraftRecipe: (id) => baseCraftRecipe(id),
          blueprintGate: (id) => gateFor(id),
          canRepairPrompt: () => state.mode === 'play' && state.survival && !photoMode && !buildMode
            && !compare.active
            && !(document.getElementById('rsw-survival-hud')
                 && (document.getElementById('rsw-survival-hud').classList.contains('sh-intro-on')
                     || document.getElementById('rsw-survival-hud').classList.contains('sh-card-on'))),
          onRemoveSelected: () => baseRemoveSelected(),
          onRotateSelected: () => baseRotateSelected(),
          onUndo: () => baseUndo(),
          canUndo: () => baseUndoStack.length > 0,
          houseInfo: () => (baseHouse ? baseHouse.getUIInfo() : null),
          houseSiteId: HOME_1205_SITE_ID,
          onHouseBarricade: (id) => baseHouseBarricade(id),
          onHouseRepair: (id) => baseHouseRepair(id),
          onHouseDoor: (open) => baseHouseSetDoor(open),
          snapAnchor: (type, x, y, rot) => (baseHouse ? baseHouse.snapAnchor(type, x, y, rot) : null),
          aimGroundPoint: (cx, cy) => aimGroundPoint(cx, cy),
          toast: (msg, secs) => toast(msg, secs),
          sound: (name) => sound(name),
        });
        baseBuildUi.restore();
      } catch (err) {
        baseBuildUi = null;
        buildPalette(); // fallback to the old palette if the new UI fails
      }
      refreshPalette();
      refreshBuildBtn();
    }
  });
}

function applyTimeOfDay(name, silent) {
  const p = TOD_PRESETS[name];
  if (!p) return;
  todIdx = TOD_ORDER.indexOf(name);
  sun.color.set(p.sun);
  sun.intensity = p.sunI;
  SUN_OFFSET.set(p.sunPos[0], p.sunPos[1], p.sunPos[2]);
  hemi.color.set(p.hemiSky);
  hemi.groundColor.set(p.hemiGround);
  hemi.intensity = p.hemiI;
  scene.fog.color.set(p.fog);
  scene.fog.near = p.fogNear;
  scene.fog.far = p.fogFar;
  sky.material.color.set(p.sky);
  renderer.toneMappingExposure = p.exposure;
  if (atmosphere) atmosphere.setPreset(name, p);
  if (lighting) lighting.setPreset(name, p);
  const todNight = lighting && lighting.debug ? lighting.debug().night : 0;
  rswSetRoadNight(todNight);
  setModelLookNight(todNight);
  if (dressing) dressing.setPreset(name);
  if (worldDressing) worldDressing.setPreset(name);
  if (vfx) vfx.setPreset(name);
  if (comicVfx) comicVfx.setPreset(name);
  if (post) { post.setExposure(null); if (p.post && !(post.isNoir && post.isNoir())) post.setGrade(p.post); }
  applyVisualQuality();
  todBtn.textContent = p.icon;
  todBtn.title = 'Time of day: ' + name + ' (T)';
  window.__rsw.timeOfDay = name;
  if (!silent) toast(name, 1.6);
}

function cycleTimeOfDay() {
  // A manual T press leaves QA variant forcing; the clock owns the look again.
  if (typeof atmoForce !== 'undefined' && atmoForce.variant) atmoForce.variant = null;
  applyTimeOfDay(TOD_ORDER[(todIdx + 1) % TOD_ORDER.length]);
}

// Survival has its own wall-clock day cycle. Map its progress to the same sky,
// lighting and dressing presets so the survival morning does not keep the last
// free-skate time of day. Only called when the phase changes (or on start).
let survivalVisualPhase = '';
function syncSurvivalVisualTod(force) {
  if (!survival || !survival.night) return;
  const prog = survival.night.getProgress();
  const name = prog < 0.12 ? 'Dawn' : prog < 0.38 ? 'Noon'
    : prog < 0.62 ? 'Golden' : prog < 0.88 ? 'Dusk' : 'Night';
  if (!force && name === survivalVisualPhase) return;
  survivalVisualPhase = name;
  const key = (survival.night._keys || []).find(k => k.name === name);
  const p = key || TOD_PRESETS[name] || TOD_PRESETS.Dawn;
  if (window.__rsw) window.__rsw.timeOfDay = name;
  if (atmosphere) atmosphere.setPreset(name, p);
  if (lighting) lighting.setPreset(name, p);
  const todNight = lighting && lighting.debug ? lighting.debug().night : 0;
  rswSetRoadNight(todNight);
  setModelLookNight(todNight);
  if (dressing) dressing.setPreset(name);
  if (worldDressing) worldDressing.setPreset(name);
  if (vfx) vfx.setPreset(name);
  if (comicVfx) comicVfx.setPreset(name);
  if (post && GRADE_BY_NAME[name] && !(post.isNoir && post.isNoir())) post.setGrade(GRADE_BY_NAME[name].post);
}

function setPhotoMode(on) {
  photoMode = on;
  document.body.classList.toggle('photo-mode', on);
  photoBtn.classList.toggle('on', on);
  photoBtn.setAttribute('aria-pressed', String(on));
  window.__rsw.photoMode = on;
}

function togglePhotoMode() {
  if (state.mode !== 'play') return;
  if (!photoMode && buildMode) { toast('Exit build mode for photo mode', 1.7); return; }
  setPhotoMode(!photoMode);
}

// Render on demand right before capture, so toDataURL works without
// preserveDrawingBuffer (keeps the phone GPU path unchanged).
function saveShot() {
  if (post) post.render(); else renderer.render(scene, camera);
  const url = renderer.domElement.toDataURL('image/png');
  const a = document.createElement('a');
  a.href = url;
  a.download = 'rogersville-' + window.__rsw.timeOfDay.toLowerCase() + '.png';
  document.body.appendChild(a);
  a.click();
  a.remove();
  window.__rsw.lastShotLength = url.length;
  saveBtn.textContent = 'Saved ✓';
  setTimeout(() => { saveBtn.textContent = 'Save shot'; }, 1500);
}

photoBtn.addEventListener('click', togglePhotoMode);
todBtn.addEventListener('click', cycleTimeOfDay);
saveBtn.addEventListener('click', saveShot);
window.__rsw.photoMode = false;
applyTimeOfDay('Noon', true);

// ------------------------------------------------------------- the run -----

// Headless probes: live state/manual/challenge handles (getters stay live
// across manual=null swaps). chalAdd/chalSet can force a completion.
Object.assign(window.__rsw, { state, trick, trafficCars, grindSpots, camLook, veh: VEH, camProbe: () => ({ pos: camera.position.toArray(), target: camTarget.toArray(), fov: camera.fov, aspect: camera.aspect, allowedSm: chaseCam.state.dist }) });
Object.defineProperty(window.__rsw, 'manual', { get: () => manual, configurable: true });
Object.defineProperty(window.__rsw, 'grind', { get: () => grind, configurable: true });
window.__rsw.chalRun = () => chalRun;
window.__rsw.chalBest = () => chalBest;
window.__rsw.chalDone = () => [...chalDone];
window.__rsw.chalAdd = chalAdd;
window.__rsw.chalSet = chalSet;
window.__rsw.photoTour = () => ({ run: [...photoRunVisited], life: JSON.parse(JSON.stringify(photoLife)) });
window.__rsw.resetChallenges = resetChallenges;
window.__rsw.setManualPitch = d => { if (manual) manual.pitch = +d; };

function formatTime(seconds) {
  const s = Math.max(0, Math.ceil(seconds));
  const m = Math.floor(s / 60);
  return m + ':' + String(s % 60).padStart(2, '0');
}

// Short, non-blocking screen flash for a physical action (roof lift, trap fire).
// It sits under the HUD and never takes a pointer event.
// F16: the Options reduced-motion switch also stops the screen flashes.
function f16ReducedMotion(){
  try { return !!(f12Options && f12Options.reducedMotion); } catch (e) { return false; }
}
const actionFlashEl = document.createElement('div');
actionFlashEl.id = 'rsw-action-flash';
actionFlashEl.style.cssText = 'position:fixed;inset:0;z-index:60;pointer-events:none;opacity:0;'
  + 'transition:opacity .18s ease-out;background:radial-gradient(circle at 50% 58%,rgba(255,207,135,.55),rgba(255,207,135,0) 62%)';
document.body.appendChild(actionFlashEl);
let actionFlashTimer = null;
function actionFlash(color, ms) {
  if (f16ReducedMotion()) { actionFlashEl.style.opacity = '0'; return; }
  actionFlashEl.style.background = 'radial-gradient(circle at 50% 58%,' + (color || '#ffcf87')
    + ',rgba(0,0,0,0) 62%)';
  actionFlashEl.style.opacity = '0.55';
  if (actionFlashTimer) clearTimeout(actionFlashTimer);
  actionFlashTimer = setTimeout(() => { actionFlashEl.style.opacity = '0'; }, Math.max(80, Number(ms) || 220));
}

function toast(text, seconds) {
  toastEl.textContent = text;
  toastEl.style.opacity = '1';
  state.messageTimer = seconds || 1.7;
}

function comboMult() {
  return Math.min(8, 1 + Math.floor(state.combo / 2));
}

function scoreTick(points, bucket) {
  if (state.survival) return;
  const pts = points * comboMult();
  state.score += pts;
  if (bucket && !state.survival) {
    const b = state.trickBuckets[bucket] || (state.trickBuckets[bucket] = { pts: 0, count: 0 });
    b.pts += pts;
  }
}

function award(points, label) {
  if (state.survival) return;
  const mult = comboMult();
  const total = Math.round(points * mult);
  state.score += total;
  if (!state.survival) state.trickLog.push({ label, pts: total });
  state.combo += 1;
  state.comboTimer = 4.0;
  toast(label + '  +' + total + (mult > 1 ? '  x' + mult : ''));
  sound('point');
}

function trickBucketStart(label) {
  if (state.survival) return;
  const b = state.trickBuckets[label] || (state.trickBuckets[label] = { pts: 0, count: 0 });
  b.count += 1;
}

function bail() {
  manual = null;
  state.combo = 0;
  state.comboTimer = 0;
  state.score = Math.max(0, state.score - 25);
  if (state.survival) {
    state.health = Math.max(0, state.health - 8);
    state.stamina = Math.max(0, state.stamina - 15);
    if (comicVfx) comicVfx.bloodSplatter(player.x, groundHeight(player.x, player.y) + 0.7, -player.y, 0.9);
  }
  grind = null;
  player.v = 0;
  player.lift = 0;
  vfxBailFx();
  juiceImpactLive('bail', { impact: 1.1, dirX: Math.sin(player.h), dirY: Math.cos(player.h) });
  toast('Bail!  combo lost', 1.8);
  sound('bail');
  // Skate rig plays the Bail clip briefly; tickPlayerAnimations holds it for
  // 1.2 s, then resumes its normal selection. playClip guards a missing clip.
  const rig = rigs[player.vehType || player.type];
  if (rig) { rig.emoteT = 0; rig.pendingVictory = false; } // bail cancels emotes
  if (player.type === 'skate' && rig && rig.actions && rig.actions.Bail) {
    playClip(rig, 'Bail');
    rig.bailT = 1.2;
  }
}

function landTrick() {
  const air = trick.airTime;
  const fallV = Math.abs(trick.airV); // impact speed for the landing thud
  const landRig = rigs[player.vehType || player.type];
  if (landRig && landRig.riderMotion) landRig.riderMotion.land(fallV);
  if (landRig && landRig.actions && landRig.actions.Land) playActionClip('Land');
  const spin = Math.abs(trick.spin) * 180 / Math.PI;
  const flip = Math.abs(trick.flip); // rad of board roll this air
  const shove = Math.abs(trick.shove); // rad of board yaw this air
  const popBonus = trick.popBonus || 1; // x2 when the ollie popped out of a manual/wheelie
  const popKind = trick.popKind || '';
  trick.popBonus = 0;
  trick.popKind = '';
  trick.air = 0;
  trick.airV = 0;
  trick.airTime = 0;
  trick.spin = 0;
  trick.flip = 0;
  trick.shove = 0;
  trick.shoveTarget = 0;
  if (air > 0.25) camDipT = SKATE_FEEL.landDipS; // landing dip in updateCamera
  // Board tricks snap at touchdown only near a completed rotation: a full
  // 360 flip (or a 180 shove step) within ~57 deg counts, a board still
  // mid-flip/mid-shove slipped out and bails.
  const TOL = 1.0;
  const flipTurns = Math.round(flip / (2 * Math.PI));
  const flipOff = Math.abs(flip - flipTurns * 2 * Math.PI);
  const shoveSteps = Math.round(shove / Math.PI); // 180-deg steps
  const shoveOff = Math.abs(shove - shoveSteps * Math.PI);
  if ((flip > 0.6 && flipOff > TOL) || (shove > 0.6 && shoveOff > TOL)) {
    bail();
    return;
  }
  if (air < 0.16) return;
  vfxLandingFx(fallV);
  juiceImpactLive('land', { impact: Math.min(1.3, 0.6 + fallV / 8), dirX: Math.sin(player.h), dirY: Math.cos(player.h) });
  if (vfx && !comicVfx && vfx.asphaltDust) vfx.asphaltDust(vfxPoint(player.x, player.y, 0.05), { kind: 'land' });
  const spins = Math.round(spin / 180) * 180; // scoring keeps the rounded value
  // Labels stay honest to the ACTUAL yaw (spin, degrees): 180 only at >=165,
  // 360 only at >=330 — the old rounding labelled anything past 90 deg a 180.
  let name = spin >= 660 ? '720 ollie' : spin >= 330 ? '360 ollie'
           : spin >= 165 ? '180 ollie' : 'Ollie';
  let pts = 30 + air * 70 + spins * 0.45;
  if (flipTurns >= 1) {
    pts += 120 * flipTurns;
    name = 'Kickflip! ' + name;
  }
  if (shoveSteps % 2 === 1) { // landed at 180 (540 counts its two 180 landings)
    pts += 80 * Math.ceil(shoveSteps / 2);
    name = 'Shove-it! ' + name;
  }
  if (popBonus > 1) {
    pts *= popBonus;
    name = (popKind === 'wheelie' ? 'Wheelie pop! ' : 'Manual pop! ') + name;
  }
  award(pts, name);
  if (flipTurns >= 1) chalAdd('kickflip', flipTurns);
  if (shoveSteps % 2 === 1) chalAdd('shove', 1);
  sound('land', { scale: clamp(fallV / 7, 0.15, 1) });
}

const hudDirty = { veh: '', speed: '', score: '', time: '', combo: '', comboOp: '', comboLow: null, low: null, spot: '', arrow: '', hintOp: '', manualOn: null, manualLabel: '', manualNeedle: '', manualBg: '', manualDeg: '' };
let hudLastDomMs = 0;
function setHudText(el, key, value) {
  if (!el || hudDirty[key] === value) return;
  hudDirty[key] = value;
  el.textContent = value;
}
function updateHud() {
  const now = performance.now();
  const hudTick = now - hudLastDomMs >= 80; // ~12 Hz DOM writes on Safari
  if (hudTick) hudLastDomMs = now;
  setHudText(hudVeh, 'veh', VEH[player.vehType || player.type].name);
  if (hudTick) {
    setHudText(hudSpeed, 'speed', (player.v < -0.05 ? 'R · ' : '')
      + Math.round(player.v * 2.237) + ' mph · ' + Math.round(fpsEma) + ' fps');
  }
  setHudText(hudScore, 'score', Math.round(state.score).toLocaleString());
  if (state.survival && reputationWanted.getState().wanted > 0) {
    const w = reputationWanted.getState().wanted;
    setHudText(hudScore, 'score', Math.round(state.score).toLocaleString() + '  W' + w);
  }
  setHudText(hudTime, 'time', state.timed ? formatTime(state.time) : 'free');
  const low = !!(state.timed && state.time <= 10 && state.mode === 'play');
  if (hudDirty.low !== low) { hudDirty.low = low; hudTime.classList.toggle('low', low); }
  const mult = comboMult();
  const comboLabel = state.combo > 0
    ? ('x' + mult + (state.comboTimer > 0 ? ' · ' + state.comboTimer.toFixed(1) : ''))
    : '';
  setHudText(hudCombo, 'combo', comboLabel);
  const comboOp = state.combo > 0 ? '1' : '0';
  if (hudDirty.comboOp !== comboOp) { hudDirty.comboOp = comboOp; hudCombo.style.opacity = comboOp; }
  const comboLow = !!(state.combo > 0 && state.comboTimer > 0 && state.comboTimer <= 1.0);
  if (hudDirty.comboLow !== comboLow) {
    hudDirty.comboLow = comboLow;
    hudCombo.classList.toggle('low', comboLow);
  }
  // Manual/wheelie balance meter: needle at pitch/35 of half-scale, red near the bail.
  if (manual && state.mode === 'play') {
    if (hudDirty.manualOn !== 1) { hudDirty.manualOn = 1; manualHud.style.display = 'flex'; }
    const manLabel = manual.kind === 'wheelie' ? 'WHEELIE' : 'MANUAL';
    if (hudDirty.manualLabel !== manLabel) { hudDirty.manualLabel = manLabel; manualLabelEl.textContent = manLabel; }
    const needleLeft = (50 + clamp(manual.pitch, -35, 35) / 35 * 47).toFixed(1) + '%';
    if (hudDirty.manualNeedle !== needleLeft) { hudDirty.manualNeedle = needleLeft; manualNeedle.style.left = needleLeft; }
    const needleBg = Math.abs(manual.pitch) > 25 ? '#ff5a3c' : '#ffbe46';
    if (hudDirty.manualBg !== needleBg) { hudDirty.manualBg = needleBg; manualNeedle.style.background = needleBg; }
    const manDeg = Math.round(manual.pitch) + '°';
    if (hudDirty.manualDeg !== manDeg) { hudDirty.manualDeg = manDeg; manualDegEl.textContent = manDeg; }
  } else if (hudDirty.manualOn !== 0) {
    hudDirty.manualOn = 0;
    manualHud.style.display = 'none';
  }

  // Guidance: an unfinished Photo Tour wins (any vehicle); otherwise point at
  // the nearest rail or ledge while playing: that is where the points are.
  let near = null;
  let nearD = Infinity;
  let nearLabel = '';
  if (state.mode === 'play' && !state.survival && photoRunVisited.size < PHOTO_SPOTS.length) {
    for (const s of PHOTO_SPOTS) {
      if (photoRunVisited.has(s.n)) continue;
      const d = Math.hypot(s.x - player.x, s.y - player.y);
      if (d < nearD) { nearD = d; near = s; }
    }
    if (near) nearLabel = ' m \u00b7 Photo spot ' + near.n + ' \u00b7 ' + photoRunVisited.size + '/10';
  }
  if (!near && state.mode === 'play' && player.type === 'skate') {
    for (const spot of grindSpots) {
      const d = Math.hypot(spot.x - player.x, spot.y - player.y);
      if (d < nearD) { nearD = d; near = spot; }
    }
    if (near) nearLabel = ' m to a ledge';
  }
  if (near) {
    let rel = Math.atan2(near.x - player.x, near.y - player.y) - player.h;
    while (rel > Math.PI) rel -= Math.PI * 2;
    while (rel < -Math.PI) rel += Math.PI * 2;
    const arrow = 'rotate(' + (rel * 180 / Math.PI).toFixed(0) + 'deg)';
    if (hudDirty.arrow !== arrow) { hudDirty.arrow = arrow; spotArrow.style.transform = arrow; }
    setHudText(spotDist, 'spot', Math.round(nearD) + nearLabel);
    if (hudDirty.hintOp !== '1') { hudDirty.hintOp = '1'; spotHint.style.opacity = '1'; }
  } else if (hudDirty.hintOp !== '0') {
    hudDirty.hintOp = '0';
    spotHint.style.opacity = '0';
  }
  refreshBuildBtn();
  if (state.survival) updateSurvivalHud();
}

// Context Use: search loot > swing at a Hollow > bandage > eat > drink >
// refuel. The button label says what a tap will do, and it is disabled when
// nothing applies, so a tap never does nothing silently.
function pointInSitePoly(x, y, poly) {
  if (!Array.isArray(poly) || poly.length < 3) return false;
  let inside = false;
  for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
    const xi = Number(poly[i][0]), yi = Number(poly[i][1]);
    const xj = Number(poly[j][0]), yj = Number(poly[j][1]);
    if (((yi > y) !== (yj > y)) && (x < (xj - xi) * (y - yi) / ((yj - yi) || 1e-12) + xi)) inside = !inside;
  }
  return inside;
}
function inAnyBaseSite() {
  const sites = allBaseSites();
  for (const site of sites) if (site && pointInSitePoly(player.x, player.y, site.polygon_m)) return true;
  return false;
}
function nearIntactWorkbench() {
  if (!base || !base.isLoaded() || !base.listPieces) return null;
  for (const p of base.listPieces()) {
    if (!p || p.type !== 'workbench' || !(p.hp > 0)) continue;
    const fp = base.footprint(p.type, p.cell, p.rot);
    if (fp && Math.hypot(player.x - fp.cx, player.y - fp.cy) <= 3.6) return p;
  }
  return null;
}
// ---- slice 3: sleep + night-3 beat ---------------------------------------
// nearBedPiece(anywhere): an intact bedroll piece; anywhere=true ignores
// distance (evening prompt asks "do you own a bed", sleep asks "beside it").
function nearBedPiece(anywhere) {
  if (!base || !base.isLoaded() || !base.listPieces) return null;
  for (const pc of base.listPieces()) {
    if (!pc || pc.type !== 'bedroll' || !(pc.hp > 0)) continue;
    if (anywhere) return pc;
    const fp = base.footprint(pc.type, pc.cell, pc.rot);
    if (fp && Math.hypot(player.x - fp.cx, player.y - fp.cy) <= SLEEP_BED_RADIUS_M) return pc;
  }
  return null;
}
function dayProgressNow() {
  return survival ? Math.max(0, Math.min(1, survival.cycle / dayLengthFor(raidDayNow()))) : 0;
}
const night3Event = createNight3Event();
let night3WakeLine = '';
let lootSearchCount = 0;
let night3Figure = null, night3FigureT = 0;
function clearNight3Figure() {
  if (!night3Figure) return;
  try { scene.remove(night3Figure); } catch (e) {}
  night3Figure.traverse(o => { if (o.geometry) o.geometry.dispose(); if (o.material) o.material.dispose(); });
  night3Figure = null; night3FigureT = 0;
}
// Still dark silhouette outside the front door for ~7 s. Box figure only:
// no preload, no dynamic light, no movement, no damage, no new audio.
function showNight3Figure() {
  clearNight3Figure();
  let dx = player.x + 6, dy = player.y;
  try {
    const at = baseHouse && baseHouse.worldDoor ? baseHouse.worldDoor() : null;
    const site = base && base.getSite ? base.getSite() : null;
    if (at) {
      dx = at.x; dy = at.y;
      if (site && Array.isArray(site.polygon_m) && site.polygon_m.length) {
        let cx = 0, cy = 0;
        for (const pt of site.polygon_m) { cx += pt[0]; cy += pt[1]; }
        cx /= site.polygon_m.length; cy /= site.polygon_m.length;
        const vx = dx - cx, vy = dy - cy, vl = Math.hypot(vx, vy) || 1;
        dx += (vx / vl) * 2.6; dy += (vy / vl) * 2.6; // just outside the door
      }
    }
  } catch (e) {}
  const mat = new THREE.MeshBasicMaterial({ color: 0x05070a });
  const g = new THREE.Group();
  const part = (w, h, d, x, y) => {
    const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat);
    m.position.set(x, y, 0); g.add(m);
  };
  part(0.5, 1.05, 0.3, 0, 0.95); part(0.32, 0.36, 0.32, 0, 1.66);
  part(0.13, 0.85, 0.13, -0.34, 0.95); part(0.13, 0.85, 0.13, 0.34, 0.95);
  part(0.16, 0.62, 0.16, -0.14, 0.31); part(0.16, 0.62, 0.16, 0.14, 0.31);
  const eyeMat=new THREE.MeshBasicMaterial({color:0xdfeaff});
  for(const ex of[-0.08,0.08]){const eye=new THREE.Mesh(new THREE.BoxGeometry(0.05,0.05,0.02),eyeMat);eye.position.set(ex,1.7,0.18);g.add(eye);}
  const gz = groundHeight(dx, dy);
  g.position.set(dx, Number.isFinite(gz) ? gz : 0, -dy);
  g.rotation.y = Math.atan2(player.x - dx, player.y - dy);
  scene.add(g);
  night3Figure = g; night3FigureT = 7;
}


// First Bible playable arc: in-world marker/props/hunter, no pause actions.
// Phone-safe: ~20 boxes total, no preloads/lights/textures.
let earlyHunter=null, earlyMarker=null, earlyProps=null;
let earlyNathan=null, earlyDella=null, earlyCouncil=[], earlyHallows=[], earlyGenerator=null, earlyTownLights=null;
let earlyRed=null, earlySam=null, earlyPike=null;
// Slice 3: Hallow watcher (sighting only) and its leave timer.
let earlyWatcher=null;
// Slice 4: Sam and the Shepherds (M1–M6). Sam stays an independent figure.
let earlyShepherds=[], samProps=null;
const samWorld={ ready:false, tracks:null, slate:null, doorNote:null, bootPrints:null, coatTag:null, postMarks:null, horn:null,
  ridgeT:0, yardT:0, searchT:0, lastDefense:null, lastStage:'' };
// Slice 5: Tollmen and Ruth (L1–L6). Simple world props, no new art pipeline.
let lateProps=null;
const lateWorld={ ready:false, seals:[], roadblock:null, notice:null, posters:[], signs:[], ledger:null, roadblockPosts:[], posterHorns:[], noticeBoard:null, crew:[], exposed:[] };
const watcherPos={x:WATCHER_SITE.x,y:WATCHER_SITE.y};
let watcherT=0, watcherLeaveT=0;
// F3 (E2–E8): scene state for the early arc pass.
let watcherDay=1, edgeHallowTurnT=0, edgeHallow=null, earlySign=null, earlyBaitNote=null, earlyHideSpot=null;
let hunterCone=null, earlyPatrol=null, patrolClock=0, patrolSpotT=0, patrolWarnAt=-9999;
let swingNoiseAt=-99, earlyReadSign=false, earlyReadBait=false;
let townFolk=[], townHitT=2.4, buildHintShown=[], buildHintUntil=0, lastHollowText='';
let lastWantedHud = -1;
let lastScheduleToastAt = 0;
let lastMidLateDay = 0;
const hallowFight=[]; let townSwingT=0;
let debugHideStoryMarker=false;
const hunterPos={x:HELP_SITE.x+55,y:HELP_SITE.y+18,heading:0,walk:0,beatT:0,hitT:0,hitCd:0};
function standHunterInTown(){
 if(Math.hypot(hunterPos.x-TOWN_SITE.x,hunterPos.y-TOWN_SITE.y)>40){
  hunterPos.x=TOWN_SITE.x+2.4; hunterPos.y=TOWN_SITE.y;
 }
}
function makeFigure(color,eyeColor){
 const g=new THREE.Group(); const mat=new THREE.MeshBasicMaterial({color});
 const limbs=[];
 const part=(w,h,d,px,py,limb)=>{const m=new THREE.Mesh(new THREE.BoxGeometry(w,h,d),mat);
   if(limb){m.geometry.translate(0,-h/2,0);m.position.set(px,py,0);limbs.push(m);}else m.position.set(px,py,0);g.add(m);return m;};
 part(.52,1.05,.32,0,.98); part(.34,.38,.34,0,1.72);
 part(.14,.82,.14,-.36,1.38,1); part(.14,.82,.14,.36,1.38,1);
 part(.17,.68,.17,-.15,.68,1); part(.17,.68,.17,.15,.68,1);
 if(eyeColor){const em=new THREE.MeshBasicMaterial({color:eyeColor});
  for(const ex of[-.08,.08]){const e=new THREE.Mesh(new THREE.BoxGeometry(.045,.045,.02),em);e.position.set(ex,1.76,.18);g.add(e);}}
 g.userData.limbs=limbs; g.userData.storyFallback=true; return g;
}
let storyCastRequested=false, lateStoryCastRequested=false;
function storyClip(tpl, moving){
 const clips=tpl && tpl.animations || [];
 const want=moving?'Walk':'Idle';
 return clips.find(c=>c.name===want) || clips.find(c=>c.name==='Idle') || clips[0] || null;
}
function storyModelTemplate(modelId){
 // modelPack.peek() returns the shared template scene; clips live on scene.animations.
 const scene=modelPack.peek(modelId);
 if(!scene) return null;
 return { scene, animations: scene.animations || [] };
}
function upgradeStoryFigure(fig, modelId, moving){
 if(!fig || fig.userData.storyUpgraded) return false;
 const tpl=storyModelTemplate(modelId);
 if(!tpl) return false;
 const ok=attachStoryRig(fig, tpl, THREE, {
  enhance: (clone) => enhanceModelLook(clone, { pedestrian:true }),
  idleClip: moving ? 'Walk' : 'Idle',
 });
 if(ok) fig.userData.storyModelId=modelId;
 return ok;
}
function retryStoryCastUpgrade(){
 if(earlyHunter) upgradeStoryFigure(earlyHunter, MODEL_IDS.storyNpcs.hunter, false);
 if(earlyNathan) upgradeStoryFigure(earlyNathan, MODEL_IDS.storyNpcs.nathan, false);
 if(earlyDella) upgradeStoryFigure(earlyDella, MODEL_IDS.storyNpcs.della, false);
 const councilIds=[MODEL_IDS.storyNpcs.mayDoss, MODEL_IDS.storyNpcs.curtisHale, MODEL_IDS.storyNpcs.leonWard];
 earlyCouncil.forEach((f,i)=>upgradeStoryFigure(f, councilIds[i], false));
 if(earlyRed) upgradeStoryFigure(earlyRed, MODEL_IDS.storyNpcs.redHollis, false);
 if(earlySam) upgradeStoryFigure(earlySam, MODEL_IDS.storyNpcs.sam, false);
 for(const f of earlyShepherds) upgradeStoryFigure(f, MODEL_IDS.storyNpcs.shepherd, false);
 if(earlyPike) upgradeStoryFigure(earlyPike, MODEL_IDS.storyNpcs.vernonPike, false);
}
function tickStoryFigure(fig, dt, moving, clipName){
 if(!fig) return;
 if(fig.userData.mixer && fig.userData.actions){
  const opts = {};
  if (clipName === 'HitReact') {
    opts.returnClip = moving ? 'Walk' : (fig.userData.idleClip || 'Idle');
    if (fig.userData.forceHitReact) {
      fig.userData.currentAnim = '';
      fig.userData.oneShotT = 0;
      fig.userData.forceHitReact = false;
    }
  }
  playBoundClip(fig, clipName || (moving ? 'Walk' : 'Idle'), dt, THREE, opts);
 }else if(fig.userData.mixer){
  const tpl=fig.userData.storyTpl;
  const clip=storyClip(tpl, moving);
  if(clip && (!fig.userData.storyAction || fig.userData.storyAction.getClip()!==clip)){
   if(fig.userData.storyAction) fig.userData.storyAction.fadeOut(0.12);
   const a=fig.userData.mixer.clipAction(clip); a.reset().fadeIn(0.12).play();
   fig.userData.storyAction=a;
  }
  fig.userData.mixer.update(dt);
 }else if(fig.userData.limbs){
  fig.userData.limbs.forEach((m,i)=>{m.rotation.x=moving?Math.sin((fig.userData.walkPhase||0)+(i%2?Math.PI:0))*.65:0;});
 }
}
function requestStoryCast(){
 if(storyCastRequested) return;
 storyCastRequested=true;
 const early=MODEL_IDS.earlyStoryNpcs || [];
 modelPack.ensure(early).then(()=>{
  upgradeStoryFigure(earlyHunter, MODEL_IDS.storyNpcs.hunter, false);
  upgradeStoryFigure(earlyNathan, MODEL_IDS.storyNpcs.nathan, false);
  upgradeStoryFigure(earlyDella, MODEL_IDS.storyNpcs.della, false);
  const councilIds=[MODEL_IDS.storyNpcs.mayDoss, MODEL_IDS.storyNpcs.curtisHale, MODEL_IDS.storyNpcs.leonWard];
  earlyCouncil.forEach((f,i)=>upgradeStoryFigure(f, councilIds[i], false));
 }).catch(()=>{});
 if(!PHONE_BOOT) requestLateStoryCast();
}
function requestLateStoryCast(){
 if(lateStoryCastRequested) return;
 lateStoryCastRequested=true;
 modelPack.ensure(MODEL_IDS.lateStoryNpcs || []).catch(()=>{});
}
function makeHallowFigure(){
 const hollowTpl=storyModelTemplate(MODEL_IDS.hollow);
 if(hollowTpl && hollowTpl.scene){
  const g=new THREE.Group();
  const holder=new THREE.Group(); holder.rotation.y=Math.PI;
  const clone=cloneSkinnedScene(hollowTpl.scene);
  try{ enhanceModelLook(clone, { pedestrian:true }); }catch(e){}
  holder.add(clone); g.add(holder);
  const mixer=new THREE.AnimationMixer(clone);
  const actions={};
  for (const clip of (hollowTpl.animations || [])) {
    if (clip && clip.name) actions[clip.name] = mixer.clipAction(clip);
  }
  const pack=peekAnimPack();
  if (pack && pack.clips) bindAnimPack(mixer, actions, pack.clips);
  const start=actions.HallowStalk || actions.Walk || actions.Idle;
  if(start) start.play();
  g.userData.mixer=mixer; g.userData.actions=actions; g.userData.storyTpl=hollowTpl; g.userData.limbs=null;
  g.userData.currentAnim=start ? (actions.HallowStalk ? 'HallowStalk' : 'Walk') : '';
  g.userData.rswSharedModel=true;
  g.userData.storyUpgraded=true;
  g.userData.skinned=true;
  g.userData.storyFallback=false;
  return g;
 }
 if(PHONE_BOOT) modelPack.load(MODEL_IDS.hollow).catch(()=>{});
 return makeFigure(0x14181c,0xdfeaff);
}
function standClear(x, y, radius=0.55){
 if(!Number.isFinite(x) || !Number.isFinite(y)) return { x, y };
 const hit=collideBodyPush(x, y, radius);
 if(!hit[2]) return { x, y };
 const pushed={ x:x+hit[0], y:y+hit[1] };
 if(!collideBodyPush(pushed.x, pushed.y, radius)[2]) return pushed;
 for(let rad=1; rad<=18; rad++){
  for(let a=0;a<16;a++){
   const ang=a/16*Math.PI*2;
   const px=x+Math.cos(ang)*rad, py=y+Math.sin(ang)*rad;
   if(!collideBodyPush(px, py, radius)[2]) return { x:px, y:py };
  }
 }
 return pushed;
}
function placeEarly(obj,x,y,faceX,faceY,bob=0,easeDt){
 const stand=standClear(x,y);
 const gz=groundHeight(stand.x,stand.y); obj.position.set(stand.x,(Number.isFinite(gz)?gz:0)+bob,-stand.y);
 if(faceX!==undefined){
  const want=yawToward(stand.x,stand.y,faceX,faceY);
  obj.rotation.y = easeDt ? easeYaw(obj.rotation.y, want, easeDt) : want;
 }
 return stand;
}
function faceStoryToward(fig, dt, talking){
 if(!fig||!fig.visible) return;
 const x=fig.position.x, y=-fig.position.z;
 const dist=Math.hypot(player.x-x, player.y-y);
 if(!shouldFacePlayer(dist, talking)) return;
 fig.rotation.y=easeYaw(fig.rotation.y, yawToward(x,y,player.x,player.y), dt);
}
function trySkinStoryActor(fig, role) {
  if (!fig || fig.userData.skinned) return fig;
  const pack = peekAnimPack();
  const riderTpl = pedTemplates.A || riderTemplates.A || playerTemplate;
  const raiderTpl = modelPack.peek(MODEL_IDS.raiders.night) || modelPack.peek(MODEL_IDS.raiderNight);
  const hollowTpl = modelPack.peek(MODEL_IDS.hollow);
  const src = role === 'hunter' ? (raiderTpl || (riderTpl && riderTpl.scene) || riderTpl)
    : role === 'hallow' ? hollowTpl
    : ((riderTpl && riderTpl.scene) || riderTpl);
  if (!src) return fig;
  try {
    const clone = cloneSkinnedScene(src);
    clone.traverse(o => { if (o.isMesh) { o.castShadow = false; o.receiveShadow = true; } });
    const holder = new THREE.Group();
    holder.rotation.y = Math.PI;
    holder.add(clone);
    fig.add(holder);
    fig.traverse(o => { if (o.isMesh && o.parent === fig) o.visible = false; });
    const mixer = new THREE.AnimationMixer(clone);
    const actions = {};
    const clips = (src.animations || (riderTpl && riderTpl.animations) || []);
    for (const clip of clips) {
      if (clip && clip.name) actions[clip.name] = mixer.clipAction(clip);
    }
    if (pack && pack.clips) bindAnimPack(mixer, actions, pack.clips);
    fig.userData.skinned = true;
    fig.userData.mixer = mixer;
    fig.userData.actions = actions;
    fig.userData.currentAnim = '';
    fig.userData.role = role;
  } catch (e) { /* box figure stays */ }
  return fig;
}
function playStoryActorClip(fig, name, dt) {
  if (!fig || !fig.userData || !fig.userData.mixer) return;
  const actions = fig.userData.actions || {};
  const resolved = resolveClipName(name, actions);
  if (resolved && fig.userData.currentAnim !== resolved && actions[resolved]) {
    const next = actions[resolved];
    const prev = fig.userData.currentAnim && actions[fig.userData.currentAnim];
    next.reset(); next.setLoop(THREE.LoopRepeat, Infinity); next.play();
    if (prev && prev !== next) { next.fadeIn(0.18); prev.fadeOut(0.18); }
    fig.userData.currentAnim = resolved;
  }
  fig.userData.mixer.update(dt || 0.016);
}
function ensureEarlyWorld(){
 if(!earlyMarker){
  earlyMarker=new THREE.Group();
  const beam=new THREE.Mesh(new THREE.CylinderGeometry(.18,.55,18,8,1,true),
   new THREE.MeshBasicMaterial({color:0xffc84d,transparent:true,opacity:.32,depthWrite:false}));
  beam.position.y=9; earlyMarker.add(beam);
  const ring=new THREE.Mesh(new THREE.TorusGeometry(2.2,.09,6,28),
   new THREE.MeshBasicMaterial({color:0xffc84d}));
  ring.rotation.x=Math.PI/2; ring.position.y=.15; earlyMarker.add(ring);
  earlyMarker.visible=false; scene.add(earlyMarker);
 }
 if(!earlyProps){
  earlyProps=new THREE.Group();
  const dark=new THREE.MeshBasicMaterial({color:0x24201c});
  const radio=new THREE.Mesh(new THREE.BoxGeometry(.7,.45,.35),dark); radio.position.y=.28; earlyProps.add(radio);
  const ant=new THREE.Mesh(new THREE.CylinderGeometry(.015,.015,1.5,4),dark);
  ant.position.set(.25,1.05,0); ant.rotation.z=-.35; earlyProps.add(ant);
  const snare=new THREE.Mesh(new THREE.TorusGeometry(1.15,.045,5,24),
   new THREE.MeshBasicMaterial({color:0xd8c58a}));
  snare.rotation.x=Math.PI/2; snare.position.set(2.4,.08,0); earlyProps.add(snare);
  for(let i=0;i<5;i++){const stake=new THREE.Mesh(new THREE.BoxGeometry(.08,.55,.08),dark);
   const a=i/5*Math.PI*2; stake.position.set(2.4+Math.cos(a)*1.25,.25,Math.sin(a)*1.25); earlyProps.add(stake);}
  placeEarly(earlyProps,HELP_SITE.x,HELP_SITE.y); earlyProps.visible=false; scene.add(earlyProps);
 }
 if(!earlyHunter){
  earlyHunter=makeFigure(0x3a2d20,0xffe9a8); earlyHunter.visible=false; scene.add(earlyHunter);
  earlyHunter.userData.storyModelId=MODEL_IDS.storyNpcs.hunter;
  trySkinStoryActor(earlyHunter, 'hunter');
  const hunterShadow=createContactShadow(0.48,0.26); hunterShadow.position.y=0.01;
  hunterShadow.userData.keepStoryProp=true; earlyHunter.add(hunterShadow);
 }
 if(!earlyNathan){earlyNathan=makeFigure(0x2d4a5a,0xffffff);placeEarly(earlyNathan,NATHAN_SITE.x-2.2,NATHAN_SITE.y,TOWN_SITE.x,TOWN_SITE.y);earlyNathan.visible=false;scene.add(earlyNathan);
  earlyNathan.userData.storyModelId=MODEL_IDS.storyNpcs.nathan;
  trySkinStoryActor(earlyNathan, 'nathan');
  // Landmark tower now owns the mast. Keep a hidden stub so old keep-prop
  // lookups stay valid, but Nathan stands 2.2 m west of the post.
  const mast=new THREE.Mesh(new THREE.CylinderGeometry(.08,.14,11,5),new THREE.MeshBasicMaterial({color:0x333a40}));
  mast.position.set(2.2,5.5,0); mast.userData.keepStoryProp=true; mast.visible=false; earlyNathan.add(mast);
  const nathanShadow=createContactShadow(0.48,0.26); nathanShadow.position.y=0.01;
  nathanShadow.userData.keepStoryProp=true; earlyNathan.add(nathanShadow);}
 if(!earlyDella){earlyDella=makeFigure(0x6a2d3a,0xffffff);placeEarly(earlyDella,DELLA_SITE.x,DELLA_SITE.y,TOWN_SITE.x,TOWN_SITE.y);earlyDella.visible=false;scene.add(earlyDella);
  earlyDella.userData.storyModelId=MODEL_IDS.storyNpcs.della;
  trySkinStoryActor(earlyDella, 'della');
  const dellaShadow=createContactShadow(0.48,0.26); dellaShadow.position.y=0.01;
  dellaShadow.userData.keepStoryProp=true; earlyDella.add(dellaShadow);}
 if(!earlyCouncil.length){for(let i=0;i<3;i++){const f=makeFigure([0x445533,0x554433,0x334455][i],0xffffff);
   placeEarly(f,TOWN_SITE.x-3+i*3,TOWN_SITE.y,TOWN_SITE.x,TOWN_SITE.y-10);f.visible=false;scene.add(f);
   const councilShadow=createContactShadow(0.48,0.26); councilShadow.position.y=0.01;
   councilShadow.userData.keepStoryProp=true; f.add(councilShadow);
   earlyCouncil.push(f);}}
 if(!earlyRed){earlyRed=makeFigure(0x5a3a2a,0xffffff);placeEarly(earlyRed,1065,-1091,TOWN_SITE.x,TOWN_SITE.y);earlyRed.visible=false;scene.add(earlyRed);
  earlyRed.userData.storyModelId=MODEL_IDS.storyNpcs.redHollis;
  trySkinStoryActor(earlyRed, 'red');}
 if(!earlySam){earlySam=makeFigure(0x3a4a3a,0xffffff);placeEarly(earlySam,HOME_SITE.x,HOME_SITE.y,HOME_SITE.x,HOME_SITE.y-8);earlySam.visible=false;scene.add(earlySam);
  earlySam.userData.storyModelId=MODEL_IDS.storyNpcs.sam;
  trySkinStoryActor(earlySam, 'sam');
  const samShadow=createContactShadow(0.42,0.24); samShadow.position.y=0.01;
  samShadow.userData.keepStoryProp=true; earlySam.add(samShadow);}
 // Slice 4: three Shepherd figures at the 1205 gate for the search event.
 if(!earlyShepherds.length){for(let i=0;i<SHEPHERD_COUNT;i++){const f=makeFigure(0x4a4034,0xffffff);
   const ap=SHEPHERD_APPROACH[i%SHEPHERD_APPROACH.length];
   placeEarly(f,ap.x,ap.y,player.x,player.y);f.visible=false;scene.add(f);
   f.userData.storyModelId=MODEL_IDS.storyNpcs.shepherd;
   const shShadow=createContactShadow(0.48,0.26); shShadow.position.y=0.01;
   shShadow.userData.keepStoryProp=true; f.add(shShadow);
   earlyShepherds.push(f);}}
 ensureSamWorld();
 if(!earlyPike){earlyPike=makeFigure(0x4a3a28,0xffffff);placeEarly(earlyPike,2180,-2650,TOWN_SITE.x,TOWN_SITE.y);earlyPike.visible=false;scene.add(earlyPike);
  earlyPike.userData.storyModelId=MODEL_IDS.storyNpcs.vernonPike;
  trySkinStoryActor(earlyPike, 'pike');}
 requestStoryCast();
 if(!PHONE_BOOT || ['home','early-done'].includes(storyState.early)) requestLateStoryCast();
 if(!earlyGenerator){earlyGenerator=new THREE.Group();
  const box=new THREE.Mesh(new THREE.BoxGeometry(2.2,1.3,1.2),new THREE.MeshBasicMaterial({color:0x7a6420}));box.position.y=.65;earlyGenerator.add(box);
  // Slice 3: Shepherd sabotage made visible — snapped wires and a paper note.
  const wireMat=new THREE.MeshBasicMaterial({color:0xd4472a});
  for(const [wx,rz] of [[0.7,0.5],[-0.5,-0.65]]){const wire=new THREE.Mesh(new THREE.CylinderGeometry(.035,.035,1.1,5),wireMat);
   wire.position.set(wx,1.45,0.25); wire.rotation.z=rz; earlyGenerator.add(wire);}
  const stub=new THREE.Mesh(new THREE.CylinderGeometry(.04,.04,.5,5),wireMat); stub.position.set(-0.2,1.45,0.25); stub.rotation.x=1.1; earlyGenerator.add(stub);
  const note=new THREE.Mesh(new THREE.BoxGeometry(.6,.45,.04),new THREE.MeshBasicMaterial({color:0xf2ead8})); note.position.set(0.2,.9,.63); earlyGenerator.add(note);
  placeEarly(earlyGenerator,GENERATOR_SITE.x,GENERATOR_SITE.y);earlyGenerator.visible=false;scene.add(earlyGenerator);}
 if(!earlyTownLights){earlyTownLights=new THREE.Group();
  // Slice 3: town street lamps. Off until the generator is repaired, then on
  // and saved (powerRestored): the world change is visible and persists.
  const poleMat=new THREE.MeshBasicMaterial({color:0x2a2622});
  const headMat=new THREE.MeshBasicMaterial({color:0xffe9a8});
  const glowMat=new THREE.MeshBasicMaterial({color:0xffe9a8,transparent:true,opacity:.32,depthWrite:false});
  const poolMat=new THREE.MeshBasicMaterial({color:0xffe0a0,transparent:true,opacity:.26,depthWrite:false});
  for(let i=0;i<6;i++){const lamp=new THREE.Group();
   const pole=new THREE.Mesh(new THREE.CylinderGeometry(.07,.1,3.8,6),poleMat); pole.position.y=1.9; lamp.add(pole);
   const head=new THREE.Mesh(new THREE.BoxGeometry(.46,.2,.3),headMat); head.position.set(0,3.86,.18); lamp.add(head);
   const glow=new THREE.Mesh(new THREE.SphereGeometry(.42,8,6),glowMat); glow.position.set(0,3.8,.18); lamp.add(glow);
   const pool=new THREE.Mesh(new THREE.CircleGeometry(2.6,14),poolMat); pool.rotation.x=-Math.PI/2; pool.position.y=.04; lamp.add(pool);
   lamp.position.set(-18+i*7.2,0,(i%2?7:-7)); earlyTownLights.add(lamp);}
  placeEarly(earlyTownLights,TOWN_SITE.x,TOWN_SITE.y);earlyTownLights.visible=false;scene.add(earlyTownLights);}
 // Slice 3 (E6): the Hallow watcher uses the existing Hallow rig and clips.
 if(!earlyWatcher){earlyWatcher=makeHallowFigure(); earlyWatcher.visible=false; scene.add(earlyWatcher);}
 if(earlyWatcher&&earlyWatcher.userData&&earlyWatcher.userData.storyFallback)upgradeStoryFigure(earlyWatcher, MODEL_IDS.hollow, false);
 // F3 (E3/E4): clearing-edge Hallow, Shepherd sign, bait-radio note, hide spot,
 // hunter flashlight cone, escort-road patrol with its own cone. Same source
 // as the cleared clearing props: muted cream / rust / sage, ink outlines.
 if(!edgeHallow){edgeHallow=makeHallowFigure();edgeHallow.visible=false;scene.add(edgeHallow);}
 if(edgeHallow&&edgeHallow.userData&&edgeHallow.userData.storyFallback)upgradeStoryFigure(edgeHallow, MODEL_IDS.hollow, false);
 if(!earlySign){earlySign=new THREE.Group();
  const post=new THREE.Mesh(new THREE.CylinderGeometry(.07,.09,1.9,6),new THREE.MeshBasicMaterial({color:0x4a4034}));post.position.y=.95;earlySign.add(post);
  const board=new THREE.Mesh(new THREE.BoxGeometry(1.5,.8,.08),new THREE.MeshBasicMaterial({color:0xe6dcc4}));board.position.y=1.75;earlySign.add(board);
  const inkA=new THREE.Mesh(new THREE.BoxGeometry(1.1,.1,.02),new THREE.MeshBasicMaterial({color:0x2E2B26}));inkA.position.set(0,1.86,.05);earlySign.add(inkA);
  const inkB=new THREE.Mesh(new THREE.BoxGeometry(.8,.1,.02),new THREE.MeshBasicMaterial({color:0x2E2B26}));inkB.position.set(-.1,1.66,.05);earlySign.add(inkB);
  placeEarly(earlySign,HELP_SITE.x+4.2,HELP_SITE.y-2.6,HELP_SITE.x,HELP_SITE.y);earlySign.visible=false;scene.add(earlySign);}
 if(!earlyBaitNote){earlyBaitNote=new THREE.Group();
  const paper=new THREE.Mesh(new THREE.BoxGeometry(.5,.4,.03),new THREE.MeshBasicMaterial({color:0xefe6d0}));paper.position.y=1.0;earlyBaitNote.add(paper);
  const stamp=new THREE.Mesh(new THREE.BoxGeometry(.3,.07,.02),new THREE.MeshBasicMaterial({color:0xB35C3E}));stamp.position.set(0,1.02,.03);earlyBaitNote.add(stamp);
  placeEarly(earlyBaitNote,HELP_SITE.x+2.2,HELP_SITE.y+1.0,HELP_SITE.x,HELP_SITE.y);earlyBaitNote.visible=false;scene.add(earlyBaitNote);}
 if(!earlyHideSpot){earlyHideSpot=new THREE.Mesh(new THREE.RingGeometry(HIDE_SPOT.radius-.3,HIDE_SPOT.radius,20),
   new THREE.MeshBasicMaterial({color:0x7A8B6B,transparent:true,opacity:.5,depthWrite:false,side:THREE.DoubleSide}));
  earlyHideSpot.rotation.x=-Math.PI/2;earlyHideSpot.position.set(HELP_SITE.x+HIDE_SPOT.dx,.06,HELP_SITE.y+HIDE_SPOT.dy);earlyHideSpot.visible=false;scene.add(earlyHideSpot);}
 if(earlyHunter&&!hunterCone){hunterCone=new THREE.Mesh(new THREE.ConeGeometry(2.4,9,14,1,true),
   new THREE.MeshBasicMaterial({color:0xffe9a8,transparent:true,opacity:.15,depthWrite:false,side:THREE.DoubleSide}));
  hunterCone.rotation.x=-Math.PI/2;hunterCone.position.set(0,1.2,4.6);hunterCone.visible=false;earlyHunter.add(hunterCone);}
 if(!earlyPatrol){earlyPatrol=makeFigure(0x4a4034,0xffffff);placeEarly(earlyPatrol,ESCORT_ROAD.from.x,ESCORT_ROAD.from.y,ESCORT_ROAD.to.x,ESCORT_ROAD.to.y);
  earlyPatrol.visible=false;try{earlyPatrol.userData.storyModelId=MODEL_IDS.storyNpcs.shepherd||null;}catch(e){}
  const pc=new THREE.Mesh(new THREE.ConeGeometry(2.2,12,14,1,true),
   new THREE.MeshBasicMaterial({color:0xffe9a8,transparent:true,opacity:.13,depthWrite:false,side:THREE.DoubleSide}));
  pc.rotation.x=-Math.PI/2;pc.position.set(0,1.3,6.1);earlyPatrol.add(pc);scene.add(earlyPatrol);}
}
// Slice 3 (E8): making 1205 home claims the 1205 lot through the normal free
// base claim. No money, no council flag, no permission item.
function claim1205Home(){
 try{
  if(!base||!baseReady||!base.claimSite)return;
  if(claimedBaseId()===HOME_1205_SITE_ID)return;
  base.claimSite({ siteId: HOME_1205_SITE_ID });
 }catch(e){}
}
function hunterLostByAction(action){
 const r=advanceEarlyStory(storyState,{day:raidDayNow(),progress:dayProgressNow(),x:player.x,y:player.y,action});
 if(r.event){ vfxHitFx(hunterPos.x,hunterPos.y); applyEarlyEvent(r); return true; }
 return false;
}
function tryHunterGunshot(){
 if(!state.survival||!survival) return false;
 if(storyState.early!=='hunter-coming'&&storyState.early!=='caught') return false;
 if(!earlyHunter||!earlyHunter.visible) return false;
 const d=Math.hypot(player.x-hunterPos.x,player.y-hunterPos.y);
 if(d>14) return false;
 return hunterLostByAction('hunter-killed');
}
function tryHunterMelee(){
 if(!state.survival||!survival) return false;
 if(!earlyHunter||!earlyHunter.visible) return false;
 const d=Math.hypot(player.x-hunterPos.x,player.y-hunterPos.y);
 // Slice 2: a melee hit on the hunter before or during the escort kills him;
 // the torn Shepherd slate and 1205 note still carry the one-week warning.
 if(storyState.early==='hunter-coming'||storyState.early==='caught'){
  if(d>3.4) return false;
  const now=performance.now();
  if(hunterPos.hitCd && now<hunterPos.hitCd) return false;
  hunterPos.hitCd=now+420; hunterPos.hitT=.85;
  try{ sound('hit'); }catch(e){}
  return hunterLostByAction('hunter-killed');
 }
 if(storyState.early!=='silent') return false;
 if(d>3.4) return false;
 const now=performance.now();
 if(hunterPos.hitCd && now<hunterPos.hitCd) return false;
 hunterPos.hitCd=now+420;
 hunterPos.hitT=.85;
 hunterPos.beatT=.9;
 if(earlyHunter.userData){
  earlyHunter.userData.forceHitReact=true;
  earlyHunter.userData.idleClip='TiedCapturedIdle';
 }
 const r=applyHunterMeleeHit(storyState,{day:raidDayNow(),progress:dayProgressNow(),x:player.x,y:player.y});
 try{ sound('hit'); }catch(e){}
 vfxHitFx(hunterPos.x,hunterPos.y);
 if(typeof actionFlash==='function') actionFlash('rgba(255,190,90,.45)',280);
 if(r.broke){
  if(npcDialogueOpen) closeNpcDialogue();
  noteLedger('choice:hunter-beat:beat', 'I beat the hunter until he talked.');
  applyEarlyEvent(r);
 }else{
  storyState=r.state; persistStory();
  if(survival.hud) survival.hud.toast(r.line,2.2);
  else raidSay(r.line,2.4);
  syncUseButton();
 }
 return true;
}
function earlyUseAction(){
 if(npcDialogueOpen)return null;
 if(!state.survival||!survival)return null;
 const dHelp=Math.hypot(player.x-HELP_SITE.x,player.y-HELP_SITE.y);
 const dHunter=Math.hypot(player.x-hunterPos.x,player.y-hunterPos.y);
 // F3 (E3): the Shepherd sign and the bait-radio note read as world props.
 if(EDGE_STAGES.includes(storyState.early)&&!earlyReadSign&&Math.hypot(player.x-(HELP_SITE.x+4.2),player.y-(HELP_SITE.y-2.6))<5)return{kind:'story-read-sign',label:'Read the Shepherd sign'};
 if(EDGE_STAGES.includes(storyState.early)&&!earlyReadBait&&Math.hypot(player.x-(HELP_SITE.x+2.2),player.y-(HELP_SITE.y+1.0))<4.5)return{kind:'story-read-bait',label:'Read the note on the bait radio'};
 if(storyState.early==='trap'&&dHelp<8)return{kind:'story-set-trap',label:'Set your trap'};
 if(storyState.early==='hunter-coming'&&dHelp<8)return{kind:'story-check-trap',label:'Check the trap'};
 if(storyState.early==='town'&&dHunter<4)return{kind:'story-question',label:'Talk: interrogate hunter'};
 if(storyState.early==='silent'&&dHunter<4)return{kind:'story-beat',label:'Talk: make hunter talk'};
 const nearSite=(site,r)=>Math.hypot(player.x-site.x,player.y-site.y)<r;
 if(storyState.early==='hunter-dead'||storyState.early==='hunter-escaped'){
   if(!storyState.fallbackLead&&dHelp<8)return{kind:'story-read-fallback',label:'Read slate and tracks'};
   if(storyState.fallbackLead&&nearSite(HOME_SITE,14)&&raidDayNow()>=storyState.fallbackNoteDay)return{kind:'story-read-note',label:'Read the Shepherd note'};
 }
 // Slice 3: Nathan, Della and the council stay optional. When a contact is
 // dead, hostile or absent, the world fallback (repair notes, chalkboard,
 // board notice, cut wires) carries the same lead.
 const st3=storyState.early;
 if((st3==='week'||st3==='nathan')&&nearSite(NATHAN_SITE,6)){
   if(st3==='week'&&!npcGone('npc-nathan'))return{kind:'story-meet-nathan',label:'Talk to Nathan — give letter'};
   return{kind:'story-read-transmitter',label:'Read the transmitter notes'};
 }
 if((st3==='week'||st3==='nathan')&&nearSite(DELLA_SITE,6)){
   if(st3==='nathan'&&!npcGone('npc-della'))return{kind:'story-meet-della',label:'Talk to Della Price'};
   return{kind:'story-read-chalkboard',label:'Read the chalkboard job'};
 }
 if(st3==='defend'){const h=hallowFight.find(e=>e.hp>0&&Math.hypot(player.x-e.x,player.y-e.y)<3.2);
   if(h)return{kind:'story-swing-hallow',label:'Swing at Hallow ('+hallowFight.filter(e=>e.hp>0).length+' left)'};}
 if(st3==='council'&&nearSite(TOWN_SITE,8)){
   const councilAlive=['npc-may-doss','npc-curtis-hale','npc-leon-ward'].some(id=>!npcGone(id));
   if(councilAlive)return{kind:'story-talk-council',label:'Talk to the council'};
   return{kind:'story-read-council-notice',label:'Read the council notice'};
 }
 if(st3==='council'&&nearSite(GENERATOR_SITE,8))return{kind:'story-inspect-generator',label:'Inspect the cut wires'};
 if(st3==='power-out'&&nearSite(GENERATOR_SITE,8))return{kind:'story-repair-power',label:repairCostLabel(repairStockNow())};
 if(st3==='home'&&nearSite(HOME_SITE,14))return{kind:'story-make-home',label:'Make 1205 home'};
 const midAct = midLateUseAction();
 if (midAct) return midAct;
 const sideAct = sideJobUseAction();
 if (sideAct) return sideAct;
 const f15Act = f15UseAction();
 if (f15Act) return f15Act;
 return null;
}
function radioStaticBurst(secs){try{/* F14: radio-new cue owns the squelch */ if(typeof f14Fire==='function') f14Fire('radio-new'); else if(gameAudio&&gameAudio.playRadioStatic)gameAudio.playRadioStatic(secs);}catch(e){}}
// F3 (E2, audio-design): the quiet voice under the static, then the squelch.
function radioVoice(secs){try{if(gameAudio&&gameAudio.playRadioVoice)return gameAudio.playRadioVoice(secs||RADIO_VOICE.seconds);}catch(e){}return false;}
// Slice 1: arrival card, Ruth's letter sheet, first "help" radio call card.
let helpObjectiveHold = '';
let helpObjectiveHoldUntil = 0;
function storyCardOpen() {
  const h = document.getElementById('rsw-survival-hud');
  return !!(h && h.classList.contains('sh-card-on'));
}
function openLetterCard() {
  if (!survival || !survival.hud || !survival.hud.letter) return false;
  if (!storyState.letterRead) { storyState = markLetterRead(storyState); persistStory(); }
  survival.hud.letter({
    title: RUTH_LETTER.title,
    lines: RUTH_LETTER.lines,
    call: radioReplayFor(storyState),
    upcoming: radioLog(storyState, raidDayNow()),
    closeLabel: 'Back to the road',
    replayLabel: 'Play call again',
    onReplay: () => replayRadioCall(),
    onClose: () => {},
  });
  return true;
}
function openArrivalCard() {
  if (!survival || !survival.hud || !survival.hud.arrival) return false;
  survival.hud.arrival({
    title: ARRIVAL_CARD.title,
    lines: ARRIVAL_CARD.lines,
    readLabel: ARRIVAL_CARD.readLabel,
    dismissLabel: ARRIVAL_CARD.dismissLabel,
    onRead: () => { storyState = markLetterRead(storyState); persistStory(); openLetterCard(); },
    onDismiss: () => { storyState = markArrivalSeen(storyState); persistStory(); },
  });
  return true;
}
// ---- F12: one tutorial, one voice ----------------------------------------
let f12Options = (() => {
  try { return sanitizeOptions(JSON.parse(localStorage.getItem(OPTIONS_KEY) || 'null')); } catch (e) { return sanitizeOptions(null); }
})();
let f12Teach = null;
let f12PlayT = 0;
let f12OptionsPanel = null;
function f12SaveOptions() {
  try { localStorage.setItem(OPTIONS_KEY, JSON.stringify(f12Options)); } catch (e) { /* in-memory only */ }
}
function f12ApplyOptions() {
  try { applyOptionClasses(document.body, f12Options); } catch (e) { /* no body */ }
  window.__rswHaptic = () => f12Options.haptics === true;
  try { if (gameJuice && typeof gameJuice.setReducedMotion === 'function') gameJuice.setReducedMotion(f12Options.reducedMotion); } catch (e) { /* optional */ }
  if (f12OptionsPanel && f12OptionsPanel.render) f12OptionsPanel.render();
}
function f12SetOption(next) {
  f12Options = sanitizeOptions(next);
  f12SaveOptions();
  f12ApplyOptions();
  return { ...f12Options };
}
// F12: the guide's own plate shows only in free roam after the early arc.
// Early story done and the main story finished: free roam, post-game included.
function guideFreeRoamNow() {
  try {
    if (!storyState || storyState.early !== 'early-done') return false;
    const m = midLateArcs.getState();
    return !!(m.mainDone || m.late === 'late-done');
  } catch (e) { return false; }
}
function f12CardOpen() {
  try {
    if (document.body.classList.contains('ending-open') || document.body.classList.contains('npc-talking')) return true;
    const h = document.getElementById('rsw-survival-hud');
    if (h && (h.classList.contains('sh-card-on') || h.classList.contains('sh-radio-on') || h.classList.contains('sh-intro-on'))) return true;
    const d = document.getElementById('npc-dialogue');
    if (d && d.classList.contains('open')) return true;
  } catch (e) { /* optional */ }
  return false;
}
function helpModelNow() {
  const mh = missionHudNow();
  const g = survival && survival.guide;
  let side = null;
  try { side = (typeof sideStateInfo === 'function') ? sideStateInfo() : null; } catch (e) { side = null; }
  const raidLine = (survival && survival.nightRaid && typeof survival.nightRaid.hudLine === 'function') ? survival.nightRaid.hudLine() : '';
  return helpAnswer({
    // The raid line wins while a raid is live: it is the line on the plate.
    night: raidLine,
    mission: (mh && mh.plate) ? { id: mh.id, ask: mh.ask, step: mh.step, line: mh.line } : null,
    plate: (() => { try { return storyPlateLine(); } catch (e) { return ''; } })(),
    guide: (g && g.isActive && g.isActive() && g.freeRoamPlate && g.freeRoamPlate()) ? g.currentText() : '',
    side: side && (side.step || side.ask) ? { step: side.step, ask: side.ask } : null,
  });
}
function showHelpCardNow() {
  if (!survival || !survival.hud || !survival.hud.radioCall) return false;
  if (f12CardOpen()) return true; // a card is already up: never stack hints
  try { f14Fire('help-voice'); } catch (e) { /* optional */ }
  const a = helpModelNow();
  survival.hud.radioCall({
    title: a.title,
    line: a.line,
    body: '', objective: '', seconds: 14, dismissLabel: 'Got it',
  });
  return true;
}
function tickF12Teach(dt) {
  syncCardOpen();
  if (!f12Teach) return;
  f12Teach.update(dt);
  if (!survival || !state.survival || state.mode !== 'play') return;
  if (f12CardOpen() || buildMode) return;
  f12PlayT += dt;
  const g = survival.guide;
  if (!g || !g.taught) return;
  const promptEl = document.getElementById('sh-prompt');
  const hasPrompt = !!(promptEl && promptEl.classList.contains('sh-on'));
  const night = !!(survival.swarm && survival.swarm.active)
    || !!(survival.nightRaid && survival.nightRaid.isActive && survival.nightRaid.isActive());
  let claimed = false;
  try { claimed = !!claimedBaseId(); } catch (e) { claimed = false; }
  const next = pickTeach({ elapsed: f12PlayT, taught: g.taught(), hasPrompt, night, claimed, buildMode: !!buildMode });
  if (next) f12Teach.show(next, {});
}
// F13: one modal rule. body.card-open is set while any in-HUD card is open
// (dialogue, radio call, arrival/letter, mission card, ending); the CSS hides
// the side rail, weapon strip, haul pill, toast, teach highlight, help button
// and hints so nothing sits over a card.
function syncCardOpen() {
  try {
    if (!document.body) return false;
    const open = f12CardOpen();
    if (document.body.classList.contains('card-open') !== open) document.body.classList.toggle('card-open', open);
    return open;
  } catch (e) { return false; }
}
// F16: save-recovery and migration notices. The F13 modal rule hides toasts
// while a card is open, so a notice is HELD until no card is on screen, shown
// in the wide notice toast (no two-line clamp) for its full visible time, and
// never replaced: another card re-queues it, and the onboarding toast queues
// behind it instead of taking the slot.
let f16Notices = [];
let f16NoticeShowing = null;
function f16QueueNotice(text) {
  const s = text === undefined || text === null ? '' : String(text).trim();
  if (!s) return false;
  if (f16Notices.includes(s) || (f16NoticeShowing && f16NoticeShowing.text === s)) return false;
  f16Notices.push(s);
  return true;
}
function f16NoticeSeconds(text) {
  // 61 chars -> 7 s, short lines -> 5 s: long enough to read in full.
  return Math.max(5, Math.min(7, 4 + Math.ceil(String(text || '').length / 25)));
}
function f16TickNotices() {
  if (!survival || !survival.hud || !state.survival || state.mode !== 'play') return;
  const now = (typeof performance !== 'undefined' && performance.now) ? performance.now() : Date.now();
  const open = f12CardOpen();
  if (f16NoticeShowing) {
    if (open) {
      // A card opened over the notice: keep it for later, do not burn its time.
      f16Notices.unshift(f16NoticeShowing.text);
      f16NoticeShowing = null;
      try { survival.hud.toast('', 0); } catch (e) { /* optional */ }
      return;
    }
    if (now < f16NoticeShowing.until) return;
    f16NoticeShowing = null;
  }
  if (open || !f16Notices.length) return;
  const text = f16Notices.shift();
  const secs = f16NoticeSeconds(text);
  f16NoticeShowing = { text, until: now + secs * 1000 };
  try { survival.hud.toast(text, secs, { notice: true }); } catch (e) { /* optional */ }
}
function f16NoticesOpen() { return !!(f16Notices.length || f16NoticeShowing); }
// F13: wrap a built #npc-dialogue card as title + scrolling body + pinned
// actions. Runs after the builder finishes its synchronous append batch.
function f13ArrangeCard(box) {
  if (!box || !box.classList.contains('open')) return false;
  const kids = Array.from(box.children);
  if (!kids.length) return false;
  if (kids.some((k) => k.classList && (k.classList.contains('dlg-body') || k.classList.contains('dlg-actions')))) return false;
  const btns = kids.filter((k) => k.tagName === 'BUTTON');
  if (!btns.length) return false;
  const body = document.createElement('div'); body.className = 'dlg-body';
  const actions = document.createElement('div'); actions.className = 'dlg-actions';
  let title = null;
  for (const k of kids) {
    if (k.tagName === 'H2' && !title) { title = k; continue; }
    if (k.tagName === 'BUTTON') actions.appendChild(k); else body.appendChild(k);
  }
  box.textContent = '';
  if (title) box.appendChild(title);
  box.appendChild(body); box.appendChild(actions);
  box.dataset.actions = String(actions.children.length);
  box.classList.toggle('dlg-many', actions.children.length > 3);
  box.dataset.f13 = 'card';
  return true;
}
function f13Visible(el) {
  if (!el || !el.getClientRects || !el.getClientRects().length) return false;
  try {
    const cs = getComputedStyle(el);
    return cs.display !== 'none' && cs.visibility !== 'hidden' && Number(cs.opacity || 1) > 0;
  } catch (e) { return false; }
}
// F13 fix: the stacking layer of an element = the highest z-index on its
// positioned ancestors (a pause overlay, a map or kit sheet, the side rail).
function f13LayerOf(el) {
  let z = 0;
  try {
    for (let n = el; n && n.nodeType === 1; n = n.parentElement) {
      const cs = getComputedStyle(n);
      if (cs.position !== 'static') {
        const zv = parseInt(cs.zIndex, 10);
        if (Number.isFinite(zv)) z = Math.max(z, zv);
      }
    }
  } catch (e) { /* default layer */ }
  return z;
}
// F13 probe: every visible interactive element on screen, its rect, and any
// real overlap (ancestor/descendant pairs are one target). A target whose
// centre hit-tests to a higher layer (pause overlay, map or kit sheet) is
// reported in `occluded` and not audited: it is unreachable and the top layer
// takes the tap. Two overlapping targets in the same layer stay in the list,
// so two buttons on top of each other still fail the audit.
function f13LayoutAuditNow() {
  const sel = 'button, .rsw-orb, #rsw-stick, [role="button"], input[type="range"], a[href]';
  const els = Array.from(document.querySelectorAll(sel)).filter(f13Visible);
  const pair = new Map();
  let rects = [];
  const layers = {};
  const hits = {};
  for (const el of els) {
    const r = el.getBoundingClientRect();
    if (r.right - r.left < 1 || r.bottom - r.top < 1) continue;
    const key = el.id || ('el' + (rects.length + 1));
    pair.set(el, key);
    rects.push({ id: key, x0: r.left, y0: r.top, x1: r.right, y1: r.bottom, label: (el.getAttribute('aria-label') || el.textContent || '').trim().slice(0, 24) });
    layers[key] = f13LayerOf(el);
  }
  for (const [el, key] of pair) {
    const r = el.getBoundingClientRect();
    const cx = Math.min(window.innerWidth - 1, Math.max(0, (r.left + r.right) / 2));
    const cy = Math.min(window.innerHeight - 1, Math.max(0, (r.top + r.bottom) / 2));
    let hit = null;
    try { hit = document.elementFromPoint(cx, cy); } catch (e) { hit = null; }
    if (!hit || hit === el || el.contains(hit)) { hits[key] = { target: true }; continue; }
    const inter = !!(hit.closest && hit.closest(sel));
    hits[key] = { target: false, interactive: inter, layer: inter ? f13LayerOf(hit) : Infinity };
  }
  const keep = new Set(f13ReachableTargets(rects, hits, layers).map((r) => r.id));
  const occluded = rects.filter((r) => !keep.has(r.id)).map((r) => r.id);
  rects = rects.filter((r) => keep.has(r.id));
  const ignore = [];
  for (const a of els) for (const b of els) if (a !== b && a.contains && a.contains(b)) ignore.push([pair.get(a), pair.get(b)]);
  const res = f13LayoutAudit(rects, { ignore });
  return { w: window.innerWidth, h: window.innerHeight, cardOpen: document.body.classList.contains('card-open'), checked: res.checked, overlaps: res.overlaps, occluded, ok: res.ok };
}
function initF13PhoneUi() {
  try {
    if (!document.getElementById('f13-style')) {
      const st = document.createElement('style');
      st.id = 'f13-style';
      st.textContent = f13PhoneUiCss();
      document.head.appendChild(st);
    }
  } catch (e) { /* optional */ }
  try {
    const pr = document.getElementById('pause-radio-btn');
    if (pr && !pr.dataset.f13bound) {
      pr.dataset.f13bound = '1';
      pr.addEventListener('click', (ev) => {
        ev.preventDefault(); ev.stopPropagation();
        try { resumeGame(); } catch (e) { /* not paused */ }
        try { f14Fire('radio-old'); } catch (e) { /* optional */ }
        try { if (window.__rsw && typeof window.__rsw.openStoryPanel === 'function') window.__rsw.openStoryPanel(); } catch (e) { /* optional */ }
      });
    }
  } catch (e) { /* optional */ }
  try {
    const box = document.getElementById('npc-dialogue');
    if (box && typeof MutationObserver !== 'undefined' && !box.__f13obs) {
      const run = () => {
        if (box.__f13t) return;
        box.__f13t = setTimeout(() => { box.__f13t = 0; f13ArrangeCard(box); syncCardOpen(); }, 0);
      };
      const obs = new MutationObserver(run);
      obs.observe(box, { childList: true });
      box.__f13obs = obs;
    }
  } catch (e) { /* optional */ }
  syncCardOpen();
  if (window.__rsw) {
    window.__rsw.layoutAudit = () => f13LayoutAuditNow();
    window.__rsw.cardOpen = () => document.body.classList.contains('card-open');
  }
}
// ---- F16: perf probe, first-input delay, reset hooks ------------------------
let f16Fid = null;
let f16Perf = { active: null, samples: {} };
try {
  if (typeof PerformanceObserver !== 'undefined') {
    const po = new PerformanceObserver((list) => { const e = list.getEntries()[0]; if (e && f16Fid == null) f16Fid = Math.round(e.processingStart - e.startTime); });
    try { po.observe({ type: 'first-input', buffered: true }); } catch (e) { /* older browser */ }
  }
} catch (e) { /* optional */ }
function f16PerfStats(deltas) {
  const d = deltas.slice().sort((a, b) => a - b);
  const n = d.length;
  if (!n) return { frames: 0, ms: 0, avgMs: 0, p50Ms: 0, p95Ms: 0, maxMs: 0, fps: 0, longFrames: 0 };
  const sum = d.reduce((a, b) => a + b, 0);
  const at = (q) => d[Math.min(n - 1, Math.max(0, Math.floor(q * (n - 1))))];
  return {
    frames: n, ms: Math.round(sum), avgMs: +(sum / n).toFixed(2), p50Ms: +at(0.5).toFixed(2), p95Ms: +at(0.95).toFixed(2),
    maxMs: +d[n - 1].toFixed(2), fps: +(1000 / (sum / n)).toFixed(1), longFrames: d.filter((x) => x > 50).length,
  };
}
function f16PerfTick() {
  try {
    const a = f16Perf.active;
    if (a) { const now = performance.now(); a.deltas.push(now - a.last); a.last = now; if (a.deltas.length > 2400) a.deltas.shift(); }
  } catch (e) { /* optional */ }
  try { requestAnimationFrame(f16PerfTick); } catch (e) { /* no rAF */ }
}
function f16PerfInfo() {
  let nav = null;
  try {
    const n = performance.getEntriesByType ? performance.getEntriesByType('navigation')[0] : null;
    nav = n ? { responseMs: Math.round(n.responseEnd), dclMs: Math.round(n.domContentLoadedEventEnd), loadMs: Math.round(n.loadEventEnd) } : null;
  } catch (e) { /* optional */ }
  let memory = null;
  try {
    if (performance.memory) memory = { usedMB: +(performance.memory.usedJSHeapSize / 1048576).toFixed(2), totalMB: +(performance.memory.totalJSHeapSize / 1048576).toFixed(2), limitMB: +(performance.memory.jsHeapSizeLimit / 1048576).toFixed(2) };
  } catch (e) { /* optional */ }
  const bt = (window.__rsw && window.__rsw.bootTimes && typeof window.__rsw.bootTimes.dump === 'function') ? window.__rsw.bootTimes.dump() : null;
  return { fidMs: f16Fid, nav, memory, boot: bt, samples: { ...f16Perf.samples } };
}
function initF16Polish() {
  try { requestAnimationFrame(f16PerfTick); } catch (e) { /* optional */ }
  try { if (window.__rswMark) window.__rswMark('f16:playable'); } catch (e) { /* optional */ }
  try {
    if (window.__rsw) {
      window.__rsw.perfStart = (label) => { f16Perf.active = { label: String(label || 'run'), last: performance.now(), deltas: [] }; return true; };
      window.__rsw.perfStop = (label) => {
        const a = f16Perf.active; f16Perf.active = null;
        if (!a) return null;
        const key = String(label || a.label || 'run');
        const out = { label: key, ...f16PerfStats(a.deltas) };
        f16Perf.samples[key] = out;
        return out;
      };
      window.__rsw.perfInfo = () => f16PerfInfo();
      window.__rsw.resetStory = () => newGameStory();
      window.__rsw.fullReset = () => fullResetAll();
    }
  } catch (e) { /* optional */ }
}
function initF12Tutorial() {
  try {
    if (!document.getElementById('f12-style')) {
      const st = document.createElement('style');
      st.id = 'f12-style';
      st.textContent = teachCss() + optionsCss();
      document.head.appendChild(st);
    }
  } catch (e) { /* optional */ }
  f12Teach = createTeach({
    doc: document,
    getTaught: () => (survival && survival.guide && survival.guide.taught ? survival.guide.taught() : {}),
    markTaught: (id) => { try { if (survival && survival.guide && survival.guide.markTaught) survival.guide.markTaught(id); } catch (e) { /* optional */ } },
  });
  f12OptionsPanel = createOptionsPanel({
    doc: document,
    getOptions: () => f12Options,
    onChange: (next) => { f12SetOption(next); },
  });
  try {
    if (!document.getElementById('f16-style')) {
      const st = document.createElement('style');
      st.id = 'f16-style';
      st.textContent = f16Css();
      document.head.appendChild(st);
    }
  } catch (e) { /* optional */ }
  f16AttachResetRows();
  const optBtn = document.getElementById('options-btn');
  if (optBtn && !optBtn.dataset.f12bound) {
    optBtn.dataset.f12bound = '1';
    optBtn.addEventListener('click', (ev) => { ev.preventDefault(); ev.stopPropagation(); if (f12OptionsPanel) f12OptionsPanel.open(); });
  }
  const helpBtn = document.getElementById('f12-help-btn');
  if (helpBtn && !helpBtn.dataset.f12bound) {
    helpBtn.dataset.f12bound = '1';
    helpBtn.addEventListener('click', (ev) => { ev.preventDefault(); ev.stopPropagation(); showHelpCardNow(); });
  }
  f12ApplyOptions();
  if (window.__rsw) {
    window.__rsw.options = () => ({ ...f12Options });
    window.__rsw.setOption = (which, val) => {
      const cur = { ...f12Options };
      if (val === undefined) return f12SetOption(toggleOption(cur, which));
      if (which === 'stickSize' || which === 'textSize') cur[which] = val === 'large' ? 'large' : 'normal';
      else cur[which] = !!val;
      return f12SetOption(cur);
    };
    window.__rsw.openOptions = () => { if (f12OptionsPanel) f12OptionsPanel.open(); return true; };
    window.__rsw.openHelp = () => showHelpCardNow();
    window.__rsw.helpAnswer = () => helpModelNow();
    window.__rsw.teachState = () => ({
      ...(survival && survival.guide && survival.guide.taught ? survival.guide.taught() : {}),
      active: f12Teach ? f12Teach.active() : null,
    });
    window.__rsw.teachControl = (id, opts = {}) => (f12Teach ? f12Teach.show(id, { force: opts.force === true }) : false);
    window.__rsw.guideFreeRoam = () => guideFreeRoamNow();
    window.__rsw.f12CardOpen = () => f12CardOpen();
    // F16: held save notices (read-only probe).
    window.__rsw.saveNotice = () => ({
      pending: f16Notices.slice(),
      showing: f16NoticeShowing ? { text: f16NoticeShowing.text, remainMs: Math.max(0, Math.round(f16NoticeShowing.until - ((typeof performance !== 'undefined' && performance.now) ? performance.now() : Date.now()))) } : null,
      open: f12CardOpen(),
    });
  }
}
function showRadioCallCard(event, opts = {}) {
  if (!survival || !survival.hud || !survival.hud.radioCall) return false;
  const card = helpCardFor(storyState, event);
  if (!card) return false;
  if (event === 'help1' || event === 'help2') radioVoice(RADIO_VOICE.seconds);
  if (!opts.replay) {
    // One objective line for a few seconds, then the guide line comes back.
    helpObjectiveHold = card.objective;
    helpObjectiveHoldUntil = performance.now() + 9000;
    survival.hud.setObjective(helpObjectiveHold);
  }
  survival.hud.radioCall({
    title: card.title,
    line: card.line,
    body: card.body,
    objective: card.objective,
    seconds: 9,
    replayLabel: 'Play call again',
    dismissLabel: 'Got it',
    replay: !!opts.replay,
    onReplay: () => { radioStaticBurst(2.2); radioVoice(RADIO_VOICE.seconds); showRadioCallCard(event, { replay: true }); },
  });
  return true;
}
function replayRadioCall() {
  if (!radioReplayFor(storyState)) return false;
  radioStaticBurst(2.2); radioVoice(RADIO_VOICE.seconds);
  return showRadioCallCard('help1', { replay: true });
}
// Slice 3: a dead or hostile contact is gone from the street; the world
// fallback still carries the lead. wanted>=4 makes Curtis hostile (wanted.js).
function npcGone(id){
 try{const rep=reputationWanted.getState();
  if((rep.deadContacts||[]).includes(id)||(rep.hostileContacts||[]).includes(id))return true;
  if(id==='npc-curtis-hale'&&rep.wanted>=4)return true;
 }catch(e){}
 return false;
}
function spawnHallowFight(){
 if(hallowFight.length)return;
 for(let i=0;i<3;i++){const f=makeHallowFigure();scene.add(f);
  hallowFight.push({fig:f,x:DELLA_SITE.x+22+i*5,y:DELLA_SITE.y-12+i*7,hp:2,walk:i*2,hitT:0});}
 // F3 (E7): townsfolk in the square with health the Hallows can take.
 if(!townFolk.length){for(const f of TOWN_FOLK){const fig=makeFigure(0x7A8B6B,0xEDE3CC);
   placeEarly(fig,TOWN_SITE.x+f.dx,TOWN_SITE.y+f.dy,TOWN_SITE.x,TOWN_SITE.y);fig.visible=false;scene.add(fig);
   townFolk.push({fig,x:TOWN_SITE.x+f.dx,y:TOWN_SITE.y+f.dy,hp:TOWN_FOLK_HP,hitT:0});}}
}
// F3 (E7): stock check for the one-tap generator repair cost (2 parts, 1 wood).
function repairStockNow(){try{const st=stockNow()||{};return {parts:(st.parts||0),wood:(st.wood||0)};}catch(e){return {parts:0,wood:0};}}
function homeLit(){try{const pieces=(base&&base.listPieces)?base.listPieces():[];return homeLitFromPieces(pieces);}catch(e){return false;}}
function showSabotageNoteCard(){
 if(!survival||!survival.hud||!survival.hud.radioCall)return;
 survival.hud.radioCall({title:SABOTAGE_NOTE_TITLE,line:'THE SHEPHERDS CUT THE WIRES',body:SABOTAGE_NOTE_LINE,objective:earlyObjective(storyState,raidDayNow()),seconds:12,dismissLabel:'Got it'});
}
function applyEarlyEvent(r){
 if(!r.event)return false;
 const prevStage=storyState.early;
 const prevHud=(missionSet.length&&storyState.early!=='early-done')?missionHudNow():null;
 if(r.event==='help1'||r.event==='help2')radioStaticBurst(2.2); // broken "help" through static
 if(r.event==='trap')radioStaticBurst(1.4); // bait radio on a loop
 storyState=r.state;persistStory();raidSay(r.line,6);
 // F2: fail-forward notes land in the choice ledger, and a stage change that
 // leaves the active mission completes it (reward grant + completion card).
 if(r.event==='fallback-lead')noteLedger('fallback-lead', storyState.hunterOutcome==='escaped'
  ?'The hunter broke free and ran. I read the torn Shepherd slate and tracks at the trap.'
  :'The hunter died. I read the torn Shepherd slate and tracks at the trap.');
 if(r.event==='fallback-note')noteLedger('fallback-note','A Shepherd note at 1205 in the morning: more are coming, one week.');
 // Card events show one card instead of a stacked toast.
 const cardEvents=['help1','help2','hallow-watcher','power-out','sabotage-note'];
 if(cardEvents.includes(r.event)&&r.event!=='help1'&&r.event!=='help2'){/* card instead of toast */}
 else if(survival.hud&&r.event!=='help1'&&r.event!=='help2')survival.hud.toast(r.line,6);
 if(r.event==='help1'||r.event==='help2')showRadioCallCard(r.event);
 // Slice 3 (E6): Hallow watcher. World figure at the town edge + sighting card.
 // It only stands, watches and leaves. It never chases and never damages Eli.
 if(r.event==='hallow-watcher'){
  ensureEarlyWorld();
  watcherPos.x=WATCHER_SITE.x; watcherPos.y=WATCHER_SITE.y; watcherT=WATCHER_SHOW_SECS; watcherLeaveT=0; watcherDay=raidDayNow();
  try{if(gameAudio&&gameAudio.startWatcherHum)gameAudio.startWatcherHum();}catch(e){}
  if(earlyWatcher){const st=placeEarly(earlyWatcher,WATCHER_SITE.x,WATCHER_SITE.y,player.x,player.y); watcherPos.x=st.x; watcherPos.y=st.y; earlyWatcher.visible=true;}
  if(survival.hud&&survival.hud.radioCall)survival.hud.radioCall({title:WATCHER_CARD.title,line:WATCHER_CARD.line,body:WATCHER_CARD.body,objective:WATCHER_CARD.objective,seconds:12,dismissLabel:'Got it'});
 }
 // Slice 3 (E7): Shepherd power sabotage note at the generator.
 if(r.event==='power-out'||r.event==='sabotage-note'){ensureEarlyWorld();showSabotageNoteCard();}
 if(r.event==='hunter-coming'){hunterPos.x=HELP_SITE.x+55;hunterPos.y=HELP_SITE.y+18;}
 if(r.event==='caught'){hunterPos.x=HELP_SITE.x+2.4;hunterPos.y=HELP_SITE.y;}
 if(r.event==='defend'){spawnHallowFight();townFolk.forEach(t=>{t.hp=TOWN_FOLK_HP;t.hitT=0;if(t.fig)t.fig.visible=true;});townHitT=1.2;townSwingT=1.2;}
 if(r.event==='caught'){patrolClock=0;patrolSpotT=0;}
 if(r.event==='hunter-coming'&&survival&&survival.hud&&survival.hud.toast)survival.hud.toast('Hide spot marked in sage. Stay out of his light.',4.5);
 // F7: the week deadline at zero is visible: a Shepherd night card, never a game over.
 if(r.event==='week-expired'){
  if(survival&&survival.hud&&survival.hud.radioCall)survival.hud.radioCall({title:SHEPHERD_NIGHT_TITLE,line:'SHEPHERDS RIDE THE RIDGE TONIGHT',body:r.line,objective:earlyObjective(storyState,raidDayNow()),seconds:12,dismissLabel:'Got it'});
  else if(survival&&survival.hud)survival.hud.toast(r.line,7);
 }
 if(r.event==='power-out'&&typeof actionFlash==='function')actionFlash('rgba(0,0,10,.75)',700);
 if(r.event==='power'){if(earlyTownLights)earlyTownLights.visible=true;if(typeof actionFlash==='function')actionFlash('rgba(255,233,168,.5)',500);}
 // F2: after this event's own card is up, a stage change that leaves the
 // active mission completes it. The completion card queues behind the radio
 // card (F1 flow: radio card first, then the completion card).
 missionOnTransition(prevStage, prevHud);
 renderStoryPanel(); syncUseButton(); return true;
}

let npcDialogueOpen=false;
let dialogueUnlockAt=0;
function setNpcDialogueOpen(open){
 npcDialogueOpen=!!open;
 if(typeof document!=='undefined'&&document.body) document.body.classList.toggle('npc-talking', npcDialogueOpen);
 if(!npcDialogueOpen) dialogueUnlockAt=performance.now()+DIALOGUE_INPUT_LOCK_MS;
}
function closeNpcDialogue(){
 const box=document.getElementById('npc-dialogue');
 if(box){ box.className=''; box.textContent=''; }
 setNpcDialogueOpen(false);
 syncUseButton();
}
function bindDialogueTap(btn, fn){
 if(!btn) return;
 let armed=false;
 let fired=false;
 const run=()=>{ if(fired) return; fired=true; fn(); };
 const down=(e)=>{ e.preventDefault(); e.stopPropagation(); armed=true; fired=false; };
 const up=(e)=>{
  e.preventDefault(); e.stopPropagation();
  if(!armed) return;
  armed=false;
  run();
 };
 btn.addEventListener('pointerdown', down);
 btn.addEventListener('pointerup', up);
 btn.addEventListener('pointercancel', ()=>{ armed=false; });
 // Gamepad A / keyboard activate still arrive as click.
 btn.addEventListener('click', (e)=>{ e.preventDefault(); e.stopPropagation(); run(); });
}
function openNpcDialogue(npcId){
 const d=NPC_DIALOGUES[npcId]; const box=document.getElementById('npc-dialogue');
 if(!d||!box)return false;
 if (npcId === 'nathan') playActionClip('HandOverItem', { once: true });
 else playActionClip('TalkGesture', { once: false, hold: 1.4 });
 if(survival&&survival.hud&&survival.hud.closeRadioCall) survival.hud.closeRadioCall();
 setNpcDialogueOpen(true); box.className='open'; box.textContent='';
 box.setAttribute('role','dialog'); box.setAttribute('aria-modal','true');
 const h=document.createElement('h2'); h.textContent=d.name; box.appendChild(h);
 const prompt=document.createElement('p'); prompt.textContent=d.prompt; box.appendChild(prompt);
 d.choices.forEach((c,i)=>{
   const b=document.createElement('button'); b.textContent=(i+1)+'. '+c.label; b.dataset.npcChoice=c.id;
   bindDialogueTap(b,()=>{
     const prevStage=storyState.early;
     const prevHud=(missionSet.length&&storyState.early!=='early-done')?missionHudNow():null;
     const r=applyNpcDialogue(storyState,npcId,c.id,{day:raidDayNow(),progress:dayProgressNow(),x:player.x,y:player.y});
     closeNpcDialogue();
     // F3 (E5): the hunter reacts after each hit; only the third hit breaks him.
     if(!r.event&&r.reply){ storyState=r.state; persistStory();
       raidSay(r.reply,6); if(survival.hud&&survival.hud.toast)survival.hud.toast(r.reply,6);
       hunterPos.beatT=1.2; hunterPos.hitT=.5; if(typeof actionFlash==='function')actionFlash('rgba(255,190,90,.45)',350);
       renderStoryPanel();
     }
     if(r.event){ storyState=r.state; persistStory();
       const choiceText=choiceLedgerText(npcId,r.choice||c);
       if(choiceText)noteLedger('choice:'+npcId+':'+c.id, choiceText);
       missionOnTransition(prevStage, prevHud);
       raidSay(r.reply,7); if(survival.hud)survival.hud.toast(r.reply,7);
       // Reuse event side-effects (hunter recoil, defend spawn, flashes)
      if(r.event==='defend')spawnHallowFight();
       if(r.event==='power-out'){showSabotageNoteCard();if(typeof actionFlash==='function')actionFlash('rgba(0,0,10,.75)',700);}
       if(npcId==='hunter-beat'){hunterPos.beatT=1.2; swingNoiseAt=performance.now()/1000; if(typeof actionFlash==='function')actionFlash('rgba(255,190,90,.45)',350);}
       renderStoryPanel();
     }
     syncUseButton();
   });
   box.appendChild(b);
 });
 const close=document.createElement('button'); close.textContent='Walk away';
 bindDialogueTap(close,()=>{ closeNpcDialogue(); });
 box.appendChild(close);
 syncUseButton(); return true;
}
function earlyStoryAction(action){
 const npcByAction={'question':'hunter','beat':'hunter-beat','meet-nathan':'nathan','meet-della':'della','talk-council':'council'};
 const councilAlive=['npc-may-doss','npc-curtis-hale','npc-leon-ward'].some(id=>!npcGone(id));
 const npcAlive=action==='meet-nathan'? !npcGone('npc-nathan') : action==='meet-della'? !npcGone('npc-della') : action==='talk-council'? councilAlive : true;
 if(npcByAction[action]&&npcAlive&&!npcDialogueOpen) return openNpcDialogue(npcByAction[action]);
 if(!npcAlive&&(action==='meet-nathan'||action==='meet-della'||action==='talk-council')) action={'meet-nathan':'read-transmitter','meet-della':'read-chalkboard','talk-council':'read-council-notice'}[action];
 ensureEarlyWorld();
 if (action === 'midlate') return applyMidLateUse();
 if (action === 'side') return applySideJobUse();
 if (action === 'f15') return applyF15Use();
 // F3 (E3): the Shepherd sign and bait-radio note read as world props (no advance).
 if(action==='read-sign'||action==='read-bait'){
  const c=action==='read-sign'?EDGE_SIGN:EDGE_BAIT_NOTE;
  if(action==='read-sign')earlyReadSign=true; else earlyReadBait=true;
  if(survival&&survival.hud&&survival.hud.radioCall)survival.hud.radioCall({title:c.title,line:c.line,body:c.body,objective:earlyObjective(storyState,raidDayNow()),seconds:10,dismissLabel:'Got it'});
  syncUseButton(); return true;
 }
 // F3 (E7): generator repair is one tap with a cost: 2 parts, 1 wood.
 if(action==='repair-power'){
  const cost={parts:2,wood:1};
  if(!canAfford(cost)){const msg='Repair needs '+missingCost(cost);if(survival&&survival.hud&&survival.hud.toast)survival.hud.toast(msg,2.6);return false;}
  const paid=payCost(cost); if(!paid.ok)return false;
  try{ saveSurvivalStore({}); }catch(e){}
 }
 const map={'set-trap':'set-trap','question':'question','beat':'beat','meet-nathan':'meet-nathan','meet-della':'meet-della','read-transmitter':'read-transmitter','read-chalkboard':'read-chalkboard','talk-council':'talk-council','read-council-notice':'read-council-notice','inspect-generator':'inspect-generator','repair-power':'repair-power','make-home':'make-home','read-fallback':'read-fallback','read-note':'read-note'};
 if(action==='set-trap') playActionClip('SetTrap');
 if(action==='check-trap'){ playActionClip('CheckTrap', { once: false, hold: 1.1 }); return true; }
 if(action==='beat') playActionClip('MeleeSwing');
 if(action==='repair-power') playActionClip('RepairTech', { once: false, hold: 1.3 });
 if(action==='swing-hallow'){ swingNoiseAt=performance.now()/1000; playActionClip('MeleeSwing'); const h=hallowFight.filter(e=>e.hp>0).sort((a,b)=>Math.hypot(player.x-a.x,player.y-a.y)-Math.hypot(player.x-b.x,player.y-b.y))[0];
  if(h&&Math.hypot(player.x-h.x,player.y-h.y)<3.4){h.hp--;h.hitT=.5;h.x+=(h.x-player.x)*.35;h.y+=(h.y-player.y)*.35;
   if(typeof actionFlash==='function')actionFlash('rgba(180,220,255,.4)',220);
   if(h.hp<=0){h.fig.visible=false;raidSay('Hallow down. '+hallowFight.filter(e=>e.hp>0).length+' left.',3);}
   if(hallowFight.every(e=>e.hp<=0))applyEarlyEvent(advanceEarlyStory(storyState,{day:raidDayNow(),action:'defended'}));
   syncUseButton();return true;}return false;}
 if(action==='make-home')claim1205Home();
 const r=advanceEarlyStory(storyState,{day:raidDayNow(),progress:dayProgressNow(),
  x:player.x,y:player.y,action:map[action]||action});
 if(applyEarlyEvent(r)&&action==='beat'){hunterPos.beatT=1.2;
  if(typeof actionFlash==='function')actionFlash('rgba(255,190,90,.45)',350);}
 return !!r.event;
}
function tickEarlyStory(dt=0.016){
 if(!state.survival||!survival)return;
 ensureEarlyWorld();
 retryStoryCastUpgrade();
 const stage=storyState.early;
 // Hunter movement: walks into snare, then follows Eli on escort, then stands in town.
 let moving=false;
 if(stage==='hunter-coming'){
  const tx=HELP_SITE.x+2.4,ty=HELP_SITE.y,dx=tx-hunterPos.x,dy=ty-hunterPos.y,d=Math.hypot(dx,dy);
  const playerD=Math.hypot(player.x-hunterPos.x,player.y-hunterPos.y);
  // Hide (crouch or walk+brake) to let him reach the snare. Stay in the open
  // in sight for 10 s and he spooks and runs -> hunter-escaped fallback.
  const spotted=playerD<9.5 && !(input.crouch || (player.type==='walk' && input.brake));
  hunterPos.waitT=spotted?(hunterPos.waitT||0)+dt:0;
  if(spotted && hunterPos.waitT>=10){
   hunterPos.waitT=0;
   applyEarlyEvent(advanceEarlyStory(storyState,{day:raidDayNow(),progress:dayProgressNow(),x:player.x,y:player.y,action:'hunter-escaped'}));
  } else if(d<.7&&!spotted){
   applyEarlyEvent(advanceEarlyStory(storyState,{day:raidDayNow(),progress:dayProgressNow(),x:player.x,y:player.y,action:'hunter-caught'}));
  } else if(spotted){ moving=false; }
  else {const sp=Math.min(d,4.2*dt);hunterPos.x+=dx/d*sp;hunterPos.y+=dy/d*sp;moving=true;}
 }else if(stage==='caught'){
  // F3 (E4, level-design): one Shepherd patrol walks the escort road with a
  // light cone. If the cone catches Eli the hunter holds still until it
  // passes. No fail state: the beat only slows down.
  patrolClock+=dt;
  const ppose=patrolPose(patrolClock);
  if(earlyPatrol)placeEarly(earlyPatrol,ppose.x,ppose.y,ppose.x+ppose.dirx,ppose.y+ppose.diry);
  const inLight=patrolSpots({px:player.x,py:player.y,pose:ppose});
  patrolSpotT=inLight?Math.min(8,patrolSpotT+dt):0;
  if(inLight&&performance.now()-patrolWarnAt>9000){patrolWarnAt=performance.now();if(survival&&survival.hud&&survival.hud.toast)survival.hud.toast('Patrol light on you. Wait for it to pass.',3);}
  const dx=player.x-hunterPos.x,dy=player.y-hunterPos.y,d=Math.hypot(dx,dy);
  if(patrolSpotT>0){/* hunter waits in shadow while the patrol cone is on Eli */}
  else if(d>55){hunterPos.x=player.x-dx/d*18;hunterPos.y=player.y-dy/d*18;} // car catch-up, no soft-lock
  else if(d>3.2){const sp=Math.min(d-3.2,Math.max(4.6,Math.abs(player.v||0)*.92)*dt);
   hunterPos.x+=dx/d*sp;hunterPos.y+=dy/d*sp;moving=true;}
  const hunterNearTown=Math.hypot(hunterPos.x-TOWN_SITE.x,hunterPos.y-TOWN_SITE.y)<120;
  if(hunterNearTown)applyEarlyEvent(advanceEarlyStory(storyState,{day:raidDayNow(),hunterNearTown:true}));
 }else if(['town','silent','week','nathan','della','defend','council'].includes(stage)){
  standHunterInTown();
 }
 hunterPos.walk=moving?hunterPos.walk+dt*8:0;
 hunterPos.beatT=Math.max(0,hunterPos.beatT-dt);
 hunterPos.hitT=Math.max(0,(hunterPos.hitT||0)-dt);
 const showHunter=['hunter-coming','caught','town','silent','week','nathan','della','defend','council'].includes(storyState.early);
 earlyHunter.visible=showHunter;
 if(showHunter){
  const bob=moving?Math.abs(Math.sin(hunterPos.walk))*.08:0;
  const face=stage==='hunter-coming'?HELP_SITE:player;
  const hunterStand=placeEarly(earlyHunter,hunterPos.x,hunterPos.y,face.x,face.y,bob, moving?0:dt);
  hunterPos.x=hunterStand.x; hunterPos.y=hunterStand.y;
  earlyHunter.rotation.z=hunterPos.beatT>0?Math.sin(hunterPos.beatT*18)*.18:0;
  earlyHunter.userData.walkPhase=hunterPos.walk;
  earlyHunter.userData.idleClip=(stage==='caught'||stage==='town'||stage==='silent')?'TiedCapturedIdle':'GuardIdle';
  const hunterClip = storyClipFor('hunter', { stage, moving, talking: npcDialogueOpen, hit: (hunterPos.hitT||0)>0 });
  tickStoryFigure(earlyHunter, dt, moving, hunterClip);
 }
 const talkingNathan = npcDialogueOpen && storyState.early==='week';
 const talkingDella = npcDialogueOpen && storyState.early==='nathan';
 if (earlyNathan && earlyNathan.visible) {
  faceStoryToward(earlyNathan, dt, talkingNathan);
  tickStoryFigure(earlyNathan, dt, false, storyClipFor('nathan', { talking: talkingNathan, radio: storyState.early==='week' && !talkingNathan }));
 }
 if (earlyDella && earlyDella.visible) {
  faceStoryToward(earlyDella, dt, talkingDella);
  tickStoryFigure(earlyDella, dt, false, storyClipFor('della', { talking: talkingDella }));
 }
 // Town cast + Hallow defense + power, all in-world.
 const st2=storyState.early;
 const councilIds=['npc-may-doss','npc-curtis-hale','npc-leon-ward'];
 earlyNathan.visible=['week','nathan','della','defend','council','power-out','power'].includes(st2) && !npcGone('npc-nathan');
 earlyDella.visible=['nathan','della','defend','council','power-out','power'].includes(st2) && !npcGone('npc-della');
 // Slice 3: the council fights beside Eli in the street when alive; a dead
 // or hostile member is absent, but the street fight and town swing go on.
 earlyCouncil.forEach((f,i)=>f.visible=['defend','council','power-out','power'].includes(st2) && !npcGone(councilIds[i]));
 earlyCouncil.forEach((f,i)=>{
  if(f&&f.visible) faceStoryToward(f, dt, npcDialogueOpen && storyState.early==='council');
  tickStoryFigure(f, dt, false, storyClipFor('council', { index:i, talking: npcDialogueOpen && storyState.early==='council' }));
 });
 earlyGenerator.visible=['council','power-out','power'].includes(st2);
 earlyTownLights.visible=!!storyState.powerRestored; // saved street lights: on after repair, stay on
 if(st2==='defend'){
   townSwingT-=dt;
   for(const h of hallowFight){if(h.hp<=0)continue;
     const dx=player.x-h.x,dy=player.y-h.y,d=Math.hypot(dx,dy)||1;
     h.telegraphT=Math.max(0,(h.telegraphT||0)-dt);
     if(d>HALLOW_LUNGE_RANGE){h.x+=dx/d*2.8*dt;h.y+=dy/d*2.8*dt;h.walk+=dt*7;h.lunge=false;}
     else if(!h.lunge){h.lunge=true;h.telegraphT=HALLOW_TELEGRAPH;}
     if(h.lunge && h.telegraphT<=0 && d<1.7){
       const hit=hurtPlayer(8,h.x,h.y);
       if(hit.damage>0&&survival.hud) survival.hud.toast(hit.blocked?'Blocked the Hallow.':'Hallow hit you.',1.2);
       h.lunge=false; h.telegraphT=1.1;
     }
     h.hitT=Math.max(0,h.hitT-dt);h.fig.visible=true;
     const hallowStand=placeEarly(h.fig,h.x,h.y,player.x,player.y,Math.abs(Math.sin(h.walk))*.07);
     h.x=hallowStand.x; h.y=hallowStand.y;
     h.fig.rotation.z=h.hitT>0?Math.sin(h.hitT*20)*.22:0;
     h.fig.userData.walkPhase=h.walk;
     tickStoryFigure(h.fig, dt, d>1.4, storyClipFor('hallow', { moving:d>1.4, lunge:!!h.lunge, hit:h.hitT>0, dist:d }));
     if(h.fig.userData.storyFallback) upgradeStoryFigure(h.fig, MODEL_IDS.hollow, true);}
   // F3 (E7): townsfolk have health the Hallows can take; the HUD shows both.
   townHitT-=dt;
   if(townHitT<=0){townHitT=2.4;const live=townFolk.filter(f=>f.hp>0);const hh=hallowFight.find(e=>e.hp>0);
     if(live.length&&hh){const t=live.reduce((a,b)=>Math.hypot(a.x-hh.x,a.y-hh.y)<=Math.hypot(b.x-hh.x,b.y-hh.y)?a:b);
       t.hp--;t.hitT=.5;if(t.hp<=0&&t.fig)t.fig.visible=false;}}
   for(const t of townFolk){t.hitT=Math.max(0,(t.hitT||0)-dt);if(t.fig&&t.fig.visible)t.fig.rotation.z=t.hitT>0?Math.sin(t.hitT*20)*.2:0;}
   if(survival.hud&&survival.hud.setHollow){const txt=hollowHud({hallows:hallowFight.filter(e=>e.hp>0).length,folk:townFolk}).text;
     if(txt!==lastHollowText){lastHollowText=txt;survival.hud.setHollow({text:txt});}}
   // Townspeople fight beside Eli: periodic swing damages nearest Hallow.
   if(townSwingT<=0){townSwingT=2.4;const h=hallowFight.find(e=>e.hp>0&&Math.hypot(e.x-TOWN_SITE.x,e.y-TOWN_SITE.y)<16);
     if(h){h.hp--;h.hitT=.5;if(h.hp<=0)h.fig.visible=false;
       if(hallowFight.every(e=>e.hp<=0))applyEarlyEvent(advanceEarlyStory(storyState,{day:raidDayNow(),action:'defended'}));}}
   earlyCouncil.forEach((f,i)=>{f.rotation.z=Math.sin(performance.now()*.008+i*2)*.14;});
 }
 // Slice 3: Hallow watcher stands at a safe distance, watches, then leaves.
 // It never moves toward Eli and never damages him.
 if(earlyWatcher&&earlyWatcher.visible){
  watcherT-=dt;
  const wdx=watcherPos.x-player.x, wdy=watcherPos.y-player.y, wd=Math.hypot(wdx,wdy)||1;
  // F3 (E6): the watcher stays and watches, then leaves at dawn (day change)
  // or at full dusk. It never chases and never damages Eli.
  const watcherExits=watcherLeaves({sightedDay:watcherDay,day:raidDayNow()})||(watcherT<=0&&(dayProgressNow()>=0.86||storyState.early!=='week'&&storyState.early!=='nathan'&&storyState.early!=='della'));
  if(watcherExits){
   watcherLeaveT+=dt;
   const sp=2.4*dt;
   const nx=watcherPos.x+(wdx/wd)*sp, ny=watcherPos.y+(wdy/wd)*sp;
   const wst=placeEarly(earlyWatcher,nx,ny,nx+wdx,ny+wdy);
   watcherPos.x=wst.x; watcherPos.y=wst.y;
   tickStoryFigure(earlyWatcher, dt, true, storyClipFor('hallow', { moving:true, dist:wd }));
   if(watcherLeaveT>=3.2){earlyWatcher.visible=false; watcherLeaveT=0; watcherT=0; try{if(gameAudio&&gameAudio.stopWatcherHum)gameAudio.stopWatcherHum();}catch(e){}}
  }else{
   const wst=placeEarly(earlyWatcher,watcherPos.x,watcherPos.y,player.x,player.y);
   watcherPos.x=wst.x; watcherPos.y=wst.y;
   tickStoryFigure(earlyWatcher, dt, false, storyClipFor('hallow', { moving:false, dist:wd }));
  }
 }
 // F3 (E3): the Hallow at the clearing edge. It faces away from the clearing
 // and turns only when Eli is loud (fast on the board or a swing nearby).
 const edgeStage=storyState.early;
 if(edgeHallow){
  edgeHallow.visible=['help2','investigate','trap','hunter-coming'].includes(edgeStage);
  if(edgeHallow.visible){
   const ex=HELP_SITE.x+EDGE_HALLOW.dx, ey=HELP_SITE.y+EDGE_HALLOW.dy;
   const eDist=Math.hypot(player.x-ex,player.y-ey);
   const turns=edgeHallowTurns({dist:eDist,speed:Math.abs(player.v||0),swingAge:(performance.now()/1000)-swingNoiseAt});
   edgeHallowTurnT=turns?EDGE_HALLOW.standSecs:Math.max(0,edgeHallowTurnT-dt);
   const fx=edgeHallowTurnT>0?player.x:(ex+EDGE_HALLOW.dx), fy=edgeHallowTurnT>0?player.y:(ey+EDGE_HALLOW.dy);
   placeEarly(edgeHallow,ex,ey,fx,fy);
   tickStoryFigure(edgeHallow,dt,false,storyClipFor('hallow',{moving:false,dist:eDist}));
  }
 }
 if(earlySign)earlySign.visible=['help2','investigate','trap'].includes(edgeStage);
 if(earlyBaitNote)earlyBaitNote.visible=['investigate','trap','hunter-coming','caught'].includes(edgeStage);
 if(earlyHideSpot)earlyHideSpot.visible=['trap','hunter-coming'].includes(edgeStage);
 if(hunterCone)hunterCone.visible=['hunter-coming','caught'].includes(edgeStage)&&!!(earlyHunter&&earlyHunter.visible);
 const patrolOn=edgeStage==='caught';
 if(earlyPatrol)earlyPatrol.visible=patrolOn;
 if(earlyPatrol&&patrolOn){const ppose=patrolPose(patrolClock);tickStoryFigure(earlyPatrol,dt,true,storyClipFor('shepherd',{moving:true,talking:false,index:0}));}
 townFolk.forEach(t=>{if(t.fig)t.fig.visible=['della','defend'].includes(edgeStage)&&t.hp>0;});
 if(edgeStage!=='defend'&&survival&&survival.hud&&survival.hud.setHollow&&lastHollowText){lastHollowText='';survival.hud.setHollow(null);}
 // F3 (E8): point at the Build button once when 1205 is home, not barricaded,
 // and not yet lit.
 if(edgeStage==='home'&&Math.hypot(player.x-HOME_SITE.x,player.y-HOME_SITE.y)<30){
  // F6: two-step first build, one pulse per step (barricade, then light).
  const hs=buildHintStep(missionCtx().flags);
  if(hs&&!buildHintShown.includes(hs.id)){buildHintShown.push(hs.id);buildHintUntil=performance.now()+9000;
   const bb=document.getElementById('build-btn');if(bb)bb.classList.add('sh-hint-pulse');
   if(survival&&survival.hud&&survival.hud.toast)survival.hud.toast(hs.text,4.5);}
 }
 if(buildHintUntil&&performance.now()>buildHintUntil){buildHintUntil=0;const bb=document.getElementById('build-btn');if(bb)bb.classList.remove('sh-hint-pulse');}
 earlyProps.visible=['investigate','trap','hunter-coming','caught','hunter-dead','hunter-escaped'].includes(storyState.early);
 const target=earlyTarget(storyState, raidDayNow());
 earlyMarker.visible=!!target && !debugHideStoryMarker;
 if(target){placeEarly(earlyMarker,target.x,target.y);
  earlyMarker.rotation.y+=dt*1.4;
  const pulse=1+Math.sin(performance.now()*.004)*.08; earlyMarker.scale.set(pulse,1,pulse);}
 const r=advanceEarlyStory(storyState,{day:raidDayNow(),progress:dayProgressNow(),x:player.x,y:player.y,barricaded:homeBarricaded()});
 applyEarlyEvent(r);
 syncWeekHud();
 tickTownLife(dt);
 tickMidLateStory(dt);
 tickWantedHud();
}

function weatherKindNow() {
  const w = weatherState && weatherState.kind ? String(weatherState.kind) : 'clear';
  if (w === 'rain' || w === 'storm' || w === 'mist' || w === 'clear') return w;
  if ((weatherState && weatherState.rainRate) > 0.45) return 'storm';
  if ((weatherState && weatherState.rainRate) > 0.08) return 'rain';
  return 'clear';
}
function raidActiveNow() {
  try {
    return !!(survival && survival.nightRaid && survival.nightRaid.isActive && survival.nightRaid.isActive());
  } catch (e) { return false; }
}
function scheduleCtxNow() {
  return adapterScheduleCtx({
    progress: dayProgressNow(),
    weather: weatherKindNow(),
    raid: raidActiveNow(),
    day: raidDayNow(),
  }, adapterCrimeContext(reputationWanted.getState()));
}
function npcFigureFor(id) {
  if (id === 'npc-nathan') return earlyNathan;
  if (id === 'npc-della') return earlyDella;
  if (id === 'npc-may-doss') return earlyCouncil[0];
  if (id === 'npc-curtis-hale') return earlyCouncil[1];
  if (id === 'npc-leon-ward') return earlyCouncil[2];
  if (id === 'npc-red-hollis') return earlyRed;
  return null;
}
function storyBeatLocksNpc(id) {
  // Keep the vertical-slice cast on its story marks until the early loop is done.
  if (storyState.early !== 'early-done') return true;
  return false;
}
function tickTownLife(dt) {
  if (!state.survival || !survival) return;
  ensureEarlyWorld();
  const ctx = scheduleCtxNow();
  const rows = townSchedules.all(ctx);
  for (const id of SCHEDULE_NPCS) {
    const fig = npcFigureFor(id);
    const row = rows[id];
    if (!fig || !row) continue;
    if (storyBeatLocksNpc(id)) continue;
    if (!row.available || !row.site) { fig.visible = false; continue; }
    fig.visible = true;
    const stand = placeEarly(fig, row.site.x, row.site.y, player.x, player.y, 0, dt > 0 ? dt : 0.016);
    fig.userData.idleClip = row.clip;
    tickStoryFigure(fig, dt > 0 ? dt : 0.016, false, row.clip || fig.userData.idleClip || 'Idle');
    if (row.chatter && Math.hypot(player.x - stand.x, player.y - stand.y) < 7
        && performance.now() - lastScheduleToastAt > 9000) {
      lastScheduleToastAt = performance.now();
      if (survival.hud) survival.hud.toast(row.chatter, 2.4);
    }
  }
  const mid = midLateArcs.getState();
  if (earlyPike) {
    const showPike = (mid.late === 'pike' || mid.late === 'resolve') && !npcGone('npc-vernon-pike');
    earlyPike.visible = !!showPike;
    if (showPike) {
      placeEarly(earlyPike, PIKE_SITE.x, PIKE_SITE.y, player.x, player.y, 0, dt > 0 ? dt : 0.016);
      tickStoryFigure(earlyPike, dt, false, 'TalkGesture');
    }
  }
}
// Slice 4 world props: tracks, torn slate, note under the 1205 door, boot
// prints, coat tag, tool marks on one post, bull-horn drawing. No new art.
function ensureSamWorld(){
 if(samWorld.ready) return;
 samWorld.ready=true;
 samProps=new THREE.Group(); samProps.name='slice4-sam-props'; scene.add(samProps);
 const mkFlat=(color,w,d,opacity)=>{ const m=new THREE.Mesh(new THREE.PlaneGeometry(w,d),
  new THREE.MeshBasicMaterial({color,transparent:opacity<1,opacity,side:THREE.DoubleSide,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-2,polygonOffsetUnits:-2}));
  m.rotation.x=-Math.PI/2; return m; };
 const tracks=new THREE.Group(); tracks.name='sam-tracks';
 for(let i=1;i<SAM_TRACKS.length-1;i++){ const p=SAM_TRACKS[i], n=SAM_TRACKS[i+1]||p;
  const ang=Math.atan2(n.y-p.y,n.x-p.x), off=(i%2?0.28:-0.28);
  const gx=p.x-Math.sin(ang)*off, gy=p.y+Math.cos(ang)*off;
  const m=mkFlat(0x2a231c,0.5,0.26,0.9);
  m.position.set(gx,(groundHeight(gx,gy)||0)+0.07,-gy); m.rotation.z=-ang; tracks.add(m); }
 tracks.visible=false; samProps.add(tracks); samWorld.tracks=tracks;
 const slate=new THREE.Group(); slate.name='sam-ridge-slate';
 const sb=new THREE.Mesh(new THREE.BoxGeometry(0.7,0.06,0.5),new THREE.MeshBasicMaterial({color:0x2f3a40})); sb.position.y=0.05; slate.add(sb);
 const chalk=new THREE.Mesh(new THREE.BoxGeometry(0.4,0.02,0.06),new THREE.MeshBasicMaterial({color:0xd8d2bc})); chalk.position.set(0,0.09,0.05); slate.add(chalk);
 placeEarly(slate,GLIMPSE_SITE.x+1.6,GLIMPSE_SITE.y-1.2); slate.visible=false; samProps.add(slate); samWorld.slate=slate;
 const note=new THREE.Group(); note.name='sam-door-note';
 const paper=new THREE.Mesh(new THREE.BoxGeometry(0.42,0.02,0.3),new THREE.MeshBasicMaterial({color:0xf2ead8})); paper.position.y=0.05; note.add(paper);
 placeEarly(note,SAM_DOOR_SITE.x-0.8,SAM_DOOR_SITE.y-0.6); note.visible=false; samProps.add(note); samWorld.doorNote=note;
 const prints=new THREE.Group(); prints.name='sam-boot-prints';
 const pPts=[...SHEPHERD_APPROACH,SAM_GATE];
 for(let i=0;i<pPts.length-1;i++){ const a=pPts[i], b=pPts[i+1];
  for(let j=0;j<2;j++){ const t=(j+0.5)/2;
   const px=a.x+(b.x-a.x)*t+(j%2?0.22:-0.22), py=a.y+(b.y-a.y)*t;
   const m=mkFlat(0x241d16,0.32,0.5,0.92);
   m.position.set(px,(groundHeight(px,py)||0)+0.08,-py); m.rotation.z=-Math.atan2(b.y-a.y,b.x-a.x); prints.add(m); } }
 prints.visible=false; samProps.add(prints); samWorld.bootPrints=prints;
 const tag=new THREE.Group(); tag.name='sam-coat-tag';
 const tagM=new THREE.Mesh(new THREE.BoxGeometry(0.26,0.02,0.18),new THREE.MeshBasicMaterial({color:0xf5eede})); tagM.position.y=0.06; tag.add(tagM);
 const tagInk=new THREE.Mesh(new THREE.BoxGeometry(0.16,0.02,0.03),new THREE.MeshBasicMaterial({color:0x2a2018})); tagInk.position.set(0,0.075,0); tag.add(tagInk);
 placeEarly(tag,SAM_YARD_SITE.x+0.9,SAM_YARD_SITE.y-0.5); tag.visible=false; samProps.add(tag); samWorld.coatTag=tag;
 const post=new THREE.Group(); post.name='sam-post-marks';
 const postM=new THREE.Mesh(new THREE.BoxGeometry(0.16,1.35,0.16),new THREE.MeshBasicMaterial({color:0x6b4a2c})); postM.position.y=0.68; post.add(postM);
 for(let k=0;k<2;k++){ const cut=new THREE.Mesh(new THREE.BoxGeometry(0.17,0.05,0.05),new THREE.MeshBasicMaterial({color:0xd8c58a})); cut.position.set(0,0.62+k*0.28,0.07); post.add(cut); }
 placeEarly(post,SAM_YARD_SITE.x+0.2,SAM_YARD_SITE.y-1.6); post.visible=false; samProps.add(post); samWorld.postMarks=post;
 const horn=new THREE.Group(); horn.name='sam-horn-drawing';
 const hornP=new THREE.Mesh(new THREE.BoxGeometry(0.36,0.02,0.46),new THREE.MeshBasicMaterial({color:0xefe4cc})); hornP.position.y=0.055; horn.add(hornP);
 for(const s of [-1,1]){ const h=new THREE.Mesh(new THREE.BoxGeometry(0.05,0.02,0.24),new THREE.MeshBasicMaterial({color:0x2a1c14})); h.position.set(s*0.08,0.075,-0.04); h.rotation.y=s*0.5; horn.add(h); }
 placeEarly(horn,SAM_YARD_SITE.x-0.8,SAM_YARD_SITE.y-0.9); horn.visible=false; samProps.add(horn); samWorld.horn=horn;
}
// M2: place real base pieces from the existing base set on the 1205 lot.
// Picking fences = fence pieces in the ditch; picking torches = campfire
// pieces (the base set has no torch type). Failures are reported, not faked.
function placeSamDefense(pieceType, slots){
 const res={ placed:[], failed:[], reason:null };
 if(!base||!baseReady||!base.tryPlace){ res.reason='base data not ready'; return res; }
 let siteId=null;
 try{ siteId=base.getSite && base.getSite() ? base.getSite().id : null; }catch(e){}
 if(siteId!==HOME_1205_SITE_ID){ try{ base.claimSite({ siteId: HOME_1205_SITE_ID }); }catch(e){} if(baseBuildUi&&baseBuildUi.restore){try{baseBuildUi.restore();}catch(e){}} try{ siteId=base.getSite&&base.getSite()?base.getSite().id:null; }catch(e){} }
 if(siteId!==HOME_1205_SITE_ID){ res.reason='1205 lot is not the active base site'; return res; }
 const wasActive=base.isActive&&base.isActive();
 if(!wasActive) base.enter();
 for(const slot of slots){
  let r=base.tryPlace(pieceType,slot.cell,slot.rot||0);
  if(!r||!r.ok){
   const tries=[[slot.cell[0]+1,slot.cell[1]],[slot.cell[0]-1,slot.cell[1]],[slot.cell[0],slot.cell[1]-1],[slot.cell[0],slot.cell[1]+1]];
   for(const c of tries){ if(c[0]<0||c[0]>7||c[1]<0||c[1]>7) continue; const q=base.tryPlace(pieceType,c,slot.rot||0); if(q&&q.ok){ r=q; break; } }
  }
  if(r&&r.ok) res.placed.push({ type:pieceType, cell:r.cell||slot.cell, rot:slot.rot||0 });
  else res.failed.push({ type:pieceType, cell:slot.cell, reason:(r&&r.reason)||'unknown' });
 }
 if(!wasActive) base.exit();
 if(baseBuildUi&&baseBuildUi.refresh){ try{ baseBuildUi.refresh(); }catch(e){} }
 return res;
}
// One dialogue card for the current Sam beat; each choice maps to a real action.
function openMidChoiceCard(){
 if(npcDialogueOpen) return false;
 const card=midChoiceCard(midLateArcs.getState());
 const box=document.getElementById('npc-dialogue');
 if(!card||!box) return false;
 if(buildMode) exitBuildMode();
 if(survival&&survival.hud&&survival.hud.closeRadioCall) survival.hud.closeRadioCall();
 setNpcDialogueOpen(true); box.className='open'; box.textContent='';
 box.setAttribute('role','dialog'); box.setAttribute('aria-modal','true');
 const h=document.createElement('h2'); h.textContent=card.name; box.appendChild(h);
 const p=document.createElement('p'); p.textContent=card.prompt; box.appendChild(p);
 card.choices.forEach((c,i)=>{
  const b=document.createElement('button'); b.textContent=(i+1)+'. '+c.label; b.dataset.midChoice=c.id;
  bindDialogueTap(b,()=>{
   let ctxMid=midLateWorldCtx();
   if(c.id==='fences'||c.id==='torches'){
    const pieceType=c.id==='fences'?SAM_DEFENSE_PLAN.fencePiece:SAM_DEFENSE_PLAN.torchPiece;
    const slots=c.id==='fences'?SAM_DEFENSE_PLAN.fences:SAM_DEFENSE_PLAN.torches;
    const dres=placeSamDefense(pieceType,slots);
    samWorld.lastDefense={ choice:c.id, pieceType, placed:dres.placed.length, failed:dres.failed.length, reason:dres.reason, failedCells:dres.failed };
    // F9 M2: the yard counter counts the pieces that really landed in the ditch.
    ctxMid={ ...ctxMid, placed: dres.placed.length };
    const noun=c.id==='fences'?'fence':'torch';
    if(dres.placed.length){ const msg='Placed '+dres.placed.length+' '+noun+' piece'+(dres.placed.length>1?'s':'')+' at 1205.'; raidSay(msg,4); if(survival&&survival.hud) survival.hud.toast(msg,3.2); }
    if(dres.failed.length||dres.reason){ const msg='Could not place '+dres.failed.length+' '+noun+' piece'+(dres.failed.length===1?'':'s')+(dres.reason?': '+dres.reason:' here'); raidSay(msg,4); if(survival&&survival.hud) survival.hud.toast(msg,3.6); }
   }
   const r=midLateChoose(c.id,ctxMid);
   if(!r.event){
    const msg=r.message||r.line||'Not now.';
    if(survival&&survival.hud) survival.hud.toast(msg,3.2); else raidSay(msg,3.2);
    syncUseButton();
    return; // keep the card open so Eli can pick another way
   }
   recordLedgerChoice(MID_CHOICE_LEDGER_ID[c.id] || c.id);
   closeNpcDialogue();
   applyMidLateEvent(r);
   applyConsequencesToWorld();
   syncUseButton();
  });
  box.appendChild(b);
 });
 const close=document.createElement('button'); close.textContent='Walk away';
 bindDialogueTap(close,()=>{ closeNpcDialogue(); });
 box.appendChild(close);
 syncUseButton();
 return true;
}
// Slice 4: keep Sam and the Shepherd search staged in the world every frame.
function tickSamWorld(dt){
 if(!state.survival||storyState.early!=='early-done') return;
 ensureSamWorld();
 const st=midLateArcs.getState();
 const mid=st.mid;
 const outcome=samOutcome(st);
 const killed=outcome==='dead';
 if(samWorld.tracks) samWorld.tracks.visible=(mid==='sneak');
 if(samWorld.slate) samWorld.slate.visible=(mid==='glimpse'||mid==='sneak');
 if(samWorld.doorNote) samWorld.doorNote.visible=(mid==='hide');
 if(samWorld.bootPrints) samWorld.bootPrints.visible=killed&&['search','kinship','brothers','secret','mid-done'].includes(mid);
 if(samWorld.coatTag) samWorld.coatTag.visible=['kinship','brothers','secret','mid-done'].includes(mid);
 if(samWorld.postMarks) samWorld.postMarks.visible=['brothers','secret','mid-done'].includes(mid);
 if(samWorld.horn) samWorld.horn.visible=['secret','mid-done'].includes(mid);
 if(earlySam){
  // F9: Sam is anchored per beat (ridge, door, barn, fence line, yard). He
  // never follows the player and no input is wired to him: every position is
  // a fixed anchor or a fixed loop, and he faces a fixed point.
  const pres=samPresence(st);
  earlySam.visible=!!pres.visible;
  samWorld.where=pres.visible?pres.where:null;
  if(pres.visible){
   if(pres.where==='ridge'){
    samWorld.ridgeT+=dt;
    const a={x:GLIMPSE_SITE.x-7,y:GLIMPSE_SITE.y+3}, b={x:GLIMPSE_SITE.x+3,y:GLIMPSE_SITE.y-4};
    const ph=(Math.sin(samWorld.ridgeT*0.22)+1)/2;
    const sx=a.x+(b.x-a.x)*ph, sy=a.y+(b.y-a.y)*ph;
    const dir=Math.cos(samWorld.ridgeT*0.22)>=0?1:-1;
    placeEarly(earlySam,sx,sy,sx+(b.x-a.x)*0.05*dir,sy+(b.y-a.y)*0.05*dir,Math.abs(Math.sin(samWorld.ridgeT*6))*.05);
    tickStoryFigure(earlySam,dt,true,storyClipFor('sam',{moving:true,stage:mid}));
   } else if(pres.where==='door'){
    placeEarly(earlySam,SAM_DOOR_SITE.x,SAM_DOOR_SITE.y,SAM_GATE.x,SAM_GATE.y,0,dt);
    tickStoryFigure(earlySam,dt,false,storyClipFor('sam',{stage:mid, talking: npcDialogueOpen}));
   } else if(pres.where==='barn'){
    placeEarly(earlySam,SAM_BARN_SITE.x,SAM_BARN_SITE.y,SAM_GATE.x,SAM_GATE.y,0,dt);
    tickStoryFigure(earlySam,dt,false,storyClipFor('sam',{stage:mid, talking: npcDialogueOpen}));
   } else if(pres.where==='fence'){
    samWorld.yardT+=dt;
    const loop=[{x:SAM_YARD_SITE.x,y:SAM_YARD_SITE.y},{x:SAM_YARD_SITE.x+1.8,y:SAM_YARD_SITE.y-1.2},{x:SAM_YARD_SITE.x+0.4,y:SAM_YARD_SITE.y-2.2},{x:SAM_YARD_SITE.x-1.2,y:SAM_YARD_SITE.y-1.0}];
    const seg=Math.floor(samWorld.yardT*0.35)%loop.length, nxt=(seg+1)%loop.length;
    const t=(samWorld.yardT*0.35)%1;
    const sx=loop[seg].x+(loop[nxt].x-loop[seg].x)*t, sy=loop[seg].y+(loop[nxt].y-loop[seg].y)*t;
    placeEarly(earlySam,sx,sy,loop[nxt].x,loop[nxt].y,Math.abs(Math.sin(samWorld.yardT*5))*.04);
    tickStoryFigure(earlySam,dt,true,storyClipFor('sam',{moving:true,stage:mid}));
   } else {
    placeEarly(earlySam,SAM_YARD_SITE.x,SAM_YARD_SITE.y,SAM_GATE.x,SAM_GATE.y,0,dt);
    tickStoryFigure(earlySam,dt,false,storyClipFor('sam',{stage:mid, talking: npcDialogueOpen}));
   }
  }
 }
 // Shepherd search: three Shepherd rigs walk from the road to the 1205 gate.
 const search=shepherdSearch(st);
 for(let i=0;i<earlyShepherds.length;i++){
  const f=earlyShepherds[i]; if(!f) continue;
  f.visible=!!search.active;
  if(!search.active) continue;
  const slot=search.slots[i%search.slots.length], from=search.approach[i%search.approach.length];
  const t=samWorld.searchT>0?Math.max(0,Math.min(1,1-samWorld.searchT/3)):1;
  const px=from.x+(slot.x-from.x)*t, py=from.y+(slot.y-from.y)*t;
  const moving=t<1;
  placeEarly(f,px,py,player.x,player.y,moving?Math.abs(Math.sin(performance.now()*.006+i*2))*.05:0, moving?0:dt);
  tickStoryFigure(f,dt,moving,storyClipFor('shepherd',{moving,talking:npcDialogueOpen&&mid==='search',index:i}));
 }
 if(samWorld.searchT>0) samWorld.searchT=Math.max(0,samWorld.searchT-dt);
}
// Slice 5 world props: toll seals at each Highway 72 approach, the Redrock
// roadblock (with a real gap for the skate), the council notice, bounty
// posters with the bull-horn mark, new toll signs and the Cypress Vault ledger.
// Simple flat and box meshes in the existing style; no new art pipeline.
function ensureLateWorld(){
 if(lateWorld.ready) return;
 lateWorld.ready=true;
 lateProps=new THREE.Group(); lateProps.name='slice5-late-props'; scene.add(lateProps);
 const mkFlat=(color,w,d,opacity)=>{ const m=new THREE.Mesh(new THREE.PlaneGeometry(w,d),
  new THREE.MeshBasicMaterial({color,transparent:opacity<1,opacity,side:THREE.DoubleSide,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-2,polygonOffsetUnits:-2}));
  m.rotation.x=-Math.PI/2; return m; };
 const mkPaper=(color,w,h)=>{ const m=new THREE.Mesh(new THREE.BoxGeometry(w,h,0.06),new THREE.MeshBasicMaterial({color})); return m; };
 const mkHorn=(color,scale=1)=>{ const g=new THREE.Group();
  for(const s of [-1,1]){ const h=new THREE.Mesh(new THREE.BoxGeometry(0.12*scale,0.12*scale,0.56*scale),new THREE.MeshBasicMaterial({color}));
   h.position.set(s*0.16*scale,0,0); h.rotation.y=s*0.55; g.add(h); }
  return g; };
 // L1: the same toll seal painted at each Highway 72 approach.
 for(const rec of TOLL_SEALS){
  const g=new THREE.Group(); g.name='toll-'+rec.id;
  const disc=mkFlat(0x7a1f1a,3.4,3.4,0.94); disc.position.y=0.06; g.add(disc);
  const ring=new THREE.Mesh(new THREE.RingGeometry(1.15,1.5,20),new THREE.MeshBasicMaterial({color:0xe8d9a8,side:THREE.DoubleSide,transparent:true,opacity:0.95,depthWrite:false}));
  ring.rotation.x=-Math.PI/2; ring.position.y=0.075; g.add(ring);
  const horn=mkHorn(0xe8d9a8,1.7); horn.rotation.x=Math.PI/2; horn.position.y=0.09; g.add(horn);
  placeEarly(g,rec.site.x,rec.site.y); g.visible=false; lateProps.add(g); lateWorld.seals.push(g);
 }
 // L2: checkpoints at Redrock. Two low barriers leave a 4 m gap at the centre
 // so the roadblock is readable and passable on the skate.
 const rb=new THREE.Group(); rb.name='toll-roadblock';
 for(const s of [-1,1]){
  const post=new THREE.Mesh(new THREE.BoxGeometry(0.24,1.05,0.24),new THREE.MeshBasicMaterial({color:0xb5502a})); post.position.set(s*4.4,0.525,0); rb.add(post);
  const board=mkPaper(0xf2ead8,2.6,0.34); board.position.set(s*3.3,0.9,0); rb.add(board);
  const seal=mkPaper(0x7a1f1a,0.46,0.2); seal.position.set(s*3.3,0.9,0.05); rb.add(seal);
 }
 placeEarly(rb,TOLL_CHECKPOINT.x,TOLL_CHECKPOINT.y); rb.visible=false; lateProps.add(rb); lateWorld.roadblock=rb;
 for(const o of rb.children){ if(o.isMesh && o.material && o.material.color && o.material.color.getHex()===0xb5502a) lateWorld.roadblockPosts.push(o); }
 // L2: council notice on the Town Hall board. It stays if the council is gone.
 const notice=new THREE.Group(); notice.name='council-notice';
 const nBoard=mkPaper(0xf4ead3,1.1,0.8); nBoard.position.y=1.35; notice.add(nBoard);
 const nPost=new THREE.Mesh(new THREE.BoxGeometry(0.1,1.2,0.1),new THREE.MeshBasicMaterial({color:0x6b4a2c})); nPost.position.y=0.6; notice.add(nPost);
 const nLine=mkPaper(0x2e2419,0.72,0.06); nLine.position.set(0,1.42,0.06); notice.add(nLine);
 placeEarly(notice,BOUNTY_MARKER.x,BOUNTY_MARKER.y); notice.visible=false; lateProps.add(notice); lateWorld.notice=notice; lateWorld.noticeBoard=nBoard;
 // L4: bounty posters with the bull-horn mark at the board and checkpoints.
 for(const [name,x,y] of [['board',BOUNTY_MARKER.x-1.2,BOUNTY_MARKER.y+0.4],['checkpoint',TOLL_CHECKPOINT.x+3.2,TOLL_CHECKPOINT.y-2.2]]){
  const p=new THREE.Group(); p.name='bounty-poster-'+name;
  const sheet=mkPaper(0xefe4cc,0.8,1.0); sheet.position.y=1.25; p.add(sheet);
  const post=new THREE.Mesh(new THREE.BoxGeometry(0.09,1.4,0.09),new THREE.MeshBasicMaterial({color:0x6b4a2c})); post.position.y=0.7; p.add(post);
  const horn=mkHorn(0x2a1c14,0.9); horn.position.set(0,1.35,0.06); p.add(horn);
  horn.traverse((o)=>{ if(o.isMesh && o.material && o.material.color && o.material.color.getHex()===0x2a1c14) lateWorld.posterHorns.push(o); });
  const ex=new THREE.Mesh(new THREE.BoxGeometry(0.86,0.18,0.05),new THREE.MeshBasicMaterial({color:0x7A8B6B})); ex.position.set(0,1.42,0.09); ex.visible=false; p.add(ex); lateWorld.exposed.push(ex);
  placeEarly(p,x,y); p.visible=false; lateProps.add(p); lateWorld.posters.push(p);
 }
 // L3: new toll signs on every road name the occupation and the claim.
 for(const [name,site] of [['west',HIGHWAY_72_WEST],['east',HIGHWAY_72_EAST],['strip',PIKE_SITE],['redrock',TOLL_CHECKPOINT]]){
  const sg=new THREE.Group(); sg.name='toll-sign-'+name;
  const p=new THREE.Mesh(new THREE.BoxGeometry(0.1,1.8,0.1),new THREE.MeshBasicMaterial({color:0x6b4a2c})); p.position.y=0.9; sg.add(p);
  const board=mkPaper(0xe8d9a8,1.5,0.62); board.position.y=1.65; sg.add(board);
  const band=mkPaper(0x7a1f1a,1.5,0.14); band.position.set(0,1.48,0.05); sg.add(band);
  placeEarly(sg,site.x+2.6,site.y+2.2); sg.visible=false; lateProps.add(sg); lateWorld.signs.push(sg);
 }
 // L5: the Tollmen ledger on a stand at Cypress Vault, on the clear pad.
 const ledger=new THREE.Group(); ledger.name='toll-ledger';
 const stand=new THREE.Mesh(new THREE.BoxGeometry(0.7,0.9,0.5),new THREE.MeshBasicMaterial({color:0x6b4a2c})); stand.position.y=0.45; ledger.add(stand);
 const book=mkPaper(0xefe4cc,0.56,0.42); book.rotation.x=-0.5; book.position.y=1.06; ledger.add(book);
 const ink=mkPaper(0x2a1c14,0.3,0.05); ink.rotation.x=-0.5; ink.position.set(0,1.08,0.1); ledger.add(ink);
 placeEarly(ledger,LEDGER_MARKER.x,LEDGER_MARKER.y); ledger.visible=false; lateProps.add(ledger); lateWorld.ledger=ledger;
 // F10: Pike crew presence at the roadside stop — three simple figures.
 for(const [ox,oy] of [[2.4,1.4],[-1.8,2.2],[0.9,-2.0]]){
  const f=new THREE.Group(); f.name='pike-crew';
  const body=new THREE.Mesh(new THREE.BoxGeometry(0.42,1.1,0.3),new THREE.MeshBasicMaterial({color:0x7a1f1a})); body.position.y=0.55; f.add(body);
  const head=new THREE.Mesh(new THREE.BoxGeometry(0.26,0.26,0.26),new THREE.MeshBasicMaterial({color:0xe8d9a8})); head.position.y=1.24; f.add(head);
  placeEarly(f,PIKE_SITE.x+ox,PIKE_SITE.y+oy); f.visible=false; lateProps.add(f); lateWorld.crew.push(f);
 }
}
function tickLateWorld(dt){
 if(!state.survival||storyState.early!=='early-done') return;
 ensureLateWorld();
 const st=midLateArcs.getState();
 const late=st.late;
 const arrived=st.mid==='mid-done'||late!=='none';
 for(const s of lateWorld.seals) s.visible=arrived;
 for(const s of lateWorld.signs) s.visible=arrived;
 if(lateWorld.roadblock) lateWorld.roadblock.visible=['checkpoints','council','pike','bounty','resolve','late-done'].includes(late);
 if(lateWorld.notice) lateWorld.notice.visible=['council','pike','bounty','resolve','late-done'].includes(late);
 const cq=consequencesNow();
 for(const p of lateWorld.posters) p.visible=['bounty','resolve','late-done'].includes(late)||!!cq.pikePosters.posters;
 if(lateWorld.ledger) lateWorld.ledger.visible=['resolve','late-done'].includes(late);
 // F10: choices come back. The roadblock colour, the Pike crew, the EXPOSED
 // strip and the council board colour are all read from the choice ledger.
 for(const o of lateWorld.roadblockPosts) o.material.color.set(cq.checkpoint.colour);
 lateWorld.crew.forEach((f,i)=>{ f.visible=arrived&&!!cq.pikeCrew.visible&&i<cq.pikeCrew.count; });
 const exposed=cq.pikePosters.mode==='exposed';
 for(const x of lateWorld.exposed) x.visible=exposed;
 for(const o of lateWorld.posterHorns) o.material.color.set(exposed?0x7A8B6B:0x2a1c14);
 if(lateWorld.noticeBoard) lateWorld.noticeBoard.material.color.set(cq.councilTone.colour);
}
// Slice 4 fix: a real in-play trigger that can kill Sam. During hide/defend a
// night-raid or swarm actor that reaches Sam at the 1205 door or yard kills
// him, and every later beat still works through the dead-Sam path.
function trySamAttackedByRaid(){
 const st=midLateArcs.getState();
 if(st.mid!=='hide'&&st.mid!=='defend') return false;
 if(st.samAlive===false) return false;
 if(!earlySam||!earlySam.visible) return false;
 const sp=st.mid==='hide'?SAM_DOOR_SITE:SAM_YARD_SITE;
 let hit=false;
 const check=(list)=>{ if(!Array.isArray(list)) return; for(const a of list){ if(a&&Number.isFinite(a.x)&&Number.isFinite(a.y)&&Math.hypot(a.x-sp.x,a.y-sp.y)<=2.4){ hit=true; return; } } };
 try{ if(survival&&survival.swarm) check(survival.swarm.listActors?survival.swarm.listActors():[]); }catch(e){}
 try{ if(survival&&survival.nightRaid) check(survival.nightRaid.listActors?survival.nightRaid.listActors():[]); }catch(e){}
 return hit;
}
// Marker target for the mid and late arcs: never inside a building footprint.
function midLateWorldTarget(st){
 const t=midLateTarget(st);
 if(!t) return null;
 const s=st||{};
 if(s.mid&&s.mid!=='none'&&s.mid!=='glimpse'&&s.mid!=='mid-done') return SAM_GATE;
 if(s.late==='council'||s.late==='bounty') return BOUNTY_MARKER;
 if(s.late==='resolve'&&!s.ledgerFound) return LEDGER_MARKER;
 return t;
}
function midLateWorldCtx(extra = {}) {
  const crime = adapterCrimeContext(reputationWanted.getState());
  return {
    ...adapterMidLateFromStory(storyState, {
      day: raidDayNow(), x: player.x, y: player.y,
      chits: inventory.chits || 0,
      deadContacts: crime.deadContacts,
      hostileContacts: crime.hostileContacts,
    }),
    wanted: Math.max(Number(storyState.wanted) || 0, Number(crime.wanted) || 0),
    deadContacts: crime.deadContacts,
    hostileContacts: crime.hostileContacts,
    letterTaken: !!storyState.letterHanded,
    ledgerBeat: true,
    runGate: true,
    onSkate: player.type === 'skate' && !starterDriving,
    speed: Math.abs(player.v || 0),
    ...extra,
  };
}
function applyMidLateEvent(r) {
  if (!r || !r.event) return false;
  persistStory();
  // F11 fix: the late-done line lives on the ending card. Do not float a
  // banner or toast over the card that opens in this same event.
  if (r.line && r.event !== 'late-done') {
    raidSay(r.line, 6);
    if (survival && survival.hud) survival.hud.toast(r.line, 6);
  }
  // Slice 4: Shepherd search is a readable world event at the 1205 gate.
  // Small game-feel punch: one short flash and a light camera kick, then rest.
  if (r.event === 'search') {
    samWorld.searchT = 16;
    if (typeof actionFlash === 'function') actionFlash('rgba(214,182,120,.32)', 280);
    try { if (typeof gameJuice !== 'undefined' && gameJuice && gameJuice.kick) gameJuice.kick('melee', 0.2, 1, 0.5); } catch (e) {}
    try { sound('hit'); } catch (e) {}
    if (survival && survival.hud && survival.hud.radioCall) {
      survival.hud.radioCall({
        title: SHEPHERD_SEARCH_CARD.title, line: SHEPHERD_SEARCH_CARD.line,
        body: SHEPHERD_SEARCH_CARD.body, objective: SHEPHERD_SEARCH_CARD.objective,
        seconds: 14, dismissLabel: 'Got it',
      });
    }
  }
  // Slice 5: L1 toll seal, L2 council notice, L4 bounty poster and L6 finish
  // show one non-modal radio call card. No ending screen locks the save.
  if (r.event === 'seals' && survival && survival.hud && survival.hud.radioCall) {
    survival.hud.radioCall({ title: TOLL_SEAL_CARD.title, line: TOLL_SEAL_CARD.line, body: TOLL_SEAL_CARD.body, objective: TOLL_SEAL_CARD.objective, seconds: 12, dismissLabel: 'Got it' });
  }
  if (r.event === 'council' && survival && survival.hud && survival.hud.radioCall) {
    survival.hud.radioCall({ title: COUNCIL_NOTICE_CARD.title, line: COUNCIL_NOTICE_CARD.line, body: COUNCIL_NOTICE_CARD.body + ' ' + consequencesNow().councilTone.line, objective: COUNCIL_NOTICE_CARD.objective, seconds: 12, dismissLabel: 'Got it' });
  }
  if (r.event === 'bounty' && survival && survival.hud && survival.hud.radioCall) {
    survival.hud.radioCall({ title: BOUNTY_CARD.title, line: BOUNTY_CARD.line, body: BOUNTY_CARD.body, objective: BOUNTY_CARD.objective, seconds: 12, dismissLabel: 'Got it' });
  }
  // F11: the ending card, built from what the player actually chose.
  if (r.event === 'late-done') showEndingCard();
  // F8: the ledger read opens the Ruth reveal; telling Nathan is a scene of its own.
  if (r.event === 'ledger' && survival && survival.hud && survival.hud.radioCall) {
    try { f14Fire('ledger-page'); } catch (e) {}
    const st = midLateArcs.getState();
    survival.hud.radioCall({ title: LEDGER_CARD.title, line: LEDGER_CARD.line, body: LEDGER_CARD.prompt + (st.ledgerFound ? ' ' + RUTH_DEATH.name + ' is in the ledger.' : ''), objective: 'Read the Tollmen ledger at Cypress Vault', seconds: 12, dismissLabel: 'Close the ledger', onDismiss: () => { openLateCardAfterReveal(); } });
  }
  if (r.event === 'ledger-choice' && survival && survival.hud) {
    const st = midLateArcs.getState();
    if (st.toldNathanRuth && survival.hud.radioCall) {
      survival.hud.radioCall({ title: 'NATHAN · RUTH', line: LEDGER_CARD.line, body: r.line || 'Eli tells Nathan about Ruth.', objective: 'The ledger stays open — finish the Tollmen beat', seconds: 10, dismissLabel: 'Go on', onDismiss: () => { openLateCardAfterReveal(); } });
    } else {
      survival.hud.toast(r.line || 'Eli says nothing about Ruth.', 4.5);
    }
    raidSay(r.line || '', 4);
  }
  samWorld.lastStage = r.event;
  syncUseButton();
  return true;
}
function tickMidLateStory(dt) {
  if (!state.survival || storyState.early !== 'early-done') return;
  const day = raidDayNow();
  if (!lastMidLateDay) lastMidLateDay = day;
  else if (day !== lastMidLateDay) {
    lastMidLateDay = day;
    reputationWanted.tick({ day, layLow: !!(input.crouch) });
    persistStory();
    // F9 M2: a new night at 1205 is one more probe by Sam while the yard holds.
    if (midLateArcs.getState().mid === 'defend' && !npcDialogueOpen && !buildMode && !storyCardOpen()) {
      const rp = midLateAdvance({ ...midLateWorldCtx(), action: 'night-probe' });
      applyMidLateEvent(rp);
    }
  }
  // L2: riding through the Redrock gap on the skate at speed is the real
  // roadblock run (not a dice roll). Story cards never fire while a card or
  // the build panel is open.
  const before = midLateArcs.getState();
  let tickAction = null;
  if (!npcDialogueOpen && !buildMode && !storyCardOpen()) {
    if (before.late === 'checkpoints' && before.tollPath === 'unset'
        && Math.hypot(player.x - TOLL_CHECKPOINT.x, player.y - TOLL_CHECKPOINT.y) <= 18
        && player.type === 'skate' && !starterDriving && Math.abs(player.v || 0) >= RUN_SPEED_MIN) {
      tickAction = 'run-roadblock';
    } else if (trySamAttackedByRaid()) {
      tickAction = 'sam-dies';
    }
  }
  const r = midLateAdvance(midLateWorldCtx(tickAction ? { action: tickAction } : {}));
  if (tickAction === 'run-roadblock' && r.event) {
    reputationWanted.crime({ kind: 'toll-run', witnessed: true }, { day: raidDayNow(), witnessed: true });
    persistStory();
    tickWantedHud();
  }
  if (tickAction === 'sam-dies' && r.event) {
    if (survival && survival.hud) survival.hud.toast('Sam is gone.', 4);
    raidSay('Sam is gone.', 4);
  }
  applyMidLateEvent(r);
  const target = midLateWorldTarget(midLateArcs.getState());
  if (earlyMarker && target) {
    earlyMarker.visible = !debugHideStoryMarker;
    placeEarly(earlyMarker, target.x, target.y);
  }
  tickSamWorld(dt || 0.016);
  tickLateWorld(dt || 0.016);
}
function midLateUseAction() {
  if (storyState.early !== 'early-done' || midLateArcs.complete()) return null;
  const st = midLateArcs.getState();
  const target = midLateWorldTarget(st);
  if (!target) return null;
  const nearT = Math.hypot(player.x - target.x, player.y - target.y) <= 16;
  const nearHome = Math.hypot(player.x - HOME_SITE.x, player.y - HOME_SITE.y) <= 16;
  const midStage = !!(st.mid && st.mid !== 'none' && st.mid !== 'mid-done' && st.late === 'none');
  if (midStage) {
    if (!nearT && !(st.mid === 'sneak' && nearHome)) return null;
    if (st.mid === 'none' || st.mid === 'glimpse') {
      const lead = failForwardLead(st, midLateWorldCtx());
      return { kind: 'story-midlate', label: lead && lead.text ? lead.text.slice(0, 42) : 'Follow the lead' };
    }
    if (st.mid === 'sneak') return { kind: 'story-midlate', label: 'Follow the tracks to 1205' };
    const card = midChoiceCard(st);
    if (card) {
      const labels = { hide: 'Sam at the 1205 door — decide', 'hide-dead': 'Boot prints at 1205 — read', defend: 'Sam — place fences or torches',
        search: 'Shepherds at the gate — settle Sam', brothers: 'Work the yard — three small jobs', secret: 'The brand — Sam keeps the secret', kinship: 'Kinship — ask Sam or read the coat tag' };
      return { kind: 'story-midlate', label: labels[card.id] || 'Talk to Sam' };
    }
    const lead = failForwardLead(st, midLateWorldCtx());
    return { kind: 'story-midlate', label: lead && lead.text ? lead.text.slice(0, 42) : 'Follow the lead' };
  }
  if (!nearT) return null;
  if (st.late === 'seals' || st.late === 'none') return { kind: 'story-midlate', label: 'Read the toll seal on Highway 72' };
  // F6: the toll choice shows its price (TOLL_COST chits) at the checkpoint.
  if (st.late === 'checkpoints') return { kind: 'story-midlate', label: tollChoiceLabel(inventory.chits || 0) };
  if (st.late === 'council') return { kind: 'story-midlate', label: 'Read the council notice on the board' };
  if (st.late === 'pike') return { kind: 'story-midlate', label: npcGone('npc-vernon-pike') ? 'Read the new toll signs' : 'Talk to Vernon Pike at the roadside' };
  if (st.late === 'bounty') return { kind: 'story-midlate', label: 'Read the Waterloo bounty poster' };
  if (st.late === 'resolve') {
    if (!st.ledgerFound) return { kind: 'story-midlate', label: 'Read the Tollmen ledger at Cypress Vault' };
    if (st.nathanChoice === 'unset') return { kind: 'story-midlate', label: 'Ledger — tell Nathan or say nothing' };
    return { kind: 'story-midlate', label: 'Finish the Tollmen beat — resolve' };
  }
  const lead = failForwardLead(st, midLateWorldCtx());
  return { kind: 'story-midlate', label: lead && lead.text ? lead.text.slice(0, 42) : 'Follow the lead' };
}
// Slice 5: one short choice card per late beat, reusing the #npc-dialogue
// card (18 px text, 48-50 px tap targets, fits 390 px). No cutscene.
// F8: mid/late mission completion on the F2 framework (ask, signal,
// fail-forward, reward, next). The plate is still missionHudNow().
function completeArcMission(arc, prevStage, curStage, r) {
 if (!prevStage || prevStage === curStage) return null;
 let mission = null;
 try { mission = missionForStage(missionSet, arc, prevStage); } catch (e) { mission = null; }
 if (!mission) return null;
 if (Array.isArray(mission.stages) && mission.stages.includes(curStage)) return null;
 let ledger = null;
 try {
  const goneEntry = (mission.failForward || []).find((f) => f.ledger && f.contact && npcGone(f.contact));
  if (goneEntry) ledger = goneEntry.ledger;
 } catch (e) {}
 if (!ledger && r && r.line) ledger = r.line;
 const res = missionComplete(mission, null, ledger);
 // L6 covers the finished stage itself: complete it once when the story ends.
 if (arc === 'late' && curStage === 'late-done') {
  try { const l6 = missionForStage(missionSet, 'late', 'late-done'); if (l6) missionComplete(l6, null, ledger); } catch (e) {}
 }
 return res;
}
function missionOnLateTransition(prev, r) {
 if (!missionSet.length || !r || !r.state || !prev) return;
 const next = r.state;
 if (prev.mid !== next.mid) completeArcMission('mid', prev.mid, next.mid, r);
 if (prev.late !== next.late) completeArcMission('late', prev.late, next.late, r);
}
function midLateAdvance(ctx) {
 const prev = midLateArcs.getState();
 const r = midLateArcs.advance(ctx);
 missionOnLateTransition(prev, r);
 return r;
}
function midLateChoose(choiceId, ctx) {
 const prev = midLateArcs.getState();
 const r = midLateArcs.choose(choiceId, ctx);
 missionOnLateTransition(prev, r);
 return r;
}
// ---- F11: ending, epilogue, credits, post-game --------------------------
function contactsGoneNow(){
  const out={};
  for(const id of MISSION_CONTACTS){ try{ out[id]=npcGone(id); }catch(e){ out[id]=false; } }
  return out;
}
function endgameNow(override){
  const o=override&&typeof override==='object'?override:{};
  const arc=o.arc||midLateArcs.getState();
  const ledger=o.ledger||choiceLedger;
  const cq=consequences(ledger, { arcState: arc, wanted: reputationWanted.getState().wanted });
  const inputs=endingInputs(o.story||storyState, arc, ledger, {
    wanted: o.wanted!==undefined?o.wanted:reputationWanted.getState().wanted,
    chits: o.chits!==undefined?o.chits:(inventory.chits||0),
    contactsGone: o.contactsGone||contactsGoneNow(),
    day: o.day!==undefined?o.day:raidDayNow(),
    checkpoint: cq.checkpoint.mode, posters: cq.pikePosters.mode, council: cq.councilTone.tone,
  });
  return resolveEnding(inputs, ledger);
}
// F11 fix: nothing floats over the ending card — clear any live toast or
// raid banner before the tall card opens.
function clearToastsForEnding(){
  try{ if(survival&&survival.hud&&survival.hud.toast) survival.hud.toast(''); }catch(e){}
  try{ toastEl.style.opacity='0'; state.messageTimer=0; }catch(e){}
  try{ raidBannerEl.style.display='none'; if(raidBannerTimer){ clearTimeout(raidBannerTimer); raidBannerTimer=null; } }catch(e){}
}
function showEndingCard(){
  const ending=endgameNow();
  if(!postGame.active) postGame=beginPostGame(postGame, ending, raidDayNow());
  // The Radio plays the last call once after the ending (never again on reload).
  if(shouldPlayLastCall(postGame)){ postGame=markLastCallPlayed(postGame); try{ radioVoice(8); }catch(e){} }
  persistStory(); applyConsequencesToWorld();
  try{ f14Fire('ending'); }catch(e){}
  clearToastsForEnding();
  const m=endingCardModel(ending);
  if(survival&&survival.hud&&survival.hud.radioCall){
    survival.hud.radioCall({ variant:'tall', title:m.kicker, line:m.title, body:m.line+'\n\n'+m.body, objective:m.objective, seconds:60, dismissLabel:m.dismissLabel, onDismiss:()=>{ showEpilogueCard(); } });
  }
  return ending;
}
function showEpilogueCard(){
  const m=epilogueCardModel(endgameNow());
  if(survival&&survival.hud&&survival.hud.radioCall){
    survival.hud.radioCall({ variant:'tall', title:m.title, line:m.line, body:m.body, seconds:60, dismissLabel:m.dismissLabel, onDismiss:()=>{ showCreditsCard(); } });
  }
}
function showCreditsCard(){
  const m=creditsCardModel(endgameNow());
  if(survival&&survival.hud&&survival.hud.radioCall){
    survival.hud.radioCall({ variant:'tall', title:m.title, line:m.line, body:m.body, seconds:90,
      dismissLabel:m.dismissLabel, replayLabel:m.newGameLabel,
      onReplay:()=>{ try{ if(survival&&survival.hud&&survival.hud.closeRadioCall) survival.hud.closeRadioCall(); }catch(e){} newGameStory(); },
      onDismiss:()=>{ returnToLot(); } });
  }
}
function returnToLot(){
  try{ if(survival&&survival.hud&&survival.hud.closeRadioCall) survival.hud.closeRadioCall(); }catch(e){}
  postGame=markReturnedToLot(postGame); persistStory(); applyConsequencesToWorld();
  try{ if(storyState.early==='early-done'&&state.survival&&state.mode==='play'){ if(buildMode) exitBuildMode(); placePlayerAt(HOME_SITE.x, HOME_SITE.y); } }catch(e){}
  if(survival&&survival.hud) survival.hud.toast('Free roam — Rogersville stays as you left it.', 3.4);
  try{ syncUseButton(); }catch(e){}
  return normalizePostGame(postGame);
}
// New game resets story state only: the base, inventory, storage and world
// data stay as they are. No New Game+ (Jesce's call, stays open).
function newGameStory(){
  try{ if(npcDialogueOpen){ const box=document.getElementById('npc-dialogue'); if(box){ box.className=''; box.textContent=''; } npcDialogueOpen=false; } }catch(e){}
  storyState=normalizeStoryState(null);
  midLateArcs.load(defaultMidLateState());
  reputationWanted.load({ wanted: 0 });
  choiceLedger=defaultChoiceLedger();
  postGame=defaultPostGame();
  f15State=normalizeF15State(null);
  try{ lastMidLateDay=0; lastWantedHud=null; tickWantedHud(); }catch(e){}
  persistStory(); applyConsequencesToWorld();
  if(survival&&survival.hud) survival.hud.toast('New game — story reset. The yard and the town stay.', 3.4);
  try{ syncUseButton(); }catch(e){}
  return { early: storyState.early, mid: midLateArcs.getState().mid, late: midLateArcs.getState().late, ledger: choiceLedger.entries.length, postGame: normalizePostGame(postGame) };
}
// F16: full reset — the save, its backup and copies, the guide and the options
// go back to nothing/defaults (world data files are never touched). The page
// reloads into a clean new run. Two-step button in Options calls this.
function fullResetAll(){
  try{ if(survival&&survival.hud&&survival.hud.closeRadioCall) survival.hud.closeRadioCall(); }catch(e){}
  let removed=[];
  try{ removed=fullResetStorage(profileStore || window.localStorage); }catch(e){}
  try{ f12Options=sanitizeOptions(null); f12SaveOptions(); f12ApplyOptions(); }catch(e){}
  storyState=normalizeStoryState(null);
  try{ midLateArcs.load(defaultMidLateState()); }catch(e){}
  try{ reputationWanted.load({ wanted: 0 }); }catch(e){}
  choiceLedger=defaultChoiceLedger(); postGame=defaultPostGame(); f15State=normalizeF15State(null);
  try{ persistStory(); }catch(e){}
  try{ if(typeof location!=='undefined' && location && typeof location.reload==='function') location.reload(); }catch(e){}
  return { ok:true, removed };
}
// Two-step reset rows at the end of the options panel (never part of the five
// options in OPTION_ROWS). First tap arms, the second tap within 4 s runs it.
function f16AttachResetRows(){
  try{
    const card=document.querySelector('#f12-options .f12-opt-card');
    if(!card||card.querySelector('#f16-reset-story')) return false;
    const done=card.querySelector('#f12-opt-done');
    const mk=(id,label,fn)=>{
      const wrap=document.createElement('div'); wrap.className='f16-reset-row';
      const lab=document.createElement('span'); lab.textContent=label;
      const btn=document.createElement('button'); btn.type='button'; btn.id=id; btn.textContent='Reset';
      let armed=0;
      btn.addEventListener('click',(ev)=>{
        ev.preventDefault(); ev.stopPropagation();
        const now=Date.now();
        if(armed && now-armed<4000){ armed=0; btn.classList.remove('f16-armed'); btn.textContent='Reset'; fn(); return; }
        armed=now; btn.classList.add('f16-armed'); btn.textContent='Tap again';
      });
      wrap.appendChild(lab); wrap.appendChild(btn);
      if(done) card.insertBefore(wrap,done); else card.appendChild(wrap);
      return btn;
    };
    mk('f16-reset-story','Reset story only',()=>{ newGameStory(); try{ if(f12OptionsPanel) f12OptionsPanel.close(); }catch(e){} });
    mk('f16-reset-all','Full reset',()=>{ fullResetAll(); });
    return true;
  }catch(e){ return false; }
}
// After a late-story reveal radio card closes (dismiss or timeout), open the
// next choice card so the player always gets the next step of L5/L6.
function openLateCardAfterReveal(){
 if(midLateArcs.complete()||npcDialogueOpen) return false;
 return openLateChoiceCard({keepRadio:true});
}
function openLateChoiceCard(opts={}){
 if(npcDialogueOpen) return false;
 const st=midLateArcs.getState();
 const ctx=midLateWorldCtx();
 const card=lateChoiceCard(st, ctx);
 const box=document.getElementById('npc-dialogue');
 if(!card||!box) return false;
 const cq=consequencesNow();
 if(card.id==='council') card.prompt += ' ' + cq.councilTone.line;
 if(card.id==='pike') card.prompt += ' ' + cq.pikePosters.line;
 if(card.id==='checkpoints'){ card.prompt += ' ' + cq.checkpoint.line; try{ f14Fire('toll-horn'); }catch(e){} }
 if(buildMode) exitBuildMode();
 if(survival&&survival.hud&&survival.hud.closeRadioCall&&!opts.keepRadio) survival.hud.closeRadioCall();
 npcDialogueOpen=true; box.className='open late-card'; box.textContent='';
 const h=document.createElement('h2'); h.textContent=card.name; box.appendChild(h);
 const p=document.createElement('p'); p.textContent=card.prompt; box.appendChild(p);
 card.choices.forEach((c,i)=>{
  const b=document.createElement('button'); b.textContent=(i+1)+'. '+c.label; b.dataset.lateChoice=c.id;
  b.addEventListener('click',()=>{
   const cctx=midLateWorldCtx();
   const r=midLateChoose(c.id,cctx);
   if(!r.event){
    const msg=r.message||r.line||'Not now.';
    if(survival&&survival.hud) survival.hud.toast(msg,3.2); else raidSay(msg,3.2);
    return; // keep the card open so Eli can pick another way
   }
   box.className=''; npcDialogueOpen=false;
   {
    const lid=c.id==='leave'?(st.late==='resolve'?'leave-pike':'pike-leave'):(LATE_CHOICE_LEDGER_ID[c.id]||c.id);
    recordLedgerChoice(lid);
    applyConsequencesToWorld();
   }
   // L2 consequences stand: chits spent, wanted rises, faction moves.
   if(c.id==='pay'){
    const cost=tollCostFor(reputationWanted.getState().wanted);
    inventory.chits=Math.max(0,(inventory.chits||0)-cost);
    try{ if(typeof saveInventory==='function') saveInventory(); }catch(e){}
    if(survival&&survival.hud) survival.hud.toast('Paid the toll: '+cost+' chits.',3);
   }
   if(c.id==='run'){
    reputationWanted.crime({ kind:'toll-run', witnessed:true },{ day:raidDayNow(), witnessed:true });
    persistStory(); tickWantedHud();
    if(survival&&survival.hud) survival.hud.toast('Ran the roadblock. Wanted heat rises.',3.2);
   }
   if(c.id==='ally'){
    reputationWanted.faction('tollmen',2); persistStory(); tickWantedHud();
    if(survival&&survival.hud) survival.hud.toast('Ally with the Tollmen.',3);
   }
   if(c.id==='criminal'){
    reputationWanted.crime({ kind:'assault', witnessed:true },{ day:raidDayNow(), witnessed:true });
    reputationWanted.faction('tollmen',-2); persistStory(); tickWantedHud();
    if(survival&&survival.hud) survival.hud.toast('Fought the Tollmen. Wanted rises.',3.2);
   }
   applyMidLateEvent(r);
   // L5 -> L6: the Ruth reveal / NATHAN-RUTH scene plays as a radio card first.
   // The next choice card opens when that card is dismissed (Got it) or times
   // out; if no radio card is up (say-nothing), the next card opens now.
   if(r.event==='ledger'||r.event==='ledger-choice'){
    const rc=document.getElementById('sh-radio-card');
    const radioOn=!!(rc&&rc.classList.contains('sh-on'));
    if(!radioOn&&!midLateArcs.complete()) openLateChoiceCard({keepRadio:true});
   }
   syncUseButton();
  });
  box.appendChild(b);
 });
 const close=document.createElement('button'); close.textContent='Walk away';
 close.addEventListener('click',()=>{box.className='';npcDialogueOpen=false;syncUseButton();});
 box.appendChild(close);
 syncUseButton();
 return true;
}
function applyMidLateUse() {
  if (storyState.early !== 'early-done' || midLateArcs.complete()) return false;
  const st = midLateArcs.getState();
  const midStage = !!(st.mid && st.mid !== 'none' && st.mid !== 'glimpse' && st.mid !== 'sneak' && st.mid !== 'mid-done' && st.late === 'none');
  // Slice 4: Sam and Shepherd beats open a short choice card. No cutscene.
  if (midStage && midChoiceCard(st)) return openMidChoiceCard();
  // F8: every late Use is a real choice at the site. No { anywhere: true }
  // and no picked action: the seal opens from standing at a seal site, and
  // every other late beat opens its choice card for the player to tap.
  if (st.late === 'seals' || st.late === 'none') {
    const r = midLateAdvance(midLateWorldCtx()); // observation at the seal site only
    if (!r.event) {
      const lead = midLateArcs.lead(midLateWorldCtx());
      if (lead && lead.text && survival && survival.hud) survival.hud.toast(lead.text, 3.2);
    }
    applyMidLateEvent(r);
    return !!r.event;
  }
  if (['checkpoints','council','pike','bounty','resolve'].includes(st.late)) {
    // The ledger card, the tell-Nathan scene and the resolve card all open here;
    // the choice button does the advance at the player's site.
    return openLateChoiceCard();
  }
  // Mid non-card stages: observation at the target only (no picked action).
  const ctx = midLateWorldCtx();
  const r = midLateAdvance(ctx);
  if (!r.event) {
    const lead = midLateArcs.lead(ctx);
    if (lead && lead.text && survival && survival.hud) survival.hud.toast(lead.text, 3.2);
  }
  applyMidLateEvent(r);
  return !!r.event;
}
function tickWantedHud() {
  const wanted = reputationWanted.getState().wanted;
  if (wanted === lastWantedHud) return;
  lastWantedHud = wanted;
  if (wanted > 0) {
    setHudText(hudScore, 'score', Math.round(state.score).toLocaleString() + '  W' + wanted);
  }
  if (wanted >= 4 && survival && survival.hud) survival.hud.toast('Bounty hunters will ride.', 2.6);
  if (bountyHunterActive(reputationWanted.getState()) && wanted >= 5) {
    reputationWanted.hostile('npc-curtis-hale');
  }
}
function grantLiveFirearm(kind) {
  if (!weapons) return { ok: false };
  const id = FIREARM_IDS.includes(kind) ? kind : FIREARM_IDS[0];
  const added = weapons.addItem(id, { ammo: 8 });
  const rig = rigs[player.vehType || player.type];
  const hand = findHandR(rig);
  const held = weapons.heldRoot && weapons.heldRoot();
  if (held && hand) attachFirearmToHandR(held, hand);
  return { ok: !!(added && added.ok !== false), item: weapons.activeItem(), visual: weapons.activeVisualKind && weapons.activeVisualKind(), hand: !!hand };
}

function tickNight3(dt) {
  if (night3Figure) {
    night3FigureT -= dt;
    if (night3FigureT <= 0) {
      clearNight3Figure();
      if (survival && survival.hud) survival.hud.toast(NIGHT3_GONE_LINE, 5);
    }
  }
  if (!state.survival || !survival) return;
  if (night3Event.update(raidDayNow(), dayProgressNow()) === 'fire') {
    showNight3Figure();
    actionFlash('rgba(180,200,220,.8)', 500); radioStaticBurst(2); // night-3 radio spits static, briefly
    storyState={...storyState,hallowWatched:true};persistStory();raidSay(EARLY_LINES.watching+' '+NIGHT3_EVENT_LINE, 6);
    // F7: the night-3 line also lands as a HUD card so it is readable on the live HUD.
    if (survival.hud) {
      survival.hud.toast(NIGHT3_EVENT_LINE, 6);
      if (survival.hud.intro) survival.hud.intro({ title: 'NIGHT 3 · 1205', lines: [NIGHT3_EVENT_LINE], seconds: 6 });
    }
  }
}
// Sleep skips the night safely (settled): no raid, no Hollow test, whatever
// the night. Cost = the hours + normal overnight needs. Dawn itself runs
// through the existing cycle-dawn path (save -> commit) next frame.
function sleepUntilMorning() {
  if (!state.survival || !survival) return false;
  if (!canSleep({ dayProgress: dayProgressNow(), nearBed: !!nearBedPiece(false) })) {
    toast('Sleep beside your bed from evening on', 2.2);
    return false;
  }
  const len = dayLengthFor(raidDayNow());
  const remaining = Math.max(0, len - survival.cycle);
  const drain = sleepNeedsDrain(remaining, NEED_RATES);
  state.hunger = Math.max(0, state.hunger - drain.hunger);
  state.thirst = Math.max(0, state.thirst - drain.thirst);
  const wake = night3Event.sleptThrough(raidDayNow());
  if (wake) night3WakeLine = wake;
  raidAutoResolved = true; // the night does not test a sleeper
  if (survival.swarm) survival.swarm.clear();
  if (survival.nightRaid) survival.nightRaid.clear();
  clearNight3Figure();
  setRaidWarningUi(false);
  hideRaidBanner();
  playActionClip('Sleep', { once: false, hold: 1.2 });
  survival.cycle = len; // dawn block in update() advances the day, saved first
  toast('You sleep. The barricade holds.', 3);
  if (survival.hud) survival.hud.toast('You sleep. The barricade holds.', 3);
  return true;
}
function salvageJunkHere() {
  if (!state.survival || !survival) return false;
  if (!nearIntactWorkbench()) { toast('Stand at a workbench to salvage junk', 2.2); sound('build-error'); return false; }
  playActionClip('CraftTable', { once: false, hold: 1.2 });
  if ((stockNow().junk || 0) < 3) { toast('Salvage needs 3 junk', 2); sound('build-error'); return false; }
  const econ = survivalProfile.economy || (survivalProfile.economy = { version: 2, learned: [], crafted: {}, salvaged: 0 });
  const res = economyScrapJunk({
    junk: stockNow().junk,
    learned: Array.isArray(econ.learned) ? econ.learned : [],
    salvaged: Number(econ.salvaged) || 0,
    rng: streamRng(survivalProfile.seed, 'salvage', Number(econ.salvaged) || 0),
  });
  if (!res || !res.ok) { toast((res && res.message) || 'Salvage failed', 2.2); sound('build-error'); return false; }
  payCost({ junk: 3 });
  for (const [k, d] of Object.entries(res.walletDelta || {})) {
    if (k === 'junk') continue; // paid from stock above
    inventory[k] = Math.max(0, (inventory[k] || 0) + Number(d || 0));
  }
  econ.salvaged = (Number(econ.salvaged) || 0) + 1;
  if (!Array.isArray(econ.learned)) econ.learned = [];
  for (const id of res.learned || []) if (!econ.learned.includes(id)) econ.learned.push(id);
  saveInventory();
  refreshPalette();
  const line = res.message || 'Salvaged junk';
  if (survival.hud) survival.hud.toast(line, 2.4);
  else toast(line, 2.4);
  sound('build-repair');
  return true;
}
function claimWildSiteHere() {
  if (!state.survival || !survival) return false;
  if (!WILD_CLAIMS) { toast('Wild claims need ?wild=1', 2.2); sound('build-error'); return false; }
  if (!base || !baseReady || !base.claimSite) { toast('Base data still loading…', 1.7); sound('build-error'); return false; }
  archiveActiveSite();
  const r = base.claimSite({ wild: true, playerPos: { x: player.x, y: player.y } });
  if (!r || !r.ok) return false;
  survivalProfile.base.siteId = r.siteId;
  survivalProfile.base.wild = true;
  rebuildBaseColliders();
  saveProfileNow();
  if (baseBuildUi && baseBuildUi.restore) { try { baseBuildUi.restore(); } catch (e) {} }
  if (survival.hud) survival.hud.toast('Wild lot claimed — build here', 2.6);
  else toast('Wild lot claimed — build here', 2.6);
  sound('build-place');
  return true;
}
// Weapon hit callbacks: melee sweeps the cone in front against the Hollow and
// night raiders; the rifle picks the nearest target in its cone (one target).
function weaponNearestTarget(req) {
  const fx = Math.sin(req.facing), fy = Math.cos(req.facing);
  const cosArc = Math.cos(req.arc);
  let best = null, bestD = req.range, source = null;
  const consider = (list, src) => {
    if (!Array.isArray(list)) return;
    for (const a of list) {
      if (!a || !Number.isFinite(Number(a.x)) || !Number.isFinite(Number(a.y))) continue;
      const dx = Number(a.x) - req.x, dy = Number(a.y) - req.y;
      const d = Math.hypot(dx, dy);
      if (d > bestD) continue;
      if (d > 1e-4 && (dx * fx + dy * fy) / d < cosArc) continue;
      if (!best || d < bestD) { best = a; bestD = d; source = src; }
    }
  };
  if (survival && survival.swarm) consider(survival.swarm.listActors ? survival.swarm.listActors() : [], 'swarm');
  if (survival && survival.nightRaid) consider(survival.nightRaid.listActors ? survival.nightRaid.listActors() : [], 'raid');
  if (f4Drill) consider(f4Drill.listActors(), 'drill');
  return best ? { x: Number(best.x), y: Number(best.y), source } : null;
}
function weaponMeleeStrike(req) {
  if (!survival || !state.survival) return { hits: 0, kills: 0 };
  let hits = 0, kills = 0, hitX = null, hitY = null;
  let impact = 0, knockback = 0;
  const take = (r) => {
    if (!r) return;
    if (Number(r.hits) > 0 && hitX === null && Number.isFinite(Number(r.hitX))) {
      hitX = Number(r.hitX); hitY = Number(r.hitY);
    }
    const ri = Number(r.impact), rk = Number(r.knockback);
    if (Number.isFinite(ri) && ri > impact) impact = ri;
    if (Number.isFinite(rk) && rk > knockback) knockback = rk;
    hits += Math.max(0, Number(r.hits) || 0);
    kills += Math.max(0, Number(r.kills) || 0);
  };
  const swarm = survival.swarm;
  if (swarm && swarm.active && typeof swarm.hurtAt === 'function') take(swarm.hurtAt(req));
  const raid = survival.nightRaid;
  const raids = raid && typeof raid.isActive === 'function' && raid.isActive();
  if (raids && typeof raid.hurtAt === 'function') take(raid.hurtAt(req));
  // F4a: staged drill enemies (one hit of weight, stagger, knockback, down).
  let drillLabel = null;
  if (f4Drill && f4Drill.units.length) {
    const dres = f4Drill.hurtAt(req);
    take(dres);
    if (dres && dres.kills) {
      const du = f4Drill.units.find((u) => u.down && u.hitT > 0);
      drillLabel = du && ENEMY_KINDS[du.kind] ? ENEMY_KINDS[du.kind].label : 'Target';
    }
  }
  if (hits > 0 && hitX !== null) {
    try { f14Haptic('hit'); } catch (e) {}
    vfxHitFx(hitX, hitY);
    juiceImpactLive(raids ? 'melee' : 'hallow', {
      x: hitX, y: hitY, impact: impact || 1, heavy: true,
      dirX: hitX - player.x, dirY: hitY - player.y, lift: 0.9,
    });
  }
  if (kills > 0 && survival.hud) survival.hud.toast(drillLabel ? drillLabel + ' down.' : (raids ? 'Raider down.' : 'Hallow down.'), 1.4);
  return { hits, kills, hitX, hitY, impact, knockback };
}
function weaponGunShot(req) {
  if (!survival || !state.survival) return { hits: 0, kills: 0 };
  // F4a: the soft aim lock picks the target when it is on; otherwise the cone does.
  const target = (f4Lock && f4Lock.source)
    ? { x: f4Lock.x, y: f4Lock.y, source: f4Lock.source }
    : weaponNearestTarget(req);
  if (!target) return { hits: 0, kills: 0 };
  const src = target.source === 'raid' ? survival.nightRaid : target.source === 'drill' ? f4Drill : survival.swarm;
  let res = null;
  try {
    if (target.source === 'drill') {
      const ryaw = Math.atan2(target.x - req.x, target.y - req.y);
      const rdist = Math.hypot(target.x - req.x, target.y - req.y);
      res = f4Drill.hurtAt({ ...req, facing: ryaw, arc: 0.06, range: rdist + 0.5, maxTargets: 1 });
    } else res = src && typeof src.hurtAt === 'function' ? src.hurtAt(req) : null;
  } catch (e) { res = null; }
  const hits = res && Number(res.hits) > 0 ? Number(res.hits) : 0;
  const kills = res && Number(res.kills) > 0 ? Number(res.kills) : 0;
  const impact = res && Number.isFinite(Number(res.impact)) ? Number(res.impact) : 0;
  const knockback = res && Number.isFinite(Number(res.knockback)) ? Number(res.knockback) : 0;
  if (hits > 0) {
    vfxHitFx(target.x, target.y);
    juiceImpactLive(target.source === 'raid' ? 'gun' : 'hallow', {
      x: target.x, y: target.y, impact: impact || 1.1, heavy: true,
      dirX: target.x - player.x, dirY: target.y - player.y, lift: 0.95,
    });
  }
  if (kills > 0 && survival.hud) survival.hud.toast(target.source === 'raid' ? 'Raider down.' : target.source === 'drill' ? 'Target down.' : 'Hallow down.', 1.4);
  return { hits, kills, hitX: target.x, hitY: target.y, impact, knockback };
}
function takeBlueprintHere(id) {
  if (!survivalProfile.flags || typeof survivalProfile.flags !== 'object') survivalProfile.flags = {};
  const cur = normalizePickupState(survivalProfile.flags.blueprints);
  const r = takePickup({ ...cur, chits: inventory.chits || 0 }, id);
  if (!r.ok) return false;
  survivalProfile.flags.blueprints = { learned: r.learned, taken: r.taken };
  if (r.learnedNow) {
    const econ = survivalProfile.economy || (survivalProfile.economy = { version: 2, learned: [], crafted: {}, salvaged: 0 });
    if (!Array.isArray(econ.learned)) econ.learned = [];
    if (!econ.learned.includes(id)) econ.learned.push(id);
  }
  saveProfileNow();
  if (blueprintMarkers) blueprintMarkers.refresh(r.taken);
  if (baseBuildUi && baseBuildUi.refresh) baseBuildUi.refresh();
  inventory.chits = r.chits; saveInventory();
  toast(r.message, 2.5); if (survival && survival.hud) survival.hud.toast(r.message, 2.5);
  return true;
}
function nearIntactStashPiece() {
  if (!base || !base.isLoaded() || !base.listPieces) return null;
  for (const p of base.listPieces()) {
    if (!p || p.type !== 'stash' || !(p.hp > 0)) continue;
    const fp = base.footprint(p.type, p.cell, p.rot);
    if (fp && Math.hypot(player.x - fp.cx, player.y - fp.cy) <= 3.6) return p;
  }
  return null;
}
function bundleLine(bundle) {
  const bits = Object.entries(bundle || {}).filter(([, v]) => v > 0)
    .map(([k, v]) => v + ' ' + k);
  return bits.length ? bits.join(', ') : 'nothing';
}
// At the rear of the parked sedan the Use prompt works the trunk; at the
// side it drives. Pour first when a trunk can fits the tank, then load
// a non-empty pack, else unload into an empty pack.
function trunkUseAction() {
  if (!state.survival || starterDriving) return null;
  if (!canEnterStarterCar(starterCar, player)) return null;
  const dx = player.x - starterCar.x, dy = player.y - starterCar.y;
  const along = dx * Math.sin(starterCar.h) + dy * Math.cos(starterCar.h);
  if (along > -1.2) return null; // side/front: Drive prompt owns it
  const tank = starterCar.fuel;
  if ((storageState.vehicle.items.fuel || 0) > 0 && tank < 100 - FUEL_CAN_GAIN + 1) {
    return { kind: 'trunk-pour', label: 'Pour fuel can' };
  }
  if (itemsTotal(storageState.backpack.items) > 0) return { kind: 'trunk-load', label: 'Load trunk' };
  if (itemsTotal(storageState.vehicle.items) > 0) return { kind: 'trunk-unload', label: 'Unload trunk' };
  return null;
}
function storageUseHere(kind) {
  if (!state.survival || !survival) return false;
  const siteId = storageSiteId();
  let line = '';
  if (kind === 'stash-deposit' || kind === 'stash-withdraw') {
    syncStorageCrates();
    const r = kind === 'stash-deposit'
      ? depositToCrates(storageState, siteId) : withdrawFromCrates(storageState, siteId);
    storageState = r.state;
    line = (kind === 'stash-deposit' ? 'Stashed ' : 'Took ') + bundleLine(r.moved)
      + (storageState.lastCue ? ' · ' + storageState.lastCue : '');
    if (kind === 'stash-deposit' && survival.hud && typeof survival.hud.bankedFlash === 'function') {
      const bf = bankedFlash(r.moved);
      if (bf) survival.hud.bankedFlash(bf);
    }
  } else if (kind === 'trunk-load' || kind === 'trunk-unload') {
    const r = kind === 'trunk-load' ? loadTrunk(storageState) : unloadTrunk(storageState);
    storageState = r.state;
    line = (kind === 'trunk-load' ? 'Loaded trunk: ' : 'Unloaded trunk: ') + bundleLine(r.moved)
      + (storageState.lastCue ? ' · ' + storageState.lastCue : '');
  } else if (kind === 'trunk-pour') {
    const r = pourFuelCan(storageState, starterCar.fuel, { canGain: FUEL_CAN_GAIN });
    if (!r.ok) {
      line = r.reason === 'tank-full' ? 'Tank is full' : 'No fuel can in the trunk';
      toast(line, 2); if (survival.hud) survival.hud.toast(line, 2);
      return false;
    }
    storageState = r.state;
    starterCar = normalizeStarterCar({ ...starterCar, fuel: r.tank });
    state.fuel = r.tank;
    if (state.fuel > LOW_FUEL + 5) starterLowWarned = false;
    persistStarterCar();
    line = 'Poured fuel can · tank ' + Math.round(r.tank);
  } else if (kind === 'pack-upgrade') {
    const upgrade = packUpgradeCost(nextPackUpgrade(storageState));
    if (!upgrade) return false;
    if (!canAfford(upgrade.cost)) {
      line = upgrade.label + ' needs ' + missingCost(upgrade.cost);
      toast(line, 2.4); if (survival.hud) survival.hud.toast(line, 2.4);
      sound('build-error');
      return false;
    }
    const paid = payCost(upgrade.cost);
    const r = applyPackUpgrade(storageState);
    if (!r.ok) { paid.restore(); return false; }
    storageState = r.state;
    line = 'Pack upgraded: ' + upgrade.label + ' (' + upgrade.chitCost + ' chits)';
    sound('build-place');
  } else return false;
  mirrorBackpackToLoot();
  noteSaveOutcome(saveProfileNow());
  refreshPalette();
  toast(line, 2.6);
  if (survival.hud) survival.hud.toast(line, 2.6);
  syncUseButton();
  return true;
}
// Slice 2: one-week counter on the HUD. Event-driven: only writes when the
// text changes, survives reload because it reads persisted storyState.
let lastWeekHudKey='';
function syncWeekHud(){
 if(!survival||!survival.hud||typeof survival.hud.setWeek!=='function') return;
 const wc=weekCounter(storyState, raidDayNow());
 const key=wc?(wc.title+'|'+wc.value+'|'+(wc.expired?1:0)):'';
 if(key===lastWeekHudKey) return;
 lastWeekHudKey=key;
 survival.hud.setWeek(wc);
}
function earlyDistanceText(){const t=earlyTarget(storyState, raidDayNow());if(!t)return'';const d=Math.round(Math.hypot(player.x-t.x,player.y-t.y));return ' — '+d+' m';}
// F1: one objective authority. While a story stage is active the story beat
// (with its own distance) owns the plate; the guide is a hint chip only.
const EARLY_PLATE_STAGES=['help1','help2','investigate','trap','hunter-coming','caught','hunter-dead','hunter-escaped','town','silent','week','nathan','della','defend','council','power-out','power','home'];
// ---- F2 mission framework -------------------------------------------------
// data/game/missions.json is the beat data. missionHud() is the single plate
// writer: ask + exactly one next step + true distance. The guide stays a hint
// chip while a mission stage is active (F1 rule). A stage change that leaves
// the active mission completes it: one reward grant (chits, items, recipes,
// trust), the story save records it, and the completion card opens when no
// other card or panel is in the way.
let missionSet = [];
const missionsReady = fetch(new URL('../data/game/missions.json', import.meta.url).href)
  .then(r => { if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); })
  .catch(() => null)
  .then(v => { missionSet = normalizeMissions(v); return missionSet; });
const MISSION_CONTACTS = ['npc-nathan','npc-della','npc-may-doss','npc-curtis-hale','npc-leon-ward','npc-sam','npc-vernon-pike','npc-hunter'];
let pendingMissionCard = null;
let missionCardShowing = null;
let journalUi = null;
function missionCtx(){
 const mid=midLateArcs.getState();
 const contactsGone={};
 for(const id of MISSION_CONTACTS){ try{ contactsGone[id]=npcGone(id); }catch(e){ contactsGone[id]=false; } }
 return {
  early:storyState.early, mid:mid.mid, late:mid.late, mainDone:!!mid.mainDone,
  day:raidDayNow(), player:{x:player.x,y:player.y},
  flags:{ arrivalSeen:!!storyState.arrivalSeen, letterRead:!!storyState.letterRead,
   claimed:claimedBaseId()===HOME_1205_SITE_ID, barricaded:homeBarricaded(),
   fallbackLead:!!storyState.fallbackLead, lit:homeLit() },
  contactsGone,
 };
}
function missionHudNow(){ if(!missionSet.length)return null; try{ return missionHud(missionSet, missionCtx()); }catch(e){ return null; } }
function noteLedger(id, text){
 if(!text)return false;
 try{
  const next=addLedger(storyState,{id,beat:storyState.early,text,day:raidDayNow()});
  if(next.ledger.length!==storyState.ledger.length){ storyState=next; persistStory(); return true; }
 }catch(e){}
 return false;
}
// ---- F10: choice ledger, consequences, side jobs --------------------------
const MID_CHOICE_LEDGER_ID={hide:'hide-sam','turn-in':'turn-in-sam','send-away':'send-sam-away',fences:'build-fence',torches:'light-torch','skip-defense':'skip-defense','defend-sam':'defend-sam','hand-over':'hand-sam-over','show-brand':'show-brand','hide-brand':'hide-brand','keep-drawing':'keep-drawing','talk-sam':'talk-sam','read-note':'read-note'};
const LATE_CHOICE_LEDGER_ID={pay:'pay-toll',run:'run-roadblock',ally:'ally-tollmen',criminal:'criminal-path',contradict:'pike-contradict','play-along':'pike-play-along','pike-leave':'pike-leave','read-notice':'read-notice','read-bounty':'read-bounty','read-ledger':'read-ledger','tell-nathan':'tell-nathan','keep-silent':'keep-silent',confront:'confront-pike',families:'tell-families',cut:'take-cut'};
function recordLedgerChoice(id, opts={}){
 const cat=catalogChoice(id);
 choiceLedger=recordChoice(choiceLedger, id, { day: raidDayNow(), ...opts });
 const words=opts.words||(cat?cat.words:'');
 if(words) noteLedger('choice:'+id, words);
 persistStory();
 return choiceLedger;
}
function consequencesNow(){
 return consequences(choiceLedger, { arcState: midLateArcs.getState(), wanted: reputationWanted.getState().wanted });
}
function sideStateInfo(){
 const side=normalizeSideState(storyState.side);
 if(side.job==='none') return null;
 const card=sideJobCard(storyState, choiceLedger, raidDayNow(), { stock:{ metal:inventory.metal||0, cloth:inventory.cloth||0 } });
 if(!card) return null;
 return { job: side.job, title: card.name||'', ask: card.prompt||'', step: card.choices&&card.choices[0]?card.choices[0].label:'' };
}
function applyConsequencesToWorld(){ try{ if(lateWorld.ready) tickLateWorld(0.016); }catch(e){} }
function sideJobWhere(){
 if(storyState.early!=='early-done') return null;
 const side=normalizeSideState(storyState.side);
 if(side.job!=='none'){
  const site=sideJobTargetSite(side.job, side.step); if(!site) return null;
  const r=(side.job==='S_COURIER'&&side.step>=2)?22:18;
  return Math.hypot(player.x-site.x,player.y-site.y)<=r ? 'job' : null;
 }
 if(Math.hypot(player.x-RELAY_SITE.x,player.y-RELAY_SITE.y)<=12) return 'relay';
 if(Math.hypot(player.x-DELLA_SITE.x,player.y-DELLA_SITE.y)<=6) return 'board';
 if(Math.hypot(player.x-HOME_SITE.x,player.y-HOME_SITE.y)<=8) return 'scrap';
 return null;
}
function sideJobUseAction(){
 const where=sideJobWhere(); if(!where) return null;
 const ctx={ stock:{ metal:inventory.metal||0, cloth:inventory.cloth||0 } };
 const card=sideOfferCard(where, storyState, choiceLedger, raidDayNow(), ctx);
 if(!card) return null;
 if(where==='job'){ const pr=sideJobPrompt(storyState, choiceLedger, raidDayNow(), ctx); return { kind:'story-side', label: pr?pr.label:'Side job' }; }
 const labels={ board:'Read the Last Stop chalkboard', relay:'Relay courier run', scrap:'Workbench scrap run' };
 return { kind:'story-side', label: labels[where] };
}
function applySideJobUse(){
 const where=sideJobWhere(); if(!where) return false;
 if(npcDialogueOpen) return false;
 const ctx={ stock:{ metal:inventory.metal||0, cloth:inventory.cloth||0 } };
 const card=sideOfferCard(where, storyState, choiceLedger, raidDayNow(), ctx);
 const box=document.getElementById('npc-dialogue'); if(!card||!box) return false;
 if(buildMode) exitBuildMode();
 if(survival&&survival.hud&&survival.hud.closeRadioCall) survival.hud.closeRadioCall();
 npcDialogueOpen=true; box.className='open late-card'; box.textContent='';
 const h=document.createElement('h2'); h.textContent=card.name; box.appendChild(h);
 const p=document.createElement('p'); p.textContent=card.prompt; box.appendChild(p);
 card.choices.forEach((c,i)=>{
  const b=document.createElement('button'); b.textContent=(i+1)+'. '+c.label; b.dataset.sideChoice=c.id;
  bindDialogueTap(b,()=>{
   const before=JSON.stringify(storyState.side||{});
   const res=applySideChoice(storyState.side, choiceLedger, raidDayNow(), c.id, ctx);
   if(!res.line){ if(survival&&survival.hud) survival.hud.toast('Not now.',3); return; }
   storyState=normalizeStoryState({ ...storyState, side: res.side });
   if(res.done&&res.cost){ for(const [k,v] of Object.entries(res.cost)) inventory[k]=Math.max(0,(inventory[k]||0)-v); try{ saveInventory(); }catch(e){} }
   if(res.choice) recordLedgerChoice(res.choice, { words: res.words });
   noteLedger('side:'+(res.missionId||res.side.job||'job'), res.line);
   persistStory();
   if(res.done&&res.missionId){
    closeNpcDialogue();
    const m=findMission(missionSet, res.missionId);
    const outcome=(res.side.choice==='move-patrol'||res.side.choice==='leave-bed')?res.side.choice:null;
    if(m) missionComplete(m, outcome, res.line);
    if(survival&&survival.hud) survival.hud.toast(res.line,3.4); else raidSay(res.line,3.4);
    applyConsequencesToWorld(); syncUseButton(); return;
   }
   const changed=JSON.stringify(storyState.side||{})!==before;
   if(changed){ if(survival&&survival.hud) survival.hud.toast(res.line,3.2); closeNpcDialogue(); applyConsequencesToWorld(); if(sideJobWhere()) applySideJobUse(); syncUseButton(); return; }
   if(survival&&survival.hud) survival.hud.toast(res.line,3);
   syncUseButton();
  });
  box.appendChild(b);
 });
 const close=document.createElement('button'); close.textContent='Walk away';
 bindDialogueTap(close,()=>{ closeNpcDialogue(); });
 box.appendChild(close); syncUseButton(); return true;
}
// ---- F15: discoveries, route weapon spawns, waking summary ---------------
function f15CandidateNow(){
 if(npcDialogueOpen||!state.survival) return null;
 const day = raidDayNow();
 let best = null, bestD = 3.6;
 for(const d of DISCOVERIES){
  if(f15IsFound(f15State, d.id)) continue;
  const dist = Math.hypot(player.x - d.x, player.y - d.y);
  if(dist < bestD){ best = { type: 'discovery', data: d }; bestD = dist; }
 }
 for(const sp of weaponSpawnsOpen(day)){
  if(f15WeaponTaken(f15State, sp.id)) continue;
  const dist = Math.hypot(player.x - sp.x, player.y - sp.y);
  if(dist < bestD){ best = { type: 'weapon', data: sp }; bestD = dist; }
 }
 return best;
}
function f15UseAction(){
 if(buildMode) return null;
 const c = f15CandidateNow();
 if(!c) return null;
 return { kind: 'story-f15', label: c.data.prompt };
}
function grantF15Reward(reward){
 for(const [k, v] of Object.entries(reward || {})){
  const n = Math.max(0, Math.round(Number(v) || 0));
  if(n) inventory[k] = (Number(inventory[k]) || 0) + n;
 }
 try{ saveInventory(); }catch(e){}
}
function applyF15Use(){
 if(npcDialogueOpen || !state.survival) return false;
 const c = f15CandidateNow(); if(!c) return false;
 const box = document.getElementById('npc-dialogue'); if(!box) return false;
 if(buildMode) exitBuildMode();
 if(survival && survival.hud && survival.hud.closeRadioCall) survival.hud.closeRadioCall();
 const isD = c.type === 'discovery';
 const data = c.data;
 const wName = isD ? '' : ((WEAPON_DEFS[data.weapon] && WEAPON_DEFS[data.weapon].label) || data.weapon).toLowerCase();
 npcDialogueOpen = true; box.className = 'open late-card'; box.textContent = '';
 const h = document.createElement('h2'); h.textContent = isD ? data.title : data.prompt.toUpperCase(); box.appendChild(h);
 const p = document.createElement('p'); p.textContent = isD ? data.line : (data.label + ' — nobody has claimed it. It still works.'); box.appendChild(p);
 const b = document.createElement('button'); b.type = 'button';
 b.textContent = isD ? ('Take it — ' + data.rewardLine) : ('Take the ' + wName);
 b.dataset.f15Take = data.id;
 bindDialogueTap(b, () => {
  if(isD){
   f15State = markFound(f15State, data.id).state;
   grantF15Reward(data.reward);
   noteLedger('f15:' + data.id, data.journal);
   persistStory();
   if(survival && survival.hud) survival.hud.toast(data.rewardLine, 3.4);
   closeNpcDialogue(); syncUseButton(); return;
  }
  f15State = markWeaponTaken(f15State, data.id).state;
  try{ if(weapons && weapons.addItem) weapons.addItem(data.weapon); }catch(e){}
  noteLedger('f15:' + data.id, 'Picked up the ' + wName + ' at ' + data.label + '.');
  persistStory();
  if(survival && survival.hud) survival.hud.toast('Took the ' + wName + '.', 3.2);
  closeNpcDialogue(); syncUseButton();
 });
 box.appendChild(b);
 const close = document.createElement('button'); close.type = 'button'; close.textContent = 'Leave it';
 bindDialogueTap(close, () => { closeNpcDialogue(); });
 box.appendChild(close);
 syncUseButton();
 return true;
}
// F15 waking summary: three lines (last night, today's ask, dark in X min).
// It rides on the dawn intro card with the report; it never touches the plate.
function wakingLinesNow(day, reportLines, day01){
 try{
  const a = helpModelNow();
  return wakingCard(day, { report: { lines: reportLines || [] }, todayAsk: a && a.line ? a.line : '', day01: Number(day01) || 0 }).waking;
 }catch(e){ return []; }
}
function missionOutcomeToken(mission){
 if(mission.id==='E4'){ if(storyState.hunterOutcome==='dead')return 'hunter-dead'; if(storyState.hunterOutcome==='escaped')return 'hunter-escaped'; return null; }
 // F3 (E5): the dead-hunter step ends at the week banner; its card says how the warning came.
 if(mission.id==='E5'){ if(storyState.hunterOutcome==='dead')return 'hunter-dead'; if(storyState.hunterOutcome==='escaped')return 'hunter-escaped'; return null; }
 if(mission.id==='E6')return (storyState.nathanReaction==='transmitter'&&!storyState.letterHanded)?'transmitter':null;
 if(mission.id==='E7')return storyState.councilPledge==='notice'?'council-notice':null;
 return null;
}
function missionComplete(mission, outcome, ledgerText){
 try{
  const res=completeMission({profile:survivalProfile,story:storyState,midLate:midLateArcs.getState()}, missionSet, mission.id, {outcome, day:raidDayNow(), ledger:ledgerText});
  if(!res||res.already)return res;
  survivalProfile.wallet=res.profile.wallet;
  survivalProfile.economy=res.profile.economy;
  try{ loadInventory(); }catch(e){}
  storyState=res.story;
  // F9: reward trust for Sam lands in the mid/late arc state (grantMissionReward).
  if(res.midLate){ try{ midLateArcs.load(res.midLate); }catch(e){} }
  persistStory();
  pendingMissionCard={mission:res.mission, row:res.row, outcome:outcome||null};
  try{ updateSurvivalHud(); }catch(e){}
  return res;
 }catch(e){ return null; }
}
function missionOnTransition(prevStage, prevHud, opts={}){
 if(!missionSet.length||!prevStage)return null;
 if(storyState.early===prevStage)return null;
 let mission=null;
 try{ mission=missionForStage(missionSet,'early',prevStage); }catch(e){ mission=null; }
 if(!mission)return null;
 if(Array.isArray(mission.stages)&&mission.stages.includes(storyState.early))return null;
 const ff=prevHud&&prevHud.failForward?prevHud.failForwardEntry:null;
 let ledger=opts.ledger||(ff&&ff.ledger?ff.ledger:null);
 // Fail-forward ledger: when the beat finished with a dead, hostile or missing
 // contact on its route, the player's own words record the thing they read.
 if(!ledger){
  try{
   const gone=(mission.failForward||[]).filter(f=>f.ledger&&f.contact&&npcGone(f.contact));
   if(gone.length)ledger=gone[gone.length-1].ledger;
  }catch(e){}
 }
 return missionComplete(mission, missionOutcomeToken(mission), ledger);
}
function missionCardBlocked(){
 if(state.mode!=='play')return true;
 if(!survival||!survival.hud)return true;
 if(storyCardOpen())return true;
 try{ if(survival.hud.isRadioCardOpen&&survival.hud.isRadioCardOpen())return true; }catch(e){}
 if(npcDialogueOpen)return true;
 if(document.body&&document.body.classList.contains('bb-panel-open'))return true;
 try{ if(document.querySelector('.overlay.open'))return true; }catch(e){}
 return false;
}
function tickMissionCard(){
 if(!pendingMissionCard||missionCardShowing)return;
 if(missionCardBlocked())return;
 const job=pendingMissionCard; pendingMissionCard=null;
 const mission=job.mission; const row=job.row;
 const nextM=mission.next?findMission(missionSet,mission.next):null;
 missionCardShowing=mission.id;
 try{
  survival.hud.missionCard({
   kicker:(mission.id||'MISSION')+' · COMPLETE',
   title:row.story.title||mission.title, line:row.story.line, reward:row,
   nextAsk:nextM&&nextM.ask?nextM.ask:null, nextLabel:nextM?('NEXT · '+nextM.id):'NEXT',
   continueLabel:'Continue', laterLabel:'Later',
   onContinue:()=>{ missionCardShowing=null; syncUseButton(); },
   onLater:()=>{ missionCardShowing=null; syncUseButton(); },
  });
  try{ f14Fire('mission-done'); }catch(e){}
 }catch(e){ missionCardShowing=null; pendingMissionCard=job; }
}
function journalModelNow(){ try{ return journalModel(missionSet, { ...missionCtx(), story:storyState, sam:samJournal(midLateArcs.getState()), consequences: consequencesNow(), side: sideStateInfo(), f15: f15JournalInfo(raidDayNow(), f15State) }); }catch(e){ return {active:null,recent:[],ledger:[],sam:null,consequences:[],side:null,day:raidDayNow()}; } }
function openJournal(){
 if(!journalUi)return false;
 try{ if(state.mode==='play')pauseGame(); }catch(e){}
 try{ if(riskUi&&riskUi.isOpen&&riskUi.isOpen())riskUi.hide(); }catch(e){}
 journalUi.open(journalModelNow());
 return true;
}
function storyPlateLine(){
 try{
  const mh=missionHudNow();
  if(EARLY_PLATE_STAGES.includes(storyState.early)){
   if(mh&&mh.plate)return mh.line;
   return storyObjective(storyState, starterCar.unlocked, raidDayNow())+earlyDistanceText();
  }
  if(mh&&mh.plate)return mh.line;
  return midLateObjective(midLateArcs.getState(), midLateWorldCtx())||'';
 }catch(e){ return ''; }
}
function storyPlateActive(){ return !!storyPlateLine(); }
// F1: the barricade beat is the last day-1 task before the radio call.
// F7: the Shepherd arrival night is the night the week deadline reaches zero.
function deadlineNightNow(){
 const s=storyState||{};
 if(s.weekExpired&&s.weekExpiredDay) return s.weekExpiredDay;
 if(s.hunterDeadline>0) return s.hunterDeadline;
 return 0;
}
// F7: what the player holds at dawn (wallet + crates), one short line.
function bankedLineNow(){
 try{
  const st=stockNow()||{};
  const parts=['wood','metal','cloth','parts','food','water','fuel','junk'].filter(k=>(Number(st[k])||0)>0).slice(0,4).map(k=>(Number(st[k])|0)+' '+k);
  return parts.length?('Banked: '+parts.join(' · ')+'.'):'';
 }catch(e){return '';}
}
// F7 D2: day 10 homestead card at dawn, shown once; free roam goes on.
function showHomesteadCard(){
 const hc=homesteadCard(Math.max(10,survivalDay),{shown:false});
 try{ if(survivalProfile&&survivalProfile.flags){survivalProfile.flags[HOMESTEAD_FLAG]=true; saveProfileNow();} }catch(e){}
 try{
  if(survival&&survival.hud){
   if(survival.hud.intro) survival.hud.intro({title:hc.title,lines:hc.lines,seconds:9});
   else if(survival.hud.toast) survival.hud.toast(hc.title+' — '+hc.lines[0],8);
  }
 }catch(e){}
 return hc;
}
function homeBarricaded(){
 try{
  const ops=(baseHouse&&baseHouse.getOpenings)?baseHouse.getOpenings():((baseHouse&&baseHouse.openings)||[]);
  if(ops.some(o=>o&&o.tier>0))return true;
 }catch(e){}
 try{
  const pieces=(base&&base.listPieces)?base.listPieces():[];
  let wall=false,door=false;
  for(const p of pieces){ if(!p||(p.hp!==undefined&&!(p.hp>0)))continue; if(p.type==='wall')wall=true; else if(p.type==='door')door=true; }
  return wall&&door;
 }catch(e){ return false; }
}
function survivalUseAction() {
  if (!state.survival || !survival) return { kind: null, label: 'Use' };
  const storyAct = earlyUseAction(); if (storyAct) return storyAct;
  const part = nearestCarPart(starterCar, player.x, player.y);
  if (part) return { kind: 'car-part', label: part.label, partId: part.id };
  const bp = nearestPickup(player.x, player.y, normalizePickupState(survivalProfile.flags && survivalProfile.flags.blueprints).taken);
  if (bp) return { kind: 'blueprint', label: 'Take ' + bp.name + ' blueprint', blueprintId: bp.id };
  const door = nearestDoorHere();
  if (door) return door;
  const buildingDoor = nearestBuildingDoorHere();
  if (buildingDoor && !buildingDoor.inside) return buildingDoor;
  if (survival.loot && survival.loot.nearby && survival.loot.nearby()) {
    const lootLabel = (survival.loot.promptText && survival.loot.promptText()) || 'Search';
    return { kind: 'search', label: lootLabel };
  }
  if (buildingDoor) return buildingDoor;
  if (nearIntactStashPiece()) {
    if (itemsTotal(storageState.backpack.items) > 0) return { kind: 'stash-deposit', label: 'Stash haul' };
    if (itemsTotal(crateBankItems(cratesForSite(storageState, storageSiteId()))) > 0) {
      return { kind: 'stash-withdraw', label: 'Take from crate' };
    }
  }
  const earlyStarter = starterUseAction();
  if (earlyStarter && earlyStarter.kind === 'install-car-part') return earlyStarter;
  const trunkAct = trunkUseAction();
  if (trunkAct) return trunkAct;
  // Starter sedan: Drive beside it, Park when stopped in it. A nearly
  // empty tank with a can in the haul refuels first, so the prompt
  // never strands the player in a dead car with fuel in hand.
  const starterAct = starterUseAction();
  if (starterAct) {
    const haulNow = survival.loot.inventory();
    if (starterCar.unlocked && (state.fuel || 0) <= 10 && (state.fuel || 0) < 100 && (haulNow.fuel || 0) > 0) {
      return { kind: 'refuel', label: 'Refuel' };
    }
    return starterAct;
  }
  if (survival.loot.nearby()) return { kind: 'search', label: 'Search' };
  if (canSleep({ dayProgress: dayProgressNow(), nearBed: !!nearBedPiece(false) })) {
    return { kind: 'sleep', label: 'Sleep until morning' };
  }
  const swarm = survival.swarm;
  if (swarm && swarm.active) {
    for (const e of swarm.enemies) {
      if (Math.hypot(e.x - player.x, e.y - player.y) < 2.6) return { kind: 'swing', label: 'Swing' };
    }
  }
  const raid = survival.nightRaid;
  if (raid && typeof raid.isActive === 'function' && raid.isActive() && typeof raid.listActors === 'function') {
    for (const a of raid.listActors()) {
      if (Math.hypot(a.x - player.x, a.y - player.y) < 2.6) return { kind: 'swing', label: 'Swing' };
    }
  }
  const haul = survival.loot.inventory();
  const bandages = (stockNow().cloth || 0) + (haul.cloth || 0);
  if (state.health < 100 && bandages > 0) return { kind: 'bandage', label: 'Bandage' };
  if (state.hunger < 70 && (haul.food || 0) > 0) return { kind: 'eat', label: 'Eat' };
  if (state.thirst < 70 && (haul.water || 0) > 0) return { kind: 'drink', label: 'Drink' };
  const motor = player.type === 'car' || player.type === 'pickup' || player.type === 'suv';
  if (motor && (state.fuel || 0) < 100 && (haul.fuel || 0) > 0) return { kind: 'refuel', label: 'Refuel' };
  if (nearIntactWorkbench()) {
    const upgrade = packUpgradeCost(nextPackUpgrade(storageState));
    if (upgrade && canAfford(upgrade.cost)) {
      return { kind: 'pack-upgrade', label: 'Upgrade pack · ' + upgrade.chitCost + ' chits' };
    }
    if ((stockNow().junk || 0) >= 3) return { kind: 'salvage', label: 'Salvage junk' };
  }
  if (WILD_CLAIMS && !inAnyBaseSite()) return { kind: 'claim', label: 'Claim wild lot' };
  return { kind: null, label: 'Use' };
}
function survivalConsume(kind) {
  if (!state.survival || !survival) return false;
  const loot = survival.loot;
  const haul = loot.inventory();
  const say = (text) => {
    toast(text, 2);
    if (survival.hud) survival.hud.toast(text, 2);
    sound('point');
  };
  if (kind === 'bandage') {
    if ((haul.cloth || 0) > 0) {
      loot.consume('cloth', 1);
    } else if ((stockNow().cloth || 0) > 0) {
      const paidBandage = payCost({ cloth: 1 });
      if (!paidBandage.ok) return false;
      if (!saveInventory()) { paidBandage.restore(); return false; }
    } else {
      return false;
    }
    state.health = Math.min(100, state.health + 25);
    playActionClip('BandageHeal');
    say('Bandaged +25 health');
    return true;
  }
  if (kind === 'eat' && (haul.food || 0) > 0) {
    loot.consume('food', 1);
    state.hunger = Math.min(100, state.hunger + 30);
    playActionClip('EatDrink');
    say('Ate food +30 hunger');
    return true;
  }
  if (kind === 'drink' && (haul.water || 0) > 0) {
    loot.consume('water', 1);
    playActionClip('EatDrink');
    state.thirst = Math.min(100, state.thirst + 35);
    say('Drank water +35 thirst');
    return true;
  }
  if (kind === 'refuel' && (haul.fuel || 0) > 0 && (state.fuel || 0) < 100) {
    loot.consume('fuel', 1);
    state.fuel = Math.min(100, (state.fuel || 0) + FUEL_CAN_GAIN);
    if (state.fuel > LOW_FUEL + 5) starterLowWarned = false;
    if (starterDriving || canEnterStarterCar(starterCar, player)) {
      starterCar = normalizeStarterCar({ ...starterCar, fuel: state.fuel });
      persistStarterCar();
    }
    say('Refueled +' + FUEL_CAN_GAIN);
    return true;
  }
  return false;
}
function syncUseButton() {
  if (!state.survival || !survival) return;
  const act = survivalUseAction();
  if (useBtn) {
    if (useBtn.textContent !== act.label) useBtn.textContent = act.label;
    const dis = !act.kind;
    if (useBtn.disabled !== dis) useBtn.disabled = dis;
  }
  const orb = document.getElementById('rsw-use');
  if (orb) {
    const talk = talkOrbLabel(act.kind);
    if (orb.textContent !== talk) orb.textContent = talk;
    orb.setAttribute('aria-label', act.label || 'Use or interact');
    orb.classList.toggle('rsw-on', talk === 'Talk');
  }
}
window.__rsw.survivalUseAction = survivalUseAction;
window.__rsw.buildingDoors = () => doorBook.all();
window.__rsw.lockpicks = () => lockpickTotal();
window.__rsw.buildingEntry = buildingEntry;
window.__rsw.groundingAudit = () => {
  const heightFn = (x, y) => groundHeight(x, y);
  const lamps = [];
  const cars = [];
  const buildings = [];
  try {
    if (worldDressing && worldDressing.group) {
      worldDressing.group.traverse((obj) => {
        if (!obj.isInstancedMesh || !/lamp-body/.test(obj.name || '')) return;
        const arr = obj.instanceMatrix && obj.instanceMatrix.array;
        if (!arr) return;
        for (let i = 0; i < obj.count && lamps.length < 40; i++) {
          const x = arr[i * 16 + 12];
          const baseY = arr[i * 16 + 13];
          const mapY = -arr[i * 16 + 14];
          const seat = lampGrounding(x, mapY, heightFn);
          lamps.push({ id: (obj.name || 'lamp') + ':' + i, kind: 'lamp', x, y: mapY, baseY, terrainY: seat.minY });
        }
      });
    }
    if (!lamps.length && worldDressing && typeof worldDressing.seatAudit === 'function') {
      lamps.push(...worldDressing.seatAudit(40));
    }
  } catch (e) {}
  try {
    if (parkedCarsGroup && parkedCarsGroup.visible !== false) {
      for (const copy of parkedCarsGroup.children.slice(0, 24)) {
        const seat = copy.userData && copy.userData.rswSeat;
        if (!seat) continue;
        const g = carGrounding(seat.x, seat.y, seat.heading || 0, heightFn);
        cars.push({
          id: copy.uuid, kind: 'car', x: seat.x, y: seat.y,
          baseY: copy.position.y - (seat.offset || 0), terrainY: g.seatY,
        });
      }
    }
  } catch (e) {}
  try {
    if (placement && typeof placement.seatAudit === 'function') {
      for (const rec of placement.seatAudit(24)) {
        if (cars.length >= 24) break;
        cars.push(rec);
      }
    }
  } catch (e) {}
  try {
    const trafficVisible = !state.survival && trafficCars.length;
    for (const car of trafficVisible ? trafficCars.slice(0, 12) : []) {
      if (!car || !car.obj) continue;
      const heading = Math.atan2(car.dx || 0, car.dy || 1);
      const g = carGrounding(car.x, car.y, heading, heightFn);
      cars.push({
        id: car.obj.uuid, kind: 'car', x: car.x, y: car.y,
        baseY: car.obj.position.y - 0.02, terrainY: g.seatY,
      });
    }
  } catch (e) {}
  try {
    if (layoutVisual && typeof layoutVisual.seatAudit === 'function') {
      buildings.push(...layoutVisual.seatAudit(40));
    } else {
      const corridor = window.__rsw.layoutCorridor;
      const placements = corridor && Array.isArray(corridor.placements) ? corridor.placements : [];
      for (const p of placements.slice(0, 40)) {
        if (!p || !Array.isArray(p.anchor)) continue;
        const hw = (p.footprint && p.footprint[0] ? p.footprint[0] : 8) / 2;
        const hd = (p.footprint && p.footprint[1] ? p.footprint[1] : 8) / 2;
        const g = buildingGrounding(
          [[p.anchor[0] - hw, p.anchor[1] - hd], [p.anchor[0] + hw, p.anchor[1] - hd],
            [p.anchor[0] + hw, p.anchor[1] + hd], [p.anchor[0] - hw, p.anchor[1] + hd]],
          heightFn,
        );
        buildings.push({
          id: p.id, kind: 'building', x: p.anchor[0], y: p.anchor[1],
          baseY: g.seatY, terrainY: g.minY, skirtDepth: g.skirtDepth,
        });
      }
    }
  } catch (e) {}
  return { lamps, cars, buildings, tolerance: FLOAT_TOLERANCE_M };
};
window.__rsw.storage = () => serializeStorageWiring(storageState);
window.__rsw.storageUseHere = storageUseHere;
window.__rsw.survivalConsume = survivalConsume;

// The survival HUD changes slowly: 5 updates a second is enough and keeps DOM
// writes off the render path.
function updateSurvivalHud() {
  if (!survival) return;
  const now = performance.now();
  if (now - lastSurvivalHudAt < 200) return;
  lastSurvivalHudAt = now;
  tickMissionCard();
  const hud = survival.hud;
  const day01 = Math.max(0, Math.min(1, survival.cycle / dayLengthFor(raidDayNow())));
  hud.setDay(survivalDay);
  hud.setClockText(dayClockText(day01));
  hud.setPhase(day01 >= SWARM_NIGHT_AT ? 'night' : survival.night.getPhase());
  hud.setNeeds({ health: state.health, stamina: state.stamina,
                 hunger: state.hunger, thirst: state.thirst });
  const haul = survival.loot.inventory();
  const stock = stockNow();
  hud.setHaul({
    wood: stock.wood || 0,
    metal: stock.metal || 0,
    meds: (stock.cloth || 0) + (haul.cloth || 0),
    food: haul.food || 0,
    water: haul.water || 0,
    fuel: Math.round(state.fuel || 0),
    parts: haul.parts || 0,
  });
  if (typeof hud.setHaulRisk === 'function') hud.setHaulRisk(haulAtRisk({ haul }));
  // F6: yard status while the player stands on the claimed lot.
  if (typeof hud.setYard === 'function') {
    let yardText = '';
    try {
      if (base && baseBuildUi && baseBuildUi.playerAtClaimedLot && baseBuildUi.playerAtClaimedLot()) {
        const hi = baseHouse && baseHouse.getUIInfo ? baseHouse.getUIInfo() : null;
        yardText = yardStatus({ pieces: base.listPieces(), openings: hi && hi.openings }).text;
      }
    } catch (e) { yardText = ''; }
    hud.setYard(yardText);
  }
  const sh = storageHud(
    { ...storageState, backpack: { ...storageState.backpack, items: { ...storageState.backpack.items, ...haul } } },
    storageSiteId());
  hud.setStorage(sh.line + ' · ' + sh.encumbrance.label, sh.cue);
  const step = survival.objectives.current();
  const swarm = survival.swarm;
  const night = swarm && swarm.active;
  const guide = survival.guide;
  const guideOn = !!(guide && !guide.isDone());
  const guideOwns = !!(guide && guide.ownsObjective());
  const raidLine = survival.nightRaid && typeof survival.nightRaid.hudLine === 'function'
    ? survival.nightRaid.hudLine() : '';
  // F14: chase cue when a raider starts hunting; mission-open when the live mission changes.
  try {
    if (raidLine !== f14LastRaidLine) { f14LastRaidLine = raidLine; if (/spotted you/i.test(raidLine || '')) f14Fire('chase'); }
  } catch (e) {}
  let objText, objSub = '';
  const mh = missionHudNow();
  try {
    const f14Key = (!(swarm && swarm.active) && mh && mh.plate && storyPlateLine()) ? (mh.id + '|' + (mh.stepId || '')) : null;
    if (f14Key !== f14LastMissionKey) { f14LastMissionKey = f14Key; if (f14Key) f14Fire('mission-open'); }
  } catch (e) {}
  if (helpObjectiveHold && performance.now() > helpObjectiveHoldUntil) helpObjectiveHold = '';
  if (raidLine) objText = raidLine;
  else if (helpObjectiveHold) objText = helpObjectiveHold;
  else if (raidObjectiveHold) objText = raidObjectiveHold;
  else if (!night && mh && mh.plate && storyPlateLine()) { objText = mh.ask; objSub = mh.stepText; }
  else if (guideOn && !guide.hintOnly()) objText = guide.currentText();
  else if (!night && ['early-done'].includes(storyState.early) && storyObjective(storyState, starterCar.unlocked, raidDayNow())) objText = storyObjective(storyState, starterCar.unlocked, raidDayNow()) + earlyDistanceText();
  else if (!starterCar.unlocked && !night) objText = carPartGuideLine(starterCar);
  else if (!night && storyObjective(storyState, starterCar.unlocked, raidDayNow())) objText = storyObjective(storyState, starterCar.unlocked, raidDayNow());
  else if (guideOwns) objText = night ? nightObjectiveText(swarm)
                                      : 'Survive the swarm — build and hold';
  else objText = step ? step.text
    : (night ? nightObjectiveText(swarm)
             : 'Survive the swarm — build and hold');
  hud.setObjective(objText, objSub);
}

function nightObjectiveText(swarm) {
  const p = nightProfile(raidDayNow());
  if (p.hollowCap === 0) return 'Night ' + p.night + ' — quiet. Sleep or stay up.';
  return 'Survive the night — ' + (swarm ? swarm.enemies.length : 0) + ' Hallows';
}
function tickWeather(dt) {
  if (!weather) return;
  try {
    const progress = atmoForce.progress !== null ? atmoForce.progress
      : state.survival && survival && survival.night
        ? survival.night.getProgress()
        : [0, 0.25, 0.5, 0.75, 1][todIdx] ?? 0.25;
    weatherState = weather.update(state.mode === 'play' ? dt : 0,
      { day: survivalDay, progress });
    // Forced weather must drive the fog distances too (was overwritten by
    // the seeded state); time-of-day base fog comes from composeGrade.
    const shown = atmoForcedWeather() || weatherState;
    // Atmosphere S1: composeGrade() now blends the weather rows (fog, sun,
    // exposure) itself, so the old fog/sun applier would scale twice. Keep
    // the seam and call it only before the variant look has written.
    if (weatherApplier && !atmoLastLook) weatherApplier.apply(shown);
  } catch (e) { /* weather is atmosphere, never a requirement */ }
}

function tickUi(dt) {
  tickWeather(dt);
  if (state.messageTimer > 0) {
    state.messageTimer -= dt;
    if (state.messageTimer <= 0) toastEl.style.opacity = '0';
  }
  rollSound(dt);
}

let audio = null; // persistent graph, built once on the first Play tap
const audioPrefs0 = loadAudioPrefs();
let muted = !!audioPrefs0.muted;
let gameAudio = null;
let walkPhase = 0, walkTick = 0; // footstep phase, half a Walk clip cycle per step
let bikePhase = 0, bikeTick = 0; // crank radians accumulated for chain clicks
const surfaceSampler = createSurfaceSampler(); // road centreline -> asphalt/gravel/grass

function playerIndoor() {
  try {
    if (interiors && typeof interiors.interiorAt === 'function'
        && interiors.interiorAt(player.x, player.y)) return true;
  } catch (e) { /* optional */ }
  try {
    if (baseHouse && typeof baseHouse.worldDoor === 'function') {
      const d = baseHouse.worldDoor();
      const open = typeof baseHouse.isDoorOpen === 'function' ? baseHouse.isDoorOpen() : false;
      if (d && open && Math.hypot(player.x - d.x, player.y - d.y) < 5.2) return true;
    }
  } catch (e) { /* optional */ }
  return false;
}

function paintAudioUi() {
  const mb = document.getElementById('mute-btn');
  if (mb) {
    mb.textContent = muted ? 'Sound: off' : 'Sound: on';
    mb.setAttribute('aria-pressed', String(muted));
  }
  const sl = document.getElementById('vol-slider');
  if (sl) sl.value = String(Math.round((gameAudio ? gameAudio.volume() : audioPrefs0.volume) * 100));
  const ms = document.getElementById('music-slider');
  if (ms) ms.value = String(Math.round((gameAudio ? gameAudio.musicVolume() : audioPrefs0.music) * 100));
}

function ensureGameAudio() {
  if (gameAudio) return gameAudio;
  try {
    gameAudio = createGameAudio({ seed: survivalProfile.seed });
    gameAudio.bindLifecycle();
    // F14: the moment the first tap unlocks audio, flush the cues queued before it.
    if (typeof gameAudio.onUnlock === 'function') {
      gameAudio.onUnlock(() => { try { f14SyncUnlock(); } catch (e) { /* optional */ } });
    }
    if (window.__rsw) {
      window.__rsw.gameAudio = () => gameAudio.graphState();
      window.__rsw.gameAudioPlay = (kind, opt) => gameAudio.play(kind, opt || {});
      window.__rsw.audioCtx = null;
    }
  } catch (e) { gameAudio = null; }
  return gameAudio;
}

// Sound is a bonus, never a requirement: every call is guarded, and the audio
// context is created on the Play tap (startRun) so iOS lets it run. Buses
// (sfx / ambience / ui) feed a limited master so phone speakers stay clean.
function initAudio() {
  try {
    const engine = ensureGameAudio();
    if (!engine) return;
    engine.unlock();
    if (window.__rsw) window.__rsw.audioCtx = engine.ctx;
    if (audio) {
      engine.resume();
      return;
    }
    if (!engine.ready || !engine.ctx) return;
    audio = { ctx: engine.ctx, master: engine.masterBus() };
    engine.loadFoley();
    engine.resume();
    paintAudioUi();
  } catch (e) {
    audio = null;
  }
}

function toggleMute() {
  const engine = ensureGameAudio();
  muted = engine ? engine.toggleMute() : !muted;
  try { if (buildSfx) buildSfx.setEnabled(!muted); } catch (e) {}
  paintAudioUi();
  try { toast(muted ? 'Sound off (M)' : 'Sound on (M)', 1.2); } catch (e) {}
}

function setAudioVolume(value) {
  const engine = ensureGameAudio();
  if (engine) engine.setVolume(Number(value) / 100);
  paintAudioUi();
}

function setMusicVolume(value) {
  const engine = ensureGameAudio();
  if (engine) engine.setMusicVolume(Number(value) / 100);
  paintAudioUi();
}
try { ensureGameAudio(); paintAudioUi(); } catch (e) { /* audio stays optional */ }

// Per-frame recorded soundscape. Synth loops are gone: missing MP3s stay silent.
function rollSound(dt) {
  if (!gameAudio || !gameAudio.ready) return;
  try { if (typeof f14SyncUnlock === 'function') f14SyncUnlock(); } catch (e) {}
  try {
    const ctx = gameAudio.ctx;
    const play = state.mode === 'play' && ctx && ctx.state === 'running';
    const grounded = trick.air <= 0.0001;
    const v = player.v, type = player.type;
    const indoor = playerIndoor();
    const surface = surfaceSampler.sample(player.x, player.y).surface;
    surfaceSampler.setRoads(roadPaintSpecs);
    let hollowDist = Infinity, hollowCount = 0;
    const swarm = survival && survival.swarm;
    if (swarm && swarm.enemies && swarm.enemies.length) {
      hollowCount = swarm.enemies.length;
      for (const e of swarm.enemies) {
        const d = Math.hypot(e.x - player.x, e.y - player.y);
        if (d < hollowDist) hollowDist = d;
      }
    }
    const day01 = (state.survival && survival && survival.night && survival.night.getProgress)
      ? survival.night.getProgress() : 0.25;
    const isCar = type === 'car' || type === 'pickup' || type === 'suv' || type === 'atv';
    let trafficDist = Infinity, trafficSpeed = 0, trafficHorn = false;
    if (play && !state.survival) {
      for (const c of trafficCars) {
        const d = Math.hypot(c.x - player.x, c.y - player.y);
        if (d < trafficDist) { trafficDist = d; trafficSpeed = c.speed || 0; }
      }
      trafficHorn = trafficDist < 8 && trafficSpeed > 0.35 && trafficSpeed < 2.4;
    }
    const carMaxV = (VEH[player.vehType || type] && VEH[player.vehType || type].maxV) || 22;
    gameAudio.update(dt, {
      playing: play, muted, indoor, speed: v, surface,
      rolling: play && (type === 'skate' || type === 'longboard') && grounded && !grind && v > 0.2,
      grinding: !!grind, searching: !!(state.survival && survival && survival.loot
        && survival.loot.isSearching && survival.loot.isSearching()),
      driving: play && isCar,
      carMaxV, gas: !!input.gas,
      ridingBike: play && type === 'bike' && grounded && v > 0.2,
      onFoot: type === 'walk',
      trafficDist, trafficSpeed, trafficHorn,
      health01: Math.max(0, Math.min(1, (state.health || 100) / 100)),
      hollowDist, hollowCount,
      progress: day01, tod: window.__rsw.timeOfDay || '',
      survival: !!state.survival,
      dread: atmoDreadOut ? atmoDreadOut.dread : 0,
      weatherWind: weatherState ? weatherState.windBoost : 0,
      rain: weatherState ? weatherState.rainRate : 0,
      cardOpen: !!(document.body && document.body.classList.contains('card-open')),
      cueDuck: performance.now() < f14CueDuckUntil,
    });
    if (play && type === 'walk' && grounded) {
      const wv = Math.abs(player.v);
      const active = wv > 0.12 || !!input.gas;
      const ts = active ? clamp(Math.max(wv, input.gas ? 1.05 : 0.95) / 0.79, 1.15, 2.67) : 0;
      if (ts > 0) {
        walkPhase += Math.PI * ts * (dt || 0);
        const slot = Math.floor(walkPhase / Math.PI);
        if (slot > walkTick) {
          walkTick = slot;
          gameAudio.play('footstep', { surface, indoor, speed: wv, slot });
          if (comicVfx) {
            comicVfx.footstep(player.x, groundHeight(player.x, player.y) + 0.04, -player.y,
              0.55 + 0.45 * clamp(wv / 2.1, 0, 1));
          }
        }
      }
    }
    if (play && type === 'bike' && grounded) {
      const cad = Math.max(v, input.gas ? 1.6 : 0) / 0.34 * 0.6;
      bikePhase += cad * (dt || 0);
      const slot = Math.floor(bikePhase / Math.PI);
      if (slot > bikeTick) {
        bikeTick = slot;
        if (cad > 0.8) gameAudio.play('bike-chain');
      }
    }
  } catch (e) {
    // silent
  }
}

// Phase D tail (§5): build-mode feedback kinds, logged for headless probes
// (hook invocation is recorded even when no audio device is available).
const buildSoundLog = [];
// ---- F14: sound that carries information ----------------------------------
// One event map (web/f14_sound.js) -> one gate -> one cue player.
const f14Gate = createEventGate(() => performance.now());
const f14SoundLog = [];
const f14HapticLog = [];
let f14CueDuckUntil = 0;
let f14LastMissionKey = null;
let f14LastRaidLine = null;
function f14LogEntry(entry) {
  f14SoundLog.push(entry);
  if (f14SoundLog.length > 80) f14SoundLog.shift();
}
function f14PlayClip(key, extra) {
  const ev = eventFor(key);
  if (!ev) return false;
  const cardOpen = !!(document.body && document.body.classList.contains('card-open'));
  const spec = playbackSpec(key, { phone: true, cardOpen });
  let played = false, clip = ev.clip;
  try {
    if (gameAudio && typeof gameAudio.playCue === 'function') {
      const r = gameAudio.playCue(spec, key);
      if (r && r.played) { played = true; clip = r.file || clip; }
    }
  } catch (e) { /* audio stays optional */ }
  f14LogEntry({
    event: key, t: Math.round((performance.now() / 1000) * 100) / 100, clip, bus: ev.bus,
    gainDb: cueGainDb(key, { phone: true }), priority: ev.priority, ducked: cardOpen,
    played, reason: (extra && extra.reason) || 'ok',
  });
  return played;
}
function f14FoleyReady() {
  try {
    const f = gameAudio && gameAudio.foley ? gameAudio.foley() : null;
    return !!(f && (f.ready || !f.started));
  } catch (e) { return true; }
}
function f14PlayFlushed(keys, tries) {
  if (!keys || !keys.length) return;
  if (!f14FoleyReady() && tries < 24) {
    setTimeout(() => { try { f14PlayFlushed(keys, tries + 1); } catch (e) { /* optional */ } }, 125);
    return;
  }
  for (const k of keys) { f14PlayClip(k, { reason: 'flushed-after-unlock' }); }
}
function f14SyncUnlock() {
  try {
    if (!gameAudio || f14Gate.isUnlocked()) return false;
    const gs = gameAudio.graphState ? gameAudio.graphState() : null;
    if (gs && gs.unlocked) {
      const n0 = f14Gate.log().length;
      const flushed = f14Gate.unlock(performance.now());
      const missed = f14Gate.log().slice(n0).filter((e) => !e.play);
      // The foley pack starts decoding at the unlock tap; play the flushed cues
      // once the buffers are ready (bounded wait) so they are heard, not dropped.
      f14PlayFlushed(flushed, 0);
      for (const e of missed) {
        const ev = eventFor(e.event) || {};
        f14LogEntry({
          event: e.event, t: Math.round((e.t / 1000) * 100) / 100, clip: ev.clip || '', bus: ev.bus || '',
          gainDb: eventFor(e.event) ? cueGainDb(e.event, { phone: true }) : null, priority: ev.priority || 0,
          ducked: false, played: false, reason: e.reason || 'locked-expired',
        });
      }
      return true;
    }
  } catch (e) { /* optional */ }
  return false;
}
function f14Fire(key) {
  if (!eventFor(key)) return { play: false, reason: 'unknown' };
  const t = performance.now();
  f14SyncUnlock();
  const rec = f14Gate.request(key, t);
  if (rec && rec.play) {
    if (isImportant(key)) f14CueDuckUntil = t + PRIORITY_DUCK_MS;
    f14PlayClip(key, { reason: rec.reason });
  } else if (rec) {
    const ev = eventFor(key);
    const cardOpen = !!(document.body && document.body.classList.contains('card-open'));
    f14LogEntry({
      event: key, t: Math.round((t / 1000) * 100) / 100, clip: ev ? ev.clip : '', bus: ev ? ev.bus : '',
      gainDb: ev ? cueGainDb(key, { phone: true }) : null, priority: ev ? ev.priority : 0,
      ducked: cardOpen, played: false, reason: rec.reason,
    });
  }
  return rec;
}
// F14 haptics: hit (taken or landed) and breach, behind the F12 Options switch.
function f14Haptic(kind) {
  const on = !!(f12Options && f12Options.haptics === true);
  const pat = hapticFor(kind, on);
  let fired = false;
  try { if (pat) fired = !!haptic(pat, { haptics: on }); } catch (e) { fired = false; }
  f14HapticLog.push({ kind, t: Math.round((performance.now() / 1000) * 100) / 100, on, pattern: pat, fired });
  if (f14HapticLog.length > 60) f14HapticLog.shift();
  return { kind, on, pattern: pat, fired };
}
function f14AudioState() {
  const cardOpen = !!(document.body && document.body.classList.contains('card-open'));
  const cueDuck = performance.now() < f14CueDuckUntil;
  let gs = null, eng = null;
  try { gs = gameAudio && gameAudio.graphState ? gameAudio.graphState() : null; } catch (e) {}
  try { eng = gameAudio && gameAudio.mixState ? gameAudio.mixState() : null; } catch (e) {}
  return {
    locked: !(gs && gs.unlocked), unlocked: f14Gate.isUnlocked(), ctxState: gs ? gs.ctxState : 'none',
    cardOpen, cueDuck, cueDuckMsLeft: Math.max(0, Math.round(f14CueDuckUntil - performance.now())),
    ambienceDb: eng ? eng.ambienceDb : f14MixState({ cardOpen, importantCue: cueDuck }).ambience,
    musicDb: eng ? eng.musicDb : f14MixState({ cardOpen, importantCue: cueDuck }).music,
    masterDb: eng ? eng.masterDb : f14MixState({ cardOpen, importantCue: cueDuck }).master,
    mix: eng, planned: f14MixState({ cardOpen, importantCue: cueDuck }),
    queued: f14Gate.queued().length, muted: !!(gs && gs.muted),
    playing: !!(gs && gs.ctxState === 'running'),
  };
}
try {
  if (typeof window !== 'undefined' && window.__rsw) {
    window.__rsw.soundLog = () => f14SoundLog.slice();
    window.__rsw.hapticsLog = () => f14HapticLog.slice();
    window.__rsw.audioState = () => f14AudioState();
    window.__rsw.f14Fire = (key) => { f14Fire(key); return f14SoundLog[f14SoundLog.length - 1] || null; };
    window.__rsw.hapticEvent = (kind) => f14Haptic(kind);
    window.__rsw.f14Events = () => EVENT_KEYS.slice();
  }
} catch (e) { /* optional */ }

function sound(kind, opt) {
  if (kind.startsWith('build-')) {
    buildSoundLog.push(kind);
    if (buildSoundLog.length > 50) buildSoundLog.shift();
    window.__rsw.buildSoundLog = buildSoundLog;
  }
  if (!gameAudio) return;
  try { gameAudio.play(kind, opt || {}); } catch (e) { /* audio is optional */ }
}

function startRun(timed, survivalMode) {
  if (state.mode === 'loading') return;
  if (buildMode) exitBuildMode();
  clearTransientOverlays();
  if (state.mode === 'play' || state.mode === 'paused' || state.mode === 'over') rememberBest();
  const isSurvival = survivalMode === true && !!survival;
  // Do not bank a survival result as a free-skate best, and do not bank a run
  // that is restarting in survival. overSurvival is read before it is cleared.
  if (!isSurvival && !overSurvival &&
      (state.mode === 'play' || state.mode === 'paused' || state.mode === 'over')) rememberBest();
  overSurvival = false;
  if (photoMode) setPhotoMode(false);
  state.survival = isSurvival;
  document.body.classList.toggle('survival-mode', isSurvival);
  initAudio();
  // Intro staging per run: wheels first, wind after, radio seconds later.
  if (audio && audio.layers) audio.layers.resetIntro();
  state.mode = 'play';
  state.timed = isSurvival ? false : timed !== false;
  state.best = loadBestBucket(bestBucket());
  chalSyncScore(); // bank the previous run's score as the First Blood best before the reset
  state.time = isSurvival ? 0 : RUN_SECONDS;
  state.score = 0;
  state.combo = 0;
  state.comboTimer = 0;
  state.spots = new Set();
  state.messageTimer = 0;
  state.trickLog = [];
  state.trickBuckets = {};
  // Slice 5: a death re-enter wakes with the death needs (half health,
  // capped hunger/thirst), never the fresh-run refill. peekDeathRespawn is
  // day-checked, so a stale record from another day cannot apply.
  const deathRespawn = isSurvival ? peekDeathRespawn() : null;
  state.health = deathRespawn ? deathRespawn.needs.health : 100;
  // F4a: a new run always starts up, not down.
  playerDownT = 0; playerDownFired = false; lastHitEdge = null; lastHurt = null;
  if (survival && survival.hud && survival.hud.setDown) survival.hud.setDown(null);
  if (graphicBlack && graphicBlack.setDead) graphicBlack.setDead(false);
  state.stamina = deathRespawn ? deathRespawn.needs.stamina : 100;
  state.hunger = deathRespawn ? deathRespawn.needs.hunger : 80;
  state.thirst = deathRespawn ? deathRespawn.needs.thirst : 80;
  // Survival fuel is the starter sedan's persisted tank, not a refill.
  if (starterDriving) parkStarterCarHere();
  state.fuel = isSurvival ? starterCar.fuel : 60;
  starterLowWarned = isLowFuel(state.fuel);
  state.needWarned = false;
  state.launchBoost = 0;
  gasWas = false;
  clearMotionState();
  for (const k of Object.keys(rigs)) resetRigTimers(rigs[k]);
  if (social) social.clear(); // drop old bubbles/holds before the new run
  grind = null;
  manual = null;
  resetChallenges();
  leaveCompare(); // restore-then-respawn: placePlayer below wins on a restart
  placePlayer();
  if (deathRespawn) {
    // Wake at the claimed base (or 1295), not where death found you — and
    // not in the car: it stayed parked where it stopped.
    player.x = deathRespawn.respawn.x;
    player.y = deathRespawn.respawn.y;
    player.h = deathRespawn.respawn.h;
    player.z = groundHeight(player.x, player.y);
    player.v = 0;
  }
  // Title frames leave the chase lens at the town entrance. Free skate then
  // teleports downtown; without a snap the 0.62 m/frame clamp crawls the
  // camera across town and the view reads as a crash.
  snapChaseCamera();
  titleScreen.classList.remove('open');
  pauseScreen.classList.remove('open');
  overScreen.classList.remove('open');
  pauseBtn.hidden = false;
  const curVeh = player.vehType || player.type || 'skate';
  // Survival start: keep an already-allowed vehicle (no downgrade when the
  // day advances or on same-day death re-enter) and keep on foot (walk): it
  // is always allowed there. A locked ride falls back to the skate. state.survival
  // is already set, so the gate reads today's day. Timed/free keep the selected mode.
  setVeh(deathRespawn
    ? (curVeh === 'walk' ? 'walk' : 'skate')
    : isSurvival
      ? ((curVeh === 'walk' || !survivalVehBlock(curVeh)) ? curVeh : 'skate')
      : curVeh);
  if (isSurvival) { startSurvivalMode(deathRespawn); syncSurvivalVisualTod(true); }
  else {
    // Capture the chosen free-skate time before stopping survival. Pass false
    // so stopSurvivalMode() does not apply Noon first: applying Golden/Dusk
    // twice would rebuild the PMREM environment twice for no reason.
    const wantedTod = TOD_ORDER[todIdx] || 'Noon';
    stopSurvivalMode(false);
    survivalVisualPhase = '';
    // Leaving survival: restore the chosen free-skate time of day.
    applyTimeOfDay(wantedTod, true);
  }
  updateHud();
  if (titleBest) paintBest();
  if (hint) {
    hint.textContent = isSurvival
      ? 'Move with arrows/WASD or controller · G/B on foot · E/X use · Q/RT attack · P/Menu pause'
      : state.timed
        ? 'Space to ollie, hold ↓ manual (bike: hold ↑ wheelie), G walks on foot, P to pause, V to wave, C photo spots'
        : 'Free skate: no clock. G walks on foot. Hold ↓ manual / ↑ wheelie. P pauses, V waves, C photo spots.';
    hint.style.opacity = '0.85';
    setTimeout(() => { if (hint) hint.style.opacity = '0'; }, 7000);
  }
  if (isSurvival) {
    if (!(survival.guide && survival.guide.isActive())) {
      // F16: a held save notice (or one on screen) keeps the toast slot; the
      // onboarding line queues behind it instead of replacing it.
      if (f16NoticesOpen()) f16QueueNotice('Scavenge, build, survive the night swarm.');
      else survival.hud.toast('Scavenge, build, survive the night swarm.', 4);
    }
  } else toast(state.timed ? 'Two minutes: go!' : 'Free skate: go!', 1.8);
  sound('start');
}

// Survival start: the HUD, the loot nodes and the day clock come on together.
function startSurvivalMode(deathRespawn = null) {
  if (!survival) return;
  if (useBtn) useBtn.style.display = '';
  setPedestriansHidden(true);
  survival.lastObjective = -1;
  lastGoalKey = '';
  // Slice 5: a death re-enter keeps the clock where death found it; only a
  // fresh survival entry starts at dawn.
  survival.cycle = deathRespawn ? deathRespawn.cycleSeconds : 0;
  survival.banked = 0;
  if (survival.swarm) survival.swarm.clear();
  if (survival.nightRaid) survival.nightRaid.clear();
  raidEndedAtDawn = false;
  setRaidWarningUi(false);
  survival.loot.reset();
  if (lootDirector && lootDirectorReady) {
    try {
      const d = loadSurvivalStore().day;
      if (lootDirector.getDay && lootDirector.getDay() !== d && lootDirector.onDawn) lootDirector.onDawn(d);
      if (survival.loot.refreshPlaces) survival.loot.refreshPlaces();
    } catch (e) {}
  }
  if (survival.loot.refreshGround) survival.loot.refreshGround(); // seat on the final ground/road surface
  doorBook = createDoorBook(survivalProfile.seed);
  setLockpickTotal((survivalProfile.flags && survivalProfile.flags.lockpicks) || 0);
  hideLockpickHud();
  try { reseatInteriorLoot(); } catch (e) { /* doors/loot reseat is best effort */ }
  // Backpack persists across runs/death: mirror it back into the haul
  // (reset above cleared it) and reconcile crates with intact stashes.
  mirrorBackpackToLoot();
  syncStorageCrates();
  lastHaulSeen = survival.loot.inventory(); // re-baseline haul deltas
  survival.loot.group.visible = true;
  survival.objectives.reset();
  // Restore banked objective progress by replaying the public update API at
  // each completed step's centre (OBJECTIVES_DAYGATING_SPEC §2.3; no
  // objectives.js edit needed). Callbacks muted via objMuted so the replay
  // fires no toasts/objective-line churn; lastObjective presets to the
  // restored index so the first live update does not re-toast the hint.
  {
    const want = Math.max(0, Math.min(SURVIVAL_STEPS.length, loadSurvivalStore().objIndex || 0));
    survival.objMuted = true;
    for (let k = 0; k < want; k++)
      survival.objectives.update(0, { x: SURVIVAL_STEPS[k].x, y: SURVIVAL_STEPS[k].y });
    survival.objMuted = false;
    survival.lastObjective = survival.objectives.stepIndex();
  }
  survival.night.setProgress(deathRespawn ? deathRespawn.progress : 0);
  survival.night.update(0, player.x, player.y);
  // Adopt the persisted day; a probe can set it before the run.
  survivalDay = raidDayNow();
  if (window.__rsw) window.__rsw.survivalDay = survivalDay;
  weaponUseWas = false;
  if (weapons) {
    weapons.resetRun();
    weapons.spawnLoot(survival.lootPlaces || [], { spawn: survival.spawn, day: survivalDay });
  }
  state.boardBuffDay = Number(survivalProfile.flags && survivalProfile.flags.comfortBuffDay) || 0;
  // Phase E2 T2: day-locked respawn — re-apply today's emptied nodes after
  // the reset above. Stored day ahead (reload race) is adopted; stored day
  // behind (probe jump) refills and clears the lock (spec §1.1/§4).
  const storedSurv = loadSurvivalStore();
  if (storedSurv.day > survivalDay) {
    survivalDay = storedSurv.day;
    if (window.__rsw) window.__rsw.survivalDay = survivalDay;
  }
  if (storedSurv.day === survivalDay) {
    if (storedSurv.emptied.length) survival.loot.load({ inventory: survival.loot.inventory(), empty: storedSurv.emptied });
  } else {
    saveSurvivalStore({ day: survivalDay, emptied: [] });
  }
  hideRaidBanner();
  syncVehButtons(); // E3b: dim vehicles locked at today's day (finalized above)
  // Re-check the active vehicle now that day + restored objectives are final
  // (startRun's setVeh read the pre-restore in-memory index; the save-on-change
  // invariant makes them agree except after probe/store edits).
  if (survivalVehBlock(player.vehType || 'skate')) setVeh('skate');
  // E3a §§1.1-1.2: the store is authoritative for last night's report. A
  // report FOR today (raid already resolved today — e.g. on a death at
  // p>=0.75, then same-day re-enter) counts as resolved for the rest of
  // today so tonightfall never resolves the same raid twice; a past
  // night's report is consumed (shown once, below) and today starts fresh.
  const storedReport = storedSurv.lastReport || sanitizeSurvivalReport(lastRaidReport);
  const reportDue = !!storedReport && (storedReport.day < survivalDay
    || (storedReport.day === survivalDay && storedReport.reason !== 'death' && storedReport.reason !== 'died'));
  raidAutoResolved = (!!storedReport && storedReport.day === survivalDay)
    || !!(deathRespawn && deathRespawn.raidResolvedTonight);
  raidGoldenWarned = false;
  raidDuskWarned = false;
  raidObjectiveHold = '';
  helpObjectiveHold = '';
  helpObjectiveHoldUntil = 0;
  if (survivalDay < 3) night3Event.reset();
  clearNight3Figure();
  const hud = survival.hud;
  hud.show();
  if (profileLoadErrors.length) {
    for (const e of profileLoadErrors.slice(0, 2)) {
      if (e && e.message) f16QueueNotice(String(e.message));
    }
    profileLoadErrors = [];
  }
  if (profileMigrated) {
    profileMigrated = false;
    f16QueueNotice('Save updated to the new format.');
  }
  hud.setDay(survivalDay);
  hud.setClockText(deathRespawn ? dayClockText(deathRespawn.progress) : '06:00');
  hud.setPhase(deathRespawn
    ? (deathRespawn.progress >= SWARM_NIGHT_AT ? 'night' : survival.night.getPhase())
    : 'Dawn');
  hud.setNeeds({ health: state.health, stamina: state.stamina,
                 hunger: state.hunger, thirst: state.thirst });
  {
    const stock = stockNow();
    const pack = storageState.backpack.items;
    hud.setHaul({ wood: stock.wood || 0, metal: stock.metal || 0,
                  meds: (stock.cloth || 0) + (pack.cloth || 0),
                  food: pack.food || 0, water: pack.water || 0,
                  fuel: Math.round(state.fuel || 0), parts: pack.parts || 0 });
    const sh = storageHud(storageState, storageSiteId());
    hud.setStorage(sh.line + ' · ' + sh.encumbrance.label, sh.cue);
  }
  if (survival.guide) survival.guide.onRunStart();
  const guideOn = !!(survival.guide && survival.guide.isActive());
  const guideOwns = !!(survival.guide && survival.guide.ownsObjective());
  const first = survival.objectives.current();
  const storyLine = storyPlateLine();
  hud.setObjective(storyLine ? storyLine
    : (guideOn && !survival.guide.hintOnly()) ? survival.guide.currentText()
    : (guideOwns ? 'Survive the swarm — build and hold' : (first ? first.text : '')));
  hud.prompt(null);
  syncUseButton();
  // E3a §1.1: the stored report is the dawn intro, shown exactly once when
  // due (past night, or today's non-death report); a same-day death report
  // stays stored until the next dawn. Consumed reports clear store+memory.
  if (reportDue) {
    lastRaidReport = null;
    saveSurvivalStore({ lastReport: null });
  }
  if (deathRespawn) {
    // Consume the pending respawn exactly once, now that it has applied.
    clearDeathRespawn();
    saveProfileNow();
    hud.intro({
      title: 'DAY ' + survivalDay + ' · BACK ON YOUR FEET',
      lines: [deathRespawn.recap || 'Same day. The clock kept running.',
              'Eat, drink, and stash the next haul before dark.'],
      seconds: 6,
    });
  } else if (reportDue && storedReport && storedReport.lines && storedReport.lines.length) {
    try { f14Fire('dawn'); } catch (e) {}
    hud.intro({ title: 'DAY ' + survivalDay + ' · DAWN REPORT', lines: storedReport.lines, seconds: 6 });
  } else if (guideOn) {
    // Slice 1: a fresh start shows the arrival card (one tap reads Ruth's
    // letter); the guided start waits while the card is open.
    if (survival.guide.stepIndex() === 0 && shouldShowArrival(storyState)) {
      openArrivalCard();
    } else {
      hud.intro({
        title: 'DAY ' + survivalDay + ' · THE QUIET',
        lines: ['Follow the arrow.', 'One goal at a time.'],
        seconds: 2.6,
      });
    }
  } else if (shouldShowArrival(storyState)) {
    openArrivalCard();
  } else {
    hud.intro({
      title: 'DAY ' + survivalDay + ' · THE QUIET',
      lines: [...INTRO_LINES,
              'Ride in. Tap Use to search. Build at the strip. Survive the night.'],
      seconds: 5,
    });
  }
}

function stopSurvivalMode(applyNoon = true) {
  if (starterDriving) parkStarterCarHere();
  hideRaidBanner();
  setRaidWarningUi(false);
  if (survival) {
    if (survival.guide) survival.guide.stop();
    survival.hud.hide();
    survival.loot.group.visible = false;
    if (survival.swarm) survival.swarm.clear();
    if (survival.nightRaid) survival.nightRaid.clear();
    clearNight3Figure();
    if (weapons) weapons.clearRun();
  }
  if (useBtn) useBtn.style.display = 'none';
  // Survival-only world state, cleared unconditionally: state.survival is
  // already false on some paths here (startRun clears it before the stop).
  if (trafficGroup) trafficGroup.visible = true;
  if (campLight) campLight.intensity = 0;
  pendingDawn = null;
  dawnWarned = false;
  if (survival) survival.night.setProgress(0.25); // Noon: keep the sky owner in step with applyTimeOfDay
  syncVehButtons(); // state.survival already false here: clears survival dimming
  setPedestriansHidden(false);
  survivalVisualPhase = '';
  if (applyNoon !== false) applyTimeOfDay('Noon', true);
}

function clearTransientOverlays() {
  if (survival && survival.hud && survival.hud.closeCards) survival.hud.closeCards();
  if (pauseBuildHint) pauseBuildHint.textContent = '';
  if (photoMode) setPhotoMode(false);
  if (buildMode) exitBuildMode();
  zeroInput();
}

function pauseGame() {
  clearTransientOverlays();
  if (state.mode !== 'play') return;
  // Photo mode owns the HUD-less view; pause must leave it so Save shot cannot
  // float above the pause panel.
  if (photoMode) setPhotoMode(false);
  rememberBest();
  chalSyncScore();
  refreshChallengesMenu();
  state.mode = 'paused';
  govLastT = 0;
  zeroInput(); // released keys during a tab switch must not stick on resume
  pauseScreen.classList.add('open');
  syncPauseBaseBtn();
  pauseBtn.hidden = true;
  sound('pause');
}

function resumeGame() {
  if (state.mode !== 'paused') return;
  initAudio();
  govLastT = 0; // do not count paused/photo time toward the low-fps window
  // Bug-sweep F3: exiting compare entered from title/over returns there
  // (screen re-opened) instead of stealth-starting a play run.
  const cmpOrigin = compare.active ? compare.origin : null;
  leaveCompare();
  if (cmpOrigin === 'title' || cmpOrigin === 'over') {
    state.mode = cmpOrigin;
    pauseScreen.classList.remove('open');
    pauseBtn.hidden = true;
    if (cmpOrigin === 'title') titleScreen.classList.add('open');
    else overScreen.classList.add('open');
    return;
  }
  state.mode = 'play';
  pauseScreen.classList.remove('open');
  pauseBtn.hidden = false;
}

function quitToTitle() {
  clearTransientOverlays();
  rememberBest();
  chalSyncScore(); // quit without pausing must not lose the First Blood best
  grind = null;
  manual = null;
  leaveCompare();
  if (social) social.clear();
  if (state.survival) {
    stopSurvivalMode();
    state.survival = false;
    document.body.classList.remove('survival-mode');
  }
  clearMotionState();
  settleRigToPlayer();
  overSurvival = false;
  state.mode = 'title';
  pauseScreen.classList.remove('open');
  overScreen.classList.remove('open');
  titleScreen.classList.add('open');
  pauseBtn.hidden = true;
  if (titleBest) paintBest();
}

function finishRun(reason) {
  if (state.mode === 'over') return;
  // F4a: the down readout belongs to the play state only; clear it before the card.
  playerDownT = 0;
  if (survival && survival.hud && survival.hud.setDown) survival.hud.setDown(null);
  clearTransientOverlays();
  state.mode = 'over';
  grind = null;
  manual = null;
  chalSyncScore();
  clearMotionState();
  settleRigToPlayer();
  if (social) social.clear();
  player.v = 0;
  player.lift = 0;
  if (state.survival) {
    if (reason === 'death') finishSurvivalDeath(); else finishSurvival();
    return;
  }
  overSurvival = false;
  const score = Math.round(state.score);
  const prevBest = state.best;
  const record = score > prevBest;
  if (record) {
    state.best = score;
    saveBest();
  }
  setOverLabels(false);
  overTitle.textContent = score >= RUN_TARGET ? 'Session made!' : 'Run over';
  overLine.textContent = record ? ('New best (' + (bestBucket() === 'timed' ? '2:00' : 'free') + ')! +' + (score - prevBest).toLocaleString())
    : score >= RUN_TARGET ? 'That is the town session.'
    : 'Grind the ledges and spin the ollies for more.';
  overScore.textContent = score.toLocaleString();
  overBest.textContent = Math.round(state.best).toLocaleString();
  overSpots.textContent = String(state.spots.size);
  renderTrickLog();
  overScreen.classList.add('open');
  pauseBtn.hidden = true;
  if (titleBest) paintBest();
  sound('end');
}

// Day result (timer-end only): the haul and the objectives, not the score.
// NOTE (untimed merge): survival is now untimed — reachability of this path
// is via timed skate runs only (state.survival false there); in survival the
// cycle dawn drives day advance. Death always routes to finishSurvivalDeath.
function finishSurvival() {
  if (starterDriving) parkStarterCarHere();
  // Dawn increment (Phase E spec §3.1, overlap audit H4; E3a §1.2 split):
  // timer-end advances the day exactly once, consumed at the next dawn
  // (startSurvivalMode); death goes to finishSurvivalDeath instead.
  // Quit-to-title never reaches here, so a quit day replays. E2 T2: persist
  // rsw.survival.v1 {day} here and clear the emptied lock (day boundary =
  // node refill at next start); merge-write preserves lastReport (§1.1).
  const endedDay = raidDayNow();
  survivalDay = endedDay + 1;
  if (window.__rsw) window.__rsw.survivalDay = survivalDay;
  saveSurvivalStore({ day: survivalDay, emptied: [] });
  hideRaidBanner();
  if (survival) {
    survival.hud.hide();
    if (survival.swarm) survival.swarm.clear();
    if (survival.nightRaid) survival.nightRaid.clear();
  }
  setRaidWarningUi(false);
  if (useBtn) useBtn.style.display = 'none';
  const stops = survival ? survival.objectives.stepIndex() : 0;
  const haul = survival ? Math.round(survival.loot.haulWeight()) : 0;
  const done = survival ? survival.objectives.progress() >= 1 : stops >= 3;
  setOverLabels(true);
  overTitle.textContent = done ? 'Town Hall reached' : 'Day ' + endedDay + ' ends';
  overLine.textContent = done
    ? 'You banked ' + haul + ' weight of salvage. Night is here.'
    : 'You banked ' + haul + ' weight. The dark caught you outside.';
  overScore.textContent = String(haul);
  overBest.textContent = String(endedDay); // 'Days survived' label (merged setOverLabels)
  overSpots.textContent = stops + ' / 3';
  renderTrickLog(); // still state.survival=true here, so the trick log stays hidden
  state.survival = false;
  document.body.classList.remove('survival-mode');
  setPedestriansHidden(false); // back on the title/free-skate streets
  overSurvival = true;
  overScreen.classList.add('open');
  pauseBtn.hidden = true;
  sound('end');
}

// Slice 5 death: the clock keeps running, the carried haul is lost, needs
// wake at half, respawn at the claimed base (else 1295), and tonight's raid
// resolves at most once. Pure rules live in web/day_cycle.js
// (resolveDeath); this shell applies them. The pending respawn is persisted
// in profile flags so re-entering survival — even after a reload on the
// death screen — cannot reset the clock to dawn. MERGE POINT (slice 2
// storage wiring): `carried` below is today's loot haul; once the backpack
// container lands, pass its contents instead (and drop the wallet -1, which
// only exists because build resources auto-bank to the wallet today).
// MERGE POINT (slice 1 car parts): unique parts must be passed as
// protectedKeys or dropped recoverably — never silently vanished.
function peekDeathRespawn() {
  try {
    const raw = survivalProfile.flags && survivalProfile.flags.deathRespawnV1;
    return sanitizeDeathRespawn(raw, raidDayNow());
  } catch (e) { return null; }
}
function clearDeathRespawn() {
  try {
    if (survivalProfile.flags) delete survivalProfile.flags.deathRespawnV1;
  } catch (e) { /* flag clear is best-effort; sanitize drops stale days */ }
}
function deathRespawnBase() {
  const claimed = claimedBaseId();
  if (!claimed || !base || typeof base.listSites !== 'function') return null;
  const site = base.listSites().find(s => s && s.id === claimed);
  if (!site || !Array.isArray(site.centre_m)) return null;
  return { siteId: claimed, x: site.centre_m[0], y: site.centre_m[1], h: player.h };
}

function finishSurvivalDeath() {
  if (graphicBlack && graphicBlack.setDead) graphicBlack.setDead(true);
  if (starterDriving) parkStarterCarHere(); // the car stays where it stopped
  const dayNow = raidDayNow();
  survivalDay = dayNow;
  // Canonical day progress is the cycle (state.time is frozen at 0 in
  // survival); fall back to the timed formula off-survival.
  const p = clamp(survival ? survival.cycle / dayLengthFor(dayNow)
    : 1 - state.time / RUN_SECONDS, 0, 1);
  const raidActive = !!(survival && survival.nightRaid
    && survival.nightRaid.isActive && survival.nightRaid.isActive());
  const outcome = resolveDeath({
    day: dayNow,
    progress: p,
    needs: { health: state.health, stamina: state.stamina,
             hunger: state.hunger, thirst: state.thirst },
    carried: survival ? survival.loot.inventory() : {},
    base: deathRespawnBase(),
    spawn: survival ? survival.spawn : START_1295,
    raid: { isRaidNight: isRaidNight(), alreadyResolved: raidAutoResolved, active: raidActive },
  });
  // Tonight's raid, at most once: an active raid ends here, a nightfall raid
  // that never started resolves here, an already-resolved raid is left
  // alone, and a raid still to come tonight is NOT dodged — the kept clock
  // means it arrives at nightfall after respawn. A failed resolve leaves
  // raidResolvedTonight false, so the normal nightfall path settles it once.
  let raidResolved = outcome.raidResolvedTonight;
  if (outcome.raidAction === 'resolve-active') {
    const rr = survival.nightRaid.atDeath(); // report what happened: died, not dawn
    if (rr && rr.ok) raidResolved = true;
  } else if (outcome.raidAction === 'resolve-nightfall') {
    const r = resolveRaidNight('death');
    if (r && r.ok) raidResolved = true;
  }
  if (raidResolved) raidAutoResolved = true;
  outcome.raidResolvedTonight = raidResolved;
  // Lose the carried haul (emptied spots stay empty), then persist the
  // pending respawn before the wallet penalty save so one save covers both.
  if (survival) {
    const empties = survival.loot.serialize().empty;
    survival.loot.load({ inventory: outcome.keptCarried, empty: empties });
    lastHaulSeen = survival.loot.inventory();
  }
  if (!survivalProfile.flags || typeof survivalProfile.flags !== 'object') survivalProfile.flags = {};
  survivalProfile.flags.deathRespawnV1 = deathRespawnRecord(outcome);
  const penalty = deathPenaltyFromWallet();
  const respawnSaved = saveProfileNow();
  if (survival && survival.nightRaid) survival.nightRaid.clear();
  setRaidWarningUi(false);
  if (!raidResolved) hideRaidBanner(); // a resolved raid's banner speaks for itself
  if (survival) survival.hud.hide();
  if (useBtn) useBtn.style.display = 'none';
  const stops = survival ? survival.objectives.stepIndex() : 0;
  const banked = survival ? (survival.banked || 0) : 0;
  setOverLabels(true);
  { const again = document.getElementById('again-btn');
    if (again) again.textContent = outcome.respawn.kind === 'base'
      ? 'Wake at your base — day ' + dayNow : 'Wake at 1295 — day ' + dayNow; }
  overTitle.textContent = 'Day ' + dayNow + ' — you went down';
  const penBit = penalty.amount > 0 ? ' Lost 1 ' + penalty.res + ' from your wallet.'
    : penalty.notSaved ? ' Death penalty not saved — no deduction.'
    : '';
  overLine.textContent = outcome.recap + penBit
    + (respawnSaved ? '' : ' Respawn not saved — storage unavailable.');
  overScore.textContent = String(banked);
  overBest.textContent = String(dayNow); // 'Days survived' label (merged setOverLabels)
  overSpots.textContent = stops + ' / 3';
  renderTrickLog();
  overScreen.classList.add('open');
  pauseBtn.hidden = true;
  sound('end');
}
function setOverLabels(survivalOn) {
  const rows = overScreen.querySelectorAll('.stat');
  const labels = survivalOn
    ? ['Haul weight', 'Days survived', 'Stops reached']
    : ['Score', 'Best', 'Skate spots hit'];
  rows.forEach((row, i) => {
    const span = row.querySelector('span');
    if (span && labels[i]) span.textContent = labels[i];
    if (i === 3) row.style.display = survivalOn ? 'none' : '';
  });
  const again = document.getElementById('again-btn');
  if (again) again.textContent = survivalOn ? 'Survive again' : 'Skate again';
}

function update(dt, clockDt) {
  if (state.mode !== 'play') {
    player.v = 0;
    return;
  }
  // Slice 1: the arrival card and the letter sheet hold the clock and the
  // rider still. The non-modal radio call card does not hold anything.
  if (state.survival && storyCardOpen()) {
    player.v = 0;
    zeroInput();
    return;
  }
  // Dialogue holds Eli still so a choice tap cannot also skate or ollie.
  // Story figures still tick below so they can turn toward him while talking.
  if (state.survival && (dialogueBlocksPlay(npcDialogueOpen) || dialogueInputLocked(performance.now(), dialogueUnlockAt))) {
    player.v = 0;
    zeroInput();
  }
  state.frames += 1;
  if (baseHouse && camera) { try { baseHouse.updateLod(camera.position, dt); } catch (e) {} }
  tickDoorAnimation(dt);

  if (state.comboTimer > 0) {
    state.comboTimer -= dt;
    if (state.comboTimer <= 0) state.combo = 0;
  }
  if (state.timed) {
    // The timed skate run uses real elapsed time, capped against tab-switch
    // jumps. Survival is untimed and never enters this branch.
    state.time -= clockDt === undefined ? dt : clockDt;
    if (state.time <= 0) {
      state.time = 0;
      // Phase E1: nightfall (p=1 / timer 0) resolves the abstract raid once.
      // (Untimed survival never enters this branch; kept for timed paths.)
      if (state.survival && isRaidNight() && !raidAutoResolved) {
        raidAutoResolved = true;
        resolveRaidNight('nightfall');
      }
      finishRun('timer');
      return;
    }
  }
  if (state.survival) {
    // Needs run on credited clock time (clockDt), like the day clock: a slow
    // phone must not stretch a day of hunger, and load hitches credit only
    // the sim cap (clockCredit) so stalls don't burn needs either. Rates
    // scaled with the longer day table (NEED_RATES): a Day 5+ cycle still
    // costs about one water and one food. At zero, health drains 1.2 a second.
    const needDt = clockDt === undefined ? dt : clockDt;
    state.hunger = Math.max(0, state.hunger - NEED_RATES.hunger * needDt);
    state.thirst = Math.max(0, state.thirst - NEED_RATES.thirst * needDt);
    if (state.hunger <= 0 || state.thirst <= 0) {
      state.health = Math.max(0, state.health - 1.2 * needDt);
      if (!state.needWarned) {
        state.needWarned = true;
        const msg = state.thirst <= 0 ? 'Dehydrated — find water' : 'Starving — find food';
        toast(msg, 3);
        if (survival && survival.hud) survival.hud.toast(msg, 3);
      }
    } else if (state.hunger > 10 && state.thirst > 10) {
      state.needWarned = false;
    }
    const encStamina = packEncumbrance(survival && survival.loot
      ? { ...storageState.backpack, items: survival.loot.inventory() }
      : storageState.backpack);
    if (grind) state.stamina = Math.max(0, state.stamina - 3 * encStamina.staminaMul * dt);
    else if (input.gas && Math.abs(player.v) > 2.5
        && (player.type === 'walk' || player.type === 'skate' || player.type === 'longboard')) {
      state.stamina = Math.max(0, state.stamina - 0.9 * encStamina.staminaMul * dt);
    } else if (player.v < 1.2 && trick.air <= 0.0001) {
      state.stamina = Math.min(100, state.stamina + (4 / encStamina.staminaMul) * dt);
    }
    if (state.health <= 0) { finishRun('death'); return; }
  }

  const V = VEH[player.vehType || player.type];
  // Bug-sweep F5: build mode freezes the rider. Held keys and the touch pad
  // keep writing input, so clear it here every frame until build mode exits.
  if (buildMode) clearMotionState();
  if (input.gas || input.brake || input.left || input.right) leaveCompare();

  if (state.survival && (dialogueBlocksPlay(npcDialogueOpen) || dialogueInputLocked(performance.now(), dialogueUnlockAt))) {
    player.v = 0;
    zeroInput();
  }
  // The ground is the real DEM, so the hills push and pull: sample the grade
  // 2 m either side of the rider and let gravity do the rest.
  const fx0 = Math.sin(player.h), fy0 = Math.cos(player.h);
  const ahead = groundHeight(player.x + fx0 * 2.0, player.y + fy0 * 2.0);
  const behind = groundHeight(player.x - fx0 * 2.0, player.y - fy0 * 2.0);
  const grade = (ahead - behind) / 4.0;

  // Manual key held rolling-and-grounded: skate Down would brake the manual
  // to a stop, so the brake is suppressed while it engages (coast instead).
  const manualWanted = trick.air <= 0.0001 && !grind && player.v > 2 &&
    ((player.type === 'skate' && input.brake) || (player.type === 'bike' && input.gas));
  // Reverse shares the brake (car/bike categories only; the skateboard's
  // brake stays brake/manual): holding brake near standstill latches reverse
  // with hysteresis (engage below 0.4 m/s, drop out above 0.8) and ramps
  // toward maxRev — at speed the same pedal only decelerates. dt-driven, so
  // pause freezes it like the run clock. Skate/longboard never reverse.
  const isWalk = player.type === 'walk';
  const canRev = player.type !== 'skate' && !isWalk; // walking only goes forward
  const maxRev = player.type === 'bike' ? 1.5 : 3.5;
  if (revEngaged && (!input.brake || !canRev || player.v > 0.8)) revEngaged = false;
  if (!revEngaged && input.brake && canRev && player.v < 0.4) revEngaged = true;
  // Survival fuel: a motor vehicle with an empty tank crawls at 30% speed and
  // half acceleration. Fuel burns by distance (web/starter_car.js: 7 per
  // km), so a fresh starter tank demonstrably covers spawn->Strip->spawn
  // by road (7.43 km) with margin, then fuel matters.
  const motorCat = rigCat(player.type) === 'car' || rigCat(player.type) === 'pickup' || rigCat(player.type) === 'suv';
  const fuelEmpty = state.survival && motorCat && (state.fuel || 0) <= 0;
  const boardBuff = !!(state.survival && player.type === 'skate' && state.boardBuffDay === survivalDay);
  // Encumbrance: pack weight slows walk/skate (never the car, never to a
  // stop — overloaded still rides home at 0.6x).
  const encMove = state.survival
    && (player.type === 'walk' || player.type === 'skate' || player.type === 'longboard')
    ? packEncumbrance(survival && survival.loot
        ? { ...storageState.backpack, items: survival.loot.inventory() }
        : storageState.backpack)
    : null;
  const encSpeedMul = encMove ? encMove.speedMul : 1;
  if (input.gas) player.v += V.accel * encSpeedMul * dt * (fuelEmpty ? 0.45 : 1) * (boardBuff ? 1.10 : 1);
  if (input.brake && !(manualWanted && player.type === 'skate')) {
    if (revEngaged) player.v = Math.max(player.v - (player.type === 'bike' ? 2.6 : 3.4) * dt, -maxRev);
    else player.v -= V.brake * dt;
  }
  player.v -= V.drag * player.v * dt * ((manual || manualWanted) ? 0.25 : 1); // a manual coasts on two wheels
  // On foot the grade never pushes you around (no downhill roll or uphill scrub).
  if (trick.air <= 0.0001 && !isWalk) player.v -= 9.81 * grade * dt;
  const vCap = V.maxV * (motorCat ? 1.10 : 1.25) * (fuelEmpty ? 0.3 : 1) * (boardBuff ? 1.08 : 1) * encSpeedMul;
  player.v = clamp(player.v, canRev ? -maxRev : 0, vCap);
  if (state.survival && motorCat && Math.abs(player.v) > 0.5 && (state.fuel || 0) > 0) {
    const distM = Math.abs(player.v) * dt;
    const beforeFuel = state.fuel;
    state.fuel = burnFuel(state.fuel, distM);
    if (starterDriving) {
      starterCar.fuel = state.fuel;
      starterCar.odometerM += distM;
    }
    if (state.fuel > LOW_FUEL + 5) starterLowWarned = false;
    if (beforeFuel > LOW_FUEL && state.fuel <= LOW_FUEL && !starterLowWarned) {
      starterLowWarned = true;
      const line = 'Low fuel — about ' + (fuelRangeM(state.fuel) / 1000).toFixed(1)
        + ' km left. Head home or find a fuel can.';
      toast(line, 3.5);
      if (survival && survival.hud) survival.hud.toast(line, 3.5);
      if (starterDriving) { syncStarterCarFromPlayer(); persistStarterCar(); }
    }
    if (state.fuel <= 0) {
      toast('Out of fuel — find a fuel can', 2.5);
      if (survival && survival.hud) survival.hud.toast('Out of fuel — find a fuel can', 2.5);
      if (starterDriving) { syncStarterCarFromPlayer(); persistStarterCar(); }
    }
  }

  const steer = (input.right ? 1 : 0) - (input.left ? 1 : 0);
  // The phone stick is analog: a fractional steer scales the turn rate and the
  // air spin. `input.steer` is null when the stick is centred (or the player is
  // on the keyboard), so the booleans above stay authoritative for keys.
  const steerAmt = input.steer === null || input.steer === undefined
    ? Math.abs(steer) : Math.abs(input.steer);
  const grounded = trick.air <= 0.0001;
  const rideGround = groundHeight(player.x, player.y);
  const curbDrop = grounded && !grind && leftCurb(rideGroundWas, rideGround);
  rideGroundWas = rideGround;
  const feelGrounded = grounded && !curbDrop;
  // Fast, obvious launch: a fresh Go press from a standstill gives a short
  // kick, a flash and a push sound. The board reaches cruise speed in ~1 s.
  const gasEdge = !!input.gas && !gasWas;
  gasWas = !!input.gas;
  if (gasEdge && grounded && (player.type === 'skate' || player.type === 'longboard') && player.v < 1.2) {
    state.launchBoost = 0.35;
    actionFlash('#ffe2a8', 180);
    sound('launch');
    juiceBurstLive('push', player.x, player.y, 0.04, Math.sin(player.h), Math.cos(player.h));
  }
  if (grounded && (player.type === 'skate' || player.type === 'longboard')
      && Math.abs(player.v) > 3.2 && steerAmt > 0.55 && Math.random() < dt * 8) {
    juiceBurstLive('asphalt', player.x, player.y, 0.03, -Math.cos(player.h) * steer, Math.sin(player.h) * steer);
  }
  if (state.launchBoost > 0) {
    player.v = Math.min(vCap, player.v + 6.0 * dt);
    state.launchBoost = Math.max(0, state.launchBoost - dt);
  }
  // A skateboard and a bike turn with the rider; a car turns less at speed.
  // Walking turns in place and tightens toward its full rate with speed.
  // Carving scrubs a little speed off the tyres (never off walking feet).
  const isCar = player.type === 'car' || player.type === 'pickup' || player.type === 'suv';
  // Signed v: in reverse the heading change flips sign (rear swings the way
  // a backing car's does) — magnitude keys off |v|, no invented heading flip.
  const turnRate = isWalk
    ? V.turn * turnFactor(player.v, true, false)
    : V.turn * turnFactor(player.v, false, isCar) * Math.sign(player.v || 1)
      * (isCar ? 1.15 - 0.45 * Math.min(1, Math.abs(player.v) / V.maxV) : 1)
      * ((manual || manualWanted) ? 0.35 : 1); // in a manual, Left/Right mostly trim balance
  player.h += steer * steerAmt * turnRate * dt;
  if (steer !== 0 && grounded && player.v > 1.0 && !isWalk) {
    player.v *= 1 - steerAmt * 0.09 * Math.min(1, player.v / 5) * dt;
  }
  if (!grounded) {
    chalAdd('airT', dt);
    // No wheels on the ground: the whole rider spins, and the spin is scored.
    // 2.9 rad/s: a full-charge flat ollie (~1.27 s air) reaches ~211 deg, so a
    // flat 180 is truly landable (at the old 2.2 it capped at ~160 deg).
    player.h += steer * steerAmt * 2.9 * dt;
    trick.spin += steer * steerAmt * 2.9 * dt;
    if (player.type === 'skate') {
      // Kickflip: steering in air rolls the board about its long (travel)
      // axis at 540 deg/s, so a charged ollie can complete a full flip.
      if (steer !== 0) trick.flip += steer * steerAmt * (540 * Math.PI / 180) * dt;
      // Shove-it: a brake press in air starts one 180-deg board yaw,
      // animated at ~516 deg/s over the airtime.
      if (input.brake && !brakeWas) trick.shoveTarget += Math.PI;
      if (trick.shove < trick.shoveTarget) {
        trick.shove = Math.min(trick.shoveTarget, trick.shove + 9 * dt);
      }
    }
  }
  brakeWas = input.brake;

  // Manual / wheelie balance. Skate: hold Down (brake suppressed above).
  // Bike: hold Up. Pitch (deg) drifts under speed/time-scaled sine noise;
  // tap Left/Right to correct (heading only turns at 0.35x while in one).
  // Release the key, grind, slow under 2 m/s or leave the ground = clean
  // exit; |pitch| past 35 deg bails. Everything here is dt-driven, so
  // pause (update early-return) freezes it exactly like the run clock.
  if (manual) {
    const heldKey = manual.kind === 'wheelie' ? input.gas : input.brake;
    const typeOk = manual.kind === 'wheelie' ? player.type === 'bike' : player.type === 'skate';
    if (!heldKey || !typeOk || !grounded || grind || player.v <= 2) manual = null;
  }
  if (!manual && manualWanted) {
    manual = { kind: player.type === 'bike' ? 'wheelie' : 'tail', pitch: 0, vel: 0, t: 0 };
    trickBucketStart(manual.kind === 'wheelie' ? 'Wheelie' : 'Tail manual');
    toast(manual.kind === 'wheelie' ? 'Wheelie!' : 'Tail manual!', 1.1);
    sound('grind');
  }
  if (manual) {
    manual.t += dt;
    const stiff = 0.55 + manual.t * 0.11 + player.v * 0.015;
    manual.vel += (Math.sin(manual.t * 2.3) * 13 + Math.sin(manual.t * 5.1 + 1.7) * 9
                   + Math.sin(manual.t * 11.3) * 4) * stiff * dt;
    manual.vel += steer * 95 * dt;
    manual.vel += manual.pitch * (0.45 + manual.t * 0.04) * dt; // inverted pendulum: drift feeds itself, taps must counter it
    manual.vel *= Math.exp(-dt * 0.45);
    manual.vel = clamp(manual.vel, -70, 70);
    manual.pitch += manual.vel * dt;
    if (Math.abs(manual.pitch) > 35) {
      manual = null;
      bail();
    } else {
      scoreTick(25 * dt, manual.kind === 'wheelie' ? 'Wheelie' : 'Tail manual'); // 25 pts/s before the combo multiplier
      state.comboTimer = Math.max(state.comboTimer, 1.2);
      if (manual.t > 1.2 && manual.t % 1.2 < dt) state.combo += 1;
      chalAdd('manualT', dt);
    }
  }

  // Ollie: hold to charge, release to pop. A quick tap still clears the pavement.
  const held = input.ollie;
  const released = !held && ollieWas;
  const nowJuice = juiceNow();
  gameJuice.setGrounded(feelGrounded, nowJuice);
  if (held && !ollieWas) gameJuice.press(player.type === 'walk' ? 'jump' : 'ollie', nowJuice);
  ollieWas = held;
  const canOllie = player.type === 'skate' || player.type === 'bike';
  const coyoteGround = gameJuice.coyote.canAct(nowJuice);
  if (held && coyoteGround && !grind && canOllie) {
    trick.charge = Math.min(0.4, trick.charge + dt);
  }
  const bufferedOllie = released || gameJuice.jump.pending(nowJuice);
  const popCharge = ollieChargeForPop(trick.charge, bufferedOllie);
  if (bufferedOllie && canStartOllie(trick.airTime, coyoteGround) && !grind && canOllie
      && popCharge > 0 && player.v > 0.3
      && gameJuice.tryJump(nowJuice, coyoteGround)) {
    trick.airV = ollieAirSpeed(popCharge);
    trick.air = 0.001;
    trick.airTime = 0;
    trick.spin = 0;
    trick.flip = 0;
    trick.shove = 0;
    trick.shoveTarget = 0;
    if (state.survival) state.stamina = Math.max(0, state.stamina - 4);
    if (manual) { // popping out of a manual/wheelie doubles the landing
      trick.popBonus = 2;
      trick.popKind = manual.kind;
      manual = null;
    }
    sound('ollie');
    gameJuice.kick('ollie', Math.sin(player.h), Math.cos(player.h), 0.8);
    juiceBurstLive('push', player.x, player.y, 0.05, Math.sin(player.h), Math.cos(player.h));
  }
  if (player.type === 'walk' && bufferedOllie && canStartOllie(trick.airTime, coyoteGround)
      && gameJuice.tryJump(nowJuice, coyoteGround)) {
    trick.airV = 3.2;
    trick.air = 0.001;
    trick.airTime = 0;
    playActionClip('Jump');
    gameJuice.kick('ollie', Math.sin(player.h), Math.cos(player.h), 0.55);
    juiceBurstLive('push', player.x, player.y, 0.05, Math.sin(player.h), Math.cos(player.h));
  }
  if (!held && coyoteGround) trick.charge = 0;
  if (!grounded) {
    trick.air += trick.airV * dt;
    trick.airV -= 9.81 * dt;
    trick.airTime += dt;
    if (trick.air <= 0) landTrick();
  }

  if (state.survival) {
    buildingEntry.update(player, player.type);
    for (const d of doorBook.all()) buildingEntry.setDoorOpen(d.buildingIndex, !!d.open);
    buildingWallColliders = buildingEntry.wallColliders();
  }

  const fx = Math.sin(player.h), fy = Math.cos(player.h);
  const prevX = player.x, prevY = player.y;
  player.x += fx * player.v * dt;
  player.y += fy * player.v * dt;

  // Stay inside the town: past the data there is only backdrop, so the run keeps
  // its wheels on Rogersville instead of skating into an empty hillside.
  if (town.bounds) {
    const pad = 120;
    const nx = clamp(player.x, town.bounds.minx - pad, town.bounds.maxx + pad);
    const ny = clamp(player.y, town.bounds.miny - pad, town.bounds.maxy + pad);
    if (nx !== player.x || ny !== player.y) player.v *= 0.7;
    player.x = nx;
    player.y = ny;
  }

  // Collide with the body's front, middle and rear so long vehicles don't clip corners.
  const r = Math.max(0.3, V.w / 2);
  const offs = V.len > 2 * r ? [-V.len / 2 + r, 0, V.len / 2 - r] : [0];
  let hitAny = false, pushX = 0, pushY = 0;
  for (const o of offs) {
    const push = pushOut(player.x + fx * o, player.y + fy * o, r);
    if (push[2]) {
      player.x += push[0];
      player.y += push[1];
      pushX += push[0]; pushY += push[1];
      hitAny = true;
    }
  }
  // Entrance barricades, the burned car, and walk-in building walls.
  if (extraColliders.length || buildingWallColliders.length) {
    for (const o of offs) {
      const push = pushOutExtra(player.x + fx * o, player.y + fy * o, r);
      if (!push[2]) continue;
      player.x += push[0];
      player.y += push[1];
      pushX += push[0]; pushY += push[1];
      hitAny = true;
    }
  }
  if (buildingWallColliders.length && canWalkIntoBuildings(player.type)) {
    const resolved = collideAlongMove(prevX, prevY, player.x, player.y, r, buildingWallColliders);
    if (resolved.hit) {
      player.x = resolved.x;
      player.y = resolved.y;
      hitAny = true;
    }
  }
  if (state.survival && canWalkIntoBuildings(player.type)) {
    if (baseHouse) {
      const assist = doorAssistDelta(baseHouse.spec, player.x, player.y, baseHouse.isDoorOpen());
      player.x += assist.dx;
      player.y += assist.dy;
      const door = baseHouse.worldDoor();
      const op = baseHouse.getOpening('front_door');
      const day01 = survival ? Math.max(0, Math.min(1, survival.cycle / dayLengthFor(raidDayNow()))) : 0;
      if (door && !(op && op.tier > 0) && !baseHouse.isDoorOpen()
          && Math.hypot(player.x - door.x, player.y - door.y) < 1.7
          && day01 < 0.75) {
        baseHouseSetDoor(true);
      }
    }
    const bAssist = buildingEntry.doorAssist(player.x, player.y);
    player.x += bAssist.dx;
    player.y += bAssist.dy;
  }
  // Impact loss once, on first contact: halving v every touching frame
  // pinned the rider against any wall (equilibrium ~0.1 m/s at 60 Hz, worse
  // at 120 Hz) and made concave collider pockets inescapable. While contact
  // persists pushOut still cancels the into-wall movement, so the rider
  // slides along the wall at speed instead of sticking to it.
  if (hitAny && !contactWas) {
    const drivingNow = player.type === 'car' || player.type === 'pickup'
      || player.type === 'suv' || player.type === 'atv';
    if (drivingNow && player.v > 3.2) sound('car-crash');
    if (!grind && player.v > 4.2) bail();
    player.v *= 0.5;
  }
  // Slide along the wall: deflect heading toward the wall tangent and
  // shed only the into-wall speed, every touching frame, so angled hits
  // keep rolling and head-on hits turn along the wall instead of pinning.
  if (hitAny && !grind && grounded) {
    const slide = slideResponse(player.h, player.v, pushX, pushY, steer);
    if (slide.slid) { player.h = slide.h; player.v = slide.v; }
  }
  // Stuck escape: gas held, touching, near-stopped for 2s -> nudge out
  // along the contact normal with a rolling start. Never fires in air.
  if (grounded && stuckEscape.update(dt, { gas: !!input.gas, v: player.v, hit: hitAny })) {
    const nl = Math.hypot(pushX, pushY) || 1;
    player.x += (pushX / nl) * 0.6;
    player.y += (pushY / nl) * 0.6;
    const slide = slideResponse(player.h, Math.max(player.v, 1.2), pushX, pushY, steer || 1);
    player.h = slide.h; player.v = Math.max(slide.v, 1.2);
    toast('Shoved free', 1.2);
  }
  contactWas = hitAny;

  // Starter sedan follows the rig while driven; pose/fuel persist on a
  // throttle (and immediately on park/refuel/low/empty) so a reload or
  // death leaves the car where it actually stopped.
  if (starterDriving) {
    syncStarterCarFromPlayer();
    starterSaveT += dt;
    if (starterSaveT >= 5) { starterSaveT = 0; persistStarterCar(); }
  }

  // Grinding: on the skateboard, near a rail or ledge, moving along it.
  if (player.type === 'skate' && !grind && trick.air <= 0.0001 && player.v > 2.0) {
    for (let i = 0; i < grindSpots.length; i++) {
      const spot = grindSpots[i];
      const relx = player.x - spot.x, rely = player.y - spot.y;
      const along = relx * spot.dx + rely * spot.dy;
      const across = -relx * spot.dy + rely * spot.dx;
      if (Math.abs(across) > 0.9) continue;
      if (Math.abs(along) > spot.len / 2 - 0.3) continue;
      const alongV = player.v * (fx * spot.dx + fy * spot.dy);
      if (Math.abs(alongV) < 1.4) continue;
      grind = { spot, along, alongV: Math.sign(alongV) || 1, timer: 0, fxT: 0 };
      if (vfx) vfx.sparks(vfxPoint(player.x, player.y, spot.lift + 0.08),
        { x: -Math.sin(player.h) * 0.6, y: 0.8, z: Math.cos(player.h) * 0.6 },
        { count: 14, power: 2.6 });
      if (vfx && vfx.grindSparks) vfx.grindSparks(vfxPoint(player.x, player.y, spot.lift + 0.08),
        { x: -Math.sin(player.h) * 0.6, y: 0.8, z: Math.cos(player.h) * 0.6 });
      gameJuice.kick('land', Math.sin(player.h), Math.cos(player.h), 0.45);
      juiceBurstLive('grind', player.x, player.y, spot.lift + 0.08, Math.sin(player.h), Math.cos(player.h));
      trickBucketStart('Grind');
      manual = null; // a manual rolling onto a ledge becomes the grind
      state.spots.add(i);
      toast(spot.roofAccess ? 'Roof rail! Search the roof.' : 'Grind!', 1.1);
      sound('grind');
      if (spot.roofAccess) {
        try { if (buildSfx) buildSfx.play('roof-lift'); } catch (e) {}
        actionFlash('#ffcf87', 240);
      }
      break;
    }
  }
  if (grind) {
    grind.timer += dt;
    grind.along += grind.alongV * player.v * dt;
    const spot = grind.spot;
    if (Math.abs(grind.along) > spot.len / 2 - 0.25 || player.v < 1.4) {
      const lump = Math.round(10 + grind.timer * 20);
      state.score += lump;
      if (!state.survival) {
        const b = state.trickBuckets.Grind || (state.trickBuckets.Grind = { pts: 0, count: 0 });
        b.pts += lump;
      }
      if (grind.timer > 0.6) {
        state.combo += 1;
        state.comboTimer = 3.0;
      }
      grind = null;
    } else {
      player.x = spot.x + spot.dx * grind.along;
      player.y = spot.y + spot.dy * grind.along;
      player.h = Math.atan2(spot.dx * grind.alongV, spot.dy * grind.alongV);
      player.lift = easeGrindLift(player.lift, spot.lift, dt, true);
      grind.fxT = (grind.fxT || 0) - dt;
      if (vfx && grind.fxT <= 0) {
        grind.fxT = 0.07;
        vfx.sparks(vfxPoint(player.x, player.y, spot.lift + 0.08),
          { x: -Math.sin(player.h) * 0.6, y: 0.8, z: Math.cos(player.h) * 0.6 },
          { count: 6, power: 2.2 });
        if (vfx.grindSparks) vfx.grindSparks(vfxPoint(player.x, player.y, spot.lift + 0.08),
          { x: -Math.sin(player.h) * 0.6, y: 0.8, z: Math.cos(player.h) * 0.6 });
      }
      chalAdd('grind', Math.abs(player.v) * dt);
      scoreTick(16 * dt, 'Grind');
      state.comboTimer = Math.max(state.comboTimer, 1.2);
      if (grind.timer > 1.2 && grind.timer % 1.2 < dt) state.combo += 1;
    }
  } else {
    player.lift = easeGrindLift(player.lift, 0, dt, false);
  }

  // Clean riding pays a steady flow score. A straight 2:00 skate ride earns
  // about 2,400; one rail or ledge pushes a new player past the 2,500 target.
  if (!state.survival && player.type === 'skate' && grounded && !grind && !manual && player.v > 2.0) {
    scoreTick(21 * dt);
  }

  if (state.survival && survival) {
    // The search channel runs on real elapsed time (clockDt): the 0.4 s tap
    // ring is 0.4 s on a phone dropping frames instead of 24 half-second steps.
    // A one-tap search keeps its target through the short ring, so it still
    // lands when the player is rolling out of reach.
    survival.loot.update(clockDt === undefined ? dt : clockDt, player, input.use || useLatch);
    if (useLatch && !survival.loot.nearby()) useLatch = false;
    if (weapons) {
      const useNow = !!input.use;
      if (useNow && !weaponUseWas && !useConsumed) {
        const act = survivalUseAction();
        if (act.kind === 'swing') {
          const doorHit = nearestBuildingDoorHere();
          const d = doorHit && doorHit.index != null ? doorBook.get(doorHit.index) : null;
          if (d && d.state === DOOR_BARRICADED && !d.broken) enterOrLeaveBuilding();
          else playerSwing();
        }
        else if (act.kind === 'sleep') sleepUntilMorning();
      else if (act.kind.startsWith('story-')) earlyStoryAction(act.kind.slice(6)); // keyboard Use sleeps too
      }
      weaponUseWas = useNow;
    }
    syncUseButton();
    syncHaulToInventory();
    {
      const nowSync = performance.now();
      if (nowSync - lastStashSyncAt > 600) { lastStashSyncAt = nowSync; syncBaseStash(); }
    }
    survival.objectives.update(dt, player);
    if (goalStrip) {
      try {
        if (state.survival && state.mode === 'play' && !photoMode) {
          const g = (survival.guide && survival.guide.ownsObjective && survival.guide.ownsObjective())
            ? { id: 'guide', text: survival.guide.currentText ? survival.guide.currentText() : '' }
            : (() => { const o = survival.objectives.current(); return o ? { id: 'obj-' + survival.objectives.stepIndex(), text: o.text } : null; })();
          const key = g ? g.id + '|' + g.text : '';
          if (key && key !== lastGoalKey) {
            lastGoalKey = key;
            goalStrip.update({ survival: true, timed: false, mode: state.mode, goal: g });
          }
        } else {
          lastGoalKey = '';
          goalStrip.update({ survival: false, timed: !!state.timed, mode: state.mode, photo: !!photoMode });
        }
      } catch (e) {}
    }
    if (riskMap) {
      try { riskMap.discoverNear(player.x, player.y, 18, 'proximity'); } catch (e) {}
      if (state.survival && state.mode === 'play' && !buildMode) {
        try {
          // Hazard telegraph: warn (banner + sound) on entering the ring
          // around a hazard, damage only after the grace expires inside
          // the ring itself. A hazard centred on the active/claimed base
          // lot — or the rider standing on that lot — never triggers:
          // home is safe even where a lot sits on a POI centre (the Strip
          // lot centre IS the Strip POI centre, inside its fire ring).
          const nowVisit = performance.now();
          const plist = riskMap.list ? riskMap.list() : [];
          const homeSites = [];
          try {
            const active = base && base.getSite ? base.getSite() : null;
            if (active) homeSites.push(active);
            const claimedId = claimedBaseId();
            if (claimedId && (!active || claimedId !== active.id)) {
              const claimed = allBaseSites().find((s) => s && s.id === claimedId);
              if (claimed) homeSites.push(claimed);
            }
          } catch (e) {}
          for (const poi of plist) {
            if (!poi || !poi.discovered || !poi.hazards || !poi.hazards.length) continue;
            if (hazardSuppressedAtBase(poi, player, homeSites)) {
              hazardTelegraph.clear(poi.id);
              continue;
            }
            const dist = Math.hypot(player.x - poi.x, player.y - poi.y);
            const maxRing = Math.max(...poi.hazards.map((h) => h.radius || 0));
            if (dist > maxRing + HAZARD_WARN_BUFFER_M) {
              hazardTelegraph.update(poi.id, nowVisit, false, false);
              continue;
            }
            const inDamage = riskMap.hazardsAt(player.x, player.y, { poiId: poi.id });
            const verdict = hazardTelegraph.update(
              poi.id, nowVisit, true, inDamage.length > 0);
            if (verdict === 'warn') {
              const line = hazardWarningLine(poi.name, poi.hazards);
              try { raidSay(line, 2.8); } catch (e) {}
              try { if (buildSfx) buildSfx.play('raid-warn'); } catch (e) {}
            } else if (verdict === 'hit') {
              riskMap.visit(poi.id, { triggerHazards: false, hasHearth: false });
              for (const h of inDamage) riskMap.resolveHazard(h.id, { poiId: poi.id });
            }
          }
        } catch (e) {}
      }
      if (riskUi && riskUi.isOpen && riskUi.isOpen()) {
        const nowMs = performance.now();
        if (nowMs - lastRiskUiUpdate > 250) {
          lastRiskUiUpdate = nowMs;
          try {
            riskUi.update({
              player: { x: player.x, y: player.y },
              vehicle: player.vehType || player.type || 'skate',
              wallet: inventory,
              day: survivalDay,
            });
          } catch (e) {}
        }
      }
      if (fieldKit && fieldKit.isOpen && fieldKit.isOpen()) {
        const nowKit = performance.now();
        if (nowKit - lastFieldKitUpdate > 500) {
          lastFieldKitUpdate = nowKit;
          try { fieldKit.refresh(); } catch (e) {}
        }
      }
      if (trapVisuals.size) {
        for (const g of trapVisuals.values()) {
          if (!g.userData.flash) continue;
          g.userData.flash = Math.max(0, g.userData.flash - dt * 2.4);
          const f = g.userData.flash;
          g.scale.setScalar(1 + f * 0.55);
          g.position.y = (g.userData.baseY || 0) + Math.sin(f * 18) * 0.004;
        }
      }
    }
    // Day clock always runs (build mode must not stall it at dusk); night systems freeze while building.
    {
      // The day cycle is wall time, not capped sim time: a slow frame rate
      // must not stretch the day into an hour.
      const cycleDt = clockDt === undefined ? dt : clockDt;
      survival.cycle += cycleDt;
      const lenBefore = dayLengthFor(raidDayNow());
      if (survival.cycle >= lenBefore) {
        // Dawn order S0: compute -> save -> commit (never advance the day on an unchecked save).
        const dawnDay = survivalDay + 1;
        if (saveSurvivalStore({ day: dawnDay, emptied: [] })) {
          dawnWarned = false;
          if (survival.nightRaid) survival.nightRaid.atDawn();
          raidEndedAtDawn = true;
          setRaidWarningUi(false);
          survival.cycle -= lenBefore;
          survivalDay = dawnDay;
          if (window.__rsw) window.__rsw.survivalDay = survivalDay;
          // Dawn: refill typed places and cool siege heat, keep the haul in hand.
          if (lootDirector && lootDirectorReady) {
            try {
              lootDirector.onDawn(survivalDay);
              if (survival.loot.refreshPlaces) survival.loot.refreshPlaces();
            } catch (e) { /* keep current places; next refresh retries */ }
          } else {
            survival.loot.load({ inventory: survival.loot.inventory(), empty: [] });
          }
          if (siegeDirector && siegeDirectorReady) {
            try { siegeDirector.rolloverDay(survivalDay); } catch (e) {}
          }
          // Weather wear touches only barricades (max 3% per dawn, never below
          // 1 HP). Comfort is scored for the new day's board buff.
          let weatherWorn = false;
          if (baseHouse) {
            weatherWorn = baseHouse.weatherWear(0.03);
            if (!survivalProfile.flags || typeof survivalProfile.flags !== 'object') survivalProfile.flags = {};
            survivalProfile.flags.baseHouse = baseHouse.serialize();
          }
          const comfortNow = computeComfort();
          state.boardBuffDay = comfortNow.buff ? survivalDay : 0;
          if (!survivalProfile.flags || typeof survivalProfile.flags !== 'object') survivalProfile.flags = {};
          survivalProfile.flags.comfortBuffDay = state.boardBuffDay;
          survivalProfile.flags.comfort = comfortNow;
          saveProfileNow();
          // Dawn yield (slice 4): intact garden plots / water collectors
          // pay out once per dawn (this block runs once per cycle crossing,
          // after the day save above). Reverted if the wallet save fails.
          let yieldLine = '';
          try {
            const y = dawnYield(base && base.listPieces ? base.listPieces() : []);
            if (y.food || y.water) {
              inventory.food = (inventory.food || 0) + y.food;
              inventory.water = (inventory.water || 0) + y.water;
              if (saveInventory()) yieldLine = y.line;
              else {
                inventory.food = Math.max(0, (inventory.food || 0) - y.food);
                inventory.water = Math.max(0, (inventory.water || 0) - y.water);
              }
            }
          } catch (e) { yieldLine = ''; }
          lastHaulSeen = null;
          raidAutoResolved = false;
          raidGoldenWarned = false;
          raidDuskWarned = false;
          raidObjectiveHold = '';
          helpObjectiveHold = '';
          helpObjectiveHoldUntil = 0;
          hideRaidBanner();
          survival.hud.setDay(survivalDay);
          syncVehButtons(); // the new day may unlock the bike / cars
          if (base) refreshPalette();
          // E3a §1.1: store is authoritative (survives reload); shown once here
          // at cycle dawn, then consumed from store+memory so a later restart
          // dawn cannot show it twice. In build mode intro/toast defer to build
          // exit (skyhoist) and the report stays unconsumed until flush.
          const dawnReport = loadSurvivalStore().lastReport || sanitizeSurvivalReport(lastRaidReport);
          if (weatherWorn) {
            const wearLine = 'Weather wear: barricades lost a little HP.';
            if (dawnReport && Array.isArray(dawnReport.lines)) dawnReport.lines.push(wearLine);
            else if (!buildMode) survival.hud.toast(wearLine, 3.5);
          }
          if (yieldLine && dawnReport && Array.isArray(dawnReport.lines)) dawnReport.lines.push(yieldLine);
          // F7: what you banked, then the day-10 homestead card (once), then free roam goes on.
          if (dawnReport && Array.isArray(dawnReport.lines)) {
            const banked = bankedLineNow();
            if (banked) dawnReport.lines.push(banked);
          }
          if (buildMode) {
            const lines = (dawnReport && dawnReport.lines && dawnReport.lines.length) ? dawnReport.lines
              : (yieldLine ? [yieldLine] : null);
            pendingDawn = { day: survivalDay, lines };
          } else {
            if (dawnReport && dawnReport.lines && dawnReport.lines.length) {
              try { f14Fire('dawn'); } catch (e) {}
              survival.hud.intro({ title: 'DAY ' + survivalDay + ' · DAWN REPORT', lines: dawnReport.lines.concat(wakingLinesNow(survivalDay, dawnReport.lines, 0)), seconds: 8 });
            }
            survival.hud.toast('Dawn — day ' + survivalDay + '.' + (comfortNow.buff ? ' Comfortable base: board buff today.' : '')
              + (yieldLine && !(dawnReport && dawnReport.lines && dawnReport.lines.length) ? ' ' + yieldLine : '')
              + (night3WakeLine ? ' ' + night3WakeLine : ''), night3WakeLine ? 7 : 4);
            night3WakeLine = '';
          }
          if (dawnReport && !buildMode) {
            lastRaidReport = null;
            saveSurvivalStore({ lastReport: null });
          }
          const hc = homesteadCard(survivalDay, { shown: !!(survivalProfile.flags && survivalProfile.flags[HOMESTEAD_FLAG]) });
          if (hc.show && !buildMode) showHomesteadCard();
        } else {
          survival.cycle = lenBefore - 1; // retry next ~1s; day never advances unsaved
          if (!dawnWarned) { dawnWarned = true; survival.hud.toast('Dawn not saved — storage unavailable', 4); }
        }
      }
      const day01 = Math.max(0, Math.min(1, survival.cycle / dayLengthFor(raidDayNow())));
      // Clock only moves the sun offset; composeGrade owns the visuals (S1).
      survival.night.setProgress(Math.round(day01 * 1000) / 1000, { offsetOnly: true });
      raidTelegraphTick(day01);
      if (pendingDawn && !buildMode && state.mode === 'play') {
        if (pendingDawn.lines) survival.hud.intro({ title: 'DAY ' + pendingDawn.day + ' · DAWN REPORT', lines: pendingDawn.lines.concat(wakingLinesNow(pendingDawn.day, pendingDawn.lines, 0)), seconds: 8 });
        survival.hud.toast('Dawn — day ' + pendingDawn.day + '.', 4);
        pendingDawn = null;
        lastRaidReport = null;
        saveSurvivalStore({ lastReport: null });
      }
      if (buildMode) {
        if (day01 >= SWARM_NIGHT_AT) exitBuildMode();
      } else {
        if (day01 >= SWARM_NIGHT_AT && isRaidNight() && !raidAutoResolved) {
          raidAutoResolved = true;
          if (survival.nightRaid) {
            let plan = undefined;
            if (siegeDirector && siegeDirectorReady) {
              try { plan = siegeDirector.forecast(survivalDay); } catch (e) { plan = undefined; }
            }
            // F7: the night's enemy kind and ramp plan (Hallow night 1, raider mid, Shepherd on the deadline night).
            plan = { ...(plan || {}), ...nightSpawnPlan(survivalDay, { deadlineNight: deadlineNightNow(), ramp: nightProfile(survivalDay) }) };
            const started = survival.nightRaid.start(survivalDay, plan);
            if (started) { raidEndedAtDawn = false; setRaidWarningUi(true); }
          } else {
            resolveRaidNight('nightfall');
          }
        }
        survival.night.update(dt, player.x, player.y);
        if (campLight && base) {
          let best = null, bestD = Infinity;
          for (const pc of base.listPieces()) {
            if (pc.type !== 'campfire' || pc.hp <= 0) continue;
            const fp = base.footprint(pc.type, pc.cell, pc.rot);
            if (!fp) continue;
            const d = (fp.cx - player.x) * (fp.cx - player.x) + (fp.cy - player.y) * (fp.cy - player.y);
            if (d < bestD) { bestD = d; best = fp; }
          }
          const ramp = Math.max(0, Math.min(1, (day01 - 0.7) / 0.2));
          if (best && ramp > 0 && !govLampOff) {
            const tNow = performance.now() / 1000;
            campLight.intensity = 12 * ramp * (0.9 + 0.08 * Math.sin(tNow * 11) + 0.05 * Math.sin(tNow * 23));
            campLight.position.set(best.cx, groundHeight(best.cx, best.cy) + 1.1, -best.cy);
          } else campLight.intensity = 0;
        }
        if (survival.swarm) survival.swarm.update(dt, day01, cycleDt);
        if (survival.nightRaid) survival.nightRaid.update(dt);
        tickNight3(dt); tickEarlyStory(dt);
      }
    }
  }

  // Live challenge samples (cars/bike only reach 40 mph; the skateboard caps ~22).
  photoTourStampCheck();
  if (player.type !== 'skate' && player.type !== 'walk') chalSet('topSpeed', player.v * 2.237);
  if (state.score >= 500 && !chalDone.has('firstBlood')) chalSet('firstBlood', state.score);

  // The apocalypse emptied US-72: no ambient traffic in survival, so a car
  // cannot pin the skater and bail them every few seconds.
  if (state.survival) {
    if (trafficGroup) trafficGroup.visible = false;
  } else {
    updateTraffic(dt);
  }
  // Survival hides walkers and skips their social/mixer update entirely.
  if (!state.survival) updatePedestrians(dt);

  player.z = followGroundZ(player.z, groundHeight(player.x, player.y), dt);

  const rig = rigs[player.vehType || player.type];
  rig.root.position.set(player.x, player.z + player.lift + trick.air, -player.y);
  rig.root.rotation.y = Math.PI / 2 - player.h;
  // Sit the whole rig on the slope it stands on. One height sample under the
  // middle left a 5.9 m pickup standing level half-buried in a hill and floating
  // at the crest; sampling the four corners and pitching and rolling to them
  // puts every wheel on the surface. Pitch is about the lateral axis (three Z),
  // roll about the forward axis (three X), in that order with yaw outermost.
  rig.root.rotation.order = 'YXZ';
  {
    const half = Math.max(0.4, V.len / 2);
    const across = Math.max(0.25, V.w / 2);
    const rx = Math.cos(player.h), ry = -Math.sin(player.h);
    const hF = groundHeight(player.x + fx * half, player.y + fy * half);
    const hB = groundHeight(player.x - fx * half, player.y - fy * half);
    const hR = groundHeight(player.x + rx * across, player.y + ry * across);
    const hL = groundHeight(player.x - rx * across, player.y - ry * across);
    // Ground contact holds the rig on the surface even when it is airborne only
    // by a hop, so the grade blend fades out while the wheels are off the road.
    const contact = Math.max(0, 1 - (player.lift + trick.air) / 0.25);
    rig.root.rotation.z = lerp(rig.root.rotation.z,
      Math.atan2(hF - hB, half * 2) * contact, 1 - Math.exp(-dt * 9));
    rig.root.rotation.x = lerp(rig.root.rotation.x,
      -Math.atan2(hR - hL, across * 2) * contact, 1 - Math.exp(-dt * 9));
  }
  const speed01 = Math.min(1, player.v / Math.max(1, V.maxV));
  const isCarRig = player.type === 'car' || player.type === 'pickup' || player.type === 'suv';
  const lean = steer * Math.min(1, player.v / 4) * (isCarRig ? 0.05 : 0.2);

  if (rig.deck) {
    // Skateboard: the deck rolls into the carve (about the forward axis, X) and
    // pitches nose-up on the pop or a manual (about the lateral axle, Z). These
    // two were the wrong way round, so a carve pitched the nose and an ollie
    // rolled the deck.
    //
    // The sign: the rig's local +X is forward and +Z is the rider's right, so a
    // positive X rotation drops the right side. Steering right increases the
    // heading toward that same right, and a board carves by leaning INTO the
    // turn, so the roll has the same sign as the steer.
    const roll = steer * 0.26 * Math.min(1, player.v / 5) * (grounded ? 1 : 0.4);
    rig.deck.rotation.x = lerp(rig.deck.rotation.x, roll, 1 - Math.exp(-dt * 9));
    // Manual: pitch about the lateral axle (rotation.z, as the wheels spin)
    // nose-up 25 deg + balance deviation, lifted so the tail truck stays down.
    // The rider is a deck child, so it leans back with the board.
    const manPitch = manual ? (25 + manual.pitch) * Math.PI / 180 : 0;
    // A pop lifts the nose (positive Z raises local +X toward +Y) and the nose
    // comes back down as the air speed turns negative.
    const airPitch = trick.air > 0.02 ? 0.20 * clamp(trick.airV / 4, -1, 1) : 0;
    rig.deck.rotation.z = lerp(rig.deck.rotation.z,
      manual ? manPitch : airPitch, 1 - Math.exp(-dt * 8));
    rig.deck.position.y = manual ? Math.max(0, 0.25 * Math.sin(manPitch))
      : lerp(rig.deck.position.y, 0, 1 - Math.exp(-dt * 8));
    // Board tricks on the board subgroup only (rig frame: X travel/long
    // axis = kickflip roll, Y up = shove-it yaw); landTrick cleared both
    // to 0, so touchdown snaps the board flat / facing forward again.
    if (rig.board) {
      rig.board.rotation.x = trick.flip;
      rig.board.rotation.y = trick.shove;
    }
    rig.lean.rotation.x = lerp(rig.lean.rotation.x, lean, 1 - Math.exp(-dt * 6));
    if (rig.rider) {
      const crouch = 1 - 0.24 * (trick.charge / 0.4) - (trick.air > 0.02 ? 0.1 : 0);
      rig.rider.scale.y = lerp(rig.rider.scale.y, crouch, 1 - Math.exp(-dt * 12));
      const riderLean = (input.gas ? 0.10 : 0.03) + (trick.air > 0.02 ? 0.14 : 0);
      rig.rider.rotation.x = lerp(rig.rider.rotation.x, riderLean, 1 - Math.exp(-dt * 8));
      rig.rider.rotation.z = lerp(rig.rider.rotation.z, manual ? 0.18 : 0, 1 - Math.exp(-dt * 8));
    }
  } else if (rig.cranks) {
    // Bicycle: cranks turn with the drivetrain, the rider leans and turns the bars.
    rig.lean.rotation.x = lerp(rig.lean.rotation.x, lean, 1 - Math.exp(-dt * 6));
    const cadence = Math.max(player.v, input.gas ? 1.6 : 0) / 0.34;
    rig.cranks.rotation.z -= cadence * dt * 0.6;
    if (rig.rider) {
      rig.rider.rotation.y = lerp(rig.rider.rotation.y, steer * 0.12, 1 - Math.exp(-dt * 7));
      rig.rider.rotation.x = lerp(rig.rider.rotation.x, input.gas ? 0.10 : 0.04,
                                 1 - Math.exp(-dt * 6));
      rig.rider.rotation.z = lerp(rig.rider.rotation.z, manual ? 0.15 : 0, 1 - Math.exp(-dt * 8));
    }
    // Wheelie: pitch the whole bike about the rear axle side (rotation.z),
    // front up 20 deg + balance deviation, lifted so the rear wheel stays down.
    const whPitch = manual ? (20 + manual.pitch) * Math.PI / 180 : 0;
    rig.lean.rotation.z = lerp(rig.lean.rotation.z, whPitch, 1 - Math.exp(-dt * 8));
    rig.lean.position.y = manual ? Math.max(0, 0.52 * Math.sin(whPitch))
      : lerp(rig.lean.position.y, 0, 1 - Math.exp(-dt * 8));
  } else if (player.type === 'walk') {
    // On foot: lean gently into turns and slightly forward with walking speed.
    // No vehicle tilt, wheel spin, brake lights or engine branch is touched.
    const sp = Math.min(1, Math.abs(player.v) / VEH.walk.maxV);
    rig.lean.rotation.x = lerp(rig.lean.rotation.x,
      steer * 0.075 * (0.35 + 0.65 * sp), 1 - Math.exp(-dt * 8));
    rig.lean.rotation.z = lerp(rig.lean.rotation.z, -0.028 * sp, 1 - Math.exp(-dt * 8));
    rig.lean.rotation.y = lerp(rig.lean.rotation.y, 0, 1 - Math.exp(-dt * 8));
    rig.lean.position.y = lerp(rig.lean.position.y, 0, 1 - Math.exp(-dt * 8));
    if (rig.rider) {
      rig.rider.rotation.x = lerp(rig.rider.rotation.x, 0, 1 - Math.exp(-dt * 8));
      rig.rider.rotation.y = lerp(rig.rider.rotation.y, 0, 1 - Math.exp(-dt * 8));
      rig.rider.rotation.z = lerp(rig.rider.rotation.z, 0, 1 - Math.exp(-dt * 8));
      rig.rider.scale.y = lerp(rig.rider.scale.y, 1, 1 - Math.exp(-dt * 10));
    }
  } else {
    // Cars: steer the front wheels, roll the body, pitch the nose on the
    // throttle and the brakes, and light the brake lenses only when braking.
    const steerAngle = steer * (0.34 - 0.12 * speed01);
    for (const w of rig.steerWheels) {
      w.group.rotation.y = lerp(w.group.rotation.y, steerAngle, 1 - Math.exp(-dt * 10));
    }
    // Body roll about the forward axis (three X) and nose pitch about the
    // lateral one (three Z). These were the wrong way round, so a corner made
    // the car dive and a braking car leaned onto two wheels. A car leans OUT of
    // a corner, so a right turn (steer > 0) lifts the right side (negative X
    // rotation); the throttle squats the tail and lifts the nose (positive Z),
    // and the brakes dive it.
    rig.lean.rotation.x = lerp(rig.lean.rotation.x, -steer * 0.05 * speed01,
                               1 - Math.exp(-dt * 6));
    const pitch = (input.gas ? 0.022 : 0) + (input.brake && player.v > 0.4 ? -0.030 : 0);
    rig.lean.rotation.z = lerp(rig.lean.rotation.z, pitch, 1 - Math.exp(-dt * 8));
    const braking = input.brake && player.v > 0.3;
    for (const lens of rig.brakeLights) lens.visible = braking;
    // GLB cars have no lens meshes to toggle: their cloned taillight
    // materials carry the same brake state as emissive intensity.
    if (rig.brakeLightMats) {
      for (const m of rig.brakeLightMats) m.emissiveIntensity = braking ? 3.5 : 0.12;
    }
  }

  for (const w of rig.wheels) w.group.rotation.z -= (player.v / w.radius) * dt;
}

const camPos = new THREE.Vector3();
const camTarget = new THREE.Vector3();
let camReady = false;
let houseCamSticky = false;
const chaseCam = createChaseCameraSolver();
let lastGoodCam = null;
let camBoxCache = null;
let camBoxCacheX = NaN;
let camBoxCacheY = NaN;
let layoutCamGrid = null;
let layoutCamGridSrc = null;
const _layoutNearOut = [];
const _layoutNearSeen = new Set();
const _camBoxScratch = [];
let camOccluderX = NaN, camOccluderY = NaN, camOccluderTick = 0, camOccluderKids = -1;
let camOccluderCache = null;
let camOccluderDirty = true;

function snapChaseCamera() {
  camReady = false;
  chaseCam.reset();
  houseCamSticky = false;
  camLosHold = null;
  lastGoodCam = null;
  camBoxCache = null;
  camOccluderDirty = true;
  camOccluderX = NaN;
  camOccluderY = NaN;
  if (!camera || !player) return;
  const fx = Math.sin(player.h || 0), fy = Math.cos(player.h || 0);
  const z = Number.isFinite(player.z) ? player.z : 0;
  const x = Number.isFinite(player.x) ? player.x : 0;
  const y = Number.isFinite(player.y) ? player.y : 0;
  camera.position.set(x - fx * 6.2, z + 2.6, -(y - fy * 6.2));
  camera.lookAt(x + fx * 4, z + 1.2, -(y + fy * 4));
}

const _camTreePts = [];
const _camTreeShells = [];
let _camTreeN = 0;
function cameraTreePoly(x, y, radius) {
  let pts = _camTreePts[_camTreeN];
  if (!pts) {
    pts = [[0, 0], [0, 0], [0, 0], [0, 0], [0, 0], [0, 0], [0, 0], [0, 0]];
    _camTreePts[_camTreeN] = pts;
  }
  for (let i = 0; i < 8; i++) {
    const a = (i / 8) * Math.PI * 2;
    pts[i][0] = x + Math.cos(a) * radius;
    pts[i][1] = y + Math.sin(a) * radius;
  }
  return pts;
}
function takeCameraTreeShell(pts, blocksLos) {
  let shell = _camTreeShells[_camTreeN];
  if (!shell) shell = _camTreeShells[_camTreeN] = { pts: null, cameraOnly: true, blocksLos: false };
  shell.pts = pts;
  shell.cameraOnly = true;
  shell.blocksLos = !!blocksLos;
  _camTreeN += 1;
  return shell;
}

function cameraTreeRadius(tree) {
  const scale = Number.isFinite(tree && tree.scale) ? tree.scale : 1;
  const pine = tree && (tree.kind === 'tall-pine' || tree.kind === 'cluster-pine');
  // Chase height sits inside the oak crown. Keep the lens out of that
  // volume so a wall shoulder does not bury the view in a canopy.
  return (pine ? 1.85 : 2.55) * Math.max(0.7, scale);
}

function cameraTreeShells(px, py, radius = 22) {
  const out = [];
  _camTreeN = 0;
  const grid = worldDressing && worldDressing.model && worldDressing.model.grids
    && worldDressing.model.grids.tree;
  const trees = grid && typeof grid.query === 'function'
    ? grid.query(px, py, radius)
    : ((worldDressing && worldDressing.model && worldDressing.model.trees) || []);
  for (let i = 0; i < trees.length; i++) {
    const t = trees[i];
    if (!t || !Number.isFinite(t.x) || !Number.isFinite(t.y)) continue;
    if (Math.hypot(t.x - px, t.y - py) > radius) continue;
    out.push(takeCameraTreeShell(cameraTreePoly(t.x, t.y, cameraTreeRadius(t)), true));
  }
  // Overgrowth crowns sit at chase-camera height. A wall shoulder that
  // ignores a sapling parks the lens inside the leaves and hides the rider.
  const lensTrees = overgrowth && typeof overgrowth.nearbyLensTrees === 'function'
    ? overgrowth.nearbyLensTrees(px, py, radius)
    : ((overgrowth && typeof overgrowth.nearbyMature === 'function')
      ? overgrowth.nearbyMature(px, py, radius).map((t) => ({ ...t, kind: 'mature' }))
      : []);
  for (let i = 0; i < lensTrees.length; i++) {
    const t = lensTrees[i];
    const scaleR = Number.isFinite(t.scaleR) ? t.scaleR : 0.5;
    let crownR;
    let trunkR;
    if (t.kind === 'sapling') {
      // Sapling lobes reach ~1.4 m at unit scale, and instances grow to ~1.9.
      // The crown keeps the lens out of the leaves. The thin trunk is what
      // actually hides the rider, so line of sight uses that smaller core.
      crownR = Math.max(1.45, 1.2 + scaleR * 1.35);
      trunkR = Math.max(0.42, 0.28 + scaleR * 0.22);
    } else if (t.kind === 'snag') {
      crownR = Math.max(1.05, 0.95 + scaleR * 0.75);
      trunkR = Math.max(0.48, 0.38 + scaleR * 0.2);
    } else {
      const scale = 0.95 + scaleR * 0.7;
      crownR = Math.max(0.95, 0.55 * scale + 0.55);
      trunkR = Math.max(0.55, 0.42 * scale + 0.18);
    }
    out.push(takeCameraTreeShell(cameraTreePoly(t.x, t.y, crownR), false));
    out.push(takeCameraTreeShell(cameraTreePoly(t.x, t.y, trunkR), true));
  }
  return out;
}

function layoutPlacementBB(p) {
  if (!p || !Array.isArray(p.anchor) || !Array.isArray(p.footprint)) return null;
  const pts = footprintPoly(p.anchor, p.footprint, p.yaw, 1.85);
  if (!pts) return null;
  let minx = Infinity, maxx = -Infinity, miny = Infinity, maxy = -Infinity;
  for (let i = 0; i < pts.length; i++) {
    const x = pts[i][0], y = pts[i][1];
    if (x < minx) minx = x;
    if (x > maxx) maxx = x;
    if (y < miny) miny = y;
    if (y > maxy) maxy = y;
  }
  if (![minx, maxx, miny, maxy].every(Number.isFinite)) return null;
  return [minx, maxx, miny, maxy];
}

function layoutPlacementsNear(px, py, radius) {
  const corridor = window.__rsw && window.__rsw.layoutCorridor;
  const placements = corridor && Array.isArray(corridor.placements) ? corridor.placements : [];
  if (!placements.length) return [];
  if (layoutCamGridSrc !== placements) {
    layoutCamGrid = new Grid(32);
    for (let i = 0; i < placements.length; i++) {
      const p = placements[i];
      // Index the padded footprint, not the anchor. A 184 m shed wall sits
      // far from its centre, and an anchor-only cell missed that shell.
      const bb = layoutPlacementBB(p);
      if (bb) layoutCamGrid.addBB(bb, p);
    }
    layoutCamGridSrc = placements;
  }
  _layoutNearOut.length = 0;
  _layoutNearSeen.clear();
  layoutCamGrid.forNear(px, py, radius, (p) => {
    if (!p || _layoutNearSeen.has(p)) return;
    const bb = layoutPlacementBB(p);
    if (bb && bboxDist(bb, px, py) > radius) return;
    _layoutNearSeen.add(p);
    _layoutNearOut.push(p);
  });
  return _layoutNearOut;
}

function cameraCollisionBoxes(px, py) {
  if (camBoxCache && camBoxCacheX === px && camBoxCacheY === py) return camBoxCache;
  _camBoxScratch.length = 0;
  const bbs = _camBoxScratch;
  const insideNow = (baseHouse && baseHouse.insideRoom && baseHouse.insideRoom(px, py))
    || buildingEntry.insideBuilding(px, py);
  const houseInside = !!(baseHouse && (
    (baseHouse.insideRoom && baseHouse.insideRoom(px, py))
    || (baseHouse.spec && houseCameraZone(baseHouse.spec, px, py)
      && px >= baseHouse.spec.body.x0 && px <= baseHouse.spec.body.x1
      && py >= baseHouse.spec.body.y0 && py <= baseHouse.spec.body.y1)
  ));
  if (!collisionGrid) rebuildCollisionGrid();
  collisionSeen.clear();
  collisionGrid.forNear(px, py, 24, bi => {
    if (collisionSeen.has(bi)) return;
    collisionSeen.add(bi);
    const bb = town.buildingBB[bi];
    const pts = town.buildings[bi];
    if (!bb) return;
    if (insideNow && buildingEntry.isOpenIndex(bi)) return;
    // Interior framing owns the house walls. Outside, collide with the thin
    // wall slabs (door gap open) and skip a solid house footprint so the
    // doorway lens can sit in the opening.
    if (houseInside && houseColliderPolys.has(pts)) return;
    // Only nearby shells can touch the chase lens. Sweeping the whole town
    // every frame both hitches the phone and lets a distant AABB steal the boom.
    const nearX = px < bb[0] ? bb[0] - px : (px > bb[1] ? px - bb[1] : 0);
    const nearY = py < bb[2] ? bb[2] - py : (py > bb[3] ? py - bb[3] : 0);
    if (nearX > 22 || nearY > 22) return;
    // Downtown footprints are rotated. The AABB fills the corners outside
    // the real walls, so a walker flush to a storefront was treated as
    // inside the building and the chase lens clipped into the shell.
    if (Array.isArray(pts) && pts.length >= 3) bbs.push({ pts });
    else bbs.push(bb);
  });
  // Outside, the chase lens collides with the solid house shell so it cannot
  // slip through the door gap or sit under the eave. Doorway framing owns
  // the opening once the walker is in the door corridor.
  if (!houseInside && baseHouse && baseHouse.spec && baseHouse.spec.body) {
    const body = baseHouse.spec.body;
    bbs.push([body.x0 - 0.1, body.x1 + 0.1, body.y0 - 0.1, body.y1 + 0.1]);
    // The drawn house, porch and open door stick past the collision body.
    // Keep the lens outside that visual shell even when the walker is under
    // the eave; standing there is still outdoors.
    const steps = baseHouse.spec.steps;
    const doorOpen = typeof baseHouse.isDoorOpen === 'function' && baseHouse.isDoorOpen();
    const visualX1 = Math.max(
      body.x1,
      steps && Number.isFinite(steps.x1) ? steps.x1 : body.x1,
    ) + 0.18;
    bbs.push({
      cameraOnly: true,
      pts: [
        [body.x0 - 0.42, body.y0 - 0.55],
        [visualX1, body.y0 - 0.55],
        [visualX1, body.y1 + 0.55],
        [body.x0 - 0.42, body.y1 + 0.55],
      ],
    });
    // The open leaf only occupies the doorway. Expanding the whole east
    // facade to the door swing parked the chase lens on the shell edge.
    if (doorOpen && Array.isArray(baseHouse.spec.door_scene)) {
      const dy = baseHouse.spec.door_scene[1];
      bbs.push({
        cameraOnly: true,
        pts: [
          [body.x1 - 0.05, dy - 1.15],
          [body.x1 + 1.83, dy - 1.15],
          [body.x1 + 1.83, dy + 1.15],
          [body.x1 - 0.05, dy + 1.15],
        ],
      });
    }
  }
  // Layout visuals (ranch houses, barns) can sit off the collision AABB.
  // Keep the chase lens out of those drawn shells so a wall walk never
  // parks the camera inside a roof.
  const placements = layoutPlacementsNear(px, py, 28);
  const activeIds = layoutVisual && layoutVisual.activeIds;
  for (let i = 0; i < placements.length; i++) {
    const p = placements[i];
    if (!p || !Array.isArray(p.anchor) || !Array.isArray(p.footprint)) continue;
    if (activeIds && activeIds.size && p.id && !activeIds.has(p.id)) continue;
    const ax = Number(p.anchor[0]), ay = Number(p.anchor[1]);
    if (!Number.isFinite(ax) || !Number.isFinite(ay)) continue;
    const shellBB = layoutPlacementBB(p);
    if (shellBB && bboxDist(shellBB, px, py) > 28) continue;
    const raw = footprintPoly(p.anchor, p.footprint, p.yaw);
    if (!raw) continue;
    // Inside the drawn shell the lens stays with the rider. Outside, a padded
    // shell keeps the chase camera off the roof eave.
    if (pointInCollider(px, py, { pts: raw }, 0.35)) {
      bbs.push({ pts: raw, cameraOnly: true, shareWhenInside: true });
    } else {
      const pts = footprintPoly(p.anchor, p.footprint, p.yaw, 1.85);
      if (pts) bbs.push({ pts, cameraOnly: true });
    }
  }
  // Building shoulders used to park the chase lens inside a roadside oak.
  // Those crowns are camera-only: the rider can stand under them.
  const treeShells = cameraTreeShells(px, py, 22);
  for (let i = 0; i < treeShells.length; i++) bbs.push(treeShells[i]);
  camBoxCache = bbs;
  camBoxCacheX = px;
  camBoxCacheY = py;
  return bbs;
}

const camLosRay = new THREE.Raycaster();
const camLosOrigin = new THREE.Vector3();
const camLosDir = new THREE.Vector3();
const camLosTarget = new THREE.Vector3();
let camLosHold = null;

function cameraOccluderRoots() {
  if (!camOccluderDirty && camOccluderCache) return camOccluderCache;
  const roots = [];
  const house = scene.getObjectByName('base-house');
  if (house) roots.push(house);
  if (layoutVisual && layoutVisual.group) {
    // Cull around the rider. The previous camera pose can still be across
    // town on the first play frame, which used to drop every nearby wall.
    const cx = Number.isFinite(player.x) ? player.x : camera.position.x;
    const cz = Number.isFinite(player.y) ? -player.y : camera.position.z;
    layoutVisual.group.traverse((obj) => {
      if (!obj || !obj.isMesh || !obj.visible) return;
      // Ink shells are inverted hulls. They inflate every camera ray and
      // hitch the phone as soon as the rider reaches a downtown wall.
      if ((obj.name || '').includes('ink')) return;
      const sphere = obj.geometry && obj.geometry.boundingSphere;
      if (sphere && Number.isFinite(sphere.radius)) {
        const dx = sphere.center.x - cx, dz = sphere.center.z - cz;
        if (Math.hypot(dx, dz) > sphere.radius + 22) return;
      }
      roots.push(obj);
    });
  }
  camOccluderCache = roots;
  camOccluderDirty = false;
  return roots;
}

function cameraRayHits(ox, oy, oh, tx, ty, th, roots) {
  camLosOrigin.set(ox, oh, -oy);
  camLosTarget.set(tx, th, -ty);
  camLosDir.copy(camLosTarget).sub(camLosOrigin);
  const dist = camLosDir.length();
  if (dist < 0.2) return true;
  camLosDir.multiplyScalar(1 / dist);
  camLosRay.set(camLosOrigin, camLosDir);
  camLosRay.near = 0.04;
  camLosRay.far = Math.max(0.08, dist - 0.22);
  const hits = camLosRay.intersectObjects(roots, true);
  for (let i = 0; i < hits.length; i++) {
    const obj = hits[i].object;
    if (!obj || !obj.visible) continue;
    if (obj.isMesh) return true;
  }
  return false;
}

function cameraUnderRoof(camX, camH, camY, layoutOnly = false) {
  const roots = layoutOnly
    ? cameraOccluderRoots().filter((obj) => obj && obj.isMesh)
    : cameraOccluderRoots();
  if (!roots.length) return false;
  scene.updateMatrixWorld(true);
  // Roof faces point up, so an upward ray from under the eave can miss.
  // Drop a ray from above and see whether a slab sits over the lens.
  camLosOrigin.set(camX, camH + 6.0, -camY);
  camLosDir.set(0, -1, 0);
  camLosRay.set(camLosOrigin, camLosDir);
  camLosRay.near = 0.02;
  camLosRay.far = 6.15;
  const hits = camLosRay.intersectObjects(roots, true);
  for (let i = 0; i < hits.length; i++) {
    const hit = hits[i];
    if (!hit.object || !hit.object.visible || !hit.object.isMesh) continue;
    if ((hit.object.name || '').includes('ink')) continue;
    if (hit.point.y > camH + 0.14) return true;
  }
  return false;
}

function cameraForwardBlocked(camX, camH, camY, lookX, lookH, lookY) {
  const roots = cameraOccluderRoots();
  if (!roots.length) return false;
  scene.updateMatrixWorld(true);
  camLosOrigin.set(camX, camH, -camY);
  camLosTarget.set(lookX, lookH, -lookY);
  camLosDir.copy(camLosTarget).sub(camLosOrigin);
  const dist = camLosDir.length();
  if (dist < 0.2) return true;
  camLosDir.multiplyScalar(1 / dist);
  camLosRay.set(camLosOrigin, camLosDir);
  camLosRay.near = 0.02;
  camLosRay.far = Math.min(1.15, Math.max(0.12, dist - 0.2));
  const hits = camLosRay.intersectObjects(roots, true);
  return hits.some((hit) => hit.object && hit.object.visible && hit.object.isMesh);
}

function sharedCameraClear(camX, camH, camY, px, py, lookH) {
  if (Math.hypot(camX - px, camY - py) < 2.05) return false;
  if (cameraClipped(camX, camH, camY)) return false;
  if (cameraForwardBlocked(camX, camH, camY, px, lookH, py)) return false;
  return cameraSeesPlayer3D(camX, camH, camY, px, py, lookH);
}

function keepCameraInsideSharedShell(camX, camY, camH, px, py, heading, lookH) {
  const bbs = cameraCollisionBoxes(px, py);
  const sharing = bbs.some((c) => c && c.shareWhenInside && pointInCollider(px, py, c, 0));
  const underRoof = cameraUnderRoof(px, (player.z || 0) + 1.15, py, true);
  if (!sharing && !underRoof) {
    return { x: camX, y: camY };
  }
  const probeH = Math.min(camH, (player.z || 0) + 1.52);
  // The ranch footprint is coarser than the drawn roof. A lens that already
  // frames the rider from the yard must stay there; pulling it into the
  // polygon parks the camera in the eave and fills the phone view.
  const behind = {
    x: px - Math.sin(heading) * 2.7,
    y: py - Math.cos(heading) * 2.7,
  };
  const behindClear = sharedCameraClear(behind.x, probeH, behind.y, px, py, lookH);
  const offBehind = Math.hypot(camX - behind.x, camY - behind.y);
  // Under the eave a short shoulder can still pass a centre ray and yet fill
  // the phone with roof. If the behind boom is clear, keep that framing.
  if (behindClear && (underRoof || offBehind > 0.35)) {
    return behind;
  }
  if (sharedCameraClear(camX, camH, camY, px, py, lookH)) {
    return { x: camX, y: camY };
  }
  let best = null;
  for (let dist = 3.2; dist >= 2.15; dist -= 0.25) {
    for (let deg = 0; deg <= 150; deg += 15) {
      for (const side of deg === 0 ? [0] : [1, -1]) {
        const az = heading + side * deg * Math.PI / 180;
        const cx = px - Math.sin(az) * dist;
        const cy = py - Math.cos(az) * dist;
        if (!sharedCameraClear(cx, probeH, cy, px, py, lookH)) continue;
        const score = dist * 0.2 - Math.abs(side * deg) * 0.05;
        if (!best || score > best.score) best = { x: cx, y: cy, score };
      }
    }
    if (best) break;
  }
  if (best) return { x: best.x, y: best.y };
  return behind;
}

function layoutCeilingHeight(x, y, minH) {
  const roots = (layoutVisual && layoutVisual.group) ? [layoutVisual.group] : [];
  if (!roots.length) return Infinity;
  scene.updateMatrixWorld(true);
  camLosOrigin.set(x, minH + 5.5, -y);
  camLosDir.set(0, -1, 0);
  camLosRay.set(camLosOrigin, camLosDir);
  camLosRay.near = 0.02;
  camLosRay.far = 5.7;
  const hits = camLosRay.intersectObjects(roots, true);
  let best = Infinity;
  for (let i = 0; i < hits.length; i++) {
    const hit = hits[i];
    if (!hit.object || !hit.object.visible || !hit.object.isMesh) continue;
    if (hit.point.y > minH + 0.2 && hit.point.y < best) best = hit.point.y;
  }
  return best;
}

function cameraClipped(camX, camH, camY) {
  const roots = cameraOccluderRoots();
  if (!roots.length) return false;
  scene.updateMatrixWorld(true);
  const dirs = [[1, 0, 0], [-1, 0, 0], [0, 0, 1], [0, 0, -1], [0, 1, 0], [0, -1, 0]];
  let hits = 0;
  for (let i = 0; i < dirs.length; i++) {
    camLosOrigin.set(camX, camH, -camY);
    camLosDir.set(dirs[i][0], dirs[i][1], dirs[i][2]);
    camLosRay.set(camLosOrigin, camLosDir);
    camLosRay.near = 0.01;
    camLosRay.far = 0.55;
    const found = camLosRay.intersectObjects(roots, true);
    if (found.some((hit) => hit.object && hit.object.visible && hit.object.isMesh)) hits += 1;
  }
  return hits >= 1;
}

function cameraSeesPlayer3D(camX, camH, camY, px, py, lookH) {
  const roots = cameraOccluderRoots();
  if (!roots.length) return true;
  scene.updateMatrixWorld(true);
  const dx = px - camX, dy = py - camY;
  const len = Math.hypot(dx, dy) || 1;
  const sx = -dy / len, sy = dx / len;
  // A centre ray can miss a door leaf or porch post that still fills the
  // phone view. Probe a short cross so those occluders count as blocked.
  const probes = [[0, 0], [0.22, 0], [-0.22, 0], [0, 0.16], [0, -0.12]];
  for (let i = 0; i < probes.length; i++) {
    const [lat, up] = probes[i];
    if (cameraRayHits(
      camX + sx * lat, camY + sy * lat, camH + up,
      px + sx * lat * 0.35, py + sy * lat * 0.35, lookH,
      roots,
    )) return false;
  }
  return true;
}

function rescueCameraLineOfSight(camX, camY, camH, pose, px, py, interiorCam, roofCam) {
  if (roofCam || (interiorCam && !interiorCam.doorway && !interiorCam.approach)) {
    camLosHold = null;
    return { x: camX, y: camY, h: camH };
  }
  const lookH = pose.lookH;
  const bbs = cameraCollisionBoxes(px, py);
  const nearShell = cameraClearance(px, py, bbs) < 7.5
    || cameraClearance(camX, camY, bbs) < 2.4;
  if (!nearShell) {
    camLosHold = null;
    return { x: camX, y: camY, h: camH };
  }
  const playerUnderRoof = cameraUnderRoof(px, (player.z || 0) + 1.15, py, true);
  const buried = cameraInsideAny(camX, camY, bbs, 0.04)
    || cameraUnderRoof(camX, camH, camY)
    || Math.hypot(camX - px, camY - py) < 2.05
    || cameraClipped(camX, camH, camY)
    || (playerUnderRoof && camH > (player.z || 0) + 1.62);
  const blocked = buried
    || !cameraSeesPlayer3D(camX, camH, camY, px, py, lookH)
    || cameraCrossesShell(camX, camY, px, py, bbs, 0.02);
  if (!blocked) {
    camLosHold = null;
    return { x: camX, y: camY, h: camH };
  }
  const baseAz = Math.atan2(px - camX, py - camY);
  const baseDist = Math.max(1.18, Math.hypot(camX - px, camY - py));
  const insideShell = cameraInsideAny(px, py, bbs, 0) || cameraInsideAny(camX, camY, bbs, 0.02);
  const lowH = (player.z || 0) + 1.52;
  const candidates = [];
  const pushCand = (x, y, h) => { candidates.push({ x, y, h }); };
  if (insideShell || playerUnderRoof) {
    pushCand(camX, camY, lowH);
  } else {
    pushCand(camX, camY, camH + 0.55);
    pushCand(camX, camY, Math.max(camH, (player.z || 0) + 2.35));
  }
  for (const dist of [baseDist, Math.max(1.35, baseDist * 0.72), 1.55, 2.2, 2.8, 3.6, 4.4]) {
    for (let deg = 12; deg <= 168; deg += 12) {
      for (const side of [1, -1]) {
        const az = baseAz + side * deg * Math.PI / 180;
        const cx = px - Math.sin(az) * dist;
        const cy = py - Math.cos(az) * dist;
        pushCand(cx, cy, (insideShell || playerUnderRoof) ? lowH : camH);
        if (!insideShell && !playerUnderRoof) pushCand(cx, cy, camH + 0.45);
      }
    }
  }
  if (camLosHold) pushCand(camLosHold.x, camLosHold.y, camLosHold.h);
  let best = null;
  for (let i = 0; i < candidates.length; i++) {
    const c = candidates[i];
    const dist = Math.hypot(c.x - px, c.y - py);
    if (dist < 2.05) continue;
    if (cameraClipped(c.x, c.h, c.y)) continue;
    if (!cameraSeesPlayer3D(c.x, c.h, c.y, px, py, lookH)) continue;
    const underRoof = cameraUnderRoof(c.x, c.h, c.y);
    if (underRoof && !playerInsideAny(px, py, bbs, 0.02)) continue;
    // A 2D shell can disagree with the drawn mesh. If the rider is visible,
    // keep the pose; otherwise do not park the lens on the far side of a wall.
    if (cameraCrossesShell(c.x, c.y, px, py, bbs, 0.02)
        && !cameraInsideAny(px, py, bbs, 0.02)) continue;
    const stick = camLosHold ? Math.hypot(c.x - camLosHold.x, c.y - camLosHold.y) : 0;
    const candAz = Math.atan2(px - c.x, py - c.y);
    const headingCost = Math.abs(Math.atan2(Math.sin(candAz - baseAz), Math.cos(candAz - baseAz)));
    const score = -Math.abs(dist - 3.1) * 0.85 - headingCost * 1.4
      - Math.hypot(c.x - camX, c.y - camY) * 0.15 - stick * 0.2
      - (underRoof && !playerUnderRoof ? 4.5 : 0);
    if (!best || score > best.score) best = { ...c, score, dist };
  }
  if (!best) {
    // Last resort inside a drawn shell: drop under the roof and stay with
    // the walker rather than leaving the lens buried in the ceiling.
    if (playerInsideAny(px, py, bbs, 0)) {
      return { x: camX, y: camY, h: Math.min(camH, (player.z || 0) + 1.58) };
    }
    return { x: camX, y: camY, h: camH };
  }
  camLosHold = { x: best.x, y: best.y, h: best.h };
  // Seat the clear pose immediately. A partial damp left the lens inside
  // the open door because the next solver frame started from the blocked boom.
  return { x: best.x, y: best.y, h: best.h };
}

function updateCamera(dt) {
  if (compare.active) {
    const spot = compare.spot;
    const h = spot.yaw * Math.PI / 180;
    const fx = Math.sin(h), fz = -Math.cos(h);
    const gy = groundHeight(spot.x, spot.y);
    camera.position.set(spot.x, gy + EYE_HEIGHT_M, -spot.y);
    camera.lookAt(spot.x + fx * 10, gy + EYE_HEIGHT_M - 0.15, -spot.y + fz * 10);
    sky.position.copy(camera.position);
    sun.position.set(spot.x + SUN_OFFSET.x, SUN_OFFSET.y, -spot.y + SUN_OFFSET.z);
    sun.target.position.set(spot.x, 0, -spot.y);
    sun.target.updateMatrixWorld();
    return;
  }
  const V = VEH[player.vehType || player.type];
  // Speed pull-back: chase distance grows ~16% toward max speed (was absent;
  // only FOV widened). Uses |v| so it also eases out in reverse.
  const pullAmt = (player.type === 'walk' || player.type === 'skate' || player.type === 'bike') ? 0.28 : 0.22;
  const spdPull = 1 + pullAmt * clamp(Math.abs(player.v) / Math.max(1, V.maxV), 0, 1);
  const dist = V.cam * camLook.zoom * spdPull;
  const px = player.x, py = player.y;

  // A roof rail puts the rider above the footprint, so the 2D wall ray would
  // pull the camera into the roof. Let the roof camera sit back and show the rail.
  const roofCam = !!(grind && grind.spot && grind.spot.roofAccess) || player.lift > 1.5;
  const housePose = (!roofCam && state.survival && baseHouse)
    ? houseInteriorCamera(baseHouse.spec, player, houseCamSticky)
    : null;
  houseCamSticky = !!housePose;
  const interiorCam = (!roofCam && state.survival) ? (
    housePose || buildingEntry.interiorCamera(player)
  ) : null;
  const base = player.z + player.lift + trick.air;
  camOccluderTick += 1;
  const occluderKids = layoutVisual && layoutVisual.group ? layoutVisual.group.children.length : 0;
  const occluderMove = Math.hypot(px - camOccluderX, py - camOccluderY);
  if (!Number.isFinite(occluderMove) || occluderMove > 1.25
      || occluderKids !== camOccluderKids || camOccluderTick >= 10) {
    camOccluderDirty = true;
    camOccluderX = px;
    camOccluderY = py;
    camOccluderKids = occluderKids;
    camOccluderTick = 0;
  }
  const hadCam = camReady;
  const prevCamX = chaseCam.state.camX;
  const prevCamY = chaseCam.state.camY;
  const pose = chaseCam.step(dt, {
    x: px, y: py, h: player.h, yaw: camLook.yaw, pitch: camLook.pitch,
    dist, camH: V.camH || 1, look: V.look || 1.05, shoulder: V.shoulder || 0, base,
    bbs: cameraCollisionBoxes(px, py),
    interior: interiorCam, roofCam,
    juice: gameJuice,
  });
  camReady = true;
  let camX = pose.camX, camY = pose.camY, camH = pose.camH;
  if (doorShakeT > 0) {
    const shake = doorShakeT * 0.18;
    camX += Math.sin(doorShakeT * 70) * shake;
    camH += Math.cos(doorShakeT * 55) * shake * 0.4;
  }
  const camFar = Math.hypot(camX - px, camY - py) > 18;
  const rescued = camFar
    ? { x: camX, y: camY, h: camH }
    : rescueCameraLineOfSight(camX, camY, camH, pose, px, py, interiorCam, roofCam);
  camX = rescued.x;
  camY = rescued.y;
  camH = rescued.h;
  // Under a layout roof the rider is hidden from an exterior lens. Keep the
  // camera with them, below the ceiling, instead of clipping into the roof.
  const camBoxes = cameraCollisionBoxes(px, py);
  let inSharedShell = false;
  for (let i = 0; i < camBoxes.length; i++) {
    const c = camBoxes[i];
    if (c && c.shareWhenInside && pointInCollider(px, py, c, 0)) { inSharedShell = true; break; }
  }
  if (!roofCam && (inSharedShell || cameraUnderRoof(px, (player.z || 0) + 1.15, py, true))) {
    const kept = keepCameraInsideSharedShell(camX, camY, camH, px, py, player.h, pose.lookH);
    camX = kept.x;
    camY = kept.y;
    // A chase-height lens on the eave edge still looks into the roof even
    // when a downward ray misses the slab. Drop under the overhang so the
    // rider stays framed instead of filling the phone with the ceiling.
    const playerUnder = cameraUnderRoof(px, (player.z || 0) + 1.15, py, true);
    const camUnder = cameraUnderRoof(camX, camH, camY, true);
    if (playerUnder || camUnder) {
      const ceiling = layoutCeilingHeight(camX, camY, (player.z || 0) + 1.2);
      const floorH = (player.z || 0) + 1.42;
      const eaveH = (player.z || 0) + 1.52;
      const roofCap = Number.isFinite(ceiling) ? ceiling - 0.28 : eaveH;
      // Hard-cap under the eave. Rescue used to reseat chase height every
      // frame, so a damped drop never accumulated and the lens stayed on
      // the roof looking down at a hidden rider.
      camH = Math.max(floorH, Math.min(camH, roofCap, eaveH));
    }
    // Under the eave the chase look-ahead aims into the roof. Keep the
    // rider in frame instead of filling the phone with the ceiling.
    pose.lookX = px;
    pose.lookY = py;
    pose.lookH = (player.z || 0) + 1.15;
  }
  // Rescue and roof recovery can find a clear pose several metres away.
  // Ease onto it so a wall graze or doorway pass never teleports the lens.
  // A detached lens (run start, death respawn) must snap: crawling 0.62 m
  // per frame across town is the phone "camera crash".
  const detached = !Number.isFinite(prevCamX) || !Number.isFinite(prevCamY)
    || Math.hypot(prevCamX - px, prevCamY - py) > 18;
  if (hadCam && pose.mode !== 'interior' && !detached) {
    const dx = camX - prevCamX, dy = camY - prevCamY;
    const jump = Math.hypot(dx, dy);
    const maxStep = 0.62;
    if (jump > maxStep) {
      camX = prevCamX + dx * maxStep / jump;
      camY = prevCamY + dy * maxStep / jump;
    }
  }
  // The 0.62 m ease can land the lens inside a wall while it catches a
  // shoulder rescue. Push an exterior camera back out before it is drawn.
  if (pose.mode === 'chase' && !roofCam && Number.isFinite(camX) && Number.isFinite(camY)) {
    const shellBoxes = cameraCollisionBoxes(px, py);
    if (!playerInsideAny(px, py, shellBoxes, 0)
        && (cameraInsideAny(camX, camY, shellBoxes, 0.02)
          || cameraCrossesShell(camX, camY, px, py, shellBoxes, 0.02))) {
      const cleared = pushCameraClearOfAabbs(camX, camY, shellBoxes);
      if (cleared && Number.isFinite(cleared.x) && Number.isFinite(cleared.y)) {
        camX = cleared.x;
        camY = cleared.y;
      }
    }
  }
  if (![camX, camY, camH, pose.lookX, pose.lookY, pose.lookH, px, py].every(Number.isFinite)) {
    if (lastGoodCam) {
      camX = lastGoodCam.x;
      camY = lastGoodCam.y;
      camH = lastGoodCam.h;
      pose.lookX = lastGoodCam.lookX;
      pose.lookY = lastGoodCam.lookY;
      pose.lookH = lastGoodCam.lookH;
    } else {
      const fx = Math.sin(player.h || 0), fy = Math.cos(player.h || 0);
      camX = px - fx * 3.7;
      camY = py - fy * 3.7;
      camH = (Number.isFinite(player.z) ? player.z : 0) + 2.1;
      pose.lookX = px;
      pose.lookY = py;
      pose.lookH = (Number.isFinite(player.z) ? player.z : 0) + 1.15;
    }
  }
  chaseCam.state.camX = camX;
  chaseCam.state.camY = camY;
  chaseCam.state.camH = camH;
  chaseCam.state.dist = Math.hypot(camX - px, camY - py);
  camPos.set(camX, camH, -camY);
  camTarget.set(pose.lookX, pose.lookH, -pose.lookY);
  if (camPos.distanceToSquared(camTarget) < 1e-8) {
    camTarget.x += 0.05;
    camTarget.z -= 0.05;
  }
  camera.position.copy(camPos);
  // Landing dip: a post-step offset on the copied position (camPos/camTarget
  // and the drag-orbit math above are untouched). The sine envelope starts
  // and ends at 0 so a trick landing never snaps the lens down.
  if (camDipT > 0) {
    camDipT = Math.max(0, camDipT - dt);
    camera.position.y -= landingDipOffset(camDipT);
  }
  camera.lookAt(camTarget);
  if ([camera.position.x, camera.position.y, camera.position.z,
       camera.quaternion.x, camera.quaternion.y, camera.quaternion.z, camera.quaternion.w]
      .every(Number.isFinite)) {
    if (!lastGoodCam) lastGoodCam = { x: 0, y: 0, h: 0, lookX: 0, lookY: 0, lookH: 0 };
    lastGoodCam.x = camX;
    lastGoodCam.y = camY;
    lastGoodCam.h = camH;
    lastGoodCam.lookX = pose.lookX;
    lastGoodCam.lookY = pose.lookY;
    lastGoodCam.lookH = pose.lookH;
  } else if (lastGoodCam) {
    camera.position.set(lastGoodCam.x, lastGoodCam.h, -lastGoodCam.y);
    camera.lookAt(lastGoodCam.lookX, lastGoodCam.lookH, -lastGoodCam.lookY);
  }
  // Speed FOV: +5 skate / +10 bike+cars at full speed, smoothly lerped.
  const spd01 = clamp(player.v / Math.max(1, V.maxV), 0, 1);
  const portraitBonus = camera.aspect < 1 ? clamp((1 - camera.aspect) * 18, 0, 11) : 0;
  const juiceFov = (gameJuice.camSample && Number(gameJuice.camSample.fovAdd)) || 0;
  const wantFov = Math.min(84, V.fov + portraitBonus + spd01 * (player.type === 'skate' ? 5 : player.type === 'walk' ? 3 : 10) + juiceFov);
  if (gameJuice.camSample && gameJuice.camSample.roll) {
    camera.rotateZ(gameJuice.camSample.roll);
  }
  if (Math.abs(camera.fov - wantFov) > 0.05) {
    camera.fov += (wantFov - camera.fov) * (1 - Math.exp(-dt * 4));
    camera.updateProjectionMatrix();
  }

  // Recentre the look when rolling.
  if (player.v > 1) camLook.yaw *= Math.exp(-dt * 0.9);

  sky.position.copy(camera.position);
  if (!state.survival) sun.position.set(player.x + SUN_OFFSET.x, SUN_OFFSET.y, -player.y + SUN_OFFSET.z); // survival: night.update owns the sun
  sun.target.position.set(player.x, 0, -player.y);
  sun.target.updateMatrixWorld();
  tickShadowMap();
}

// Snap the shadow frustum to texels and refresh at most every other phone
// frame, or whenever the player/sun moved enough to matter.
let shadowTick = 0, shadowLastX = Infinity, shadowLastY = Infinity;
function tickShadowMap() {
  if (!sun.castShadow || govShadowOff) return;
  shadowTick++;
  const moved = Math.hypot(player.x - shadowLastX, player.y - shadowLastY);
  const phone = COARSE_POINTER || PHONE_SUSTAINED;
  // Desktop refreshes whenever the light moves. Phones only refresh after
  // a real move, and at most 15 times a second — a shadow pass every other
  // frame is what makes a long skate get heavier.
  const due = phone
    ? (moved > 1.1 && shadowTick % 4 === 0)
    : true;
  if (!due) return;
  shadowLastX = player.x;
  shadowLastY = player.y;
  const mapSize = sun.shadow.mapSize.x || 1024;
  const frustum = (sun.shadow.camera.right - sun.shadow.camera.left) || 96;
  const texel = frustum / mapSize;
  sun.target.position.x = Math.round(sun.target.position.x / texel) * texel;
  sun.target.position.z = Math.round(sun.target.position.z / texel) * texel;
  sun.shadow.camera.updateProjectionMatrix();
  renderer.shadowMap.needsUpdate = true;
}

// F11 fix: put the player on a world point (the 1205 lot after the ending).
// placePlayer() takes no arguments and uses the survival spawn; do not use it
// for a site move.
function placePlayerAt(x, y) {
  player.x = Number(x); player.y = Number(y);
  player.v = 0;
  player.z = groundHeight(player.x, player.y);
  snapChaseCamera();
  return { x: player.x, y: player.y, z: player.z };
}
// Start downtown, in the street, facing along it; fall back to the widest road nearest
// the OSM origin if the data has no downtown block.
function placePlayer() {
  // Survival starts at the town sign; the skate run still starts downtown.
  if (state.survival && survival) {
    player.x = survival.spawn.x;
    player.y = survival.spawn.y;
    player.h = survival.spawn.h;
    player.z = groundHeight(player.x, player.y);
    return;
  }
  if (town.spawn) {
    player.x = town.spawn.x;
    player.y = town.spawn.y;
    player.h = town.spawn.h;
    player.z = groundHeight(player.x, player.y);
    return;
  }
  let best = null;
  let bd = Infinity;
  for (const r of town.roads) {
    const width = roadWidth(r);
    if (width < 9 || r.pts.length < 3) continue;
    for (let i = 1; i < r.pts.length - 1; i++) {
      const d = Math.hypot(r.pts[i][0], r.pts[i][1]);
      if (d < bd) { bd = d; best = { road: r, i }; }
    }
  }
  if (!best) {
    player.x = 0;
    player.y = 0;
    player.h = 0;
    return;
  }
  const a = best.road.pts[best.i - 1];
  const b = best.road.pts[best.i + 1];
  player.x = best.road.pts[best.i][0];
  player.y = best.road.pts[best.i][1];
  player.h = Math.atan2(b[0] - a[0], b[1] - a[1]);
  player.z = groundHeight(player.x, player.y);
}

// Night swarm: simple Hollow actors that spawn around the player after dusk,
// chase on foot, and hit at contact range. E swings at the nearest one. They
// use the same pushOut as the player, so a closed gate or fence stops them.
// ---- F4a: combat feel drill, aim lock and reticle -------------------------
// A small staged fight of 1-3 enemies (Hallow, raider, Shepherd) built from
// the repo's existing models (hollow-swarm, raider-night, npc-shepherd) with a
// box-figure fallback. It reuses the real swing / gun / dodge / reload paths
// and never touches the mission, reward or journal code.
let f4Drill = null, f4DrillGroup = null, f4ModelsRequested = false;
const f4Figures = new Map();
let f4Lock = null, f4ReticleOn = false, f4Vec = null;

function f4GunOut() {
  const def = weapons && weapons.activeDef ? weapons.activeDef() : null;
  return !!(state.mode === 'play' && state.survival && !buildMode && playerDownT <= 0 && def && def.kind === 'gun');
}

function f4GunTargets() {
  const out = [];
  const add = (list, source) => {
    if (!Array.isArray(list)) return;
    for (let i = 0; i < list.length; i++) {
      const a = list[i];
      if (!a || !Number.isFinite(Number(a.x)) || !Number.isFinite(Number(a.y))) continue;
      if (Number.isFinite(Number(a.hp)) && Number(a.hp) <= 0) continue;
      out.push({ x: Number(a.x), y: Number(a.y), hp: a.hp, kind: a.kind || source, source });
    }
  };
  if (survival && survival.swarm && typeof survival.swarm.listActors === 'function') add(survival.swarm.listActors(), 'swarm');
  if (survival && survival.nightRaid && typeof survival.nightRaid.isActive === 'function' && survival.nightRaid.isActive()
      && typeof survival.nightRaid.listActors === 'function') add(survival.nightRaid.listActors(), 'raid');
  if (f4Drill) add(f4Drill.listActors(), 'drill');
  return out;
}

// Reticle + soft aim lock: nearest target in a 25 degree cone within 14 m.
// When locked, the player turns gently toward it and the shot goes to it.
function tickF4Gun(dt) {
  const hud = survival && survival.hud;
  if (!f4GunOut()) {
    f4Lock = null;
    if (f4ReticleOn) { if (hud && hud.setReticle) hud.setReticle(null); f4ReticleOn = false; }
    return;
  }
  const targets = f4GunTargets();
  const lock = aimLock(player.h, player.x, player.y, targets);
  if (lock) {
    const tgt = targets[lock.index];
    f4Lock = { ...lock, source: tgt ? tgt.source : null };
    player.h = aimTurn(player.h, lock.bearing, dt);
  } else f4Lock = null;
  if (!hud || typeof hud.setReticle !== 'function') return;
  const w = typeof window !== 'undefined' ? window.innerWidth : 390;
  const h = typeof window !== 'undefined' ? window.innerHeight : 844;
  let sx = w / 2, sy = h * 0.44;
  if (f4Lock) {
    if (!f4Vec) f4Vec = new THREE.Vector3();
    const gz = groundHeight(f4Lock.x, f4Lock.y);
    f4Vec.set(f4Lock.x, (Number.isFinite(gz) ? gz : 0) + 1.15, -f4Lock.y).project(camera);
    if (f4Vec.z < 1 && Number.isFinite(f4Vec.x) && Number.isFinite(f4Vec.y)) {
      sx = (f4Vec.x * 0.5 + 0.5) * w;
      sy = (-f4Vec.y * 0.5 + 0.5) * h;
    }
  }
  hud.setReticle({ x: sx, y: sy, locked: !!f4Lock });
  f4ReticleOn = true;
}

function f4MakeFigure(kind) {
  const k = ENEMY_KINDS[kind] || ENEMY_KINDS.hallow;
  const fig = makeFigure(k.fallbackColor, k.fallbackEye);
  fig.userData.f4Kind = kind;
  const tpl = storyModelTemplate(k.modelId);
  if (tpl) upgradeStoryFigure(fig, k.modelId, false);
  else if (!f4ModelsRequested) {
    f4ModelsRequested = true;
    try {
      modelPack.ensure([k.modelId]).then(() => {
        for (const e of f4Figures.values()) {
          const kk = ENEMY_KINDS[e.kind];
          if (kk) upgradeStoryFigure(e.fig, kk.modelId, false);
          // upgradeStoryFigure clears children: put the tell ring back.
          if (e.ring && e.ring.parent !== e.fig) e.fig.add(e.ring);
        }
      }).catch(() => {});
    } catch (e) { /* fallback figure stays */ }
  }
  // Wind-up tell: a muted rust ring at the feet that fills with the hold.
  const ring = new THREE.Mesh(
    new THREE.RingGeometry(0.55, 0.78, 20),
    new THREE.MeshBasicMaterial({ color: 0xb35c3e, transparent: true, opacity: 0, side: THREE.DoubleSide, depthWrite: false }),
  );
  ring.rotation.x = -Math.PI / 2;
  ring.position.y = 0.05;
  ring.name = 'f4-telegraph';
  ring.visible = false;
  fig.add(ring);
  return { fig, ring };
}

function ensureF4Drill() {
  if (f4Drill) return f4Drill;
  f4DrillGroup = new THREE.Group();
  f4DrillGroup.name = 'f4-drill';
  scene.add(f4DrillGroup);
  f4Drill = createDrillFight({
    collide: (x, y, r) => collideBodyPush(x, y, r),
    onCue: (kind, phase) => { const c = kindCue(kind, phase); if (c) sound(c); },
    onPlayerHit: (kind, dmg, x, y) => {
      const res = hurtPlayer(dmg, x, y);
      if (!survival || !survival.hud) return;
      const label = ENEMY_KINDS[kind] ? ENEMY_KINDS[kind].label : 'Enemy';
      if (res.damage <= 0) survival.hud.toast(res.dodged ? 'Dodged the ' + label + '.' : 'Missed.', 1.1);
      else survival.hud.toast(res.blocked ? 'Blocked the ' + label + '.' : label + ' hit you.', 1.2);
    },
  });
  return f4Drill;
}

// Stage a fight: 1-3 enemies in front of the player. `dist` defaults to the
// kind's fighting distance (Hallow 2.6 m, raider 8 m, Shepherd 8 m).
function f4Spawn(kind, count, dist) {
  const k = ENEMY_KINDS[kind];
  if (!k) return 0;
  ensureF4Drill();
  if (!f4DrillGroup) return 0;
  const n = Math.max(1, Math.min(6, Math.round(Number(count) || 1)));
  const d = Math.max(1.4, Number(dist) || (kind === 'hallow' ? 2.6 : 8));
  const first = f4Drill.listActors().length;
  for (let i = 0; i < n; i++) {
    const spread = (i - (n - 1) / 2) * 0.32;
    const a = player.h + spread;
    let x = player.x + Math.sin(a) * d, y = player.y + Math.cos(a) * d;
    if (kind === 'hallow' && n > 1) {
      // fan the Hallows out so all three read as separate silhouettes
      x += Math.cos(a) * spread * 2.2;
      y -= Math.sin(a) * spread * 2.2;
    }
    const u = f4Drill.spawn(kind, x, y, { facing: player.h + Math.PI });
    if (!u) continue;
    const made = f4MakeFigure(kind);
    f4DrillGroup.add(made.fig);
    f4Figures.set(u.id, { fig: made.fig, ring: made.ring, kind, u, walk: 0 });
  }
  // Face the nearest enemy so one tap swings at it.
  const units = f4Drill.listActors().slice(first).filter((u) => u.alive);
  if (units.length) {
    const near = units.reduce((a, b) => Math.hypot(a.x - player.x, a.y - player.y) <= Math.hypot(b.x - player.x, b.y - player.y) ? a : b);
    player.h = Math.atan2(near.x - player.x, near.y - player.y);
    f4Lock = null;
  }
  return units.length;
}

function f4Clear() {
  if (f4Drill) f4Drill.clear();
  for (const e of f4Figures.values()) { if (f4DrillGroup && e.fig.parent === f4DrillGroup) f4DrillGroup.remove(e.fig); }
  f4Figures.clear();
  f4Lock = null;
}

function tickF4Drill(dt) {
  if (!f4Drill || !f4Figures.size) return;
  const noiseAge = (performance.now() / 1000) - swingNoiseAt;
  f4Drill.tick(dt || 0, { px: player.x, py: player.y, noiseAge });
  for (const [id, e] of f4Figures) {
    const u = e.u, k = ENEMY_KINDS[u.kind] || ENEMY_KINDS.hallow;
    if (!u.alive) {
      if (f4DrillGroup && e.fig.parent === f4DrillGroup) f4DrillGroup.remove(e.fig);
      f4Figures.delete(id);
      continue;
    }
    // Ease the facing toward the target heading.
    let dy = u.targetFacing - u.facing;
    while (dy > Math.PI) dy -= Math.PI * 2;
    while (dy < -Math.PI) dy += Math.PI * 2;
    u.facing += dy * Math.min(1, Math.max(0, dt || 0) * 10);
    const gz = groundHeight(u.x, u.y);
    if (Number.isFinite(gz)) e.fig.position.set(u.x, gz + 0.02 + Math.sin(performance.now() * 0.006 + id) * 0.03, -u.y);
    e.fig.rotation.y = u.facing;
    // Wind-up tell: rust ring fills with the hold; the body leans in.
    const tell = windupTell(u.kind, u.windupT, k.windupSec);
    if (u.windup) {
      e.ring.visible = true;
      e.ring.material.opacity = tell.ringOpacity;
      e.ring.scale.set(tell.ringScale, tell.ringScale, tell.ringScale);
      e.fig.rotation.z = tell.lean;
    } else {
      e.ring.visible = false;
      e.fig.rotation.z = u.hitT > 0 ? Math.sin(u.hitT * 22) * 0.22 : 0;
    }
    // Hit flinch / down fall.
    if (u.down) e.fig.rotation.x = -u.fall * (Math.PI / 2);
    else e.fig.rotation.x = u.hitT > 0 ? -0.22 * Math.sin(Math.min(1, u.hitT / 0.22) * Math.PI) : 0;
    e.walk += (u.moving ? 1 : 0) * (dt || 0) * 7;
    e.fig.userData.walkPhase = e.walk;
    try {
      tickStoryFigure(e.fig, dt || 0, !!u.moving && !u.down, u.hitT > 0 ? 'HitReact' : (u.down ? 'Death' : null));
    } catch (err) { /* animation is optional */ }
  }
}

// Probe / QA state: everything the F4 evidence walk records.
function f4State() {
  const def = weapons && weapons.activeDef ? weapons.activeDef() : null;
  const gunOut = !!(def && def.kind === 'gun');
  const am = gunOut && weapons.activeAmmo ? weapons.activeAmmo() : null;
  const reloading = !!(weapons && weapons.isReloading && weapons.isReloading());
  const rl = reloadButton({ gunOut, ammo: am ? am.cur : 0, cap: am ? am.max : 0,
    reloadT: reloading ? 0.4 : 0, reloadDur: def && def.reloadDur ? def.reloadDur : 1 });
  const rb = document.getElementById('rsw-reload');
  const rt = document.getElementById('rsw-reticle');
  const rbr = rb ? rb.getBoundingClientRect() : null;
  const rtr = rt ? rt.getBoundingClientRect() : null;
  return {
    player: { x: Math.round(player.x * 10) / 10, y: Math.round(player.y * 10) / 10, h: Math.round(player.h * 100) / 100, health: state.health },
    downT: Math.round(playerDownT * 100) / 100, downFired: playerDownFired,
    edge: lastHitEdge ? { ...lastHitEdge } : null, hurt: lastHurt ? { ...lastHurt } : null,
    units: f4Drill ? f4Drill.listActors() : [],
    figures: f4Figures.size,
    lock: f4Lock ? { x: Math.round(f4Lock.x * 100) / 100, y: Math.round(f4Lock.y * 100) / 100, dist: Math.round(f4Lock.dist * 100) / 100, angleDeg: Math.round(f4Lock.angleDeg * 10) / 10, kind: f4Lock.kind, source: f4Lock.source } : null,
    gunOut, ammo: am ? { cur: am.cur, max: am.max } : null, reload: rl,
    reloadBtn: rb ? { display: getComputedStyle(rb).display, label: rb.textContent, empty: rb.classList.contains('rsw-empty'),
      x: rbr ? Math.round(rbr.x) : null, y: rbr ? Math.round(rbr.y) : null, w: rbr ? Math.round(rbr.width) : null, h: rbr ? Math.round(rbr.height) : null } : null,
    reticle: rt ? { on: rt.classList.contains('sh-on'), locked: rt.classList.contains('sh-lock'),
      x: rtr ? Math.round(rtr.x + rtr.width / 2) : null, y: rtr ? Math.round(rtr.y + rtr.height / 2) : null } : null,
    swingArc: weapons && weapons.swingArc ? weapons.swingArc() : null,
    lastHit: weapons && weapons.lastHit ? weapons.lastHit() : null,
    hitStop: !!(weapons && weapons.isHitStopping && weapons.isHitStopping()),
    trauma: weapons && weapons.trauma ? Math.round(weapons.trauma() * 100) / 100 : 0,
    iframes: Math.round(combat.iframeT * 100) / 100, dodgeT: Math.round(combat.dodgeT * 100) / 100,
  };
}

// Take a hit from a screen side ('front' | 'left' | 'right' | 'back') for QA.
function f4HurtFrom(amount, side) {
  const a = player.h + (side === 'left' ? -Math.PI / 2 : side === 'right' ? Math.PI / 2 : side === 'back' ? Math.PI : 0);
  return hurtPlayer(amount, player.x + Math.sin(a) * 2, player.y + Math.cos(a) * 2);
}

if (window.__rsw) {
  window.__rsw.f4 = {
    start: f4Spawn, clear: f4Clear, state: f4State,
    hurt: (amount, side) => { const r = f4HurtFrom(amount, side || 'front'); return r; },
  };
}

function createSwarm() {
  const group = new THREE.Group();
  group.name = 'hollow-swarm';
  scene.add(group);
  const bodyMat = new THREE.MeshLambertMaterial({ color: 0x3d4a3a });
  const headMat = new THREE.MeshLambertMaterial({ color: 0x9a9a86 });
  const eyeMat = new THREE.MeshBasicMaterial({ color: 0xd94b3a });
  const enemies = [];
  let active = false, spawnT = 0;

  function tickHollowClip(e, moving, dist, dt) {
    if (!e || !e.mixer || !e.actions) return;
    const want = dist < 1.45 ? 'HallowLunge' : (moving ? 'HallowStalk' : 'IdleLook');
    const resolved = resolveClipName(want, e.actions);
    if (resolved && e.currentAnim !== resolved && e.actions[resolved]) {
      const next = e.actions[resolved];
      const prev = e.currentAnim && e.actions[e.currentAnim];
      const once = resolved === 'HallowLunge';
      next.reset();
      next.setLoop(once ? THREE.LoopOnce : THREE.LoopRepeat, once ? 1 : Infinity);
      next.clampWhenFinished = once;
      next.play();
      if (prev && prev !== next) { next.fadeIn(0.16); prev.fadeOut(0.16); }
      e.currentAnim = resolved;
    }
    e.mixer.update(dt);
  }
  function makeHollow() {
    // New Hollow model (models/hollow-swarm/hollow-swarm.glb): static mesh
    // facing -Z, wrapped so it faces the same way as the old box Hollow.
    const hollowTpl = modelPack.peek(MODEL_IDS.hollow);
    if (hollowTpl) {
      const g = new THREE.Group();
      const holder = new THREE.Group();
      holder.rotation.y = Math.PI;
      const clone = cloneSkinnedScene(hollowTpl);
      clone.traverse(o => {
        if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; }
      });
      holder.add(clone);
      g.add(holder);
      g.userData.rswSharedModel = true;
      const clips = hollowTpl.animations || [];
      if (clips.length || peekAnimPack()) {
        const mixer = new THREE.AnimationMixer(clone);
        const actions = {};
        for (const clip of clips) {
          if (clip && clip.name) actions[clip.name] = mixer.clipAction(clip);
        }
        const pack = peekAnimPack();
        if (pack && pack.clips) bindAnimPack(mixer, actions, pack.clips);
        g.userData.mixer = mixer;
        g.userData.actions = actions;
        g.userData.currentAnim = '';
      }
      return g;
    }
    const g = new THREE.Group();
    const part = (w, h, d, mat, x, y, z) => {
      const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat);
      m.position.set(x, y, z);
      g.add(m);
    };
    part(0.55, 0.95, 0.32, bodyMat, 0, 0.95, 0);
    part(0.34, 0.34, 0.34, headMat, 0, 1.55, 0);
    part(0.14, 0.65, 0.14, bodyMat, -0.36, 1.05, 0);
    part(0.14, 0.65, 0.14, bodyMat, 0.36, 1.05, 0);
    part(0.18, 0.7, 0.18, bodyMat, -0.15, 0.35, 0);
    part(0.18, 0.7, 0.18, bodyMat, 0.15, 0.35, 0);
    part(0.07, 0.06, 0.04, eyeMat, -0.08, 1.58, 0.18);
    part(0.07, 0.06, 0.04, eyeMat, 0.08, 1.58, 0.18);
    return g;
  }
  function disposeGroup(g) {
    // A new-model Hollow is a clone sharing the template geometry: removing
    // it is enough, disposing would break the next spawn.
    if (g && g.userData && g.userData.rswSharedModel) return;
    g.traverse(o => { if (o.geometry) o.geometry.dispose(); });
  }
  function clear() {
    for (const e of enemies) { group.remove(e.group); disposeGroup(e.group); }
    enemies.length = 0;
    active = false;
    spawnT = 0;
  }
  let swarmRng = null;
  let swarmRngDay = -1;
  function ensureSwarmRng() {
    if (!swarmRng || swarmRngDay !== survivalDay) {
      swarmRngDay = survivalDay;
      swarmRng = streamRng(survivalProfile.seed, 'hollow', survivalDay);
    }
    return swarmRng;
  }
  function spawn() {
    const rng = ensureSwarmRng();
    const ang = rng.next() * Math.PI * 2;
    const rad = 24 + rng.next() * 14;
    let x = player.x + Math.cos(ang) * rad;
    let y = player.y + Math.sin(ang) * rad;
    const gz = groundHeight(x, y);
    if (!Number.isFinite(gz)) return;
    const push = collideBodyPush(x, y, 0.5);
    if (push[2]) { x += push[0]; y += push[1]; }
    const g = makeHollow();
    g.position.set(x, gz, -y);
    group.add(g);
    const hollowHp = hollowMaxHp(survivalDay);
    enemies.push({ group: g, x, y, hitCd: 0, phase: rng.next() * Math.PI * 2,
      hp: hollowHp, maxHp: hollowHp, kvx: 0, kvy: 0,
      mixer: g.userData.mixer || null, actions: g.userData.actions || null,
      currentAnim: '' });
  }
  function update(dt, day01, realDt) {
    if (day01 < SWARM_NIGHT_AT) {
      if (active) clear();
      return;
    }
    if (!active) {
      active = true;
      spawnT = 0;
      if (survival && survival.hud) survival.hud.toast(nightfallLine(survivalDay), 4);
    }
    // Slice 3 ramp is the single source for cap/speed/damage/interval;
    // siege plan only still supplies alertRadius etc. Night 1 cap is 0.
    const ramp = nightProfile(survivalDay);
    const cap = ramp.hollowCap;
    const spawnInterval = ramp.spawnInterval || 4.5;
    spawnT -= (realDt === undefined ? dt : realDt);
    if (enemies.length < cap && spawnT <= 0) { spawn(); spawnT = spawnInterval; }
    const speed = ramp.hollowSpeed;
    const hollowDamage = ramp.hollowDamage;
    const hollowHitInterval = ramp.hollowHitInterval;
    for (const e of enemies) {
      const dx = player.x - e.x, dy = player.y - e.y;
      const d = Math.hypot(dx, dy) || 1;
      if (e.kvx || e.kvy) {
        moveBodyWithCollision(e, e.kvx * dt, e.kvy * dt, 0.45, collideBodyPush);
        const damp = Math.exp(-7 * dt);
        e.kvx *= damp; e.kvy *= damp;
        if (Math.abs(e.kvx) + Math.abs(e.kvy) < 0.04) { e.kvx = 0; e.kvy = 0; }
      }
      const staggered = !!(e.kvx || e.kvy)
        && Math.hypot(e.kvx || 0, e.kvy || 0) > 0.04;
      if (d > 0.9 && !staggered) {
        moveBodyWithCollision(e, (dx / d) * speed * dt, (dy / d) * speed * dt, 0.45, collideBodyPush);
      }
      const gz = groundHeight(e.x, e.y);
      if (Number.isFinite(gz)) {
        e.group.position.set(e.x, gz + 0.02 + Math.sin(performance.now() * 0.006 + e.phase) * 0.03, -e.y);
      }
      e.group.rotation.y = Math.atan2(dx, dy);
      tickHollowClip(e, d > 0.9 && !staggered, d, dt);
      e.hitCd = Math.max(0, e.hitCd - dt);
      if (d < 1.35 && e.hitCd <= 0) {
        e.hitCd = hollowHitInterval;
        const hit = hurtPlayer(hollowDamage, e.x, e.y);
        if (hit.damage <= 0) {
          if (survival && survival.hud) survival.hud.toast(hit.dodged ? 'Dodged the Hallow.' : 'Hallow hit you.', 1.1);
          continue;
        }
        if (survival && survival.hud) survival.hud.toast(hit.blocked ? 'Blocked the Hallow.' : 'Hallow hit you.', 1.2);
        sound('hurt');
        if (comicVfx) comicVfx.bloodSplatter(player.x, groundHeight(player.x, player.y) + 0.9, -player.y, 1.05);
      }
    }
  }
  // Player melee/gun hits against Hollow. req = {x, y, facing, range, arc,
  // damage, knockback, maxTargets}. Returns {hits, kills, hitX, hitY,
  // impact, knockback} with the strongest impact and actual push applied.
  function hurtAt(req = {}) {
    const range = Math.max(0.1, Number(req.range) || 2.2);
    const arc = Number.isFinite(Number(req.arc)) ? Math.max(0, Number(req.arc)) : 1;
    const damage = Math.max(1, Math.round(Number(req.damage) || 1));
    const knock = Math.max(0, Number(req.knockback) || 0);
    const maxTargets = Math.max(1, Math.min(8, Math.round(Number(req.maxTargets) || 1)));
    const px = Number(req.x) || 0, py = Number(req.y) || 0;
    const facing = Number(req.facing) || 0;
    const fx = Math.sin(facing), fy = Math.cos(facing);
    const cosArc = Math.cos(arc);
    const cands = [];
    for (const e of enemies) {
      if (!e) continue;
      const dx = e.x - px, dy = e.y - py;
      const d = Math.hypot(dx, dy);
      if (d > range) continue;
      if (d > 1e-4) {
        const dot = (dx * fx + dy * fy) / d;
        if (dot < cosArc) continue;
      }
      cands.push({ e, dx, dy, d });
    }
    cands.sort((u, v) => u.d - v.d);
    const picked = cands.slice(0, maxTargets);
    let hits = 0, kills = 0, hitX = null, hitY = null;
    let strongest = 0, knockMax = 0;
    for (const c of picked) {
      const e = c.e;
      const at = enemies.indexOf(e);
      if (at < 0) continue;
      const impact = hitImpact(damage, e.maxHp);
      if (impact > strongest) strongest = impact;
      e.hp = Math.max(0, (Number(e.hp) || 0) - damage);
      hits++;
      if (hitX === null) { hitX = e.x; hitY = e.y; }
      if (e.hp <= 0) {
        kills++;
        group.remove(e.group);
        disposeGroup(e.group);
        enemies.splice(at, 1);
      } else {
        const l = c.d > 1e-4 ? c.d : 1;
        const ux = c.d > 1e-4 ? c.dx / l : fx;
        const uy = c.d > 1e-4 ? c.dy / l : fy;
        const push = knock * impact;
        if (push > knockMax) knockMax = push;
        e.kvx = (e.kvx || 0) + ux * push;
        e.kvy = (e.kvy || 0) + uy * push;
        e.hitCd = Math.max(e.hitCd || 0, 0.35);
      }
    }
    return { hits, kills, hitX, hitY, impact: strongest, knockback: knockMax };
  }
  function listActors() {
    return enemies.map((e, i) => ({ index: i, x: e.x, y: e.y, hp: e.hp, maxHp: e.maxHp }));
  }
  // One extra Hollow drawn by a risky night search (slice 3 loot risk).
  // Bounded at ramp cap + 2 so searching can never flood the phone.
  function spawnExtra() {
    if (!active) return false;
    if (enemies.length >= nightProfile(survivalDay).hollowCap + 2) return false;
    spawn();
    return true;
  }
  return { group, enemies, update, clear, hurtAt, listActors, spawnExtra, get active() { return active; } };
}

function reseatInteriorLoot() {
  if (!survival) return [];
  const buildings = Array.isArray(town.buildings) ? town.buildings.slice() : [];
  buildingEntry.setBuildings(buildings);
  const spawn = (survival && survival.spawn) || START_1295 || player;
  let places = relocateLootIndoors(survival.lootPlaces || [], buildings, {
    houseSpec: HOME_1205_HOUSE_SPEC, seed: survivalProfile.seed, spawn,
  });
  places = buildingEntry.bindLootToBuildings(places);
  for (const p of places) {
    if (!p || !Number.isFinite(Number(p.buildingIndex))) continue;
    const early = spawn && Math.hypot((p.x || 0) - spawn.x, (p.y || 0) - spawn.y) < 220;
    doorBook.ensure(p.buildingIndex, { kind: p.kind, early });
  }
  survival.lootPlaces = places;
  if (lootDirector && typeof lootDirector.syncPlaces === 'function') lootDirector.syncPlaces(places);
  if (survival.loot && typeof survival.loot.reseatPlaces === 'function') survival.loot.reseatPlaces(places);
  return places;
}

function dayClockText(p) {
  const keys = [[0, 6], [0.25, 12], [0.5, 18], [0.75, 21], [1, 24]];
  let i = 0;
  while (i < keys.length - 2 && p > keys[i + 1][0]) i++;
  const a = keys[i], b = keys[i + 1];
  const f = (p - a[0]) / (b[0] - a[0] || 1);
  const hours = (a[1] + (b[1] - a[1]) * f) % 24;
  const hh = Math.floor(hours);
  const mm = Math.floor((hours - hh) * 60);
  return String(hh).padStart(2, '0') + ':' + String(mm).padStart(2, '0');
}

// Survival objective chain (single source: passed to createObjectives and
// replayed at startSurvivalMode to restore banked progress, spec §2.3).
const SURVIVAL_STEPS = [
  { id: 'sign', text: 'Pass the Rogersville town sign',
    hint: 'The board is still standing on the south shoulder.',
    x: 1536, y: -2430, radius: 16 },
  { id: 'strip', text: 'Reach the US-72 strip',
    hint: 'Follow US-72 east. Search what you pass.',
    x: 2255, y: -2655, radius: 45 },
  { id: 'hall', text: 'Find a place to hole up: Town Hall',
    hint: 'North of the strip, on Wheeler Street.',
    x: 2318, y: -2568, radius: 24 },
];

// One event fan-in for every Swarm module. Errors always reach the HUD; keys
// forward to RISK-MAP; build events drive optional synth cues and hints.
function handleSurvivalEvent(type, payload = {}) {
  if (type && typeof type === 'object') {
    const ev = type;
    type = String(ev.type || '');
    payload = ev;
  }
  const data = payload && typeof payload === 'object' ? payload : {};
  if (type === 'error:hud') {
    const msg = String(data.message || 'Something went wrong').slice(0, 80);
    try { if (survival && survival.hud) survival.hud.toast(msg, 3); else toast(msg, 3); } catch (e) {}
    try { if (buildSfx) buildSfx.play('build-error'); } catch (e) {}
    return;
  }
  if (type === 'key:found' && riskMap) {
    try { riskMap.grantKey(data.keyId || ('key_' + data.poiId), 'loot'); } catch (e) {}
  }
  if (type === 'poi:discovered' && riskMap) {
    let nm = data.name || '';
    try { const rec = riskMap.get ? riskMap.get(data.poiId) : null; if (rec && rec.name) nm = rec.name; } catch (e) {}
    const line = 'Map: ' + (nm || 'new place') + ' discovered';
    try { if (survival && survival.hud) survival.hud.toast(line, 2.2); else toast(line, 2.2); } catch (e) {}
  }
  if (type === 'hazard:hit') {
    const eff = data.effect || {};
    if (Number.isFinite(eff.health) && eff.health < 0) {
      state.health = Math.max(0, state.health + eff.health);
      sound('hurt');
      const line = 'Hazard: ' + eff.health + ' health';
      try { if (survival && survival.hud) { survival.hud.toast(line, 2.2); survival.hud.setNeeds({ health: state.health, stamina: state.stamina, hunger: state.hunger, thirst: state.thirst }); } else toast(line, 2.2); } catch (e) {}
    }
    saveProfileNow();
  }
  if (type === 'poi:entered' && riskMap) {
    let nm = ''; try { const rec = riskMap.get ? riskMap.get(data.poiId) : null; if (rec && rec.name) nm = rec.name; } catch (e) {}
    if (nm) { try { if (survival && survival.hud) survival.hud.toast('Entering ' + nm, 1.8); } catch (e) {} }
  }
  if (type === 'goal:changed') {
    try { if (goalStrip) goalStrip.onEvent(type, data); } catch (e) {}
  }
  if (type === 'loot:jackpot' || type === 'loot:broadcast-drop') {
    const msg = type === 'loot:jackpot' ? 'Jackpot! ' + (data.label || 'Rare haul')
      : 'Broadcast drop spotted on the map.';
    try { if (survival && survival.hud) survival.hud.toast(msg, 2.4); else toast(msg, 2.4); } catch (e) {}
    try { if (buildSfx) buildSfx.play('goal-pop'); } catch (e) {}
  }
  if ((type === 'recipe:learned' || type === 'salvage:done' || type === 'economy:crafted') && data.message) {
    try { if (survival && survival.hud) survival.hud.toast(String(data.message), 2.4); else toast(String(data.message), 2.4); } catch (e) {}
  }
  if (type === 'raid:warn' || type === 'raid:start') {
    try { if (buildSfx) buildSfx.play('raid-warn'); } catch (e) {}
    try { f14Fire('raid-horn'); } catch (e) {}
    if (data.line) raidSay(String(data.line), 3.5);
  }
  if (type === 'raid:breached') {
    try { f14Fire('breach'); } catch (e) {}
    try { f14Haptic('breach'); } catch (e) {}
  }
  if (type === 'raid:hit' && siegeDirector && siegeDirectorReady) {
    const siteId = trapSiteId();
    if (siteId && Number.isInteger(Number(data.index))) {
      try { siegeDirector.triggerTrap({ siteId, actor: { targetIndex: Number(data.index) } }); } catch (e) {}
    }
  }
  if (type === 'trap:triggered') {
    const idx = Number(data.index);
    flashTrap(idx);
    try { if (buildSfx) buildSfx.play('trap-fire'); } catch (e) {}
    try { f14Fire('trap-spring'); } catch (e) {}
    const label = data.trapType === 'spike' ? 'Spike strip' : data.trapType === 'alarm' ? 'Tin alarm' : 'Snare';
    const line = label + ' fired!' + (data.effect === 'slow' ? ' Raiders slowed.' : data.effect === 'damage' ? ' Raiders hurt.' : ' Alert raised.');
    try { raidSay(line, 20); } catch (e) {}
    try { saveProfileNow(); } catch (e) {}
    try { if (survival && survival.hud) survival.hud.toast(line, 2.8); } catch (e) {}
  }
  if (type === 'piece:placed' || type === 'piece:removed' || type === 'piece:upgraded'
      || type === 'piece:repaired' || type === 'piece:selected' || type === 'build:invalid'
      || type === 'build:enter' || type === 'build:exit' || type === 'build:repair-all') {
    try {
      const fb = feedbackFor({ ...data, type });
      if (fb && fb.cue && buildSfx) buildSfx.play(fb.cue);
    } catch (e) {}
    if (type === 'piece:placed' || type === 'piece:removed' || type === 'piece:repaired') {
      try { refreshTrapVisuals(); } catch (e) {}
    }
  }
  if (type === 'build:enter' && onboarding && goalStrip) {
    const inGuide = document.body && document.body.classList.contains('guide-active');
    if (!inGuide) {
      const hint = onboarding.next();
      if (hint) {
        onboarding.markSeen(hint.id);
        survivalProfile.flags.buildFeel = onboarding.serialize();
        goalStrip.show(hint.text, 3000);
        saveProfileNow();
      }
    }
  }
  if (type === 'loot:search-start') { sound('search'); playActionClip('SearchContainer', { once: false, hold: 0.9 }); }
  if (type === 'loot:found') { sound('pickup'); playActionClip('PickupGround'); }
  if (type === 'loot:pack-full') sound('empty');
  if (type === 'loot:searched' && siegeDirector && siegeDirectorReady) {
    try { siegeDirector.addHeat(Math.max(1, Math.round((Number(data.noiseRadius) || 12) / 12))); } catch (e) {}
  }
  if (type === 'loot:searched' && state.survival && survival && survival.swarm) {
    // Slice 3 loot risk: unrisky early, a little riskier each night. Seeded
    // roll per day+search count so it is reproducible, not save-scummable.
    lootSearchCount += 1;
    const roll = streamRng(survivalProfile.seed, 'loot-risk', raidDayNow() * 1000 + lootSearchCount).next();
    if (lootSearchAttracts(raidDayNow(), dayProgressNow(), roll) && survival.swarm.spawnExtra()) {
      if (survival.hud) survival.hud.toast('That search was loud. Something heard it.', 3);
    }
  }
  if (type === 'key:found' || type === 'poi:discovered' || type === 'poi:cleared'
      || type === 'loot:searched' || type === 'loot:found' || type === 'loot:refill') {
    saveProfileNow();
  }
}

// A gold ring marks the survival spawn rail and ledges so the first line reads
// from the spawn camera. Purely visual; the grind spots already exist.
let starterGlowGroup = null;
function setupStarterGlow() {
  if (starterGlowGroup) {
    try { scene.remove(starterGlowGroup); } catch (e) {}
    starterGlowGroup.traverse((o) => {
      if (o.isMesh && o.geometry) { try { o.geometry.dispose(); } catch (e) {} }
      if (o.isMesh && o.material) { try { o.material.dispose(); } catch (e) {} }
    });
    starterGlowGroup = null;
  }
  if (!entranceStarterSpots.length) return;
  starterGlowGroup = new THREE.Group();
  starterGlowGroup.name = 'starter-glow';
  const mat = new THREE.MeshBasicMaterial({ color: 0xffcf87, transparent: true, opacity: 0.9 });
  for (const spot of entranceStarterSpots) {
    const ring = new THREE.Mesh(new THREE.TorusGeometry(0.62, 0.055, 8, 22), mat);
    ring.rotation.x = Math.PI / 2;
    ring.position.set(spot.x, groundHeight(spot.x, spot.y) + 0.14, -spot.y);
    starterGlowGroup.add(ring);
  }
  scene.add(starterGlowGroup);
}

// Roof loot needs a real way up. Each roof place gets a rooftop rail on the
// building edge and a matching grind spot: ride the rail and the board lifts to
// the roof, then the normal search prompt appears. The rail is a gameplay
// extra, not a world-surface edit.
function setupRoofAccess(places) {
  if (roofAccessGroup) {
    try { scene.remove(roofAccessGroup); } catch (e) {}
    roofAccessGroup.traverse((o) => {
      if (o.isMesh && o.geometry) { try { o.geometry.dispose(); } catch (e) {} }
      if (o.isMesh && o.material) { try { o.material.dispose(); } catch (e) {} }
    });
    roofAccessGroup = null;
  }
  for (const s of roofAccessSpots) {
    const i = grindSpots.indexOf(s);
    if (i >= 0) grindSpots.splice(i, 1);
  }
  roofAccessSpots.length = 0;
  if (!Array.isArray(places) || !places.length) return;
  roofAccessGroup = new THREE.Group();
  roofAccessGroup.name = 'roof-access';
  scene.add(roofAccessGroup);
  const railMat = new THREE.MeshStandardMaterial({ color: 0x9aa3a8, metalness: 0.65, roughness: 0.34 });
  const ledgeMat = new THREE.MeshStandardMaterial({ color: 0x8e938f, roughness: 0.9 });
  const glowMat = new THREE.MeshBasicMaterial({ color: 0xffcf87, transparent: true, opacity: 0.9 });
  for (const place of places) {
    if (!place || place.access !== 'roof') continue;
    const pts = town.buildings[place.buildingIndex];
    if (!Array.isArray(pts) || pts.length < 3) continue;
    let best = null;
    for (let i = 0; i < pts.length; i++) {
      const a = pts[i], c = pts[(i + 1) % pts.length];
      const len = Math.hypot(c[0] - a[0], c[1] - a[1]);
      if (len < 2.2) continue;
      const mx = (a[0] + c[0]) / 2, my = (a[1] + c[1]) / 2;
      const ux = (c[0] - a[0]) / len, uy = (c[1] - a[1]) / len;
      for (const sgn of [1, -1]) {
        const nx = sgn * uy, ny = -sgn * ux;
        const rx = mx + nx * 1.15, ry = my + ny * 1.15;
        const push = pushOut(rx, ry, 0.9);
        if (push[2]) continue;
        if (!best || len > best.len) best = { a, c, mx, my, ux, uy, nx, ny, rx, ry, len };
      }
    }
    if (!best) continue;
    place.x = Math.round(best.rx * 100) / 100;
    place.y = Math.round(best.ry * 100) / 100;
    const roofH = Math.max(2.2, Number(place.roofHeight) || 3.2);
    const gz = groundHeight(best.rx, best.ry);
    const ang = Math.atan2(best.uy, best.ux);
    const spot = {
      x: best.rx, y: best.ry, ang,
      dx: Math.cos(ang), dy: Math.sin(ang),
      len: 6.0, lift: roofH + 0.2,
      roofAccess: true, roofPlaceId: place.id,
    };
    grindSpots.push(spot);
    roofAccessSpots.push(spot);
    const g = new THREE.Group();
    g.position.set(best.rx, gz, -best.ry);
    g.rotation.y = ang;
    const railY = roofH + 0.67;
    const ledge = new THREE.Mesh(new THREE.BoxGeometry(6.0, 0.18, 1.5), ledgeMat);
    ledge.position.set(0, roofH + 0.03, 0);
    g.add(ledge);
    const rail = new THREE.Mesh(new THREE.BoxGeometry(6.0, 0.08, 0.08), railMat);
    rail.position.set(0, railY, 0);
    g.add(rail);
    for (const lx of [-2.8, 2.8]) {
      const post = new THREE.Mesh(new THREE.BoxGeometry(0.08, railY, 0.08), railMat);
      post.position.set(lx, railY / 2, 0);
      g.add(post);
    }
    for (let z = 0.6; z < roofH; z += 0.55) {
      const rung = new THREE.Mesh(new THREE.BoxGeometry(0.9, 0.06, 0.06), railMat);
      rung.position.set(0, z, 0);
      g.add(rung);
    }
    const ring = new THREE.Mesh(new THREE.TorusGeometry(0.55, 0.05, 8, 20), glowMat);
    ring.rotation.x = Math.PI / 2;
    ring.position.set(0, 0.12, 0);
    g.add(ring);
    roofAccessGroup.add(g);
  }
  try {
    batchStaticMeshes(roofAccessGroup, { cellSize: 0, minCount: 2 });
  } catch (e) { /* rails stay unbatched if a material cannot merge */ }
  roofAccessGroup.traverse(o => {
    if (o.isMesh) { o.castShadow = false; o.matrixAutoUpdate = false; o.updateMatrix(); }
  });
}

// Build the survival layer once the town is in: the entrance set piece at the
// west town limit, the loot nodes on the ride in, the HUD and the day light.
function initSurvival(poisData, siteData) {
  const hud = createSurvivalHud();
  const entranceModels = {};
  for (const [slot, id] of Object.entries(MODEL_IDS.entrance)) {
    const tpl = modelPack.peek(id);
    modelSources['entrance.' + slot] = tpl ? 'new:' + id : 'old';
    if (tpl) entranceModels[id] = tpl;
  }
  const entrance = createEntrance({ scene, groundHeight: (x, y) => groundHeight(x, y), models: entranceModels });
  try { setupStarterGlow(); } catch (e) {}
  const night = createDayNight({ scene, sun, hemi, sky, fog: scene.fog, renderer });
  if (siteData && Array.isArray(siteData.sites)) baseSitesList = siteData.sites;
  // Typed loot places from LOOT-DIRECTOR: up to 60 stable places, with at
  // least 6 within 200 m of every base site. The old 10-node route is kept
  // only as a legacy fallback when the planner returns nothing.
  let lootPlaces = [];
  try {
    lootPlaces = planLootPlaces({
      buildings: town.buildings,
      roads: town.roads,
      cars: [],
      water: town.water,
      bounds: town.bounds,
      baseSites: baseSitesList,
      entrance: START_1295, // guarantee first cache within 50m of 1295 spawn
      routeStops: ROUTE_STOPS, // searchable travel beats on the drive to town
      fixedPlaces: F15_FIXED_PLACES, // F15: the risk-2 cache on the spawn -> 1205 walk
      seed: survivalProfile.seed,
      groundHeight: (x, y) => { const z = sampleGroundGrid(x, y); return Number.isFinite(z) ? z : undefined; },
      max: 60,
    });
  } catch (e) { lootPlaces = []; }
  try { setupRoofAccess(lootPlaces); } catch (e) { /* roof access is best effort */ }
  try {
    lootPlaces = relocateLootIndoors(lootPlaces, town.buildings, {
      houseSpec: HOME_1205_HOUSE_SPEC, seed: survivalProfile.seed, spawn: START_1295,
    });
  } catch (e) { /* keep outdoor caches */ }
  if (Array.isArray(lootPlaces) && lootPlaces.length) {
    try {
      lootDirector = createLootDirector({
        seed: survivalProfile.seed, places: lootPlaces,
        day: loadSurvivalStore().day,
        onEvent: handleSurvivalEvent,
      });
      if (survivalProfile.loot) lootDirector.load(survivalProfile.loot);
      lootDirectorReady = true;
    } catch (e) {
      lootDirector = null; lootDirectorReady = false;
      profileLoadErrors.push({ reason: 'loot', message: 'Loot places failed to load; using the old route.' });
    }
  }
  const nodes = planRouteNodes({
    buildings: town.buildings, roads: town.roads,
    from: [1500, -2420], to: [2280, -2665], max: 10, spacing: 55,
  });
  const lootModels = {};
  for (const [kind, id] of Object.entries(MODEL_IDS.loot)) {
    const tpl = modelPack.peek(id);
    modelSources['loot.' + kind] = tpl ? 'new:' + id : 'old';
    if (tpl) lootModels[kind] = tpl;
  }
  const loot = createScavenge({
    scene, groundHeight: (x, y) => groundHeight(x, y), nodes,
    director: lootDirector,
    places: lootDirector ? lootDirector.listPlaces() : undefined,
    models: lootModels,
    // Sit just above the one terrain surface the painted road uses; quick tap.
    surfaceLift: 0.06,
    searchSeconds: 0.4,
    getDay: () => loadSurvivalStore().day,
    getFlow: () => 3,
    getNeeds: () => ({
      food: Math.max(0, 1 - state.hunger / 100),
      water: Math.max(0, 1 - state.thirst / 100),
      cloth: Math.max(0, 1 - state.health / 100),
    }),
    getKeys: () => (survivalProfile.risk && survivalProfile.risk.keys) || [],
    getWallet: () => stockNow(),
    getEntity: () => player,
    // Backpack capacity gate: added enters the haul, leftover stays at
    // the place (persisted in storageState.leftovers) for a return trip.
    lootGate: (bundle, placeId) => {
      const r = addLoot(storageState, bundle, placeId);
      storageState = r.state;
      return { added: r.added, leftover: r.leftover };
    },
    getLeftover: (placeId) => leftoverFor(storageState, placeId),
    canReach: (place, p) => {
      if (place && place.access === 'interior' && !place.home) {
        const inside = buildingEntry.insideBuilding(p.x, p.y);
        if (!inside) return false;
        if (Number.isFinite(Number(place.buildingIndex)) && inside.index !== Number(place.buildingIndex)) return false;
        return true;
      }
      if (!place || place.access !== 'roof') return true;
      if (!grind || !grind.spot || !grind.spot.roofAccess) return false;
      return Math.hypot(Number(place.x) - p.x, Number(place.y) - p.y) <= 8;
    },
    onEvent: handleSurvivalEvent,
    placeTell: (place) => placeTell(place || {}, DEFAULT_TABLES),
    onPrompt: text => hud.prompt(text ? 'TAP USE · ' + text : null),
  });
  loot.group.visible = false;

  // RISK-MAP: 15 POIs with locks, hazards, vehicle rings, routes and Beacon.
  if (poisData) {
    try {
      riskMap = createRiskMap({ data: poisData, onEvent: handleSurvivalEvent });
      if (survivalProfile.risk) riskMap.load(survivalProfile.risk);
      riskMapReady = true;
      riskUi = createRiskMapUi({
        map: riskMap,
        onEvent: handleSurvivalEvent,
        toast: (msg) => { try { hud.toast(String(msg), 2.4); } catch (e) {} },
        // Spatial map feed, read fresh on every render: simplified streets
        // from town data, the player, and the claimed base lot (only once
        // claimed, so an unclaimed default site never shows as "Base").
        spatial: () => {
          let claimed = null;
          try {
            if (base && baseReady && siteClaimedHere()) claimed = base.getSite();
          } catch (e) { claimed = null; }
          return {
            roads: town.roads,
            player: { x: player.x, y: player.y, h: player.h },
            base: claimed,
          };
        },
      });
    } catch (e) {
      riskMap = null; riskMapReady = false;
      profileLoadErrors.push({ reason: 'risk', message: 'Risk map failed to load.' });
    }
  }
  if (riskUi && !riskBtn) {
    riskBtn = document.createElement('button');
    riskBtn.id = 'rsw-map-btn';
    riskBtn.type = 'button';
    riskBtn.textContent = 'Map';
    riskBtn.setAttribute('aria-label', 'Open risk map');
    riskBtn.style.cssText = 'position:fixed;right:calc(12px + env(safe-area-inset-right,0px));'
      + 'top:calc(190px + env(safe-area-inset-top,0px));min-width:64px;min-height:44px;'
      + 'padding:0 12px;border-radius:11px;border:1px solid #4d5b55;background:rgba(20,28,26,.9);'
      + 'color:#f2e7cf;font:700 13px system-ui,sans-serif;z-index:14;display:none;pointer-events:auto;';
    document.body.appendChild(riskBtn);
    if (!document.getElementById('rsw-map-btn-style')) {
      const st = document.createElement('style');
      st.id = 'rsw-map-btn-style';
      st.textContent = 'body.survival-mode #rsw-map-btn{display:flex !important;align-items:center;justify-content:center}'
        + ' body:has(.overlay.open) #rsw-map-btn, body.build-mode #rsw-map-btn, body.photo-mode #rsw-map-btn{display:none !important}';
      document.head.appendChild(st);
    }
    riskBtn.addEventListener('click', () => { if (riskUi) riskUi.toggle(); });
    // Escape closes the risk map without also triggering the pause overlay.
    if (!window.__rswRiskEscBound) {
      window.__rswRiskEscBound = true;
      document.addEventListener('keydown', (ev) => {
        if (ev.key === 'Escape' && riskUi && riskUi.isOpen && riskUi.isOpen()) {
          ev.preventDefault();
          ev.stopImmediatePropagation();
          riskUi.hide();
        }
      }, true);
    }
  }

  // SIEGE: forecast, breach graph, heat, traps, decay and report normalizer.
  try {
    siegeDirector = createSiegeDirector({
      seed: survivalProfile.seed,
      getDay: () => raidDayNow(),
      getPieces: () => raidDefensePieces(),
      footprintOf: (p) => raidFootprintOf(p),
      maxHpOf: (p) => raidMaxHpOf(p),
      labelOf: (p) => raidLabelOf(p),
      isGateOpen: (p) => raidIsGateOpen(p),
      getSite: () => (base && base.isLoaded() ? base.getSite() : null),
      getClaimedSiteId: () => claimedBaseId(),
      isForced: () => !!(window.__rsw && window.__rsw.forceRaidNight),
      applyDamage: (index, amount) => raidApplyDamage(index, amount),
      onEvent: handleSurvivalEvent,
      onBanner: (text, secs) => raidSay(text, secs),
    });
    if (survivalProfile.siege) siegeDirector.load(survivalProfile.siege);
    siegeDirectorReady = true;
  } catch (e) { siegeDirector = null; siegeDirectorReady = false; }
  try { initFieldKit(); } catch (e) { /* Field Kit is best effort */ }
  // F2: the journal page. Opened from Pause (index.html #journal-btn) or from
  // the risk map header. The game pauses while the sheet is open.
  try {
    journalUi = createJournalUi({ doc: document });
    const jb = document.getElementById('journal-btn');
    if (jb) jb.addEventListener('click', () => openJournal());
    const rmHead = document.querySelector('#rm-overlay .rm-head');
    const rmClose = rmHead ? rmHead.lastElementChild : null;
    if (rmHead && rmClose) {
      const mb = document.createElement('button');
      mb.id = 'rm-journal-btn'; mb.type = 'button'; mb.className = 'rm-close';
      mb.textContent = 'Journal'; mb.setAttribute('aria-label', 'Open journal');
      mb.style.cssText = 'width:auto;padding:0 12px;font:700 13px system-ui,sans-serif;';
      mb.addEventListener('click', () => openJournal());
      rmHead.insertBefore(mb, rmClose);
    }
  } catch (e) { journalUi = null; }

  // BUILD-FEEL: passive goal strip, short hints and synth cues. Existing
  // objective strip and guided start stay untouched.
  if (!goalStrip) {
    goalStrip = createGoalStrip({
      isActive: () => !!(state.survival && !state.timed && state.mode === 'play' && !photoMode),
    });
  }
  if (!onboarding) {
    onboarding = createOnboarding();
    onboarding.load(survivalProfile.flags && survivalProfile.flags.buildFeel);
  }
  if (!buildSfx) {
    initAudio();
    const cueMap = {
      'trap-place': 'build-place', 'build-remove': 'build-remove',
      'chit-sell': 'pickup', 'chit-buy': 'pickup', beacon: 'pickup',
      'goal-pop': 'pickup', 'raid-warn': 'hollow-aggro', 'trap-fire': 'build-place',
      'roof-lift': 'build-place', 'build-error': 'build-error',
      'build-place': 'build-place', 'build-repair': 'build-repair',
    };
    buildSfx = {
      play: (name) => { try { sound(cueMap[name] || 'build-place'); } catch (e) {} return true; },
      setEnabled: () => true,
    };
  }

  const objectives = createObjectives({
    steps: SURVIVAL_STEPS,
    onUpdate: ({ step, index }) => {
      if (!survival || survival.objMuted) return; // muted during replay-restore
      const advanced = index !== survival.lastObjective;
      if (advanced) {
        survival.lastObjective = index;
        saveSurvivalStore({ objIndex: index }); // bank progress (incl. completion)
        syncVehButtons(); // chain completion may early-unlock the bike
      }
      if (survival.guide && survival.guide.ownsObjective()) return; // guided start owns the objective line
      if (!step) { survival.hud.setObjective('Survive the swarm — build and hold'); return; }
      survival.hud.setObjective(step.text);
      if (advanced && step.hint) survival.hud.toast(step.hint, 3.6);
    },
    onComplete: () => {
      if (!survival || survival.objMuted) return;
      if (survival.guide && survival.guide.ownsObjective()) { syncVehButtons(); return; }
      survival.hud.setObjective('Survive the swarm — build and hold');
      survival.hud.toast('Town Hall reached. Now survive the swarm.', 5);
      syncVehButtons();
    },
  });
  modelSources['hollow'] = modelPack.peek(MODEL_IDS.hollow) ? 'new:' + MODEL_IDS.hollow : 'old';
  const swarm = createSwarm();
  const nightRaid = createNightRaid({
    THREE, scene,
    groundHeight: (x, y) => {
      const z = sampleGroundGrid(x, y);
      return Number.isFinite(z) ? z : groundHeight(x, y);
    },
    getPieces: () => raidDefensePieces(),
    footprintOf: (p) => raidFootprintOf(p),
        getObstacles: () => housePathObstacles(),
    collideBody: (x, y, r) => collideBodyPush(x, y, r),
    getPlayer: () => ({ x: player.x, y: player.y, crouch: !!(input.crouch || combat.crouch) }),
    onPlayerHit: (hit) => {
      const res = hurtPlayer(hit && hit.damage, hit && hit.x, hit && hit.y);
      if (res.damage <= 0) {
        if (survival && survival.hud) survival.hud.toast(res.dodged ? 'Dodged the raider.' : 'Raider missed.', 1.1);
        return;
      }
      if (survival && survival.hud) survival.hud.toast(res.blocked ? 'Blocked the raider.' : 'Raider hit you.', 1.2);
    },
    actorModel: (index, kind) => {
      if (kind === 'hallow') return modelPack.peek(MODEL_IDS.hollow);
      if (kind === 'shepherd') return modelPack.peek(MODEL_IDS.storyNpcs.shepherd) || modelPack.peek(MODEL_IDS.raiders.night);
      const keys = ['night', 'nightB', 'nightC'];
      const id = MODEL_IDS.raiders[keys[index % keys.length]];
      return id ? modelPack.peek(id) : null;
    },
    enhanceActor: (clone) => enhanceModelLook(clone, { pedestrian: true }),
    disposeActorLook: (clone) => disposeRiderLook(clone),
    getSite: () => (base && base.isLoaded() ? base.getSite() : null),
    getClaimedSiteId: () => claimedBaseId(),
    isGateOpen: (p) => raidIsGateOpen(p),
    maxHpOf: (p) => raidMaxHpOf(p),
    labelOf: (p) => raidLabelOf(p),
    applyDamage: (index, amount) => raidApplyDamage(index, amount),
    isYardLit: () => homeLit(),
    steal: () => stealFromBaseStash(),
    onBanner: (text, secs) => raidSay(text, secs),
    onReport: (report) => {
      lastRaidReport = report;
      saveSurvivalStore({ lastReport: report });
      archiveActiveSite();
    },
    isForced: () => !!(window.__rsw && window.__rsw.forceRaidNight),
    onEvent: (type, payload) => handleSurvivalEvent(type, payload),
    onActorDown: (drop) => {
      if (!weapons || !drop) return;
      const d = raiderDropFor(drop.index);
      if (!d) return;
      weapons.dropAt(d.item, drop.x, drop.y, d.ammo != null ? { ammo: d.ammo } : undefined);
      if (survival && survival.hud) survival.hud.toast('Raider dropped gear — grab it.', 2.2);
    },
    rng: streamRng(survivalProfile.seed, 'raid', 'walk'),
  });
  const computeGuideRoute = (from, to) => {
    try {
      if (!roadRouter && town && Array.isArray(town.roads)) roadRouter = createRoadRouter(town.roads);
      const r = roadRouter ? roadRouter.route(from, to) : null;
      return r ? routeThroughEntranceGap(r, entrance, from, to) : null;
    } catch (e) { return null; }
  };
  const guide = createGuidedStart({
    THREE, scene, camera, storage: profileStorageShim,
    hasPriorProgress: () => {
      try {
        if (survivalProfile && ((Number(survivalProfile.day) || 1) > 1
          || (Number(survivalProfile.survival && survivalProfile.survival.objIndex) || 0) > 0
          || (survivalProfile.base && Array.isArray(survivalProfile.base.pieces) && survivalProfile.base.pieces.length))) return true;
        const s = JSON.parse(localStorage.getItem('rsw.survival.v1') || 'null');
        if (s && ((Math.round(Number(s.day)) || 1) > 1 || (Math.round(Number(s.objIndex)) || 0) > 0)) return true;
        const c = JSON.parse(localStorage.getItem('rsw.base.claim.v1') || 'null');
        if (c && c.siteId) return true;
        const layout = JSON.parse(localStorage.getItem('rsw.base.v1') || 'null');
        if (layout && (layout.siteId || (Array.isArray(layout.pieces) && layout.pieces.length))) return true;
      } catch (e) { /* ignore */ }
      return false;
    },
    getPlayer: () => player,
    getMode: () => state.mode,
    isSurvival: () => state.survival,
    isIntroActive: () => {
      const h = document.getElementById('rsw-survival-hud');
      return !!(h && (h.classList.contains('sh-intro-on') || h.classList.contains('sh-card-on')));
    },
    getLoot: () => (survival ? survival.loot : null),
    getSites: () => (base && base.listSites ? base.listSites() : []),
    getActiveSite: () => (base && base.getSite ? base.getSite() : null),
    getClaimedSiteId: () => (baseBuildUi && baseBuildUi.getClaimedSiteId ? baseBuildUi.getClaimedSiteId() : null),
    isStoryPlateActive: () => { try { return storyPlateActive(); } catch (e) { return false; } },
    isFreeRoamGuide: () => guideFreeRoamNow(),
    onHelpCard: () => showHelpCardNow(),
    getPieces: () => (base && base.listPieces ? base.listPieces() : []),
    getDay: () => survivalDay,
    getBoardTemplate: () => vehicleTemplates.skate || null,
    preferredSiteId: HOME_1205_SITE_ID,
    getHouse: () => baseHouse,
    getHouseOpenings: () => (baseHouse ? baseHouse.getOpenings() : []),
    getHouseDoor: () => (baseHouse ? baseHouse.worldDoor() : null),
    getCarParts: () => ({ parts: { ...starterCar.parts }, unlocked: starterCar.unlocked }),
    getCarPos: () => ({ x: starterCar.x, y: starterCar.y }),
    roadRoute: computeGuideRoute,
    setVeh: (type) => setVeh(type),
    getOnFoot: () => ((player.vehType || player.type) === 'walk'),
    groundHeight: (x, y) => groundHeight(x, y),
    toast: (text, secs) => toast(text, secs),
    hudToast: (text, secs) => { if (survival && survival.hud && survival.hud.toast) survival.hud.toast(text, secs); },
    isBuildMode: () => buildMode,
    sound: (name) => sound(name),
  });
  survival = { hud, entrance, night, loot, objectives, spawn: START_1295,
    lastObjective: -1, cycle: 0, banked: 0, swarm, nightRaid, guide, risk: riskMap, siege: siegeDirector, riskUi, lootPlaces };
  if (window.__rsw) window.__rsw.nightRaid = nightRaid;
  initF12Tutorial();
  initF13PhoneUi();
  initF16Polish();
  weapons = createWeaponSystem({
    THREE, scene, modelPack,
    getPlayer: () => player,
    getRig: () => rigs[player.vehType || player.type] || null,
    groundHeight: (x, y) => groundHeight(x, y),
    onToast: (text, secs) => { if (survival && survival.hud) survival.hud.toast(text, secs); else toast(text, secs); },
    onSound: (kind) => sound(kind),
    hitMelee: (req) => weaponMeleeStrike(req),
    hitGun: (req) => weaponGunShot(req),
    onShot: (sx, sy, sz, dx, dy) => {
      if (comicVfx) comicVfx.muzzleFlash(sx, sy, sz, dx, -dy);
      gameJuice.kick('melee', dx, dy, 0.9);
    },
    onHit: (hx, hyUp, hz, hits, kills, impact) => {
      juiceImpactLive('gun', { x: hx, y: -hz, impact: impact || 1, heavy: true, lift: hyUp });
      if (!comicVfx) return;
      comicVfx.hitSparks(hx, hyUp, hz, Math.min(10, 4 + hits * 2), impact || 1);
      comicVfx.bloodSplatter(hx, hyUp, hz, 0.85 + Math.min(0.6, hits * 0.15));
      if (kills > 0) comicVfx.impactStar(hx, hyUp, hz, 1.1);
    },
    isActive: () => !!(state.survival && state.mode === 'play'),
    spawn: START_1295,
  });
  survival.weapons = weapons;
  if (window.__rsw) window.__rsw.weapons = weapons;
  if (window.__rsw) {
    window.__rsw.grantLiveFirearm = grantLiveFirearm;
    window.__rsw.reputation = () => reputationWanted.getState();
    window.__rsw.midLate = () => midLateArcs.getState();
    // F8 probe: stage the late story for the phone rig (sets save state only;
    // every beat is then played through the real Use + card path at the site).
    window.__rsw.stageLate = (late = 'seals', extra = {}, flags = {}) => {
      storyState = { ...storyState, early: 'early-done', ...flags };
      // F10 fix: re-staging a late beat on a late-done save must work without
      // passing mainDone:false (the beat sets it again when it resolves).
      midLateArcs.load({ ...midLateArcs.getState(), mid: 'mid-done', mainDone: false, ...extra, late });
      persistStory();
      try { if (typeof syncUseButton === 'function') syncUseButton(); } catch (e) {}
      return midLateArcs.getState();
    };
    // F9 probe: stage the Sam arc for the phone rig (sets save state only;
    // every beat is then played through the real Use + card path at 1205).
    window.__rsw.stageMid = (mid = 'glimpse', extra = {}, flags = {}) => {
      storyState = { ...storyState, early: 'early-done', ...flags };
      midLateArcs.load({ ...midLateArcs.getState(), late: 'none', mainDone: false, ...extra, mid });
      persistStory();
      try { if (typeof syncUseButton === 'function') syncUseButton(); } catch (e) {}
      return midLateArcs.getState();
    };
    window.__rsw.samState = () => {
      const st = midLateArcs.getState();
      const pres = samPresence(st);
      const p = earlySam ? earlySam.position : null;
      return {
        mid: st.mid, trust: st.samTrust, outcome: samOutcome(st), presence: pres,
        where: samWorld.where || null, visible: !!(earlySam && earlySam.visible),
        pos: p ? { x: Math.round(p.x * 100) / 100, y: Math.round(-p.z * 100) / 100 } : null,
        anchor: pres.where === 'ridge' ? { x: GLIMPSE_SITE.x, y: GLIMPSE_SITE.y }
          : pres.where === 'door' ? { x: SAM_DOOR_SITE.x, y: SAM_DOOR_SITE.y }
          : pres.where === 'barn' ? { x: SAM_BARN_SITE.x, y: SAM_BARN_SITE.y }
          : pres.where === 'fence' || pres.where === 'yard' ? { x: SAM_YARD_SITE.x, y: SAM_YARD_SITE.y } : null,
        clip: earlySam && earlySam.userData ? (earlySam.userData.currentAnim || '') : '',
        probes: st.samProbes, yardPieces: st.yardPieces, yardJobs: st.yardJobs.slice(),
        hideChoice: st.hideChoice, samTaken: !!st.samTaken, nameEarned: !!st.samNameEarned,
        kinshipKnown: !!st.kinshipKnown, prisonSecret: !!st.prisonSecret,
        journal: samJournal(st),
      };
    };
    window.__rsw.samJournal = () => samJournal(midLateArcs.getState());
    window.__rsw.midTrust = () => midLateArcs.getState().samTrust;
    window.__rsw.townSchedules = () => townSchedules.all(scheduleCtxNow());
    window.__rsw.commitCrime = (crime, ctx) => {
      const r = reputationWanted.crime(crime, ctx || { day: raidDayNow() });
      persistStory();
      tickWantedHud();
      return r;
    };
    window.__rsw.setWanted = (n) => {
      reputationWanted.load({ ...reputationWanted.getState(), wanted: n });
      persistStory();
      tickWantedHud();
      return reputationWanted.getState();
    };
    window.__rsw.unlockMidLate = () => {
      storyState = normalizeStoryState({ ...storyState, early: 'early-done' });
      persistStory();
      tickMidLateStory(0.016);
      return midLateArcs.getState();
    };
  }
  campLight = new THREE.PointLight(0xff9a3c, 0, 16, 2);
  campLight.name = 'camp-light'; // probe handle: teardown zeroes its intensity
  scene.add(campLight);
  extraColliders.push(...entrance.colliders);
  window.__rsw.survival = survival;
  window.__rsw.guide = guide;
  window.__rsw.guideRoute = computeGuideRoute;
  window.__rsw.profile = () => survivalProfile;
  window.__rsw.lootDirector = () => lootDirector;
  window.__rsw.siege = () => siegeDirector;
  window.__rsw.riskMap = () => riskMap;
  window.__rsw.fieldKit = () => fieldKit;
  window.__rsw.openFieldKit = (tab) => { try { if (fieldKit) fieldKit.show(tab); } catch (e) {} };
  // F2 mission framework probes: plate model, mission data, journal sheet.
  window.__rsw.missionHud = () => missionHudNow();
  window.__rsw.missions = () => missionSet;
  window.__rsw.journalModel = () => journalModelNow();
  window.__rsw.openJournal = () => openJournal();
  // F15 probes: unlock table row for today, state, waking summary, world bits.
  window.__rsw.f15 = () => ({ day: raidDayNow(), state: normalizeF15State(f15State), unlock: unlockForDay(raidDayNow()), unlocksUpTo: unlocksUpTo(raidDayNow()).pieces.length, tenDays: tenDaysJournal(raidDayNow()), discoveries: DISCOVERIES.map((d) => ({ id: d.id, name: d.name, x: d.x, y: d.y, found: f15IsFound(f15State, d.id) })), weaponSpawns: F15_WEAPON_SPAWNS.map((w) => ({ id: w.id, day: w.day, weapon: w.weapon, x: w.x, y: w.y, taken: f15WeaponTaken(f15State, w.id) })), routeCache: ROUTE_CACHE, landmark: LEANING_OAK });
  window.__rsw.f15Use = () => f15UseAction();
  window.__rsw.waking = () => { try { const a = helpModelNow(); const day = raidDayNow(); const p = (survival && typeof dayProgressNow === 'function') ? dayProgressNow() : 0; return wakingCard(day, { report: { lines: [] }, todayAsk: a && a.line ? a.line : '', day01: p }); } catch (e) { return null; } };
  // F10 probes: choice ledger, consequences (what + world), side job, walker.
  window.__rsw.choiceLedger = () => normalizeChoiceLedger(choiceLedger);
  window.__rsw.consequences = () => consequencesNow();
  window.__rsw.worldConsequences = () => {
    const cq=consequencesNow();
    return {
      rows: cq.rows, checkpoint: cq.checkpoint, pikePosters: cq.pikePosters, pikeCrew: cq.pikeCrew,
      councilTone: cq.councilTone, samLine: cq.samLine, wantedHeat: cq.wantedHeat, sideJob: cq.sideJob,
      world: {
        roadblockColour: lateWorld.roadblockPosts[0] ? '#'+lateWorld.roadblockPosts[0].material.color.getHexString() : null,
        postersVisible: lateWorld.posters.filter((p)=>p.visible).length,
        exposed: lateWorld.exposed.filter((x)=>x.visible).length,
        crewVisible: lateWorld.crew.filter((f)=>f.visible).length,
        noticeColour: lateWorld.noticeBoard ? '#'+lateWorld.noticeBoard.material.color.getHexString() : null,
        sealsVisible: lateWorld.seals.filter((g)=>g.visible).length,
      },
    };
  };
  window.__rsw.sideJob = () => {
    const side=normalizeSideState(storyState.side);
    const ctx={ stock:{ metal:inventory.metal||0, cloth:inventory.cloth||0 } };
    const where=sideJobWhere();
    return { side, where, board: boardModel(storyState, choiceLedger, raidDayNow()),
      card: sideOfferCard(where||'board', storyState, choiceLedger, raidDayNow(), ctx),
      effects: sideJobEffects(choiceLedger), info: sideStateInfo() };
  };
  window.__rsw.stageSide = (job='none', step=0, choice='unset') => {
    storyState=normalizeStoryState({ ...storyState, early:'early-done', side:{ v:1, job, step, choice } });
    persistStory(); try{ syncUseButton(); }catch(e){}
    return storyState.side;
  };
  window.__rsw.stageChoiceLedger = (ids=[]) => {
    choiceLedger=normalizeChoiceLedger({ v:1, entries: (Array.isArray(ids)?ids:[]).map((id)=>({ id, day: raidDayNow() })) });
    persistStory(); applyConsequencesToWorld();
    return normalizeChoiceLedger(choiceLedger);
  };
  window.__rsw.contactsWalker = (choice='confront') => combinedFailureSummary(choice);
  window.__rsw.contactsWalkerAll = () => walkCombinedFailureAllChoices();
  // F11 probes: ending resolver preview, post-game flag, return to lot, new game.
  window.__rsw.postGame = () => normalizePostGame(postGame);
  window.__rsw.ending = (override) => endgameNow(override);
  window.__rsw.showEnding = () => showEndingCard();
  window.__rsw.showEpilogue = () => { showEpilogueCard(); return true; };
  window.__rsw.showCredits = () => { showCreditsCard(); return true; };
  window.__rsw.returnToLot = () => returnToLot();
  window.__rsw.newGame = () => newGameStory();
  window.__rsw.journalOpen = () => !!(journalUi && journalUi.isOpen());
  window.__rsw.closeJournal = () => { if (journalUi) journalUi.close(); };
  window.__rsw.pendingMissionCard = () => (pendingMissionCard ? pendingMissionCard.mission.id : null);
  // Probe handles for survival verification: read the live needs, place the
  // rider, set speed, and set needs without playing the whole day.
  window.__rsw.survivalState = () => ({
    health: state.health, stamina: state.stamina, hunger: state.hunger, thirst: state.thirst,
    fuel: state.fuel, x: player.x, y: player.y, z: player.z, h: player.h, v: player.v,
    type: player.type, mode: state.mode,
  });
  window.__rsw.setPlayerPos = (x, y, h) => {
    player.x = Number(x); player.y = Number(y);
    if (Number.isFinite(h)) player.h = h;
    player.v = 0;
    player.z = groundHeight(player.x, player.y);
    snapChaseCamera();
  };
  window.__rsw.walkPlayerTo = (x, y, h) => {
    player.x = Number(x); player.y = Number(y);
    if (Number.isFinite(h)) player.h = h;
    player.v = 0;
    player.z = groundHeight(player.x, player.y);
  };
  window.__rsw.setPlayerV = v => { player.v = Number(v) || 0; };
  window.__rsw.setSurvivalNeeds = v => {
    if (!v) return;
    for (const k of ['health', 'hunger', 'thirst', 'fuel']) {
      if (Number.isFinite(v[k])) state[k] = Math.max(0, Math.min(100, v[k]));
    }
  };
  window.__rsw.setVeh = setVeh;
  window.__rsw.syncVehButtons = syncVehButtons;
  window.__rsw.groundAt = (x, y) => groundHeight(x, y);
  window.__rsw.collideBody = (x, y, r) => collideBodyPush(x, y, r);
  window.__rsw.hitImpact = (damage, maxHp) => hitImpact(damage, maxHp);
  window.__rsw.cameraDir = () => {
    const v = new THREE.Vector3();
    camera.getWorldDirection(v);
    return { x: v.x, y: v.y, z: v.z };
  };
  window.__rsw.cameraPose = () => ({
    x: camera.position.x, y: camera.position.y, z: camera.position.z,
    mode: chaseCam.state.mode, dist: chaseCam.state.dist,
    player: { x: player.x, y: player.y, h: player.h },
  });
}

let last = 0;
function frame(t) {
  // iPhone 14 Pro and newer deliver frames at 120 Hz. Drawing every callback
  // doubles GPU work until the phone throttles and the session starts to lag.
  if (PHONE_SUSTAINED && last) {
    const since = (t - last) / 1000;
    if (since < iosFrameCap - 0.0008) {
      requestAnimationFrame(frame);
      return;
    }
  }
  const rawDt = (t - (last || t)) / 1000;
  const dt = Math.min(0.05, rawDt);
  // Run-clock credit: real elapsed on normal frames; a >0.25 s frame is a
  // load hitch / stall, credited only the sim cap so the day clock, needs
  // and search channel pause with the rider instead of burning wall time.
  const clockDt = clockCredit(rawDt);
  // Meter/governor read the unclamped dt (capped at 0.5s): clamped dt pinned
  // the display at exactly 20 fps on anything slower (QA audit).
  if (rawDt > 0) { const m = Math.min(rawDt, 0.5); const k = PHONE_SUSTAINED ? 0.8 : 0.95; fpsTimeEma = fpsTimeEma ? fpsTimeEma * k + m * (1 - k) : m; fpsEma = 1 / fpsTimeEma; }
  last = t;
  try {
    // game-feel hit stop: freeze the simulation for a few frames on a landed
    // blow; the weapon system and camera still tick on real dt.
    const juiceSimDt = gameJuice.tick(dt, juiceNow(), {
      speed: Math.abs(player.v || 0), maxV: (VEH[player.vehType || player.type] || VEH.skate || { maxV: 12 }).maxV,
    });
    const hitStopping = !!(weapons && state.survival && weapons.isHitStopping())
      || (juiceSimDt <= 1e-6 && gameJuice.hitStop.isFrozen());
    // F1: reading an arrival or letter card is not punished. While a modal
    // story card is open the simulation (day clock, needs, story timer) holds.
    const cardHold = storyCardOpen();
    // F4a: a downed player: the sim holds for two seconds, the readout counts
    // down in real time, then the death card opens.
    if (state.mode === 'play' && playerDownT > 0) {
      playerDownT = Math.max(0, playerDownT - rawDt);
      if (survival && survival.hud && survival.hud.setDown) survival.hud.setDown(downState(playerDownT));
      if (playerDownT <= 0) finishRun('death');
    }
    const downHold = playerDownT > 0;
    const simDt = (hitStopping || cardHold || downHold) ? 0 : dt;
    const simClockDt = (hitStopping || cardHold || downHold) ? 0 : clockDt;
    if (!(PHONE_SUSTAINED && state.mode === 'play' && fpsEma && fpsEma < (govLocked30 ? 28 : 52))) tickShaderWarm();
    pollGamepad(dt);
    update(simDt, simClockDt);
    // A released Use tap stays true for the one update() that reads it above.
    if (useTapKeep > 0 && --useTapKeep === 0 && !usePointerDown) input.use = false;
    if (weapons) weapons.update(state.mode === 'play' ? rawDt : 0);
    // F4a: drill enemies tick on sim time; reticle + soft aim lock on real time.
    try { tickF4Drill(simDt); tickF4Gun(rawDt); } catch (e) { /* combat feel is optional */ }
    if (weapons && weapons.heldRoot && weapons.activeDef && weapons.activeDef()
        && weapons.activeDef().kind === 'gun') {
      const rig = rigs[player.vehType || player.type];
      const hand = findHandR(rig);
      const held = weapons.heldRoot();
      if (held && hand) attachFirearmToHandR(held, hand);
    }
    tickPlayerAnimations(simDt);
    if (social && !state.survival) social.update(dt);
    updateCamera(dt);
    if (weapons) weapons.afterCamera(camera, rawDt);
    if (atmosphere) atmosphere.update(dt, camera);
    tickRain(dt);
    if (lighting) lighting.update(dt, player);
    if (landmarks) {
      try {
        const nightAmt = lighting && lighting.debug ? (lighting.debug().night || 0) : 0;
        if (landmarks.setNight) landmarks.setNight(nightAmt);
        landmarks.update(player, dt);
      } catch (e) { /* landmarks optional */ }
    }
    if (dressing) dressing.update(dt, camera, player);
    if (worldDressing) {
      if (worldDressing.setCamera) worldDressing.setCamera(camera);
      worldDressing.update(player, dt);
    }
    if (overgrowth) overgrowth.update(dt, camera, player);
    if (zoneScatter) zoneScatter.update(player);
    if (layoutVisual) {
      if (layoutVisual.setCamera) layoutVisual.setCamera(camera);
      layoutVisual.update(player.x, player.y);
    }
    updateBuildingOverridesNear(player.x, player.y);
    updateGroundTiles();
    try {
      const st = chunkStream.update({ x: player.x, y: player.y, camera });
      window.__rsw.chunkStats = st;
    } catch (e) { /* streaming is visual-only */ }
    if (interiors) interiors.update(player.x, player.y);
    if (blueprintMarkers && blueprintMarkers.update) {
      blueprintMarkers.update(player.x, player.y, COARSE_POINTER ? 180 : 320);
    }
    if (state.survival) {
      buildingEntry.update(player, player.type);
      for (const d of doorBook.all()) buildingEntry.setDoorOpen(d.buildingIndex, !!d.open);
      buildingWallColliders = buildingEntry.wallColliders();
      tickLockpickHud(dt);
      if (doorShakeT > 0) doorShakeT = Math.max(0, doorShakeT - dt);
    }
    if (placement) placement.update(player.x, player.y);
    if (survival && state.survival) {
      syncSurvivalVisualTod();
      const nightP = survival.night.getProgress();
      if (dressing) dressing.setNight(nightP);
      if (worldDressing) worldDressing.setNight(nightP);
      if (lighting && lighting.setNight) {
        // Same night amount that lights the lamps: new models lift as the
        // moon takes over, and stay authored in daylight (player_look.js).
        // The road lift reads the same night amount so the paint dims at night.
        const rswNightAmt = lighting.setNight(nightP);
        setModelLookNight(rswNightAmt);
        rswSetRoadNight(rswNightAmt);
      }
    }
    if (baseBuildUi) baseBuildUi.update(dt, t);
    if (buildMode && base) base.update(dt);
    if (survival && survival.guide && state.survival) {
      const cardHold = storyCardOpen();
      survival.guide.update(cardHold ? 0 : dt, cardHold ? 0 : clockDt);
      tickF12Teach(cardHold ? 0 : dt);
    }
    if (survival && state.survival) f16TickNotices();
    updateHud();
    tickAtmosphere(dt);
    tickUi(dt);
    tickGovernor();
    tickMinimap(dt);
    syncPlayerShadow();
    tickVfx(dt);
    if (vfx && vfx.speedLines && Math.abs(player.v) > 6.2) {
      try {
        _speedDir.x = Math.sin(player.h);
        _speedDir.z = -Math.cos(player.h);
        vfx.speedLines(vfxPoint(player.x, player.y, 0.9), _speedDir,
          { intensity: Math.min(1, Math.abs(player.v) / 12) });
      } catch (e) { /* optional */ }
    }
    updateGreetPrompt();
    // S3 mist cards: yaw-only billboards on the ground, one instanced draw.
    if (mist) {
      try {
        mist.update(dt, {
          camera,
          variant: atmoMistVariant,
          quality: atmoForce.quality !== null ? atmoForce.quality : (atmosphereShed ? 0 : visualQualityLevel()),
          fogColor: scene.fog.color,
        });
      } catch (e) { /* mist is never a requirement */ }
    }
    // S8 phone composite: screen-space player mask so value bands never land
    // on the skater (HUD is DOM above the canvas, so it is never banded).
    if (filmicPost && filmicPost.setPlayerScreen) filmicPost.setPlayerScreen(player.x, player.y, player.z);
    // Sky horizon reads the live fog colour after grade + weather + flash.
    if (atmosphere && atmosphere.setFogColor) atmosphere.setFogColor(scene.fog.color);
    if (post) post.render(); else renderer.render(scene, camera);
    if (window.__rsw && renderer.info && renderer.info.render) {
      window.__rsw.worldCalls = window.__rsw.sceneCalls ?? renderer.info.render.calls;
      window.__rsw.worldTris = window.__rsw.sceneTris ?? renderer.info.render.triangles;
    }
  } catch (err) {
    // One bad frame must not kill the loop: rethrowing here skipped the
    // requestAnimationFrame below and froze the game permanently.
    hudVeh.textContent = 'Game error: ' + err.message;
    if (window.__rsw) window.__rsw.lastFrameError = String(err && err.message || err);
  }
  requestAnimationFrame(frame);
}

hudVeh.textContent = 'Building the town…';
hudSpeed.textContent = '';
hudScore.textContent = '0';
hudTime.textContent = formatTime(RUN_SECONDS);

// Ambient-air lamps: lit world lamps first (a few near base + strip), then
// the shipped street dressing lamps. Moths only navigate to lit lamps.
function syncAirLamps() {
  if (!air || typeof air.setLamps !== 'function') return;
  const lamps = [];
  try { if (worldDressing && worldDressing.litLamps) lamps.push(...worldDressing.litLamps()); } catch (e) {}
  try { if (dressing && dressing.litLamps) lamps.push(...dressing.litLamps()); } catch (e) {}
  try { air.setLamps(lamps.slice(0, 32)); } catch (e) { /* moths optional */ }
}

// Build (or rebuild) the street dressing on the current ground authority.
// The baked ground grid and the visible terrain mesh arrive after town.json,
// so the first pass bakes DEM heights for grass/props/wires; rebuilding once
// the authority changes seats them on the surface the player actually rides.
// Apply any already-loaded Wave 5 v2 nature GLBs to worldDressing, dressing, and overgrowth.
function applyLoadedNatureModels() {
  try { if (worldDressing && worldDressing.applyNatureModels) worldDressing.applyNatureModels(modelPack); } catch (e) {}
  try { if (dressing && dressing.applyNatureModels) dressing.applyNatureModels(modelPack); } catch (e) {}
  try { if (overgrowth && overgrowth.applyNatureModels) overgrowth.applyNatureModels(modelPack); } catch (e) {}
}

let natureModelsQueued = false;
function scheduleNatureModelsLazy() {
  if (natureModelsQueued) return;
  natureModelsQueued = true;
  const ids = Object.values(MODEL_IDS.nature || {});
  if (!ids.length) return;
  const loadAll = async () => {
    for (const id of ids) {
      await modelPack.ensure([id]);
      applyLoadedNatureModels();
    }
  };
  if (PHONE_BOOT) queueBootTrickle('nature-models', loadAll);
  else setTimeout(() => { loadAll().catch(() => {}); }, 600);
}

function refreshVisualDressing(create) {
  if (!create && !dressing) return;
  try {
    if (dressing && dressing.dispose) dressing.dispose();
    // Start at the live visual tier: phones (tier 0) only build and draw the
    // 260-clump phone crop, desktop builds the full local field.
    const q0 = visualQualityLevel();
    dressing = createVisualDressing({ scene, town, groundHeight: (x, y) => groundHeight(x, y), quality: q0 });
    if (overgrowth && overgrowth.dispose) overgrowth.dispose();
    overgrowth = createOvergrowth({ scene, town, groundHeight: (x, y) => groundHeight(x, y), quality: q0, placement: placementDoc });
    if (COARSE_POINTER && overgrowth) {
      scene.traverse(o => {
        if (o.parent && o.parent.name === 'overgrowth-century' && o.isInstancedMesh) o.castShadow = false;
      });
    }
    window.__rsw.visual.overgrowth = overgrowth;
    window.__rsw.visual.dressing = dressing;
    dressing.setPreset(window.__rsw.timeOfDay || 'Noon');
    syncAirLamps();
    applyVisualQuality();
    try { if (lighting && lighting.refreshLamps) lighting.refreshLamps(); } catch (e) { /* optional night cards */ }
    applyLoadedNatureModels();
  } catch (err) { window.__rsw.visualError = 'dressing: ' + err.message; }
}

const blenderRectsP = fetch('web/blender_buildings.json')
  .then(r => { if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); })
  .catch(() => null);

// Phone: 12 MB ground grid parses in the trickle (DEM heights serve until
// it lands, then everything reseats via groundAuthority). Desktop: now.
const loadGroundGrid = () => fetch('web/ground.json')
  .then(r => { if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); })
  .then(params => fetch('web/' + params.file)
    .then(r => { if (!r.ok) throw new Error('HTTP ' + r.status); return r.arrayBuffer(); })
    .then(buf => {
      // Blender terrain mesh is the final ground authority; a late grid
      // must not reseat the world after reveal.
      if (terrainHeightSampler) return;
      groundGrid = { ...params, data: new Int16Array(buf) };
      // Procedural roads/terrain are the visible surface until the
      // Blender map lands; the baked grid belongs to that terrain.
      if (!roadSurface) groundHeight = worldGroundHeight;
      // Upgrade reseats everything placed on DEM heights (loot included).
      groundAuthority.setGrid((x, y) => sampleGroundGrid(x, y));
      if (window.__rsw) window.__rsw.groundAuthority = groundAuthority;
      try { if (survival && survival.entrance && survival.entrance.refreshGround) survival.entrance.refreshGround(); }
      catch (e) { /* entrance refresh is best-effort */ }
      if (town.roads.length) {
        refreshVisualDressing(false);
        if (state.mode !== 'play') settleRigToPlayer();
      }
      // Saved base pieces and the Lee Street house loaded before the grid must
      // re-seat on the exact ground authority the player uses.
      try { if (baseHouse) baseHouse.reseat(); } catch (e) {}
      try { if (base && base.isLoaded && base.isLoaded()) rebuildBaseColliders(); } catch (e) {}
      try { setupStarterGlow(); } catch (e) {}
    }))
  .catch(() => { /* no baked grid: the DEM sampler stays in charge */ });
// Phone: skip the baked grid entirely (2026-12-19 crashfix2). The
// procedural terrain mesh is DEM-sampled, so DEM heights are already
// consistent with what is drawn; the grid only reseated everything
// visibly after reveal and cost a 12 MB parse on the crash peak.
if (!PHONE_BOOT) loadGroundGrid();

let dataStageDone = 0;
const dataStageTick = () => loadScreen.tick('data', ++dataStageDone, 4);
const roadPaintReady = fetch('data/game/road_paint.json')
  .then(r => { if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); })
  .catch(() => null).then(v => { dataStageTick(); return v; });
// Editable water widths/depths/colours; failure falls back to the defaults
// mirrored in web/water_geometry.js, never to missing creeks.
const waterConfigReady = fetch('data/game/water.json')
  .then(r => { if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); })
  .catch(() => null).then(v => { dataStageTick(); return v; });
const poisReady = fetch('data/game/pois.json')
  .then(r => { if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); })
  .catch(() => null).then(v => { dataStageTick(); return v; });
const baseSitesReady = fetch('data/game/base_sites.json')
  .then(r => { if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); })
  .catch(() => null).then(v => { dataStageTick(); return v; });
// Layout A placement layer (named street signs, new-asset parked cars,
// full driveways from the actual road to the building): loads beside the
// town, never blocks it. Failure is a missing dressing layer, not a dead
// game. Car GLBs are ensured first; a missing model spawns nothing and
// gets no collider. Colliders go to extraColliders, visible-layer only.
// Layout A visual consumer: new modeled buildings close on the real
// footprints, facing the actual roads. Awaited beside buildingOverridesReady
// so procedural suppression is decided before buildWorld; failure is a
// missing layer (old buildings stay), never a dead game.
const layoutVisualReady = fetch('data/game/layout_corridor.json')
  .then(r => { if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); })
  .then(doc => {
    const c = sanitizeCorridor(doc);
    window.__rsw.layoutCorridor = { ...c, counts: zoneCounts(c.placements) };
    const modelIds = [...new Set(c.placements.map(p => p.modelId))];
    // Phone gate: only templates placed within 600 m of spawn (the 1295->
    // 1205 corridor) parse before first frame; the rest trickle in and the
    // consumer is rebuilt whole, so nothing near spawn pops in late and
    // far buildings simply arrive with the rebuild.
    const downtownBoot = [2279, -3050];
    const nearDowntown = (anchor) => Array.isArray(anchor)
      && Math.hypot(anchor[0] - downtownBoot[0], anchor[1] - downtownBoot[1]) <= 500;
    const gateIds = PHONE_BOOT
      ? [...new Set(c.placements.filter(p => bootNear(p.anchor, 600) || nearDowntown(p.anchor)).map(p => p.modelId))]
      : modelIds;
    const makeLayout = () => {
      layoutVisual = createLayoutVisualConsumer({
        scene, groundAuthority, groundHeight: (x, y) => groundHeight(x, y), data: doc, modelPack,
        // Mobile crash budget: 700 m downtown = ~4.1M building tris.
        ...(COARSE_POINTER ? {
          viewRadiusM: govRadiusShrunk ? LAYOUT_MOBILE_GOVERNOR_RADIUS_M : LAYOUT_MOBILE_VIEW_RADIUS_M,
          inkRadiusM: govRadiusShrunk ? LAYOUT_MOBILE_GOVERNOR_INK_RADIUS_M : LAYOUT_MOBILE_INK_RADIUS_M,
          cellSizeM: 80,
          // Far cells swap to cheap shells; close-up buildings stay full GLBs.
          lodRadiusM: 124,
          shadowRadiusM: 56,
        } : {}),
      });
      if (layoutVisual.setCamera) layoutVisual.setCamera(camera);
      layoutVisual.update(player.x, player.y);
      window.__rsw.layoutVisual = layoutVisual;
    };
    const makeInteriors = () => modelPack.ensure([...INTERIOR_PROP_IDS]).then(() => {
      try {
        interiors = createInteriorsProximity({
          scene, groundAuthority, data: doc, modelPack,
          activeIds: layoutVisual.activeIds,
        });
        interiors.update(player.x, player.y, true);
        window.__rsw.interiors = interiors;
      } catch (err) {
        window.__rsw.interiorsError = String((err && err.message) || err);
      }
    });
    countGateModels('layout', gateIds, (d, t) => { layoutParts.layout = [d, t]; paintLayoutStage(); });
    return modelPack.ensure(gateIds).then(() => {
      layoutParts.layout = [gateIds.length || 1, gateIds.length || 1]; paintLayoutStage();
      makeLayout();
      if (PHONE_BOOT) {
        const farIds = modelIds.filter(id => !gateIds.includes(id));
        queueBootTrickle('far-layout+interiors', async () => {
          for (const id of farIds) {
            await modelPack.ensure([id]);
            await yieldTrickleFrame();
          }
          const old = layoutVisual;
          makeLayout();
          if (old && old.dispose) old.dispose();
          try {
            if (blenderMap) window.__rsw.layoutRemoval = layoutVisual.applyToMap(blenderMap);
          } catch (e) { /* procedural suppression already applied */ }
          enqueueShaderWarm(scene);
          await makeInteriors();
        });
        return layoutVisual.debug();
      }
      // Interiors proximity: dress only buildings the consumer actually
      // spawned (activeIds), with new-asset props loaded by proximity.
      // Soft-fail: a missing interior layer never blocks the layout.
      return makeInteriors().then(() => layoutVisual.debug());
    });
  })
  .catch(err => {
    window.__rsw.layoutVisualError = String((err && err.message) || err);
    return null;
  });
const placementReady = fetch('data/game/placement.json')
  .then(r => { if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); })
  .then(data => {
    placementDoc = data;
    if (overgrowth && overgrowth.setPlacement) overgrowth.setPlacement(data);
    const carModelIds = [...new Set((data.parked_cars || [])
      .map(c => c.model_id).filter(Boolean))];
    const gateIds = PHONE_BOOT
      ? [...new Set((data.parked_cars || []).filter(c => bootNear(c.anchor, 600))
        .map(c => c.model_id).filter(Boolean))]
      : carModelIds;
    const makePlacement = () => {
      placement = createPlacementConsumer({
        scene, groundAuthority, data, colliderSink: extraColliders, modelPack,
        groundHeight: (x, y) => groundHeight(x, y),
        // Driveway aprons drape on the same max(DEM, drawn terrain) as
        // the roads, or coarse terrain buries them too.
        visualGroundHeight: (x, y) => groundHeight(x, y), // same surface authority as feet/wheels
        ...(COARSE_POINTER ? {
          viewRadiusM: govRadiusShrunk ? LAYOUT_MOBILE_GOVERNOR_RADIUS_M : LAYOUT_MOBILE_VIEW_RADIUS_M,
        } : {}),
      });
      placement.update(player.x, player.y);
      window.__rsw.placement = placement;
    };
    return modelPack.ensure(gateIds).then(() => {
      makePlacement();
      if (PHONE_BOOT) {
        const farIds = carModelIds.filter(id => !gateIds.includes(id));
        if (farIds.length) queueBootTrickle('far-placement-cars', async () => {
          for (const id of farIds) {
            await modelPack.ensure([id]);
            await yieldTrickleFrame();
          }
          const old = placement;
          makePlacement();
          if (old && old.dispose) old.dispose(); // also drops its colliders
          enqueueShaderWarm(scene);
        });
      }
      return placement.debug();
    });
  })
  .catch(err => { window.__rsw.placementError = String((err && err.message) || err); });

// Lane 2 scatter: Layout A zone-density props, new modeled GLBs only,
// distance-culled clones near the player (see web/zone_scatter.js).
// Loads beside the town, never blocks it; no colliders, so scatter can
// never block the guided route or create invisible walls.
const scatterReady = fetch('data/game/zone_scatter.json')
  .then(r => { if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); })
  .then(data => {
    zoneScatter = createZoneScatterConsumer({
      scene, groundAuthority, data, modelPack,
      ...(COARSE_POINTER ? { radiusM: 170, cap: 24 } : {}),
    });
    if (blenderMap) zoneScatter.setVisible(false);
    window.__rsw.zoneScatter = zoneScatter;
  })
  .catch(err => { window.__rsw.zoneScatterError = String((err && err.message) || err); return null; });

// World dressing layer (trees / tall grass clumps / road lamps) reads the
// frozen layout files only; failure is a missing dressing layer, never a
// dead game.
const worldDressingReady = Promise.all([
  fetch('data/game/layout_corridor.json').then(r => r.ok ? r.json() : null).catch(() => null),
  fetch('data/game/zone_scatter.json').then(r => r.ok ? r.json() : null).catch(() => null),
  fetch('data/game/placement.json').then(r => r.ok ? r.json() : null).catch(() => null),
]).then(([layout, scatter, placement]) => ({ layout, scatter, placement }))
  .catch(() => null);

fetch('town.json')
  .then(async r => {
    if (!r.ok) throw new Error('HTTP ' + r.status);
    // Real byte progress for the needle; parse completes the stage.
    const total = Number(r.headers.get('content-length')) || 0;
    if (r.body && r.body.getReader && total > 0) {
      const reader = r.body.getReader(); const chunks = []; let got = 0;
      for (;;) {
        const { done, value } = await reader.read();
        if (done) break;
        chunks.push(value); got += value.length;
        loadScreen.set('town', Math.min(0.92, got / total));
      }
      const buf = new Uint8Array(got); let off = 0;
      for (const c of chunks) { buf.set(c, off); off += c.length; }
      const data = JSON.parse(new TextDecoder().decode(buf));
      loadScreen.complete('town');
      return data;
    }
    const data = await r.json();
    loadScreen.complete('town');
    return data;
  })
  // Wait briefly for the blender rects so buildWorld can seed the downtown
  // anchor from the merged footprint set (see buildWorld); null = OSM only.
  .then(data => Promise.all([data, Promise.race([
    blenderRectsP.then(v => { window.__rswRectsSource = v ? 'loaded' : 'fetch-error'; return v; }),
    new Promise(res => { setTimeout(() => { window.__rswRectsSource = 'timeout'; res(null); }, 4000); })]),
    itemModelsReady, buildingOverridesReady, layoutVisualReady, roadPaintReady, poisReady, baseSitesReady, waterConfigReady, worldDressingReady]))
  .then(([data, rectsData, , , , paintData, poisData, siteData, waterCfg, dressingDocs]) => {
    const rects = rectsData && rectsData.rects ? rectsData.rects : null;
    if (paintData && Array.isArray(paintData.roads)) roadPaintSource = paintData;
    if (waterCfg && typeof waterCfg === 'object') waterConfig = waterCfg;
    const preTown = new Set(scene.children);
    buildWorld(data, rects);
    // Capture town meshes BEFORE survival/base init (bug-sweep F1): their
    // groups are JS-built gameplay objects, not town geometry, and must
    // never enter the Blender-load hide set (game.js hide loop). Name
    // exclusions are belt-and-braces if init order ever changes again.
    townMeshes = scene.children.filter(o => !preTown.has(o) && o !== extrasMesh
      && o.name !== 'base-system' && o.name !== 'scavenge-nodes'
      && o.name !== 'base-gate-visuals' && o.name !== 'rogersville-entrance'
      && o.name !== 'hollow-swarm' && o.name !== 'placement-consumer'
      && o.name !== 'interiors-proximity'
      && o.name !== 'water-geometry'
      && o.name !== 'zone-scatter'
      && o.name !== 'world-dressing'
      && o.name !== 'layout-visual-consumer'
      && o.name !== 'chunk-architecture'
      && o.name !== 'layout-foundation-skirts'
      && o.name !== 'layout-lod-shells'
      && o.name !== 'procedural-town'
      && o.name !== 'procedural-ground');
    // Phone keeps the procedural town as the shipped map. Merge leftover
    // unique meshes by material inside each 80 m cell so downtown does
    // not submit one draw per curb, fence post and wall.
    if (PHONE_BOOT && townMeshes.length) {
      const townRoot = new THREE.Group();
      townRoot.name = 'procedural-town';
      for (const mesh of townMeshes) {
        if (mesh.parent) mesh.parent.remove(mesh);
        townRoot.add(mesh);
      }
      scene.add(townRoot);
      try {
        window.__rsw.staticBatch = batchStaticMeshes(townRoot, {
          cellSize: CHUNK_SIZE_M, minCount: 2,
        });
      } catch (err) {
        window.__rsw.staticBatchError = String((err && err.message) || err);
      }
      townRoot.traverse(obj => {
        if (obj.isMesh || obj.isInstancedMesh) obj.matrixAutoUpdate = false;
      });
      townMeshes = [townRoot];
    }
    initSurvival(poisData, siteData);
    initBase();
    window.__rsw.townMeshes = townMeshes;
    mergeBlenderCollision(rects || []);
    rebuildCollisionGrid();
    try { if (survival) reseatInteriorLoot(); } catch (e) { /* loot reseat after collision merge */ }
    // Building overrides: drop in loaded models after town capture (so the
    // group is not hidden with townMeshes) and add colliders only where the
    // old building left none. Old collisions are kept.
    try {
      buildingOverrides.placeModels();
      window.__rsw.buildingColliders = buildingOverrides.applyColliders(town);
      rebuildCollisionGrid();
    } catch (err) {
      modelPack.warn('building-overrides', 'placement: ' + String((err && err.message) || err));
    }
    try { addMissingLayoutColliders(); } catch (e) { /* collision fill is best effort */ }
    try { reseatInteriorLoot(); } catch (e) { /* outdoor caches stay searchable */ }
    // Street dressing is added after the town-mesh capture and after the
    // Blender collision merge: it is a visual layer, not town geometry, and
    // must stay visible when the Blender map replaces the procedural town.
    refreshVisualDressing(true);
    // World dressing: trees, tall grass clumps and road lamps on the frozen
    // layout. Added after the town-mesh capture so it stays visible over the
    // Blender map; failure is a missing layer, never a dead game.
    try {
      try {
        if (window.__rsw.roadInfrastructure && window.__rsw.roadInfrastructure.dispose) {
          window.__rsw.roadInfrastructure.dispose();
        }
        window.__rsw.roadInfrastructure = createRoadInfrastructure({
          scene, town: data, modelPack,
          groundHeight: (x, y) => groundHeight(x, y),
          clearOfBuildings: (x, y, pad) => buildingClearGrid
            ? clearOfBuildings(buildingClearGrid, x, y, pad) : true,
          quality: visualQualityLevel(),
          spawn: BOOT_SPAWN,
          downtown: town.spawn ? [town.spawn.x, town.spawn.y] : null,
          isMobile: COARSE_POINTER,
        });
      } catch (e) { modelPack.warn('road-infrastructure', String((e && e.message) || e)); }
      if (dressingDocs && dressingDocs.layout) {
        worldDressing = createWorldDressing({
          scene, town: data, layout: dressingDocs.layout,
          scatter: dressingDocs.scatter, placement: dressingDocs.placement,
          groundAuthority, groundHeight: (x, y) => groundHeight(x, y),
          quality: visualQualityLevel(),
        });
        worldDressing.setPreset(window.__rsw.timeOfDay || 'Noon');
        window.__rsw.worldDressing = worldDressing;
        syncAirLamps();
      }
    } catch (err) {
      window.__rsw.worldDressingError = String((err && err.message) || err);
    }
    applyLoadedNatureModels();
    scheduleNatureModelsLazy();
    try {
      chunkStream.update({ x: player.x, y: player.y, camera, budget: 64 });
    } catch (err) {
      window.__rsw.chunkStreamError = String((err && err.message) || err);
    }
    placePlayer();
    // The title screen opens at the town entrance, the survival start.
    if (survival) {
      player.x = survival.spawn.x;
      player.y = survival.spawn.y;
      player.h = survival.spawn.h;
      player.z = groundHeight(player.x, player.y);
    }
    setVeh('skate');
    state.best = loadBest();
    state.mode = 'title';
    if (titleBest) paintBest();
    updateHud();
    if (window.__rswMark) window.__rswMark('rsw:title');
    loadScreen.complete('items'); loadScreen.complete('layout');
    loadScreen.complete('data');
    loadScreen.set('world', 0.1);
    if (window.__rsw) window.__rsw.loadScreen = loadScreen;
    // Nothing spawn-visible may land after reveal (Tension 2026-12-19:
    // "we can see the roads and stuff load in — we shouldn't, that's why
    // we have a load screen"). Sequentially, behind the opaque screen:
    // placement/scatter layers, parked + starter cars, rider/vehicle rigs,
    // two rendered frames. Desktop also gates on the Blender map + shader
    // compile. PHONE DOES NOT (crash 2026-12-19 after PR #285): the 41 MB
    // map decodes to ~128 MB geometry / 10,410 nodes / 549 materials;
    // parsing it while every gate asset is retained, then renderer.compile
    // uploading all of it, recreated the jetsam the boot diet (PR #199)
    // removed. Phone instead reveals the finished procedural town (roads
    // built, nothing popping at spawn) and the map trickles LAST, alone,
    // after the menu — its swap is masked by a fade (loadBlenderMap).
    (async () => {
      try { await Promise.all([placementReady, scatterReady]); } catch (e) {}
      // Aprons may have seated before buildWorld set the terrain sampler.
      try { if (placement && placement.reseat) placement.reseat(); } catch (e) {}
      loadScreen.set('world', 0.25);
      try {
        await loadCars();
        parkedCarsGroup = placeCars();
        placeStarterCar();
        initTraffic();
        // Placement cars already draw the parked fleet. The cloned GLB
        // copies are a second full set of meshes and were the bulk of
        // phone draw calls whenever the Blender map stayed unloaded.
        if (placement && placement.counts && placement.counts.carsSpawned > 0) {
          if (parkedCarsGroup) parkedCarsGroup.visible = false;
          if (parkedPadsMesh) parkedPadsMesh.visible = false;
        }
      } catch (err) { hudSpeed.textContent = 'Cars: ' + err.message; }
      loadScreen.set('world', 0.4);
      try { await initPlayerVehicles(); } catch (e) {}
      loadScreen.set('world', 0.55);
      if (PHONE_BOOT) {
        // Phone: NEVER load the Blender map (2026-12-19, Tension still
        // crashing + watching the road load in). Played headless: heap
        // already ~300 MB at ready before the map; the 41 MB GLB decodes
        // to ~128 MB / 549 materials, and its swap replaces terrain,
        // roads and buildings under a black fade — that swap IS the
        // visible road loading in, and the parse is the crash peak.
        // The procedural town + Layout A is complete and final from
        // reveal: roads, terrain and buildings never change after Begin.
        window.__rsw.blenderMapSkippedPhone = true;
      } else {
        const mapOk = await loadBlenderMap();
        if (mapOk) {
          if (parkedCarsGroup) parkedCarsGroup.visible = false;
          if (parkedPadsMesh) parkedPadsMesh.visible = false;
          // Layout/scatter may have been created after the map swap ran.
          try { if (layoutVisual) window.__rsw.layoutRemoval = layoutVisual.applyToMap(blenderMap); } catch (e) {}
          if (zoneScatter) zoneScatter.setVisible(false);
        }
      }
      loadScreen.set('world', 0.92);
      // Warm shaders (desktop only: compile uploads every material in the
      // scene — on phone that GPU spike is part of the crash) + render real
      // frames behind the opaque load screen, so the first revealed frame
      // is the finished scene, not a compile hitch over half-built roads.
      if (!PHONE_BOOT) { try { renderer.compile(scene, camera); } catch (e) {} }
      // Ready gate proof (Tension 2026-12-19): tap-to-start only after
      // the finished road/terrain/near buildings are built AND rendered
      // behind the opaque screen. Roads build in buildWorld above; if
      // they somehow did not, hold the screen instead of revealing dirt.
      if (!window.__rsw.proceduralRoads || !window.__rsw.proceduralRoads.built) {
        loadScreen.fail('Roads did not finish loading');
        return;
      }
      requestAnimationFrame(frame);
      await new Promise(res => requestAnimationFrame(() =>
        requestAnimationFrame(res)));
      window.__rsw.gateRendered = {
        roads: window.__rsw.proceduralRoads, at: performance.now(),
      };
      loadScreen.complete('world');
      loadScreen.ready();
      startBootTrickle();
      if (hint) setTimeout(() => { hint.style.opacity = '0'; }, 9000);
    })();
  })
  .catch(err => {
    loadScreen.fail('Could not load the town map: ' + err.message);
    hudVeh.textContent = 'Could not load the town map: ' + err.message + ' ';
    // A dead end needs a way out: name the failure and offer a 44 px retry.
    const retry = document.createElement('button');
    retry.textContent = 'Tap to retry';
    retry.style.cssText = 'pointer-events:auto;margin-left:8px;min-height:44px;padding:8px 12px;';
    retry.addEventListener('click', () => location.reload());
    hudVeh.appendChild(retry);
  });
