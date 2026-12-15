# Quality checklist — the game against the standard web-app checklist

A plain-language pass over the usual quality terms, one row per term: what it
means for this game, what is in the repo now, and what is still open. Written
after a code review of `feat/rogersville-skate-world`; "checked" means there is
evidence in the tree, not that a phone test was run.

| Term | What it means here | Status and evidence | Still open |
|---|---|---|---|
| **UI** | What you see and tap: buttons, menus, layout, colours | Panels and HUD in `index.html` (title, pause, over, credits, `#pad`, `#use-btn`); the visual-polish stylesheet block; state colours from the trim atlas; reference shots in `shots/`. | — |
| **UX** | Obvious, fast, forgiving | Big touch pads (`button.pad` 54–70 px), pause/use 44–104 px, toasts name what happened, emotes resume first, the Use button now latches a search on a tap so a pickup needs no 1.2 s hold, and a failed search or build says why. | One-thumb play, control remapping (see `docs/coverage/SWARM3_20261214_controls.md`). |
| **Frontend / Backend** | Page vs server | Front end only, on purpose: static files on GitHub Pages, no server, no accounts, no network calls except the page's own files (`town.json`, `web/ground.bin`, GLBs). | — |
| **PWA** | Installs and opens offline | `manifest.webmanifest` (standalone, theme colour, 192/512 icons), `sw.js` (network-first service worker: fresh when online, last good copy when offline) registered fail-soft from `index.html`, `theme-color` + `apple-mobile-web-app-*` metas, `apple-touch-icon`, and `scripts/generate_app_icons.py` (stdlib PNG writer) that the Pages workflow runs into `_site`. | Cache storage quota is guarded but not reserved; iOS keeps the home-screen app's save data separate from Safari's. |
| **Responsive design** | Phone, tablet, desktop | Media queries at 520 px and 380 px, a short-phone pause layout, `100dvh` panels, safe-area insets, canvas resized to the window; `shots/ui_*_390.png` and `ui_title_1440.png`. | — |
| **Accessibility (a11y)** | Labels, contrast, targets, focus, motion | 44 px+ targets, `:focus-visible` outlines, `aria-pressed`/`aria-disabled` on the palette and rider picker, `aria-live` on the build hint and on `#toast`, `prefers-reduced-motion` blocks, a **Sound** button in the pause panel (was keyboard-only `M`), labelled icon buttons. | Viewport still sets `maximum-scale=1, user-scalable=no` with `touch-action:none` (pinch-zoom is the camera); some survival HUD labels are below 12 px (`SWARM3_20261214_access.md`). |
| **Onboarding** | First run without a manual | Title copy names the modes, the `#hint` line names the keys, survival opens with an intro card and a three-step objective chain (sign → strip → Town Hall) with hints and refusals that say why. | The first-search and first-build lessons are still thin (`SWARM3_20261214_onboarding.md`). |
| **Empty / error / loading states** | No data, failed, waiting | Boot shows "Building the town…" and the Blender map's progress; a window error handler writes the message into the HUD; a failed town load now says why and offers **Tap to retry**; save failures toast and the build palette marks unaffordable pieces. | — |
| **Performance** | Load time, smoothness, battery | FPS meter (unclamped EMA), auto quality governor, merged/instanced static meshes, meshopt GLB, a chunked build option (`tools/chunk_glb.py`); measurement notes in `docs/coverage/WEB_PERF.md` and the perf audits. | First load is still ~61 MB for full fidelity; a chunk-streamed world is a larger job. |
| **API** | How two programs talk | None needed: the only "API" is the page reading its own committed files; no third-party keys in the browser. | — |
| **State / storage** | Where data lives; can it be lost | All saves in `localStorage` (`rsw.best`, `rsw.rider`, `rsw.challenges`, `rsw.photo.v1`, `rsw.inventory.v1`, `rsw.survival.v1`, `rsw.base.v1`), every read/write guarded with try/catch, a `.bak` copy kept before overwrite; private-mode and quota failures leave the in-memory state intact. | Storage can still be evicted by the OS; no export/import screen yet. |
| **Testing** | Unit, e2e, smoke | 11 pytest files (`tests/`) cover the world data, projection, terrain, road mesh, kits, transports; browser harness pages in `web/*_test.html` (survival HUD, scavenge, base, objectives, instancing, visuals). | The browser harnesses are manual (not driven by CI). |
| **CI/CD** | Checks on every change, publish when they pass | `.github/workflows/pages.yml`: a `check` job (pytest + `node --check` on every browser module) runs on pushes **and pull requests**; `build` and `deploy` need it and never run on a PR. `town-data.yml` regenerates town data from source. | — |
| **Refactoring / tech debt** | Clean without changing behaviour | Data generation is split into `scripts/` + `src/rogersville_world/`; the browser game is modular (`web/*.js`) with the world and loft maths in testable modules. | `web/game.js` is still one ~7.9k-line module; splitting it is the main piece of debt. |

## What this pass changed

- `manifest.webmanifest`, `sw.js`, `scripts/generate_app_icons.py`: installable + offline.
- `index.html`: manifest/theme/apple metas, service-worker registration, `aria-live` toast, pause-panel Sound button.
- `web/game.js`: mute button wiring, boot-failure retry button.
- `.github/workflows/pages.yml`: `check` job before build/deploy, pull-request trigger, icons + manifest + worker staged.
