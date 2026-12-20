"""Export the battlegroup's models from models/ into a mod with our Blender add-on.

  blender --background --factory-startup --python export_models.py -- <project folder> <mod folder>

Each model goes to GameData/Assets/3D/Units/<nation>/<kind>/<stem>/ as <stem>.Ase2NdfBin,
<stem>_MID.Ase2NdfBin and <stem>_LOW.Ase2NdfBin, with its textures copied next to them.
Only the models that create_battlegroup.py turns into units are listed.
"""

import os
import shutil
import sys

import bpy

ROOT, MOD = [os.path.abspath(p) for p in sys.argv[sys.argv.index("--") + 1:][:2]]
sys.path.insert(0, os.path.join(ROOT, "blender_addon"))
from steel_division_ase2ndfbin import exporter  # noqa: E402

# stem: (folder in models/, folder in the game's asset tree)
MODELS = {
    # Single-turret 7TP: Eugen's model from the Steel Division 2 Modding Assets (build_tp7_sd2.py,
    # game data). Our own model stays in models/7TP_jednowiezowy_Bofors.
    "TP7_JW": ("../build/generated/TP7_JW", "POL/Char"),
    # Twin-turret 7TP: Eugen's hull with our turrets (build_tp7dw_sd2.py, game data). Our own model
    # stays in models/7TP_dwuwiezowy_wz30.
    "TP7_DW": ("../build/generated/TP7_DW", "POL/Char"),
    "TKS20": ("TKS20", "POL/Char"),
    # Tankettes with the ckm wz. 25 and the wz. 34 and wz. 28 armoured cars: our own models.
    "TK3": ("TK3", "POL/Char"),
    "TKS": ("TKS", "POL/Char"),
    "WZ34_CKM": ("WZ34_CKM", "POL/Vehicule"),
    "WZ34_37": ("WZ34_37", "POL/Vehicule"),
    "WZ28_CKM": ("WZ28_CKM", "POL/Vehicule"),
    "WZ28_37": ("WZ28_37", "POL/Vehicule"),
    "P11C": ("P11C", "POL/Avion"),  # with P11C_train (landing-gear points)
    # 37 mm wz. 36 Bofors: made from Steel Division 2 by build_wz36_sd2.py (game data), with
    # Boites_WZ36_BOFORS (crew positions). Our own earlier model stays in models/WZ36_BOFORS.
    "WZ36_BOFORS": ("../build/generated/WZ36_BOFORS", "POL/Canon"),
    "PF621L": ("PF621L", "POL/Vehicule"),  # Polski Fiat 621L with the tilt (tractor of the wz. 36)
    "PF621L_OPEN": ("PF621L_OPEN", "POL/Vehicule"),  # without the tilt (tractor of the 40 mm wz. 36)
    # Fiat 508 Lazik: made from Steel Division 2 by build_lazik.py (game data).
    "LAZIKT": ("../build/generated/LAZIKT", "POL/Vehicule"),  # the unarmed transport
    # Maxim wz. 1910: made from the Steel Division 2 Modding Assets by build_maxim.py, with Boites_MAXIM.
    "MAXIM": ("../build/generated/MAXIM", "POL/Canon"),
    # Ckm wz. 30: made from the game's Browning M1917 by build_ckm30.py (game data), with Boites_CKM30.
    "CKM30": ("../build/generated/CKM30", "POL/Canon"),
    # 81 mm wz. 31 mortar: made from Steel Division 2 by build_moz81.py (game data), with Boites_MOZ81.
    "MOZ81": ("../build/generated/MOZ81", "POL/Canon"),
    # 75 mm wz. 1897: made from the Steel Division 2 Modding Assets by build_arm75.py, with Boites_ARM75.
    "ARM75": ("../build/generated/ARM75", "POL/Canon"),
    # Renault FT: made from Steel Division 2 by build_ft17.py (game data).
    "FT17": ("../build/generated/FT17", "POL/Char"),
    # Renault R35: made from the game's captured one by build_r35.py (game data).
    "R35": ("../build/generated/R35", "POL/Char"),
    # PZL.43A: made from Steel Division 2 by build_pzl43.py (game data), with PZL43A_train.
    "PZL43A": ("../build/generated/PZL43A", "POL/Avion"),
    # PZL.37B Los: made from Steel Division 2 by build_pzl37.py (game data), with PZL37B_train
    # (landing gear). Our own earlier model stays in models/PZL37B.
    "PZL37B": ("../build/generated/PZL37B", "POL/Avion"),
    # Sokol 1000 with sidecar (carries the scouts): our model with the rkm wz. 28 of Steel Division 2's
    # Fiat 508 put on it by build_sokol_rkm.py (game data, so in build/).
    "SOKOL1000": ("../build/generated/SOKOL1000", "POL/Vehicule"),
    "C2P": ("C2P", "POL/Vehicule"),  # C2P tracked tractor (tows the 40 mm wz. 36)
    # 40 mm wz. 36 Bofors: made from the game's Bofors by build_bofors40.py, kept in build/ (game data).
    "B40WZ36": ("../build/generated/B40WZ36", "POL/Canon"),  # with Boites_B40WZ36
    # 100 mm wz. 14/19 howitzer: made from the game's leFH 14/19(t) by build_how100.py (game data).
    "HOW100": ("../build/generated/HOW100", "POL/Canon"),  # with Boites_HOW100
}

# Hand weapons of the infantry: one file each, no _MID / _LOW (as the game's own).
WEAPONS = {
    "MORS": ("MORS", "POL/Armes"),  # pistolet maszynowy wz. 39 Mors (scripts/build_mors.py)
    "UR35": ("UR35", "POL/Armes"),  # karabin przeciwpancerny wz. 35 Ur (scripts/build_ur.py)
}

# folder in build/generated -> folder in the game's asset tree
COPIED = {"POL39": "POL/Infanterie"}

failed = 0
for stem, (folder, kind) in list(MODELS.items()) + list(WEAPONS.items()):
    target = os.path.join(MOD, "GameData", "Assets", "3D", "Units", *kind.split("/"), stem)
    os.makedirs(target, exist_ok=True)
    suffixes = [""] if stem in WEAPONS else ["", "_MID", "_LOW"]
    if os.path.exists(os.path.join(ROOT, "models", folder, stem + "_train.blend")):
        suffixes.append("_train")  # aircraft landing-gear file (see create_battlegroup.py, train_model)
    files = [stem + suffix for suffix in suffixes]
    if os.path.exists(os.path.join(ROOT, "models", folder, "Boites_" + stem + ".blend")):
        files.append("Boites_" + stem)  # towed gun: crew positions (see create_battlegroup.py, gun_depiction)
    for file_stem in files:
        source = os.path.join(ROOT, "models", folder, file_stem + ".blend")
        bpy.ops.wm.open_mainfile(filepath=source)
        try:
            result = exporter.export_scene(bpy.context.scene, os.path.join(target, file_stem + ".Ase2NdfBin"),
                                           exporter.DEFAULT_SCALE, True)
        except exporter.ExportProblem as problem:
            failed += 1
            print("EXPORT_FAILED", file_stem, "; ".join(problem.errors))
            continue
        lost = [w for w in result["warnings"] if w.startswith("Textures not found")]
        if lost:
            # ModGen stops on a missing texture with a message box and waits there for ever.
            failed += 1
            print("EXPORT_FAILED", file_stem, "; ".join(lost))
            continue
        print("EXPORTED", file_stem, result["triangles"], "triangles", "; ".join(result["warnings"]))
# Soldiers are not exported: their files are the game's own, repainted (build_pol39.py).
for folder, kind in COPIED.items():
    source = os.path.join(ROOT, "build", "generated", folder)
    target = os.path.join(MOD, "GameData", "Assets", "3D", "Units", *kind.split("/"), folder)
    os.makedirs(target, exist_ok=True)
    count = 0
    for name in sorted(os.listdir(source)):
        if name.lower().endswith((".ase2ndfbin", ".png")):
            shutil.copyfile(os.path.join(source, name), os.path.join(target, name))
            count += 1
    print("COPIED", folder, count, "files")
print("EXPORT_DONE" if not failed else "EXPORT_ERRORS %d" % failed)
