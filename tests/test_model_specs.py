"""Contract tests for models/specs/*.md using tools/check_model_spec.py."""

from __future__ import annotations

import re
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


# --- glass pane matching and manifest regressions ---------------------------


def _spec_text(name: str) -> str:
    return (ROOT / "models" / "specs" / f"{name}.md").read_text(encoding="utf-8")


def _row_line(text: str, name: str) -> str:
    for line in text.splitlines():
        if line.startswith(f"| {name} |"):
            return line
    raise AssertionError(f"row not found: {name}")


def _drop_row(text: str, name: str) -> str:
    line = _row_line(text, name)
    return text.replace(line + "\n", "", 1)


def _insert_after(text: str, anchor_name: str, new_line: str) -> str:
    line = _row_line(text, anchor_name)
    return text.replace(line + "\n", line + "\n" + new_line + "\n", 1)


def _as_glass(row: str) -> str:
    assert row.endswith("| hull |") or row.endswith("| detail |"), row
    return row.rsplit("|", 2)[0] + "| glass |"


def test_real_pickup_and_sedan_glass_specs_pass():
    for name in ("pickup", "sedan"):
        errs = cms.check_spec_text(_spec_text(name), name, ROOT)
        assert errs == [], f"{name}: {errs}"


def test_glass_m1_hulled_panel_moved_under_glass_is_caught():
    # M1: move hulled Rear_Deck under Sedan_Glass as a glass row.
    text = _spec_text("sedan")
    row = _row_line(text, "Rear_Deck")
    text = _drop_row(text, "Rear_Deck")
    text = _insert_after(text, "Glass_Rear", _as_glass(row))
    errs = cms.check_spec_text(text, "sedan", ROOT)
    assert any("Rear_Deck" in e and "matches no GLB glass pane" in e for e in errs), errs


def test_glass_m2a_fake_bumper_glass_row_is_caught():
    # M2a: replace a real 12-tri pane with a fake 1.85 m Bumper_Glass row (sum unchanged).
    text = _spec_text("sedan")
    windshield = _row_line(text, "Windshield")
    fake = ("| Bumper_Glass | fake glass | 1.85 × 0.06 × 0.06 | 0, 1, 2.2 | "
            "#5F6E6E | 12 | glass |")
    text = text.replace(windshield, fake, 1)
    errs = cms.check_spec_text(text, "sedan", ROOT)
    assert any("Bumper_Glass" in e and "matches no GLB glass pane" in e for e in errs), errs
    assert any("pane" in e and "has no matching glass row" in e for e in errs), errs


def test_glass_m3_windshield_tri_mismatch_is_caught():
    # M3: real pane row, wrong triangle count (14 vs 12).
    text = _spec_text("pickup").replace(
        "| 0, 1.53, -1.595 | #7C8A88 | 12 | glass |",
        "| 0, 1.53, -1.595 | #7C8A88 | 14 | glass |",
        1,
    )
    errs = cms.check_spec_text(text, "pickup", ROOT)
    assert any("Windshield: tris 14 != GLB pane" in e for e in errs), errs


def test_glass_m5_side_pane_swapped_for_hull_rows_is_caught():
    # M5: delete Glass_Side_L (24) and move Turn_Signal_L/R (12 each) under
    # Pickup_Glass as glass; glass row sum stays 84.
    text = _spec_text("pickup")
    ts_l = _row_line(text, "Turn_Signal_L")
    ts_r = _row_line(text, "Turn_Signal_R")
    text = _drop_row(text, "Glass_Side_L")
    text = _drop_row(text, "Turn_Signal_L")
    text = _drop_row(text, "Turn_Signal_R")
    text = _insert_after(text, "Glass_Side_R", _as_glass(ts_r))
    text = _insert_after(text, "Glass_Side_R", _as_glass(ts_l))
    errs = cms.check_spec_text(text, "pickup", ROOT)
    assert any("Turn_Signal_L" in e and "matches no GLB glass pane" in e for e in errs), errs
    assert any("Turn_Signal_R" in e and "matches no GLB glass pane" in e for e in errs), errs
    assert any("pane" in e and "has no matching glass row" in e for e in errs), errs


def test_glass_m6_zero_tri_fake_row_is_caught():
    # M6: add a fake 1.85 m Bumper_Glass row with 0 tris under Pickup_Glass.
    text = _spec_text("pickup")
    fake = ("| Bumper_Glass | fake glass | 1.85 × 0.06 × 0.06 | 0, 1, 2.2 | "
            "#7C8A88 | 0 | glass |")
    text = _insert_after(text, "Glass_Side_R", fake)
    errs = cms.check_spec_text(text, "pickup", ROOT)
    assert any("Bumper_Glass: Tris must be > 0, got 0" in e for e in errs), errs


def test_glass_m9_rebalanced_pane_tris_are_caught():
    # M9: rebalance real rows 24 -> 20 and 24 -> 28; sum stays 84.
    text = _spec_text("pickup")
    text = text.replace(
        "| -0.835, 1.525, -0.96 | #7C8A88 | 24 | glass |",
        "| -0.835, 1.525, -0.96 | #7C8A88 | 20 | glass |",
        1,
    ).replace(
        "| 0.835, 1.525, -0.96 | #7C8A88 | 24 | glass |",
        "| 0.835, 1.525, -0.96 | #7C8A88 | 28 | glass |",
        1,
    )
    errs = cms.check_spec_text(text, "pickup", ROOT)
    assert any("Glass_Side_L: tris 20 != GLB pane" in e for e in errs), errs
    assert any("Glass_Side_R: tris 28 != GLB pane" in e for e in errs), errs


def test_glass_manifest_requires_glass_count_and_row_count():
    base = _spec_text("pickup")
    no_count = re.sub(
        r"(- \[ \] Hull manifest: \d+ hull, \d+ detail), \d+ glass parts",
        r"\1 parts",
        base,
        count=1,
    )
    done = no_count.split("## Done when")[1]
    assert ", 4 glass parts" in base and ", 4 glass parts" not in done
    errs = cms.check_spec_text(no_count, "pickup", ROOT)
    assert any("must give ', G glass parts'" in e for e in errs), errs
    no_rows = re.sub(
        r"(- \[ \] Hull manifest: [^\n]*?) \(\d+ rows\)",
        r"\1",
        base,
        count=1,
    )
    errs = cms.check_spec_text(no_rows, "pickup", ROOT)
    assert any("must give '(T rows)'" in e for e in errs), errs


if __name__ == "__main__":
    raise SystemExit(__import__("pytest").main([__file__, "-q"]))
