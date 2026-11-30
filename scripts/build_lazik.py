"""Build the Polski Fiat 508 Lazik from an installed Steel Division 2.

  blender --background --factory-startup --python build_lazik.py -- <output folder>

The game's Fiat 508 (POL/Vehicule/Fiat_508_Lazik_POL) is read from its packs by sd2_mesh.py:
High and Mid meshes, textures and the node positions; Low is the Mid version decimated. The nodes
become those of SD44's Jeep_MMG, the unit the Lazik is based on: Chassis with the windscreen as
its second (glass) material, Tourelle_01 -> Axe_Canon_01 -> Canon_01 (the rkm wz. 28), the rear
axle Roue_02 and the front wheels Roue_Droite_01 / Roue_Gauche_01.

The Home Army paint (blotches and kotwica badges) is replaced by the 1936 camouflage of our
models; leather, canvas, rubber and metal stay. Output in build/ (game data, not for the repo).
"""

import math
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import game_gun as G  # noqa: E402
import glass  # noqa: E402
import sd2_build as B  # noqa: E402
import sd2_mesh as SD2  # noqa: E402

ARGUMENTS = sys.argv[sys.argv.index("--") + 1:]
OUT = os.path.abspath(ARGUMENTS[0])
# "transport" as the second argument: the unarmed car that carries two soldiers (model LAZIKT),
# without the machine gun and with the seats of the game's transport Jeep.
TRANSPORT = ARGUMENTS[1:2] == ["transport"]
STEM = "LAZIKT" if TRANSPORT else "LAZIK"
GUN = ("Tourelle_01", "Axe_Canon_01", "Canon_01", "Fx_tourelle1_tir_01")
TEX = os.path.join(OUT, "textures")
BASE = r"assets\3d\units\pol\vehicule\fiat_508_lazik_pol"
SOURCES = {"": BASE + r"\fiat_508_lazik_pol.ase2ndfbin", "_MID": BASE + r"_mid\fiat_508_lazik_pol_mid.ase2ndfbin"}
# Node of the compiled skeleton -> object; the rest of the nodes are helpers.
OBJECTS = {"chassis": "Chassis", "window": "Chassis", "tourelle_01": "Tourelle_01", "axe_canon_01": "Axe_Canon_01",
           "canon_01": "Canon_01", "roue_02": "Roue_02", "roue_droite_01": "Roue_Droite_01",
           "roue_gauche_01": "Roue_Gauche_01"}
PARENTS = {"Tourelle_01": "Chassis", "Axe_Canon_01": "Tourelle_01", "Canon_01": "Axe_Canon_01"}
HELPERS = {"driver": ("Driver", "Chassis"), "fx_stress_01": ("Fx_Stress_01", "Chassis"),
           "fx_stress_02": ("Fx_Stress_02", "Chassis"), "remorque_1": ("Remorque_1", "Chassis"),
           "fx_tourelle1_tir_01": ("Fx_tourelle1_tir_01", "Canon_01"),
           "fx_fumee_roue_d1": ("FX_Fumee_Roue_D1", None), "fx_fumee_roue_g1": ("FX_Fumee_Roue_G1", None)}
LOW_FACES = 620
BRIGHTNESS = 1.05
LUMA = np.array([0.299, 0.587, 0.114], np.float32)


def camouflage_colours(rgb):
    """Texels of the Home Army blotches: yellow-green, green or orange, saturated."""
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    mx, mn = rgb.max(-1), rgb.min(-1)
    sat = (mx - mn) / np.maximum(mx, 1e-4)
    yellow = (g > 0.88 * r) & (sat > 0.28) & (mx > 0.22)
    green = (g >= r) & (sat > 0.12) & (mx > 0.14)
    return yellow | green


def repaint(rgb, objects):
    h, w = rgb.shape[:2]
    body, wheels = [], []
    for obj in objects:
        if obj.name.startswith("Roue"):
            wheels.append(obj)
            continue
        if obj.name != "Chassis":
            continue  # the machine gun keeps its wood and steel
        painted = []
        for piece in B.components(obj):
            if camouflage_colours(B.sample(rgb, obj, piece)).mean() > 0.10:
                painted += piece
        body.append(B.part_of(obj, painted, "paint_" + obj.name))
        print("PAINTED polygons %d of %d" % (len(painted), len(obj.data.polygons)))
    bpy.context.view_layer.update()
    P = G.texel_positions(body, w, h)
    mask = ~np.isnan(P[..., 0])
    lum = rgb @ LUMA
    # Badges: white or red paint, with the letters inside them.
    mx, mn = rgb.max(-1), rgb.min(-1)
    sat = (mx - mn) / np.maximum(mx, 1e-4)
    white = (mx > 0.55) & (sat < 0.20)
    red = (rgb[..., 0] > 0.34) & (rgb[..., 1] < 0.50 * rgb[..., 0])
    reach = max(3, w // 90)
    near = lambda a: B.blur((a & mask).astype(np.float32), reach) > 0.03  # noqa: E731
    badge = near(white) & near(red) & mask
    badge = B.blur(badge.astype(np.float32), max(2, w // 340)) > 0.2
    # Other white surfaces (headlamp glass, number plates) are not paint.
    other = B.blur((white & mask & ~badge).astype(np.float32), max(2, w // 500)) > 0.45
    mask &= ~other
    # Details without the blotches: brightness against the blotch around it.
    radius = max(4, w // 170)
    weight = B.blur(mask.astype(np.float32), radius)
    around = B.blur(lum * mask, radius) / np.maximum(weight, 1e-3)
    detail = np.clip((lum + 0.03) / (around + 0.03), 0.6, 1.15)
    detail = np.where(badge, 1.0, detail)
    out = rgb.copy()
    out[mask] = np.clip(G.camouflage(P[mask].astype(np.float64)) * detail[mask][:, None] * BRIGHTNESS, 0, 1)
    # Wheels: the painted rims take the olive, tyres stay.
    Q = G.texel_positions(wheels, w, h)
    rim = ~np.isnan(Q[..., 0])
    coat = G.smooth(0.18, 0.34, sat) * G.smooth(0.10, 0.20, lum) * rim
    olive = G.OLIVE * np.clip(lum / max(float(np.median(lum[coat > 0.5])), 0.05), 0.4, 1.6)[..., None] * BRIGHTNESS
    out = out * (1 - coat[..., None]) + olive * coat[..., None]
    for obj in body:
        bpy.data.objects.remove(obj)
    return out


def build(archives, suffix, source, low):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    parts, nodes = SD2.read_model(archives, source)
    where = {label: np.array(position) for label, _, position in nodes}
    label_of = [label for label, _, _ in nodes]
    objects, pane = {}, None
    for part in parts:
        first = part["faces"][:, 0]
        bone = part["bones"][first, part["weights"][first].argmax(1)]
        for b in np.unique(bone):
            label = label_of[b]
            if label == "window":
                pane = (part, part["faces"][bone == b])
                continue
            name = OBJECTS[label]
            if TRANSPORT and name in GUN:
                continue
            objects[name] = B.mesh_object(name, part, part["faces"][bone == b], where[label])
    bpy.context.view_layer.update()
    for child, parent in PARENTS.items():
        if child not in objects:
            continue
        world = objects[child].matrix_world.copy()
        objects[child].parent = objects[parent]
        objects[child].matrix_world = world

    tail = "_mid" if suffix else ""
    diffuse, specular, glossiness, normal = B.pictures(archives, BASE + tail)
    pictures = {"": repaint(diffuse, list(objects.values())), "_SC": specular, "_GLO": glossiness, "_NM": normal}
    name_suffix = "_LOW" if low else suffix
    for kind, picture in pictures.items():
        if low:
            step = picture.shape[0] // 256
            picture = picture.reshape(256, step, 256, step, 3).mean((1, 3))
        B.save_png(TEX, STEM + name_suffix + kind + ".png", picture)
    mat = B.main_material(STEM, TEX, name_suffix)
    for obj in objects.values():
        obj.data.materials.append(mat)
    if low:
        B.decimate(list(objects.values()), LOW_FACES)

    part, faces = pane
    corners = list(dict.fromkeys(int(v) for v in faces.ravel()))
    c = part["xyz"][corners].mean(0)
    corners.sort(key=lambda v: math.atan2(part["xyz"][v][2] - c[2], part["xyz"][v][0] - c[0]))
    quad = [tuple(part["xyz"][v]) for v in corners]
    vitre = glass.material(STEM, TEX)
    glass.add_panes("Szyba", [quad, quad[::-1]], vitre, objects["Chassis"])
    places = {name: (where[label], parent) for label, (name, parent) in HELPERS.items()
              if not (TRANSPORT and name in GUN)}
    if TRANSPORT:
        # Seats as in the game's Jeep: next to the driver and in the middle of the back seat.
        driver = where["driver"]
        places["Transport_01"] = (driver * np.array([-1.0, 1.0, 1.0]), "Chassis")
        places["Transport_02"] = (np.array([0.0, driver[1] - 0.75, driver[2] + 0.1]), "Chassis")
    for name, (position, parent) in places.items():
        obj = bpy.data.objects.new(name, None)
        obj.empty_display_size = 0.05
        bpy.context.collection.objects.link(obj)
        obj.location = position
        if parent:
            bpy.context.view_layer.update()
            world = obj.matrix_world.copy()
            obj.parent = objects[parent]
            obj.matrix_world = world
    bpy.context.view_layer.update()
    if not suffix:
        # The texture paths are relative to the saved file.
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, STEM + ".blend"))
        G.render_card(os.path.join(OUT, "renders", "render_przod_3_4.png"), 1.35)
    glass.join_into_chassis()
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, STEM + name_suffix + ".blend"))
    tris = 0
    for obj in bpy.context.scene.objects:
        if obj.type == "MESH":
            obj.data.calc_loop_triangles()
            tris += len(obj.data.loop_triangles)
    print("BUILT", STEM + name_suffix, "triangles", tris, "objects", len(bpy.context.scene.objects))


os.makedirs(TEX, exist_ok=True)
ARCHIVES = SD2.Archives(SD2.game_folder())
build(ARCHIVES, "", SOURCES[""], False)
build(ARCHIVES, "_MID", SOURCES["_MID"], False)
build(ARCHIVES, "_MID", SOURCES["_MID"], True)
print("LAZIK_DONE")
