"""Build the ckm wz. 30 (Polish heavy machine gun) from the game's Browning M1917.

  blender --background --factory-startup --python build_ckm30.py -- <output folder>

The wz. 30 was the Polish development of the water-cooled Browning M1917: 7.92 mm Mauser, a
barrel of 720 mm instead of 610 mm, a conical flash hider. The source is Eugen's own Browning
M1917 (USA/Canon.zip of the Steel Division Modding Assets), so nodes, pivots and animations are
the game's and the unit can use them unchanged. Changes made here:

- the water jacket and barrel are 11 cm longer (the plain middle of the jacket is stretched),
- a conical flash hider on the muzzle, the muzzle flash helper moved to its mouth,
- jacket and tripod painted khaki; receiver, brass and wood stay.

The tripod stays the American M1917A1 one: the crew's poses and the animations belong to it.
Output in build/ (game data).
"""

import math
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import game_gun as G  # noqa: E402

EXTRA = 0.11                 # 720 mm barrel against 610 mm
STRETCH = (0.12, 0.45)       # the plain part of the jacket (world Y), stretched by EXTRA
HIDER = (0.065, 0.011, 0.023)  # flash hider: length, radius at the muzzle, radius at the mouth
KHAKI = np.array((0.30, 0.29, 0.17), np.float32)
PAINTED = ("Canon_01", "Chassis", "Tourelle_01", "Pied_Central", "Pied_Gauche", "Pied_Gauche001")


def lengthen(canon, flash):
    world, inverse = canon.matrix_world, canon.matrix_world.inverted()
    y0, y1 = STRETCH
    for v in canon.data.vertices:
        p = world @ v.co
        if p.y > y1:
            p.y += EXTRA
        elif p.y > y0:
            p.y += EXTRA * (p.y - y0) / (y1 - y0)
        v.co = inverse @ p
    canon.data.update()
    axis = flash.matrix_world.translation.copy()
    tip = max((world @ v.co).y for v in canon.data.vertices)
    # The hider takes the colour of the muzzle: the UV of the foremost vertex.
    uv_layer = canon.data.uv_layers.active.data
    front = max(canon.data.loops, key=lambda l: (world @ canon.data.vertices[l.vertex_index].co).y)
    uv = tuple(uv_layer[front.index].uv)
    material = next(p.material_index for p in canon.data.polygons if front.index in p.loop_indices)
    sides = 8 if len(canon.data.polygons) > 150 else 5
    length, r0, r1 = HIDER
    bm = bmesh.new()
    bm.from_mesh(canon.data)
    layer = bm.loops.layers.uv.active
    def ring(y, r):
        return [bm.verts.new(inverse @ Vector((axis.x + r * math.cos(math.tau * i / sides), y,
                                               axis.z + r * math.sin(math.tau * i / sides)))) for i in range(sides)]

    outer = [ring(tip - 0.008, r0), ring(tip + length, r1)]
    inner = [ring(tip - 0.008, r0 - 0.003), ring(tip + length, r1 - 0.003)]  # its own vertices: seen from the front
    for i in range(sides):
        j = (i + 1) % sides
        a, b, c, d = outer[0][i], outer[0][j], outer[1][j], outer[1][i]
        e, f, g, k = inner[0][i], inner[0][j], inner[1][j], inner[1][i]
        for corners in ((a, b, c), (a, c, d), (g, f, e), (k, g, e), (d, c, g), (d, g, k)):
            face = bm.faces.new(corners)
            face.material_index = material
            face.smooth = True
            for loop in face.loops:
                loop[layer].uv = uv
    bm.to_mesh(canon.data)
    bm.free()
    canon.data.update()
    # Muzzle flash at the mouth of the hider.
    target = Vector((axis.x, tip + length, axis.z))
    flash.matrix_world.translation = target
    bpy.context.view_layer.update()
    print("LENGTHENED tip %.3f -> flash %.3f sides %d" % (tip, target.y, sides))


def arrange(objects, order):
    bpy.context.view_layer.update()
    lengthen(objects["Canon_01"], objects["Fx_tourelle1_tir_01"])
    return order


def khaki(image, objects, target):
    """Paint the dark steel of jacket and tripod khaki; keep shading, wood, brass and the receiver."""
    w, h = image.size
    px = np.array(image.pixels[:], np.float32).reshape(h, w, 4)
    rgb = px[..., :3]
    P = G.texel_positions([o for o in objects if o.name in PAINTED], w, h)
    covered = np.isfinite(P[..., 0])
    mx, mn = rgb.max(-1), rgb.min(-1)
    sat = (mx - mn) / np.maximum(mx, 1e-4)
    weight = (1 - G.smooth(0.18, 0.32, sat)) * covered
    lum = rgb @ np.array([0.299, 0.587, 0.114], np.float32)
    base = float(np.median(lum[weight > 0.5])) if (weight > 0.5).any() else 0.1
    detail = np.clip(lum / max(base, 1e-3), 0.3, 2.2)[..., None]
    fresh = np.clip(KHAKI * detail, 0, 1)
    px[..., :3] = rgb * (1 - weight[..., None]) + fresh * weight[..., None]
    new = bpy.data.images.new(os.path.basename(target), w, h, alpha=True)
    new.colorspace_settings.name = image.colorspace_settings.name
    new.pixels.foreach_set(px.ravel())
    new.filepath_raw = target
    new.file_format = "PNG"
    new.save()
    print("KHAKI %s base lum %.3f painted %.0f%%" % (os.path.basename(target), base, 100.0 * (weight > 0.5).sum() / max(covered.sum(), 1)))
    return new


G.build("CKM30", os.path.join("USA", "Canon.zip"),
        [("Canon/Browning_M1917/Browning_M1917", ""), ("Canon/Browning_M1917_MID/Browning_M1917_MID", "_MID"),
         ("Canon/LODS/Browning_M1917_LOW", "_LOW")],
        "Canon/Browning_M1917/Boites_Browning_M1917", os.path.abspath(sys.argv[sys.argv.index("--") + 1]),
        None, painter=khaki, arrange=arrange)
print("CKM30_DONE")
