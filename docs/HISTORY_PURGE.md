# Purge the banned Google imagery from git history.

This is a **history rewrite**, so it is not automatic and it is not part of the
build. Read it fully before running it.

## What it removes

| Object | Why |
|---|---|
| `scripts/fetch_streetview_us72.py`, `scripts/fetch_satellite_audit.py`, `scripts/fetch_satellite_us72.py` | requested Google Street View thumbnails / Google satellite tiles |
| `scripts/make_audit_pairs.py`, `scripts/make_us72_pairs.py` | compared Blender against the Google mosaics |
| `data/google_maps_notes.md` | Street View panoids and hand-entered Street View values |
| `assets/textures/signs/{foodland,dgmarket,cocacola,advance,nailspa,shell,shellfascia,shell_price,mcd_sign,brickdriven_sign,brickdriven_mural,brickdriven_tiger,firstnational}.png` | real brand looks, a copied mural, a school mascot |
| Street View panoid strings inside `src/rogersville_world/blender_scene.py` history | panoids are banned references even in a comment |

## What it cannot fix

* A rewritten history changes **every commit id** on the branch. Forks, open
  pull requests, and every local clone must be re-fetched or re-cloned.
* The old objects stay in the remote's reflog and dangling objects until GitHub
  garbage-collects them; for a public repo, treat the old blobs as public until
  GitHub Support purges them (they do this on request for leaked secrets and
  copyrighted assets).
* The local `.git` copy keeps the old objects until `git gc --prune=now` (or a
  fresh clone). `reference/photos/` and `audit_renders/` are local only.

## Run it (one clone, one branch)

```bash
# 0. Work on a scratch clone; your working copy can stay as it is.
git clone https://github.com/lifetimeballer1/rogersville-skate-world.git purge
cd purge
git switch feat/rogersville-skate-world

# 1. Tool (filter-repo is the supported rewrite tool; filter-branch is not used).
pip install git-filter-repo

# 2. Drop the Google-derived files from every commit.
git filter-repo --force --invert-paths \
  --path scripts/fetch_streetview_us72.py \
  --path scripts/fetch_satellite_audit.py \
  --path scripts/fetch_satellite_us72.py \
  --path scripts/make_audit_pairs.py \
  --path scripts/make_us72_pairs.py \
  --path data/google_maps_notes.md \
  --path assets/textures/signs/foodland.png \
  --path assets/textures/signs/dgmarket.png \
  --path assets/textures/signs/cocacola.png \
  --path assets/textures/signs/advance.png \
  --path assets/textures/signs/nailspa.png \
  --path assets/textures/signs/shell.png \
  --path assets/textures/signs/shellfascia.png \
  --path assets/textures/signs/shell_price.png \
  --path assets/textures/signs/mcd_sign.png \
  --path assets/textures/signs/brickdriven_sign.png \
  --path assets/textures/signs/brickdriven_mural.png \
  --path assets/textures/signs/brickdriven_tiger.png \
  --path assets/textures/signs/firstnational.png

# 3. Replace the panoid strings that live inside old versions of the source.
printf 'regex:([A-Za-z0-9_-]{22})==>REDACTED_PANO\n' > /tmp/pano-replacements.txt
git filter-repo --force --replace-text /tmp/pano-replacements.txt

# 4. Push the rewritten branch (force, because the ids changed).
git push --force origin feat/rogersville-skate-world
```

Step 3 is deliberately blunt: it redacts any 22-character user-id-like token in
history, which will also hit the odd hashed asset name. If you would rather only
redact the known panoids, list them one per line in
`/tmp/pano-replacements.txt` as `literal:<panoid>==>REDACTED_PANO` and skip the
regex.

## After the rewrite

1. Re-clone on every machine that had the old branch (do not pull; a pull
   re-creates the old objects).
2. In the fresh clone: `git gc --prune=now` if you want the local blobs gone.
3. Ask GitHub Support to purge the old objects from the remote if the repo is
   public and the old imagery was actually Google-derived (it was: tiles and
   Street View thumbnails were downloaded, never committed, but panoids and
   derived values were).
4. Re-enable the town-data workflow if it stopped (a force push does not disable
   workflows, but a fork's does).

## Not needed on a fresh repository

If the branch is ever rebuilt from scratch (`git init` + one initial commit),
none of this applies: the banned objects were never in it.
