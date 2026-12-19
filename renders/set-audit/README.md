# Set audit renders - base `42ee02f9`

Lineup contact sheets for the 91-model set plus the 7 `item-*` pickups on base
`42ee02f9909594985185e49d99865679cbdc3809`. Companion to
[`docs/set-audit.md`](../../docs/set-audit.md).

| File | Contents |
|---|---|
| `buildings-{day,night}.png` | 16 buildings rebuilt against ref sheets |
| `props-{day,night}.png` | 9 props / placeables (7 `prop-*` + `garden-plot` + `workbench-crafting`) |
| `raiders-{day,night}.png` | 3 night raiders, one row, true relative scale |
| `stock-buildings-{day,night}.png` | 21 other buildings (16 ink-and-paint stock + 5 old builds) |
| `riders-{day,night}.png` | 5 riders + `hollow-swarm`, one row, true relative scale |
| `base-{day,night}.png` | 11 base pieces |
| `base-kit-{day,night}.png` | 4 base house kit pieces (old builds) |
| `vehicles-{day,night}.png` | 12 vehicles (11 old builds + `police-cruiser`) |
| `loot-{day,night}.png` | 5 loot containers (old builds) |
| `old-props-{day,night}.png` | 4 entrance props (old builds) |
| `items-{day,night}.png` | 7 `item-*` pickups (outside the 91) |

Method: every sheet is a 390 px wide PNG at phone scale. Each render loads the
real `models/<id>/<id>.glb` from the repo tree in three.js r169 + GLTFLoader
(`../../web/`, vendored), places the camera 3/4 front-left and lights the model
with the in-game grade from `web/visual_grade.js`:

- **Day = Noon**: sun `#ffd2a0` 3.25, hemi `#aeb8b8` / `#6f6758` 0.48, sky
  `#d8cdb2`, exposure 0.94.
- **Night = Night**: sun `#b4c6da` 1.74, hemi `#6d8098` / `#47545f` 1.26, sky
  `#10202f`, exposure 0.97.
- ACESFilmic tone mapping as in `web/game.js`; ground `#6b6055`.
- The sun key is placed front-left-high so the sheet reads the front face of
  each asset. The world post stack (saturation, vignette, bloom, grain, fog)
  is not applied.
- Rigged characters play the `Idle` clip at t = 0.2 s.

`harness.html` + `sheets.json` reproduce every sheet: serve the repo root over
HTTP, open `renders/set-audit/harness.html`, then run
`window.__render("buildings", "buildings")` (the first argument is the output
name, the second a group key from `sheets.json`); each call returns and saves
`<name>-day.png` and `<name>-night.png` through a local POST endpoint.
