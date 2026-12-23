// F14 — sound that carries information.
// One event map (13 events: clip, bus, priority, gain, cooldown, fire site),
// a phone-speaker mix in dB (bus table, ambience duck under cards, important
// cue on top), dedupe per event, nothing plays before the first tap unlocks
// audio, haptics for hit and breach behind the Options switch, and zero new
// sound files (existing recorded pack reused).
import assert from 'node:assert';
import { readFileSync, existsSync, readdirSync, statSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';
import * as F14 from '../../web/f14_sound.js';
import { haptic } from '../../web/f12_tutorial.js';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..', '..');
const read = (p) => readFileSync(join(ROOT, p), 'utf8');
const game = read('web/game.js');
const audio = read('web/game_audio.js');
const touch = read('web/touch_hud.js');
const f12 = read('web/f12_tutorial.js');

let checks = 0;
const ok = (cond, msg) => { checks += 1; assert.ok(cond, msg); };

// ---- 1. Event map ---------------------------------------------------------
const KEYS = ['mission-open', 'mission-done', 'radio-new', 'radio-old', 'help-voice', 'trap-spring', 'chase', 'raid-horn', 'breach', 'dawn', 'toll-horn', 'ledger-page', 'ending'];
ok(F14.EVENT_KEYS.length === 13, 'event map has 13 events: ' + F14.EVENT_KEYS.length);
for (const k of KEYS) ok(F14.EVENT_KEYS.includes(k), 'event in map: ' + k);
for (const k of F14.EVENT_KEYS) {
  const ev = F14.SOUND_EVENTS[k];
  ok(typeof ev.clip === 'string' && ev.clip.length > 0, 'clip name: ' + k);
  ok(existsSync(join(ROOT, 'web/audio', ev.clip)), 'clip on disk: ' + k + ' -> ' + ev.clip);
  if (ev.fallback) ok(existsSync(join(ROOT, 'web/audio', ev.fallback)), 'fallback on disk: ' + k);
  ok(Object.prototype.hasOwnProperty.call(F14.BUS_DB, ev.bus) && ev.bus !== 'master' && ev.bus !== 'music', 'bus is a cue bus: ' + k + ' -> ' + ev.bus);
  ok(Number.isInteger(ev.priority) && ev.priority >= 1 && ev.priority <= 5, 'priority 1..5: ' + k);
  ok(Number.isFinite(ev.gainDb) && ev.gainDb <= 0 && ev.gainDb >= -30, 'gain in dB: ' + k);
  ok(Number.isFinite(ev.phoneGainDb) && ev.phoneGainDb >= 0 && ev.phoneGainDb <= 4, 'phone lift dB: ' + k);
  ok(Number.isFinite(ev.cooldownMs) && ev.cooldownMs >= 200, 'cooldown ms: ' + k);
  ok(typeof ev.fire === 'string' && ev.fire.length > 10, 'fire site documented: ' + k);
  ok(game.includes("f14Fire('" + k + "')"), 'fire site wired in game.js: ' + k);
}
// the 13 event keys are unique as object keys (the map is an object literal)
ok(Object.keys(F14.SOUND_EVENTS).length === 13, 'no duplicate keys in the map');
ok(!/SOUND_EVENTS\[[^\]]+\]\s*=/.test(read('web/f14_sound.js').split('export const EVENT_KEYS')[0]), 'map is a frozen literal, not built by assignment');

// fire sites sit in the right functions
ok(/function radioStaticBurst\(secs\)\{[^\n]*f14Fire\('radio-new'\)/.test(game), 'radio-new fires in radioStaticBurst');
ok(/f14Fire\('radio-old'\)[\s\S]{0,200}openStoryPanel/.test(game), 'radio-old fires on the Pause -> Radio tap');
ok(/function showHelpCardNow\(\)[\s\S]{0,400}f14Fire\('help-voice'\)/.test(game), 'help-voice fires when the help card opens');
ok(/type === 'raid:warn' \|\| type === 'raid:start'\)[\s\S]{0,300}f14Fire\('raid-horn'\)/.test(game), 'raid-horn fires on raid:warn/raid:start');
ok(/type === 'raid:breached'\)[\s\S]{0,200}f14Fire\('breach'\)/.test(game), 'breach fires on raid:breached');
ok(/type === 'trap:triggered'\)[\s\S]{0,900}f14Fire\('trap-spring'\)/.test(game), 'trap-spring fires on trap:triggered');
ok(/function showEndingCard\(\)[\s\S]{0,900}f14Fire\('ending'\)/.test(game), 'ending fires when the ending card opens');
ok(/card\.id==='checkpoints'\)\{[^\n]*f14Fire\('toll-horn'\)/.test(game), 'toll-horn fires when the Redrock checkpoint card opens');
ok(/r\.event === 'ledger'[^\n]*\{[\s\S]{0,160}f14Fire\('ledger-page'\)/.test(game), 'ledger-page fires on the ledger reveal');
ok((game.match(/f14Fire\('dawn'\)/g) || []).length === 2, 'dawn fires at both dawn-report call sites: ' + (game.match(/f14Fire\('dawn'\)/g) || []).length);
ok(/missionCard\(\{[\s\S]{0,900}f14Fire\('mission-done'\)/.test(game), 'mission-done fires when the F2 completion card opens');
ok(/f14LastMissionKey[\s\S]{0,200}f14Fire\('mission-open'\)/.test(game) && /missionHudNow\(\);[\s\S]{0,500}f14LastMissionKey/.test(game), 'mission-open fires when the live mission id changes');
ok(/raidLine !== f14LastRaidLine[\s\S]{0,160}f14Fire\('chase'\)/.test(game), 'chase fires when the raid HUD line reports a hunter');

// ---- 2. Mix (audio-design: dB buses, ducking, phone speaker) --------------
ok(F14.BUS_DB.sfx === 0 && F14.BUS_DB.ambience === -4 && F14.BUS_DB.ui === -3 && F14.BUS_DB.voice === 1 && F14.BUS_DB.music === -6, 'bus dB table: sfx 0, ambience -4, ui -3, voice +1, music -6');
ok(F14.CARD_AMBIENCE_DUCK_DB === -18 && F14.CARD_MUSIC_DUCK_DB === -12, 'card duck: ambience -18 dB, music -12 dB');
ok(F14.PRIORITY_DUCK_DB === -6 && F14.PRIORITY_DUCK_MS === 900, 'priority duck: -6 dB for 900 ms');
const rest = F14.mixState({});
const card = F14.mixState({ cardOpen: true });
const imp = F14.mixState({ cardOpen: true, importantCue: true });
ok(rest.ambience === -4 && rest.music === -6 && rest.voice === 1, 'rest mix: ambience -4, music -6, voice +1');
ok(card.ambience === -22, 'ambience ducks to -22 dB under a card: ' + card.ambience);
ok(card.music === -18, 'music ducks to -18 dB under a card: ' + card.music);
ok(card.voice === rest.voice && card.sfx === 0 && card.ui === -3, 'card duck never touches sfx, ui or voice');
ok(imp.ambience === -28, 'important cue ducks ambience a further -6 dB: ' + imp.ambience);
ok(card.ambienceDuckDb === -18 && imp.ambienceDuckDb === -24, 'duck totals reported in dB');
ok(Math.abs(F14.ambienceBusGain({}) - Math.pow(10, -4 / 20)) < 1e-9, 'ambience bus linear gain = 10^(-4/20)');
ok(Math.abs(F14.ambienceBusGain({ cardOpen: true }) - Math.pow(10, -22 / 20)) < 1e-9, 'ambience bus linear gain under card = 10^(-22/20)');
ok(Math.abs(F14.mixState({}).master - (-1.72)) < 0.01, 'master headroom about -1.72 dB: ' + F14.mixState({}).master);
// important cues (priority >= 4) sit on top
const important = F14.EVENT_KEYS.filter((k) => F14.isImportant(k));
for (const k of ['mission-done', 'radio-new', 'trap-spring', 'chase', 'raid-horn', 'breach', 'toll-horn', 'ending']) ok(important.includes(k), 'important cue: ' + k);
for (const k of ['mission-open', 'radio-old', 'help-voice', 'dawn', 'ledger-page']) ok(!important.includes(k), 'not a top cue: ' + k);
// cue gain = bus + event + phone lift; voice is never ducked by a card
ok(F14.cueGainDb('raid-horn') === F14.BUS_DB.sfx + F14.SOUND_EVENTS['raid-horn'].gainDb + 3, 'raid-horn cue = sfx bus + event gain + 3 dB phone lift: ' + F14.cueGainDb('raid-horn'));
ok(F14.cueGainDb('radio-new', { cardOpen: true }) === F14.cueGainDb('radio-new', { cardOpen: false }), 'radio-new cue is not ducked by a card');
for (const k of F14.EVENT_KEYS) {
  const withPhone = F14.cueGainDb(k, { phone: true });
  const noPhone = F14.cueGainDb(k, { phone: false });
  ok(Math.abs((withPhone - noPhone) - F14.SOUND_EVENTS[k].phoneGainDb) < 1e-9, 'phone lift applied exactly: ' + k);
  const spec = F14.playbackSpec(k, { phone: true });
  ok(spec && Math.abs(spec.gain - Math.pow(10, withPhone / 20)) < 1e-9, 'playback gain linear: ' + k);
  ok(spec.clip === F14.SOUND_EVENTS[k].clip && spec.bus === F14.SOUND_EVENTS[k].bus, 'playback spec clip/bus: ' + k);
}
ok(F14.cueGainDb('dawn', { cardOpen: true }) === F14.cueGainDb('dawn') + F14.CARD_AMBIENCE_DUCK_DB, 'an ambience-bus cue ducks with the bed under a card');
ok(F14.PHONE_BAND.includes('500') && F14.SPEAKER_NOTE.length > 20, 'phone speaker note present');
// engine wiring
ok(/import \{[^}]*BUS_DB[^}]*\} from '\.\/f14_sound\.js'/.test(audio), 'audio engine imports the F14 mix table');
ok(/const voice = ctx\.createGain\(\); voice\.gain\.value = dbToGain\(BUS_DB\.voice\)/.test(audio), 'voice bus created from the dB table');
ok(/sfx\.gain\.value = dbToGain\(BUS_DB\.sfx\)/.test(audio) && /ambience\.gain\.value = dbToGain\(BUS_DB\.ambience\)/.test(audio), 'sfx and ambience bus gains from the dB table');
ok(/voice\.connect\(master\)/.test(audio) && /buses = \{ master, sfx, ambience, ui, voice, music, comp, limiter \}/.test(audio), 'voice bus routed to master');
ok(/function applyCardDuck\(cardOpen, cueDuck\)/.test(audio) && /setParam\(buses\.ambience\.gain, dbToGain\(ambDb\), 0\.18\)/.test(audio), 'ambience duck ramps on the ambience bus (0.18 s)');
ok(/applyCardDuck\(!!input\.cardOpen, !!input\.cueDuck\)/.test(audio), 'audio update applies the card/priority duck');
ok(/comp\.threshold\.value = -16/.test(audio) && /limiter\.threshold\.value = -3/.test(audio), 'compressor -16 dB and limiter -3 dB stay in place');
ok(/function playCue\(spec, key\)/.test(audio) && /playCue, mixState: \(\) => \(\{ \.\.\.mixNow \}\)/.test(audio), 'engine exposes playCue and mixState');
ok(/cardOpen: !!\(document\.body && document\.body\.classList\.contains\('card-open'\)\),\n      cueDuck: performance\.now\(\) < f14CueDuckUntil/.test(game), 'game.js passes the F13 card-open state and cue duck to the mix');
ok(/if \(isImportant\(key\)\) f14CueDuckUntil = t \+ PRIORITY_DUCK_MS/.test(game), 'an important cue holds the priority duck for 0.9 s');

// ---- 3. Reuse the existing pack; no new sound files -----------------------
ok(F14.NEW_SOUNDS.length === 0, 'no new sound files');
const used = new Set(F14.EVENT_KEYS.map((k) => F14.SOUND_EVENTS[k].clip));
for (const clip of used) {
  ok(existsSync(join(ROOT, 'web/audio', clip)), 'reused clip exists: ' + clip);
  ok(statSync(join(ROOT, 'web/audio', clip)).size > 1000, 'reused clip has audio: ' + clip);
}
ok(used.size >= 8, 'at least 8 distinct recorded clips reused: ' + used.size);
ok(/All F14 cues reuse the existing recorded pack/.test(F14.SFX_REUSE_NOTE), 'reuse note names the pack');
const audioBytes = readdirSync(join(ROOT, 'web/audio')).filter((f) => /\.(mp3|wav|ogg)$/i.test(f)).reduce((n, f) => n + statSync(join(ROOT, 'web/audio', f)).size, 0);
ok(audioBytes < 2 * 1024 * 1024, 'recorded pack stays light for a phone: ' + Math.round(audioBytes / 1024) + ' KB');
ok(game.includes("import { SOUND_EVENTS, EVENT_KEYS, eventFor, cueGainDb, playbackSpec, isImportant, PRIORITY_DUCK_MS, createEventGate, hapticFor, mixState as f14MixState } from './f14_sound.js'"), 'game.js imports the F14 module');

// ---- 4. Gate: dedupe per event, nothing plays before unlock ---------------
{
  const g = F14.createEventGate(() => 0);
  g.unlock(900);
  const a = g.request('raid-horn', 1000);
  ok(a.play === true && a.reason === 'ok', 'first raid-horn plays');
  const b = g.request('raid-horn', 1100);
  ok(b.play === false && b.reason === 'inflight', 'second raid-horn while in flight is dropped: ' + b.reason);
  g.finish('raid-horn');
  const c = g.request('raid-horn', 1200);
  ok(c.play === false && c.reason === 'cooldown', 'raid-horn inside its cooldown is dropped: ' + c.reason);
  const d = g.request('raid-horn', 1000 + F14.SOUND_EVENTS['raid-horn'].cooldownMs);
  ok(d.play === true && d.reason === 'ok', 'raid-horn plays again after the cooldown');
  g.finish('raid-horn');
  const other = g.request('mission-done', 3600);
  ok(other.play === true, 'a different event is not blocked by another event cooldown');
  const unk = g.request('no-such-event', 3700);
  ok(unk.play === false && unk.reason === 'unknown', 'unknown event is dropped');
  const fired = g.log().filter((e) => e.play).length;
  ok(fired === 3, 'log records only three plays among all requests: ' + fired);
}
{
  const g = F14.createEventGate(() => 0);
  ok(g.isUnlocked() === false, 'gate starts locked (before the first tap)');
  const r1 = g.request('mission-open', 100);
  const r2 = g.request('mission-open', 150);
  ok(r1.play === false && r1.reason === 'locked-queued', 'mission-open before unlock is queued, not played');
  ok(r2.play === false && r2.reason === 'locked-queued' && g.queued().length === 1, 'same event before unlock queues once');
  const r3 = g.request('mission-done', 160);
  const r4 = g.request('radio-new', 170);
  const r5 = g.request('trap-spring', 180);
  ok(r3.play === false && r4.play === false && g.queued().length === 3, 'queue holds at most three events');
  ok(r5.play === false && r5.reason === 'locked-dropped', 'a fourth pre-unlock event is dropped: ' + r5.reason);
  ok(g.log().every((e) => e.play === false), 'nothing plays before unlock');
  const flushed = g.unlock(200);
  ok(g.isUnlocked() === true, 'unlock flips the gate');
  ok(flushed.length === 3 && flushed.includes('mission-open') && flushed.includes('mission-done') && flushed.includes('radio-new'), 'unlock flushes the queued events once: ' + flushed.join(','));
  ok(g.log().filter((e) => e.play).every((e) => e.reason === 'flushed-after-unlock'), 'flushed plays are marked flushed-after-unlock');
  const after = g.request('trap-spring', 300);
  ok(after.play === true, 'after unlock a new event plays directly');
}
{
  const g = F14.createEventGate(() => 0);
  g.request('trap-spring', 10);
  const flushed = g.unlock(10 + F14.QUEUE_TTL_MS + 1);
  ok(flushed.length === 0, 'a queued event older than the TTL is not flushed');
  ok(g.log().some((e) => e.reason === 'locked-expired'), 'expired queued event is logged locked-expired');
}
// game.js: the gate is created once, fired through f14Fire, and flushed after the first tap unlock
ok(/const f14Gate = createEventGate\(\(\) => performance\.now\(\)\)/.test(game), 'one gate in game.js');
ok(/function f14Fire\(key\) \{[\s\S]{0,400}f14SyncUnlock\(\);[\s\S]{0,200}f14Gate\.request\(key, t\)/.test(game), 'f14Fire syncs the unlock then asks the gate');
ok(/if \(gs && gs\.unlocked\) \{[\s\S]{0,160}const flushed = f14Gate\.unlock\(performance\.now\(\)\)/.test(game), 'the gate unlocks only when the audio engine reports unlocked');
ok(/function rollSound\(dt\) \{[\s\S]{0,200}f14SyncUnlock\(\)/.test(game), 'rollSound flushes queued cues after unlock');
ok(!/f14Gate\.unlock\(/.test(game.replace(/const flushed = f14Gate\.unlock\(performance\.now\(\)\)/, '')), 'game.js never unlocks the gate outside the audio-unlocked check');
// The flush is tied to the unlock itself: the engine tells the game the moment
// audio first unlocks, so queued cues play at the first tap, not only on the next
// frame or the next cue request (the live run showed queued:3 stuck after the tap).
{
  const audioSrc = readFileSync(join(ROOT, 'web/game_audio.js'), 'utf8');
  ok(/const unlockListeners = \[\];/.test(audioSrc), 'audio engine keeps a list of unlock listeners');
  ok(/function onUnlock\(fn\) \{[\s\S]{0,160}unlockListeners\.push\(fn\)/.test(audioSrc), 'onUnlock registers a listener once');
  ok(/let flipped = false;[\s\S]{0,120}unlocked = true;[\s\S]{0,40}flipped = true;/.test(audioSrc), 'unlock notes when audio flips to unlocked');
  ok(/if \(flipped\) \{\n\s+for \(const fn of unlockListeners\) \{ try \{ fn\(\); \} catch \(e\) \{ \/\* optional \*\/ \} \}/.test(audioSrc), 'unlock calls the listeners once when it flips');
  ok(/bindLifecycle, onUnlock, graphState/.test(audioSrc), 'onUnlock is exported on the engine');
  ok(/\(\) => \{ try \{ f14SyncUnlock\(\); \} catch \(e\) \{ \/\* optional \*\/ \} \}/.test(game) && /gameAudio\.onUnlock\(/.test(game), 'game.js flushes the gate from the engine unlock listener');
  ok(/const missed = f14Gate\.log\(\)\.slice\(n0\)\.filter\(\(e\) => !e\.play\)/.test(game), 'dropped/expired queued cues are read back from the gate log');
  ok(/reason: e\.reason \|\| 'locked-expired'/.test(game), 'dropped/expired queued cues are logged in the page sound log');
  ok(/f14PlayFlushed\(flushed, 0\);/.test(game), 'flushed cues are played through the foley-ready wait, not dropped while buffers decode');
  ok(/function f14FoleyReady\(\) \{[\s\S]{0,200}f\.ready \|\| !f\.started/.test(game), 'foley readiness check reads the foley load state');
  ok(/if \(!f14FoleyReady\(\) && tries < 24\) \{[\s\S]{0,160}f14PlayFlushed\(keys, tries \+ 1\)/.test(game), 'flush waits (bounded, 24 x 125 ms) for the foley buffers before playing');
  ok(/for \(const k of keys\) \{ f14PlayClip\(k, \{ reason: 'flushed-after-unlock' \}\); \}/.test(game), 'each flushed cue is logged once as flushed-after-unlock when it plays');
}
// Behaviour: queued before unlock, flushed once at unlock, queue empties, gate stays usable.
{
  const g = F14.createEventGate(() => 0);
  g.request('radio-new', 100); g.request('mission-done', 110); g.request('dawn', 120);
  ok(g.queued().length === 3 && g.isUnlocked() === false, 'three cues queued while locked');
  const flushed = g.unlock(200);
  ok(flushed.join(',') === 'radio-new,mission-done,dawn', 'unlock flushes every queued cue once in order: ' + flushed.join(','));
  ok(g.queued().length === 0 && g.isUnlocked() === true, 'queue is empty after the flush');
  ok(g.log().filter((e) => e.reason === 'flushed-after-unlock' && e.play).length === 3, 'three flushed-after-unlock play rows');
  ok(g.request('radio-new', 210).play === false, 'same cue right after the flush is still deduped (inflight)');
  g.finish('radio-new');
  ok(g.request('radio-new', 220).play === false && g.log().at(-1).reason === 'cooldown', 'cooldown still holds after the flush');
  ok(g.request('radio-new', 200 + 800).play === true && g.log().at(-1).reason === 'ok', 'after the cooldown the cue plays normally again');
  // a second unlock() (another gesture) must not replay anything or reset the gate
  const again = g.unlock(1000);
  ok(again.length === 0, 'a later unlock call flushes nothing');
}

// ---- 4b. Haptics: hit and breach, gated by the F12 Options switch ---------
{
  const hit = F14.hapticFor('hit', true);
  const breach = F14.hapticFor('breach', true);
  ok(Array.isArray(hit) && hit.length === 1 && hit[0] === 12, 'hit haptic is a 12 ms tick');
  ok(Array.isArray(breach) && breach.join(',') === '30,40,30', 'breach haptic is 30-40-30 ms');
  ok(F14.hapticFor('hit', false) === null && F14.hapticFor('breach', false) === null, 'haptics off returns no pattern');
  ok(F14.hapticFor('hit', undefined) === null, 'haptics undefined is off');
  ok(F14.hapticFor('nope', true) === null, 'unknown haptic kind returns no pattern');
  // the F12 haptic() switch really stops the vibration call
  let calls = [];
  const nav = { vibrate: (p) => { calls.push(p); return true; } };
  ok(haptic(hit, { haptics: false, nav }) === false && calls.length === 0, 'Options off: no navigator.vibrate call');
  ok(haptic(hit, { haptics: true, nav }) === true && calls.length === 1 && calls[0].join() === '12', 'Options on: vibrate(12) called');
  ok(haptic(breach, { haptics: false, nav }) === false && calls.length === 1, 'Options off: breach makes no call');
  ok(haptic(breach, { haptics: true, nav }) === true && calls.length === 2 && calls[1].join() === '30,40,30', 'Options on: breach vibrates 30-40-30');
}
ok(/function f14Haptic\(kind\) \{\n  const on = !!\(f12Options && f12Options\.haptics === true\);/.test(game), 'f14Haptic reads the F12 Options haptics switch');
ok(/const pat = hapticFor\(kind, on\);/.test(game) && /fired = !!haptic\(pat, \{ haptics: on \}\)/.test(game), 'f14Haptic passes the same switch to haptic()');
ok(/function hurtPlayer\(amount, sx, sy\) \{[\s\S]{0,900}f14Haptic\('hit'\)/.test(game), 'hit taken fires the hit haptic');
ok(/function weaponMeleeStrike\(req\) \{[\s\S]{0,3000}f14Haptic\('hit'\)/.test(game), 'melee land fires the hit haptic');
ok(/type === 'raid:breached'\) \{[\s\S]{0,300}f14Haptic\('breach'\)/.test(game), 'breach fires the breach haptic');
ok(touch.includes("window.__rswHaptic === 'function' && !window.__rswHaptic()"), 'touch HUD vibration path still obeys the same switch');
ok(/window\.__rswHaptic = \(\) => f12Options\.haptics === true;/.test(game), 'window.__rswHaptic reflects the Options switch');

// ---- 5. Hooks (sound log, audio state, haptics log) -----------------------
for (const hook of ['soundLog', 'hapticsLog', 'audioState', 'f14Fire', 'hapticEvent', 'f14Events']) {
  ok(game.includes('window.__rsw.' + hook + ' ='), 'hook exposed: __rsw.' + hook);
}
ok(/event: key, t: Math\.round\(\(performance\.now\(\) \/ 1000\) \* 100\) \/ 100, clip, bus: ev\.bus/.test(game), 'sound log entry: event, time, clip, bus');
ok(/gainDb: cueGainDb\(key, \{ phone: true \}\), priority: ev\.priority, ducked: cardOpen/.test(game), 'sound log entry: gain, priority, ducked');
ok(/locked: !\(gs && gs\.unlocked\), unlocked: f14Gate\.isUnlocked\(\)/.test(game), 'audioState reports locked/unlocked');
ok(/ambienceDb: eng \? eng\.ambienceDb : f14MixState\(\{ cardOpen, importantCue: cueDuck \}\)\.ambience/.test(game), 'audioState reports the live ambience dB');

// ---- 6. Phone speaker: what stands in for listening -----------------------
// A rendered peak estimate for the bus sum: the loudest cue (raid-horn,
// priority 5) on sfx with its phone lift, summed with the ambience bed at its
// most-ducked (-28 dB), through the master headroom, stays under the limiter
// ceiling (-3 dBFS). The limiter stays as the safety net for stacked cues.
{
  const masterLin = 10 ** (F14.mixState({}).master / 20);
  const hornLin = 10 ** (F14.cueGainDb('raid-horn') / 20) * masterLin;
  const ambLin = F14.ambienceBusGain({ cardOpen: true, importantCue: true }) * masterLin;
  const sumDb = 20 * Math.log10(hornLin + ambLin);
  ok(sumDb < -3, 'worst-case cue + bed under the limiter ceiling: ' + sumDb.toFixed(2) + ' dBFS');
  ok(20 * Math.log10(hornLin / ambLin) > 10, 'ambience bed sits > 10 dB under the loudest cue: ' + (20 * Math.log10(hornLin / ambLin)).toFixed(1) + ' dB');
  for (const k of ['mission-done', 'radio-new', 'trap-spring', 'chase', 'breach', 'toll-horn', 'ending']) {
    const cueLin = 10 ** (F14.cueGainDb(k) / 20) * masterLin;
    ok(cueLin + ambLin < Math.pow(10, -3 / 20), 'cue + bed stays under -3 dBFS: ' + k + ' ' + (20 * Math.log10(cueLin + ambLin)).toFixed(2));
  }
}

console.log('f14 PASS (' + checks + ' checks)');
