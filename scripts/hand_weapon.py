"""Shared pieces of our own hand weapons (build_ur.py): mesh helper, textures, scene and file.

The layout is that of the game's hand weapons: one mesh Arme_1 with its origin at the firing
hand, the barrel along +Y above it, the muzzle flash helper Fx_Tir_01 as its child, one small
texture with wood and steel and no normal map. (build_mors.py, the first such weapon, has its
own copy of the same code.)
"""

import math
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Vector

WOOD, STEEL, MAGAZINE = 0, 1, 2
# Texture tiles (u0, v0, u1, v1): wood on the upper half, steel and magazine below.
TILES = {WOOD: (0.0, 0.5, 1.0, 1.0), STEEL: (0.0, 0.0, 0.5, 0.5), MAGAZINE: (0.5, 0.0, 1.0, 0.5)}


class Gun:
    """Mesh under construction. `butt` and `muzzle` are the ends along Y, for the UVs."""

    def __init__(self, butt, muzzle, axis):
        self.bm = bmesh.new()
        self.uv = self.bm.loops.layers.uv.new("UVMap")
        self.butt, self.muzzle, self.axis = butt, muzzle, axis

    def face(self, points, paint, smooth=False):
        face = self.bm.faces.new([self.bm.verts.new(p) for p in points])
        face.smooth = smooth
        face.normal_update()
        normal = face.normal
        u0, v0, u1, v1 = TILES[paint]
        # Planar projection: along the gun in U; across it in V, by the side the face looks at.
        side = abs(normal.x) >= abs(normal.z)
        for loop in face.loops:
            x, y, z = loop.vert.co
            across = (z if side else x) + (0.0 if side else 0.2)
            u = (y - self.butt + 0.02) / (self.muzzle - self.butt + 0.04)
            v = (across + 0.2) / 0.5
            loop[self.uv].uv = (u0 + (u1 - u0) * (0.02 + 0.96 * min(max(u, 0), 1)), v0 + (v1 - v0) * (0.02 + 0.96 * min(max(v, 0), 1)))

    def prism(self, outline, x0, x1, paint):
        """Outline in (y, z), counter-clockwise seen from +X; extruded from x0 to x1."""
        n = len(outline)
        self.face([(x1, y, z) for y, z in outline], paint)
        self.face([(x0, y, z) for y, z in reversed(outline)], paint)
        for i in range(n):
            (ya, za), (yb, zb) = outline[i], outline[(i + 1) % n]
            self.face([(x1, ya, za), (x0, ya, za), (x0, yb, zb), (x1, yb, zb)], paint)

    def box(self, center, size, paint):
        (cx, cy, cz), (sx, sy, sz) = center, size
        self.prism([(cy - sy / 2, cz - sz / 2), (cy + sy / 2, cz - sz / 2), (cy + sy / 2, cz + sz / 2), (cy - sy / 2, cz + sz / 2)],
                   cx - sx / 2, cx + sx / 2, paint)

    def tube(self, profile, sides, paint, z=None, x=0.0):
        """Turned shape along Y: profile of (y, radius); closed with caps."""
        z = self.axis if z is None else z
        rings = [[(x + r * math.cos(math.tau * i / sides), y, z + r * math.sin(math.tau * i / sides)) for i in range(sides)]
                 for y, r in profile]
        for a, b in zip(rings, rings[1:]):
            for i in range(sides):
                j = (i + 1) % sides
                self.face([a[i], b[i], b[j], a[j]], paint, smooth=True)
        self.face(list(rings[0]), paint)
        self.face(list(reversed(rings[-1])), paint)

    def rod(self, start, end, radius, sides, paint):
        """Straight bar between two points."""
        a, b = Vector(start), Vector(end)
        along = (b - a).normalized()
        u = along.cross(Vector((0, 1, 0)) if abs(along.y) < 0.9 else Vector((1, 0, 0))).normalized()
        v = along.cross(u)
        ring = lambda c: [tuple(c + radius * (math.cos(math.tau * i / sides) * u + math.sin(math.tau * i / sides) * v))  # noqa: E731
                          for i in range(sides)]
        ra, rb = ring(a), ring(b)
        for i in range(sides):
            j = (i + 1) % sides
            self.face([ra[i], ra[j], rb[j], rb[i]], paint)
        self.face(list(reversed(ra)), paint)
        self.face(rb, paint)

    def mesh(self, name="Arme_1"):
        mesh = bpy.data.meshes.new(name)
        bmesh.ops.triangulate(self.bm, faces=self.bm.faces[:])
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces[:])
        self.bm.to_mesh(mesh)
        self.bm.free()
        return mesh


def noise(shape, seed, stretch):
    """Smooth noise in 0-1, stretched along U by `stretch` (wood grain)."""
    rng = np.random.default_rng(seed)
    h, w = shape
    small = rng.random((max(h // 2, 2), max(w // stretch, 2))).astype(np.float32)
    ys = np.linspace(0, small.shape[0] - 1, h)
    xs = np.linspace(0, small.shape[1] - 1, w)
    y0, x0 = np.floor(ys).astype(int), np.floor(xs).astype(int)
    y1, x1 = np.minimum(y0 + 1, small.shape[0] - 1), np.minimum(x0 + 1, small.shape[1] - 1)
    fy, fx = (ys - y0)[:, None], (xs - x0)[None, :]
    return (small[y0][:, x0] * (1 - fy) * (1 - fx) + small[y0][:, x1] * (1 - fy) * fx
            + small[y1][:, x0] * fy * (1 - fx) + small[y1][:, x1] * fy * fx)


def save(folder, name, rgb):
    h, w, _ = rgb.shape
    px = np.ones((h, w, 4), np.float32)
    px[..., :3] = np.clip(rgb, 0, 1)
    image = bpy.data.images.new(name, w, h, alpha=False)
    image.pixels.foreach_set(px.ravel())
    path = os.path.join(folder, name)
    image.filepath_raw = path
    image.file_format = "PNG"
    image.save()
    bpy.data.images.remove(image)
    return bpy.data.images.load(path)


def textures(out, stem, wood=(0.34, 0.19, 0.09), steel=(0.105, 0.108, 0.115), magazine=(0.135, 0.135, 0.14), res=256):
    folder = os.path.join(out, "textures")
    os.makedirs(folder, exist_ok=True)
    half = res // 2
    color = np.zeros((res, res, 3), np.float32)
    spec = np.zeros((res, res, 3), np.float32)
    gloss = np.zeros((res, res, 3), np.float32)
    # Row 0 of the array is the bottom of the picture (V = 0).
    grain = noise((half, res), 1, 24)
    fine = noise((half, res), 2, 3)
    color[half:, :] = np.array(wood, np.float32) * (0.72 + 0.45 * grain + 0.12 * fine)[..., None]
    spec[half:, :] = 0.05
    gloss[half:, :] = (0.22 + 0.10 * grain)[..., None]
    for tile, base, seed in ((STEEL, steel, 3), (MAGAZINE, magazine, 4)):
        u0 = 0 if tile == STEEL else half
        wear = noise((half, half), seed, 6)
        speck = noise((half, half), seed + 10, 1)
        metal = np.array(base, np.float32) * (0.80 + 0.35 * wear + 0.25 * np.maximum(speck - 0.75, 0) * 4)[..., None]
        color[:half, u0:u0 + half] = metal
        spec[:half, u0:u0 + half] = (0.16 + 0.12 * wear)[..., None]
        gloss[:half, u0:u0 + half] = (0.38 + 0.18 * wear)[..., None]
    return save(folder, stem + ".png", color), save(folder, stem + "_SC.png", spec), save(folder, stem + "_GLO.png", gloss)


def finish(out, stem, mesh, flash_at, render_distance=1.0, **paints):
    """Scene with Arme_1 and Fx_Tir_01, material, saved .blend and a render."""
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    arme = bpy.data.objects.new("Arme_1", mesh)
    scene.collection.objects.link(arme)
    flash = bpy.data.objects.new("Fx_Tir_01", None)
    flash.empty_display_size = 0.02
    flash["eug_helper_class"] = "Dummy"
    scene.collection.objects.link(flash)
    flash.parent = arme
    flash.location = flash_at
    diffuse, specular, glossiness = textures(out, stem, **paints)
    material = bpy.data.materials.new("M_" + stem)
    material.use_nodes = True
    nodes = material.node_tree.nodes
    bsdf = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
    picture = nodes.new("ShaderNodeTexImage")
    picture.image = diffuse
    material.node_tree.links.new(picture.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.6
    material["eug_diffuse"] = stem + ".png"
    material["eug_specular"] = stem + "_SC.png"
    material["eug_glossiness"] = stem + "_GLO.png"
    material["eug_no_normal"] = True          # the game's hand weapons have no normal map
    for image in (specular, glossiness):
        image.use_fake_user = True            # the exporter finds the files through the images
    mesh.materials.append(material)
    scene["eug_node_order"] = "Arme_1,Fx_Tir_01"
    bpy.context.view_layer.update()
    mesh.calc_loop_triangles()
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, stem + ".blend"))
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import game_gun
    game_gun.render_card(os.path.join(out, "renders", "render_przod_3_4.png"), render_distance)
    return len(mesh.loop_triangles)
