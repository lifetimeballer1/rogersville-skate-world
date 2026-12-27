// Rogersville Skate World - offline support (service worker, scope = site root).
//
// Install precaches the app shell and the core module, data and audio graph so
// the first offline load works without visiting every screen. After that it is
// network-first for every same-origin GET: an online load is always the fresh
// deploy, and each successful response is kept so the next load without a
// network has the last good copy. The cache name is bumped with the precache
// list and older rsw- caches are deleted on activate, so a new deploy is never
// paired with old files. Registration is fail-soft (index.html); a failure here
// just leaves the plain network behaviour.

const CACHE = 'rsw-runtime-v5';
const MAX_CACHE_BYTES = 8 * 1024 * 1024;

const APP_SHELL = [
  './',
  './index.html',
  './manifest.webmanifest',
  './town.json',
  './web/ground.json',
  './web/blender_buildings.json',
];

// Generated at deploy time by scripts/generate_app_icons.py; absent in a dev
// checkout, so a missing icon is skipped instead of failing the install.
const OPTIONAL_SHELL = [
  './icon-192.png',
  './icon-512.png',
  './apple-touch-icon.png',
];

const DATA = [
  './data/game/base_pieces.json',
  './data/game/base_sites.json',
  './data/game/building_overrides.json',
  './data/game/layout_corridor.json',
  './data/game/loot_tables.json',
  './data/game/placement.json',
  './data/game/pois.json',
  './data/game/recipes.json',
  './data/game/road_paint.json',
  './data/game/siege.json',
  './data/game/water.json',
  './data/game/zone_scatter.json',
];

const AUDIO = [
  './web/audio/bike_chain.mp3',
  './web/audio/bike_roll.mp3',
  './web/audio/car_crash.mp3',
  './web/audio/car_door.mp3',
  './web/audio/car_engine_drive.mp3',
  './web/audio/car_engine_idle.mp3',
  './web/audio/car_horn.mp3',
  './web/audio/door_creak.mp3',
  './web/audio/foley/alabama_night_ambience.mp3',
  './web/audio/foley/crowbar_impact.mp3',
  './web/audio/foley/gravel_footsteps.mp3',
  './web/audio/foley/gun_pistol.mp3',
  './web/audio/foley/gun_reload.mp3',
  './web/audio/foley/gun_rifle.mp3',
  './web/audio/foley/gun_shotgun.mp3',
  './web/audio/foley/radio_static_crackle.mp3',
  './web/audio/foley/skate_ollie_pop.mp3',
  './web/audio/foley/skate_roll_asphalt.mp3',
  './web/audio/footsteps.mp3',
  './web/audio/grind_scrape.mp3',
  './web/audio/gun_shot.mp3',
  './web/audio/heartbeat.mp3',
  './web/audio/hollow_growl.mp3',
  './web/audio/house_place.mp3',
  './web/audio/loot_rummage.mp3',
  './web/audio/melee_hit.mp3',
  './web/audio/melee_swing.mp3',
  './web/audio/night_ambience.mp3',
  './web/audio/radio_static.mp3',
  './web/audio/skate_bail.mp3',
  './web/audio/skate_land.mp3',
  './web/audio/skate_ollie.mp3',
  './web/audio/skateboard_roll.mp3',
  './web/audio/traffic_pass.mp3',
  './web/audio/ui_tap.mp3',
  './web/audio/wind_loop.mp3',
];

// web/game.js and its static module graph, plus the lazy audio loop data.
const MODULES = [
  './web/ambient_air.js',
  './web/anim_manifest.js',
  './web/anim_pack.js',
  './web/atmosphere_mist.js',
  './web/atmosphere_variants.js',
  './web/audio_loops_data.js',
  './web/base.js',
  './web/base_build.js',
  './web/base_house.js',
  './web/base_house_site.js',
  './web/base_piece_models.js',
  './web/base_storage.js',
  './web/base_tiers.js',
  './web/blueprint_pickups.js',
  './web/build_feel.js',
  './web/build_sfx.js',
  './web/building_doors.js',
  './web/building_entry.js',
  './web/building_overrides.js',
  './web/businesses.js',
  './web/character_social.js',
  './web/chase_camera.js',
  './web/chunk_stream.js',
  './web/cloud_sky.js',
  './web/collision_slide.js',
  './web/combat_feel.js',
  './web/comic_look.js',
  './web/comic_sprites.js',
  './web/credits.js',
  './web/day_cycle.js',
  './web/daynight.js',
  './web/doors.js',
  './web/dread.js',
  './web/economy.js',
  './web/entrance.js',
  './web/examples/jsm/libs/meshoptimizer/meshoptimizer_decoder.module.js',
  './web/examples/jsm/loaders/GLTFLoader.js',
  './web/examples/jsm/utils/BufferGeometryUtils.js',
  './web/field_kit.js',
  './web/game.js',
  './web/game_audio.js',
  './web/game_juice.js',
  './web/gamepad.js',
  './web/graphic_black.js',
  './web/ground_authority.js',
  './web/guided_start.js',
  './web/hazard_needs.js',
  './web/house_interior.js',
  './web/ids.js',
  './web/instancing.js',
  './web/interior_containers.js',
  './web/interior_slots.js',
  './web/interiors_proximity.js',
  './web/landmarks.js',
  './web/layout_corridor.js',
  './web/layout_visual_consumer.js',
  './web/load_screen.js',
  './web/loot_director.js',
  './web/loot_interiors.js',
  './web/loot_places.js',
  './web/map_chunks.js',
  './web/mend_building.js',
  './web/mid_late_arcs.js',
  './web/model_pack.js',
  './web/nature_glb_swap.js',
  './web/night_raid.js',
  './web/night_ramp.js',
  './web/noir_toggle.js',
  './web/objectives.js',
  './web/overgrowth.js',
  './web/painted_canopy.js',
  './web/phone_post_probe.js',
  './web/photo_spots.js',
  './web/placement_consumer.js',
  './web/player_look.js',
  './web/prng.js',
  './web/prune_old_assets.js',
  './web/raid_light_cards.js',
  './web/rain_hook.js',
  './web/rain_particles.js',
  './web/rain_shaft.js',
  './web/reputation_wanted.js',
  './web/rider_motion.js',
  './web/risk_map.js',
  './web/risk_map_spatial.js',
  './web/risk_map_ui.js',
  './web/road_geometry.js',
  './web/road_infrastructure.js',
  './web/road_route.js',
  './web/scavenge.js',
  './web/siege.js',
  './web/skate_feel.js',
  './web/skinned_clone.js',
  './web/sound_layers.js',
  './web/start_route.js',
  './web/starter_car.js',
  './web/static_batch.js',
  './web/storage_system.js',
  './web/storage_wiring.js',
  './web/story_actors.js',
  './web/story_state.js',
  './web/story_talk.js',
  './web/surface_textures.js',
  './web/survival_hud.js',
  './web/survival_save.js',
  './web/terrain_grounding.js',
  './web/three.module.js',
  './web/touch_hud.js',
  './web/town_schedules.js',
  './web/vfx.js',
  './web/vfx_ground_tint.js',
  './web/visual_atmosphere.js',
  './web/visual_dressing.js',
  './web/visual_grade.js',
  './web/visual_lighting.js',
  './web/visual_post.js',
  './web/water_geometry.js',
  './web/weapons.js',
  './web/weather_systems.js',
  './web/weather_teeth.js',
  './web/world_dressing.js',
  './web/zone_scatter.js',
];

const PRECACHE = [...APP_SHELL, ...OPTIONAL_SHELL, ...MODULES, ...DATA, ...AUDIO];

self.addEventListener('install', (event) => {
  event.waitUntil((async () => {
    try {
      const cache = await caches.open(CACHE);
      await Promise.all(PRECACHE.map(async (url) => {
        try {
          const res = await fetch(url, { cache: 'reload' });
          if (res && res.ok) await cache.put(url, res);
        } catch (e) { /* missing file or offline install: skip this entry */ }
      }));
    } catch (e) { /* cache storage unavailable: network-only */ }
    try { await self.skipWaiting(); } catch (e) { /* older browser */ }
  })());
});

self.addEventListener('activate', (event) => {
  event.waitUntil((async () => {
    try {
      const keys = await caches.keys();
      await Promise.all(keys.filter((k) => k.startsWith('rsw-') && k !== CACHE)
        .map((k) => caches.delete(k)));
    } catch (e) { /* cache storage unavailable: nothing to clean */ }
    try { await self.clients.claim(); } catch (e) { /* older browser */ }
  })());
});

function cacheable(res) {
  const raw = res.headers.get('content-length');
  if (raw == null) return true;
  const len = Number(raw);
  return !Number.isFinite(len) || len <= MAX_CACHE_BYTES;
}

self.addEventListener('fetch', (event) => {
  const req = event.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return;
  if (url.pathname.endsWith('/sw.js')) return;

  event.respondWith((async () => {
    try {
      const res = await fetch(req);
      if (res && res.ok && res.type === 'basic' && cacheable(res)) {
        const copy = res.clone();
        event.waitUntil((async () => {
          try {
            const cache = await caches.open(CACHE);
            await cache.put(req, copy);
          } catch (e) { /* quota or an uncacheable response: serving it is enough */ }
        })());
      }
      return res;
    } catch (err) {
      let cached = null;
      try { cached = await caches.match(req); } catch (e) { cached = null; }
      if (!cached) {
        try { cached = await caches.match(req, { ignoreSearch: true }); } catch (e) { cached = null; }
      }
      if (cached) return cached;
      if (req.mode === 'navigate') {
        try {
          const shell = (await caches.match('./index.html')) || (await caches.match('./'));
          if (shell) return shell;
        } catch (e) { /* fall through to the network error */ }
      }
      throw err;
    }
  })());
});
