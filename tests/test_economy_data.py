"""ECONOMY-QA data validation for Survival recipes, pieces, loot tables and POIs.

Runs with pytest alone (no Node, no network). Files owned by other workers
(loot_tables.json, pois.json) are skipped with a clear message until they land
in the worktree; once present they are validated fully.
"""

import json
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "game"

CANONICAL = {
    "wood", "metal", "cloth", "parts", "food", "water", "fuel", "junk", "chits",
}
RARITIES = ["common", "uncommon", "rare", "legendary"]
POI_IDS = [
    "ledger", "vault", "archive", "gym", "diamond",
    "first_light", "strip", "redrock", "lockers", "broken_span",
    "north_gate", "long_mile", "orchard", "shallows", "stones",
]
ALLOWED_EFFECTS = {"heal", "repair30", "repair", "harden", "upgrade"}
LEARNED_BY = {"start", "craft", "salvage", "blueprint"}
FORBIDDEN_SUBSTRINGS = ("src/rogersville_world", "data/world", ".glb", ".blend")
FORBIDDEN_KEYS = {"brand", "realBrand", "logoUrl", "modelPath", "blendFile"}
FORBIDDEN_BRANDS = (
    "walmart", "mcdonald", "starbucks", "shell", "exxon", "chevron", "bp ",
    "dollar general", "tractor supply", "home depot", "lowes", "burger king",
)
GUN_WORDS = re.compile(r"\b(gun|guns|rifle|pistol|shotgun|firearm|ammo)\b", re.I)


def load_json(name):
    path = DATA / name
    assert path.exists(), f"missing data file: data/game/{name}"
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        pytest.fail(f"data/game/{name} is not valid JSON: {exc}")


def walk_json(node, trail=""):
    if isinstance(node, dict):
        yield trail, node
        for k, v in node.items():
            yield from walk_json(v, f"{trail}.{k}" if trail else str(k))
    elif isinstance(node, list):
        for i, v in enumerate(node):
            yield from walk_json(v, f"{trail}[{i}]")


def assert_clean_data(obj, filename):
    for trail, value in walk_json(obj):
        if isinstance(value, dict):
            for key in value:
                if key in FORBIDDEN_KEYS:
                    pytest.fail(f"{filename}:{trail} has forbidden key '{key}'")
                if key in ("scrap", "meds"):
                    pytest.fail(f"{filename}:{trail} uses legacy resource alias '{key}'")
        if isinstance(value, str):
            low = value.lower()
            for bad in FORBIDDEN_SUBSTRINGS:
                if bad in low:
                    pytest.fail(f"{filename}:{trail} references forbidden path '{bad}'")
            for brand in FORBIDDEN_BRANDS:
                if brand in low:
                    pytest.fail(f"{filename}:{trail} uses a real brand name near '{brand}'")
            if GUN_WORDS.search(value):
                pytest.fail(f"{filename}:{trail} mentions a gun; combat scope is traps/melee only")


def assert_positive_int(value, label):
    assert isinstance(value, int) and not isinstance(value, bool), f"{label} must be an integer"
    assert value > 0, f"{label} must be positive, got {value}"


def check_cost(cost, label):
    assert isinstance(cost, dict) and cost, f"{label} cost must be a non-empty object"
    for res, amount in cost.items():
        assert res in CANONICAL, f"{label} uses unknown resource '{res}'"
        assert_positive_int(amount, f"{label} cost[{res}]")


def test_recipes_data():
    data = load_json("recipes.json")
    assert data.get("version") == 1
    recipes = data.get("recipes")
    assert isinstance(recipes, list) and len(recipes) >= 5

    chit = data.get("chitValue")
    assert isinstance(chit, dict), "recipes.json needs chitValue"
    assert set(chit) == CANONICAL, f"chitValue keys must be canonical resources, got {sorted(chit)}"
    for res, value in chit.items():
        assert isinstance(value, (int, float)) and value > 0, f"chitValue[{res}] must be positive"

    salvage = data.get("salvage")
    assert isinstance(salvage, dict), "recipes.json needs salvage config"
    assert_positive_int(salvage.get("junkCost"), "salvage.junkCost")
    chance = salvage.get("learnChance")
    assert isinstance(chance, (int, float)) and 0 < chance <= 1
    pool = salvage.get("learnPool")
    assert isinstance(pool, list) and pool, "salvage.learnPool must not be empty"
    gain = salvage.get("gainPool")
    assert isinstance(gain, list) and gain, "salvage.gainPool must not be empty"
    input_value = salvage["junkCost"] * chit["junk"]
    for g in gain:
        assert g.get("resource") in CANONICAL, f"bad salvage gain resource {g}"
        assert_positive_int(g.get("amount"), "salvage gain amount")
        assert chit[g["resource"]] * g["amount"] <= input_value, \
            f"salvage gain {g} is worth more than {salvage['junkCost']} junk"

    ids = set()
    tiers = set()
    for rec in recipes:
        rid = rec.get("id")
        assert isinstance(rid, str) and re.fullmatch(r"[a-z][a-z0-9_]*", rid), f"bad recipe id {rid!r}"
        assert rid not in ids, f"duplicate recipe id {rid}"
        ids.add(rid)
        assert isinstance(rec.get("name"), str) and rec["name"].strip(), f"{rid}: missing name"
        tier = rec.get("tier")
        assert isinstance(tier, int) and 1 <= tier <= 5, f"{rid}: tier must be 1..5"
        tiers.add(tier)
        check_cost(rec.get("cost"), f"recipe {rid}")
        assert rec.get("effect") in ALLOWED_EFFECTS, f"{rid}: unknown effect {rec.get('effect')!r}"
        amount = rec.get("amount")
        assert isinstance(amount, (int, float)) and amount >= 0, f"{rid}: bad amount"
        assert rec.get("learnedBy") in LEARNED_BY, f"{rid}: bad learnedBy"
        assert isinstance(rec.get("desc"), str) and rec["desc"].strip(), f"{rid}: missing desc"
        assert isinstance(rec.get("repeatable"), bool), f"{rid}: repeatable must be bool"
        if "outputs" in rec:
            out_value = sum(chit.get(k, 0) * v for k, v in rec["outputs"].items())
            cost_value = sum(chit.get(k, 0) * v for k, v in rec["cost"].items())
            assert out_value < cost_value, f"{rid}: net-positive resource recipe"
    assert {"bandage", "field_repair", "harden"} <= ids, "existing recipe ids must stay"
    assert tiers == {1, 2, 3, 4, 5}, f"each workbench tier 1..5 needs a recipe; got {sorted(tiers)}"
    by_id = {r["id"]: r for r in recipes}
    for rid in pool:
        assert rid in ids, f"salvage learnPool references unknown recipe {rid}"
        assert by_id[rid].get("learnedBy") in {"salvage", "blueprint"}, (
            f"salvage learnPool recipe {rid} must be learned by salvage/blueprint"
        )
    assert_clean_data(data, "recipes.json")


def test_base_pieces_data():
    data = load_json("base_pieces.json")
    pieces = data.get("pieces")
    assert isinstance(pieces, list) and pieces
    seen = set()
    for rec in pieces:
        typ = rec.get("type")
        assert isinstance(typ, str) and re.fullmatch(r"[a-z][a-z0-9_]*", typ), f"bad piece type {typ!r}"
        assert typ not in seen, f"duplicate piece type {typ}"
        seen.add(typ)
        assert isinstance(rec.get("label"), str) and rec["label"].strip(), f"{typ}: missing label"
        for dim in ("w", "d", "h"):
            val = rec.get(dim)
            assert isinstance(val, (int, float)) and val > 0, f"{typ}: {dim} must be positive"
        check_cost(rec.get("cost"), f"piece {typ}")
        hp = rec.get("hp")
        assert isinstance(hp, (int, float)) and hp > 0, f"{typ}: hp must be positive"
    for required in ("floor", "wall", "door", "roof", "stash", "workbench"):
        assert required in seen, f"base_pieces.json lost required piece {required}"
    assert_clean_data(data, "base_pieces.json")


def find_odds_maps(data):
    """Find 4-rarity probability maps in several plausible loot table shapes."""
    maps = []
    for trail, node in walk_json(data):
        if not isinstance(node, dict):
            continue
        if set(node.keys()) == set(RARITIES) and all(isinstance(node[r], (int, float)) for r in RARITIES):
            # keys.chance is the key-drop chance per rarity, not a rarity
            # distribution; do not treat it as an odds map.
            if trail.split('.')[-1] == 'chance':
                continue
            maps.append((trail, {r: float(node[r]) for r in RARITIES}))
        # list-style rarity rows are handled by their parent list below
    for trail, node in walk_json(data):
        if not isinstance(node, list):
            continue
        rows = {}
        for row in node:
            if not isinstance(row, dict):
                continue
            rid = row.get("rarity", row.get("id"))
            if rid not in RARITIES:
                continue
            val = None
            for key in ("probability", "prob", "p", "odds", "chance", "weight"):
                if isinstance(row.get(key), (int, float)):
                    val = float(row[key])
                    break
            if val is not None:
                rows[rid] = val
        if set(rows) == set(RARITIES):
            maps.append((trail, rows))
    return maps


def test_loot_tables_data():
    path = DATA / "loot_tables.json"
    if not path.exists():
        pytest.skip("data/game/loot_tables.json is owned by LOOT-DIRECTOR and not in this worktree yet")
    data = load_json("loot_tables.json")
    maps = find_odds_maps(data)
    assert maps, "loot_tables.json must contain a 4-rarity odds map (common/uncommon/rare/legendary)"
    for trail, odds in maps:
        total = sum(odds.values())
        assert all(v >= 0 for v in odds.values()), f"{trail}: negative odds"
        assert abs(total - 1.0) <= 0.011 or abs(total - 100.0) <= 0.11, \
            f"{trail}: rarity odds must sum to 1.0 (or 100), got {total}"
    # Every resource bundle used by loot tables must use canonical IDs.
    for trail, node in walk_json(data):
        if not isinstance(node, dict) or not node:
            continue
        keys = set(node.keys())
        if keys <= CANONICAL and any(isinstance(v, (int, float)) for v in node.values()):
            for k, v in node.items():
                assert isinstance(v, (int, float)) and v >= 0, f"{trail}.{k}: bad resource amount"
    assert_clean_data(data, "loot_tables.json")


def test_pois_data():
    path = DATA / "pois.json"
    if not path.exists():
        pytest.skip("data/game/pois.json is owned by RISK-MAP and not in this worktree yet")
    data = load_json("pois.json")
    pois = data.get("pois")
    assert isinstance(pois, list) and len(pois) == 15, f"pois.json needs exactly 15 POIs, got {len(pois) if isinstance(pois, list) else '?'}"
    ids = [p.get("id") for p in pois]
    assert len(set(ids)) == 15, "POI ids must be unique"
    assert set(ids) == set(POI_IDS), f"POI ids must match contract; missing={sorted(set(POI_IDS)-set(ids))} extra={sorted(set(ids)-set(POI_IDS))}"
    for p in pois:
        pid = p["id"]
        assert isinstance(p.get("name"), str) and p["name"].strip(), f"{pid}: missing name"
        for key in ("x", "y", "radius"):
            assert isinstance(p.get(key), (int, float)), f"{pid}: {key} must be numeric"
        assert p["radius"] > 0, f"{pid}: radius must be positive"
        risk = p.get("risk")
        assert isinstance(risk, int) and 1 <= risk <= 5, f"{pid}: risk must be integer 1..5"
        lock = p.get("lock")
        assert isinstance(lock, dict), f"{pid}: lock must be an object"
        assert lock.get("type") in {"none", "key", "vehicle"}, f"{pid}: bad lock type {lock.get('type')!r}"
        if lock["type"] == "key":
            assert lock.get("keyId") == f"key_{pid}", f"{pid}: key lock must use key_{pid}"
        if lock["type"] == "vehicle":
            assert isinstance(lock.get("vehicle"), str) and lock["vehicle"], f"{pid}: vehicle lock needs a vehicle"
        hazards = p.get("hazards")
        assert isinstance(hazards, list), f"{pid}: hazards must be a list"
        for h in hazards:
            assert isinstance(h, dict), f"{pid}: hazard must be an object"
            assert isinstance(h.get("id"), str) and h["id"], f"{pid}: hazard id missing"
            assert isinstance(h.get("type"), str) and h["type"], f"{pid}: hazard type missing"
            assert isinstance(h.get("radius"), (int, float)) and h["radius"] >= 0, f"{pid}: hazard radius bad"
            assert isinstance(h.get("severity"), (int, float)) and h["severity"] >= 0, f"{pid}: hazard severity bad"
        if "lootTags" in p:
            assert isinstance(p["lootTags"], list), f"{pid}: lootTags must be a list"
        if "faction" in p:
            assert isinstance(p["faction"], str), f"{pid}: faction must be a string"
        if "beacon" in p:
            assert isinstance(p["beacon"], bool), f"{pid}: beacon must be bool"
    assert_clean_data(data, "pois.json")
