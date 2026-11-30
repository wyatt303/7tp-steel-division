"""Build the PZL.43A from an installed Steel Division 2.

  blender --background --factory-startup --python build_pzl43.py -- <output folder>

The game's PZL.43A (BUL/Avion/PZL_43A, the Bulgarian one) is read from its packs by sd2_mesh.py.
SD2 has only a High mesh; it is decimated to SD44's budget, and Mid and Low are made from it. The
nodes become those of SD44's Ju87D_Stuka_bomb_x4, whose weapons and flight depiction the unit
uses: two fixed guns (Tourelle_01), the rear gunner (Tourelle_02), four bomb points (AS_1_1..4).
The gun under the fuselage has no weapon in SD44 and is a fixed part of the Chassis.

The Bulgarian paint and markings are replaced by the Polish ones of our P.11c: khaki upper
surfaces, light blue-grey undersides, checkerboards on the wings and the rudder. Cockpit, guns,
engine and tyres stay. Output in build/ (game data, not for the repo).
"""

import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import game_gun as G  # noqa: E402
import glass  # noqa: E402
import sd2_build as B  # noqa: E402
import sd2_mesh as SD2  # noqa: E402
import spec_p11 as P11  # noqa: E402

STEM = "PZL43A"
OUT = os.path.abspath(sys.argv[sys.argv.index("--") + 1])
TEX = os.path.join(OUT, "textures")
BASE = r"assets\3d\units\bul\avion\pzl_43a"
SOURCE = BASE + r"\pzl_43a.ase2ndfbin"
# Suffix: (triangles without the glass, texture size).
VERSIONS = {"": (10500, 2048), "_MID": (3600, 1024), "_LOW": (800, 256)}
# Node of the compiled skeleton -> object.
OBJECTS = {"chassis": "Chassis", "aileron_d": "Aileron_D", "aileron_g": "Aileron_G", "bloc_moteur_1": "Bloc_Moteur_1",
           "helice_ls_1": "Helice_LS_1", "elevator_d": "Elevator_D", "elevator_g": "Elevator_G",
           "roue_avant": "Roue_Avant", "rudder": "Rudder", "canon_01": "Canon_01", "tourelle_02": "Tourelle_02",
           "axe_canon_02": "Axe_Canon_02", "canon_02": "Canon_02"}
VENTRAL = ("tourelle_03", "axe_canon_03", "canon_03")  # turned to the rear and fixed to the Chassis
PARENTS = {"Helice_LS_1": "Bloc_Moteur_1", "Axe_Canon_01": "Tourelle_01", "Canon_01": "Axe_Canon_01",
           "Axe_Canon_02": "Tourelle_02", "Canon_02": "Axe_Canon_02",
           "Fx_tourelle1_tir_01": "Canon_01", "Fx_tourelle1_tir_02": "Canon_01", "Fx_tourelle2_tir_01": "Canon_02"}
HELPERS = {"tourelle_01": "Tourelle_01", "axe_canon_01": "Axe_Canon_01", "fx_tourelle1_tir_01": "Fx_tourelle1_tir_01",
           "fx_tourelle1_tir_02": "Fx_tourelle1_tir_02", "fx_tourelle2_tir_01": "Fx_tourelle2_tir_01",
           "fx_stress_01": "Fx_Stress_01", "fx_stress_02": "Fx_Stress_02", "fx_vortex_d": "FX_Vortex_D",
           "fx_vortex_g": "FX_Vortex_G", "pilot": "Pilot", "pilot2": "Pilot2", "pilot3": "Pilot3",
           # Four 50 kg bombs under the centre section, right and left in turn as in the Ju 87.
           "as_1_2": "AS_1_1", "as_1_1": "AS_1_2", "as_1_6": "AS_1_3", "as_1_5": "AS_1_4"}
FACING_BACK = ("Pilot2", "Pilot3")
TURNED = (-1.0, 0.0, 0.0, 0.0, -1.0, 0.0, 0.0, 0.0, 1.0)
LUMA = np.array([0.299, 0.587, 0.114], np.float32)
BLADE = np.array([0.20, 0.20, 0.205], np.float32)

# Checkerboards (metres): centre and side of one square; estimates from photographs of the type.
WING = (4.75, 1.65, 0.42)       # span, Y
RUDDER = (-4.86, 0.95, 0.23)    # Y, Z


def normals_object(objects):
    """Copies whose vertices are the corner normals, so that texel_positions gives texel normals."""
    out = []
    for obj in objects:
        src = obj.data
        src.calc_loop_triangles()
        uv = src.uv_layers.active.data
        corners = src.corner_normals
        verts, faces, coords = [], [], []
        for tri in src.loop_triangles:
            faces.append(tuple(range(len(verts), len(verts) + 3)))
            for loop in tri.loops:
                verts.append(tuple(corners[loop].vector))
                coords.append(tuple(uv[loop].uv))
        me = bpy.data.meshes.new("n_" + obj.name)
        me.from_pydata(verts, [], faces)
        layer = me.uv_layers.new(name="UVMap")
        for loop in me.loops:
            layer.data[loop.index].uv = coords[loop.vertex_index]
        new = bpy.data.objects.new("n_" + obj.name, me)
        bpy.context.collection.objects.link(new)
        out.append(new)
    bpy.context.view_layer.update()
    return out


def islands(obj):
    """Polygons of each connected piece of the UV map."""
    parent = {}

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    uv = obj.data.uv_layers.active.data
    keys = []
    for poly in obj.data.polygons:
        corners = [(obj.data.loops[k].vertex_index, round(uv[k].uv[0], 4), round(uv[k].uv[1], 4)) for k in poly.loop_indices]
        for c in corners:
            parent.setdefault(c, c)
        for c in corners[1:]:
            parent[find(c)] = find(corners[0])
        keys.append(corners[0])
    out = {}
    for index, key in enumerate(keys):
        out.setdefault(find(key), []).append(index)
    return list(out.values())


def board(color, u, v, side, mask):
    """Checkerboard as on our P.11c: upper left square red, border in the opposite colour."""
    edge = side * (1 + P11.CHECKER_BORDER)
    inside = mask & (np.abs(u) < edge) & (np.abs(v) < edge)
    is_red = ((u < 0) == (v > 0)) != ((np.abs(u) > side) | (np.abs(v) > side))
    paint = np.where(is_red[:, None], np.array(P11.RED, np.float32), np.array(P11.WHITE, np.float32))
    return np.where(inside[:, None], paint, color)


def polish_paint(pos, nrm):
    low = np.clip((-nrm[:, 2] - 0.15) / 0.3, 0, 1)[:, None]
    color = np.array(P11.KHAKI, np.float32) * (1 - low) + np.array(P11.UNDER, np.float32) * low
    x, y, z = pos[:, 0], pos[:, 1], pos[:, 2]
    span, cy, side = WING
    flat = (np.abs(nrm[:, 2]) > 0.6) & (y > -1.0) & (np.abs(x) > 3.0)
    for sign in (-1, 1):
        color = board(color, x - sign * span, y - cy, side, flat & (x * sign > 0))
    ry, rz, side = RUDDER
    tail = (np.abs(nrm[:, 0]) > 0.6) & (np.abs(x) < 0.2) & (y < -3.8)
    return board(color, -(y - ry), z - rz, side, tail)


def repaint(rgb, shine, objects):
    h, w = rgb.shape[:2]
    outside = [o for o in objects if o.name not in ("Helice_LS_1", "Canon_01", "Canon_02")]
    P = G.texel_positions(outside, w, h)
    extra = normals_object(outside)
    N = G.texel_positions(extra, w, h)
    for obj in extra:
        bpy.data.objects.remove(obj)
    covered = ~np.isnan(P[..., 0]) & ~np.isnan(N[..., 0])
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    lum = rgb @ LUMA
    mx, mn = rgb.max(-1), rgb.min(-1)
    sat = (mx - mn) / np.maximum(mx, 1e-4)
    green = (g >= 0.90 * r) & (g > 1.10 * b) & (mx > 0.15)
    light = (lum > 0.38) & (sat < 0.14)
    red = (r > 0.20) & (g < 0.62 * r) & (b > 0.55 * g)
    yellow = (mx > 0.48) & (sat > 0.50) & (g > 0.6 * r)
    mark = red | yellow
    # A UV island showing enough outer paint belongs to the skin with all its chips and markings.
    skin, count = [], 0
    for obj in outside:
        chosen = []
        for island in islands(obj):
            if B.sample((green | light | mark)[..., None], obj, island).mean() > 0.28:
                chosen += island
        count += len(chosen)
        if chosen:
            skin.append(B.part_of(obj, chosen, "skin_" + obj.name))
    bpy.context.view_layer.update()
    mask = covered & ~np.isnan(G.texel_positions(skin, w, h)[..., 0])
    for obj in skin:
        bpy.data.objects.remove(obj)
    # Brightness against the paint around it keeps lines and rivets; chips to bare metal are softened.
    radius = max(4, w // 170)
    weight = np.maximum(B.blur(mask.astype(np.float32), radius), 1e-3)
    detail = (lum + 0.06) / (B.blur(lum * mask, radius) / weight + 0.06)
    detail = np.clip(1 + (detail - 1) * 0.7, 0.78, 1.1)
    # Nothing but faint lines where the Bulgarian roundels, numbers and stripes were.
    x, y, nx, nz = np.abs(P[..., 0]), P[..., 1], N[..., 0], N[..., 2]
    with np.errstate(invalid="ignore"):
        badge = ((x > 2.6) & (x < 6.0) & (nz < -0.3) & (y > 0)) | ((x < 1.0) & (y > -4.2) & (y < -0.4) & (nz > -0.5)) |             ((x < 0.25) & (y < -3.5) & (np.abs(nx) > 0.5))
    badge |= B.blur((mark & mask).astype(np.float32), w // 340) > 0.05
    detail = np.where(badge, np.clip(detail, 0.95, 1.04), detail)
    pos, nrm = P[mask].astype(np.float64), N[mask].astype(np.float64)
    nrm /= np.maximum(np.linalg.norm(nrm, axis=1), 1e-6)[:, None]
    out = rgb.copy()
    out[mask] = np.clip(polish_paint(pos, nrm) * detail[mask][:, None], 0, 1)
    # Propeller: dark metal instead of red.
    Q = G.texel_positions([o for o in objects if o.name == "Helice_LS_1"], w, h)
    blade = ~np.isnan(Q[..., 0])
    out[blade] = BLADE * np.clip(0.75 + lum[blade], 0.8, 1.15)[:, None]
    print("PAINTED %.0f%% of covered texels, %d polygons" % (100.0 * mask.sum() / covered.sum(), count))
    # The chips shone as bare metal: the painted skin gets a more even shine.
    even = [p.copy() for p in shine]
    for old, new in zip(shine, even):
        around = B.blur(old * mask[..., None], 4 * radius) / np.maximum(B.blur(mask.astype(np.float32), 4 * radius), 1e-3)[..., None]
        new[mask] = (0.3 * old + 0.7 * around)[mask]
    return out, even[0], even[1]


def shrink(picture, size):
    step = picture.shape[0] // size
    return picture.reshape(size, step, size, step, 3).mean((1, 3)) if step > 1 else picture


def read():
    """Objects of the model at full detail."""
    parts, nodes = SD2.read_model(ARCHIVES, SOURCE)
    where = {label: np.array(position) for label, _, position in nodes}
    names = [label for label, _, _ in nodes]
    objects, panes, fixed = {}, None, []
    for part in parts:
        first = part["faces"][:, 0]
        bone = part["bones"][first, part["weights"][first].argmax(1)]
        for k in np.unique(bone):
            label, faces = names[k], part["faces"][bone == k]
            if label == "window":
                panes = B.mesh_object(glass.PREFIX + "Szyby", part, faces, where["chassis"])
            elif label in VENTRAL:
                turned = dict(part, xyz=part["xyz"].copy())
                pivot = where["tourelle_03"]
                turned["xyz"][:, :2] = 2 * pivot[:2] - part["xyz"][:, :2]
                fixed.append(B.mesh_object(label, turned, faces, where["chassis"]))
            else:
                objects[OBJECTS[label]] = B.mesh_object(OBJECTS[label], part, faces, where[label])
    bpy.ops.object.select_all(action="DESELECT")
    for obj in fixed + [objects["Chassis"]]:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = objects["Chassis"]
    bpy.ops.object.join()
    bpy.context.view_layer.update()
    return objects, panes, where


def build(suffix, textures):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    objects, panes, where = read()
    target, size = VERSIONS[suffix]
    if not textures:
        diffuse, specular, glossiness, normal = B.pictures(ARCHIVES, BASE)
        if not os.environ.get("PZL43_ORIGINAL"):  # set: keep SD2's paint, to compare
            diffuse, specular, glossiness = repaint(diffuse, (specular, glossiness), list(objects.values()))
        textures.update({"": diffuse, "_SC": specular, "_GLO": glossiness, "_NM": normal})
    for kind, picture in textures.items():
        B.save_png(TEX, STEM + suffix + kind + ".png", shrink(picture, size))
    mat = B.main_material(STEM, TEX, suffix)
    for obj in objects.values():
        obj.data.materials.clear()
        obj.data.materials.append(mat)
    B.decimate(list(objects.values()), target)
    panes.data.materials.append(glass.material(STEM, TEX))
    if suffix:
        B.decimate([panes], {"_MID": 250, "_LOW": 70}[suffix])
    for label, name in HELPERS.items():
        obj = bpy.data.objects.new(name, None)
        obj.empty_display_size = 0.05
        bpy.context.collection.objects.link(obj)
        obj.location = where[label]
        if name in FACING_BACK:
            obj["eug_tm"] = TURNED
        objects[name] = obj
    bpy.context.view_layer.update()
    for name, obj in objects.items():
        if name != "Chassis":
            world = obj.matrix_world.copy()
            obj.parent = objects[PARENTS.get(name, "Chassis")]
            bpy.context.view_layer.update()
            obj.matrix_world = world
    panes.parent = objects["Chassis"]
    bpy.context.view_layer.update()
    if not suffix:
        # The texture paths are relative to the saved file.
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, STEM + ".blend"))
        G.render_card(os.path.join(OUT, "renders", "render_przod_3_4.png"), 0.9)
    glass.join_into_chassis()
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, STEM + suffix + ".blend"))
    tris = 0
    for obj in bpy.context.scene.objects:
        if obj.type == "MESH":
            obj.data.calc_loop_triangles()
            tris += len(obj.data.loop_triangles)
    print("BUILT", STEM + suffix, "triangles", tris, "objects", len(bpy.context.scene.objects))
    return where


def build_train(where):
    """The landing-gear file: the points the game stands the aircraft on in the showroom."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for label, name in (("train_avant", "Train_Avant"), ("train_arriere", "Train_Arriere")):
        obj = bpy.data.objects.new(name, None)
        bpy.context.collection.objects.link(obj)
        obj.location = where[label]
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, STEM + "_train.blend"))
    print("BUILT", STEM + "_train")


os.makedirs(TEX, exist_ok=True)
ARCHIVES = SD2.Archives(SD2.game_folder())
PICTURES = {}
for version in VERSIONS:
    WHERE = build(version, PICTURES)
build_train(WHERE)
print("PZL43_DONE")
