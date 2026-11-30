"""Build the 75 mm wz. 1897 field gun from the Steel Division 2 Modding Assets.

  blender --background --factory-startup --python build_arm75.py -- <output folder>

The Canon de 75 mle 1897 (Schneider) was the Polish army's standard field gun. Steel Division 44
has no model of it; the source is Eugen's own model from the Steel Division 2 Modding Assets
(HON/Canon.zip, Howz_M1897_75mm_HON, the gun on wooden wheels without a muzzle brake). Folder:
environment variable SD2_MODDING_ASSETS.

In the game the gun plays the animations of the German 15 cm sIG 33, the nearest gun in the game
with a single trail and wheels of about this size. They store the position of every animated
node, so the model takes the sIG 33's nodes, their order and pivots (PIVOTS):
- shield, upper carriage and trail become parts of the Chassis (the sIG has no Tourelle_01 mesh);
- the gun is moved so that its axle lies on the sIG's, 6 cm lower than its own: the wheels sink
  that much into the ground;
- the cradle turns about the sIG's point, 0.74 m behind and 0.27 m above its own trunnions, so
  at a high elevation the barrel lifts off the carriage.

The Hungarian blue-green paint becomes the 1936 camouflage of our models (game_gun.py).
Output in build/ (game data).
"""

import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import game_gun as G  # noqa: E402

ASSETS = os.environ.get("SD2_MODDING_ASSETS",
                        r"D:\SteamLibrary\steamapps\common\Steel Division 2 Modding Assets\Mods\Assets\3D\Units")
# Nodes of the sIG 33 in its file's order, with their pivots (Blender metres).
ORDER = ["Chassis", "Axe_Canon_01", "Canon_01", "Roue_D1", "Roue_G1", "Fx_tourelle1_tir_01", "Fx_Stress_01",
         "Fx_Stress_02", "Tourelle_01", "Remorque_2", "FX_Fumee_Roue_D1", "FX_Fumee_Roue_G1"]
PIVOTS = {"Chassis": (0.0, -0.001, 0.563), "Axe_Canon_01": (0.0, -0.424, 1.127), "Canon_01": (0.032, -0.209, 1.198),
          "Roue_D1": (0.912, -0.001, 0.563), "Roue_G1": (-0.912, -0.001, 0.563)}
TOURELLE = (0.032, -0.036, 0.898)
RENAMED = {"Roue_Droite_01": "Roue_D1", "Roue_Gauche_01": "Roue_G1"}
INTO_CHASSIS = ("Tourelle_01", "Bras")


def teal_paint(rgb):
    """The Hungarian blue-green, fading out towards bare and rusty metal."""
    mx = rgb.max(-1)
    green = (rgb[..., 1] - rgb[..., 0]) / np.maximum(mx, 1e-4)
    return G.smooth(0.06, 0.16, green) * (mx > 0.06) * (mx < 0.8)


def keep_world(obj, parent):
    world = obj.matrix_world.copy()
    obj.parent = parent
    bpy.context.view_layer.update()
    obj.matrix_world = world
    bpy.context.view_layer.update()


def set_pivot(obj, position):
    """Move the origin of a mesh without moving its geometry or its children."""
    children = [(c, c.matrix_world.copy()) for c in obj.children]
    move = obj.matrix_world.inverted() @ Vector(position)
    obj.data.transform(Matrix.Translation(-move))
    world = obj.matrix_world.copy()
    world.translation = Vector(position)
    obj.matrix_world = world
    bpy.context.view_layer.update()
    for child, matrix in children:
        child.matrix_world = matrix
    bpy.context.view_layer.update()


def arrange(objects, order):
    bpy.context.view_layer.update()
    for old, new in RENAMED.items():
        objects[new] = objects.pop(old)
        objects[new].name = new
    chassis = objects["Chassis"]
    for name in INTO_CHASSIS:
        for child in list(objects[name].children):
            keep_world(child, chassis)
    bpy.ops.object.select_all(action="DESELECT")
    for name in INTO_CHASSIS:
        objects.pop(name).select_set(True)
    chassis.select_set(True)
    bpy.context.view_layer.objects.active = chassis
    bpy.ops.object.join()
    bpy.ops.object.select_all(action="DESELECT")
    # The axle goes onto the sIG's.
    shift = Vector(PIVOTS["Chassis"]) - chassis.matrix_world.translation
    for obj in objects.values():
        if obj.parent is None:
            obj.location = obj.location + shift
    bpy.context.view_layer.update()
    for name in ("Chassis", "Roue_D1", "Roue_G1", "Axe_Canon_01", "Canon_01"):
        set_pivot(objects[name], PIVOTS[name])
    turret = bpy.data.objects.new("Tourelle_01", None)
    turret.empty_display_size = 0.05
    bpy.context.collection.objects.link(turret)
    turret.parent = chassis
    bpy.context.view_layer.update()
    world = Matrix.Identity(4)
    world.translation = Vector(TOURELLE)
    turret.matrix_world = world
    objects["Tourelle_01"] = turret
    bpy.context.view_layer.update()
    missing = [n for n in ORDER if n not in objects]
    extra = [n for n in objects if n not in ORDER]
    if missing or extra:
        raise RuntimeError("Nodes do not match the sIG 33: missing %s, extra %s" % (missing, extra))
    for name in ORDER:
        objects[name].name = name  # the join may have left a numbered name
    return list(ORDER)


G.build("ARM75", os.path.join(ASSETS, "HON", "Canon.zip"),
        [("Howz_M1897_75mm_HON/Howz_M1897_75mm_HON", ""), ("Howz_M1897_75mm_HON_MID/Howz_M1897_75mm_HON_MID", "_MID"),
         ("LODS/Howz_M1897_75mm_HON_LOW", "_LOW")],
        "Howz_M1897_75mm_HON/Boites_Howz_M1897_75mm_HON", os.path.abspath(sys.argv[sys.argv.index("--") + 1]),
        teal_paint, brightness=1.1, metal=0.6, arrange=arrange)
print("ARM75_DONE")
