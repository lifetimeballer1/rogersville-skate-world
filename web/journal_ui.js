// Rogersville: After the Quiet — F2 journal page (phone sheet).
//
// A self-contained DOM module (no three.js, no storage). The caller passes the
// model from missions.js journalModel(): {active, recent, ledger, day}.
// Opened from Pause (or Map). Full-screen paper sheet: the body scrolls, the
// close button is pinned at the bottom inside the safe area, every target is
// at least 44 px tall. Muted Telltale palette: cream #EDE3CC, rust #B35C3E,
// sage #7A8B6B, ink #2E2B26. No pure black or white.
//
//   const journal = createJournalUi();
//   journal.open(model); journal.close(); journal.toggle(model); journal.isOpen();

const STYLE_ID = 'rsw-journal-style';
const ROOT_ID = 'rsw-journal';

const CSS = `
#rsw-journal {
  position: fixed; inset: 0; z-index: 95; display: none;
  flex-direction: column; box-sizing: border-box;
  padding: calc(14px + env(safe-area-inset-top, 0px)) 0 calc(12px + env(safe-area-inset-bottom, 0px)) 0;
  background:
    radial-gradient(ellipse 260px 90px at 86% 4%, rgba(179, 92, 62, .10), transparent 70%),
    radial-gradient(ellipse 220px 80px at 8% 96%, rgba(122, 139, 107, .14), transparent 70%),
    linear-gradient(175deg, #EDE3CC, #E3D5B8);
  color: #2E2B26; font-family: Georgia, "Times New Roman", serif;
  -webkit-user-select: none; user-select: none;
}
#rsw-journal *, #rsw-journal *::before, #rsw-journal *::after { box-sizing: border-box; }
#rsw-journal.sh-on { display: flex; }
#rsw-journal .jr-head {
  flex: 0 0 auto; display: flex; align-items: baseline; justify-content: space-between;
  gap: 10px; padding: 2px 18px 10px;
  border-bottom: 2px solid rgba(46, 43, 38, .55);
  margin: 0 14px 0;
}
#rsw-journal .jr-kicker {
  font: 800 12px/1.2 -apple-system, system-ui, sans-serif;
  letter-spacing: .2em; color: #8C4630;
}
#rsw-journal .jr-day {
  font: 800 12px/1.2 -apple-system, system-ui, sans-serif;
  letter-spacing: .12em; color: #4F5E45;
}
#rsw-journal .jr-body {
  flex: 1 1 auto; min-height: 0; overflow-y: auto; -webkit-overflow-scrolling: touch;
  display: flex; flex-direction: column; gap: 16px; padding: 14px 18px 16px;
}
#rsw-journal .jr-sec { display: flex; flex-direction: column; gap: 6px; }
#rsw-journal .jr-label {
  font: 800 11px/1.2 -apple-system, system-ui, sans-serif;
  letter-spacing: .16em; color: #8C4630;
}
#rsw-journal .jr-ask {
  margin: 0; font-weight: 800; font-size: 23px; line-height: 1.18; color: #2E2B26;
}
#rsw-journal .jr-step {
  font-size: 17px; line-height: 1.36; color: #2E2B26;
  padding-left: 10px; border-left: 3px solid #7A8B6B;
}
#rsw-journal .jr-signal { font-size: 14px; line-height: 1.36; color: rgba(46, 43, 38, .78); font-style: italic; }
#rsw-journal .jr-empty { font-size: 15px; line-height: 1.4; color: rgba(46, 43, 38, .72); font-style: italic; }
#rsw-journal .jr-beat {
  display: flex; flex-direction: column; gap: 3px;
  padding: 9px 11px 10px; border: 2px solid #2E2B26; border-radius: 6px 12px 6px 10px;
  background: rgba(242, 233, 212, .72);
}
#rsw-journal .jr-beat-top { display: flex; align-items: baseline; justify-content: space-between; gap: 8px; }
#rsw-journal .jr-beat-title { font-weight: 800; font-size: 17px; line-height: 1.22; color: #2E2B26; }
#rsw-journal .jr-beat-day {
  flex: 0 0 auto; font: 800 10.5px/1.2 -apple-system, system-ui, sans-serif;
  letter-spacing: .1em; color: #4F5E45;
}
#rsw-journal .jr-beat-line { font-size: 15px; line-height: 1.36; color: #2E2B26; }
#rsw-journal .jr-beat-reward { font-size: 13px; line-height: 1.34; color: #8C4630; }
#rsw-journal .jr-cons-row { display: flex; flex-direction: column; gap: 2px; padding: 6px 0 6px 10px; border-left: 3px solid #B35C3E; }
#rsw-journal .jr-cons-label { font: 800 10.5px/1.2 -apple-system, system-ui, sans-serif; letter-spacing: .12em; color: #8C4630; }
#rsw-journal .jr-cons-line { font-size: 15px; line-height: 1.34; color: #2E2B26; }
#rsw-journal .jr-choice { display: flex; flex-direction: column; gap: 2px; padding: 7px 0 8px; border-bottom: 1px dashed rgba(46, 43, 38, .35); }
#rsw-journal .jr-choice:last-child { border-bottom: 0; }
#rsw-journal .jr-choice-text { font-size: 16.5px; line-height: 1.36; color: #2E2B26; }
#rsw-journal .jr-choice-day {
  font: 800 10.5px/1.2 -apple-system, system-ui, sans-serif;
  letter-spacing: .1em; color: #4F5E45;
}
#rsw-journal .jr-ten-row { display: flex; flex-direction: column; gap: 2px; padding: 4px 0 4px 8px; border-left: 3px solid rgba(46, 43, 38, .25); }
#rsw-journal .jr-ten-row.jr-ten-open { border-left-color: #7A8B6B; }
#rsw-journal .jr-ten-row.jr-ten-today { border-left-color: #B35C3E; background: rgba(179, 92, 62, .08); }
#rsw-journal .jr-ten-row.jr-ten-later { opacity: .55; }
#rsw-journal .jr-found-row { display: flex; flex-direction: column; gap: 2px; padding-left: 8px; border-left: 3px solid #7A8B6B; }
#rsw-journal .jr-foot {
  flex: 0 0 auto; padding: 10px 18px 0; margin: 0 14px;
  border-top: 2px solid rgba(46, 43, 38, .55);
}
#rsw-journal .jr-close {
  width: 100%; min-height: 52px; padding: 12px 14px;
  font-family: Georgia, "Times New Roman", serif; font-size: 18px; font-weight: 800;
  color: #F2E9D4; background: #8C4630; border: 2px solid #2E2B26;
  border-radius: 12px; cursor: pointer; touch-action: manipulation;
}
#rsw-journal .jr-close:focus-visible { outline: 3px solid #7A8B6B; outline-offset: 2px; }
@media (max-height: 560px) {
  #rsw-journal { padding-top: calc(8px + env(safe-area-inset-top, 0px)); }
  #rsw-journal .jr-body { padding: 10px 18px 12px; gap: 11px; }
  #rsw-journal .jr-ask { font-size: 20px; }
}
`;

function el(doc, tag, cls, text) {
  const node = doc.createElement(tag);
  if (cls) node.className = cls;
  if (text !== undefined && text !== null) node.textContent = String(text);
  return node;
}

export function createJournalUi(opts = {}) {
  const doc = opts.doc || (typeof document !== 'undefined' ? document : null);
  const api = { open() {}, close() {}, toggle() {}, isOpen() { return false; }, destroy() {} };
  if (!doc) return api;
  const root = el(doc, 'div', '', null);
  root.id = ROOT_ID;
  root.setAttribute('role', 'dialog');
  root.setAttribute('aria-modal', 'true');
  root.setAttribute('aria-label', 'Journal');
  root.setAttribute('aria-hidden', 'true');
  let styleEl = null;
  if (doc.head && !doc.getElementById(STYLE_ID)) {
    styleEl = doc.createElement('style');
    styleEl.id = STYLE_ID;
    styleEl.textContent = CSS;
    doc.head.appendChild(styleEl);
  }
  const head = el(doc, 'div', 'jr-head');
  const kicker = el(doc, 'span', 'jr-kicker', 'JOURNAL');
  const dayEl = el(doc, 'span', 'jr-day', 'DAY 1');
  head.append(kicker, dayEl);
  const body = el(doc, 'div', 'jr-body');
  body.id = 'rsw-journal-body';
  const foot = el(doc, 'div', 'jr-foot');
  const closeBtn = el(doc, 'button', 'jr-close', 'Back to the road');
  closeBtn.type = 'button';
  closeBtn.id = 'rsw-journal-close';
  foot.appendChild(closeBtn);
  root.append(head, body, foot);
  (doc.body || doc.documentElement).appendChild(root);

  let openNow = false;
  const onKey = (ev) => {
    if (openNow && ev.key === 'Escape') {
      try { ev.preventDefault(); ev.stopImmediatePropagation(); } catch (e) { /* ignore */ }
      api.close();
    }
  };
  if (opts.onKey !== false) doc.addEventListener('keydown', onKey, true);
  closeBtn.addEventListener('click', () => api.close());

  function section(label, cls) {
    const sec = el(doc, 'section', 'jr-sec' + (cls ? ' ' + cls : ''));
    sec.appendChild(el(doc, 'div', 'jr-label', label));
    body.appendChild(sec);
    return sec;
  }

  function render(model) {
    const m = model && typeof model === 'object' ? model : {};
    dayEl.textContent = 'DAY ' + (Math.max(1, Math.round(Number(m.day) || 1)));
    body.textContent = '';
    // 1. Active ask.
    const now = section('NOW');
    if (m.active) {
      const ask = el(doc, 'h2', 'jr-ask', m.active.ask || '');
      ask.id = 'rsw-journal-ask';
      now.appendChild(ask);
      const step = el(doc, 'div', 'jr-step', m.active.stepText || m.active.step || '');
      step.id = 'rsw-journal-step';
      now.appendChild(step);
      if (m.active.signal) now.appendChild(el(doc, 'div', 'jr-signal', m.active.signal));
    } else {
      now.appendChild(el(doc, 'div', 'jr-empty', 'No ask right now. Ride, search, build.'));
    }
    // 2. Last 3 beats.
    const beats = section('LAST BEATS');
    const recent = Array.isArray(m.recent) ? m.recent.slice(0, 3) : [];
    if (!recent.length) beats.appendChild(el(doc, 'div', 'jr-empty', 'No beats finished yet.'));
    for (const r of recent) {
      const card = el(doc, 'div', 'jr-beat');
      card.dataset.mission = r.id || '';
      const top = el(doc, 'div', 'jr-beat-top');
      top.appendChild(el(doc, 'span', 'jr-beat-title', r.title || r.id || ''));
      top.appendChild(el(doc, 'span', 'jr-beat-day', 'DAY ' + (Math.max(1, Math.round(Number(r.day) || 1)))));
      card.appendChild(top);
      if (r.storyLine) card.appendChild(el(doc, 'div', 'jr-beat-line', r.storyLine));
      if (r.rewardLine) card.appendChild(el(doc, 'div', 'jr-beat-reward', r.rewardLine));
      beats.appendChild(card);
    }
    // 2a. F10: what came back from the player's choices.
    if (Array.isArray(m.consequences) && m.consequences.length) {
      const cons = section('WHAT CAME BACK');
      for (const row of m.consequences) {
        const r = el(doc, 'div', 'jr-cons-row');
        r.dataset.slot = row.slot || '';
        if (row.colour) r.style.borderLeftColor = row.colour;
        r.appendChild(el(doc, 'div', 'jr-cons-label', row.label || ''));
        r.appendChild(el(doc, 'div', 'jr-cons-line', row.line || ''));
        cons.appendChild(r);
      }
    }
    // 2a2. F10: the side job in hand.
    if (m.side && m.side.job && m.side.job !== 'none') {
      const sideSec = section('SIDE JOB');
      if (m.side.title) sideSec.appendChild(el(doc, 'div', 'jr-beat-title', m.side.title));
      if (m.side.step) sideSec.appendChild(el(doc, 'div', 'jr-step', m.side.step));
    }
    // 2b. Sam: trust and outcome in words only (never a number in the HUD).
    if (m.sam) {
      const sam = section('SAM');
      const lines = [m.sam.trustLine, m.sam.lastLine, m.sam.coatTag, m.sam.room].filter(Boolean);
      for (const ln of lines) sam.appendChild(el(doc, 'div', 'jr-beat-line jr-sam-line', ln));
    }
    // 2c. F15: what was found along the way + the ten-day table.
    if (Array.isArray(m.found) && m.found.length) {
      const foundSec = section('FOUND ALONG THE WAY');
      for (const f of m.found) {
        const row = el(doc, 'div', 'jr-found-row');
        row.dataset.found = f.id || '';
        row.appendChild(el(doc, 'div', 'jr-cons-label', f.name || ''));
        row.appendChild(el(doc, 'div', 'jr-cons-line', f.journal || ''));
        foundSec.appendChild(row);
      }
    }
    if (Array.isArray(m.tenDays) && m.tenDays.length) {
      const ten = section('TEN DAYS — ONE NEW THING A DAY');
      ten.id = 'rsw-journal-ten-days';
      for (const r of m.tenDays) {
        const row = el(doc, 'div', 'jr-ten-row' + (r.today ? ' jr-ten-today' : (r.open ? ' jr-ten-open' : ' jr-ten-later')));
        row.dataset.day = String(r.day);
        const top = el(doc, 'div', 'jr-beat-top');
        top.appendChild(el(doc, 'span', 'jr-beat-title', 'DAY ' + r.day));
        top.appendChild(el(doc, 'span', 'jr-beat-day', r.today ? 'TODAY' : (r.open ? 'OPEN' : 'LATER')));
        row.appendChild(top);
        row.appendChild(el(doc, 'div', 'jr-beat-line', r.line || ''));
        ten.appendChild(row);
      }
      if (m.landmark) ten.appendChild(el(doc, 'div', 'jr-signal', m.landmark.line || ''));
    }
    // 3. Choice ledger, in the player's own words.
    const choices = section('WHAT I CHOSE');
    const ledger = Array.isArray(m.ledger) ? m.ledger.slice(0, 12) : [];
    if (!ledger.length) choices.appendChild(el(doc, 'div', 'jr-empty', 'No choices yet. Your words land here.'));
    for (const e of ledger) {
      const row = el(doc, 'div', 'jr-choice');
      row.appendChild(el(doc, 'div', 'jr-choice-text', e.text || ''));
      if (e.day) row.appendChild(el(doc, 'div', 'jr-choice-day', 'DAY ' + (Math.max(1, Math.round(Number(e.day) || 1)))));
      choices.appendChild(row);
    }
    body.scrollTop = 0;
  }

  api.open = function open(model) {
    render(model);
    openNow = true;
    root.classList.add('sh-on');
    root.setAttribute('aria-hidden', 'false');
    try { closeBtn.focus({ preventScroll: true }); } catch (e) { /* focus is best effort */ }
    if (typeof opts.onOpen === 'function') { try { opts.onOpen(); } catch (e) { /* ignore */ } }
  };
  api.close = function close() {
    if (!openNow) return;
    openNow = false;
    root.classList.remove('sh-on');
    root.setAttribute('aria-hidden', 'true');
    if (typeof opts.onClose === 'function') { try { opts.onClose(); } catch (e) { /* ignore */ } }
  };
  api.toggle = function toggle(model) {
    if (openNow) api.close(); else api.open(model);
  };
  api.isOpen = function isOpen() { return openNow; };
  api.destroy = function destroy() {
    try { doc.removeEventListener('keydown', onKey, true); } catch (e) { /* ignore */ }
    root.remove();
    if (styleEl && styleEl.parentNode) styleEl.parentNode.removeChild(styleEl);
    openNow = false;
  };
  return api;
}
