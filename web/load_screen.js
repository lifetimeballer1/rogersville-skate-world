// Load screen v5 (2026-12-19, Tension: "look exactly like this" = mock C):
// near-black noir, moon, courier, thin serif title, ONLY a thin radio
// frequency scale with faint static waveform and one glowing needle. Genuinely functional, not a fake timer:
// the needle moves only when real boot work completes — town.json fetch/parse
// bytes, gate model ensures counted per model, small data fetches, and the
// world build — placement/scatter, cars, rider rigs, sequentially behind
// the opaque screen, plus two rendered frames (desktop also gates on the
// Blender map + shader compile; phone defers the map to idle trickle with
// a masked swap — gating on it jetsammed the tab, 2026-12-19). Pure tracker is node-testable
// (tests/js/load_screen_test.mjs); DOM binding is guarded.

export const LOAD_STAGES = [
  { id: 'town', weight: 15, label: 'Waking up Rogersville…' },
  { id: 'items', weight: 30, label: 'Loading the houses on Turner Lindsey…' },
  { id: 'layout', weight: 20, label: 'Raising the church and the fences…' },
  { id: 'data', weight: 5, label: 'Tuning the radio…' },
  { id: 'world', weight: 30, label: 'Building the town…' },
];

export const LOAD_TIPS = [
  'Tip: The sedan needs a battery, fuel and a tire — search the houses nearby.',
  'Tip: Sleeping beside your bed skips the night safely.',
  'Tip: Gravel is loud. Asphalt is quiet.',
  'Tip: Nights one and two are quiet. Night three is not.',
  'Tip: A full pack means choices. Trunks and crates hold the rest.',
  'Tip: Blueprints hide in the places that would use them.',
];

// Weighted, monotonic progress. A stage fraction can only rise; overall
// progress is the weighted sum, so the needle never moves backwards and
// reaches 1 only when every stage is truly complete.
export function createLoadTracker(stages = LOAD_STAGES) {
  const totalWeight = stages.reduce((s, st) => s + st.weight, 0) || 1;
  const frac = new Map(stages.map(st => [st.id, 0]));
  let currentLabel = stages[0] ? stages[0].label : '';
  function progress() {
    let sum = 0;
    for (const st of stages) sum += st.weight * (frac.get(st.id) || 0);
    return Math.min(1, sum / totalWeight);
  }
  function set(id, f) {
    if (!frac.has(id)) return progress();
    const clamped = Math.max(0, Math.min(1, Number(f) || 0));
    if (clamped > frac.get(id)) frac.set(id, clamped);
    const st = stages.find(s => s.id === id);
    if (st && frac.get(id) < 1) currentLabel = st.label;
    else {
      const next = stages.find(s => frac.get(s.id) < 1);
      if (next) currentLabel = next.label;
    }
    return progress();
  }
  return {
    // Real counted work: done of total units (models ensured, bytes read…).
    tick(id, done, total) {
      if (!total || total <= 0) return progress();
      return set(id, done / total);
    },
    set,
    complete(id) { return set(id, 1); },
    progress,
    label: () => currentLabel,
    stageFraction: id => frac.get(id) || 0,
    // Ready means every gate stage finished — never a timer.
    isReady: () => stages.every(st => frac.get(st.id) >= 1),
  };
}

const MIN_DISPLAY_MS = 900; // anti-flash only; readiness itself is real

export function initLoadScreen(doc = (typeof document !== 'undefined' ? document : null)) {
  const tracker = createLoadTracker();
  const root = doc && doc.getElementById('load-screen');
  if (!root) return { ...tracker, ready() {}, fail() {}, dismiss() {}, state: 'absent' };
  const needle = root.querySelector('.ls-needle');
  const fill = root.querySelector('.ls-dial-fill');
  const label = root.querySelector('.ls-label');
  const tip = root.querySelector('.ls-tip');
  const tap = root.querySelector('.ls-tap');
  const pct = root.querySelector('.ls-pct');
  try {
    if (window.localStorage && window.localStorage.getItem('rsw.noir.v1') === '1') {
      root.classList.add('noir');
    }
  } catch (e) { /* private mode: filmic load screen */ }
  const shownAt = performance.now();
  let state = 'loading'; // loading | ready | dismissed | failed
  let readyPending = false;
  let pendingDismiss = false;
  try { root.tabIndex = 0; root.setAttribute('role', 'button'); } catch (e) { /* older DOM */ }
  const onKey = (e) => {
    if (state !== 'ready' && state !== 'failed') return;
    if (e.key !== 'Enter' && e.key !== ' ' && e.key !== 'Spacebar') return;
    e.preventDefault();
    e.stopPropagation();
    api.dismiss();
  };
  if (typeof window !== 'undefined') window.addEventListener('keydown', onKey, true);
  let tipIdx = Math.floor(Math.random() * LOAD_TIPS.length);
  let lastProgress = 0;
  let lastMoveAt = shownAt;
  const paintTip = () => { if (tip) tip.textContent = LOAD_TIPS[tipIdx % LOAD_TIPS.length]; };
  paintTip();
  const tipTimer = setInterval(() => { tipIdx += 1; paintTip(); }, 3500);
  // Slow phones can sit on one real stage for several seconds. Keep the
  // needle honest, but say so on the existing label so the wait is readable.
  const stallTimer = setInterval(() => {
    if (state !== 'loading' || !label) return;
    if (performance.now() - lastMoveAt < 4000) return;
    const base = tracker.label();
    if (!label.textContent.includes('Still loading')) {
      label.textContent = base + ' Still loading…';
    }
  }, 1000);
  function paint() {
    const p = tracker.progress();
    if (p > lastProgress) { lastProgress = p; lastMoveAt = performance.now(); }
    if (needle) needle.style.left = (p * 100).toFixed(2) + '%';
    if (fill) fill.style.width = (p * 100).toFixed(2) + '%';
    if (pct) pct.textContent = Math.floor(p * 100) + '%';
    if (label && state === 'loading') label.textContent = tracker.label();
    root.dataset.progress = p.toFixed(3);
  }
  paint();
  const api = {
    ...tracker,
    get state() { return state; },
    tick(id, done, total) { const p = tracker.tick(id, done, total); paint(); return p; },
    set(id, f) { const p = tracker.set(id, f); paint(); return p; },
    complete(id) { const p = tracker.complete(id); paint(); return p; },
    // Called by game.js only after the gate promises resolved AND the world
    // is built. Refuses (returns false) if any stage is incomplete.
    ready() {
      if (state !== 'loading' || !tracker.isReady()) return false;
      readyPending = true;
      const wait = Math.max(0, MIN_DISPLAY_MS - (performance.now() - shownAt));
      setTimeout(() => {
        readyPending = false;
        if (state !== 'loading') return;
        state = 'ready';
        clearInterval(stallTimer);
        root.classList.add('ready');
        if (label) label.textContent = 'The radio found a signal.';
        if (tap) tap.textContent = 'Tap to start';
        try { root.focus({ preventScroll: true }); } catch (e) { /* focus is optional */ }
        paint();
        if (pendingDismiss) { pendingDismiss = false; api.dismiss(); }
      }, wait);
      return true;
    },
    fail(message) {
      if (state === 'dismissed') return;
      state = 'failed';
      readyPending = false;
      pendingDismiss = false;
      clearInterval(tipTimer);
      clearInterval(stallTimer);
      root.classList.add('failed');
      if (label) label.textContent = message || 'Could not load the town.';
      if (tap) tap.textContent = 'Tap to retry';
      try { root.focus({ preventScroll: true }); } catch (e) { /* focus is optional */ }
    },
    dismiss() {
      if (state === 'loading' && readyPending) { pendingDismiss = true; return true; }
      if (state !== 'ready' && state !== 'failed') return false;
      if (state === 'failed') { window.location.reload(); return true; }
      state = 'dismissed';
      clearInterval(tipTimer);
      clearInterval(stallTimer);
      if (typeof window !== 'undefined') window.removeEventListener('keydown', onKey, true);
      try { root.blur(); } catch (e) { /* focus is optional */ }
      root.classList.add('gone');
      // The tap is the audio-unlock gesture.
      try {
        const ctx = window.__rsw && window.__rsw.audioCtx;
        if (ctx && ctx.state === 'suspended') ctx.resume();
      } catch (e) { /* audio starts on first button anyway */ }
      try { window.dispatchEvent(new Event('rsw:load-dismissed')); } catch (e) {}
      setTimeout(() => root.remove(), 700);
      return true;
    },
  };
  // Dismiss on click (not pointerdown): pointerdown + .gone
  // pointer-events:none let the following click land on menu buttons
  // beneath (entered Skate, 2026-12-19). Swallow the whole gesture.
  root.addEventListener('pointerdown', e => { e.preventDefault(); e.stopPropagation(); });
  root.addEventListener('click', e => { e.preventDefault(); e.stopPropagation(); api.dismiss(); });
  root.addEventListener('keydown', (e) => {
    if (e.key !== 'Enter' && e.key !== ' ' && e.key !== 'Spacebar') return;
    e.preventDefault();
    e.stopPropagation();
    api.dismiss();
  });
  if (typeof window !== 'undefined') window.__rswLoad = api;
  return api;
}
