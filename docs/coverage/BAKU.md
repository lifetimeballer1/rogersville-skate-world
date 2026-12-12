# Baku on this project

[Baku](https://github.com/anomalyco/baku) (anomalyco) — agent-first headless
Blender: a warm Blender 5.3 daemon per named session, driven by CLI (`ba`),
MCP, or Psychoscript (bpy-identical JavaScript, no Python). Exact rollback
and snapshots; renders return images to look at.

## Install (this machine: Windows → WSL2)

Upstream ships Linux x64 / macOS arm64 only (v0.5.1), so it runs in the
existing WSL2 distro **Ubuntu-24.04** (as root):

```
apt-get install -y zstd libx11-6 libxext6 libsm6 libice6 libgl1 libegl1
curl -fsSL https://anoma.ly/release/baku/cli/stable/install | sh
```

- CLI: `/root/.local/bin/ba` (0.5.1), install tree `~/.local/share/baku/current`
  (bundled Blender 5.3 library; 316 MB download).
- Skill: `skills/baku` from the install copied to the user OpenCode skills
  folder (`C:\Users\Bubs\.config\opencode\skills\baku`) — registered as the
  `baku` skill; load it before Baku work.
- MCP: server `baku` added to `C:\Users\Bubs\.config\opencode\opencode.jsonc`
  (backup `opencode.jsonc.bak-baku-2026-12-12`), command
  `wsl.exe -d Ubuntu-24.04 -- /root/.local/bin/ba mcp --session rogersville`.
  Tools appear as `tools.baku.*` in Code Mode (`session_ping`, `session_open`,
  `script_run`, `render_frame`, ...; `ba_describe` gives signatures).

## Verified on this project (2026-12-12)

- `ba --session setup session.ping` → pong, Blender 5.3.0, clean shutdown.
- Opened `rogersville_skate_world.blend` in session `rogersville`:
  **3,163 objects** (CLI and MCP both). `scene.inspect` returns cameras,
  materials, collections (01_TERRAIN … 10_VEHICLES).
- `script.run` round via MCP returned camera/engine read-back, 0 errors.
- Cycles CPU stills of the world render in ~5–6 s at 480×270 / 4–8 samples
  (`render.frame`, percentage 25). WSL has no GPU device: EEVEE/Workbench are
  refused, Cycles runs on CPU — fine for inspection stills, not final quality.

## When to use Baku vs the existing pipeline

- **Builds stay Python:** `scripts/build_in_blender.py` (headless Blender
  5.2 `run_all`) remains the world factory — Baku scripts are JS-only.
- **Baku is for the loop around the build:** open the saved `.blend` once per
  named session, inspect/project (`camera.project`, no render cost), edit
  with scripted rounds + snapshots/rollback, save, render stills/contact
  sheets and look at them — e.g. spot-checking a fix area without launching
  the full rebuild/audit-render path.

Quick commands (from PowerShell, quoting via a bash script file in temp):

```
wsl -d Ubuntu-24.04 -- /root/.local/bin/ba --session rogersville session.ping
wsl -d Ubuntu-24.04 -- bash /mnt/c/.../wsl_baku_render.sh   # open + Cycles CPU still
```

WSL path of the blend:
`/mnt/c/Users/Bubs/.gemini/antigravity/scratch/rogersville-skate-world/rogersville_skate_world.blend`
