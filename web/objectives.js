// Objective chain tracker: one active step at a time.
//
// Pure logic: no DOM, no three.js, no storage. The caller passes the player
// position and gets progress callbacks; this module never reads the game.
//
// A step completes when the player is inside its radius. The chain does not
// require the player to revisit earlier steps: each update tests only the
// current one, so a later position can satisfy a step directly.

export function createObjectives(options = {}) {
  const { steps = [], onUpdate, onComplete } = options || {};
  let list = normalize(steps);
  let index = 0;
  let lastBucket = null; // last reported 5 m distance bucket
  let done = false;

  function normalize(input) {
    const out = [];
    const src = Array.isArray(input) ? input : [];
    for (const s of src) {
      if (!s) continue;
      const x = Number(s.x);
      const y = Number(s.y);
      const radius = Number(s.radius);
      if (!Number.isFinite(x) || !Number.isFinite(y)) continue;
      if (!Number.isFinite(radius) || radius <= 0) continue;
      out.push({
        id: s.id == null ? 'step-' + (out.length + 1) : String(s.id),
        text: s.text == null ? '' : String(s.text),
        hint: s.hint == null ? '' : String(s.hint),
        x,
        y,
        radius,
      });
    }
    return out;
  }

  function emit(distance) {
    if (typeof onUpdate !== 'function') return;
    onUpdate({
      step: list[index] || null,
      index,
      total: list.length,
      distance: Number.isFinite(distance) ? distance : 0,
    });
  }

  function distanceTo(step, player) {
    return Math.hypot(player.x - step.x, player.y - step.y);
  }

  // Advance the chain for one frame. Returns the current step, or null when
  // every step is complete. `dt` is accepted for a consistent game-loop
  // signature; completion is position based, not time based.
  function update(dt, player) {
    if (index >= list.length) return null;
    if (!player || !Number.isFinite(player.x) || !Number.isFinite(player.y)) {
      return list[index] || null;
    }

    const step = list[index];
    const distance = distanceTo(step, player);

    if (distance <= step.radius) {
      index += 1;
      lastBucket = null;

      if (index >= list.length) {
        if (!done) {
          done = true;
          if (typeof onComplete === 'function') onComplete();
        }
        emit(0); // the chain changed: current step is now null
        return null;
      }

      const next = list[index];
      const nextDistance = distanceTo(next, player);
      lastBucket = Math.floor(nextDistance / 5);
      emit(nextDistance);
      return next;
    }

    // Report only when the rounded distance moves by 5 m or more.
    const bucket = Math.floor(distance / 5);
    if (lastBucket === null || bucket !== lastBucket) {
      lastBucket = bucket;
      emit(distance);
    }
    return step;
  }

  function current() {
    return list[index] || null;
  }

  function stepIndex() {
    return index;
  }

  function progress() {
    if (list.length === 0) return 1; // nothing to do is complete
    return Math.min(1, index / list.length);
  }

  function reset() {
    index = 0;
    lastBucket = null;
    done = false;
  }

  function setSteps(next) {
    list = normalize(next);
    index = 0;
    lastBucket = null;
    done = false;
  }

  return { update, current, stepIndex, progress, reset, setSteps };
}
