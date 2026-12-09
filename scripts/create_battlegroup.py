"""Add our Polish 1939 units and their battlegroup to a freshly created Steel Division mod.

  python create_battlegroup.py <path to the mod folder>

Run it once, on a new mod. Nothing outside that folder is changed. The script copies game
definitions at run time, so the repository contains no game data.

Each unit copies existing game entries, named in data/units.toml: unit_base for the unit data
(Cromwell V POL for the 7TP, M3A3 Stuart POL for the TKS ace, 6-pdr POL for the wz. 36 gun),
weapon_base for weapons, firing effects and depiction (Stuart for the 7TP, Panzer II C for the
TKS with the 20 mm gun, M3 37 mm with its crew and animations for the wz. 36, Opel Blitz for the Fiat
621L truck, whose unit data come from the Polish Bedford). The battlegroup
copies the 1st Polish Armoured Division.

All numbers and texts that may be tuned (price, speed, armour, ammunition, rates of fire,
accuracy, range, names and descriptions) are read from data/units.toml.
"""

import glob
import math
import os
import re
import sys
import tomllib
import uuid

MOD = os.path.abspath(sys.argv[1])
DATA = os.path.join(MOD, "GameData")
GAMEPLAY = os.path.join(DATA, "Gameplay")
GENERATED = os.path.join(GAMEPLAY, "Gfx", "Generated")

# Every number and text that a user may want to change lives in data/units.toml.
SETTINGS_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "units.toml")
with open(SETTINGS_PATH, "rb") as _handle:
    SETTINGS = tomllib.load(_handle)
VARIANTS = SETTINGS["units"]
AMMO = SETTINGS["ammo"]
# Each unit copies its unit data from unit_base and its weapons, effects and depiction from
# weapon_base (both game entries); layout says how the weapon list is rebuilt.
UNIT_BASES = sorted({info["unit_base"] for info in VARIANTS.values()})
# Model and depiction definitions of all our units are appended to these game files.
MODEL_FILE_BASE = "Stuart_M3A3_POL"


def fire_base(info):
    """The game entry whose weapons and firing effects a unit copies: weapon_base, unless
    fire_base names another (a gun with the look and animations of one gun and the weapons of
    another)."""
    return info.get("fire_base", info["weapon_base"])


def units_of(base):
    return [name for name, info in VARIANTS.items() if info["unit_base"] == base]


def salvos_of(unit, ammo):
    """Rounds from the settings turned into the game's salvo count."""
    rounds = VARIANTS[unit]["ammo"][ammo]
    per_salvo = AMMO[ammo]["rounds_per_salvo"]
    if rounds % per_salvo:
        print("note: %s %s: %d rounds is not a whole number of salvos of %d" % (unit, ammo, rounds, per_salvo))
    return max(1, round(rounds / per_salvo))
PACKS = [  # name, unit, phase, experience (0-3), units in the pack, cards, factory
    ("Descriptor_Deck_Pack_POL_7TP_JW_A", "TP7_JW_POL", 0, 1, 2, 3, "Tank"),
    ("Descriptor_Deck_Pack_POL_7TP_JW_B", "TP7_JW_POL", 1, 1, 3, 2, "Tank"),
    ("Descriptor_Deck_Pack_POL_7TP_DW_A", "TP7_DW_POL", 0, 0, 3, 2, "Tank"),
    # The ace: a single elite (three-star) tankette, one card, in the reconnaissance tab.
    ("Descriptor_Deck_Pack_POL_TKS20_Orlik", "TKS20_ACE_POL", 0, 3, 1, 1, "Reco"),
    # PZL P.11c: one fighter per card, trained pilots (experience 1), three cards.
    ("Descriptor_Deck_Pack_POL_P11C", "P11C_POL", 0, 1, 1, 3, "Air"),
    # Bofors wz. 36: two guns per card, each with its tractor (transporter in data/units.toml), as the 6-pdr.
    ("Descriptor_Deck_Pack_POL_WZ36", "WZ36_POL", 0, 0, 2, 3, "AT"),
    # Bofors 40 mm wz. 36: one gun with its Fiat tractor per card, two cards, anti-aircraft tab.
    ("Descriptor_Deck_Pack_POL_B40WZ36", "B40WZ36_POL", 0, 0, 1, 2, "DCA"),
    # 100 mm wz. 14/19 howitzer: two guns with Fiat tractors per card, as the leFH 14/19(t) packs.
    ("Descriptor_Deck_Pack_POL_HOW100", "HOW100_POL", 0, 0, 2, 2, "Art"),
    # Polski Fiat 508 Lazik with the rkm wz. 28: two cars per card, reconnaissance tab.
    ("Descriptor_Deck_Pack_POL_LAZIK", "LAZIK_POL", 0, 0, 2, 2, "Reco"),
    # PZL.43A light bomber: one aircraft per card, two cards.
    # Polski Fiat 621L supply trucks, in the phases and numbers of the game's Bedford supply packs.
    ("Descriptor_Deck_Pack_POL_PF621LZ_A", "PF621LZ_POL", 0, 0, 1, 2, "Support"),
    ("Descriptor_Deck_Pack_POL_PF621LZ_B", "PF621LZ_POL", 1, 0, 2, 3, "Support"),
    ("Descriptor_Deck_Pack_POL_PF621LZ_C", "PF621LZ_POL", 2, 0, 3, 3, "Support"),
    # Commanders: a platoon leader's 7TP (tank tab, as the game's command Stuart) and an infantry
    # platoon leader's squad with its car (infantry tab, as the game's rifle leaders).
    ("Descriptor_Deck_Pack_POL_TP7_DOW", "TP7_DOW_POL", 0, 1, 1, 2, "Tank"),
    ("Descriptor_Deck_Pack_POL_DOW39", "DOW39_POL", 0, 1, 1, 3, "Infanterie"),
    # Tankettes and armoured cars of the reconnaissance units.
    ("Descriptor_Deck_Pack_POL_TK3", "TK3_POL", 0, 0, 3, 2, "Reco"),
    ("Descriptor_Deck_Pack_POL_TKS", "TKS_POL", 0, 0, 3, 2, "Reco"),
    ("Descriptor_Deck_Pack_POL_WZ34_CKM", "WZ34_CKM_POL", 0, 0, 2, 2, "Reco"),
    ("Descriptor_Deck_Pack_POL_WZ34_37", "WZ34_37_POL", 0, 0, 1, 2, "Reco"),
    ("Descriptor_Deck_Pack_POL_WZ28_CKM", "WZ28_CKM_POL", 0, 0, 2, 1, "Reco"),
    ("Descriptor_Deck_Pack_POL_WZ28_37", "WZ28_37_POL", 0, 0, 1, 1, "Reco"),
    # Scouts of 1939 on Sokol 1000 motorcycles: one patrol per card, three cards.
    ("Descriptor_Deck_Pack_POL_ZWIAD39", "ZWIAD39_POL", 0, 1, 1, 3, "Reco"),
    # Anti-tank rifle wz. 35 teams: two teams per card, three cards.
    ("Descriptor_Deck_Pack_POL_UR39", "UR39_POL", 0, 0, 2, 3, "AT"),
    # Riflemen of September 1939: two squads per card, three cards.
    ("Descriptor_Deck_Pack_POL_STRZ39", "STRZ39_POL", 0, 0, 2, 3, "Infanterie"),
    # Renault FT: three old tanks per card, one card.
    ("Descriptor_Deck_Pack_POL_FT17", "FT17_POL", 0, 0, 3, 1, "Tank"),
    # Renault R35 of the 21st Light Tank Battalion: two tanks per card, two cards.
    # Maxim wz. 1910 heavy machine gun: two guns per card, two cards.
    ("Descriptor_Deck_Pack_POL_MAXIM", "MAXIM_POL", 0, 0, 2, 2, "Infanterie"),
    # Ckm wz. 30, the standard heavy machine gun: two guns per card, three cards.
    ("Descriptor_Deck_Pack_POL_CKM30", "CKM30_POL", 0, 0, 2, 3, "Infanterie"),
    # 81 mm wz. 31 mortar: two mortars per card, carried by their crews, two cards.
    ("Descriptor_Deck_Pack_POL_MOZ81", "MOZ81_POL", 0, 0, 2, 2, "Art"),
    # 75 mm wz. 1897 field gun: two guns with Fiat tractors per card, two cards.
    ("Descriptor_Deck_Pack_POL_ARM75", "ARM75_POL", 0, 0, 2, 2, "Art"),
    ("Descriptor_Deck_Pack_POL_R35", "R35_POL", 0, 0, 2, 2, "Tank"),
    ("Descriptor_Deck_Pack_POL_PZL43A", "PZL43A_POL", 0, 1, 1, 2, "Air"),
    # PZL.37B Los medium bomber: one aircraft, one card.
    ("Descriptor_Deck_Pack_POL_PZL37B", "PZL37B_POL", 0, 1, 1, 1, "Air"),
]
DIVISION = "Descriptor_Deck_Division_POL_Grupa_7TP_MULTI"
DIVISION_BASE = "Descriptor_Deck_Division_POL_1st_Armored_MULTI"
TEXTS = SETTINGS["texts"]
MARKER = "// 7TP mod: generated by create_battlegroup.py"


def path_of(*parts):
    return os.path.join(GAMEPLAY, *parts)


def read(path):
    with open(path, "rb") as handle:
        return handle.read().decode("latin-1")


def write(path, text):
    with open(path, "wb") as handle:
        handle.write(text.encode("latin-1"))


def new_guid(owner, old):
    return str(uuid.uuid5(uuid.NAMESPACE_URL, "7tp-steel-division/%s/%s" % (owner, old.lower())))


def fresh_guids(text, owner):
    return re.sub(r"GUID:\{([0-9a-fA-F-]+)\}", lambda m: "GUID:{%s}" % new_guid(owner, m.group(1)), text)


def skip(text, i):
    """Skip a comment or string starting at i, or return i unchanged."""
    if text.startswith("//", i):
        j = text.find("\n", i)
        return len(text) if j < 0 else j
    for opening, closing in (("/*", "*/"), ("(*", "*)")):
        if text.startswith(opening, i):
            j = text.find(closing, i + 2)
            return len(text) if j < 0 else j + 2
    if text[i] in "'\"":
        j = text.find(text[i], i + 1)
        return len(text) if j < 0 else j + 1
    return i


def matching(text, opening):
    """Index just after the bracket that closes the one at `opening`."""
    depth, i = 0, opening
    while i < len(text):
        after = skip(text, i)
        if after != i:
            i = after
            continue
        if text[i] in "([{":
            depth += 1
        elif text[i] in ")]}":
            depth -= 1
            if depth == 0:
                return i + 1
        i += 1
    raise ValueError("Unbalanced brackets")


def statements(text):
    """Top-level `name is value` statements as (name, start, end)."""
    pattern = re.compile(r"(?:(?:export|private)\s+)?(\w+)\s+is\b")
    out, i = [], 0
    while i < len(text):
        after = skip(text, i)
        if after != i:
            i = after
            continue
        if text[i] in "([{":
            i = matching(text, i)
            continue
        if i == 0 or text[i - 1] in " \t\r\n)]":
            match = pattern.match(text, i)
            if match:
                j = match.end()
                while text[j] in " \t\r\n":
                    j += 1
                if text[j] in "'\"":
                    end = skip(text, j)
                else:
                    k = j
                    while text[k] not in "([{'\"\r\n":
                        k += 1
                    while text[k] in " \t\r\n":
                        k += 1
                    end = matching(text, k) if text[k] in "([{" else k
                out.append((match.group(1), match.start(), end))
                i = end
                continue
        i += 1
    return out


def get_object(text, name):
    for found, start, end in statements(text):
        if found == name:
            return text[start:end]
    raise KeyError(name)


def set_field(text, key, value):
    text, count = re.subn(r"(?m)^(\s*" + key + r"\s*=\s*).*?(\s*)$", lambda m: m.group(1) + str(value) + m.group(2), text)
    if not count:
        raise KeyError(key)
    return text


def append(path, blocks):
    if blocks:
        text = read(path)
        write(path, text.rstrip() + "\r\n\r\n" + MARKER + "\r\n" + "\r\n\r\n".join(blocks) + "\r\n")


def list_items(text, key):
    """Span and top-level items of `key = [ ... ]`."""
    match = re.search(key + r"\s*=\s*\[", text)
    opening = match.end() - 1
    closing = matching(text, opening)
    items, i, start = [], opening + 1, None
    while i < closing - 1:
        after = skip(text, i)
        if after != i:
            i = after
            continue
        if text[i] in "([{":
            end = matching(text, i)
            if start is not None:
                items.append(text[start:end])
                start = None
            i = end
            continue
        if text[i].isalpha() and start is None:
            start = i
        i += 1
    return opening, closing, items


def turret_text(turret, tag_number, weapon_number, salvo, effect, rotation):
    for key in ("AimingPriority", "MasterTurretIndex"):
        turret = re.sub(r"(?m)^\s*" + key + r"\s*=.*\r?\n", "", turret)
    # An independent turret needs its own targeting properties, as in the game's own tanks.
    turret = set_field(turret, "FlyingTimeAndHitPhysicalPropertyName", "'FlyingTimeAndHit%d'" % tag_number)
    turret = set_field(turret, "TargetPositionPhysicalPropertyName", "'TargetPositionTurret%d'" % tag_number)
    turret = set_field(turret, "AngleRotationMax", rotation)
    turret = set_field(turret, "Tag", "'tourelle%d'" % tag_number)
    turret = set_field(turret, "TagIndex", tag_number)
    turret = set_field(turret, "TagIndexForMissileStart", tag_number)
    turret = set_field(turret, "EffectTag", "'weapon_effet_tag%d'" % effect)
    turret = set_field(turret, "SalvoStockIndex", salvo)
    # The unit panel groups identical weapons: same interface slot, total number of barrels.
    turret = set_field(turret, "SalvoStockIndex_ForInterface", 0)
    return set_field(turret, "WeaponNumber_ForInterface", weapon_number)


def weapon_descriptor(source, name, info):
    # Ammunition first: some game ammunition has the gun's name in its own (Ammo_Howz_leFH_14_19_100mm).
    text = source
    # Ammunition named for this unit (replace_ammo: base ammunition -> ours) goes before the general rule.
    for old, new in info.get("replace_ammo", {}).items():
        text = re.sub(r"~/%s\b" % re.escape(old), "~/" + new, text)
    # The base's ammunition becomes ours (copy_of in data/units.toml).
    for new, a in AMMO.items():
        if a.get("only_by_replace_ammo"):
            continue  # shares its copy_of with another entry; units ask for it by replace_ammo
        text = re.sub(r"~/%s\b" % re.escape(a["copy_of"]), "~/" + new, text)
    text = text.replace(fire_base(info), name)
    opening, closing, turrets = list_items(text, "TurretDescriptorList")
    if "stocks" not in info and info["layout"] not in ("vehicle", "infantry"):
        raise ValueError("%s: only the vehicle and infantry layouts may leave out stocks" % name)
    # Ammunition stocks come from data/units.toml, in rounds; see salvos_of.
    if "stocks" not in info:
        # The base's own weapons and stocks, unchanged; keep_turrets leaves some of them out
        # (a model without the base's coaxial machine gun).
        if "keep_turrets" in info:
            kept = [turrets[i] for i in info["keep_turrets"]]
            if "gun_traverse_deg" in info:
                # Our model's turret turns differently from the base's mount (a full circle
                # instead of a pintle's arc).
                kept[0] = set_field(kept[0], "AngleRotationMax", round(math.radians(info["gun_traverse_deg"]), 6))
            if info.get("no_gunner"):
                kept = [re.sub(r"(?m)^[ \t]*IKIndex[ \t]*=.*\r?\n", "", turret) for turret in kept]
            text = text[:opening + 1] + "\r\n        " + ",\r\n        ".join(kept) + "\r\n    " + text[closing - 1:]
        if "salvos" in info:
            # The stocks as the game counts them (salvos), in the base's order.
            salvos = list(info["salvos"]) + [-1] * (29 - len(info["salvos"]))
            text = re.sub(r"Salves\s*=\s*\[.*?\]", "Salves               = [ " + ", ".join(str(v) for v in salvos) + " ]",
                          text, count=1, flags=re.S)
        return text
    salvos = [salvos_of(name, ammo) for ammo in info["stocks"]]
    layout = info["layout"]
    if layout == "tp7_jw":
        # Stuart: gun with AP and HE, then the coaxial machine gun.
        kept = [turrets[0], set_field(turrets[1], "WeaponNumber_ForInterface", 1)]
    elif layout == "tp7_dw":
        mg = turrets[1]
        kept = [turret_text(mg, 1, 2, 0, 1, 2.09439510239), turret_text(mg, 2, 2, 1, 2, 2.09439510239)]
    elif layout == "tks20":
        # Panzer II: the 20 mm gun only; in the TKS it sits in a ball mount with little traverse.
        kept = [set_field(turrets[0], "AngleRotationMax", round(math.radians(info["gun_traverse_deg"]), 6))]
    elif layout == "tk_mg":
        # Panzer II: its coaxial machine gun alone, as the tankette's only weapon in a ball mount.
        kept = [turret_text(turrets[1], 1, 1, 0, 1, round(math.radians(info["gun_traverse_deg"]), 6))]
    elif layout in ("aircraft", "vehicle"):
        # The base aircraft's fixed guns as they are (only the ammunition changes).
        kept = turrets
        if info.get("no_gunner"):
            # Our model has no gunner figure, so the turret gets no hands to place on the gun.
            kept = [re.sub(r"(?m)^[ \t]*IKIndex[ \t]*=.*\r?\n", "", turret) for turret in kept]
    elif layout == "gun":
        # Towed gun (M3 37 mm): its one gun, with the traverse of our gun's carriage.
        kept = [set_field(turrets[0], "AngleRotationMax", round(math.radians(info["gun_traverse_deg"]), 6))]
    else:
        raise ValueError("Unknown layout " + layout)
    text = text[:opening + 1] + "\r\n        " + ",\r\n        ".join(kept) + "\r\n    " + text[closing - 1:]
    salvos += [-1] * (29 - len(salvos))
    return re.sub(r"Salves\s*=\s*\[.*?\]", "Salves               = [ " + ", ".join(str(v) for v in salvos) + " ]", text, count=1, flags=re.S)


REMOVED_TURRETS = {"tp7_jw": ("tourelle3", "tourelle4"), "tp7_dw": ("tourelle3", "tourelle4"), "tks20": ("tourelle4",),
                   "tk_mg": ("tourelle4",),
                   "aircraft": (), "gun": (), "truck": (), "vehicle": (), "infantry": ()}


def operators(source, name, info):
    text = source.replace(info["weapon_base"], name)
    for turret in REMOVED_TURRETS[info["layout"]] + tuple(info.get("remove_operators", ())):
        at = text.find("OperatorId = '%s'" % turret)
        start = text.rfind("TCosmeticTurretOperatorDesc", 0, at)
        end = matching(text, text.index("(", start))
        while text[end] in " \t\r\n,":
            end += 1
        text = text[:start] + text[end:]
    return text


def build_weapons():
    path = os.path.join(GENERATED, "WeaponDescriptor.ndf")
    text = read(path)
    # Unarmed trucks (layout "truck") have no weapon descriptor, as their game bases.
    append(path, [weapon_descriptor(get_object(text, "WeaponDescriptor_" + fire_base(info)), name, info)
                  for name, info in VARIANTS.items() if info["layout"] != "truck"])

    path = os.path.join(GENERATED, "Ammunition.ndf")
    text = read(path)
    blocks = []
    for new, a in AMMO.items():
        old = a["copy_of"]
        block = fresh_guids(get_object(text, old).replace(old, new), new)
        block = set_field(block, "Name", "'%s'" % a["name"])
        # Every other field is optional: what is missing stays as in the copied entry.
        fields = {}
        if "caliber" in a:
            fields["Caliber"] = "'%s'" % a["caliber"]
        if "range_m" in a:
            fields["PorteeMaximale"] = "((%d) * Metre)" % round(a["range_m"] * 5)  # the game shows a fifth
        for key, field in (("seconds_between_shots", "TempsEntreDeuxTirs"), ("seconds_between_salvos", "TempsEntreDeuxSalves")):
            if key in a:
                fields[field] = float(a[key])
        for key, field in (("shots_per_salvo", "NbTirParSalves"), ("rounds_per_salvo", "AffichageMunitionParSalve")):
            if key in a:
                fields[field] = a[key]
        if "penetration" in a:
            fields["Arme"] = "EArmeType/AP_%d" % a["penetration"]
        if a.get("shots_per_salvo") == 1 and "seconds_between_shots" in a:
            # Single-shot guns: the firing effect follows the shot (machine guns keep their tracer rate).
            fields["TempsEntreDeuxFx"] = float(a["seconds_between_shots"])
        # Any other field of the game's entry, written as it stands in the NDF (set = { ... }).
        fields.update(a.get("set", {}))
        for key, value in fields.items():
            block = set_field(block, key, value)
        for modifier, key in (("Idling", "accuracy"), ("Moving", "accuracy_moving")):
            if key not in a:
                continue
            block, count = re.subn(r"(\(EBaseHitValueModifier/%s,\s*)[-\d.]+" % modifier,
                                   lambda m: m.group(1) + str(float(a[key])), block)
            if count != 1:
                raise KeyError("%s accuracy in %s" % (modifier, new))
        blocks.append(block)
    append(path, blocks)

    path = os.path.join(GENERATED, "GeneratedDepictionUnitOperatorBlock.ndf")
    text = read(path)
    # Infantry has no operator block: its soldiers are animated by the squad depiction.
    append(path, [operators(get_object(text, "Operators_" + info["weapon_base"]), name, info)
                  for name, info in VARIANTS.items() if info["layout"] != "infantry"])

    path = os.path.join(GENERATED, "GeneratedDepictionUnitWeaponBlock.ndf")
    text = read(path)
    blocks = []
    for name, info in VARIANTS.items():
        base = fire_base(info)
        weapon = lambda n: get_object(text, "Weapon_%s_weapon%d_slot1" % (base, n))
        if info["layout"] == "tp7_jw":
            blocks += [weapon(n).replace(base, name) for n in (1, 2, 3)]
            blocks.append("Weapons_%s is MAP\r\n[\r\n"
                          "    ( [ 'weapon_effet_tag1', 'tir', '1' ], Weapon_%s_weapon1_slot1 ),\r\n"
                          "    ( [ 'weapon_effet_tag2', 'tir', '1' ], Weapon_%s_weapon2_slot1 ),\r\n"
                          "    ( [ 'weapon_effet_tag3', 'tir_c', '1' ], Weapon_%s_weapon3_slot1 ),\r\n]" % ((name,) * 4))
        elif info["layout"] == "tp7_dw":
            mg = weapon(3).replace(base, name).replace("weapon3_slot1", "weapon2_slot1")
            first = mg.replace("weapon2_slot1", "weapon1_slot1").replace("Fx_tourelle2_tir_01", "Fx_tourelle1_tir_01").replace("TurretIndexAsString = '2'", "TurretIndexAsString = '1'")
            blocks += [first, mg]
            blocks.append("Weapons_%s is MAP\r\n[\r\n"
                          "    ( [ 'weapon_effet_tag1', 'tir_c', '1' ], Weapon_%s_weapon1_slot1 ),\r\n"
                          "    ( [ 'weapon_effet_tag2', 'tir_c', '1' ], Weapon_%s_weapon2_slot1 ),\r\n]" % ((name,) * 3))
        elif info["layout"] == "tks20":
            # Panzer II firing effects of the 20 mm gun (AP and HE), on turret 1.
            blocks += [weapon(n).replace(base, name) for n in (1, 2)]
            blocks.append("Weapons_%s is MAP\r\n[\r\n"
                          "    ( [ 'weapon_effet_tag1', 'tir_c', '1' ], Weapon_%s_weapon1_slot1 ),\r\n"
                          "    ( [ 'weapon_effet_tag2', 'tir_c', '1' ], Weapon_%s_weapon2_slot1 ),\r\n]" % ((name,) * 3))
        elif info["layout"] == "tk_mg":
            # Panzer II firing effect of the machine gun (its turret 4), moved to turret 1.
            blocks.append(weapon(4).replace(base, name).replace("weapon4_slot1", "weapon1_slot1")
                          .replace("Fx_tourelle4_tir_01", "Fx_tourelle1_tir_01").replace("TurretIndexAsString = '4'", "TurretIndexAsString = '1'"))
            blocks.append("Weapons_%s is MAP\r\n[\r\n"
                          "    ( [ 'weapon_effet_tag1', 'tir_c', '1' ], Weapon_%s_weapon1_slot1 ),\r\n]" % ((name,) * 2))
        elif info["layout"] == "infantry":
            # One map for the squad and one for every weapon held in the hands.
            wanted = re.compile(r"Weapons_%s(_Arme_\d+)?$" % re.escape(base))
            for found, start, end in statements(text):
                if wanted.match(found):
                    blocks.append(text[start:end].replace(base, name))
        elif info["layout"] in ("aircraft", "gun", "truck", "vehicle"):
            # Every firing effect of the base (one per gun), with other guns' effects where
            # replace_fx says so (e.g. Hispano cannons -> Browning machine guns).
            effects = get_object(text, "Weapons_" + base)
            used = re.findall(r"\bWeapon_%s_weapon\d+_slot\d+\b" % re.escape(base), effects)
            new_blocks = [get_object(text, n) for n in dict.fromkeys(used)] + [effects]
            for block in new_blocks:
                # Only the names of the effects: the sounds and effects they use may carry the gun's
                # name too (FXWeapon_Howz_leFH_14_19_100mm) and stay the game's.
                block = re.sub(r"\b(Weapons?_)%s(?=_weapon|\b)" % re.escape(base), lambda m: m.group(1) + name, block)
                for old, new in info.get("replace_fx", {}).items():
                    block = block.replace(old, new)
                blocks.append(block)
    append(path, blocks)


def gun_depiction(source, name, info):
    """The whole depiction file of a towed gun (M3 37 mm): crew boxes, two servants with their
    animations, the gun with its animation tree and turret operator. Everything is renamed;
    the crew boxes become ours, the servants Polish; the gun keeps the base's animations, which
    is why our model has the base's pivots."""
    base, stem = info["weapon_base"], info["model"]
    folder = "\\".join(info["asset_folder"].split("/"))
    text = source.replace(base, name)
    own_boxes = "ModelFile_Boites_%s is 'GameData:Assets\\3D\\Units\\%s\\%s\\Boites_%s.Ase2NdfBin'" % (name, folder, stem, stem)
    boxes = re.search(r"(?m)^(ModelFile_Boites_\w+)\s+is\s+'[^']*'", text)
    if boxes:
        text = text.replace(boxes.group(0), own_boxes)
        used = boxes.group(1)
    else:
        # Some depictions use the crew boxes defined in another file (the Polish Bofors 40 mm
        # uses the American one); ours are defined here.
        usage = re.search(r"\bModelFile_Boites_\w+\b", re.sub(r"//[^\n]*", "", text))
        if not usage:
            raise RuntimeError("No crew boxes in the depiction of " + base)
        used = usage.group(0)
        text = own_boxes + "\r\n\r\n" + text
    text = re.sub(r"\b%s\b" % used, "ModelFile_Boites_" + name, text)
    # The crew boxes are our file, compiled into the mod: like every mod mesh they need
    # CivMask/MeshModding (with the base's CivMask/OTAN the game crashed). The servants stay on
    # the base's template, because they are the game's own meshes.
    template = "TemplateMeshDescriptor_" + name
    if not re.search(r"(?m)^template %s \[" % template, text):
        raise RuntimeError("No mesh template in the depiction of " + base)
    text = ("template %s_Modding [ ModelFile ] is TResourceMultiMaterialMeshWithLod\r\n(\r\n    FileName = <ModelFile>\r\n"
            "    CivMask = CivMask/MeshModding\r\n    TypeMask = TypeMask/Infanterie\r\n)\r\n\r\n" % template) + text
    text, count = re.subn(r"\b%s(\(\s*ModelFile\s*=\s*ModelFile_Boites_)" % template, template + r"_Modding\1", text)
    if not count:
        raise RuntimeError("Crew boxes not found in the facade of " + base)
    # Crew: the game's Polish gunners (Polish_Rifle and Polish_Rifle_2).
    text = re.sub(r"\bModelFile_Servant_AT(_Secondary)?\b", lambda m: "ModelFile_Servant_AT_POL" + (m.group(1) or ""), text)
    return text


def build_infantry():
    """A squad copied from a game squad (layout "infantry"): the soldiers' model files, the firing
    effects of each weapon and the squad depiction with the weapons held in the hands. The
    soldiers are our files (figures: suffix of the base's ModelFile_ name -> file stem in the
    model folder), so their mesh template gets CivMask/MeshModding like every mod mesh."""
    squads = {name: info for name, info in VARIANTS.items() if info["layout"] == "infantry"}
    if not squads:
        return
    files = path_of("Gfx", "Units", "Common", "Gfx_infanterie.ndf")
    text = read(files)
    lines = []
    for name, info in squads.items():
        base = info["weapon_base"]
        folder = "\\".join(info["asset_folder"].split("/") + [info["model"]])
        suffixes = re.findall(r"(?m)^export ModelFile_%s(\w*) is " % re.escape(base), text)
        if not suffixes:
            raise RuntimeError("No soldier models of " + base)
        for suffix in suffixes:
            low = suffix.endswith("_LOW")
            figure = info["figures"][suffix[:-4] if low else suffix]
            lines.append("export ModelFile_%s%s is 'GameData:Assets\\3D\\Units\\%s\\%s%s.Ase2NdfBin'"
                         % (name, suffix, folder, figure, "_LOW" if low else ""))
    append(files, ["\r\n".join(lines)])

    # Our own hand weapons ([hand_weapons] in data/units.toml): the model file and a depiction
    # template copied from a game weapon's. The squads ask for them by depiction_replace
    # ("Gfx_Sten(" -> "Gfx_Mors("). The mesh is a mod file, so its template has
    # CivMask/MeshModding whatever mask the squad passes.
    weapons = SETTINGS.get("hand_weapons", {})
    if weapons:
        append(files, ["\r\n".join("export ModelFile_%s is 'GameData:Assets\\3D\\Units\\%s\\%s\\%s.Ase2NdfBin'"
                                    % (name, "\\".join(w["asset_folder"].split("/")), w["model"], w["model"])
                                    for name, w in weapons.items())])
        path = os.path.join(GENERATED, "Infanterie", "GeneratedDepictionInfantryWeapons.ndf")
        text = read(path)
        blocks = []
        for name, w in weapons.items():
            base = w["copy_of"]
            for kind in ("TemplateMeshDescriptor_", "Gfx_"):
                start = re.search(r"(?m)^template %s%s\s*\[" % (kind, re.escape(base)), text)
                if not start:
                    raise RuntimeError("No template %s%s for the hand weapon %s" % (kind, base, name))
                end = matching(text, text.index("(", matching(text, text.index("[", start.start()))))
                block = text[start.start():end]
                block = re.sub(r"\b(TemplateMeshDescriptor_|Gfx_|ModelFile_)%s\b" % re.escape(base), r"\g<1>" + name, block)
                if kind == "TemplateMeshDescriptor_":
                    block = set_field(block, "CivMask", "CivMask/MeshModding")
                blocks.append(block)
        append(path, blocks)

    effects = os.path.join(GENERATED, "Infanterie", "GeneratedInfanterieWeaponsUnites.ndf")
    text = read(effects)
    blocks = []
    for name, info in squads.items():
        wanted = re.compile(r"Weapon_%s_\d+$" % re.escape(info["weapon_base"]))
        for found, start, end in statements(text):
            if wanted.match(found):
                block = text[start:end].replace(info["weapon_base"], name)
                for old, new in info.get("replace_fx", {}).items():
                    block = block.replace(old, new)
                blocks.append(block)
    append(effects, blocks)

    depiction = os.path.join(GENERATED, "Infanterie", "GeneratedDepictionInfantry.ndf")
    text = read(depiction)
    blocks = []
    for name, info in squads.items():
        base = info["weapon_base"]
        template = re.search(r"(?m)^template TemplateMeshDescriptor_%s \[" % re.escape(base), text)
        if not template:
            raise RuntimeError("No mesh template of " + base)
        end = matching(text, text.index("(", template.end()))
        own = [text[template.start():end].replace("CivMask/OTAN", "CivMask/MeshModding")]
        wanted = re.compile(r"(SubDepiction_%s_\d+|Gfx_%s_Squad)$" % (re.escape(base), re.escape(base)))
        own += [text[start:stop] for found, start, stop in statements(text) if wanted.match(found)]
        if len(own) < 3:
            raise RuntimeError("Squad depiction of %s not found" % base)
        for block in own:
            block = block.replace(base, name)
            for old, new in info.get("depiction_replace", {}).items():
                block = block.replace(old, new)
            blocks.append(block)
    append(depiction, blocks)


def build_models():
    targets = {}  # (model file, depiction file) -> (models, depictions)
    for name, info in VARIANTS.items():
        if info["layout"] == "infantry":
            continue  # see build_infantry
        base = info["weapon_base"]
        source = glob.glob(path_of("Gfx", "Units", "*", "*", base + "_Depiction.ndf"))
        if not source:
            raise RuntimeError("No depiction file for " + base)
        # Our entries go next to the game's own: tanks and aircraft into the Stuart POL files,
        # guns into those of their unit base (Polish 6-pdr), where the gun templates are seen.
        owner = info["unit_base"] if info["layout"] == "gun" else MODEL_FILE_BASE
        owner_path = glob.glob(path_of("Gfx", "Units", "POL", "*", owner + ".ndf"))[0]
        models, depictions = targets.setdefault((owner_path, owner_path[:-4] + "_Depiction.ndf"), ([], []))
        if info["layout"] == "gun":
            depiction = gun_depiction(read(source[0]), name, info)
        else:
            depiction = get_object(read(source[0]), "Gfx_" + base)
        stem = info["model"]
        folder_ = "\\".join(info.get("asset_folder", "POL/Char").split("/"))  # as in scripts/export_models.py
        models.append("export ModelFile_%s is 'GameData:Assets\\3D\\Units\\%s\\%s\\%s.Ase2NdfBin'" % (name, folder_, stem, stem))
        files = [("", "ModelFile_" + name), ("_MID", "'GameData:Assets\\3D\\Units\\%s\\%s\\%s_MID.Ase2NdfBin'" % (folder_, stem, stem)),
                 ("_LOW", "'GameData:Assets\\3D\\Units\\%s\\%s\\%s_LOW.Ase2NdfBin'" % (folder_, stem, stem))]
        if info.get("train_model"):
            # Aircraft: the "Landing Gear" sub-depiction of the base loads <model>_train. Even with a
            # fixed gear (the game's Storch) that file holds the Train_Avant / Train_Arriere points
            # the game stands the aircraft on in the showroom; without it the aircraft sinks.
            files.append(("_train", "'GameData:Assets\\3D\\Units\\%s\\%s\\%s_train.Ase2NdfBin'" % (folder_, stem, stem)))
        for suffix, file_name in files:
            models.append("Modele_%s%s is TResourceMultiMaterialMeshWithLod\r\n(\r\n    FileName = %s\r\n    CivMask =  CivMask/MeshModding\r\n"
                          "    TypeMask = TypeMask/Char\r\n)" % (name, suffix, file_name))
        block = depiction.replace(base, name)
        if info["layout"] in ("tp7_dw", "tk_mg"):
            block = block.replace("DepictionOperator_TurretRecoil(TurretNum='1')", "DepictionOperator_TurretRecoilLightMachineGun(TurretNum='1')")
        if info["layout"] in ("tks20", "tk_mg"):
            # A tankette moves and rocks like the game's small tracked vehicles (Universal Carrier).
            block = block.replace("_MediumTank", "_SmallTank")
        for old, new in info.get("depiction_replace", {}).items():
            if old not in block:
                raise RuntimeError("'%s' not in Gfx_%s" % (old, base))
            block = block.replace(old, new)
        depictions.append(block)
    for (model_path, depiction_path), (models, depictions) in targets.items():
        append(model_path, models)
        append(depiction_path, depictions)


def cut_object(text, at):
    """Remove the NDF object whose type name starts at `at`, with the comma after it."""
    end = matching(text, text.index("(", at))
    while text[end] in " \t\r\n,":
        end += 1
    return text[:at] + text[end:]


def drop_dogfight(text):
    """A bomber made from a fighter-bomber's unit: no air combat, and no module that looks for
    air targets by itself (the game's Ju 87 and Ju 88 have neither)."""
    text = cut_object(text, text.index("TDogfightAttackStrategyDescriptor"))
    at = text.rfind("TModuleSelector", 0, text.index("TAutomaticBehaviorModuleDescriptor"))
    return cut_object(text, at)


def build_bombs():
    """Bombs hung under the aircraft (pylons, what hangs on them and how it is shown), copied
    from the weapon base; the unit's own missile carriage module already points at our names."""
    for path, prefix in ((path_of("Gfx", "Units", "AllPylons.ndf"), "PylonSet_"),
                         (os.path.join(GENERATED, "MissileCarriage.ndf"), "MissileCarriage_"),
                         (os.path.join(GENERATED, "MissileCarriageDepiction.ndf"), "SubGenerators_")):
        text = read(path)
        blocks = []
        for name, info in VARIANTS.items():
            if info.get("bombs"):
                base = info["weapon_base"]
                block = ("PylonSet_%s is DepictionPylonSet_Default" % base if prefix == "PylonSet_"
                         else get_object(text, prefix + base))
                blocks.append(block.replace(base, name))
        append(path, blocks)


def patch_unit(text, info):
    for side in ("Front", "Sides", "Rear"):
        value = info["armor_" + side.lower()]
        # A number is a ground armour grade (Blindage_N); a name is used as it is (aircraft: Avion_Lourd).
        text = set_field(text, "ArmorDescriptor" + side,
                         "ArmorDescriptor_Blindage_%d" % value if isinstance(value, int) else "ArmorDescriptor_" + value)
    text = set_field(text, "ArmorDescriptorTop", "ArmorDescriptor_" + info["armor_top"])
    # The label's armour and gun numbers: in the game's armoured units PlatingValue is the front armour
    # and APValueForGhost the best penetration (Stuart 5 and 7, H39 4 and 5). Without this they stay
    # as in the copied unit (7 and 11 from the Cromwell on the 7TP).
    if isinstance(info["armor_front"], int) and re.search(r"(?m)^\s*PlatingValue\s*=", text):
        text = set_field(text, "PlatingValue", info["armor_front"])
    own = list(info.get("stocks", [])) + list(info.get("replace_ammo", {}).values())
    penetration = [AMMO[a]["penetration"] for a in own if "penetration" in AMMO.get(a, {})]
    if penetration and re.search(r"(?m)^\s*APValueForGhost\s*=", text):
        text = set_field(text, "APValueForGhost", max(penetration))
    text = set_field(text, "MaxDamages", str(float(info["strength"])))
    # In every game unit MaxHPForHUD equals MaxDamages, and so does NbSoldiers where there is one
    # (infantry and towed guns); the unit panel shows NbSoldiers as Strength for those.
    text = set_field(text, "MaxHPForHUD", str(int(info["strength"])))
    if re.search(r"(?m)^\s*NbSoldiers\s*=", text):
        text = set_field(text, "NbSoldiers", str(int(info["strength"])))
    if "concealment" in info:
        text = set_field(text, "UnitConcealmentBonus", str(float(info["concealment"])))
    if "air_speed" in info:
        # Aircraft: game units, as in the base aircraft (Hurricane: 1000 and 650 in combat).
        text = set_field(text, "Maxspeed", "((%d) * Metre)" % info["air_speed"])
        text = set_field(text, "VitesseCombat", "((%d) * Metre)" % info["air_combat_speed"])
        # The flight itself uses Speed; in every game aircraft it equals Maxspeed.
        text = set_field(text, "Speed", "((%d) * Metre)" % info["air_speed"])
    else:
        # The game shows half of Maxspeed in km/h, and the road speed as that times (1 + SpeedBonusOnRoad).
        speed = "((%d) * Metre)" % round(info["speed_kmh"] * 2)
        text = set_field(text, "Maxspeed", speed)
        text = set_field(text, "VitesseCombat", speed)
        text = set_field(text, "SpeedBonusOnRoad", str(round(info["road_speed_kmh"] / info["speed_kmh"] - 1, 4)))
    text = set_field(text, "ProductionYear", info["year"])
    text = set_field(text, "ProductionPrice", info["price"])
    text = set_field(text, "NameInMenuToken", "'%s'" % info["name"])
    text = set_field(text, "UnitName", "'%s'" % info["name"])  # the label; the same token in every game unit
    if re.search(r"(?m)^\s*AliasName\s*=", text):  # aircraft have no alias
        text = set_field(text, "AliasName", '"%s"' % info["alias"])
    if info["layout"] != "infantry":  # infantry keeps the game's icons (patch_unit_icons.py skips it)
        text = set_field(text, "MenuIconForInterface", "~/Texture_RTS_H_Stuart_M3A3")
    for old, new in info.get("tag_replace", {}).items():
        # Tags of the unit base that do not fit ours (also inside the OnProduction actions).
        if old not in text:
            raise RuntimeError("Tag %s not in the unit" % old)
        text = text.replace(old, new)
    if info.get("vanish_when_empty"):
        # As the game's unarmed transports (Jeep_POL): the vehicle leaves the battle once its
        # passengers have got off.
        old = "~/Capacite_Menace_Ennemi_Proche,"
        empty = re.search(r"PostOrderSkillList = MAP \[\s*\]", text)
        if text.count(old) != 1 or not empty:
            raise RuntimeError("Skill lists of an armed vehicle not found in " + info["unit_base"])
        text = (text[:empty.start()] + 'PostOrderSkillList = MAP [ ( "UnloadFromTransport", [ ~/Capacite_Ordre_Unload_NonArmes, ] ), ]'
                + text[empty.end():])
        text = text.replace(old, "~/Capacite_Autodestruction_camion,\r\n                        ~/Capacite_Debarque_camion,")
    if info.get("no_dogfight"):
        text = drop_dogfight(text)
    if "optics" in info:
        text = set_field(text, "OpticalStrength", info["optics"])
    if "type" in info:
        text = set_field(text, "TypeUnitValue", "ETypeUnit/" + info["type"])
        text = set_field(text, "TypeUnitHintToken", "'%s'" % info["type"])
    return text.replace('"Char_Moyen"', '"Char_Leger"').replace("OnProduction_Char_Moyen", "OnProduction_Char_Leger")


def make_ace(text, info):
    """As the game's aces (Panzer IV H Kretzschmar): a fixed commander name and IsAce, written just
    before each TopViewForInterface of the unit and of its wreck."""
    if "ace_name" not in info:
        return text
    return re.sub(r"(?m)^(\s*)(TopViewForInterface\s*=)",
                  lambda m: "%sFixedName                        = '%s'\r\n%sIsAce                            = True\r\n%s%s"
                  % (m.group(1), info["ace_name"], m.group(1), m.group(1), m.group(2)), text)


def patch_texture(block, name, stem):
    """Point the card images at our own files in AssetsModding."""
    match = re.search(r"Texture_(Bouton_Unit|Visual)_" + name + r"(_\w+)?\s+is", block)
    if not match:
        return block
    kind = "Button" if match.group(1) == "Bouton_Unit" else "Visual"
    file_name = "%s_%s.png" % (stem, kind)
    head = re.match(r"(?:export\s+)?\w+\s+is", block).group(0)
    # This template is visible from the Gfx files, unlike TUIResourceTextureWithUsefulnessMaskModded.
    return "%s TUIResourceTexture_CommonModded\r\n(\r\n    FileName = '%s'\r\n)" % (head, file_name)


def build_units():
    objects = [
        os.path.join(GENERATED, "ActionDescriptor.ndf"), os.path.join(GENERATED, "ShowRoomUnits.ndf"),
        os.path.join(GENERATED, "UniteCadavreDescriptor.ndf"), os.path.join(GENERATED, "UniteDescriptor.ndf"),
        path_of("UI", "Resources", "Generated_CubeActionsUnites.ndf"),
        path_of("Unit", "TagUnit.ndf"),
    ]
    # Units resolve textures in $/GFX/Everything, which does not see new objects added to the
    # UI texture files. LabelDescripors.ndf is loaded with the units and already holds textures.
    texture_files = [
        path_of("UI", "Resources", "Textures", "Generated", "ButtonTexturesUnites.ndf"),
        path_of("UI", "Resources", "Textures", "Generated", "TopViewTextures.ndf"),
        path_of("UI", "Resources", "Textures", "Generated", "VisualTextures.ndf"),
    ]
    # Game units whose name ends with a base's name (Motor_Rifle_Leader_POL for Rifle_Leader_POL)
    # are other units: their objects and lines must not be cloned with the base's.
    game_units = set(re.findall(r"(?m)^export Descriptor_Unit_(\w+) is", read(os.path.join(GENERATED, "UniteDescriptor.ndf"))))
    longer = {base: sorted(u for u in game_units if base in u and not u.startswith(base)) for base in UNIT_BASES}

    def without_longer(base, text):
        for unit in longer[base]:
            text = text.replace(unit, "")
        return text

    own = {base: re.compile(r"^(?!WeaponDescriptor_|Weapon_|Weapons_|Operators_|Gfx_|Modele|ModelFile)\w*" + base + r"(_\w+)?$")
           for base in UNIT_BASES}

    def found_in(text, path, what, optional=False):
        found = {}
        for base in UNIT_BASES:
            found[base] = [text[start:end] for name, start, end in statements(text)
                           if own[base].match(name) and own[base].match(without_longer(base, name))]
            if not found[base] and not optional:
                raise RuntimeError("No %s %s in %s" % (base, what, path))
        return found

    # Some bases share a top view named after the model (Hurricane_POL uses Texture_TopView_Hurricane_MkII);
    # their clones get a top view of their own.
    topview_names = [name for name, _, _ in statements(read(texture_files[1]))]
    own_topview = {base: any(own[base].match(n) for n in topview_names) for base in UNIT_BASES}

    for path in objects:
        found = found_in(read(path), path, "objects")
        blocks = []
        for name, info in VARIANTS.items():
            base = info["unit_base"]
            for block in found[base]:
                clone = fresh_guids(block.replace(base, name), name)
                if "TModularUnitDescriptor" in clone[:160] and "Descriptor_Unit_" in clone[:80]:
                    clone = patch_unit(clone, info)
                if "TModularUnitDescriptor" in clone[:160]:
                    clone = make_ace(clone, info)
                    if not own_topview[base] and info["layout"] != "infantry":  # infantry keeps the game's top view
                        clone = re.sub(r"(TopViewForInterface\s*=\s*)~/\w+", lambda m: m.group(1) + "~/Texture_TopView_" + name, clone)
                if path.endswith("Generated_CubeActionsUnites.ndf"):
                    clone = clone.replace("~/Texture_Bouton_Unit_" + name, "$/GFX/Everything/Texture_Bouton_Unit_" + name)
                blocks.append(clone)
        append(path, blocks)

    textures = []
    for path in texture_files:
        is_topview = path == texture_files[1]
        found = found_in(read(path), path, "textures", optional=is_topview)
        for name, info in VARIANTS.items():
            base = info["unit_base"]
            if is_topview and not own_topview[base] and info["layout"] != "infantry":
                textures.append("export Texture_TopView_%s is TUIResourceTexture_CommonModded\r\n(\r\n    FileName = '%s_TopView.png'\r\n)"
                                % (name, info["model"]))
            for block in found[base]:
                # Only the object name changes, so the top view keeps pointing at an existing image.
                head, body = block.split(" is ", 1)
                textures.append(patch_texture(head.replace(base, name) + " is " + body, name, info["model"]))
    append(os.path.join(GAMEPLAY, "Gfx", "LabelDescripors.ndf"), textures)

    patterns = {base: re.compile(r"\b\w*" + base + r"\b") for base in UNIT_BASES}
    for path in (os.path.join(GENERATED, "AllUnits.ndf"), os.path.join(GENERATED, "DependencyHelper.ndf"),
                 os.path.join(GENERATED, "ShowRoomEquivalence.ndf"), path_of("Skirmish", "Generated", "UnitToUnitTag.ndf")):
        lines = read(path).split("\n")
        out = []
        for line in lines:
            out.append(line)
            for base in UNIT_BASES:
                if patterns[base].search(without_longer(base, line)):
                    for name in units_of(base):
                        out.append(line.replace(base, name))
        write(path, "\n".join(out))


def build_division():
    packs_path = path_of("Decks", "Generated", "Packs.ndf")
    blocks = []
    for name, unit, phase, experience, count, _, factory in PACKS:
        transporter = VARIANTS[unit].get("transporter")
        towed = "            TransporterDescriptor = ~/Descriptor_Unit_%s\r\n" % transporter if transporter else ""
        entry = "        TDeckTransporterAndUnitsDescriptor\r\n        (\r\n" + towed + "            UnitDescriptorList =\r\n            [\r\n                ~/Descriptor_Unit_%s,\r\n            ]\r\n        ),\r\n" % unit
        blocks.append("export %s is TDeckPackDescriptor\r\n(\r\n    DescriptorId = GUID:{%s}\r\n    PackToken = ''\r\n    AvailableFromPhase = %d\r\n"
                      "    ExperienceLevel = %d\r\n    FactoryType = EDefaultFactories/%s\r\n    TransporterAndUnitsList =\r\n    [\r\n%s    ]\r\n)"
                      % (name, new_guid("pack", name), phase, experience, factory, entry * count))
    append(packs_path, blocks)

    path = path_of("Decks", "Generated", "Divisions.ndf")
    block = fresh_guids(get_object(read(path), DIVISION_BASE).replace(DIVISION_BASE, DIVISION), DIVISION)
    block = set_field(block, "DivisionName", "'TP7DivName'")
    block = set_field(block, "DivisionNickname", "'TP7DivNick'")
    block = set_field(block, "DivisionDescription", "'TP7DivDesc'")
    for kind, letter in (("Portrait", "P"), ("Type", "T"), ("Description", "D")):
        for part in ("Title", "Body", "Extended"):
            block = set_field(block, "%sHint%sToken" % (kind, part), "'TP7Div%s%s'" % (letter, part[0]))
    block = set_field(block, "EmblemTexture", "~/Texture_Division_Emblem_TP7")
    block = set_field(block, "PortraitTexture", "~/Texture_Division_Portrait_TP7")
    append(path_of("UI", "Resources", "Textures", "Generated", "DivisionTextures.ndf"), [
        "export Texture_Division_Emblem_TP7 is TUIResourceTexture_CommonModded\r\n(\r\n    FileName = 'TP7_Div_Emblem.png'\r\n)",
        "export Texture_Division_Portrait_TP7 is TUIResourceTexture_CommonModded\r\n(\r\n    FileName = 'TP7_Div_Portrait.png'\r\n)",
    ])
    entries = "".join("        (~/%s, %d),\r\n" % (name, cards) for name, _, _, _, _, cards, _ in PACKS)
    block, count = re.subn(r"(PackList\s*=\s*MAP\s*\[\s*?\r?\n)", lambda m: m.group(1) + entries, block, count=1)
    if not count:
        raise RuntimeError("PackList not found")
    append(path, [block])

    path = path_of("Decks", "Generated", "DivisionList.ndf")
    text = read(path)
    needle = "~/%s," % DIVISION_BASE
    if needle not in text:
        raise RuntimeError("Division list entry not found")
    write(path, text.replace(needle, needle + "\r\n        ~/%s," % DIVISION, 1))

    path = path_of("Decks", "Generated", "DeckSerializer.ndf")
    text = read(path)
    division_ids = [int(v) for v in re.findall(r"\(Descriptor_Deck_Division_\w+,\s*(\d+)\)", text)]
    pack_ids = [int(v) for v in re.findall(r"\(Descriptor_Deck_Pack_\w+,\s*(\d+)\)", text)]
    division_id, pack_id = max(division_ids) + 1, max(pack_ids) + 1
    if division_id >= 1 << 10 or pack_id + len(PACKS) >= 1 << 18:
        raise RuntimeError("No free serializer ids")
    line = re.search(r"\(%s,\s*\d+\),?" % DIVISION_BASE, text).group(0)
    text = text.replace(line, line + "\r\n        (%s, %d)," % (DIVISION, division_id), 1)
    line = re.search(r"\(Descriptor_Deck_Pack_POL_1Pc_StuartV_MULTI,\s*\d+\),?", text).group(0)
    added = "".join("\r\n        (%s, %d)," % (pack[0], pack_id + i) for i, pack in enumerate(PACKS))
    write(path, text.replace(line, line + added, 1))
    print("serializer ids: division", division_id, "packs", pack_id, "-", pack_id + len(PACKS) - 1)


def build_texts():
    path = os.path.join(DATA, "Localisation", "MODDING.csv")
    with open(path, "rb") as handle:
        text = handle.read().decode("utf-8").rstrip("\r\n") + "\r\n"
    for token, value in TEXTS.items():
        if len(token) > 10:
            raise ValueError("Token too long: " + token)
        text += '"%s";"";"";;"%s";"";""\r\n' % (token, value)
    # The game's own localisation files are UTF-8 and contain Polish letters.
    with open(path, "wb") as handle:
        handle.write(text.encode("utf-8"))


if MARKER in read(os.path.join(GENERATED, "AllUnits.ndf")) or DIVISION in read(path_of("Decks", "Generated", "DivisionList.ndf")):
    sys.exit("This mod already contains the 7TP battlegroup")
build_weapons()
build_bombs()
build_infantry()
build_models()
build_units()
build_division()
build_texts()

unit_text = read(os.path.join(GENERATED, "UniteDescriptor.ndf"))
for name in VARIANTS:
    body = get_object(unit_text, "Descriptor_Unit_" + name)
    if VARIANTS[name]["unit_base"] in body or VARIANTS[name]["weapon_base"] in body:
        raise RuntimeError("Leftover reference in " + name)
    print(name, "unit", len(body), "price", re.search(r"ProductionPrice\s*=\s*(\d+)", body).group(1),
          "front", re.search(r"ArmorDescriptorFront\s*=\s*(\w+)", body).group(1))
print("BATTLEGROUP_DONE")
