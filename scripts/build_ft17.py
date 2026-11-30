"""Build the Renault FT (char canon, 37 mm SA 18) from an installed Steel Division 2.

  blender --background --factory-startup --python build_ft17.py -- <output folder>

The game's FT (GER/Char/FT17, the captured one) is read from its packs by sd2_mesh.py: High and
Mid; Low is the Mid version decimated, because SD2's own Low model uses a shared texture. Its
plain olive paint stays, only the German crosses on the turret are painted over.

The nodes are those of SD2, which are the same as in SD44's tanks: Chassis, Tourelle_01 ->
Axe_Canon_01 -> Canon_01, the wheels Roue_D1..D11 / Roue_G1..G11 under their Roue_Elev helpers
and the tracks Chenille_Droite_01 / Chenille_Gauche_01, which our exporter binds to the wheels.

A compiled mesh numbers its bones in its own way, without the helper nodes, so the parts are
recognised by their place: wheels by the nearest wheel node, tracks by their width, and the
three parts left are the turret, the cradle and the barrel, in that order.
Output in build/ (game data).
"""

import os
import re
import sys

import bmesh
import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import game_gun as G  # noqa: E402
import sd2_build as B  # noqa: E402
import sd2_mesh as SD2  # noqa: E402

STEM = "FT17"
OUT = os.path.abspath(sys.argv[sys.argv.index("--") + 1])
TEX = os.path.join(OUT, "textures")
BASE = r"assets\3d\units\ger\char"
# Suffix: (mesh, folder of its textures, texture size, triangles of hull and turret kept).
VERSIONS = {"": (BASE + r"\ft17\ft17.ase2ndfbin", BASE + r"\ft17", 2048, 1.0),
            "_MID": (BASE + r"\ft17_mid\ft17_mid.ase2ndfbin", BASE + r"\ft17_mid", 1024, 1.0),
            "_LOW": (BASE + r"\ft17_mid\ft17_mid.ase2ndfbin", BASE + r"\ft17_mid", 256, 0.2)}
TURRET = ("Tourelle_01", "Axe_Canon_01", "Canon_01")
LUMA = np.array([0.299, 0.587, 0.114], np.float32)


def game_name(label):
    """Node names as SD44 writes them."""
    name = "_".join(p.capitalize() if not p.isdigit() else p for p in label.split("_"))
    name = re.sub(r"_([dg])(\d+)$", lambda m: "_" + m.group(1).upper() + m.group(2), name)
    return {"Fx_Tourelle1_Tir_01": "Fx_tourelle1_tir_01", "Fx_Fumee_Chenille_D1": "FX_Fumee_Chenille_D1",
            "Fx_Fumee_Chenille_G1": "FX_Fumee_Chenille_G1"}.get(name, name)


def without_crosses(rgb):
    """Paint over the white and black of the German crosses with the paint around them."""
    h, w = rgb.shape[:2]
    lum = rgb @ LUMA
    mx, mn = rgb.max(-1), rgb.min(-1)
    sat = (mx - mn) / np.maximum(mx, 1e-4)
    white = (lum > 0.45) & (sat < 0.12)
    cross = B.blur(white.astype(np.float32), max(3, w // 110)) > 0.03
    around = ~cross & (lum > 0.10)
    reach = max(6, w // 40)
    fill = B.blur(rgb * around[..., None], reach) / np.maximum(B.blur(around.astype(np.float32), reach), 1e-3)[..., None]
    out = rgb.copy()
    out[cross] = fill[cross]
    print("CROSSES texels %.2f%%" % (100.0 * cross.mean()))
    return out


def groups(parts, nodes):
    """Faces of the model by SD44 node name; the tracks by side."""
    where = {label: np.array(position) for label, _, position in nodes}
    wheels = {label: p for label, p in where.items() if re.match(r"roue_[dg]\d+$", label)}
    found, tracks, rest = {}, {"Chenille_Droite_01": [], "Chenille_Gauche_01": []}, []
    for part in parts:
        first = part["faces"][:, 0]
        bone = part["bones"][first, part["weights"][first].argmax(1)]
        xyz = part["xyz"]
        whole = xyz[np.unique(part["faces"])]
        if np.ptp(whole[:, 0]) < 0.6:  # a part of its own on one side: a track of the High version
            tracks["Chenille_Droite_01" if whole[:, 0].mean() > 0 else "Chenille_Gauche_01"].append((part, part["faces"]))
            continue
        for k in np.unique(bone):
            faces = part["faces"][bone == k]
            points = xyz[np.unique(faces)]
            lo, hi, centre = points.min(0), points.max(0), (points.min(0) + points.max(0)) / 2
            if k == 0:
                found["Chassis"] = (part, faces)
            elif np.abs(points[:, 0]).min() > 0.5 and hi[0] - lo[0] > 1.0:
                # A piece of both tracks at once (the upper runs, bound to the hull).
                right = xyz[faces[:, 0], 0] > 0
                tracks["Chenille_Droite_01"].append((part, faces[right]))
                tracks["Chenille_Gauche_01"].append((part, faces[~right]))
            elif 0.3 < hi[0] - lo[0] < 0.6 and abs(centre[0]) > 0.6:
                tracks["Chenille_Droite_01" if centre[0] > 0 else "Chenille_Gauche_01"].append((part, faces))
            else:
                label, distance = min(((n, np.linalg.norm(p - centre)) for n, p in wheels.items()), key=lambda item: item[1])
                if distance < 0.12 and hi[0] - lo[0] < 0.3:
                    found[game_name(label)] = (part, faces)
                else:
                    rest.append((int(k), part, faces))
    if len(rest) != len(TURRET) or len(found) != 1 + len(wheels):
        raise RuntimeError("Parts not recognised: %d turret parts, %d of %d wheels" % (len(rest), len(found) - 1, len(wheels)))
    for name, (_, part, faces) in zip(TURRET, sorted(rest, key=lambda item: item[0])):
        found[name] = (part, faces)
    return found, tracks, where


def build(suffix):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    source, textures, size, ratio = VERSIONS[suffix]
    parts, nodes = SD2.read_model(ARCHIVES, source)
    found, tracks, where = groups(parts, nodes)
    labels = {game_name(label): label for label, _, _ in nodes}
    parents = {game_name(label): game_name(nodes[parent][0]) for label, parent, _ in nodes if parent >= 0}
    objects = {}
    for name, (part, faces) in found.items():
        objects[name] = B.mesh_object(name, part, faces, where[labels[name]])
    for name, pieces in tracks.items():
        bpy.ops.object.select_all(action="DESELECT")
        made = [B.mesh_object(name, part, faces, np.zeros(3)) for part, faces in pieces if len(faces)]
        for obj in made:
            obj.select_set(True)
        bpy.context.view_layer.objects.active = made[0]
        if len(made) > 1:
            bpy.ops.object.join()
        made[0].name = name
        objects[name] = made[0]
        if suffix:
            # The simpler tracks are ribbons with one side; SD44 does not draw the back of a face,
            # and under this narrow hull the inner side of the far track is in view.
            bm = bmesh.new()
            bm.from_mesh(made[0].data)
            copy = bmesh.ops.duplicate(bm, geom=bm.faces[:])
            bmesh.ops.reverse_faces(bm, faces=[f for f in copy["geom"] if isinstance(f, bmesh.types.BMFace)])
            bm.to_mesh(made[0].data)
            bm.free()
    bpy.ops.object.select_all(action="DESELECT")

    pictures = dict(zip(("", "_SC", "_GLO", "_NM"), B.pictures(ARCHIVES, textures)))
    pictures[""] = without_crosses(pictures[""])
    for kind, picture in pictures.items():
        step = picture.shape[0] // size
        if step > 1:
            picture = picture.reshape(size, step, size, step, 3).mean((1, 3))
        B.save_png(TEX, STEM + suffix + kind + ".png", picture)
    body = B.main_material(STEM, TEX, suffix)
    belt = body
    if not suffix:  # the High version has a texture of its own for the tracks
        for kind, picture in zip(("", "_SC", "_GLO", "_NM"), B.pictures(ARCHIVES, textures, "02")):
            B.save_png(TEX, STEM + "_tracks" + kind + ".png", picture)
        belt = B.main_material(STEM, TEX, "", "_tracks")
    for name, obj in objects.items():
        obj.data.materials.append(belt if name.startswith("Chenille") else body)
    if ratio < 1:
        for name in ("Chassis", "Tourelle_01"):
            bpy.context.view_layer.objects.active = objects[name]
            mod = objects[name].modifiers.new("low", "DECIMATE")
            mod.ratio = ratio
            bpy.ops.object.modifier_apply(modifier=mod.name)

    for name, label in labels.items():
        if name not in objects:
            obj = bpy.data.objects.new(name, None)
            obj.empty_display_type, obj.empty_display_size = "CUBE", 0.03
            bpy.context.collection.objects.link(obj)
            obj.location = where[label]
            objects[name] = obj
    bpy.context.view_layer.update()
    for name, parent in parents.items():
        world = objects[name].matrix_world.copy()
        objects[name].parent = objects[parent]
        bpy.context.view_layer.update()
        objects[name].matrix_world = world
    bpy.context.view_layer.update()
    G.tag_tracks()
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, STEM + suffix + ".blend"))
    if not suffix:
        G.render_card(os.path.join(OUT, "renders", "render_przod_3_4.png"), 1.15)
    tris = 0
    for obj in objects.values():
        if obj.type == "MESH":
            obj.data.calc_loop_triangles()
            tris += len(obj.data.loop_triangles)
    print("BUILT", STEM + suffix, "triangles", tris, "objects", len(objects))


os.makedirs(TEX, exist_ok=True)
ARCHIVES = SD2.Archives(SD2.game_folder())
for version in VERSIONS:
    build(version)
print("FT17_DONE")
