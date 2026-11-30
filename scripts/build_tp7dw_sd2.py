"""Build the twin-turret 7TP: the hull of Eugen's 7TP with the two turrets of our own model.

  blender --background --factory-startup --python build_tp7dw_sd2.py -- <output folder>

Steel Division 2 has no twin-turret 7TP, T-26 or Vickers E. The hull, suspension and tracks come
from the single-turret 7TP of the Steel Division 2 Modding Assets (GER/Char.zip, Panzer_7TP_GER,
as build_tp7_sd2.py); its turret is left out, the roof under it is closed. The two machine-gun
turrets come from our model (models/7TP_dwuwiezowy_wz30), enlarged by SCALE, because Eugen's
hull is larger than the real tank, and repainted from our camouflage to the colours of that
hull. The result replaces our model in the mod under the same name, TP7_DW; ours stays in
models/. Output in build/ (game data).
"""

import os
import shutil
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import game_gun as G  # noqa: E402
import sd2_build as B  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OURS = os.path.join(ROOT, "models", "7TP_dwuwiezowy_wz30")
OUT = os.path.abspath(sys.argv[sys.argv.index("--") + 1])
ASSETS = os.environ.get("SD2_MODDING_ASSETS",
                        r"D:\SteamLibrary\steamapps\common\Steel Division 2 Modding Assets\Mods\Assets\3D\Units")
STEM = "TP7_DW"
ROLLERS = ["Roue_%s%d" % (side, number) for side in "DG" for number in (10, 11, 12, 13)]
SD2_TURRET = ["Tourelle_01", "Axe_Canon_01", "Canon_01", "Fx_tourelle1_tir_01", "Tourelle_04", "Axe_Canon_04", "Canon_04",
              "fx_tourelle4_tir_01"]
# Our turrets: node -> parent in the finished model.
TURRETS = {"Tourelle_01": "Chassis", "Axe_Canon_01": "Tourelle_01", "Canon_01": "Axe_Canon_01",
           "Fx_tourelle1_tir_01": "Canon_01", "Tourelle_02": "Chassis", "Axe_Canon_02": "Tourelle_02",
           "Canon_02": "Axe_Canon_02", "Fx_tourelle2_tir_01": "Canon_02"}
# Roof of the fighting compartment: ours is 1.58 m wide with its front edge at Y 0.79 and Z 1.48,
# Eugen's 1.79 m wide with the front edge at Y 0.74 and Z 1.63.
SCALE = 1.13
FROM = Vector((0.0, 0.79, 1.48))
TO = Vector((0.005, 0.74, 1.63))
LUMA = np.array([0.299, 0.587, 0.114], np.float32)
SUFFIXES = iter(["", "_MID", "_LOW"])


def pixels(image):
    w, h = image.size
    return np.array(image.pixels[:], np.float32).reshape(h, w, 4)


def repaint(source, target, sand, dark):
    """Our green camouflage with its emblem -> the sand with dark blotches of Eugen's hull. The
    darkest patches of our pattern become the blotches; fine shading stays, and so does what is
    not paint (slits, bare metal: dark or grey)."""
    image = bpy.data.images.load(source)
    px = pixels(image)
    rgb = px[..., :3]
    lum = rgb @ LUMA
    mx, mn = rgb.max(-1), rgb.min(-1)
    sat = (mx - mn) / np.maximum(mx, 1e-4)
    paint = ((sat > 0.12) & (lum > 0.06)) | (lum > 0.45)
    radius = max(3, image.size[0] // 170)
    weight = np.maximum(B.blur(paint.astype(np.float32), radius), 1e-3)
    around = B.blur(lum * paint, radius) / weight
    values = around[paint]
    blotch = 1 - G.smooth(np.percentile(values, 22), np.percentile(values, 38), around)
    detail = np.clip((lum + 0.05) / (around + 0.05), 0.7, 1.25)
    goal = sand * (1 - blotch[..., None]) + dark * blotch[..., None]
    out = rgb.copy()
    out[paint] = np.clip(goal[paint] * detail[paint][:, None], 0, 1)
    px[..., :3] = out
    new = bpy.data.images.new("turret", image.size[0], image.size[1], alpha=True)
    new.colorspace_settings.name = image.colorspace_settings.name
    new.pixels.foreach_set(px.ravel())
    new.filepath_raw = target
    new.file_format = "PNG"
    new.save()
    bpy.data.images.remove(new)
    bpy.data.images.remove(image)
    print("TURRET PAINT %s: %.0f%% of the texture" % (os.path.basename(target), 100.0 * paint.mean()))


def turret_material(suffix):
    """Our turret textures under new names in the output folder, the colour repainted."""
    # The hull's picture in the output folder; our own model's texture has the same file name.
    wanted = os.path.normcase(os.path.join(OUT, STEM + suffix + ".png"))
    hull = next(i for i in bpy.data.images if os.path.normcase(os.path.abspath(bpy.path.abspath(i.filepath))) == wanted)
    px = pixels(hull)[..., :3].reshape(-1, 3)
    lum = px @ LUMA
    bright = px[(lum > np.percentile(lum, 60)) & (lum < np.percentile(lum, 90))]
    shade = px[(lum > np.percentile(lum, 20)) & (lum < np.percentile(lum, 35))]
    sand, dark = np.median(bright, 0), np.median(shade, 0)
    mat = bpy.data.materials.new("M_" + STEM + "_wieze")
    mat.use_nodes = True
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    for key, tail in (("diffuse", ""), ("specular", "_SC"), ("glossiness", "_GLO"), ("normal", "_NM")):
        source = os.path.join(OURS, "textures", STEM + suffix + tail + ".png")
        name = STEM + "_wieze" + suffix + tail + ".png"
        target = os.path.join(OUT, name)
        if key == "diffuse":
            repaint(source, target, sand, dark)
        else:
            shutil.copyfile(source, target)
        mat["eug_" + key] = name
        image = bpy.data.images.load(target)
        image.use_fake_user = True
        if key == "diffuse":
            node = mat.node_tree.nodes.new("ShaderNodeTexImage")
            node.image = image
            mat.node_tree.links.new(node.outputs["Color"], bsdf.inputs["Base Color"])
            mat.node_tree.nodes.active = node
        else:
            image.colorspace_settings.name = "Non-Color"
    return mat


def arrange(objects, order):
    suffix = next(SUFFIXES)
    bpy.context.view_layer.update()
    G.remove_nodes(objects, order, SD2_TURRET)
    # Under 64 nodes, as in build_tp7_sd2.py: the return rollers become parts of the Chassis.
    G.join_meshes(objects, order, ROLLERS)
    G.remove_nodes(objects, order, [n.replace("Roue_", "Roue_Elev_") for n in ROLLERS])

    before = set(bpy.data.objects)
    with bpy.data.libraries.load(os.path.join(OURS, STEM + suffix + ".blend")) as (source, wanted):
        wanted.objects = [name for name in source.objects if name in TURRETS]
    loaded = {obj.name.split(".")[0]: obj for obj in wanted.objects}
    if sorted(loaded) != sorted(TURRETS):
        raise RuntimeError("Turret nodes of our model not found: %s" % sorted(set(TURRETS) - set(loaded)))
    for obj in loaded.values():
        bpy.context.collection.objects.link(obj)
    bpy.context.view_layer.update()
    places = {name: obj.matrix_world.translation.copy() for name, obj in loaded.items()}
    mat = turret_material(suffix)
    for name, obj in loaded.items():
        obj.parent = None
        obj.matrix_world = Matrix.Translation(TO + SCALE * (places[name] - FROM))
        if obj.type == "MESH":
            obj.data.transform(Matrix.Scale(SCALE, 4))
            obj.data.materials.clear()
            obj.data.materials.append(mat)
    bpy.context.view_layer.update()
    for name, parent in TURRETS.items():
        obj = loaded[name]
        obj.name = name
        objects[name] = obj
        G.keep_world(obj, objects[parent])
        order.append(name)
    for extra in set(bpy.data.objects) - before - set(loaded.values()):
        bpy.data.objects.remove(extra)  # anything the turrets brought along (their old hull)
    if len(order) >= 64:
        raise RuntimeError("%d nodes: the game needs fewer than 64" % len(order))
    return order


G.build(STEM, os.path.join(ASSETS, "GER", "Char.zip"),
        [("Panzer_7TP_GER/Panzer_7TP_GER", ""), ("Panzer_7TP_GER_MID/Panzer_7TP_GER_MID", "_MID"),
         ("LODS/Panzer_7TP_GER_LOW", "_LOW")],
        None, OUT, None, painter=G.unchanged, arrange=arrange,
        texture_stems={"": "Panzer_7TP", "_MID": "Panzer_7TP_MID", "_LOW": "Panzer_7TP_LOW"})
print("TP7DW_SD2_DONE")
