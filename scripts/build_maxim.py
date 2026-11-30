"""Build the Maxim heavy machine gun (ckm wz. 1910) from the Steel Division 2 Modding Assets.

  blender --background --factory-startup --python build_maxim.py -- <output folder>

The Polish army still had Russian Maxims on the Sokolov wheeled mount (ckm wz. 1910, rebored to
7.92 mm as the wz. 1910/28) in 1939. The source is Eugen's Soviet Maxim (SOV/Canon.zip,
MG_Maxim_SOV); folder: environment variable SD2_MODDING_ASSETS. Its paint stays.

In SD44 the gun plays the animations of the US Browning M1919A3, the game's low machine gun on
the ground, whose pivots lie within 3 cm of the Maxim's own. The model takes its nodes, order
and pivots (PIVOTS): the wheels become parts of the Chassis and the dust helpers of the wheels
go. Output in build/ (game data).
"""

import os
import shutil
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import game_gun as G  # noqa: E402

ASSETS = os.environ.get("SD2_MODDING_ASSETS",
                        r"D:\SteamLibrary\steamapps\common\Steel Division 2 Modding Assets\Mods\Assets\3D\Units")
# Nodes of the Browning M1919A3 in its file's order, with the pivots of its meshes (Blender metres).
ORDER = ["Chassis", "Tourelle_01", "Axe_Canon_01", "Canon_01", "Fx_tourelle1_tir_01", "hand_1", "hand_2",
         "Fx_Stress_01", "Fx_Stress_02"]
PIVOTS = {"Chassis": (0.0, -0.121, 0.257), "Tourelle_01": (0.0, 0.002, 0.344), "Axe_Canon_01": (-0.001, 0.002, 0.361),
          "Canon_01": (0.0, 0.329, 0.389)}
INTO_CHASSIS = ("Roue_D1", "Roue_G1")
DROPPED = ("FX_Fumee_Roue_D1", "FX_Fumee_Roue_G1")
SHIFT = Vector((0.0, 0.023, 0.0))  # the cradle's axis onto the Browning's


def unchanged(image, objects, target):
    """The Soviet green is close enough to the Polish khaki: the texture is copied."""
    shutil.copyfile(bpy.path.abspath(image.filepath), target)
    return bpy.data.images.load(target)


def arrange(objects, order):
    bpy.context.view_layer.update()
    for mat in bpy.data.materials:
        # The High material is marked transparent but has no opacity map; nothing in it is glass.
        if "eug_transparent" in mat and "eug_alpha" not in mat:
            del mat["eug_transparent"]
    chassis = objects["Chassis"]
    for name in DROPPED:
        bpy.data.objects.remove(objects.pop(name))
    G.keep_world(objects["Fx_Stress_01"], chassis)  # under the cradle in the Maxim
    bpy.ops.object.select_all(action="DESELECT")
    for name in INTO_CHASSIS:
        objects.pop(name).select_set(True)
    chassis.select_set(True)
    bpy.context.view_layer.objects.active = chassis
    bpy.ops.object.join()
    bpy.ops.object.select_all(action="DESELECT")
    chassis.location = chassis.location + SHIFT
    bpy.context.view_layer.update()
    for name in ("Chassis", "Tourelle_01", "Axe_Canon_01", "Canon_01"):
        G.set_pivot(objects[name], PIVOTS[name])
    missing = [n for n in ORDER if n not in objects]
    extra = [n for n in objects if n not in ORDER]
    if missing or extra:
        raise RuntimeError("Nodes do not match the Browning M1919A3: missing %s, extra %s" % (missing, extra))
    for name in ORDER:
        objects[name].name = name
    return list(ORDER)


G.build("MAXIM", os.path.join(ASSETS, "SOV", "Canon.zip"),
        [("MG_Maxim_SOV/MG_Maxim_SOV", ""), ("MG_Maxim_SOV_MID/MG_Maxim_SOV_MID", "_MID"), ("LODS/MG_Maxim_SOV_LOW", "_LOW")],
        "MG_Maxim_SOV/Boites_MG_Maxim_SOV", os.path.abspath(sys.argv[sys.argv.index("--") + 1]),
        None, painter=unchanged, arrange=arrange)
print("MAXIM_DONE")
