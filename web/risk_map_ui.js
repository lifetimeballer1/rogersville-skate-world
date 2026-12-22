// Phone-first risk map overlay. Self-contained DOM + injected `.rm-*` CSS.
// It never edits index.html or web/survival_hud.js, does not block controls
// while hidden, and calls the injected toast or emits error:hud on failure.
// API: createRiskMapUi({ map, mount?, onEvent?, onClose?, toast?, vehicle?,
//                         spatial? })  spatial() -> { roads, player, base }
// The canvas map (web/risk_map_spatial.js) sits above the place list; the
// list stays as the fallback if canvas/street data is unavailable.
//      -> { el, show(), hide(), toggle(), update(ctx), isOpen(), render() }

import { POI_RISK_LABELS } from './risk_map.js';
import { buildSpatialModel, clampView, drawSpatialMap, pickMarker } from './risk_map_spatial.js';

export const RISK_MAP_UI_CSS = `
.rm-overlay[hidden]{display:none!important}
.rm-overlay{position:fixed;inset:0;z-index:65;display:flex;align-items:flex-end;justify-content:center;
  background:rgba(12,16,18,.58);font-family:system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;
  color:#e9e4d8;-webkit-tap-highlight-color:transparent}
.rm-panel{width:min(100vw,430px);max-height:88vh;max-height:88dvh;display:flex;flex-direction:column;
  background:#1c2423;border:1px solid #3b4743;border-bottom:0;border-radius:16px 16px 0 0;
  box-shadow:0 -8px 24px rgba(0,0,0,.35);overflow:hidden;box-sizing:border-box}
.rm-panel *{box-sizing:border-box}
.rm-head{display:flex;align-items:center;gap:8px;padding:10px 12px;border-bottom:1px solid #34413d;
  padding-top:calc(10px + env(safe-area-inset-top))}
.rm-title{font-size:17px;font-weight:700;letter-spacing:.02em;flex:1;margin:0;color:#f2e7cf}
.rm-stage{font-size:12px;color:#c7b68c;background:#2a3531;border:1px solid #47544d;border-radius:999px;
  padding:4px 9px;white-space:nowrap;max-width:52vw;overflow:hidden;text-overflow:ellipsis}
.rm-close{min-width:48px;min-height:48px;border:1px solid #4d5b55;border-radius:12px;background:#293430;
  color:#f2e7cf;font-size:20px;line-height:1;cursor:pointer}
.rm-body{overflow-y:auto;-webkit-overflow-scrolling:touch;padding:10px 12px calc(14px + env(safe-area-inset-bottom))}
.rm-mapwrap{margin-bottom:10px}
.rm-map{display:block;width:100%;height:min(56vw,300px);border:1px solid #3a4843;border-radius:12px;
  background:#141c1a;touch-action:none;cursor:grab}
.rm-map.rm-dragging{cursor:grabbing}
.rm-map[hidden]{display:none!important}
.rm-legend{display:flex;flex-wrap:wrap;gap:4px 12px;margin-top:6px;font-size:11.5px;color:#b9b39f}
.rm-legend b{font-weight:700}
.rm-mapnote{font-size:12px;color:#b8b19d;margin-bottom:10px}
.rm-listhead{font-size:12px;font-weight:700;letter-spacing:.04em;color:#c7b68c;margin:0 0 6px;text-transform:uppercase}
.rm-route{font-size:13px;line-height:1.4;color:#d8d0bd;background:#232d2a;border:1px solid #35423e;
  border-radius:10px;padding:8px 10px;margin-bottom:10px}
.rm-route strong{color:#f2e7cf}
.rm-route-warn{color:#e6a37a;margin-top:4px;font-size:12px}
.rm-list{display:flex;flex-direction:column;gap:6px;margin:0 0 10px;padding:0;list-style:none}
.rm-poi{width:100%;min-height:50px;display:flex;align-items:center;gap:8px;padding:8px 10px;text-align:left;
  background:#26322f;color:#ece4d2;border:1px solid #3a4843;border-radius:11px;font-size:14px;cursor:pointer}
.rm-poi.rm-selected{border-color:#e0904a;background:#2f3b36}
.rm-poi.rm-undiscovered{color:#a9b1a7;border-style:dashed}
.rm-poi-main{flex:1;min-width:0}
.rm-poi-name{display:block;font-weight:650;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.rm-poi-sub{display:block;font-size:11.5px;color:#b9b39f;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.rm-pill{font-size:11px;border-radius:999px;padding:3px 7px;border:1px solid #4a5852;color:#d8cfb8;
  background:#202a27;white-space:nowrap}
.rm-pill.rm-risk4,.rm-pill.rm-risk5{color:#f0b08d;border-color:#8a5a3e}
.rm-pill.rm-inroute{color:#ffd79a;border-color:#b67c3f}
.rm-detail{border-top:1px solid #34413d;padding-top:10px}
.rm-detail h3{font-size:16px;margin:0 0 4px;color:#f2e7cf}
.rm-meta{font-size:12.5px;color:#c7c0ac;line-height:1.5;margin-bottom:8px;white-space:pre-line}
.rm-hazards{margin:0 0 8px;padding-left:17px;font-size:12.5px;color:#e3b392}
.rm-actions{display:flex;flex-wrap:wrap;gap:8px;margin-top:8px}
.rm-btn{min-height:48px;padding:10px 14px;border-radius:11px;border:1px solid #4d5b55;background:#2b3733;
  color:#f2e7cf;font-size:14px;font-weight:600;cursor:pointer;flex:1 1 auto}
.rm-btn.rm-primary{background:#b85c2b;border-color:#d67a4b;color:#fff6e8}
.rm-btn:disabled{opacity:.55;cursor:not-allowed}
.rm-beacon{margin-top:12px;border-top:1px solid #34413d;padding-top:10px;font-size:12.5px;color:#cfc7b4}
.rm-beacon h4{margin:0 0 6px;font-size:13px;color:#f2e7cf;letter-spacing:.02em}
.rm-req{display:flex;gap:7px;align-items:flex-start;margin:3px 0;line-height:1.35}
.rm-req-ok{color:#9dcba5}
.rm-req-no{color:#c8c0aa}
.rm-empty{font-size:13px;color:#b8b19d;padding:8px 0}
.rm-close:focus-visible,.rm-poi:focus-visible,.rm-btn:focus-visible,.rm-map:focus-visible{outline:2px solid #ffcf87;outline-offset:2px}
@media (max-width:480px){.rm-panel{width:100vw;border-radius:14px 14px 0 0}}
@media (prefers-reduced-motion:reduce){.rm-overlay,.rm-poi,.rm-btn{transition:none}}
`;

function el(doc, tag, attrs = {}, text) {
  const node = doc.createElement(tag);
  for (const [k, v] of Object.entries(attrs || {})) {
    if (v === null || v === undefined || v === false) continue;
    if (k === 'class') node.className = v;
    else if (k === 'text') node.textContent = v;
    else if (k.startsWith('data-') || k === 'role' || k === 'aria-label' || k === 'aria-hidden' || k === 'type') {
      node.setAttribute(k, String(v));
    } else node.setAttribute(k, String(v));
  }
  if (text !== undefined) node.textContent = text;
  return node;
}

function riskLabel(risk) {
  return POI_RISK_LABELS[risk] || 'Unknown';
}

function lockHint(lock, hasKey, keyName) {
  if (!lock || lock.type === 'none') return 'Open access';
  if (lock.type === 'key') {
    const name = typeof keyName === 'function' ? keyName(lock.keyId) : '';
    return 'Locked - needs ' + (name ? name + ' key' : 'a key') + (hasKey ? ' (held)' : '');
  }
  if (lock.type === 'vehicle') return 'Locked - needs ' + (lock.vehicle || 'a vehicle');
  return 'Locked';
}

export function createRiskMapUi(opts = {}) {
  const map = opts.map || null;
  const doc = typeof document !== 'undefined' ? document : null;
  const onEvent = typeof opts.onEvent === 'function' ? opts.onEvent : null;
  const onClose = typeof opts.onClose === 'function' ? opts.onClose : null;
  const toast = typeof opts.toast === 'function' ? opts.toast : null;

  let ctx = { day: 1, player: null, base: null, roads: null, vehicle: opts.vehicle || 'skate', wallet: {}, ...(opts.ctx || {}) };
  const spatialFn = typeof opts.spatial === 'function' ? opts.spatial : null;
  let mapHits = [];
  let selectedId = null;
  let open = false;
  let destroyed = false;
  let lastRenderSig = null;
  let lastRoadsRef = null;
  let lastFocus = null;
  let lastState = null;
  let lastBounds = null;
  let cachedModelState = null;
  let cachedModel = null;
  const view = { zoom: 1, panX: 0, panY: 0 };
  const pointers = new Map();
  let drag = null;
  let pinch = null;
  let suppressClick = false;
  const NO_ROADS = Object.freeze([]);

  function reportError(message, reason = 'risk-map-ui') {
    const msg = String(message || 'Risk map action failed.').slice(0, 80);
    if (toast) {
      try { toast(msg, 3); return; } catch (e) { /* fall through to event */ }
    }
    if (onEvent) {
      try { onEvent('error:hud', { type: 'error:hud', reason, message: msg, source: 'risk-map-ui' }); }
      catch (e) { /* never throw into the frame loop */ }
    }
  }

  if (!doc) {
    return {
      el: null,
      show() { open = true; }, hide() { open = false; }, toggle() { open = !open; },
      update(next) { if (next && typeof next === 'object') ctx = { ...ctx, ...next }; },
      isOpen() { return open; }, render() {},
    };
  }

  // One style tag for every instance; keeps the overlay self-contained.
  if (!doc.getElementById('rm-style')) {
    const head = doc.head || doc.documentElement;
    const style = doc.createElement('style');
    style.id = 'rm-style';
    style.textContent = RISK_MAP_UI_CSS;
    head.appendChild(style);
  }

  const root = el(doc, 'div', {
    id: 'rm-overlay', class: 'rm-overlay', role: 'dialog', 'aria-label': 'Risk map',
    'aria-modal': 'true', 'aria-hidden': 'true',
  });
  root.hidden = true;
  const panel = el(doc, 'div', { class: 'rm-panel' });
  const head = el(doc, 'div', { class: 'rm-head' });
  const title = el(doc, 'h2', { class: 'rm-title' }, 'Risk Map');
  const stage = el(doc, 'span', { class: 'rm-stage', 'data-rm-stage': '1' }, 'Beacon 0/3');
  const closeBtn = el(doc, 'button', { class: 'rm-close', type: 'button', 'aria-label': 'Close risk map' }, '\u00d7');
  head.append(title, stage, closeBtn);
  const body = el(doc, 'div', { class: 'rm-body' });
  const mapWrap = el(doc, 'div', { class: 'rm-mapwrap' });
  const mapCanvas = el(doc, 'canvas', {
    class: 'rm-map', 'data-rm-map': '1', tabindex: '0', role: 'img',
    'aria-label': 'Town map. Tap a discovered place, or use arrow keys to step through places. The list below has every place.',
  });
  const legend = el(doc, 'div', { class: 'rm-legend', 'aria-hidden': 'true' });
  legend.innerHTML = '<span><b style="color:#ffbe46">\u25b2</b> You</span>'
    + '<span><b style="color:#7ad7ff">\u2302</b> Base</span>'
    + '<span><b style="color:#e8b45a">\u25cf</b> Discovered place (colour = risk)</span>'
    + '<span><b style="color:#ffb45e">\u25c6</b> Route stop</span>'
    + '<span>Drag to pan \u00b7 pinch or wheel to zoom</span>';
  const mapNote = el(doc, 'div', { class: 'rm-mapnote' });
  mapNote.hidden = true;
  mapWrap.append(mapCanvas, legend, mapNote);
  const routeBox = el(doc, 'div', { class: 'rm-route', 'aria-live': 'polite' });
  const listHead = el(doc, 'h3', { class: 'rm-listhead' }, 'Places');
  const list = el(doc, 'ul', { class: 'rm-list', 'aria-label': 'Places' });
  const detail = el(doc, 'div', { class: 'rm-detail' });
  const beaconBox = el(doc, 'div', { class: 'rm-beacon', 'aria-live': 'polite' });
  body.append(mapWrap, routeBox, listHead, list, detail, beaconBox);
  panel.append(head, body);
  root.append(panel);

  const mount = opts.mount && typeof opts.mount.appendChild === 'function'
    ? opts.mount : (doc.body || doc.documentElement);
  mount.appendChild(root);

  function safeMap(fn, fallback) {
    if (!map) return fallback;
    try { return fn(map); } catch (e) { return fallback; }
  }

  function keyPoiName(keyId) {
    const poiId = String(keyId || '').replace(/^key_/, '');
    const p = poiId ? safeMap((m) => m.get(poiId), null) : null;
    return p && p.name ? p.name : '';
  }

  function getRoute() {
    const r = safeMap((m) => m.getRoute(), { targets: [], vehicle: ctx.vehicle || 'skate' });
    return r && typeof r === 'object' ? { targets: Array.isArray(r.targets) ? r.targets : [], vehicle: r.vehicle || ctx.vehicle || 'skate' } : { targets: [], vehicle: ctx.vehicle || 'skate' };
  }

  function beaconText(b) {
    if (!b) return 'Beacon 0/3';
    if (b.powered) return 'Beacon lit - ' + (b.ending || 'signal');
    return 'Beacon ' + Math.max(0, Math.min(3, Number(b.stage) || 0)) + '/3';
  }

  function renderRoute(route, player) {
    routeBox.textContent = '';
    if (!map) {
      routeBox.appendChild(el(doc, 'span', {}, 'No map data.'));
      return;
    }
    const targets = route.targets;
    if (!targets.length) {
      routeBox.appendChild(el(doc, 'span', {}, 'No route set. Tap a place, then Add to route.'));
      return;
    }
    const p0 = player || ctx.player;
    const from = p0 && Number.isFinite(Number(p0.x)) && Number.isFinite(Number(p0.y))
      ? { x: Number(p0.x), y: Number(p0.y) } : { x: 0, y: 0 };
    const plan = safeMap((m) => m.planRoute({ from, targets, vehicle: route.vehicle }), null);
    const names = targets.map((id) => {
      const p = safeMap((m) => m.get(id), null);
      if (!p) return id;
      return p.discovered ? p.name : 'Unknown signal';
    });
    const strong = el(doc, 'strong', {}, targets.length + (targets.length === 1 ? ' stop: ' : ' stops: '));
    routeBox.appendChild(strong);
    routeBox.appendChild(doc.createTextNode(names.join(' \u2192 ')));
    if (plan && plan.ok) {
      const km = (plan.totalM / 1000).toFixed(plan.totalM >= 1000 ? 1 : 2);
      const mins = Math.max(1, Math.round(plan.estSeconds / 60));
      routeBox.appendChild(el(doc, 'div', {},
        km + ' km straight-line, about ' + mins + ' min by ' + (route.vehicle || 'skate')
        + ' (estimate, not a road route).'));
      if (Array.isArray(plan.warnings) && plan.warnings.length) {
        routeBox.appendChild(el(doc, 'div', { class: 'rm-route-warn' }, plan.warnings.slice(0, 2).join(' ')));
      }
    }
  }

  function renderDetail(selected, player) {
    detail.textContent = '';
    if (!selected) {
      detail.appendChild(el(doc, 'div', { class: 'rm-empty' }, 'Select a place for its risk, hazards and route.'));
      return;
    }
    const known = !!selected.discovered;
    const label = known ? selected.name : 'Unknown signal';
    detail.appendChild(el(doc, 'h3', {}, label));
    const p0 = player || ctx.player;
    const dist = p0 && Number.isFinite(Number(p0.x)) && Number.isFinite(Number(p0.y))
      ? ' - ' + Math.round(Math.hypot(Number(p0.x) - selected.x, Number(p0.y) - selected.y)) + ' m away'
      : '';
    if (!known) {
      detail.appendChild(el(doc, 'div', { class: 'rm-meta' },
        'Undiscovered' + dist + '\nRide closer to identify this signal.'));
    } else {
      detail.appendChild(el(doc, 'div', { class: 'rm-meta' },
        'Risk ' + selected.risk + '/5 (' + riskLabel(selected.risk) + ') - Discovered' + dist
        + '\n' + lockHint(selected.lock, !!selected.hasKey, keyPoiName)
        + ' - Faction: ' + (selected.faction || 'drifters')));
      if (Array.isArray(selected.hazards) && selected.hazards.length) {
        const ul = el(doc, 'ul', { class: 'rm-hazards', 'aria-label': 'Hazards' });
        for (const h of selected.hazards) {
          ul.appendChild(el(doc, 'li', {}, h.type + ' - ' + h.radius + ' m, severity ' + h.severity));
        }
        detail.appendChild(ul);
      }
    }
    const actions = el(doc, 'div', { class: 'rm-actions' });
    const route = getRoute();
    const inRoute = route.targets.includes(selected.id);
    const routeBtn = el(doc, 'button', {
      class: 'rm-btn' + (inRoute ? '' : ' rm-primary'), type: 'button',
      'data-rm-action': inRoute ? 'route-remove' : 'route-add',
    }, inRoute ? 'Remove from route' : 'Add to route');
    routeBtn.addEventListener('click', () => {
      if (!map) return;
      const cur = getRoute();
      const nextTargets = inRoute
        ? cur.targets.filter((id) => id !== selected.id)
        : [...cur.targets.filter((id) => id !== selected.id), selected.id];
      const res = safeMap((m) => m.setRoute({ targets: nextTargets, vehicle: ctx.vehicle || cur.vehicle || 'skate' }), null);
      if (!res || !res.ok) reportError((res && res.message) || 'Could not set the route.');
      else if (toast) { try { toast(inRoute ? label + ' removed from route' : label + ' added to route', 1.8); } catch (e) {} }
      render();
    });
    actions.appendChild(routeBtn);
    if (known && selected.lock && selected.lock.type === 'key' && selected.hasKey) {
      const keyBtn = el(doc, 'button', {
        class: 'rm-btn', type: 'button', 'data-rm-action': 'use-key',
      }, 'Use key');
      keyBtn.addEventListener('click', () => {
        const res = safeMap((m) => m.useKey(selected.lock.keyId), null);
        if (!res || !res.ok) reportError((res && res.message) || 'That key did not work.');
        else if (toast) { try { toast('Key used: ' + selected.name, 1.8); } catch (e) {} }
        render();
      });
      actions.appendChild(keyBtn);
    }
    detail.appendChild(actions);
  }

  function renderBeacon(b) {
    beaconBox.textContent = '';
    if (!map) { stage.textContent = beaconText(null); return; }
    if (b === undefined) b = safeMap((m) => m.beaconState(ctx), null);
    if (!b) { stage.textContent = beaconText(null); return; }
    stage.textContent = beaconText(b);
    beaconBox.appendChild(el(doc, 'h4', {}, 'Beacon'));
    const reqs = Array.isArray(b.requirements) ? b.requirements : [];
    for (const req of reqs) {
      const row = el(doc, 'div', { class: 'rm-req ' + (req.ok ? 'rm-req-ok' : 'rm-req-no') });
      row.appendChild(el(doc, 'span', {}, req.ok ? '\u2713' : '\u2022'));
      const txt = el(doc, 'span', {}, req.label + (req.detail ? ' - ' + req.detail : ''));
      row.appendChild(txt);
      beaconBox.appendChild(row);
    }
    if (b.powered) beaconBox.appendChild(el(doc, 'div', { class: 'rm-req rm-req-ok' }, 'Beacon lit. Ending: ' + (b.ending || 'signal') + '.'));
  }

  // Canvas spatial map. Any failure (no 2d context, no street data, no
  // positions yet) hides the canvas and leaves the place list as fallback.
  function renderSpatial(all, route, liveIn, stateKey = null) {
    mapHits = [];
    let live = liveIn;
    if (!live) {
      live = {};
      if (spatialFn) { try { live = spatialFn() || {}; } catch (e) { live = {}; } }
    }
    const roads = live.roads || ctx.roads || NO_ROADS;
    const player = live.player || ctx.player || null;
    const base = live.base !== undefined ? live.base : ctx.base;
    let model;
    if (stateKey && stateKey === cachedModelState && cachedModel) {
      model = cachedModel;
    } else {
      model = buildSpatialModel({
        roads, pois: all, player, base,
        routeTargets: route.targets, selectedId,
      });
      if (stateKey) { cachedModelState = stateKey; cachedModel = model; }
    }
    lastBounds = model.bounds || null;
    const g = mapCanvas.getContext ? mapCanvas.getContext('2d') : null;
    if (!g || !model.bounds) {
      mapCanvas.hidden = true;
      legend.hidden = true;
      mapNote.hidden = false;
      mapNote.textContent = 'Map view unavailable here \u2014 use the place list below.';
      return;
    }
    mapCanvas.hidden = false;
    legend.hidden = false;
    mapNote.hidden = !model.streets.length;
    if (!model.streets.length) {
      mapNote.textContent = 'Street data not loaded yet \u2014 places, you and your base still show; the list below is complete.';
    }
    const cssW = mapCanvas.clientWidth || 360;
    const cssH = mapCanvas.clientHeight || 260;
    const dpr = Math.min(2, (typeof window !== 'undefined' && window.devicePixelRatio) || 1);
    const pxW = Math.round(cssW * dpr), pxH = Math.round(cssH * dpr);
    if (mapCanvas.width !== pxW || mapCanvas.height !== pxH) {
      mapCanvas.width = pxW;
      mapCanvas.height = pxH;
    }
    const clamped = clampView(model.bounds, cssW, cssH, view);
    view.zoom = clamped.zoom; view.panX = clamped.panX; view.panY = clamped.panY;
    g.setTransform(dpr, 0, 0, dpr, 0, 0);
    mapHits = drawSpatialMap(g, model, cssW, cssH, view);
    const found = model.markers.length;
    mapCanvas.setAttribute('aria-label',
      'Town map, north up. ' + found + (found === 1 ? ' discovered place' : ' discovered places')
      + (model.base ? ', your base' : '')
      + (model.routePts.length ? ', route with ' + model.routePts.length + (model.routePts.length === 1 ? ' stop' : ' stops') : '')
      + '. Tap a place, use arrow keys, or use the list below.');
  }

  mapCanvas.addEventListener('click', (ev) => {
    if (suppressClick) { suppressClick = false; return; }
    const rect = mapCanvas.getBoundingClientRect();
    const hit = pickMarker(mapHits, ev.clientX - rect.left, ev.clientY - rect.top);
    if (hit) { selectedId = hit.id; render(); }
  });
  mapCanvas.addEventListener('keydown', (ev) => {
    if (!['ArrowRight', 'ArrowDown', 'ArrowLeft', 'ArrowUp'].includes(ev.key)) return;
    const ids = mapHits.map((h) => h.id);
    if (!ids.length) return;
    ev.preventDefault();
    const step = (ev.key === 'ArrowRight' || ev.key === 'ArrowDown') ? 1 : -1;
    const at = ids.indexOf(selectedId);
    selectedId = ids[(at + step + ids.length) % ids.length];
    render();
  });

  function localPoint(ev) {
    const rect = mapCanvas.getBoundingClientRect();
    return { x: ev.clientX - rect.left, y: ev.clientY - rect.top };
  }
  function endPointer(ev) {
    if (!pointers.has(ev.pointerId)) return;
    pointers.delete(ev.pointerId);
    try {
      if (mapCanvas.releasePointerCapture) mapCanvas.releasePointerCapture(ev.pointerId);
    } catch (e) { /* capture is optional */ }
    if (pointers.size === 1) {
      const [id, p] = [...pointers.entries()][0];
      drag = { id, x: p.x, y: p.y, panX: view.panX, panY: view.panY, moved: true };
      pinch = null;
    } else if (pointers.size === 0) {
      drag = null;
      pinch = null;
      mapCanvas.classList.remove('rm-dragging');
    }
  }
  mapCanvas.addEventListener('wheel', (ev) => {
    if (!open) return;
    ev.preventDefault();
    const p = localPoint(ev);
    const delta = Math.max(-1, Math.min(1, (Number(ev.deltaY) || 0) / 400));
    zoomAt(p.x, p.y, view.zoom * Math.exp(-delta * 0.6));
  }, { passive: false });
  mapCanvas.addEventListener('pointerdown', (ev) => {
    if (!open) return;
    if (ev.pointerType === 'mouse' && ev.button !== undefined && ev.button !== 0) return;
    suppressClick = false;
    const p = localPoint(ev);
    pointers.set(ev.pointerId, p);
    try {
      if (mapCanvas.setPointerCapture) mapCanvas.setPointerCapture(ev.pointerId);
    } catch (e) { /* capture is optional */ }
    if (pointers.size === 1) {
      drag = { id: ev.pointerId, x: p.x, y: p.y, panX: view.panX, panY: view.panY, moved: false };
      pinch = null;
    } else if (pointers.size === 2) {
      const pts = [...pointers.values()];
      pinch = {
        dist: Math.hypot(pts[0].x - pts[1].x, pts[0].y - pts[1].y) || 1,
        zoom: view.zoom, panX: view.panX, panY: view.panY,
        midX: (pts[0].x + pts[1].x) / 2, midY: (pts[0].y + pts[1].y) / 2,
      };
      drag = null;
    }
  });
  mapCanvas.addEventListener('pointermove', (ev) => {
    if (!open || !pointers.has(ev.pointerId)) return;
    const p = localPoint(ev);
    pointers.set(ev.pointerId, p);
    if (pointers.size === 2 && pinch) {
      const pts = [...pointers.values()];
      const dist = Math.hypot(pts[0].x - pts[1].x, pts[0].y - pts[1].y) || 1;
      const midX = (pts[0].x + pts[1].x) / 2, midY = (pts[0].y + pts[1].y) / 2;
      const z1 = Math.max(1, Math.min(8, pinch.zoom * (dist / pinch.dist)));
      const [w, h] = canvasSize();
      const cx = w / 2, cy = h / 2;
      const bx = cx + (pinch.midX - cx - pinch.panX) / pinch.zoom;
      const by = cy + (pinch.midY - cy - pinch.panY) / pinch.zoom;
      suppressClick = true;
      applyView({
        zoom: z1,
        panX: midX - cx - (bx - cx) * z1,
        panY: midY - cy - (by - cy) * z1,
      });
      return;
    }
    if (drag && drag.id === ev.pointerId) {
      const dx = p.x - drag.x, dy = p.y - drag.y;
      if (!drag.moved && Math.hypot(dx, dy) > 6) drag.moved = true;
      if (drag.moved) {
        suppressClick = true;
        mapCanvas.classList.add('rm-dragging');
        applyView({ zoom: view.zoom, panX: drag.panX + dx, panY: drag.panY + dy });
      }
    }
  });
  mapCanvas.addEventListener('pointerup', endPointer);
  mapCanvas.addEventListener('pointercancel', endPointer);

  function collectRenderState() {
    const all = safeMap((m) => m.list(), []) || [];
    const route = getRoute();
    let live = {};
    if (spatialFn) { try { live = spatialFn() || {}; } catch (e) { live = {}; } }
    const roads = live.roads || ctx.roads || NO_ROADS;
    const player = live.player || ctx.player || null;
    const base = live.base !== undefined ? live.base : ctx.base;
    const beacon = map ? safeMap((m) => m.beaconState(ctx), null) : null;
    return { all, route, live, roads, player, base, beacon };
  }

  function walletSignature(wallet) {
    if (!wallet || typeof wallet !== 'object') return String(wallet || '');
    return Object.keys(wallet).sort()
      .map((k) => k + ':' + JSON.stringify(wallet[k]))
      .join(',');
  }

  function renderSignature(state) {
    const { all, route, roads, player, base, beacon } = state;
    const round = (v) => {
      const n = Number(v);
      return Number.isFinite(n) ? Math.round(n * 100) / 100 : null;
    };
    return JSON.stringify({
      all: all.map((p) => [
        p.id, p.name, p.kind, p.risk,
        p.discovered ? 1 : 0, p.cleared ? 1 : 0, p.hasKey ? 1 : 0,
        p.faction || '', round(p.x), round(p.y), p.radius,
        p.lock ? [p.lock.type, p.lock.keyId, p.lock.vehicle] : null,
        Array.isArray(p.hazards)
          ? p.hazards.map((h) => [h.id, h.type, h.radius, h.severity]) : [],
      ]),
      selectedId,
      route: [route.targets, route.vehicle],
      beacon,
      wallet: walletSignature(ctx.wallet),
      day: ctx.day,
      vehicle: ctx.vehicle || '',
      player: player ? [round(player.x), round(player.y), round(player.h)] : null,
      base: base || null,
      roads: roads.length,
    });
  }

  function paint(state) {
    lastState = state;
    renderSpatial(state.all, state.route, state.live, state);
    renderRoute(state.route, state.player);
    list.textContent = '';
    if (!state.all.length) {
      list.appendChild(el(doc, 'li', { class: 'rm-empty' }, 'No places loaded.'));
    }
    for (const p of state.all) {
      const known = !!p.discovered;
      const li = el(doc, 'li');
      const btn = el(doc, 'button', {
        class: 'rm-poi' + (selectedId === p.id ? ' rm-selected' : '') + (known ? '' : ' rm-undiscovered'),
        type: 'button', 'data-poi-id': p.id,
        'aria-pressed': selectedId === p.id ? 'true' : 'false',
      });
      const main = el(doc, 'span', { class: 'rm-poi-main' });
      main.appendChild(el(doc, 'span', { class: 'rm-poi-name' }, known ? p.name : 'Unknown signal'));
      const sub = known
        ? 'Risk ' + p.risk + ' - ' + p.kind
        : 'Undiscovered';
      main.appendChild(el(doc, 'span', { class: 'rm-poi-sub' }, sub));
      btn.appendChild(main);
      const inRoute = state.route.targets.includes(p.id);
      if (known) btn.appendChild(el(doc, 'span', { class: 'rm-pill rm-risk' + p.risk }, 'R' + p.risk));
      if (inRoute) btn.appendChild(el(doc, 'span', { class: 'rm-pill rm-inroute' }, 'Route'));
      if (known && p.lock && p.lock.type !== 'none') {
        btn.appendChild(el(doc, 'span', { class: 'rm-pill' }, p.lock.type === 'key' ? 'Key' : 'Vehicle'));
      }
      btn.addEventListener('click', () => {
        selectedId = p.id;
        render();
      });
      li.appendChild(btn);
      list.appendChild(li);
    }
    const selected = selectedId ? safeMap((m) => m.get(selectedId), null) : null;
    renderDetail(selected, state.player);
    renderBeacon(state.beacon);
  }

  function render() {
    if (destroyed || !doc) return;
    const state = collectRenderState();
    lastRenderSig = renderSignature(state);
    lastRoadsRef = state.roads;
    paint(state);
  }

  function redrawMap() {
    if (!lastState) return;
    renderSpatial(lastState.all, lastState.route, lastState.live, lastState);
  }

  function canvasSize() {
    return [mapCanvas.clientWidth || 360, mapCanvas.clientHeight || 260];
  }

  function applyView(next) {
    if (!lastBounds) return;
    const [w, h] = canvasSize();
    const c = clampView(lastBounds, w, h, next);
    if (c.zoom === view.zoom && c.panX === view.panX && c.panY === view.panY) return;
    view.zoom = c.zoom; view.panX = c.panX; view.panY = c.panY;
    redrawMap();
  }

  function zoomAt(mx, my, nextZoom) {
    if (!lastBounds) return;
    const [w, h] = canvasSize();
    const z0 = view.zoom;
    const z1 = Math.max(1, Math.min(8, nextZoom));
    if (Math.abs(z1 - z0) < 1e-4) return;
    const cx = w / 2, cy = h / 2;
    const bx = cx + (mx - cx - view.panX) / z0;
    const by = cy + (my - cy - view.panY) / z0;
    applyView({
      zoom: z1,
      panX: mx - cx - (bx - cx) * z1,
      panY: my - cy - (by - cy) * z1,
    });
  }

  function focusableItems() {
    if (typeof root.querySelectorAll !== 'function') return [];
    let nodes;
    try {
      nodes = Array.from(root.querySelectorAll(
        'button, [href], input, select, textarea, [tabindex]:not([tabindex="-1"])'));
    } catch (e) {
      return [];
    }
    return nodes.filter((n) => {
      if (!n || n.disabled || n.hidden) return false;
      if (n.getAttribute && n.getAttribute('aria-hidden') === 'true') return false;
      if (n.closest && n.closest('[hidden]')) return false;
      return true;
    });
  }

  function trapTab(ev) {
    const items = focusableItems();
    if (!items.length) { try { ev.preventDefault(); } catch (e) {} return; }
    const first = items[0], last = items[items.length - 1];
    const active = doc.activeElement;
    const inside = !!(active && root.contains && root.contains(active));
    if (ev.shiftKey) {
      if (!inside || active === first) {
        try { ev.preventDefault(); } catch (e) {}
        try { last.focus(); } catch (e) {}
      }
    } else if (!inside || active === last) {
      try { ev.preventDefault(); } catch (e) {}
      try { first.focus(); } catch (e) {}
    }
  }

  function restoreFocus() {
    try {
      const btn = typeof doc.getElementById === 'function' ? doc.getElementById('rsw-map-btn') : null;
      const target = btn && typeof btn.focus === 'function' ? btn : lastFocus;
      if (target && typeof target.focus === 'function' && target !== doc.body) {
        target.focus({ preventScroll: true });
      }
    } catch (e) { /* focus is optional */ }
    lastFocus = null;
  }

  function show() {
    if (destroyed) return;
    if (!open) {
      const active = doc.activeElement;
      lastFocus = active && active !== doc.body && !(root.contains && root.contains(active)) ? active : null;
    }
    open = true;
    view.zoom = 1; view.panX = 0; view.panY = 0;
    pointers.clear(); drag = null; pinch = null; suppressClick = false;
    root.hidden = false;
    root.classList.add('rm-open');
    root.setAttribute('aria-hidden', 'false');
    render();
    try { closeBtn.focus({ preventScroll: true }); } catch (e) { /* focus is optional */ }
  }

  function close(notify = true) {
    if (destroyed) return;
    const wasOpen = open;
    open = false;
    pointers.clear(); drag = null; pinch = null; suppressClick = false;
    try { mapCanvas.classList.remove('rm-dragging'); } catch (e) {}
    root.hidden = true;
    root.classList.remove('rm-open');
    root.setAttribute('aria-hidden', 'true');
    if (wasOpen) restoreFocus();
    if (notify && onClose) { try { onClose(); } catch (e) { /* ignore listener failure */ } }
  }

  closeBtn.addEventListener('click', () => close(true));
  root.addEventListener('click', (ev) => {
    if (ev.target === root) close(true);
  });
  doc.addEventListener('keydown', (ev) => {
    if (!open) return;
    if (ev.key === 'Escape') {
      try { ev.preventDefault(); } catch (e) {}
      close(true);
      return;
    }
    if (ev.key === 'Tab') trapTab(ev);
  });

  return {
    el: root,
    show,
    hide() { close(false); },
    toggle() { if (open) close(true); else show(); },
    update(next) {
      if (next && typeof next === 'object') ctx = { ...ctx, ...next };
      if (destroyed || !doc) return;
      const state = collectRenderState();
      const sig = renderSignature(state);
      if (sig === lastRenderSig && state.roads === lastRoadsRef) return;
      lastRenderSig = sig;
      lastRoadsRef = state.roads;
      paint(state);
    },
    isOpen() { return open; },
    render,
    destroy() {
      if (open) restoreFocus();
      destroyed = true;
      open = false;
      try { root.remove(); } catch (e) { /* already detached */ }
    },
  };
}
