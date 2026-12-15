#!/usr/bin/env python3
"""Generate concept_art/gallery.html: a self-contained viewer for all sheets.

Reads models.json, _contact/index.json and QA reports; writes one HTML file
with inline data and CSS, no external requests. Follows the game-ui-ux
checklist: 18 px base text, 4.5:1 contrast, visible focus, keyboard-operable
cards and dialog, text labels beside colour, native <dialog> focus trap.

Run from the repo root:
    python3 concept_art/tools/build_gallery.py
"""
from __future__ import annotations

import json
from pathlib import Path

PACK = Path(__file__).resolve().parent.parent
REPO = PACK.parent


def load_qa() -> dict[str, dict]:
    qa: dict[str, dict] = {}
    rep = PACK / "_reports"
    if rep.is_dir():
        for rp in sorted(rep.glob("*.json")):
            try:
                entries = json.loads(rp.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError):
                continue
            if isinstance(entries, list):
                for e in entries:
                    if isinstance(e, dict) and e.get("id"):
                        qa[e["id"]] = {"status": e.get("status", ""), "note": e.get("note", "")}
    return qa


TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Rogersville: After the Quiet — Concept Art Gallery</title>
<style>
  :root {
    --bg: #1b1a18;
    --panel: #26231f;
    --panel-2: #302c27;
    --text: #f0eadc;
    --muted: #c4bcad;
    --line: #5a5348;
    --teal: #7fd1d4;
    --teal-strong: #a7e3e5;
    --rust: #f0a07e;
    --ok: #a8d98a;
    --warn: #f2cf7a;
    --focus: #ffd166;
  }
  * { box-sizing: border-box; }
  html { background: var(--bg); color-scheme: dark; }
  body {
    margin: 0;
    font: 18px/1.5 system-ui, -apple-system, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    background: var(--bg);
    color: var(--text);
    padding: env(safe-area-inset-top) env(safe-area-inset-right) env(safe-area-inset-bottom) env(safe-area-inset-left);
  }
  a { color: var(--teal); }
  a:hover { color: var(--teal-strong); }
  :focus-visible { outline: 3px solid var(--focus); outline-offset: 2px; border-radius: 6px; }
  header.top {
    padding: 20px clamp(16px, 4vw, 40px) 12px;
    border-bottom: 1px solid var(--line);
  }
  h1 { font-size: clamp(24px, 3.4vw, 36px); line-height: 1.2; margin: 0 0 4px; letter-spacing: 0.01em; }
  .sub { margin: 0; color: var(--muted); max-width: 70ch; }
  .controls {
    display: flex; flex-wrap: wrap; gap: 12px; align-items: end;
    padding: 16px clamp(16px, 4vw, 40px); border-bottom: 1px solid var(--line);
    position: sticky; top: 0; background: rgba(27, 26, 24, 0.96); z-index: 5;
  }
  .field { display: flex; flex-direction: column; gap: 6px; }
  .field label { font-size: 16px; color: var(--muted); }
  input[type="search"] {
    font: inherit; color: var(--text); background: var(--panel);
    border: 1px solid var(--line); border-radius: 8px; padding: 10px 12px; min-width: min(340px, 80vw);
  }
  input[type="search"]::placeholder { color: #a79f90; }
  .filters { display: flex; flex-wrap: wrap; gap: 8px; }
  button.pill, button.ghost, button.nav {
    font: inherit; cursor: pointer; border-radius: 999px; padding: 8px 16px;
    border: 1px solid var(--line); background: var(--panel); color: var(--text);
  }
  button.pill:hover, button.ghost:hover, button.nav:hover { background: var(--panel-2); border-color: var(--muted); }
  button.pill[aria-pressed="true"] { background: var(--teal); color: #10201f; border-color: var(--teal); font-weight: 600; }
  button.ghost { border-radius: 8px; }
  .status-line { padding: 10px clamp(16px, 4vw, 40px) 0; color: var(--muted); }
  main { padding: 16px clamp(16px, 4vw, 40px) 48px; }
  .grid { display: grid; gap: 18px; grid-template-columns: repeat(auto-fill, minmax(min(100%, 320px), 1fr)); }
  .card {
    display: flex; flex-direction: column; text-align: left; gap: 8px;
    background: var(--panel); color: var(--text); border: 1px solid var(--line);
    border-radius: 12px; padding: 10px; cursor: pointer; font: inherit; width: 100%;
  }
  .card:hover { border-color: var(--teal); background: var(--panel-2); }
  .thumb { aspect-ratio: 3 / 2; width: 100%; border-radius: 8px; background: #35312c; overflow: hidden; display: flex; align-items: center; justify-content: center; }
  .thumb img { width: 100%; height: 100%; object-fit: cover; display: block; }
  .thumb .missing { padding: 16px; text-align: center; color: var(--muted); border: 2px dashed var(--line); border-radius: 8px; width: 100%; height: 100%; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 6px; }
  .card h2 { font-size: 19px; line-height: 1.3; margin: 4px 2px 0; }
  .meta { display: flex; flex-wrap: wrap; gap: 6px; align-items: center; margin: 0 2px 4px; font-size: 15px; color: var(--muted); }
  .tag { display: inline-block; padding: 2px 9px; border-radius: 999px; border: 1px solid var(--line); font-size: 14px; color: var(--text); }
  .tag.ready { border-color: var(--ok); color: var(--ok); }
  .tag.planned { border-color: var(--warn); color: var(--warn); }
  .tag.qa-minor { border-color: var(--warn); color: var(--warn); }
  .tag.qa-ok { border-color: var(--ok); color: var(--ok); }
  .tag.qa-none { border-color: var(--line); color: var(--muted); }
  .idline { font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-size: 14px; color: var(--muted); margin: 0 2px 4px; }
  footer { padding: 20px clamp(16px, 4vw, 40px) 40px; color: var(--muted); border-top: 1px solid var(--line); font-size: 16px; }
  dialog#viewer {
    width: min(1200px, 96vw); max-height: 94vh; padding: 0; border: 1px solid var(--line);
    border-radius: 14px; background: var(--panel); color: var(--text); overflow: hidden;
  }
  dialog#viewer::backdrop { background: rgba(0, 0, 0, 0.72); }
  .viewer-inner { display: flex; flex-direction: column; max-height: 94vh; }
  .viewer-head { display: flex; flex-wrap: wrap; gap: 10px; align-items: center; justify-content: space-between; padding: 12px 16px; border-bottom: 1px solid var(--line); }
  .viewer-head h2 { margin: 0; font-size: 22px; line-height: 1.25; }
  .viewer-body { overflow: auto; padding: 16px; display: grid; gap: 16px; grid-template-columns: minmax(0, 1fr); }
  @media (min-width: 1000px) { .viewer-body { grid-template-columns: minmax(0, 2fr) minmax(260px, 1fr); align-items: start; } }
  .viewer-img { background: #35312c; border-radius: 10px; overflow: hidden; display: flex; align-items: center; justify-content: center; min-height: 220px; }
  .viewer-img img { width: 100%; height: auto; display: block; }
  .viewer-img .missing { padding: 40px 20px; text-align: center; color: var(--muted); }
  .info { display: grid; gap: 10px; align-content: start; }
  .info dl { margin: 0; display: grid; grid-template-columns: auto 1fr; gap: 6px 12px; }
  .info dt { color: var(--muted); }
  .info dd { margin: 0; overflow-wrap: anywhere; }
  .info p { margin: 0; }
  .viewer-foot { display: flex; flex-wrap: wrap; gap: 10px; justify-content: space-between; padding: 12px 16px; border-top: 1px solid var(--line); }
  .viewer-foot .navs { display: flex; gap: 10px; }
  button.nav { border-radius: 8px; }
  button:disabled { opacity: 0.5; cursor: not-allowed; }
  .sr-only { position: absolute; width: 1px; height: 1px; padding: 0; margin: -1px; overflow: hidden; clip: rect(0 0 0 0); white-space: nowrap; border: 0; }
  .empty { padding: 40px 0; color: var(--muted); }
</style>
</head>
<body>
<header class="top">
  <h1>Rogersville: After the Quiet — Concept Art</h1>
  <p class="sub">One model sheet per model, shown from several angles for 3D modelling. Select a card to open the full sheet and its build notes.</p>
</header>
<div class="controls">
  <div class="field">
    <label for="q">Search by name, id, brief or game source</label>
    <input type="search" id="q" autocomplete="off" spellcheck="false" placeholder="e.g. barn, raider, VEH.pickup">
  </div>
  <div class="filters" role="group" aria-label="Filter by category">
    <button class="pill" type="button" data-cat="all" aria-pressed="true">All</button>
    <button class="pill" type="button" data-cat="characters" aria-pressed="false">Characters</button>
    <button class="pill" type="button" data-cat="vehicles" aria-pressed="false">Vehicles</button>
    <button class="pill" type="button" data-cat="items" aria-pressed="false">Items</button>
    <button class="pill" type="button" data-cat="buildings" aria-pressed="false">Buildings</button>
  </div>
  <button class="ghost" type="button" id="togglePlanned" aria-pressed="true">Show planned sheets</button>
</div>
<p class="status-line" id="count" role="status" aria-live="polite"></p>
<main>
  <div class="grid" id="grid"></div>
  <p class="empty" id="empty" hidden>No sheet matches this search. Clear the search or pick another category.</p>
</main>
<dialog id="viewer" aria-labelledby="viewerTitle">
  <div class="viewer-inner">
    <div class="viewer-head">
      <h2 id="viewerTitle">Sheet</h2>
      <button class="ghost" type="button" id="closeBtn">Close</button>
    </div>
    <div class="viewer-body">
      <div class="viewer-img" id="viewerImg"></div>
      <div class="info" id="viewerInfo"></div>
    </div>
    <div class="viewer-foot">
      <span class="meta" id="viewerPos"></span>
      <div class="navs">
        <button class="nav" type="button" id="prevBtn">Previous</button>
        <button class="nav" type="button" id="nextBtn">Next</button>
      </div>
    </div>
  </div>
</dialog>
<footer>
  <p>66 of 81 sheets are complete. Sheets marked <span class="tag planned">Planned</span> are not finished yet. Every sheet is 1248×832 JPEG. Views are read left to right, or row by row when a sheet uses a 2-row grid. See <code>README.md</code>, <code>STYLE_GUIDE.md</code> and <code>asset_manifest.json</code> for build notes and checks.</p>
</footer>
<script>
const DATA = __DATA__;
const CATEGORY_LABEL = {characters: "Characters", vehicles: "Vehicles", items: "Items", buildings: "Buildings"};
const state = {q: "", cat: "all", showPlanned: true, list: []};
const grid = document.getElementById("grid");
const empty = document.getElementById("empty");
const count = document.getElementById("count");
const dialog = document.getElementById("viewer");
const viewerImg = document.getElementById("viewerImg");
const viewerInfo = document.getElementById("viewerInfo");
const viewerPos = document.getElementById("viewerPos");
let current = -1;

function relPath(file) { return file.replace(/^concept_art\//, ""); }

function make(tag, cls, text) {
  const el = document.createElement(tag);
  if (cls) el.className = cls;
  if (text !== undefined) el.textContent = text;
  return el;
}

function statusTags(m) {
  const wrap = document.createDocumentFragment();
  wrap.appendChild(make("span", "tag " + (m.complete ? "ready" : "planned"), m.complete ? "Sheet ready" : "Planned"));
  const qa = m.qa ? m.qa.status : "";
  if (qa === "ok") wrap.appendChild(make("span", "tag qa-ok", "Reviewed: OK"));
  else if (qa === "minor-issues") wrap.appendChild(make("span", "tag qa-minor", "Reviewed: minor notes"));
  else if (qa) wrap.appendChild(make("span", "tag qa-minor", "Reviewed: " + qa));
  else wrap.appendChild(make("span", "tag qa-none", "No review note yet"));
  return wrap;
}

function buildThumb(m) {
  const box = make("div", "thumb");
  if (m.complete) {
    const img = document.createElement("img");
    img.loading = "lazy";
    img.decoding = "async";
    img.width = 1248; img.height = 832;
    img.alt = m.name + " concept sheet";
    img.src = relPath(m.file);
    img.addEventListener("error", () => {
      box.textContent = "";
      box.appendChild(make("div", "missing", "Sheet file could not be loaded."));
    });
    box.appendChild(img);
  } else {
    const miss = make("div", "missing");
    miss.appendChild(make("strong", "", "Not drawn yet"));
    miss.appendChild(make("span", "", "Planned sheet"));
    box.appendChild(miss);
  }
  return box;
}

function render() {
  const q = state.q.trim().toLowerCase();
  state.list = DATA.filter(m => {
    if (state.cat !== "all" && m.category !== state.cat) return false;
    if (!state.showPlanned && !m.complete) return false;
    if (!q) return true;
    return (m.name + " " + m.id + " " + m.brief + " " + m.source + " " + m.category).toLowerCase().includes(q);
  });
  grid.textContent = "";
  const frag = document.createDocumentFragment();
  state.list.forEach((m, i) => {
    const card = make("button", "card");
    card.type = "button";
    card.setAttribute("aria-label", m.name + ", " + CATEGORY_LABEL[m.category] + (m.complete ? ", sheet ready" : ", planned") + ". Open sheet.");
    card.appendChild(buildThumb(m));
    card.appendChild(make("h2", "", m.name));
    const meta = make("div", "meta");
    meta.appendChild(make("span", "tag", CATEGORY_LABEL[m.category]));
    meta.appendChild(statusTags(m));
    card.appendChild(meta);
    card.appendChild(make("p", "idline", m.id + " · " + m.file));
    card.addEventListener("click", () => openViewer(i));
    frag.appendChild(card);
  });
  grid.appendChild(frag);
  empty.hidden = state.list.length !== 0;
  const ready = state.list.filter(m => m.complete).length;
  count.textContent = "Showing " + state.list.length + " model" + (state.list.length === 1 ? "" : "s") + " (" + ready + " with a finished sheet).";
}

function fillInfo(m) {
  viewerInfo.textContent = "";
  const tags = make("div", "meta");
  tags.appendChild(make("span", "tag", CATEGORY_LABEL[m.category]));
  tags.appendChild(statusTags(m));
  viewerInfo.appendChild(tags);
  viewerInfo.appendChild(make("p", "", m.brief));
  const dl = make("dl");
  const rows = [
    ["Id", m.id],
    ["Size", m.size],
    ["Views (left to right)", m.views.join(", ")],
    ["Game status", m.gameStatus],
    ["Game source", m.source],
    ["File", m.file],
    ["QA note", m.qa && m.qa.note ? m.qa.status + ": " + m.qa.note : "No review note yet (file checks only)."]
  ];
  rows.forEach(([k, v]) => { dl.appendChild(make("dt", "", k)); dl.appendChild(make("dd", "", v || "—")); });
  viewerInfo.appendChild(dl);
}

function openViewer(i) {
  current = i;
  const m = state.list[i];
  document.getElementById("viewerTitle").textContent = m.name;
  viewerImg.textContent = "";
  if (m.complete) {
    const img = document.createElement("img");
    img.src = relPath(m.file);
    img.alt = m.name + " concept sheet with several views";
    img.width = 1248; img.height = 832;
    img.addEventListener("error", () => {
      viewerImg.textContent = "";
      viewerImg.appendChild(make("div", "missing", "Sheet file could not be loaded: " + m.file));
    });
    viewerImg.appendChild(img);
  } else {
    viewerImg.appendChild(make("div", "missing", "This sheet is planned but not drawn yet."));
  }
  fillInfo(m);
  viewerPos.textContent = "Sheet " + (i + 1) + " of " + state.list.length;
  document.getElementById("prevBtn").disabled = i <= 0;
  document.getElementById("nextBtn").disabled = i >= state.list.length - 1;
  if (!dialog.open) dialog.showModal();
  document.querySelector(".viewer-body").scrollTop = 0;
}

function step(delta) {
  const next = current + delta;
  if (next >= 0 && next < state.list.length) openViewer(next);
}

document.getElementById("q").addEventListener("input", e => { state.q = e.target.value; render(); });
document.querySelectorAll("button.pill").forEach(btn => {
  btn.addEventListener("click", () => {
    state.cat = btn.dataset.cat;
    document.querySelectorAll("button.pill").forEach(b => b.setAttribute("aria-pressed", b === btn ? "true" : "false"));
    render();
  });
});
const toggle = document.getElementById("togglePlanned");
toggle.addEventListener("click", () => {
  state.showPlanned = !state.showPlanned;
  toggle.setAttribute("aria-pressed", state.showPlanned ? "true" : "false");
  toggle.textContent = state.showPlanned ? "Show planned sheets" : "Planned sheets hidden";
  render();
});
document.getElementById("closeBtn").addEventListener("click", () => dialog.close());
document.getElementById("prevBtn").addEventListener("click", () => step(-1));
document.getElementById("nextBtn").addEventListener("click", () => step(1));
dialog.addEventListener("click", e => { if (e.target === dialog) dialog.close(); });
dialog.addEventListener("keydown", e => {
  if (e.key === "ArrowLeft") { e.preventDefault(); step(-1); }
  if (e.key === "ArrowRight") { e.preventDefault(); step(1); }
});
dialog.addEventListener("close", () => {
  const cards = grid.querySelectorAll("button.card");
  if (current >= 0 && cards[current]) cards[current].focus();
});
render();
</script>
</body>
</html>
"""


def main() -> int:
    data = json.loads((PACK / "models.json").read_text(encoding="utf-8"))
    qa = load_qa()
    models = []
    for m in data["models"]:
        exists = (REPO / m["file"]).is_file()
        q = qa.get(m["id"])
        models.append({
            "id": m["id"], "name": m["name"], "category": m["category"], "file": m["file"],
            "size": m["size"], "views": m["views"], "brief": m["brief"], "source": m["source"],
            "gameStatus": m.get("status", ""), "complete": exists,
            "qa": q,
        })
    payload = json.dumps(models, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    html = TEMPLATE.replace("__DATA__", payload)
    out = PACK / "gallery.html"
    out.write_text(html, encoding="utf-8")
    done = sum(1 for m in models if m["complete"])
    print(f"wrote {out.relative_to(REPO)}: {len(models)} models, {done} complete, {out.stat().st_size} bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
