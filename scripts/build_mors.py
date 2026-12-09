"""Build the pistolet maszynowy wz. 39 Mors as a hand weapon of the infantry.

  blender --background --factory-startup --python build_mors.py -- <output folder>

Our own model, made here from numbers (no game data). The layout is that of the game's hand
weapons (Sten, MP40, Thompson): one mesh Arme_1 with its origin at the firing hand, the barrel
along +Y about 7 cm above it, and the muzzle flash helper Fx_Tir_01 as its child. One 256 px
texture with wood and steel, no normal map, as the game's weapons have.

Mors: 970 mm long, barrel 300 mm, 9 mm Parabellum, a 24-round magazine that goes in from below
into a wooden front grip, wooden stock with pistol grip, tubular receiver, barrel jacket.
"""

import math
import os
import sys

import bmesh
import bpy
import numpy as np

OUT = os.path.abspath(sys.argv[sys.argv.index("--") + 1])
STEM = "MORS"
AXIS = 0.070                       # barrel axis above the origin
BUTT, MUZZLE = -0.47, 0.50         # 970 mm
WOOD, STEEL, MAGAZINE = 0, 1, 2
# Texture tiles (u0, v0, u1, v1): wood on the upper half, steel and magazine below.
TILES = {WOOD: (0.0, 0.5, 1.0, 1.0), STEEL: (0.0, 0.0, 0.5, 0.5), MAGAZINE: (0.5, 0.0, 1.0, 0.5)}
RES = 256


class Gun:
    def __init__(self):
        self.bm = bmesh.new()
        self.uv = self.bm.loops.layers.uv.new("UVMap")

    def face(self, points, paint, smooth=False):
        verts = [self.bm.verts.new(p) for p in points]
        face = self.bm.faces.new(verts)
        face.smooth = smooth
        normal = face.normal.copy()
        face.normal_update()
        normal = face.normal
        u0, v0, u1, v1 = TILES[paint]
        # Planar projection: along the gun in U; across it in V, by the side the face looks at.
        side = abs(normal.x) >= abs(normal.z)
        for loop in face.loops:
            x, y, z = loop.vert.co
            across = (z if side else x) + (0.0 if side else 0.2)
            u = (y - BUTT + 0.02) / (MUZZLE - BUTT + 0.04)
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

    def tube(self, profile, sides, paint, z=AXIS, x=0.0):
        """Turned shape along Y: profile of (y, radius); closed with caps."""
        rings = [[(x + r * math.cos(math.tau * i / sides), y, z + r * math.sin(math.tau * i / sides)) for i in range(sides)]
                 for y, r in profile]
        for a, b in zip(rings, rings[1:]):
            for i in range(sides):
                j = (i + 1) % sides
                self.face([a[i], b[i], b[j], a[j]], paint, smooth=True)
        self.face(list(rings[0]), paint)
        self.face(list(reversed(rings[-1])), paint)


def build():
    g = Gun()
    # Stock: butt, comb and wrist in one piece, then the body under the receiver.
    g.prism([(-0.47, -0.045), (-0.44, -0.055), (-0.17, 0.020), (0.16, 0.022), (0.16, 0.052), (-0.17, 0.060), (-0.20, 0.082),
             (-0.47, 0.070)], -0.019, 0.019, WOOD)
    # Pistol grip.
    g.prism([(-0.145, -0.085), (-0.105, -0.095), (-0.060, 0.022), (-0.105, 0.022)], -0.016, 0.016, WOOD)
    # Front grip: the wooden housing the magazine goes into.
    g.prism([(0.160, -0.060), (0.215, -0.060), (0.225, 0.052), (0.150, 0.052)], -0.021, 0.021, WOOD)
    # Magazine, 24 rounds.
    g.box((0.0, 0.188, -0.110), (0.022, 0.034, 0.110), MAGAZINE)
    # Receiver tube with its end cap, barrel jacket, barrel and muzzle compensator.
    g.tube([(-0.215, 0.016), (-0.205, 0.021), (0.225, 0.021), (0.232, 0.018)], 8, STEEL)
    g.tube([(0.232, 0.0165), (0.430, 0.0165), (0.436, 0.010)], 8, STEEL)
    g.tube([(0.436, 0.0085), (0.468, 0.0085), (0.470, 0.0125), (0.500, 0.0125)], 6, STEEL)
    # Trigger guard and trigger.
    g.prism([(-0.062, 0.022), (-0.050, -0.022), (0.010, -0.022), (0.022, 0.022), (0.014, 0.022), (0.004, -0.014), (-0.044, -0.014),
             (-0.054, 0.022)], -0.006, 0.006, STEEL)
    g.prism([(-0.030, 0.022), (-0.036, -0.008), (-0.028, -0.008), (-0.018, 0.022)], -0.003, 0.003, STEEL)
    # Sights, cocking handle on the right, sling swivels.
    g.box((0.0, 0.030, AXIS + 0.027), (0.014, 0.040, 0.014), STEEL)
    g.prism([(0.405, AXIS + 0.016), (0.425, AXIS + 0.016), (0.418, AXIS + 0.036), (0.412, AXIS + 0.036)], -0.003, 0.003, STEEL)
    g.tube([(0.060, 0.005), (0.072, 0.005)], 5, STEEL, z=AXIS, x=0.028)
    g.box((0.021, 0.066, AXIS), (0.012, 0.010, 0.008), STEEL)
    g.box((0.0, -0.400, -0.048), (0.008, 0.022, 0.012), STEEL)
    g.box((0.0, 0.330, AXIS - 0.022), (0.008, 0.018, 0.012), STEEL)
    mesh = bpy.data.meshes.new("Arme_1")
    bmesh.ops.triangulate(g.bm, faces=g.bm.faces[:])
    g.bm.to_mesh(mesh)
    g.bm.free()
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


def save(name, rgb):
    h, w, _ = rgb.shape
    px = np.ones((h, w, 4), np.float32)
    px[..., :3] = np.clip(rgb, 0, 1)
    image = bpy.data.images.new(name, w, h, alpha=False)
    image.pixels.foreach_set(px.ravel())
    image.filepath_raw = os.path.join(OUT, "textures", name)
    image.file_format = "PNG"
    image.save()
    bpy.data.images.remove(image)
    return bpy.data.images.load(os.path.join(OUT, "textures", name))


def textures():
    os.makedirs(os.path.join(OUT, "textures"), exist_ok=True)
    half = RES // 2
    color = np.zeros((RES, RES, 3), np.float32)
    spec = np.zeros((RES, RES, 3), np.float32)
    gloss = np.zeros((RES, RES, 3), np.float32)
    # Row 0 of the array is the bottom of the picture (V = 0).
    grain = noise((half, RES), 1, 24)
    fine = noise((half, RES), 2, 3)
    wood = np.array((0.34, 0.19, 0.09), np.float32) * (0.72 + 0.45 * grain + 0.12 * fine)[..., None]
    color[half:, :] = wood
    spec[half:, :] = 0.05
    gloss[half:, :] = (0.22 + 0.10 * grain)[..., None]
    for tile, base, seed in ((STEEL, (0.105, 0.108, 0.115), 3), (MAGAZINE, (0.135, 0.135, 0.14), 4)):
        u0 = 0 if tile == STEEL else half
        wear = noise((half, half), seed, 6)
        speck = noise((half, half), seed + 10, 1)
        metal = np.array(base, np.float32) * (0.80 + 0.35 * wear + 0.25 * np.maximum(speck - 0.75, 0) * 4)[..., None]
        color[:half, u0:u0 + half] = metal
        spec[:half, u0:u0 + half] = (0.16 + 0.12 * wear)[..., None]
        gloss[:half, u0:u0 + half] = (0.38 + 0.18 * wear)[..., None]
    return save(STEM + ".png", color), save(STEM + "_SC.png", spec), save(STEM + "_GLO.png", gloss)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    mesh = build()
    arme = bpy.data.objects.new("Arme_1", mesh)
    scene.collection.objects.link(arme)
    flash = bpy.data.objects.new("Fx_Tir_01", None)
    flash.empty_display_size = 0.02
    flash["eug_helper_class"] = "Dummy"
    scene.collection.objects.link(flash)
    flash.parent = arme
    flash.location = (0.0, MUZZLE + 0.015, AXIS)
    diffuse, specular, glossiness = textures()
    material = bpy.data.materials.new("M_MORS")
    material.use_nodes = True
    nodes = material.node_tree.nodes
    bsdf = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
    picture = nodes.new("ShaderNodeTexImage")
    picture.image = diffuse
    material.node_tree.links.new(picture.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.6
    material["eug_diffuse"] = STEM + ".png"
    material["eug_specular"] = STEM + "_SC.png"
    material["eug_glossiness"] = STEM + "_GLO.png"
    material["eug_no_normal"] = True          # the game's hand weapons have no normal map
    for image in (specular, glossiness):
        image.use_fake_user = True            # the exporter finds the files through the images
    mesh.materials.append(material)
    scene["eug_node_order"] = "Arme_1,Fx_Tir_01"
    bpy.context.view_layer.update()
    print("MORS tris=%d length=%.3f" % (len(mesh.polygons), MUZZLE - BUTT))
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, STEM + ".blend"))
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import game_gun
    game_gun.render_card(os.path.join(OUT, "renders", "render_przod_3_4.png"))
    print("MORS_DONE")


main()
