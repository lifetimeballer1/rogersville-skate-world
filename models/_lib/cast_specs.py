"""Game Bible character cast specs for the shared 19-bone builder."""

RIDER_CLIPS = [
    "Idle", "Walk", "SkatePush", "SkateCruise", "Ollie", "Brake", "Fall",
    "BikePedal", "Sit", "CarDrive", "SkateGlide", "SkateOllie", "Bail",
    "IdleLook", "EmoteWave", "Point", "Victory",
]
NPC_CLIPS = ["Idle", "Walk", "IdleLook", "EmoteWave", "Point", "Sit"]

PAL_ELI = {
    "skin": "#C99A72", "hair": "#3B2E24", "shirt": "#E8DFC8", "jacket": "#E8DFC8",
    "pants": "#5B6B7A", "shoe": "#F2EDE0", "accent": "#C05A32", "pack": "#7A8565",
    "cap": "#7A8565", "glove": "#2E2E2C", "brand": "#C99A72", "extra": "#8B6E4E",
    "metal": "#6B6F6A", "knit": "#7A8565", "seal": "#2A1C14", "rust": "#C05A32",
}


def _p(**kw):
    d = dict(PAL_ELI)
    d.update(kw)
    return d


SPECS = {}


def add(spec):
    SPECS[spec["id"]] = spec
    return spec


# --- Playable riders -------------------------------------------------------
add({
    "id": "rider-a-slate", "prefix": "RiderASlate", "class": "hero",
    "height": 1.75, "atlas": 1024, "clips": RIDER_CLIPS, "tri_cap": 16000,
    "glb_cap": 1.5 * 1024 * 1024, "size": (1.75, 0.59, 1.80),
    "palette": PAL_ELI,
    "tiles": {"jacket": "jacket", "pants": "denim", "pack": "pack", "cap": "cap",
              "shoe": "shoe", "face": "face", "brand": "brand", "hair": "hair"},
    "look": {
        "sex": "m", "age": "young", "hair": "short", "skin": "tan",
        "cap": "trucker", "hood": False, "mask": False, "goggles": False,
        "jacket": "open", "shirt": "tee", "pants": "ripped", "shoes": "sneaker",
        "gloves": "fingerless", "pack": "courier", "radio": True, "brand": True,
        "scarf": False, "apron": False, "cloak": False, "duster": False,
        "hivis": False, "pads": False, "wraps": False, "headset": False,
        "satchel": False, "toolbelt": False, "weapon": None,
    },
    "gear": ["Cap", "Backpack", "Radio"],
})

add({
    "id": "rider-b-flannel", "prefix": "RiderBFlannel", "class": "rider",
    "height": 1.76, "atlas": 1024, "clips": RIDER_CLIPS, "tri_cap": 12000,
    "glb_cap": 1.5 * 1024 * 1024, "size": (1.76, 0.55, 1.78),
    "palette": _p(shirt="#8B3A32", jacket="#8B3A32", pants="#3B4A5A", shoe="#6B4630",
                  accent="#2E2E2C", pack="#6B4630", cap="#3B2E24", glove="#2E2E2C",
                  hair="#2A1C14"),
    "tiles": {"jacket": "flannel", "pants": "denim", "pack": "pack", "shoe": "shoe",
              "face": "face", "hair": "hair"},
    "look": {
        "sex": "m", "age": "adult", "hair": "short", "skin": "tan",
        "cap": "beanie", "hood": False, "mask": False, "goggles": False,
        "jacket": "flannel", "shirt": "tee", "pants": "jeans", "shoes": "boot",
        "gloves": "full", "pack": "day", "radio": False, "brand": False,
        "scarf": False, "apron": False, "cloak": False, "duster": False,
        "hivis": False, "pads": False, "wraps": False, "headset": False,
        "satchel": False, "toolbelt": True, "weapon": None,
    },
    "gear": ["Backpack", "Belt", "Gloves"],
})

add({
    "id": "rider-c-hoodie", "prefix": "RiderCHoodie", "class": "rider",
    "height": 1.72, "atlas": 1024, "clips": RIDER_CLIPS, "tri_cap": 12000,
    "glb_cap": 1.5 * 1024 * 1024, "size": (1.72, 0.52, 1.78),
    "palette": _p(shirt="#3B4A5A", jacket="#3E4A54", pants="#2E2E2C", shoe="#D6C3A3",
                  accent="#C05A32", pack="#6B4630", cap="#3E4A54", glove="#C99A72",
                  hair="#1E1712", knit="#3E4A54"),
    "tiles": {"jacket": "knit", "pants": "denim", "pack": "pack", "shoe": "shoe",
              "face": "face", "hair": "hair", "knit": "knit"},
    "look": {
        "sex": "f", "age": "young", "hair": "pony", "skin": "tan",
        "cap": None, "hood": True, "mask": False, "goggles": False,
        "jacket": "hoodie", "shirt": "tee", "pants": "jeans", "shoes": "sneaker",
        "gloves": None, "pack": "sling", "radio": False, "brand": False,
        "scarf": False, "apron": False, "cloak": False, "duster": False,
        "hivis": False, "pads": False, "wraps": False, "headset": True,
        "satchel": False, "toolbelt": False, "weapon": None,
    },
    "gear": ["Bag", "Headphones", "MusicPlayer"],
})

add({
    "id": "rider-d-workwear", "prefix": "RiderDWorkwear", "class": "rider",
    "height": 1.80, "atlas": 1024, "clips": RIDER_CLIPS, "tri_cap": 12000,
    "glb_cap": 1.5 * 1024 * 1024, "size": (1.80, 0.55, 1.82),
    "palette": _p(shirt="#C9AA56", jacket="#6E7048", pants="#5A5348", shoe="#3E281B",
                  accent="#C9AA56", pack="#6B4630", cap="#6E7048", glove="#6B4630",
                  hair="#3B2E24"),
    "tiles": {"jacket": "hivis", "pants": "plain", "pack": "pack", "shoe": "shoe",
              "face": "face", "hair": "hair"},
    "look": {
        "sex": "m", "age": "adult", "hair": "short", "skin": "tan",
        "cap": "hard", "hood": False, "mask": False, "goggles": False,
        "jacket": "work", "shirt": "tee", "pants": "cargo", "shoes": "boot",
        "gloves": "full", "pack": None, "radio": False, "brand": False,
        "scarf": False, "apron": False, "cloak": False, "duster": False,
        "hivis": True, "pads": False, "wraps": False, "headset": False,
        "satchel": False, "toolbelt": True, "weapon": "wrench",
    },
    "gear": ["Belt", "Tape", "Wrench"],
})

add({
    "id": "rider-e-summer", "prefix": "RiderESummer", "class": "rider",
    "height": 1.70, "atlas": 1024, "clips": RIDER_CLIPS, "tri_cap": 12000,
    "glb_cap": 1.5 * 1024 * 1024, "size": (1.70, 0.50, 1.72),
    "palette": _p(shirt="#D6C3A3", jacket="#D6C3A3", pants="#6D7B86", shoe="#F2EDE0",
                  accent="#C05A32", pack="#7A8565", cap="#C05A32", glove="#C99A72",
                  hair="#6B4630"),
    "tiles": {"jacket": "plain", "pants": "denim", "shoe": "shoe", "face": "face",
              "hair": "hair", "cap": "cap"},
    "look": {
        "sex": "f", "age": "young", "hair": "short", "skin": "tan",
        "cap": "visor", "hood": False, "mask": False, "goggles": True,
        "jacket": "tank", "shirt": "tank", "pants": "shorts", "shoes": "sneaker",
        "gloves": None, "pack": None, "radio": False, "brand": False,
        "scarf": False, "apron": False, "cloak": False, "duster": False,
        "hivis": False, "pads": False, "wraps": False, "headset": False,
        "satchel": False, "toolbelt": True, "weapon": None,
    },
    "gear": ["Belt", "Sunglasses", "Wrist"],
})

# --- Night raiders ---------------------------------------------------------
add({
    "id": "raider-night", "prefix": "RaiderNight", "class": "rider",
    "height": 1.78, "atlas": 1024, "clips": RIDER_CLIPS, "tri_cap": 12000,
    "glb_cap": 1.5 * 1024 * 1024, "size": (0.90, 0.55, 1.86),
    "palette": _p(shirt="#D6C3A3", jacket="#D6C3A3", pants="#2E2E2C", shoe="#3E281B",
                  accent="#C05A32", pack="#6E7048", cap="#D6C3A3", glove="#2E2E2C",
                  hair="#2A1C14", extra="#C05A32"),
    "tiles": {"jacket": "jacket", "pants": "plain", "pack": "pack", "cap": "plain",
              "shoe": "shoe", "face": "face", "hair": "hair"},
    "look": {
        "sex": "m", "age": "adult", "hair": "short", "skin": "tan",
        "cap": None, "hood": True, "mask": True, "goggles": True,
        "jacket": "patched", "shirt": "tee", "pants": "cargo", "shoes": "wrap",
        "gloves": "full", "pack": "bedroll", "radio": False, "brand": False,
        "scarf": True, "apron": False, "cloak": False, "duster": False,
        "hivis": False, "pads": True, "wraps": True, "headset": False,
        "satchel": False, "toolbelt": False, "weapon": "crowbar",
    },
    "gear": ["Coat", "Head", "Crowbar"],
})

add({
    "id": "raider-night-b", "prefix": "RaiderNightB", "class": "rider",
    "height": 1.80, "atlas": 1024, "clips": RIDER_CLIPS, "tri_cap": 12000,
    "glb_cap": 1.5 * 1024 * 1024, "size": (0.92, 0.55, 1.84),
    "palette": _p(shirt="#6B4630", jacket="#5A5348", pants="#3B4A5A", shoe="#3E281B",
                  accent="#8B6E4E", pack="#6E7048", cap="#2E2E2C", glove="#2E2E2C",
                  hair="#2A1C14"),
    "tiles": {"jacket": "jacket", "pants": "denim", "pack": "pack", "cap": "cap",
              "shoe": "shoe", "face": "face"},
    "look": {
        "sex": "m", "age": "adult", "hair": "buzz", "skin": "tan",
        "cap": "ball", "hood": False, "mask": False, "goggles": False,
        "jacket": "work", "shirt": "tee", "pants": "cargo", "shoes": "boot",
        "gloves": "full", "pack": "bedroll", "radio": False, "brand": False,
        "scarf": True, "apron": False, "cloak": False, "duster": False,
        "hivis": False, "pads": True, "wraps": False, "headset": False,
        "satchel": False, "toolbelt": True, "weapon": "bat",
        "bandolier": True,
    },
    "gear": ["Head", "Jacket", "Pack"],
})

add({
    "id": "raider-night-c", "prefix": "RaiderNightC", "class": "rider",
    "height": 1.84, "atlas": 1024, "clips": RIDER_CLIPS, "tri_cap": 12000,
    "glb_cap": 1.5 * 1024 * 1024, "size": (0.95, 0.58, 1.90),
    "palette": _p(shirt="#3E4A54", jacket="#3A332C", pants="#2E2E2C", shoe="#1E1712",
                  accent="#6B4630", pack="#4E5434", cap="#3A332C", glove="#2E2E2C",
                  hair="#1E1712"),
    "tiles": {"jacket": "jacket", "pants": "plain", "pack": "pack", "shoe": "shoe",
              "face": "face"},
    "look": {
        "sex": "m", "age": "adult", "hair": "short", "skin": "tan",
        "cap": "beanie", "hood": True, "mask": True, "goggles": False,
        "jacket": "heavy", "shirt": "tee", "pants": "cargo", "shoes": "boot",
        "gloves": "full", "pack": "day", "radio": True, "brand": False,
        "scarf": False, "apron": False, "cloak": False, "duster": False,
        "hivis": False, "pads": True, "wraps": True, "headset": False,
        "satchel": False, "toolbelt": False, "weapon": "hammer",
    },
    "gear": ["Hood", "Pack", "Hammer"],
})


def npc(id_, prefix, height, palette, look, tiles=None, size=None):
    h = height
    add({
        "id": id_, "prefix": prefix, "class": "npc",
        "height": h, "atlas": 512, "clips": NPC_CLIPS, "tri_cap": 10000,
        "glb_cap": 1.0 * 1024 * 1024,
        "size": size or (h, 0.50, h + 0.04),
        "palette": palette,
        "tiles": tiles or {"jacket": "jacket", "pants": "plain", "face": "face",
                           "hair": "hair", "shoe": "shoe"},
        "look": look,
        "gear": [],
    })


npc("npc-nathan", "NpcNathan", 1.76, _p(
    shirt="#5A6A58", jacket="#4E5A48", pants="#4E5A48", shoe="#3E281B",
    accent="#C9AA56", pack="#6B4630", cap="#3B2E24", glove="#6B4630", hair="#3B2E24",
), {
    "sex": "m", "age": "young", "hair": "short", "skin": "tan",
    "cap": None, "hood": False, "mask": False, "goggles": False,
    "jacket": "coverall", "shirt": "tee", "pants": "coverall", "shoes": "boot",
    "gloves": None, "pack": None, "radio": False, "brand": False,
    "scarf": False, "apron": False, "cloak": False, "duster": False,
    "hivis": False, "pads": False, "wraps": False, "headset": True,
    "satchel": False, "toolbelt": True, "weapon": None,
})

npc("npc-della", "NpcDella", 1.66, _p(
    shirt="#6A2D3A", jacket="#6A2D3A", pants="#3B2E24", shoe="#3E281B",
    accent="#D6C3A3", pack="#6B4630", cap="#6A2D3A", glove="#C99A72", hair="#3B2E24",
    knit="#6A2D3A",
), {
    "sex": "f", "age": "mid", "hair": "bun", "skin": "tan",
    "cap": None, "hood": False, "mask": False, "goggles": False,
    "jacket": "flannel", "shirt": "tee", "pants": "work", "shoes": "boot",
    "gloves": None, "pack": None, "radio": False, "brand": False,
    "scarf": False, "apron": True, "cloak": False, "duster": False,
    "hivis": False, "pads": False, "wraps": False, "headset": False,
    "satchel": False, "toolbelt": False, "weapon": None,
}, tiles={"jacket": "flannel", "pants": "plain", "face": "face", "hair": "hair",
          "shoe": "shoe", "extra": "apron"})

npc("npc-may-doss", "NpcMayDoss", 1.64, _p(
    shirt="#D6C3A3", jacket="#8C8F63", pants="#5A5348", shoe="#6B4630",
    accent="#C05A32", pack="#7A8565", cap="#8C8F63", glove="#C99A72", hair="#6B4630",
    knit="#8C8F63",
), {
    "sex": "f", "age": "mid", "hair": "tied", "skin": "tan",
    "cap": None, "hood": False, "mask": False, "goggles": False,
    "jacket": "cardigan", "shirt": "tee", "pants": "work", "shoes": "boot",
    "gloves": None, "pack": None, "radio": False, "brand": False,
    "scarf": False, "apron": True, "cloak": False, "duster": False,
    "hivis": False, "pads": False, "wraps": False, "headset": False,
    "satchel": False, "toolbelt": False, "weapon": None,
}, tiles={"jacket": "knit", "knit": "knit", "extra": "apron", "face": "face",
          "hair": "hair", "pants": "plain", "shoe": "shoe"})

npc("npc-curtis-hale", "NpcCurtisHale", 1.80, _p(
    shirt="#5A5348", jacket="#4E5434", pants="#3E342C", shoe="#3E281B",
    accent="#6B4630", pack="#6B4630", cap="#4E5434", glove="#2E2E2C", hair="#2A1C14",
), {
    "sex": "m", "age": "adult", "hair": "short", "skin": "tan",
    "cap": None, "hood": False, "mask": False, "goggles": False,
    "jacket": "field", "shirt": "tee", "pants": "work", "shoes": "boot",
    "gloves": "full", "pack": None, "radio": True, "brand": False,
    "scarf": False, "apron": False, "cloak": False, "duster": False,
    "hivis": False, "pads": False, "wraps": False, "headset": False,
    "satchel": False, "toolbelt": False, "weapon": None,
})

npc("npc-leon-ward", "NpcLeonWard", 1.74, _p(
    shirt="#5A5348", jacket="#4A4744", pants="#4A4744", shoe="#3E281B",
    accent="#6B6F6A", pack="#6B4630", cap="#2E2E2C", glove="#6B4630", hair="#3B2E24",
), {
    "sex": "m", "age": "adult", "hair": "short", "skin": "tan",
    "cap": "ball", "hood": False, "mask": False, "goggles": False,
    "jacket": "coverall", "shirt": "tee", "pants": "coverall", "shoes": "boot",
    "gloves": None, "pack": None, "radio": False, "brand": False,
    "scarf": False, "apron": False, "cloak": False, "duster": False,
    "hivis": False, "pads": False, "wraps": False, "headset": False,
    "satchel": False, "toolbelt": True, "weapon": "wrench",
})

npc("npc-hunter", "NpcHunter", 1.77, _p(
    shirt="#3A332C", jacket="#4A4034", pants="#2E2E2C", shoe="#3E281B",
    accent="#6B4630", pack="#4E5434", cap="#3A332C", glove="#2E2E2C", hair="#1E1712",
), {
    "sex": "m", "age": "adult", "hair": "short", "skin": "tan",
    "cap": None, "hood": True, "mask": True, "goggles": False,
    "jacket": "weathered", "shirt": "tee", "pants": "cargo", "shoes": "boot",
    "gloves": "full", "pack": "day", "radio": False, "brand": False,
    "scarf": True, "apron": False, "cloak": False, "duster": False,
    "hivis": False, "pads": False, "wraps": True, "headset": False,
    "satchel": False, "toolbelt": False, "weapon": None,
})

npc("npc-sam", "NpcSam", 1.40, _p(
    shirt="#D6C3A3", jacket="#7A8565", pants="#5B6B7A", shoe="#6B4630",
    accent="#C05A32", pack="#6E7048", cap="#7A8565", glove="#C99A72", hair="#3B2E24",
), {
    "sex": "m", "age": "child", "hair": "messy", "skin": "tan",
    "cap": None, "hood": True, "mask": False, "goggles": False,
    "jacket": "patched", "shirt": "tee", "pants": "jeans", "shoes": "sneaker",
    "gloves": None, "pack": "day", "radio": False, "brand": False,
    "scarf": False, "apron": False, "cloak": False, "duster": False,
    "hivis": False, "pads": False, "wraps": False, "headset": False,
    "satchel": False, "toolbelt": False, "weapon": None,
}, size=(1.40, 0.42, 1.42))

npc("npc-red-hollis", "NpcRedHollis", 1.70, _p(
    shirt="#D6C3A3", jacket="#6B4630", pants="#3B4A5A", shoe="#3E281B",
    accent="#A33A32", pack="#6B4630", cap="#3B2E24", glove="#6B4630", hair="#6A2D3A",
), {
    "sex": "f", "age": "adult", "hair": "tied", "skin": "tan",
    "cap": "ball", "hood": False, "mask": False, "goggles": False,
    "jacket": "courier", "shirt": "tee", "pants": "jeans", "shoes": "boot",
    "gloves": "fingerless", "pack": None, "radio": False, "brand": False,
    "scarf": True, "apron": False, "cloak": False, "duster": False,
    "hivis": False, "pads": False, "wraps": False, "headset": False,
    "satchel": True, "toolbelt": False, "weapon": None,
})

npc("npc-shepherd", "NpcShepherd", 1.82, _p(
    shirt="#2A1C14", jacket="#2E2A26", pants="#2A1C14", shoe="#1E1712",
    accent="#4E5434", pack="#3A332C", cap="#2E2A26", glove="#2E2E2C", hair="#1E1712",
), {
    "sex": "m", "age": "adult", "hair": "short", "skin": "tan",
    "cap": None, "hood": True, "mask": False, "goggles": False,
    "jacket": "cloak", "shirt": "tee", "pants": "work", "shoes": "boot",
    "gloves": "full", "pack": None, "radio": False, "brand": False,
    "scarf": False, "apron": False, "cloak": True, "duster": False,
    "hivis": False, "pads": False, "wraps": False, "headset": False,
    "satchel": False, "toolbelt": False, "weapon": None,
})

npc("npc-tollman", "NpcTollman", 1.82, _p(
    shirt="#5A5348", jacket="#3E4A54", pants="#3A332C", shoe="#1E1712",
    accent="#C9AA56", pack="#6B4630", cap="#3E4A54", glove="#2E2E2C", hair="#2A1C14",
), {
    "sex": "m", "age": "adult", "hair": "buzz", "skin": "tan",
    "cap": "ball", "hood": False, "mask": False, "goggles": False,
    "jacket": "crew", "shirt": "tee", "pants": "work", "shoes": "boot",
    "gloves": "full", "pack": None, "radio": True, "brand": False,
    "scarf": False, "apron": False, "cloak": False, "duster": False,
    "hivis": True, "pads": False, "wraps": False, "headset": False,
    "satchel": False, "toolbelt": True, "weapon": None,
}, tiles={"jacket": "hivis", "seal": "seal", "face": "face", "pants": "plain",
          "shoe": "shoe", "hair": "hair"})

npc("npc-vernon-pike", "NpcVernonPike", 1.90, _p(
    shirt="#3A332C", jacket="#2E2A26", pants="#2A1C14", shoe="#1E1712",
    accent="#C9AA56", pack="#3A332C", cap="#2E2A26", glove="#2E2E2C", hair="#6B6F6A",
), {
    "sex": "m", "age": "mid", "hair": "short", "skin": "tan",
    "cap": None, "hood": False, "mask": False, "goggles": False,
    "jacket": "duster", "shirt": "tee", "pants": "work", "shoes": "boot",
    "gloves": "full", "pack": None, "radio": False, "brand": False,
    "scarf": False, "apron": False, "cloak": False, "duster": True,
    "hivis": True, "pads": False, "wraps": False, "headset": False,
    "satchel": False, "toolbelt": False, "weapon": None,
}, tiles={"jacket": "plain", "seal": "seal", "hivis": "hivis", "face": "face",
          "pants": "plain", "shoe": "shoe", "hair": "hair"},
   size=(1.90, 0.62, 1.94))


CAST_IDS = list(SPECS.keys())
EARLY_NPC_IDS = [
    "npc-nathan", "npc-della", "npc-may-doss", "npc-curtis-hale",
    "npc-leon-ward", "npc-hunter",
]
LATE_NPC_IDS = [
    "npc-sam", "npc-red-hollis", "npc-shepherd", "npc-tollman", "npc-vernon-pike",
]
