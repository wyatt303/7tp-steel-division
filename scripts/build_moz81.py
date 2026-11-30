"""Build the 81 mm wz. 31 mortar (Stokes-Brandt) from an installed Steel Division 2.

  blender --background --factory-startup --python build_moz81.py -- <output folder>

The game's Brandt mortar (GER/Canon/Brandt_81mm_Mortar, the captured French one; Poland built the
same mortar under licence as the wz. 31) is read from its packs by sd2_mesh.py and keeps its
olive paint. SD2 has one version of it; Mid and Low are made from it.

In SD44 the unit copies the Polish 3-inch mortar, which shows the US 81 mm M1 (also a Brandt) and
plays its animations. They move the Chassis (the whole mortar, when it is carried) and fold the
bipod (Pied). The model therefore has the M1's nodes, order, pivots and rotations (NODES):
Chassis = base plate, Tube = barrel, Pied = bipod; Tourelle_01, Axe_Canon_01 and Canon_01 are
helpers, as in the M1, so the barrel does not follow the aim. The bipod folds about the M1's
point, lower than its own collar. Output in build/ (game data).
"""

import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import game_gun as G  # noqa: E402
import sd2_build as B  # noqa: E402
import sd2_mesh as SD2  # noqa: E402

STEM = "MOZ81"
OUT = os.path.abspath(sys.argv[sys.argv.index("--") + 1])
TEX = os.path.join(OUT, "textures")
BASE = r"assets\3d\units\ger\canon\brandt_81mm_mortar"
SOURCE = BASE + r"\brandt_81mm_mortar.ase2ndfbin"
# Suffix: (part of the triangles kept, texture size).
VERSIONS = {"": (1.0, 512), "_MID": (0.45, 256), "_LOW": (0.12, 128)}
# The gun stands on the ground (its lowest point is 8 cm under it in SD2) and a little further
# back, so that the bipod's collar comes near the M1's.
SHIFT = np.array([0.0, -0.25, 0.08])
# Nodes of the M1 81 mm in its file's order: parent, pivot (Blender metres), rotation rows (game axes).
TILT = (0.572, -0.0, 0.82, 0.0, 1.0, 0.0, -0.82, 0.0, 0.572)
NODES = [
    ("Chassis", None, (0.0, 0.0, 0.543), (0.999, -0.013, -0.034, 0.014, 1.0, 0.011, 0.034, -0.011, 0.999)),
    ("Tube", "Chassis", (-0.015, -0.184, 0.502), (0.584, -0.017, 0.811, 0.014, 1.0, 0.011, -0.811, 0.005, 0.584)),
    ("Pied", "Chassis", (-0.012, 0.0, 0.544), (0.956, -0.016, 0.292, 0.014, 1.0, 0.011, -0.292, -0.006, 0.956)),
    ("Tourelle_01", "Chassis", (-0.015, -0.066, 0.67), TILT),
    ("Axe_Canon_01", "Tourelle_01", (-0.015, 0.003, 0.769), TILT),
    ("Canon_01", "Axe_Canon_01", (-0.015, 0.069, 0.862), TILT),
    ("Fx_tourelle1_tir_01", "Canon_01", None, TILT),  # at our muzzle
]
MESHES = {"chassis": "Chassis", "canon_01": "Tube", "axe_canon_01": "Pied"}
CREW = {"Canon_AT": (0.012, 0.065, 0.0), "servant_G": (-0.571, -0.475, 0.0), "servant_D": (0.544, -0.544, 0.0)}  # as the M1


def textures(suffix, size):
    path = "pc\\texturegroup\\" + BASE + "\\%s.tgv"
    da = SD2.read_texture(ARCHIVES, path % "tsccombda_combineddatexture01")[::-1].astype(np.float32) / 255
    gs = SD2.read_texture(ARCHIVES, path % "tsccombgs_combinedgstexture01")[::-1].astype(np.float32) / 255
    pictures = {"": da[..., :3], "_A": np.repeat(da[..., 3:], 3, 2), "_GLO": np.repeat(gs[..., :1], 3, 2),
                "_SC": np.repeat(gs[..., 1:], 3, 2)}
    for kind, picture in pictures.items():
        step = picture.shape[0] // size
        if step > 1:
            picture = picture.reshape(size, step, size, step, 3).mean((1, 3))
        B.save_png(TEX, STEM + suffix + kind + ".png", picture)
    mat = bpy.data.materials.new("M_" + STEM)
    mat.use_nodes = True
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    for key, kind in (("diffuse", ""), ("specular", "_SC"), ("glossiness", "_GLO"), ("alpha", "_A")):
        name = STEM + suffix + kind + ".png"
        mat["eug_" + key] = name
        image = bpy.data.images.load(os.path.join(TEX, name))
        image.filepath = "//textures/" + name
        image.use_fake_user = True
        if key == "diffuse":
            node = mat.node_tree.nodes.new("ShaderNodeTexImage")
            node.image = image
            mat.node_tree.links.new(node.outputs["Color"], bsdf.inputs["Base Color"])
        else:
            image.colorspace_settings.name = "Non-Color"
    mat["eug_no_normal"] = True  # as the game's own mortar
    return mat


def build(suffix):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    ratio, size = VERSIONS[suffix]
    parts, nodes = SD2.read_model(ARCHIVES, SOURCE)
    where = {label: np.array(position) for label, _, position in nodes}
    names = [label for label, _, _ in nodes]
    pivots = {name: np.array(pivot) for name, _, pivot, _ in NODES if pivot}
    objects = {}
    for part in parts:
        part = dict(part, xyz=part["xyz"] + SHIFT)
        first = part["faces"][:, 0]
        bone = part["bones"][first, part["weights"][first].argmax(1)]
        for k in np.unique(bone):
            name = MESHES[names[k]]
            objects[name] = B.mesh_object(name, part, part["faces"][bone == k], pivots[name])
    mat = textures(suffix, size)
    for obj in objects.values():
        obj.data.materials.append(mat)
        if ratio < 1:
            bpy.context.view_layer.objects.active = obj
            mod = obj.modifiers.new("lod", "DECIMATE")
            mod.ratio = ratio
            bpy.ops.object.modifier_apply(modifier=mod.name)
    for name, parent, pivot, rows in NODES:
        if name not in objects:
            obj = bpy.data.objects.new(name, None)
            obj.empty_display_type, obj.empty_display_size = "CUBE", 0.03
            obj["eug_helper_class"] = "PointHelper"
            bpy.context.collection.objects.link(obj)
            obj.location = pivot if pivot else where["fx_tourelle1_tir_01"] + SHIFT
            objects[name] = obj
        objects[name]["eug_tm"] = rows
    bpy.context.view_layer.update()
    for name, parent, _, _ in NODES:
        if parent:
            world = objects[name].matrix_world.copy()
            objects[name].parent = objects[parent]
            bpy.context.view_layer.update()
            objects[name].matrix_world = world
    bpy.context.view_layer.update()
    bpy.context.scene["eug_node_order"] = ",".join(name for name, _, _, _ in NODES)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, STEM + suffix + ".blend"))
    if not suffix:
        G.render_card(os.path.join(OUT, "renders", "render_przod_3_4.png"), 1.8)
    tris = 0
    for obj in objects.values():
        if obj.type == "MESH":
            obj.data.calc_loop_triangles()
            tris += len(obj.data.loop_triangles)
    print("BUILT", STEM + suffix, "triangles", tris, "objects", len(objects))


def build_boxes():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for name, position in CREW.items():
        obj = bpy.data.objects.new(name, None)
        obj.empty_display_type = "CUBE"
        bpy.context.collection.objects.link(obj)
        obj.location = position
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "Boites_" + STEM + ".blend"))
    print("BUILT Boites_" + STEM)


os.makedirs(TEX, exist_ok=True)
ARCHIVES = SD2.Archives(SD2.game_folder())
for version in VERSIONS:
    build(version)
build_boxes()
print("MOZ81_DONE")
