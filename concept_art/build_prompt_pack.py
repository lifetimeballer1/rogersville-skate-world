#!/usr/bin/env python3
"""Generate MODEL_LIST.md and PROMPT_PACK.md from concept_art/models.json.

Run from the repo root:  python3 concept_art/build_prompt_pack.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PACK = ROOT / "concept_art"
DATA = json.loads((PACK / "models.json").read_text(encoding="utf-8"))
MODELS = DATA["models"]

OPENING = (
    "Original concept art model sheet for 'Rogersville: After the Quiet', a grounded "
    "post-apocalyptic survival game set in a small rural Alabama town. Stylized-realistic "
    "hand-painted digital design, readable silhouette, lived-in scavenged details, "
    "slightly stylized game proportions."
)

GUARD = (
    "Orthographic-style views; the same design, colours and asymmetric details on the same side "
    "in every view. No text, no labels, no letters, no numbers, no logos, no real brands, no "
    "watermark, no UI, no border. Original design, not based on any existing game or show. "
    "3:2 landscape, full design in every view, no cropping."
)


def views_phrase(model):
    views = model["views"]
    cat = model["category"]
    if cat == "characters":
        thing = "character"
        suffix = "view"
    elif cat == "vehicles":
        thing = "vehicle"
        suffix = "view"
    elif cat == "items":
        thing = "object"
        suffix = "view"
    else:
        thing = "building"
        suffix = ""
    labels = []
    for v in views:
        if cat == "buildings":
            labels.append(v if v.endswith("view") or v == "three-quarter aerial" else v + " view")
        else:
            labels.append(v + " " + suffix if not v.endswith("view") and not v.endswith("profile") and v not in ("top-down", "front end", "top", "bottom") else v)
    return thing, labels


def prompt_for(model):
    cat = model["category"]
    thing, labels = views_phrase(model)
    row = ", ".join(labels[:-1]) + ", and " + labels[-1]
    if cat == "characters":
        state = ("Show five separate full-body views of the exact same character in one horizontal row, "
                 "head to toe, equal scale, sharing one ground line, evenly spaced, left to right: " + row + ". "
                 "Neutral relaxed pose; hands empty unless the brief says an item is worn or holstered.")
        bg = ("Plain warm light-grey seamless studio backdrop, soft even studio lighting from the upper left, "
              "light contact shadow, no scenery, no props, no vehicles.")
    elif cat == "vehicles":
        state = ("Show five separate views of the exact same vehicle in one horizontal row, equal scale, full vehicle "
                 "in frame, sharing one ground line, evenly spaced, left to right: " + row + ". No driver, no people.")
        bg = ("Plain warm light-grey seamless studio backdrop, soft even studio lighting from the upper left, "
              "light contact shadow, no scenery, no road, no other vehicles.")
    elif cat == "items":
        state = ("Show five separate views of the exact same object in one horizontal row, equal scale, full object in "
                 "frame, sharing one ground line, evenly spaced, left to right: " + row + ".")
        extra = " with a thin strip of red-clay/dirt ground beneath each view" if model["id"].startswith("prop-") else ""
        bg = ("Plain warm light-grey seamless studio backdrop" + extra + ", soft even studio lighting from the upper "
              "left, light contact shadow, no scenery, no people, no extra objects.")
    else:
        state = ("Show five separate views of the exact same building in one horizontal row, equal scale, full building "
                 "in frame, sharing one ground line, evenly spaced, left to right: " + row + ". Exterior only.")
        bg = ("Plain warm light-grey seamless studio backdrop with a thin strip of red-clay/dirt ground under each view, "
              "soft even studio lighting from the upper left, light contact shadows, no surrounding town, no people, "
              "no vehicles, no extra buildings.")
    return f"{OPENING} {model['brief']} {state} {bg} {GUARD}"


def main():
    # MODEL_LIST.md
    lines = [
        "# Concept art model list",
        "",
        "Generated from `models.json` (the single source of truth). "
        f"{len(MODELS)} models: "
        + ", ".join(f"{sum(1 for m in MODELS if m['category'] == c)} {c}" for c in DATA["categories"])
        + ".",
        "",
        "View order for every sheet is listed under each model. Sheet format: "
        "3:2 landscape JPEG, plain warm light-grey studio backdrop, no text or logos. "
        "See `STYLE_GUIDE.md` for the full art direction and `PROMPT_PACK.md` for ready prompts.",
        "",
    ]
    for cat, label in DATA["categories"].items():
        group = [m for m in MODELS if m["category"] == cat]
        lines += [f"## {label} ({len(group)})", "", "| ID | Name | Status | Sheet | Size | Views (left to right) |", "|---|---|---|---|---|---|"]
        for m in group:
            lines.append("| `{}` | {} | {} | `{}` | {} | {} |".format(
                m["id"], m["name"], m["status"], m["file"], m["size"], ", ".join(m["views"])))
        lines.append("")
        for m in group:
            lines += [f"### `{m['id']}` — {m['name']}", "",
                      f"- **Sheet:** `{m['file']}`",
                      f"- **Status:** {m['status']}",
                      f"- **Source:** {m['source']}",
                      f"- **Size:** {m['size']}",
                      f"- **Views (left to right):** {', '.join(m['views'])}",
                      f"- **Brief:** {m['brief']}", ""]
    (PACK / "MODEL_LIST.md").write_text("\n".join(lines), encoding="utf-8")

    # PROMPT_PACK.md
    p = [
        "# Concept art prompt pack",
        "",
        "Generated from `models.json`. Use the prompt exactly as written; keep the opening, "
        "backdrop and guard-rail sentences unchanged. Save the result to the model's `Sheet` path "
        "at 3:2 landscape. See `STYLE_GUIDE.md`.",
        "",
    ]
    for cat, label in DATA["categories"].items():
        p += [f"## {label}", ""]
        for m in MODELS:
            if m["category"] != cat:
                continue
            p += [f"### `{m['id']}` — {m['name']}", "",
                  f"**Sheet:** `{m['file']}`  ",
                  "**Aspect ratio:** 3:2", "",
                  "```text", prompt_for(m), "```", ""]
    (PACK / "PROMPT_PACK.md").write_text("\n".join(p), encoding="utf-8")

    print("models:", len(MODELS))
    for cat in DATA["categories"]:
        print(" ", cat, sum(1 for m in MODELS if m["category"] == cat))
    ids = [m["id"] for m in MODELS]
    assert len(ids) == len(set(ids)), "duplicate ids"
    files = [m["file"] for m in MODELS]
    assert len(files) == len(set(files)), "duplicate files"
    for m in MODELS:
        assert m["file"].startswith(f"concept_art/{m['category']}/") and m["file"].endswith(".jpg"), m["id"]
    print("wrote MODEL_LIST.md and PROMPT_PACK.md")


if __name__ == "__main__":
    main()
