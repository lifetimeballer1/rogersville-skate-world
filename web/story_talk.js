// Story NPC talk helpers: facing, talk-orb labels, and dialogue input hold.
// Pure logic: no DOM, no three.js.

export const STORY_FACE_RANGE = 8.5;
export const STORY_FACE_RATE = 7.4;
export const DIALOGUE_INPUT_LOCK_MS = 220;

const TALK_KINDS = new Set([
  'story-meet-nathan',
  'story-meet-della',
  'story-talk-council',
  'story-question',
  'story-beat',
  'story-midlate',
]);

export function yawToward(fromX, fromY, toX, toY) {
  return Math.atan2(Number(toX) - Number(fromX), Number(toY) - Number(fromY));
}

export function shortestAngle(from, to) {
  let d = (Number(to) || 0) - (Number(from) || 0);
  while (d > Math.PI) d -= Math.PI * 2;
  while (d < -Math.PI) d += Math.PI * 2;
  return d;
}

export function easeYaw(current, target, dt, rate = STORY_FACE_RATE) {
  const cur = Number(current) || 0;
  const want = Number(target) || 0;
  const step = Math.max(0, Number(dt) || 0);
  const k = Math.max(0, Number(rate) || 0);
  if (step <= 0 || k <= 0) return cur;
  const delta = shortestAngle(cur, want);
  const maxStep = k * step;
  if (Math.abs(delta) <= maxStep) return want;
  return cur + Math.sign(delta) * maxStep;
}

export function shouldFacePlayer(dist, talking) {
  if (talking) return true;
  const d = Number(dist);
  return Number.isFinite(d) && d <= STORY_FACE_RANGE;
}

export function talkOrbLabel(kind) {
  return TALK_KINDS.has(String(kind || '')) ? 'Talk' : 'Use';
}

export function dialogueBlocksPlay(open) {
  return !!open;
}

export function dialogueInputLocked(now, unlockAt) {
  const t = Number(now);
  const until = Number(unlockAt);
  return Number.isFinite(t) && Number.isFinite(until) && t < until;
}
