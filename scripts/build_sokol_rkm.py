"""Put the rkm wz. 28 of Steel Division 2's Fiat 508 on our Sokół 1000.

  blender --background --factory-startup --python build_sokol_rkm.py -- <project folder> <output folder>

Our own Sokół (models/SOKOL1000, build_sokol.py) carries a machine gun made from boxes. Eugen's
rkm wz. 28 from the Fiat 508 Łazik of Steel Division 2 is the real thing, so the installer swaps
it in: the nodes Axe_Canon_01 and Canon_01 of build/generated/LAZIK (build_lazik.py, run before
this script) replace ours, on the Sokół's own pintle (Tourelle_01) and with its pivots.

The gun's texture is a few scattered islands of the car's 2048 px atlas. They are baked into a
small texture of their own (SOKOL1000_rkm), with new UVs; no normal map, as the islands turn.

Output in build/ (game data, not for the repo): SOKOL1000, _MID and _LOW.
"""

import os
import sys

import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import game_gun as G  # noqa: E402

ROOT, OUT = [os.path.abspath(p) for p in sys.argv[sys.argv.index("--") + 1:][:2]]
STEM = "SOKOL1000"
SOURCE = os.path.join(ROOT, "build", "generated", "LAZIK")
GUN = ("Axe_Canon_01", "Canon_01")
SIZES = {"": 512, "_MID": 256, "_LOW": 128}
# Point of the Fiat's gun that goes onto the pintle: under the receiver, ahead of the magazine.
GRIP = Vector((0.015, -0.50, 1.172))
MAPS = (("", "eug_diffuse"), ("_SC", "eug_specular"), ("_GLO", "eug_glossiness"))


def pixels(image):
    w, h = image.size
    return np.array(image.pixels[:], np.float32).reshape(h, w, 4)[..., :3]


def bake(objects, sources, size):
    """Copy the texels of the triangles from the old UV layer to the active (new) one."""
    out = [np.zeros((size, size, 3), np.float32) for _ in sources]
    filled = np.zeros((size, size), bool)
    for obj in objects:
        mesh = obj.data
        mesh.calc_loop_triangles()
        old, new = mesh.uv_layers[0].data, mesh.uv_layers.active.data
        for tri in mesh.loop_triangles:
            a, b, c = (np.array(new[l].uv) * size for l in tri.loops)
            sa, sb, sc = (np.array(old[l].uv) for l in tri.loops)
            x0, x1 = int(max(np.floor(min(a[0], b[0], c[0])) - 1, 0)), int(min(np.ceil(max(a[0], b[0], c[0])) + 1, size))
            y0, y1 = int(max(np.floor(min(a[1], b[1], c[1])) - 1, 0)), int(min(np.ceil(max(a[1], b[1], c[1])) + 1, size))
            if x1 <= x0 or y1 <= y0:
                continue
            xs, ys = np.meshgrid(np.arange(x0, x1) + 0.5, np.arange(y0, y1) + 0.5)
            det = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
            if abs(det) < 1e-9:
                continue
            wa = ((b[1] - c[1]) * (xs - c[0]) + (c[0] - b[0]) * (ys - c[1])) / det
            wb = ((c[1] - a[1]) * (xs - c[0]) + (a[0] - c[0]) * (ys - c[1])) / det
            wc = 1 - wa - wb
            edge = 0.75 / max(abs(det) ** 0.5, 1e-6)  # about a texel past the edges, against seams
            inside = (wa >= -edge) & (wb >= -edge) & (wc >= -edge)
            if not inside.any():
                continue
            u = wa * sa[0] + wb * sb[0] + wc * sc[0]
            v = wa * sa[1] + wb * sb[1] + wc * sc[1]
            for source, target in zip(sources, out):
                h, w = source.shape[:2]
                px = np.clip((u * w).astype(int), 0, w - 1)
                py = np.clip((v * h).astype(int), 0, h - 1)
                target[y0:y1, x0:x1][inside] = source[py, px][inside]
            filled[y0:y1, x0:x1] |= inside
    # Spread the islands outwards, so that smaller mip levels do not pick up the background.
    for _ in range(6):
        grown = filled.copy()
        total = [np.zeros_like(t) for t in out]
        count = np.zeros((size, size), np.float32)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            shifted = np.roll(filled, (dy, dx), (0, 1))
            count += shifted
            for t, s in zip(total, out):
                t += np.roll(s, (dy, dx), (0, 1)) * shifted[..., None]
            grown |= shifted
        new = grown & ~filled
        for t, s in zip(total, out):
            s[new] = t[new] / np.maximum(count[new], 1)[:, None]
        filled = grown
    return out, filled


def save(name, rgb, like):
    h, w, _ = rgb.shape
    px = np.ones((h, w, 4), np.float32)
    px[..., :3] = rgb
    image = bpy.data.images.new(name, w, h, alpha=False)
    image.colorspace_settings.name = like.colorspace_settings.name
    image.pixels.foreach_set(px.ravel())
    path = os.path.join(OUT, "textures", name)
    image.filepath_raw = path
    image.file_format = "PNG"
    image.save()
    bpy.data.images.remove(image)
    return bpy.data.images.load(path)


def build(suffix):
    bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT, "models", STEM, STEM + suffix + ".blend"))
    scene = bpy.context.scene
    old = {name: scene.objects[name] for name in GUN}
    mount = old["Axe_Canon_01"].matrix_world.translation.copy()
    turret = old["Axe_Canon_01"].parent
    kept = [(child, child.matrix_world.copy()) for child in old["Canon_01"].children if child.type == "EMPTY"]
    for child, _ in kept:
        child.parent = None
    for obj in old.values():
        mesh = obj.data
        bpy.data.objects.remove(obj)
        bpy.data.meshes.remove(mesh)

    # The gun comes with its parents (car body and bracket), so that it stands where it does in
    # the Fiat; they go again once the gun's place in the world is noted.
    chain = GUN + ("Tourelle_01", "Chassis")
    with bpy.data.libraries.load(os.path.join(SOURCE, "LAZIK" + suffix + ".blend"), link=False) as (source, target):
        wanted = [name for name in source.objects if name in chain]
        target.objects = list(wanted)
    loaded = dict(zip(wanted, target.objects))
    for obj in loaded.values():
        scene.collection.objects.link(obj)
    bpy.context.view_layer.update()
    gun = {name: loaded[name] for name in GUN}
    for obj in gun.values():
        world = obj.matrix_world.copy()
        obj.parent = None
        obj.matrix_world = world
    for name in ("Tourelle_01", "Chassis"):
        mesh = loaded[name].data
        bpy.data.objects.remove(loaded[name])
        bpy.data.meshes.remove(mesh)
    bpy.context.view_layer.update()
    # The Fiat's file keeps the nodes where its own skeleton has them; move the gun as one piece.
    shift = mount - GRIP
    for name in GUN:
        gun[name].name = name
        world = gun[name].matrix_world.copy()
        world.translation = world.translation + shift
        gun[name].matrix_world = world
    bpy.context.view_layer.update()
    for name, parent in (("Axe_Canon_01", turret), ("Canon_01", gun["Axe_Canon_01"])):
        world = gun[name].matrix_world.copy()
        gun[name].parent = parent
        gun[name].matrix_world = world
        bpy.context.view_layer.update()
        G.set_pivot(gun[name], mount)
    muzzle = max((gun["Canon_01"].matrix_world @ v.co).y for v in gun["Canon_01"].data.vertices)
    axis = shift + Vector((0.015, 0.0, 1.217))
    for child, world in kept:
        if child.name.startswith("Fx_tourelle"):
            world.translation = Vector((axis.x, muzzle + 0.005, axis.z))
        child.parent = gun["Canon_01"]
        child.matrix_world = world
    bpy.context.view_layer.update()

    # New UVs for the two meshes together, then the textures baked into them.
    car = gun["Canon_01"].data.materials[0]
    names = {key: car[key] for _, key in MAPS}
    # Only the diffuse picture comes along with the material; the others are read from the folder.
    images = {key: bpy.data.images.load(os.path.join(SOURCE, "textures", names[key]), check_existing=True) for _, key in MAPS}
    sources = [pixels(images[key]) for _, key in MAPS]
    bpy.ops.object.select_all(action="DESELECT")
    for obj in gun.values():
        layer = obj.data.uv_layers.new(name="rkm")
        obj.data.uv_layers.active = layer
        obj.select_set(True)
    bpy.context.view_layer.objects.active = gun["Canon_01"]
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=0.012)
    bpy.ops.object.mode_set(mode="OBJECT")
    size = SIZES[suffix]
    baked, filled = bake(list(gun.values()), sources, size)
    for obj in gun.values():
        obj.data.uv_layers.remove(obj.data.uv_layers[0])
        for loop in obj.data.uv_layers.active.data:
            loop.uv = (min(max(loop.uv[0], 0.0), 1.0), min(max(loop.uv[1], 0.0), 1.0))
    os.makedirs(os.path.join(OUT, "textures"), exist_ok=True)
    material = bpy.data.materials.new("M_SOKOL_RKM")
    material.use_nodes = True
    for (tail, key), rgb in zip(MAPS, baked):
        file_name = "%s%s_rkm%s.png" % (STEM, suffix, tail)
        image = save(file_name, rgb, images[key])
        image.use_fake_user = True
        material[key] = file_name
        if not tail:
            nodes = material.node_tree.nodes
            picture = nodes.new("ShaderNodeTexImage")
            picture.image = image
            bsdf = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
            material.node_tree.links.new(picture.outputs["Color"], bsdf.inputs["Base Color"])
    material["eug_no_normal"] = True
    for obj in gun.values():
        obj.data.materials.clear()
        obj.data.materials.append(material)
    bpy.data.materials.remove(car)
    for image in images.values():
        bpy.data.images.remove(image)
    bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)

    tris = 0
    for obj in scene.objects:
        if obj.type == "MESH":
            obj.data.calc_loop_triangles()
            tris += len(obj.data.loop_triangles)
    gun_tris = sum(len(o.data.loop_triangles) for o in gun.values())
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, STEM + suffix + ".blend"))
    print("BUILT %s%s triangles %d gun %d texture %d px covered %.0f%% muzzle y %.3f" % (
        STEM, suffix, tris, gun_tris, size, 100.0 * filled.mean(), muzzle))
    if not suffix:
        G.render_card(os.path.join(OUT, "renders", "render_przod_3_4.png"), 1.2)


def main():
    for suffix in SIZES:
        build(suffix)
    print("SOKOL_RKM_DONE")


main()
