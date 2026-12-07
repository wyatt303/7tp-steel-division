"""Build the PZL.37B Los from an installed Steel Division 2.

  blender --background --factory-startup --python build_pzl37.py -- <output folder>

The PZL.37B of that game (ROU/Avion/PZL_P_37_B_ROU, the Romanian one) is read from its packs by
sd2_mesh.py. Mid and Low are made from the High mesh. The nodes become those of the Ju 88 S of
SD44, whose weapons and flight depiction the unit uses: two engines (Bloc_Moteur_1/2 with
Helice_LS_1/2), two rudders (Rudder_1/2) and one defensive gun, Tourelle_01, which here is the
dorsal gun. The nose and ventral guns have no weapon in SD44 and are fixed parts of the Chassis.
The landing gear goes to PZL37B_train, as in the aircraft of the game.

The Romanian paint and markings are replaced by the Polish ones of our P.11c: khaki upper
surfaces, light blue-grey undersides, checkerboards on the wings and the fins. Output in build/
(game data, not for the repo).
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

STEM = "PZL37B"
OUT = os.path.abspath(sys.argv[sys.argv.index("--") + 1])
TEX = os.path.join(OUT, "textures")
BASE = r"assets\3d\units\rou\avion\pzl_p_37_b_rou"
SOURCE = BASE + r"\pzl_p_37_b_rou.ase2ndfbin"
TRAIN = BASE + r"\pzl_p_37_b_rou_train.ase2ndfbin"
# Mid and Low are the meshes of SD2 itself (decimating High to their size tears the wings off).
# Mid has a texture layout of its own; Low is drawn on the sheet all Romanian aircraft share at
# that distance, which stays at its full size because the Los takes only a part of it.
SOURCES = {"": SOURCE, "_MID": BASE + r"_mid\pzl_p_37_b_rou_mid.ase2ndfbin",
           "_LOW": r"assets\3d\units\rou\avion\lods\pzl_p_37_b_rou_low.ase2ndfbin"}
PAINT = {"": BASE, "_MID": BASE + "_mid", "_LOW": r"assets\3d\units\rou\avion\lods"}
# Suffix: texture size (0: as it is).
VERSIONS = {"": 2048, "_MID": 1024, "_LOW": 0}
# Node of the compiled skeleton -> object. The dorsal gun (the second turret in SD2) is the first here.
OBJECTS = {"chassis": "Chassis", "aileron_d": "Aileron_D", "aileron_g": "Aileron_G",
           "bloc_moteur_1": "Bloc_Moteur_1", "helice_ls_1": "Helice_LS_1", "bloc_moteur_2": "Bloc_Moteur_2",
           "helice_ls_2": "Helice_LS_2", "elevator_d": "Elevator_D", "elevator_g": "Elevator_G",
           "rudder_1": "Rudder_1", "rudder_2": "Rudder_2",
           "tourelle_02": "Tourelle_01", "axe_canon_02": "Axe_Canon_01", "canon_02": "Canon_01"}
FIXED = ("tourelle_01", "axe_canon_01", "canon_01", "tourelle_03", "axe_canon_03", "canon_03")  # parts of the Chassis
PARENTS = {"Helice_LS_1": "Bloc_Moteur_1", "Helice_LS_2": "Bloc_Moteur_2", "Axe_Canon_01": "Tourelle_01",
           "Canon_01": "Axe_Canon_01", "Fx_tourelle1_tir_01": "Canon_01"}
HELPERS = {"fx_tourelle2_tir_01": "Fx_tourelle1_tir_01", "fx_stress_01": "Fx_Stress_01", "fx_stress_02": "Fx_Stress_02",
           "fx_vortex_d": "FX_Vortex_D", "fx_vortex_g": "FX_Vortex_G", "pilot": "Pilot", "pilot2": "Pilot2",
           "pilot3": "Pilot3"}
PROPS = ("Helice_LS_1", "Helice_LS_2")
FACING_BACK = ("Pilot2",)  # the dorsal gunner looks along his gun, to the rear
TURNED = (-1.0, 0.0, 0.0, 0.0, -1.0, 0.0, 0.0, 0.0, 1.0)
LUMA = np.array([0.299, 0.587, 0.114], np.float32)
BLADE = np.array([0.20, 0.20, 0.205], np.float32)

# Checkerboards (metres): centre and side of one square; estimates from photographs of the type.
WING = (6.6, 1.0, 0.50)          # span, Y
FIN = (2.63, -6.05, 1.05, 0.26)  # X of the fins, Y, Z


def normals_object(objects):
    """Copies whose vertices are the corner normals, so that texel_positions gives texel normals."""
    out = []
    for obj in objects:
        src = obj.data
        src.calc_loop_triangles()
        uv = src.uv_layers.active.data
        corners = src.corner_normals
        verts, faces, coords = [], [], []
        for tri in sorted(src.loop_triangles, key=lambda t: t.normal.z):
            faces.append(tuple(range(len(verts), len(verts) + 3)))
            for loop in tri.loops:
                corner = corners[loop].vector; verts.append(tuple(tri.normal if tri.normal.z > 0.3 and corner.z < 0.15 else corner))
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
    flat = (np.abs(nrm[:, 2]) > 0.6) & (y > -1.5) & (np.abs(x) > 4.5)
    for sign in (-1, 1):
        color = board(color, x - sign * span, y - cy, side, flat & (x * sign > 0))
    fx, fy, fz, side = FIN
    # Outer faces of both fins.
    for sign in (-1, 1):
        tail = (nrm[:, 0] * sign > 0.6) & (np.abs(x - sign * fx) < 0.35) & (y < -5.0)
        color = board(color, -(y - fy) * sign, z - fz, side, tail)
    return color


def repaint(rgb, shine, objects):
    h, w = rgb.shape[:2]
    outside = [o for o in objects if o.name not in PROPS + ("Canon_01",)]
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
    light = (lum > 0.38) & (sat < 0.20)
    blue = (b > 1.05 * r) & (lum > 0.30)
    red = (r > 0.20) & (g < 0.62 * r)
    yellow = (mx > 0.40) & (sat > 0.45) & (g > 0.6 * r) & (r > 1.2 * b)
    brown = (r > 1.08 * g) & (r > 0.16) & (sat > 0.22)
    with np.errstate(invalid="ignore"):
        number = (lum > 0.72) & (sat < 0.12) & (N[..., 2] > -0.2)  # white numbers on the fins
    mark = red & (sat > 0.6) | yellow | number
    # A UV island showing enough outer paint belongs to the skin with all its chips and markings.
    skin, count = [], 0
    for obj in outside:
        chosen = []
        for island in islands(obj):
            if B.sample((green | light | blue | brown | mark)[..., None], obj, island).mean() > 0.28:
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
    # Nothing but faint lines where the Romanian crosses, bands and numbers were.
    badge = B.blur((mark & mask).astype(np.float32), w // 340) > 0.05
    detail = np.where(badge, np.clip(detail, 0.95, 1.04), detail)
    pos, nrm = P[mask].astype(np.float64), N[mask].astype(np.float64)
    nrm /= np.maximum(np.linalg.norm(nrm, axis=1), 1e-6)[:, None]
    out = rgb.copy()
    out[mask] = np.clip(polish_paint(pos, nrm) * detail[mask][:, None], 0, 1)
    # Propellers: dark metal.
    Q = G.texel_positions([o for o in objects if o.name in PROPS], w, h)
    blade = ~np.isnan(Q[..., 0]) & ~mask
    out[blade] = BLADE * np.clip(0.75 + lum[blade], 0.8, 1.15)[:, None]
    print("PAINTED %.0f%% of covered texels, %d polygons" % (100.0 * mask.sum() / covered.sum(), count))
    even = [p.copy() for p in shine]
    for old, new in zip(shine, even):
        around = B.blur(old * mask[..., None], 4 * radius) / np.maximum(B.blur(mask.astype(np.float32), 4 * radius), 1e-3)[..., None]
        new[mask] = (0.3 * old + 0.7 * around)[mask]
    return out, even[0], even[1]


def shrink(picture, size):
    step = picture.shape[0] // size
    return picture.reshape(size, step, size, step, 3).mean((1, 3)) if step > 1 else picture


def unwrap(parts):
    """The packed V coordinate is a 10-bit fraction, so 1.0 comes back as 0.0: a vertex at the
    top edge of the texture lands at the bottom and its triangles cross the whole picture. A
    vertex at 0.0 goes to 1.0 when that fits the size of its triangles on the model better."""
    for part in parts:
        uv, xyz, faces = part["uv"], part["xyz"], part["faces"]
        zero = uv[:, 1] == 0.0
        error = np.zeros((len(uv), 2))
        for face in faces[zero[faces].any(1)]:
            for k in range(3):
                v, m, n = face[k], face[(k + 1) % 3], face[(k + 2) % 3]
                if not zero[v] or zero[m] or zero[n]:
                    continue
                density = np.linalg.norm(uv[m] - uv[n]) / max(np.linalg.norm(xyz[m] - xyz[n]), 1e-6)
                for choice in (0, 1):
                    here = np.array([uv[v, 0], float(choice)])
                    for other in (m, n):
                        error[v, choice] += abs(np.linalg.norm(here - uv[other]) - density * np.linalg.norm(xyz[v] - xyz[other]))
        moved = zero & (error[:, 1] < error[:, 0])
        uv[moved, 1] = 1.0
        # Triangles with two such vertices: both go to the edge the third vertex is near.
        t = uv[faces, 1]
        for face in faces[((t.max(1) - t.min(1)) > 0.5) & (t.max(1) > 0.5)]:
            for v in face:
                if uv[v, 1] == 0.0:
                    uv[v, 1] = 1.0
        t = uv[faces, 1]
        print("UNWRAP moved", int(moved.sum()), "of", int(zero.sum()), "crossing left", int(((t.max(1) - t.min(1)) > 0.5).sum()))
    return parts


def read(suffix):
    """Objects of one version of the model. Low has no gun: its nodes come from High, empty."""
    parts, nodes = SD2.read_model(ARCHIVES, SOURCES[suffix])
    unwrap(parts)
    where = {label: np.array(position) for label, _, position in SD2.read_model(ARCHIVES, SOURCE)[1]}
    where.update({label: np.array(position) for label, _, position in nodes})
    names = [label for label, _, _ in nodes]
    objects, panes, fixed = {}, None, []
    for part in parts:
        first = part["faces"][:, 0]
        bone = part["bones"][first, part["weights"][first].argmax(1)]
        for k in np.unique(bone):
            label, faces = names[k], part["faces"][bone == k]
            if label == "window":
                panes = B.mesh_object(glass.PREFIX + "Szyby", part, faces, where["chassis"])
            elif label in FIXED:
                fixed.append(B.mesh_object(label, part, faces, where["chassis"]))
            else:
                objects[OBJECTS[label]] = B.mesh_object(OBJECTS[label], part, faces, where[label])
    bpy.ops.object.select_all(action="DESELECT")
    for obj in fixed + [objects["Chassis"]]:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = objects["Chassis"]
    bpy.ops.object.join()
    for label, name in OBJECTS.items():
        if name not in objects:
            objects[name] = bpy.data.objects.new(name, bpy.data.meshes.new(name))  # the exporter wants gun nodes as meshes
            objects[name].data.uv_layers.new(name="UVMap")
            bpy.context.collection.objects.link(objects[name])
            objects[name].location = where[label]
    bpy.context.view_layer.update()
    return objects, panes, where


def build(suffix, textures):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    objects, panes, where = read(suffix)
    meshes = [o for o in objects.values() if o.type == "MESH"]
    size = VERSIONS[suffix]
    textures = textures.setdefault(PAINT[suffix], {})
    if not textures:
        diffuse, specular, glossiness, normal = B.pictures(ARCHIVES, PAINT[suffix])
        if not os.environ.get("PZL37_ORIGINAL"):  # set: keep the paint of SD2, to compare
            diffuse, specular, glossiness = repaint(diffuse, (specular, glossiness), [o for o in meshes if o.data.polygons])
        textures.update({"": diffuse, "_SC": specular, "_GLO": glossiness, "_NM": normal})
    for kind, picture in textures.items():
        B.save_png(TEX, STEM + suffix + kind + ".png", shrink(picture, size) if size else picture)
    mat = B.main_material(STEM, TEX, suffix)
    for obj in meshes:
        obj.data.materials.clear()
        obj.data.materials.append(mat)
    panes.data.materials.append(glass.material(STEM, TEX))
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


def build_train():
    """The landing-gear file: legs and wheels, and the points the game stands the aircraft on."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    parts, nodes = SD2.read_model(ARCHIVES, TRAIN)
    unwrap(parts)
    where = {label: np.array(position) for label, _, position in nodes}
    names = [label for label, _, _ in nodes]
    mat = B.main_material(STEM, TEX, "")
    made = {}
    for part in parts:
        first = part["faces"][:, 0]
        bone = part["bones"][first, part["weights"][first].argmax(1)]
        for k in np.unique(bone):
            name = {"train": "Train", "roue_avant": "Roue_Avant", "roue_arriere": "Roue_Arriere"}[names[k]]
            made[name] = B.mesh_object(name, part, part["faces"][bone == k], where[names[k]])
            made[name].data.materials.append(mat)
    for label, name in (("train_avant", "Train_Avant"), ("train_arriere", "Train_Arriere")):
        obj = bpy.data.objects.new(name, None)
        bpy.context.collection.objects.link(obj)
        obj.location = where[label]
        made[name] = obj
    bpy.context.view_layer.update()
    for name in ("Train_Avant", "Train_Arriere"):
        world = made[name].matrix_world.copy()
        made[name].parent = made["Train"]
        bpy.context.view_layer.update()
        made[name].matrix_world = world
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, STEM + "_train.blend"))
    print("BUILT", STEM + "_train")


os.makedirs(TEX, exist_ok=True)
ARCHIVES = SD2.Archives(SD2.game_folder())
PICTURES = {}
for version in VERSIONS:
    build(version, PICTURES)
build_train()
print("PZL37_DONE")
