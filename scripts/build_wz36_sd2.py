"""Build the 37 mm wz. 36 Bofors anti-tank gun from an installed Steel Division 2.

  blender --background --factory-startup --python build_wz36_sd2.py -- <output folder>

The game's Polish Bofors (POL/Canon/Canon_Bofors_37mmAT_POL: High, Mid, Low and the crew boxes)
is read from its packs by sd2_mesh.py and keeps its own Polish paint. It replaces our own model
of the gun (models/WZ36_BOFORS, spec_wz36.py) under the same name, so the unit does not change.

In SD44 the gun plays the animations of the US M3 37 mm, which store every node's position. The
nodes therefore get the M3's pivots and order from spec_wz36.py; the parts stay where they are
(the whole gun moves 7 cm back, to put its axle on the M3's). Output in build/ (game data).
"""

import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import game_gun as G  # noqa: E402
import sd2_build as B  # noqa: E402
import sd2_mesh as SD2  # noqa: E402
import spec_wz36 as SPEC  # noqa: E402

STEM = SPEC.STEM
OUT = os.path.abspath(sys.argv[sys.argv.index("--") + 1])
TEX = os.path.join(OUT, "textures")
BASE = r"assets\3d\units\pol\canon"
NAME = "canon_bofors_37mmat_pol"
# Suffix: (mesh, folder of its textures, texture size).
VERSIONS = {"": (r"%s\%s\%s.ase2ndfbin" % (BASE, NAME, NAME), r"%s\%s" % (BASE, NAME), 2048),
            "_MID": (r"%s\%s_mid\%s_mid.ase2ndfbin" % (BASE, NAME, NAME), r"%s\%s_mid" % (BASE, NAME), 1024),
            "_LOW": (r"%s\lods\%s_low.ase2ndfbin" % (BASE, NAME), r"%s\%s_mid" % (BASE, NAME), 256)}
BOXES = r"%s\%s\boites_%s.ase2ndfbin" % (BASE, NAME, NAME)
OBJECTS = {"chassis": "Chassis", "tourelle_01": "Tourelle_01", "axe_canon_01": "Axe_Canon_01", "canon_01": "Canon_01",
           "bras_gauche": "Bras_Gauche", "bras_droit": "Bras_Droit", "roue_droite_01": "Roue_D1", "roue_gauche_01": "Roue_G1"}
PARENTS = {"Tourelle_01": "Chassis", "Axe_Canon_01": "Tourelle_01", "Canon_01": "Axe_Canon_01", "Bras_Gauche": "Chassis",
           "Bras_Droit": "Chassis", "Roue_D1": "Chassis", "Roue_G1": "Chassis", "Fx_tourelle1_tir_01": "Canon_01",
           "Fx_Stress_01": "Chassis", "Remorque_2": "Bras_Droit"}
# The M3's pivots, game units (X forward, Y left) -> Blender metres.
PIVOTS = {name: np.array([-y, x, z]) / 203.0 for name, (x, y, z) in SPEC.PIVOTS.items()}
CREW = {"canon_at": "Canon_AT", "servant_g": "servant_G", "servant_d": "servant_D"}


def build(suffix):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    source, textures, size = VERSIONS[suffix]
    parts, nodes = SD2.read_model(ARCHIVES, source)
    where = {label: np.array(position) for label, _, position in nodes}
    shift = np.array([0.0, PIVOTS["Chassis"][1] - where["chassis"][1], 0.0])
    names = [label for label, _, _ in nodes]
    objects = {}
    for part in parts:
        part = dict(part, xyz=part["xyz"] + shift)
        first = part["faces"][:, 0]
        bone = part["bones"][first, part["weights"][first].argmax(1)]
        for k in np.unique(bone):
            name = OBJECTS[names[k]]
            objects[name] = B.mesh_object(name, part, part["faces"][bone == k], PIVOTS[name])
    for kind, picture in zip(("", "_SC", "_GLO", "_NM"), B.pictures(ARCHIVES, textures)):
        if suffix == "_LOW":
            step = picture.shape[0] // size
            picture = picture.reshape(size, step, size, step, 3).mean((1, 3))
        B.save_png(TEX, STEM + suffix + kind + ".png", picture)
    mat = B.main_material(STEM, TEX, suffix)
    for obj in objects.values():
        obj.data.materials.append(mat)
    tow = where["remorque_2"] * np.array([-1.0, 1.0, 1.0])  # the M3 has it on the right trail
    helpers = {"Fx_tourelle1_tir_01": where["fx_tourelle1_tir_01"], "Fx_Stress_01": where["fx_stress_01"],
               "Remorque_2": tow, "FX_Fumee_Roue_G1": where["fx_fumee_roue_g1"], "FX_Fumee_Roue_D1": where["fx_fumee_roue_d1"]}
    for name, position in helpers.items():
        obj = bpy.data.objects.new(name, None)
        obj.empty_display_type, obj.empty_display_size = "CUBE", 0.03
        bpy.context.collection.objects.link(obj)
        obj.location = position + shift
        objects[name] = obj
    bpy.context.view_layer.update()
    for name, parent in PARENTS.items():
        world = objects[name].matrix_world.copy()
        objects[name].parent = objects[parent]
        bpy.context.view_layer.update()
        objects[name].matrix_world = world
    bpy.context.view_layer.update()
    bpy.context.scene["eug_node_order"] = ",".join(SPEC.NODE_ORDER)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, STEM + suffix + ".blend"))
    if not suffix:
        G.render_card(os.path.join(OUT, "renders", "render_przod_3_4.png"), 1.1)
    tris = 0
    for obj in objects.values():
        if obj.type == "MESH":
            obj.data.calc_loop_triangles()
            tris += len(obj.data.loop_triangles)
    print("BUILT", STEM + suffix, "triangles", tris, "objects", len(objects))
    return shift


def build_boxes(shift):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for label, _, position in SD2.pack(ARCHIVES, "skeleton_all").nodes(BOXES):
        obj = bpy.data.objects.new(CREW[label], None)
        obj.empty_display_type = "CUBE"
        bpy.context.collection.objects.link(obj)
        obj.location = np.array(position) + shift
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "Boites_" + STEM + ".blend"))
    print("BUILT Boites_" + STEM)


os.makedirs(TEX, exist_ok=True)
ARCHIVES = SD2.Archives(SD2.game_folder())
for version in VERSIONS:
    SHIFT = build(version)
build_boxes(SHIFT)
print("WZ36_DONE")
