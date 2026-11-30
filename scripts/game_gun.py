"""Guns made from the game's own models: import, 1936 camouflage repaint, textures, card render.

Used by build_bofors40.py and build_how100.py. High, Mid and Low are imported with
import_ase2ndfbin.py, keeping the node names, pivots, rotations and order, so the game's
animations of that gun still fit. The diffuse texture of each version is repainted: where the
original shows its paint, the 1936 olive / sand / brown camouflage of our models (as
texture_tk.py, sampled at the 3D position of every texel) replaces the colour, while the original
shading and details are kept. The other textures are copied unchanged.

Everything written here comes from game files: it goes to build/ and is made again on every
install (zainstaluj_mod.ps1); none of it belongs in the repository.
"""

import math
import os
import shutil
import sys
import zipfile

import bpy
import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import import_ase2ndfbin as IMP  # noqa: E402

ASSETS = os.environ.get("SD44_MODDING_ASSETS",
                        r"D:\SteamLibrary\steamapps\common\Steel Division Modding Assets\Mods\Assets\3D\Units")

# 1936 camouflage colours of our models (texture_tk.py).
OLIVE = np.array([68, 71, 46], np.float32) / 255
SAND = np.array([126, 117, 93], np.float32) / 255
BROWN = np.array([56, 48, 39], np.float32) / 255
TABLE = np.random.RandomState(1939).rand(65536).astype(np.float32)


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def noise3(p, seed):
    base = np.floor(p).astype(np.int64)
    f = (p - base).astype(np.float32)
    f = f * f * (3 - 2 * f)

    def corner(dx, dy, dz):
        index = ((base[:, 0] + dx) * 73856093) ^ ((base[:, 1] + dy) * 19349663) ^ ((base[:, 2] + dz) * 83492791) ^ seed
        return TABLE[index & 65535]

    x00 = corner(0, 0, 0) * (1 - f[:, 0]) + corner(1, 0, 0) * f[:, 0]
    x10 = corner(0, 1, 0) * (1 - f[:, 0]) + corner(1, 1, 0) * f[:, 0]
    x01 = corner(0, 0, 1) * (1 - f[:, 0]) + corner(1, 0, 1) * f[:, 0]
    x11 = corner(0, 1, 1) * (1 - f[:, 0]) + corner(1, 1, 1) * f[:, 0]
    y0 = x00 * (1 - f[:, 1]) + x10 * f[:, 1]
    y1 = x01 * (1 - f[:, 1]) + x11 * f[:, 1]
    return y0 * (1 - f[:, 2]) + y1 * f[:, 2]


def fbm(p, seed, octaves=3):
    total, amplitude, weight = 0, 1.0, 0.0
    for octave in range(octaves):
        total = total + noise3(p * (2 ** octave), seed + octave * 101) * amplitude
        weight += amplitude
        amplitude *= 0.5
    return total / weight


def texel_positions(objects, w, h):
    """3D position (Blender metres) of every texel covered by a triangle, -inf elsewhere."""
    P = np.full((h, w, 3), np.nan, np.float32)
    for obj in objects:
        me = obj.data
        me.calc_loop_triangles()
        uv = me.uv_layers.active.data
        mw = obj.matrix_world
        co = [mw @ v.co for v in me.vertices]
        for tri in me.loop_triangles:
            a, b, c = [Vector(uv[l].uv) for l in tri.loops]
            pa, pb, pc = [np.array(co[v], np.float32) for v in tri.vertices]
            A, B, C = (a.x * w, a.y * h), (b.x * w, b.y * h), (c.x * w, c.y * h)
            x0, x1 = max(int(min(A[0], B[0], C[0])) - 1, 0), min(int(max(A[0], B[0], C[0])) + 2, w)
            y0, y1 = max(int(min(A[1], B[1], C[1])) - 1, 0), min(int(max(A[1], B[1], C[1])) + 2, h)
            if x1 <= x0 or y1 <= y0:
                continue
            d = (B[1] - C[1]) * (A[0] - C[0]) + (C[0] - B[0]) * (A[1] - C[1])
            if abs(d) < 1e-9:
                continue
            X, Y = np.meshgrid(np.arange(x0, x1) + 0.5, np.arange(y0, y1) + 0.5)
            w0 = ((B[1] - C[1]) * (X - C[0]) + (C[0] - B[0]) * (Y - C[1])) / d
            w1 = ((C[1] - A[1]) * (X - C[0]) + (A[0] - C[0]) * (Y - C[1])) / d
            w2 = 1 - w0 - w1
            eps = 0.8 / max(math.sqrt(abs(d)), 1.0)
            inside = (w0 >= -eps) & (w1 >= -eps) & (w2 >= -eps)
            if not inside.any():
                continue
            pts = w0[..., None] * pa + w1[..., None] * pb + w2[..., None] * pc
            window = P[y0:y1, x0:x1]
            window[inside] = pts[inside]
    return P


def camouflage(pos):
    """1936 olive, sand and brown patches at 3D positions (Blender metres)."""
    q = pos * np.array([0.72, 0.46, 1.65])
    sand_f = fbm(q + 11.3, 3, 3)
    brown_f = fbm(q + np.array([41.7, 5.2, 19.9]), 77, 3)
    sand_cut, brown_cut = np.percentile(sand_f, 70), np.percentile(brown_f, 74)
    es, eb = sand_f.std() * 0.17, brown_f.std() * 0.17
    sand = smooth(sand_cut - es, sand_cut + es, sand_f)[..., None]
    brown = smooth(brown_cut - eb, brown_cut + eb, brown_f)[..., None]
    camo = OLIVE * (1 - sand) + SAND * sand
    camo = camo * (1 - brown) + BROWN * brown
    return camo


def olive_paint(rgb):
    """Greenish olive, moderately saturated, not too dark (rubber) nor bright (brass, markings)."""
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    mx, mn = rgb.max(-1), rgb.min(-1)
    sat = (mx - mn) / np.maximum(mx, 1e-4)
    greenish = (g >= r * 0.92) & (g >= b * 1.02)
    return (greenish & (mx > 0.06) & (mx < 0.75) & (sat > 0.06) & (sat < 0.65)).astype(np.float32)


def blue_paint(rgb):
    """Blue-grey German paint, fading out towards bare metal and rust."""
    mx = rgb.max(-1)
    blue = (rgb[..., 2] - rgb[..., 0]) / np.maximum(mx, 1e-4)
    return smooth(0.0, 0.05, blue) * (mx > 0.06) * (mx < 0.8)


def repaint(image, objects, target, paint_of, brightness=None, metal=1.0):
    w, h = image.size
    px = np.array(image.pixels[:], np.float32).reshape(h, w, 4)
    rgb = px[..., :3]
    P = texel_positions(objects, w, h)
    covered = ~np.isnan(P[..., 0])
    weight = paint_of(rgb) * covered
    paint = weight > 0.02
    lum = rgb @ np.array([0.299, 0.587, 0.114], np.float32)
    base = float(np.median(lum[weight > 0.5])) if (weight > 0.5).any() else 0.25
    pos = P[paint].astype(np.float64)
    camo = camouflage(pos)
    # Keep the original shading, edges and dirt: scale the camouflage by the texel's brightness
    # against the typical paint brightness.
    detail = np.clip(lum[paint] / base, 0.35, 1.8)[..., None]
    out = rgb.copy()
    # Olive patches keep the brightness of the original paint unless a factor is given; sand and
    # brown follow from it.
    olive_lum = float(OLIVE @ np.array([0.299, 0.587, 0.114], np.float32))
    factor = brightness or base / olive_lum
    fresh = np.clip(camo * detail * factor, 0, 1)
    keep = weight[paint][..., None]
    out[paint] = rgb[paint] * (1 - keep) + fresh * keep
    print("PAINT base lum %.3f olive %.3f factor %.2f" % (base, olive_lum, factor))
    if metal != 1.0:
        # Bare light metal and worn edges, too white next to our dark paint.
        bare = smooth(0.30, 0.50, lum) * (1 - weight) * covered
        out *= (1 - bare * (1 - metal))[..., None]
    px[..., :3] = out
    new = bpy.data.images.new(os.path.basename(target), w, h, alpha=True)
    new.colorspace_settings.name = image.colorspace_settings.name
    new.pixels.foreach_set(px.ravel())
    new.filepath_raw = target
    new.file_format = "PNG"
    new.save()
    print("REPAINTED", os.path.basename(target), w, h, "paint texels %.0f%%" % (100.0 * paint.sum() / max(covered.sum(), 1)))
    return new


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


def join_meshes(objects, order, names, target="Chassis"):
    """Make the meshes `names` parts of `target` (they stop being nodes)."""
    bpy.ops.object.select_all(action="DESELECT")
    for name in names:
        if name in objects:
            objects.pop(name).select_set(True)
            order.remove(name)
    objects[target].select_set(True)
    bpy.context.view_layer.objects.active = objects[target]
    bpy.ops.object.join()
    bpy.ops.object.select_all(action="DESELECT")


def remove_nodes(objects, order, names):
    for name in names:
        if name in objects:
            bpy.data.objects.remove(objects.pop(name))
            order.remove(name)


def unchanged(image, objects, target):
    """A painter for build(): the texture is copied as it is."""
    shutil.copyfile(bpy.path.abspath(image.filepath), target)
    return bpy.data.images.load(target)


def copy_opacity(source, target):
    """Copy an opacity map as an 8-bit picture. The 7TP of Steel Division 2 has a 16-bit one, and
    with it the game drew no tracks at all (the game's own opacity maps are 8-bit)."""
    with open(source, "rb") as handle:
        depth = handle.read(25)[24]
    if depth == 8:
        shutil.copyfile(source, target)
        return
    image = bpy.data.images.load(source)
    image.colorspace_settings.name = "Non-Color"
    w, h = image.size
    px = np.array(image.pixels[:], np.float32)
    flat = bpy.data.images.new("opacity8", w, h, alpha=False, float_buffer=False)
    flat.colorspace_settings.name = "Non-Color"
    flat.pixels.foreach_set(px)
    flat.filepath_raw = target
    flat.file_format = "PNG"
    flat.save()
    bpy.data.images.remove(flat)
    bpy.data.images.remove(image)  # the picture the importer loaded stays, build() points it at the copy
    print("OPACITY %s: %d-bit -> 8-bit" % (os.path.basename(target), depth))


def tag_tracks():
    """Mark the materials of the tracks as the game's own models do (the exporter writes the
    material parameter chenilledroite / chenillegauche from eug_tag; the importer does not read
    it). Only a material with a track texture of its own gets the mark, each side its own copy."""
    for name, tag in (("Chenille_Droite_01", "chenilledroite"), ("Chenille_Gauche_01", "chenillegauche")):
        obj = bpy.data.objects.get(name)
        if obj is None or obj.type != "MESH" or len(obj.data.materials) != 1:
            continue
        mat = obj.data.materials[0]
        if "_tracks" not in str(mat.get("eug_diffuse", "")):
            continue
        if mat.get("eug_tag") != tag:
            mat = mat.copy()
            mat["eug_tag"] = tag
            obj.data.materials[0] = mat
        print("TRACK", name, mat.name, tag)


def extract(archive, names, out):
    src = os.path.join(out, "src")
    with zipfile.ZipFile(archive) as z:
        for member in z.namelist():
            if any(member.startswith(n.rsplit("/", 1)[0] + "/" + n.rsplit("/", 1)[1]) for n in names):
                z.extract(member, src)
    return src


def render_card(path, distance=1.0):
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_WORKBENCH"
    sh = scene.display.shading
    sh.light, sh.color_type, sh.show_cavity = "STUDIO", "TEXTURE", True
    scene.render.film_transparent = False
    scene.render.resolution_x, scene.render.resolution_y = 1280, 720
    scene.view_settings.view_transform = "Standard"
    world = bpy.data.worlds.new("w")
    scene.world = world
    world.color = (0.75, 0.76, 0.74)
    pts = [o.matrix_world @ Vector(c) for o in scene.objects if o.type == "MESH" for c in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    c = (lo + hi) / 2
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam.data.lens = 40
    cam.location = c + Vector((5.4, 6.6, 3.1)) * (distance * max(hi - lo) / 6.76)
    cam.rotation_euler = (c - cam.location).to_track_quat("-Z", "Y").to_euler()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam)


def build(stem, archive, sources, boxes, out, paint_of, brightness=None, metal=1.0, painter=None, arrange=None, texture_stems=None):
    """archive: zip under the Modding Assets (nation/Canon.zip); sources: (path in it, suffix).
    boxes: the crew positions file of a towed gun, or None. painter(image, objects, target)
    replaces repaint() for models that need their own. Track textures are copied unchanged.
    arrange(objects by name, node order) may rebuild the nodes and returns the new order. An
    absolute archive path is used as it is (Steel Division 2 Modding Assets). texture_stems:
    {suffix: common start of the texture names} where it is not the model's name."""
    os.makedirs(out, exist_ok=True)
    src = extract(os.path.join(ASSETS, archive), [s for s, _ in sources] + ([boxes] if boxes else [])
                  + [s.rsplit("/", 1)[0] + "/" + (texture_stems or {})[x] for s, x in sources if x in (texture_stems or {})], out)
    for source, suffix in sources:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        created, order, materials, problems = IMP.import_file(os.path.join(src, *source.split("/")) + ".Ase2NdfBin")
        if problems:
            raise RuntimeError("Faces lost in " + ", ".join(problems))
        meshes = [o for o in created.values() if o.type == "MESH"]
        # The game's models have a few UVs outside 0-1 (up to 1.0018, the Low howitzer down to
        # -0.07); our exporter refuses those, as they crashed the game with our own models.
        for obj in meshes:
            for loop in obj.data.uv_layers.active.data:
                loop.uv = (min(max(loop.uv[0], 0.0), 1.0), min(max(loop.uv[1], 0.0), 1.0))
        folder = os.path.dirname(os.path.join(src, *source.split("/")))
        for mat in materials:
            renamed = {}
            for key in ("diffuse", "specular", "glossiness", "normal", "alpha"):
                old = mat.get("eug_" + key)
                if not old:
                    continue
                own = (texture_stems or {}).get(suffix, os.path.basename(source))
                tail = os.path.splitext(old)[0][len(own):]  # "", "_NM", "_SC", "_tracks"...
                new_name = stem + suffix + tail + ".png"
                renamed[key] = new_name
                target = os.path.join(out, new_name)
                if key == "diffuse" and "_tracks" not in old:
                    image = next(i for i in bpy.data.images if os.path.basename(i.filepath) == old)
                    users = [o for o in meshes if mat.name in o.data.materials]
                    if painter:
                        new = painter(image, users, target)
                    else:
                        new = repaint(image, users, target, paint_of, brightness, metal)
                    for node in mat.node_tree.nodes:
                        if node.type == "TEX_IMAGE" and node.image == image:
                            node.image = bpy.data.images.load(target)
                    bpy.data.images.remove(new)
                else:
                    if key == "alpha":
                        copy_opacity(os.path.join(folder, old), target)
                    else:
                        shutil.copyfile(os.path.join(folder, old), target)
                    for image in bpy.data.images:
                        if os.path.basename(image.filepath) == old:
                            image.filepath = target
            for key, name in renamed.items():
                mat["eug_" + key] = name
        if arrange:
            order = arrange(created, order)
            meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
        tag_tracks()
        # The game's animations address the nodes in this order.
        bpy.context.scene["eug_node_order"] = ",".join(order)
        bpy.context.preferences.filepaths.save_version = 0
        if not suffix:
            render_card(os.path.join(out, "renders", "render_przod_3_4.png"))
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, stem + suffix + ".blend"))
        tris = sum(len(o.data.polygons) for o in meshes)
        print("BUILT", stem + suffix, "nodes", len(order), "triangles", tris)
    if not boxes:
        return
    bpy.ops.wm.read_factory_settings(use_empty=True)
    created, order, _, _ = IMP.import_file(os.path.join(src, *boxes.split("/")) + ".Ase2NdfBin")
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, "Boites_" + stem + ".blend"))
    print("BUILT Boites_" + stem, sorted(created))
