# Layout audit — driveways, signs, parked cars

`layout_audit.py` (pure stdlib, deterministic) extends the 2026-12-16 town
layout audit. It reads `data/world/{roads,buildings,dressing}.json` and
reports, without modifying any data:

- **Driveways** — all 230 service roads + 978 derived dressing driveways.
  Each endpoint is checked against the nearest through-road centreline and
  building footprint; derived driveways also verify their declared
  building/road exist and measure the gap to each. Statuses: `connected`,
  `road_to_road`, `road_only`, `building_only`, `orphan`, each with a
  `_stub` suffix under 15 m.
- **Sign candidates** — street blades only where ≥2 *named* roads meet
  (shared vertex or segment crossing), names verbatim from `roads.json`;
  the 243 unnamed roads get no blade. Corner placement clears both
  centrelines (half-width + 1.2 m) and building footprints.
- **Parked-car candidates** — sparse (deterministic 1-in-16 thinning,
  ≥35 m pairwise), parallel to residential-class roads, ≥5 m from every
  driveway centreline (never blocking one), ≥3 m from building footprints
  (door/walkway proxy — the data has no door records), ≥12 m from junctions.

```powershell
python tools/layout_audit.py                  # summary counts
python tools/layout_audit.py --out-dir out    # layout_audit.json + driveways/signs/cars CSVs
python tools/layout_audit.py --check          # regression gates vs 2026-12-16 baselines
python -m pytest tools/test_layout_audit.py -q
```

Output is byte-deterministic for identical input (sorted, fixed rounding,
no timestamps). Candidates are proposals for `overrides.json`/dressing
records, not placements: ground seating still belongs to the
ground-authority slice, and render evidence outranks counts.
