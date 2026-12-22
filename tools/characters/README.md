# Character generator

Every character and NPC GLB is built from code with the three.js already in `web/`.

    node tools/characters/build.mjs            # all
    node tools/characters/build.mjs npc-annie  # one
    python3 scripts/update_models_manifest.py

| File | What it does |
|---|---|
| `cast.mjs` | One entry per character: colours, hair, clothes, gear. Edit this to change a look. |
| `body.mjs` | Body, face, clothes and gear shapes; skin weights. |
| `mesh.mjs` | Small geometry kit. |
| `glb.mjs` | Paint atlas, ink outline, 19-bone skeleton, clips, GLB writer. |

In game: `spawnCharacter(modelPack, id, scene, opts)` from `web/cast.js`.
Preview in a browser: `web/cast_preview.html`.
