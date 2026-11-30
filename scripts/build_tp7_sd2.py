"""Build the single-turret 7TP from the Steel Division 2 Modding Assets.

  blender --background --factory-startup --python build_tp7_sd2.py -- <output folder>

Eugen's own 7TP (GER/Char.zip, Panzer_7TP_GER; folder: environment variable
SD2_MODDING_ASSETS) replaces our model of the tank in the mod under the same name, TP7_JW, so
the unit does not change. Our model stays in models/7TP_jednowiezowy_Bofors. The texture is
copied as it is: sand with dark blotches and no German markings.

The unit shows the game's Stuart, whose coaxial machine gun is turret 2: the model's machine gun
helpers (Tourelle_04 ... in SD2) are renamed to turret 2. The return rollers are joined to the
hull, see arrange().
Output in build/ (game data).
"""

import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import game_gun as G  # noqa: E402

ASSETS = os.environ.get("SD2_MODDING_ASSETS",
                        r"D:\SteamLibrary\steamapps\common\Steel Division 2 Modding Assets\Mods\Assets\3D\Units")
ROLLERS = ["Roue_%s%d" % (side, number) for side in "DG" for number in (10, 11, 12, 13)]
COAXIAL = {"Tourelle_04": "Tourelle_02", "Axe_Canon_04": "Axe_Canon_02", "Canon_04": "Canon_02",
           "fx_tourelle4_tir_01": "Fx_tourelle2_tir_01"}


def arrange(objects, order):
    bpy.context.view_layer.update()
    for old, new in COAXIAL.items():
        objects[new] = objects.pop(old)
        objects[new].name = new
    order = [COAXIAL.get(name, name) for name in order]
    # A part of the model can only use nodes numbered below 64 (the game's own tanks have under 60
    # nodes). With all 82 nodes of this model the left road wheels went into a part of their own
    # and the tracks got the wrong materials: no tracks at all in the game. The eight return
    # rollers become parts of the Chassis and their helpers go; turrets 3 and 4, which our own
    # model has, are left out (the unit removes their operators).
    G.join_meshes(objects, order, ROLLERS)
    G.remove_nodes(objects, order, [n.replace("Roue_", "Roue_Elev_") for n in ROLLERS])
    if len(order) >= 64:
        raise RuntimeError("%d nodes: the game needs fewer than 64" % len(order))
    return order


G.build("TP7_JW", os.path.join(ASSETS, "GER", "Char.zip"),
        [("Panzer_7TP_GER/Panzer_7TP_GER", ""), ("Panzer_7TP_GER_MID/Panzer_7TP_GER_MID", "_MID"),
         ("LODS/Panzer_7TP_GER_LOW", "_LOW")],
        None, os.path.abspath(sys.argv[sys.argv.index("--") + 1]), None, painter=G.unchanged, arrange=arrange,
        texture_stems={"": "Panzer_7TP", "_MID": "Panzer_7TP_MID", "_LOW": "Panzer_7TP_LOW"})
print("TP7_SD2_DONE")
