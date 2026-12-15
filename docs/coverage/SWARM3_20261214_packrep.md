# SWARM3 — Pack reproducibility audit: is gltfpack output deterministic? (2026-12-14)

Scope: read-only audit via junction `rogersville-world` only, game HEAD
`93fc92e` (verified `git rev-parse --short HEAD` + `git log --oneline -3`).
**No gltfpack, Blender, or build was run** (per lane instruction); the
double-pack proof below is specified, not executed. Sibling context:
`SWARM3_20261214_trio.md` (hash-manifest spec: `pack.flags`, `tools.gltfpack`,
`derived_from`), `SWARM3_20261214_pipeline.md`, `REBUILD_RUNBOOK.md`.

## Verdict

**CONDITIONAL PASS on algorithm design; FAIL on repo evidence/pinning —
overall: UNPROVEN, do not claim byte-reproducibility yet.**

Expected answer to the headline question: *yes, probably* — given byte-identical
plain input + identical flags + identical gltfpack binary version, meshopt
packing is a pure bytes→bytes transform (deterministic vertex/index codecs,
quantization derived from input bounds+settings, no clock/RNG field in the GLB
container), so byte-for-byte identity is the design expectation. But this repo
today cannot claim it, because none of the three preconditions is pinned or
recorded:

1. **Binary unpinned**: pipeline calls whatever sits at
   `%TEMP%\opencode\gltfpack.exe` (`REBUILD_RUNBOOK.md:51,129-130`); preflight
   is existence-only (`REBUILD_RUNBOOK.md:51`, `REBUILD4_QA_CHECKLIST.md:21-23`).
   No version string, no exe sha256, no download URL/checksum anywhere in
   pipeline scripts/runbook. The only version assertion in-repo is a prototype
   doc (`PERF_MERGE_PROTO.md:33`: "v1.3"), not an enforced pin.
2. **Flags drift across docs** (see §Flag audit): canonical
   `-c -vpf -vtf -kn -km` vs `-cc` prototype trials vs `-kn -km`-only perf doc.
   Same input + same binary + *different* flags ⇒ different bytes, by design.
3. **No hash is recorded or checked**: `tools/build_manifest.py` and
   `web/build_manifest.json` do not exist (spec-only, trio `:106-110`);
   `tools/verify_rebuild.py` checks counts/size/`EXT_meshopt_compression`
   presence only (`:112-122,119`); grep `sha256|hashlib` over `tools/` = 0 hits.
   No double-pack test exists anywhere.

Consequence for the trio lane: when the manifest lands, a routine boss rebuild
that replaces/updates the TEMP binary can rotate `packed_glb`'s hash with **zero
world change**, and the rotation commit diff (hash-only by design, trio
`:133-139`) cannot distinguish that noise from a real derivation change. The
manifest fields trio already specifies (`pack.flags` trio `:131-132,152`,
`tools.gltfpack` `:129-131`, per-file `derived_from.sha256` `:114-124`) are
exactly the right fields — but the example records `"gltfpack": "unknown"`
(trio `:149`), which would leave the most likely noise source unrecorded.
**Pin the binary first; then let hashes rotate only for input/flag/version
events that are named in the same commit.**

Measured this pass (read-only `Get-FileHash`, coexisting local files;
correspondence *unverified* — which is itself the finding):

- Packed `assets/imported/rogersville_blender.glb`: 41,255,320 B,
  sha256 `226cf58e6b9458574532134a0df0da07f6004ad3d3fb4bfde3872a853fdeee02`
  (size matches trio `:100-102`).
- Merged plain `rogersville_skate_world_merged.glb`: 688,530,520 B,
  sha256 `9cfbad0cf5bc3a1c759cb872b9d97af839815a7ea8169f9844dbcb7e4505bb8d`.
  Whether shipped packed derives from *this* merged file is not recorded
  anywhere — `game.js:2410-2413` prose (per trio `:79-82`) even names the
  wrong (pre-merge) intermediate.

## Glossary (6)

- **Deterministic build (pack-stage)** — same plain-GLB bytes + same flags +
  same gltfpack binary ⇒ same packed bytes. Scoped to the pack stage only;
  says nothing about Blender→plain stability upstream.
- **Byte-for-byte reproducibility** — end-to-end: same source world in,
  identical packed bytes out, on any machine/run. Stronger claim; needs
  every stage (Blender export, chunk, prune, merge, pack) stable, not just pack.
- **Provenance (pack)** — per packed file: input (`derived_from` path+sha256),
  exact flags string, tool version (+ ideally binary sha256). The trio
  manifest's pack fields, made mandatory for `packed_glb`.
- **Toolchain pin** — a recorded, checked constant (version string and/or exe
  sha256) the pipeline asserts before packing; mismatch stops the run instead
  of silently packing with a new tool.
- **Double-pack proof** — packing the same plain input twice (scratch outputs)
  and sha256-comparing; the only direct evidence for pack-stage determinism.
- **Hash rotation** — rewriting manifest hashes in the same commit as a trio
  change (trio Glossary). Reproducibility determines whether rotation means
  "world changed / tool changed" (signal) or "ran again" (noise).

## Pipeline audit (file:line, HEAD `93fc92e`)

Canonical pack path (boss slot, manual):

| Stage | Evidence | Reproducibility-relevant fact |
|---|---|---|
| Chunk | `REBUILD_RUNBOOK.md:98-100`; `tools/chunk_glb.py:501` compact `json.dumps(separators=...)` | Order-preserving JSON write; no timestamp/hash recorded |
| Prune | `REBUILD_RUNBOOK.md:101-103`; `tools/prune_glb.py:13-26,34-41` reachability walk, `sorted(seen)`/`sorted(refed)` remaps, default `json.dumps` | Explicitly sorted remaps ⇒ stable given same input; BIN kept verbatim (`:43-46`) |
| Merge | `REBUILD_RUNBOOK.md:104-107`; `tools/merge_chunks.py:5` flags in docstring, `:23-26` plain-only refusal, `:363` `sorted(reach)`, `:461` sorted sig, `:694` `sorted(groups.items())`, `:743` compact dumps | Group/node iteration sorted ⇒ stable given same input; refuses packed/quantized input (`:261-263` per grep audit) |
| **Pack** | `REBUILD_RUNBOOK.md:126-131` `gltfpack -i …_merged.glb -o assets/imported/rogersville_blender.glb -c -vpf -vtf -kn -km`; preflight `:50-51` | **The audit subject. Binary from `$env:TEMP\opencode\` (`:51,129`), existence-only check; no `-v`, no hash, no version output captured** |
| Verify | `REBUILD_RUNBOOK.md:133-145`; `tools/verify_rebuild.py:4-18,112-137,350` | Packed check = nodes/meshes>0 + `EXT_meshopt_compression` present (`:119-122`). No sha, no flags, no version, no re-pack comparison. Exit nonzero on FAIL (`:17,350`) |
| Deploy | `.github/workflows/pages.yml:27-28,41` | CI never packs: exports town data, copies `assets/imported/*.glb` verbatim (`:41`), `web/` wholesale (`:33`). No toolchain for gltfpack in any workflow (grep `.github/` `gltfpack` = 0) |
| Live check | `REBUILD_RUNBOOK.md:167-170` MD5 local-vs-live spot-check | Post-deploy identity check exists (MD5); pre-pack reproducibility check does not |

Upstream plain-stage verdict (secondary): chunk/prune/merge *look* engineered
for stability (sorted remaps/groups, fixed separators, triangle-conservation
asserts — `merge_chunks.py:25-26`, runbook `:109-111`). Blender export before
them is out of this lane's scope and unpinned in effect: plain GLB + `.blend`
are gitignored (`.gitignore:9-10,35-36`), so CI structurally cannot re-derive
or byte-compare the plain input. **Pack determinism ≠ pipeline
reproducibility** — even a perfect pack stage inherits any Blender-export
nondeterminism (object/JSON ordering, float serialization) upstream.

Runtime/decoder side: game decodes via vendored three r169 +
`MeshoptDecoder` (`web/game.js:2340-2342`); decoder module is meshoptimizer
1.3 (`web/examples/jsm/libs/meshoptimizer/meshoptimizer_decoder.module.js:5`).
Decoder version is pinned by vendoring; encoder (gltfpack) version is not —
the asymmetry matters if a future gltfpack emits a newer
`EXT_meshopt_compression` variant the 1.3 decoder rejects or mis-decodes.

### Flag audit — settings stability is a docs problem, not a codec problem

- Canonical (runbook, verified against `gltfpack -h` per runbook `:26-32`):
  `-c` compressed, `-vpf` float positions, `-vtf` float texcoords, `-kn` keep
  named nodes, `-km` keep named materials/meshes (`REBUILD_RUNBOOK.md:28-30,129-130`).
  `-vpf`/`-vtf` deliberately *disable* position/texcoord quantization — good
  for stability (fewer float-boundary-sensitive decisions) and fidelity.
- Drift 1: `WEB_PERF.md:179-180` documents a pack as "`gltfpack -kn -km`"
  only — missing `-c -vpf -vtf`; a reader reproducing from that doc packs a
  different (quantized, uncompressed?) file and concludes "non-deterministic".
- Drift 2: `PERF_MERGE_PROTO.md:33-34,75-78,110-113` prototype packs used
  default `-cc`; runbook `:31-32` explicitly warns not to reuse its byte
  counts. ~5 MB on the t12 subset alone from flag choice (`:111-112`).
- Drift 3 (classes, not lines): `merge_chunks.py:5` hardcodes the canonical
  string in a docstring — a third copy that can rot independently.
- No code defines the flags once: grep `gltfpack` in `scripts/` = 0 hits;
  the only executable occurrence is the runbook copy-paste block. Trio's
  `pack.flags` (trio `:152`) would record whichever string was *typed*;
  nothing yet ensures the typed string is the canonical one.

Everything else meshopt decides internally (vertex filter selection, index
codec, remaining attribute quantization — normals/tangents/colors, dedup
under `-kn`/`-km`) is a function of (input bytes, flags, gltfpack/meshopt
version). That is precisely why version pinning, not flag archaeology, is the
load-bearing fix: **within one binary version, settings are stable by
construction; across versions they are not guaranteed stable at all** — a
meshopt release can legitimately change encoded bytes (better filter choice,
different dedup) while decoding to the same geometry.

### Version-pinning audit — currently zero

| Surface | Finding |
|---|---|
| Runbook preflight | `Test-Path "$env:TEMP\opencode\gltfpack.exe"` only (`REBUILD_RUNBOOK.md:51`); QA checklist same (`REBUILD4_QA_CHECKLIST.md:21`). No `--version`, no `Get-FileHash`, no expected value to compare |
| Binary location | `$env:TEMP\opencode\` — mutable, OS-cleanable, shared scratch; replacement/redownload is silent and unrecorded |
| Repo config | `pyproject.toml:1-8` declares no dependencies at all (no numpy pin either, though `merge_chunks.py:57` imports it); workflows pin only Python 3.12 (`pages.yml:24-26`) and never install gltfpack |
| Version mentions | Only `PERF_MERGE_PROTO.md:33` "v1.3" (prototype, unenforced). Trio example: `"gltfpack": "unknown"` (trio `:149`) under a strings-only/no-abs-path rule (`:129-131`) |
| Verify | `verify_rebuild.py` probes nothing about the tool (`:4-18` header lists no tool check) |

### Hash-rotation implications (trio lane)

- Trio rotation churn is expected per rebuild (trio `:213-215`). With a pinned
  binary + proven determinism, every rotation is attributable: input sha
  changed (`derived_from`), or flags changed (`pack.flags`), or version
  changed (`tools.gltfpack`) — reviewable in the diff.
- Without pinning/proof, rotations are unattributable noise: reviewers learn
  to ignore hash churn, which defeats the manifest's purpose (trio Risk 2:
  "forgot to re-hash" must stay loud; "hash changed, nobody knows why" becomes
  the new quiet failure).
- A version bump is a *legitimate* rotation only if treated as one: same
  commit records new version + new hash, `verify_rebuild` passes, and a
  semantic-equivalence spot-check (counts/bbox/tris + spawn render) confirms
  the new encoding decodes to the same world (see proof bar 4). Same-size,
  different-bytes version bumps are exactly the case size/count checks
  (`verify_rebuild.py:119-122`) cannot catch.
- Rollback (runbook `:173-177`) restores packed+manifest together (trio
  `:210-212`); reproducibility adds nothing there — but *re*-packing during a
  later rebuild must reproduce the rolled-back hash if input/tool are
  unchanged, or rollback baselines become meaningless.

## Top 5 reproducibility risks

1. **Unpinned TEMP binary (critical).** Any gltfpack replacement in
   `%TEMP%\opencode\` silently changes packed bytes for identical input;
   undetectable today (no version/hash recorded, verify doesn't probe).
   Also a decoder-compat risk against the vendored meshoptimizer 1.3 decoder
   (`meshoptimizer_decoder.module.js:5` vs `game.js:2341`).
2. **Determinism asserted by assumption, never measured.** No double-pack,
   no golden hash, no test. If this binary/platform *is* nondeterministic
   (e.g. any iteration-order or float-path sensitivity in this build), every
   rebuild rotates the trio hash spuriously and the manifest's signal value
   collapses on day one. Cheap to settle (proof bar 0); currently unsettled.
3. **Flag-string drift across three docs + one docstring.** `-cc` trials,
   `-kn -km`-only perf doc, canonical superset, `merge_chunks.py:5` copy.
   Reproductions from the wrong doc will "prove" nondeterminism that is
   actually settings difference; and `pack.flags` records what was typed,
   not what should have been typed.
4. **Plain-input byte stability upstream is unproven and CI-invisible.**
   Blender-exported plain GLB is gitignored (`.gitignore:9-10,35-36`); pack
   determinism given *same plain bytes* does not give end-to-end
   reproducibility if Blender emits differently-ordered JSON/floats per run.
   Chunk/prune/merge sorting (`prune_glb.py:24,34`; `merge_chunks.py:363,694`)
   mitigates ordering below Blender, nothing mitigates Blender itself here.
5. **Version/settings changes can alter decoded geometry at constant size.**
   Quantization/filter/dedup changes decode slightly differently; verify
   checks counts/size/ext presence only (`verify_rebuild.py:119-122`), so a
   tool bump could ship a subtly different world (positions are float via
   `-vpf`, but normals/tangents/colors are still processed) with all gates
   green. Hash rotation must be paired with a semantic-equivalence check.

## Slices

**S — pin + prove (boss slot, hours; do with trio S1):**
1. Runbook step 0: capture `gltfpack` version output (probe syntax per its
   `-h`, recorded at proof time) and `Get-FileHash` sha256 of the exe; add a
   one-line expected-pin constant to the runbook; preflight **fails loud** on
   mismatch/`unknown` instead of `Test-Path`-only. (Promotion path: copy the
   pinned exe out of TEMP to a stable tools path; TEMP residence is itself
   Risk 1's enabler.)
2. Runbook step 6 becomes double-pack: pack to scratch A and B, sha256+bytes
   compare (proof bar 0), only then copy A over the shipped path. Script the
   three lines in the runbook; no new tool yet.
3. Trio manifest (when S1 lands): for `packed_glb`, `tools.gltfpack` must be
   the probed version string — `"unknown"` ⇒ `--write` fails for this file
   (tightening trio `:129-131`); add `tools.gltfpack_sha256` as an ignored-by-
   v1-readers extension field (trio `:136-137` permits unknown fields);
   `pack.flags` written from the runbook constant, not retyped.

**M — single entrypoint (one focused pass):**
4. `tools/pack_world.py` (new, small): holds the canonical flags once,
   asserts version+exe-hash pin, double-packs, prints input/output sha256+bytes,
   refuses to overwrite on mismatch. Runbook step 6 and `merge_chunks.py:5`
   docstring both cite it; the three doc copies stop being load-bearing.
5. `verify_rebuild.py` check (g) pack-provenance: manifest `pack.flags` ==
   canonical; probed version+exe-hash == manifest (local boss box only);
   `derived_from` input sha == on-disk merged plain sha (joins trio check (f)).

**L — structural (with trio L1 / pipeline L8):**
6. CI re-derives the pack from pinned gltfpack (checksum-pinned download or
   container digest) once the plain merged GLB is a CI-available input;
   manifest becomes pure output. Until plain GLB is committed/derivable in
   CI, L stays boss-box-only by necessity, not by choice.
7. End-to-end two-clean-rebuild byte comparison (pipeline proof bar 1,
   `SWARM3_20261214_pipeline.md:213-217`) extended through pack: catches
   Blender-stage nondeterminism that pack-stage proof cannot see.

## Proof bar (specified, NOT run in this lane)

0. **Double-pack (the headline proof; boss box, scratch outputs only).**
   Record: plain input sha256+bytes, exe sha256, probed version string,
   exact flags, OS. Run the canonical command
   (`REBUILD_RUNBOOK.md:129-130`) twice → scratch `packA.glb`, `packB.glb`
   (different output *paths*). Pass: sha256+bytes identical A==B. If the
   coexisting on-disk merged plain (`9cfbad0c…`, 688,530,520 B) hashes as
   `derived_from`, also compare A vs shipped packed
   (`226cf58e…`, 41,255,320 B): identical ⇒ shipped pack is exactly
   reproduced today; different ⇒ record first-diff offset and diff the JSON
   chunks (key order/content) vs BIN region — JSON-only diff ⇒ ordering
   issue; BIN-only diff ⇒ codec/settings issue. Failure of A==B stops S3
   here and reopens the verdict as FAIL (nondeterministic pack).
1. **Path/name independence.** Copy plain input under a different filename/
   directory, pack once more: hash == A. Proves no path/timestamp embedding.
2. **No-change rotation drill (needs trio S1).** Re-pack unchanged plain →
   `--write` twice → manifest byte-identical and `git status` clean (extends
   trio proof 0, trio `:358-362`, from writer to packer). Any spurious
   rotation = FAIL.
   Changed-plain drill: one deliberate geometry change → hash rotates once,
   commit carries manifest+`derived_from` together.
3. **Version-sensitivity drill (only if a second gltfpack exists; scratch).**
   Pack same plain with other version: hash *may* differ — pass condition is
   not identity but attribution: manifest records the new version in the
   rotation commit and proof 4 passes. Unexplained difference = FAIL.
4. **Semantic equivalence on any version-caused rotation.**
   `verify_rebuild.py` all-PASS at boss flags (runbook `:140-145` baseline
   caveat applies), decoded node/mesh/tri counts and world bbox equal to the
   prior pack within float tolerance, spawn-view render spot-check vs prior
   pack. Bytes may differ; decoded world must not (beyond quantization eps).
5. **Live identity (supporting).** Reuse runbook `:167-170` local-vs-live
   check upgraded MD5→sha256 against the manifest hash; phone loads the
   deployed build. Desktop hash equality never substitutes for the phone
   loading it (trio proof 6).

## Limits of this audit

No packing was run (lane constraint), so codec-internal determinism is
assessed from format/design expectations and repo evidence, not measurement;
meshopt/gltfpack internals quoted as design rationale only. Blender-export
determinism, chunk/prune/merge byte-stability end-to-end, and decoder
version-compat bounds were not tested. `gltfpack --version` output format,
exe provenance/download source, and whether the on-disk merged plain is the
shipped pack's true input are all **unknowns to resolve at proof time** —
each is a numbered step above, none is assumed. If proof 0 fails, the
verdict flips to FAIL and slices S1–S3 must be redesigned around a
nondeterministic packer (e.g. semantic-hash manifest instead of byte hash);
if proof 0–2 pass, the pack stage is the strongest link in the trio chain
and remaining risk concentrates upstream (Risk 4).
