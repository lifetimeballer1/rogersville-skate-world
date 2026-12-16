"""Contract tests for models/specs/*.md using tools/check_model_spec.py."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import check_model_spec as cms  # noqa: E402


def test_every_spec_passes_contract():
    passed, total, results = cms.check_repo(ROOT)
    assert total >= 38, f"expected at least 38 model specs, found {total}"
    failures = {name: errs for name, errs in results.items() if errs}
    assert not failures, "spec contract failures:\n" + "\n".join(
        f"{name}:\n  " + "\n  ".join(errs) for name, errs in failures.items()
    )
    assert passed == total


def test_spec_files_are_listed_in_queue():
    queue = (ROOT / "models" / "specs" / "QUEUE.md").read_text(encoding="utf-8")
    for p in cms.spec_files(ROOT):
        assert p.stem in queue, f"{p.name} is not listed in QUEUE.md"


# --- negative tests: the checker must catch each trap -----------------------

GOOD = """\
# test-item

- **Ref:** test.
- **One line:** test item.
- **Class:** item
- **Ink thickness:** 0.004 m
- **Size (W × D × H):** 0.40 × 0.20 × 0.20 m
- **Bounds (x, y, z):** x -0.20..0.20, y 0.00..0.20, z -0.10..0.10 m
- **Collision box:** x -0.20..0.20, y 0.00..0.20, z -0.10..0.10 m

## Size, grid, origin

- W × D × H: 0.40 × 0.20 × 0.20 m.
- Origin: ground centre, front -Z.

## Parts (painted mesh, `### TestItem_Paint`)

### TestItem_Paint

| Node / part | Shape | Size X×Y×Z (m) | Pos x, y, z (m) | Colour | Tris | Hull |
|---|---|---|---|---|---|---|
| Body | box | 0.40 × 0.20 × 0.20 | 0, 0.10, 0 | #8C7A64 | 300 | hull |
| Cap | box | 0.10 × 0.008 × 0.10 | 0, 0.196, 0 | #43332A | 20 | detail |

## Ink (all parts)

- **Ink mesh:** `TestItem_ink`
- Solidify 0.004 m, offset 1.0, flip normals ON, rim OFF, even thickness ON, backface culling ON.
- **Hull manifest:** 1 hull, 1 detail parts (2 rows). Hull: Body. Detail: Cap.

## Collision and use

- Collision box: x -0.20..0.20, y 0.00..0.20, z -0.10..0.10 m — matches Bounds and part-table AABB.
- Use: test piece.

## Sheet traps

- None.

## Done when

- [ ] Bounds: x -0.20..0.20, y 0.00..0.20, z -0.10..0.10 m
- [ ] Collision box matches Bounds: x -0.20..0.20, y 0.00..0.20, z -0.10..0.10 m
- [ ] Budget: paint tris 320 / cap 1500; ink tris 300; total 620 / cap 3000; draws 2 / max 2; materials 2 / max 2; atlas 1024 px; GLB < 400 KB
- [ ] Hull manifest: 1 hull, 1 detail parts (see Ink)
"""


def test_good_minimal_spec_passes():
    errs = cms.check_spec_text(GOOD, "test-item")
    assert errs == [], errs


def test_bounds_mismatch_is_caught():
    text = GOOD.replace(
        "- **Size (W × D × H):** 0.40 × 0.20 × 0.20 m",
        "- **Size (W × D × H):** 0.50 × 0.20 × 0.20 m",
    )
    assert any("Size" in e for e in cms.check_spec_text(text))


def test_ink_below_class_min_is_caught():
    text = GOOD.replace("- **Ink thickness:** 0.004 m", "- **Ink thickness:** 0.012 m")
    assert any("ink thickness" in e for e in cms.check_spec_text(text))


def test_thin_hulled_part_is_caught():
    text = GOOD.replace("0.40 × 0.20 × 0.20", "0.40 × 0.010 × 0.20")
    assert any("hulled part min dim" in e for e in cms.check_spec_text(text))


def test_thick_detail_part_is_caught():
    text = GOOD.replace("0.10 × 0.008 × 0.10", "0.10 × 0.040 × 0.10")
    assert any("marked detail" in e for e in cms.check_spec_text(text))


def test_floating_part_is_caught():
    text = GOOD.replace("0.10 × 0.008 × 0.10 | 0, 0.196, 0", "0.10 × 0.008 × 0.10 | 0, 0.40, 0")
    assert any("floating" in e for e in cms.check_spec_text(text))


def test_hidden_part_is_caught():
    text = GOOD.replace("0.10 × 0.008 × 0.10 | 0, 0.196, 0", "0.10 × 0.030 × 0.10 | 0, 0.10, 0")
    text = text.replace("0.10 × 0.030 × 0.10", "0.10 × 0.030 × 0.10")
    # Cap (0.03 tall) is now inside Body's AABB on all axes -> hidden
    text = text.replace("| 0.10 × 0.030 × 0.10 | 0, 0.10, 0 | #43332A | 20 | detail |",
                        "| 0.10 × 0.030 × 0.10 | 0, 0.10, 0 | #43332A | 20 | hull |")
    assert any("hidden part" in e for e in cms.check_spec_text(text))


def test_budget_over_gate_is_caught():
    text = GOOD.replace("| 300 | hull |", "| 1900 | hull |").replace(
        "paint tris 320 / cap 1500; ink tris 300; total 620 / cap 3000",
        "paint tris 1920 / cap 1500; ink tris 1900; total 3820 / cap 3000",
    )
    errs = cms.check_spec_text(text)
    assert any("paint tris" in e and "over" in e for e in errs)
    assert any("total tris" in e and "over" in e for e in errs)


def test_missing_hull_manifest_is_caught():
    text = "\n".join(
        l for l in GOOD.splitlines() if not l.startswith("- **Hull manifest:**")
    )
    assert any("Hull manifest" in e for e in cms.check_spec_text(text))


def test_missing_done_when_is_caught():
    text = GOOD.split("## Done when")[0]
    assert any("Done when" in e for e in cms.check_spec_text(text))


def test_missing_section_is_caught():
    text = GOOD.split("## Sheet traps")[0]
    assert any("Sheet traps" in e for e in cms.check_spec_text(text))


if __name__ == "__main__":
    raise SystemExit(__import__("pytest").main([__file__, "-q"]))
