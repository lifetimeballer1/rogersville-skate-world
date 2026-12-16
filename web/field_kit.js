// Rogersville: one phone-first Field Kit sheet for traps, the Beacon and chits.
// Self-contained DOM + injected CSS. The Lead supplies context and actions;
// this module never touches game state, storage or THREE.

export const FIELD_KIT_CSS = `
.fk-overlay[hidden]{display:none!important}
.fk-overlay{position:fixed;inset:0;z-index:72;display:flex;align-items:flex-end;justify-content:center;
  background:rgba(8,12,14,.62);font-family:system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;
  color:#efe8d8;-webkit-tap-highlight-color:transparent}
.fk-panel{width:min(100vw,430px);max-height:90vh;max-height:90dvh;display:flex;flex-direction:column;
  background:#1b2422;border:1px solid #3d4a45;border-bottom:0;border-radius:16px 16px 0 0;
  box-shadow:0 -10px 28px rgba(0,0,0,.42);overflow:hidden;box-sizing:border-box}
.fk-panel *{box-sizing:border-box}
.fk-head{display:flex;align-items:center;gap:8px;padding:10px 12px;border-bottom:1px solid #34413d;
  padding-top:calc(10px + env(safe-area-inset-top))}
.fk-title{font-size:17px;font-weight:750;letter-spacing:.02em;flex:1;margin:0;color:#f5e9d2}
.fk-stage{font-size:12px;color:#c9b98f;background:#2a3531;border:1px solid #47544d;border-radius:999px;
  padding:4px 9px;white-space:nowrap;max-width:48vw;overflow:hidden;text-overflow:ellipsis}
.fk-close{min-width:48px;min-height:48px;border:1px solid #4d5b55;border-radius:12px;background:#293430;
  color:#f5e9d2;font-size:20px;line-height:1;cursor:pointer}
.fk-tabs{display:grid;grid-template-columns:repeat(3,1fr);gap:6px;padding:8px 12px 0}
.fk-tab{min-height:48px;border-radius:11px;border:1px solid #3f4d47;background:#24302c;color:#d8d0bd;
  font:700 13px system-ui,sans-serif;cursor:pointer;touch-action:manipulation}
.fk-tab.on{background:#b85c2b;border-color:#e0904a;color:#fff6e8}
.fk-body{overflow-y:auto;-webkit-overflow-scrolling:touch;padding:10px 12px calc(14px + env(safe-area-inset-bottom))}
.fk-note{font-size:12.5px;line-height:1.4;color:#c8c0ac;background:#232d2a;border:1px solid #35423e;
  border-radius:10px;padding:8px 10px;margin:0 0 10px}
.fk-card{border:1px solid #3a4843;background:#26322f;border-radius:12px;padding:10px;margin:0 0 8px}
.fk-card-top{display:flex;align-items:flex-start;gap:8px}
.fk-card-main{flex:1;min-width:0}
.fk-name{display:block;font-size:15px;font-weight:750;color:#f5e9d2}
.fk-desc{display:block;font-size:12.5px;line-height:1.35;color:#c8c0ac;margin-top:2px}
.fk-cost{display:block;font-size:12px;color:#e0b98a;margin-top:5px}
.fk-cool{display:block;font-size:11.5px;color:#aeb8ad;margin-top:2px}
.fk-btn{min-height:48px;padding:10px 14px;border-radius:11px;border:1px solid #4d5b55;background:#2b3733;
  color:#f5e9d2;font:700 14px system-ui,sans-serif;cursor:pointer;touch-action:manipulation}
.fk-btn.primary{background:#b85c2b;border-color:#d67a4b;color:#fff6e8}
.fk-btn:disabled{opacity:.5;cursor:not-allowed}
.fk-btn:active:not(:disabled){transform:translateY(1px) scale(.99)}
.fk-actions{display:flex;gap:8px;margin-top:8px;flex-wrap:wrap}
.fk-actions .fk-btn{flex:1 1 120px}
.fk-list{display:flex;flex-direction:column;gap:6px;margin:0 0 10px;padding:0;list-style:none}
.fk-item{display:flex;align-items:center;gap:8px;background:#232d2a;border:1px solid #35423e;
  border-radius:10px;padding:8px 10px;font-size:13px;color:#e6ddc9}
.fk-item-main{flex:1;min-width:0}
.fk-item-sub{display:block;font-size:11.5px;color:#b9b39f}
.fk-req{display:flex;gap:7px;align-items:flex-start;margin:4px 0;line-height:1.35;font-size:12.5px}
.fk-req.ok{color:#9dcba5}
.fk-req.no{color:#c8c0aa}
.fk-sell{display:grid;grid-template-columns:1fr auto auto;gap:6px;align-items:center;
  background:#232d2a;border:1px solid #35423e;border-radius:10px;padding:7px 8px;margin:0 0 6px}
.fk-sell-name{font-size:13px;color:#e6ddc9}
.fk-sell-sub{display:block;font-size:11px;color:#b9b39f}
.fk-sell .fk-btn{min-height:44px;padding:6px 10px;font-size:12.5px}
.fk-empty{font-size:13px;color:#b8b19d;padding:8px 0}
.fk-foot{display:flex;align-items:center;justify-content:space-between;gap:8px;margin-top:10px;
  padding-top:9px;border-top:1px solid #34413d;font-size:12.5px;color:#cfc7b4}
.fk-chits{font-weight:750;color:#ffd79a}
.fk-close:focus-visible,.fk-tab:focus-visible,.fk-btn:focus-visible{outline:2px solid #ffcf87;outline-offset:2px}
@media (max-width:480px){.fk-panel{width:100vw;border-radius:14px 14px 0 0}}
@media (prefers-reduced-motion:reduce){.fk-overlay,.fk-tab,.fk-btn{transition:none}}
`;

function el(doc, tag, attrs = {}, text) {
  const node = doc.createElement(tag);
  for (const [k, v] of Object.entries(attrs || {})) {
    if (v === null || v === undefined || v === false) continue;
    if (k === 'class') node.className = v;
    else if (k === 'text') node.textContent = v;
    else node.setAttribute(k, String(v));
  }
  if (text !== undefined) node.textContent = text;
  return node;
}

function costText(cost) {
  const parts = Object.entries(cost || {}).filter(([, v]) => Number(v) > 0)
    .map(([k, v]) => v + ' ' + k);
  return parts.length ? parts.join(', ') : 'free';
}

function safe(fn, fallback) {
  try { return fn(); } catch (e) { return fallback; }
}

export function createFieldKit(opts = {}) {
  const doc = typeof document !== 'undefined' ? document : null;
  if (!doc) return { el: null, show() {}, hide() {}, toggle() {}, isOpen: () => false, refresh() {}, destroy() {} };
  const getContext = typeof opts.getContext === 'function' ? opts.getContext : () => ({});
  const toast = typeof opts.toast === 'function' ? opts.toast : null;
  const onAction = typeof opts.onAction === 'function' ? opts.onAction : null;
  let open = false;
  let tab = 'traps';
  let destroyed = false;

  if (!doc.getElementById('fk-style')) {
    const style = doc.createElement('style');
    style.id = 'fk-style';
    style.textContent = FIELD_KIT_CSS;
    (doc.head || doc.documentElement).appendChild(style);
  }

  const root = el(doc, 'div', {
    id: 'fk-overlay', class: 'fk-overlay', role: 'dialog', 'aria-label': 'Field Kit', 'aria-hidden': 'true',
  });
  root.hidden = true;
  const panel = el(doc, 'div', { class: 'fk-panel' });
  const head = el(doc, 'div', { class: 'fk-head' });
  const title = el(doc, 'h2', { class: 'fk-title' }, 'Field Kit');
  const stage = el(doc, 'span', { class: 'fk-stage' }, 'Base kit');
  const closeBtn = el(doc, 'button', { class: 'fk-close', type: 'button', 'aria-label': 'Close Field Kit' }, '\u00d7');
  head.append(title, stage, closeBtn);
  const tabs = el(doc, 'div', { class: 'fk-tabs', role: 'tablist', 'aria-label': 'Field Kit sections' });
  const tabDefs = [['traps', 'Traps'], ['beacon', 'Beacon'], ['trade', 'Trade']];
  const tabBtns = new Map();
  for (const [id, label] of tabDefs) {
    const b = el(doc, 'button', {
      class: 'fk-tab', type: 'button', role: 'tab', 'data-fk-tab': id,
      'aria-selected': id === tab ? 'true' : 'false',
    }, label);
    b.addEventListener('click', () => { tab = id; render(); });
    tabBtns.set(id, b);
    tabs.appendChild(b);
  }
  const body = el(doc, 'div', { class: 'fk-body' });
  panel.append(head, tabs, body);
  root.append(panel);
  (opts.mount && typeof opts.mount.appendChild === 'function' ? opts.mount : (doc.body || doc.documentElement)).appendChild(root);

  function say(message) {
    if (!message) return;
    if (toast) { try { toast(String(message), 2.4); return; } catch (e) { /* fall through */ } }
  }

  function act(name, payload) {
    if (!onAction) return;
    let result = null;
    try { result = onAction(name, payload); } catch (e) { result = { ok: false, message: 'That action failed.' }; }
    if (result && result.ok === false) say(result.message || 'That action failed.');
    else if (result && result.message) say(result.message);
    render();
  }

  function renderTraps(ctx) {
    const defs = Array.isArray(ctx.trapDefs) ? ctx.trapDefs : [];
    const traps = Array.isArray(ctx.traps) ? ctx.traps : [];
    const ready = !!ctx.baseReady;
    body.appendChild(el(doc, 'div', { class: 'fk-note' },
      ready
        ? 'Place a trap on the piece raiders hit first. It fires once, then it is gone.'
        : 'Claim a base first. Traps need a piece to guard.'));
    body.appendChild(el(doc, 'h3', { class: 'fk-name' }, 'Armed traps'));
    if (!traps.length) {
      body.appendChild(el(doc, 'div', { class: 'fk-empty' }, 'No traps armed.'));
    } else {
      const list = el(doc, 'ul', { class: 'fk-list' });
      for (const t of traps) {
        const li = el(doc, 'li', { class: 'fk-item' });
        const main = el(doc, 'span', { class: 'fk-item-main' });
        main.appendChild(el(doc, 'span', {}, t.label || t.type));
        main.appendChild(el(doc, 'span', { class: 'fk-item-sub' }, 'On ' + (t.pieceLabel || 'base piece')));
        li.appendChild(main);
        const rm = el(doc, 'button', { class: 'fk-btn', type: 'button', 'data-fk-action': 'remove-trap' }, 'Remove');
        rm.addEventListener('click', () => act('remove-trap', { index: t.index }));
        li.appendChild(rm);
        list.appendChild(li);
      }
      body.appendChild(list);
    }
    if (!defs.length) {
      body.appendChild(el(doc, 'div', { class: 'fk-empty' }, 'No trap plans loaded.'));
    }
    for (const def of defs) {
      const card = el(doc, 'div', { class: 'fk-card' });
      const top = el(doc, 'div', { class: 'fk-card-top' });
      const main = el(doc, 'div', { class: 'fk-card-main' });
      main.appendChild(el(doc, 'span', { class: 'fk-name' }, def.label || def.type));
      main.appendChild(el(doc, 'span', { class: 'fk-desc' }, def.desc || ''));
      main.appendChild(el(doc, 'span', { class: 'fk-cost' }, 'Cost: ' + costText(def.cost)));
      main.appendChild(el(doc, 'span', { class: 'fk-cool' }, 'Cooldown: one raid (single use)'));
      top.appendChild(main);
      card.appendChild(top);
      const actions = el(doc, 'div', { class: 'fk-actions' });
      const place = el(doc, 'button', {
        class: 'fk-btn primary', type: 'button', 'data-fk-action': 'place-trap', 'data-trap': def.type,
      }, 'Place ' + (def.label || def.type));
      place.disabled = !ready || ctx.canPlaceTrap === false;
      place.addEventListener('click', () => act('place-trap', { type: def.type }));
      actions.appendChild(place);
      card.appendChild(actions);
      body.appendChild(card);
    }
  }

  function renderBeacon(ctx) {
    const b = ctx.beacon || null;
    if (!b) {
      body.appendChild(el(doc, 'div', { class: 'fk-empty' }, 'Beacon data is not loaded.'));
      return;
    }
    body.appendChild(el(doc, 'div', { class: 'fk-note' },
      b.powered ? 'The Beacon is lit. The signal is yours.' : 'Finish each step in order. The map shows the places you need.'));
    const reqs = Array.isArray(b.requirements) ? b.requirements : [];
    for (const req of reqs) {
      const row = el(doc, 'div', { class: 'fk-req ' + (req.ok ? 'ok' : 'no') });
      row.appendChild(el(doc, 'span', {}, req.ok ? '\u2713' : '\u2022'));
      row.appendChild(el(doc, 'span', {}, req.label + (req.detail ? ' - ' + req.detail : '')));
      body.appendChild(row);
    }
    const actions = el(doc, 'div', { class: 'fk-actions' });
    const adv = el(doc, 'button', { class: 'fk-btn primary', type: 'button', 'data-fk-action': 'advance-beacon' },
      b.powered ? 'Beacon lit' : 'Advance Beacon');
    const curReq = reqs[Math.max(0, Math.min(reqs.length - 1, Number(b.stage) || 0))];
    adv.disabled = !!b.powered || !curReq || !curReq.ok;
    adv.addEventListener('click', () => act('advance-beacon'));
    actions.appendChild(adv);
    body.appendChild(actions);

    body.appendChild(el(doc, 'h3', { class: 'fk-name' }, 'Broadcast drop'));
    const bc = ctx.broadcast || null;
    if (bc) {
      body.appendChild(el(doc, 'div', { class: 'fk-note' },
        'Drop at ' + (bc.placeName || bc.placeId) + '. Expires day ' + bc.expiresDay
        + (Number.isFinite(bc.distanceM) ? ' - ' + Math.round(bc.distanceM) + ' m away.' : '.')));
      const bactions = el(doc, 'div', { class: 'fk-actions' });
      const claim = el(doc, 'button', { class: 'fk-btn primary', type: 'button', 'data-fk-action': 'claim-broadcast' }, 'Claim drop');
      claim.disabled = !bc.canClaim;
      claim.addEventListener('click', () => act('claim-broadcast'));
      bactions.appendChild(claim);
      body.appendChild(bactions);
    } else {
      body.appendChild(el(doc, 'div', { class: 'fk-note' }, 'No drop active. Start a sweep to mark one place with better odds.'));
      const bactions = el(doc, 'div', { class: 'fk-actions' });
      const start = el(doc, 'button', { class: 'fk-btn primary', type: 'button', 'data-fk-action': 'start-broadcast' }, 'Start broadcast');
      start.disabled = !ctx.lootReady;
      start.addEventListener('click', () => act('start-broadcast'));
      bactions.appendChild(start);
      body.appendChild(bactions);
    }
  }

  function renderTrade(ctx) {
    body.appendChild(el(doc, 'div', { class: 'fk-note' }, 'Sell surplus for chits. Spend chits on Beacon parts and fuel.'));
    const sell = Array.isArray(ctx.sell) ? ctx.sell : [];
    for (const row of sell) {
      const line = el(doc, 'div', { class: 'fk-sell' });
      const main = el(doc, 'span', { class: 'fk-sell-name' }, row.label);
      main.appendChild(el(doc, 'span', { class: 'fk-sell-sub' }, 'Have ' + row.have + ' - ' + row.value + ' chit' + (row.value === 1 ? '' : 's') + ' each'));
      line.appendChild(main);
      const one = el(doc, 'button', { class: 'fk-btn', type: 'button', 'data-fk-action': 'sell', 'data-res': row.id, 'data-amount': '1' }, 'Sell 1');
      one.disabled = row.have < 1;
      one.addEventListener('click', () => act('sell', { resource: row.id, amount: 1 }));
      line.appendChild(one);
      const five = el(doc, 'button', { class: 'fk-btn', type: 'button', 'data-fk-action': 'sell', 'data-res': row.id, 'data-amount': '5' }, 'Sell 5');
      five.disabled = row.have < 5;
      five.addEventListener('click', () => act('sell', { resource: row.id, amount: 5 }));
      line.appendChild(five);
      body.appendChild(line);
    }
    body.appendChild(el(doc, 'h3', { class: 'fk-name' }, 'Spend chits'));
    const shop = Array.isArray(ctx.shop) ? ctx.shop : [];
    for (const item of shop) {
      const card = el(doc, 'div', { class: 'fk-card' });
      const main = el(doc, 'div', { class: 'fk-card-main' });
      main.appendChild(el(doc, 'span', { class: 'fk-name' }, item.label));
      main.appendChild(el(doc, 'span', { class: 'fk-desc' }, item.desc || ''));
      main.appendChild(el(doc, 'span', { class: 'fk-cost' }, item.cost + ' chits'));
      card.appendChild(main);
      const actions = el(doc, 'div', { class: 'fk-actions' });
      const buy = el(doc, 'button', { class: 'fk-btn primary', type: 'button', 'data-fk-action': 'buy', 'data-item': item.id }, 'Buy');
      buy.disabled = !item.canBuy;
      buy.addEventListener('click', () => act('buy', { item: item.id }));
      actions.appendChild(buy);
      card.appendChild(actions);
      body.appendChild(card);
    }
  }

  function render() {
    if (destroyed || !doc) return;
    const ctx = safe(getContext, {}) || {};
    for (const [id, b] of tabBtns) {
      b.classList.toggle('on', id === tab);
      b.setAttribute('aria-selected', id === tab ? 'true' : 'false');
    }
    stage.textContent = ctx.stageText || (ctx.baseReady ? 'Base kit' : 'No base');
    body.textContent = '';
    if (tab === 'traps') renderTraps(ctx);
    else if (tab === 'beacon') renderBeacon(ctx);
    else renderTrade(ctx);
    const foot = el(doc, 'div', { class: 'fk-foot' });
    foot.appendChild(el(doc, 'span', {}, 'Wallet'));
    foot.appendChild(el(doc, 'span', { class: 'fk-chits' }, (ctx.chits || 0) + ' chits'));
    body.appendChild(foot);
  }

  function show(nextTab) {
    if (destroyed) return;
    if (nextTab && tabBtns.has(nextTab)) tab = nextTab;
    open = true;
    root.hidden = false;
    root.setAttribute('aria-hidden', 'false');
    render();
    try { closeBtn.focus({ preventScroll: true }); } catch (e) { /* optional */ }
  }

  function hide() {
    if (destroyed) return;
    open = false;
    root.hidden = true;
    root.setAttribute('aria-hidden', 'true');
  }

  closeBtn.addEventListener('click', hide);
  root.addEventListener('click', (ev) => { if (ev.target === root) hide(); });
  doc.addEventListener('keydown', (ev) => {
    if (open && ev.key === 'Escape') { try { ev.preventDefault(); } catch (e) {} hide(); }
  });

  return {
    el: root,
    show,
    hide,
    toggle(nextTab) { if (open) hide(); else show(nextTab); },
    isOpen: () => open,
    refresh() { if (open) render(); },
    render,
    destroy() {
      destroyed = true;
      open = false;
      try { root.remove(); } catch (e) { /* detached */ }
    },
  };
}
