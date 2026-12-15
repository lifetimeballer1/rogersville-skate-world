# SWARM 20261214 — Lore & Text coverage

Repo (target): `C:\Users\Bubs\.gemini\antigravity\scratch\rogersville-skate-world`
Aspect: lore & text only. Light filename search only; no Blender/browser/servers, no code edits.
Naming rule applied throughout: original/parody names only, no real trademarks;
Google Street View is reference-only and its imagery is never shipped in game text or textures.

## Terms (as used below)

- **Diegetic text** — words that exist inside the fictional world (signs, notes, radio, ration cards), as opposed to HUD/UI overlay text.
- **Environmental storytelling** — story told by the placed state of the world (barricades, abandoned rooms, signs), not by dialogue or cutscenes.
- **Faction** — an organised group with its own goal, territory and values, distinct from other groups.
- **Stakes** — what the player concretely gains or loses from a choice or failure.
- **Tone** — the overall attitude/register of the writing and presentation (here: dry local humour, not grimdark, per the design doc).

## 1. File-search result: NOT FOUND

### Paths searched

Attempted first, tool permission denied (`external_directory`) on both glob and read:

- `C:\Users\Bubs\.gemini\antigravity\scratch\rogersville-skate-world\docs\**` (glob + `docs\SURVIVAL_DESIGN.md` read)

Searched the accessible copy of the same tree at
`C:\Users\Bubs\.config\opencode\midnight-manor\rogersville-world\`, filenames only:

- `...\rogersville-world\docs\**\*` patterns: `*[Ll]ore*`, `*[Bb]ible*`, `*[Ll]oot*`, `*LORE*`, `*LOOT*`, `*[Nn]arrative*`, `*[Ss]tory*` → all **no files found**
- `...\rogersville-world\docs\` directory listing (27 entries, incl. `coverage\`, `superpowers\`)
- `...\rogersville-world\docs\superpowers\**\*` → 2 files (skate-world design + plan, 2026-12-10), neither lore/loot
- `...\rogersville-world\docs\coverage\SWARM_*` → none (this report is the first)
- `...\rogersville-world\data\game\**\*` → exactly 2 files: `base_sites.json`, `base_pieces.json` (filenames only; contents not read)

### Verdict on the search

- **No lore bible and no loot-table file exists under a lore/loot/bible/narrative/story name** in `docs/**` or `data/game/**`. The owner's "added files of the same name" were **not found**. Caveat: the external repo path was permission-denied to tools, so this result is verified against the accessible copy above, not the external path itself — the orchestrator should re-check/sync the external tree.
- Closest existing surrogates (not read except where noted): the `SURVIVAL_*` docs in `docs/` root (`SURVIVAL_BALANCE.md`, `SURVIVAL_E2_SPEC.md`, `SURVIVAL_E3_SPEC.md`, `SURVIVAL_OVERLAP_AUDIT.md`, `SURVIVAL_PACING_AUDIT.md`, `SURVIVAL_PHASE_E_SPEC.md`, `SURVIVAL_SHELL_DESIGN.md`) and `docs\SURVIVAL_DESIGN.md`, which **was read** (story bits: §1 pitch, §3 economy/day loop, §4 loot sources, §5 POIs/factions/quests). It is self-declared "planning only" with open decisions undecided.

## 2. Verdict on current story hooks (SURVIVAL_DESIGN.md)

### The Hollow — mechanically clear, narratively undefined
- Hook: noise bar full → two Hollow spawn; 8–10 containers/zone, 2 s search, 25 m noise ring. Day table escalates "1 walker" (day 2) to threat 20 (day 10).
- Problem: §1 says threats are "people, hunger, night and the dark — not monsters," yet the Hollow are "the infected" with no cause, behaviour rules, or distinction from human raiders/wanderers. No codex entry, no warning bark text, no lore on why they gather at noise. Player-facing risk: they read as zombies while the doc promises people.
- Stakes are clear (noise → spawn); identity is not.

### Raids — good stakes, unattributed attackers
- Hook: first raid night 4, then every third night or on heat threshold; heat from noise decays 5/day; 3 raiders at the gate, steal 1 item/1.5 s if open; dawn report (damage, stolen, repair cost); day-8 raiders "demand a toll — bribe, avoid, or fight; they want loot, not bodies."
- Problem: raiders are never tied to a faction. Are they the Choir of the Shallows, unaffiliated, or Remnant toll-keepers? The dawn report and pre-night defence summary ("3 raiders, strength 90") are described but no actual report/banner text exists. Motivation text ("loot, not bodies") is the strongest tone line in the doc and should be canonised — pending owner sign-off.

### Day cycle — strongest hook, with one contradiction to resolve
- Hook: "two minutes of safe light"; dawn/noon/golden/dusk/night presets; collapse at 0:00 keeps 50% haul, −15 health; receive-only radio → day-10 Beacon choice (Ending A Signal / Ending B Homestead). Courier-on-a-skateboard is a memorable, original premise; the town as main character fits the tone.
- Contradictions/gaps: (a) pitch says 2:00 runs, but the built Day-1 slice is a 4:00 one-way ride and open decision #2 (one vs two runs/day) is undecided — all day-text counts depend on this; (b) the cause ("chemical fire upstream cuts highway and power") is one clause with no timeline, evacuation story, or radio content; (c) the collapse penalty and "wake at base" lose-states are written as mechanics, not yet as player-facing debrief text.

Overall: hooks are **promising scaffolding, not yet canon**. Names/places/factions/quests in §5 (15 POIs, 4 factions, 8 quests) are a solid original-name inventory, but every one is a one-line placeholder with no voice, history, or approval status.

## 3. Top 5 narrative gaps

1. **No canon lore bible.** Cause/timeline of "the Quiet," what the Hollow are and how they behave, faction histories/leaders/territory, protagonist identity (the courier is unnamed), and POI→in-game-name mapping are all undefined. §5 lists names; nothing rules on canon.
2. **No voice/dialogue rules.** No speaker list (survivors A–E are riders with perks, no names/personalities), no barks, no radio-fragment scripts for the receive-only radio, no samples of the promised dry local humour. Writers would be inventing voice per line.
3. **No loot tables as data.** §3 gives prices and §4 maps resource→business type in prose, but there is no per-POI/per-business table, no item display names/descriptions, no rarity/weight text. Item text must use original names only (real business names need the owner's written OK per repo rules) — unapproved candidates cannot ship.
4. **Faction stakes/interactions undefined.** Four factions and 8 quests exist, but no reputation thresholds, ally/hostile matrix, or quest givers; two naming collisions ("The Vault" is both a POI and a faction; raiders vs Choir vs Hollow overlap); endings require Homestead conditions (garden tier 2, walls tier 3, 3 survivors) with no epilogue text.
5. **No diegetic-text / environmental-storytelling inventory.** Built Day-1 text props (town sign, "BRIDGE OUT" board, quarantine barricade) have no neighbouring sign/note/poster/radio script list, so environmental storytelling is accidental. Any new sign text must be original wording (never copied signage/murals/logos) and Street View reference imagery must never ship — there is currently no approved text list to build from.

## 4. Prioritised slices needing NO new assets

### P0 — Small (text/data only, unblocks everything else)
- **S1. Lore-bible skeleton + name registry** in `docs/` (new file, owner-approved location): canon fields for the Quiet cause/timeline, Hollow rules, 4 factions, 15 POIs with original in-game names — all marked `TBD — owner` where undecided. No invented canon.
- **S2. Loot naming table (draft, flagged temporary):** original display names + one-line descriptions per resource (scrap, wood, food, water, meds, fuel, parts) from §3/§4 prices; mechanical numbers copied from the design doc only, nothing invented. Ship-gated on owner approval of loot tables.
- **S3. Day-cycle HUD text pass:** intro card, phase labels (Dawn→Night), collapse/debrief lines, objective strings — each line ≤120 chars, named placeholders (`{haul_kept}`, `{day}`).
- **S4. Raid text templates:** pre-night defence summary and dawn report strings with placeholders (`{raiders}`, `{items_stolen}`, `{repair_cost}`), using the "loot, not bodies" motivation line as flagged-draft canon.

### P1 — Medium (needs owner decisions, still no new assets)
- **M1. Hollow codex entry + noise-warning barks** (1 entry, 3–5 barks) — blocked on owner ruling on Hollow nature (infected people vs threat-from-people framing).
- **M2. Eight quest briefs expanded to objective/debrief text** using existing POIs/factions, with reputation `+`/`-` placeholders — blocked on faction matrix (gap 4).
- **M3. Receive-only radio fragments:** short diegetic transmissions per faction/POI for the existing objective/HUD system; the radio premise makes this text-only by design.
- **M4. Diegetic sign/note inventory:** table of in-world text to place on existing props (original wording only, no copied logos/murals, no Street View-derived textures).

### P2 — Large (still text-only, depends on P0/P1 canon)
- **L1. Ten-day campaign text arc:** day intro/debrief + night warnings keyed to the existing unlock/threat table; Ending A/B epilogues (Signal/Homestead).
- **L2. In-game journal/codex:** 15 POI + 4 faction + Hollow entries rewarding world insight, written once the lore bible exists.
- **L3. Localisation-ready string table:** all survival HUD/objective text extracted with named placeholders and length budgets.

Explicitly **not** proposed here: new models/actors, new sign textures, dialogue trees, interiors, or any use of reference imagery in shipped text — all excluded by repo rules and the design doc's own out-of-scope list.

## 5. Blocked on owner input

1. **Lore bible (not found — see §1):** cause and timeline of the Quiet; Hollow nature/rules; faction histories, leaders, territory and the raider/Choir/faction attribution; protagonist identity; whether the §5 POI/faction/quest names are canon or placeholders.
2. **Loot tables (not found — see §1):** per-POI/business contents, rarity, weights; confirmation of §3 prices; approval of every original item/business display name (real names only with written OK).
3. **Open design decisions that change text volume:** base site, day length (1×2:00 vs 2 runs; Day-1 4:00 exception), story weight (light vs 10-day campaign — recommended light), combat scope.
4. **Tone samples:** dry local humour is stated but no approved lines exist; owner should approve 3–5 sample lines (intro card, dawn report, Hollow bark) before mass drafting.
5. **External-repo verification:** re-check the permission-denied path
   `C:\Users\Bubs\.gemini\antigravity\scratch\rogersville-skate-world\docs\` and `\data\game\`
   for lore/loot files, since this search verified the accessible copy only.

## Skipped / risks

- Skipped: reading file contents beyond `SURVIVAL_DESIGN.md` (filenames-only scope); no code, Blender, or browser work.
- Risk: if the external repo tree differs from the accessible copy searched, the NOT FOUND verdict must be re-run there before owner is told the files are missing.
