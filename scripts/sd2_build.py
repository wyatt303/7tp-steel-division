"""Helpers shared by the models built from Steel Division 2 (build_lazik.py, build_pzl43.py)."""

import math
import os

import bmesh
import bpy
import numpy as np

import sd2_mesh as SD2


def save_png(folder, name, rgb):
    """rgb: rows from the bottom, 0-1."""
    h, w = rgb.shape[:2]
    image = bpy.data.images.new(name, w, h, alpha=False)
    image.colorspace_settings.name = "Non-Color"
    px = np.concatenate([np.clip(rgb, 0, 1), np.ones((h, w, 1), rgb.dtype)], 2).astype(np.float32)
    image.pixels.foreach_set(px.ravel())
    image.filepath_raw = os.path.join(folder, name)
    image.file_format = "PNG"
    image.save()
    bpy.data.images.remove(image)


def blur(a, radius):
    """Three box blurs along both axes (edges repeat)."""
    for _ in range(3):
        for axis in (0, 1):
            pad = [(0, 0)] * a.ndim
            pad[axis] = (radius + 1, radius)
            c = np.cumsum(np.pad(a, pad, mode="edge"), axis=axis, dtype=np.float64)
            n = a.shape[axis]
            hi = np.take(c, range(2 * radius + 1, 2 * radius + 1 + n), axis=axis)
            lo = np.take(c, range(0, n), axis=axis)
            a = (hi - lo) / (2 * radius + 1)
    return a


def components(obj):
    """Connected pieces of a mesh: lists of polygon indices."""
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bm.faces.ensure_lookup_table()
    seen, pieces = set(), []
    for face in bm.faces:
        if face.index in seen:
            continue
        piece, queue = [], [face]
        seen.add(face.index)
        while queue:
            f = queue.pop()
            piece.append(f.index)
            for e in f.edges:
                for g in e.link_faces:
                    if g.index not in seen:
                        seen.add(g.index)
                        queue.append(g)
        pieces.append(piece)
    bm.free()
    return pieces


def sample(rgb, obj, polys):
    """Colours under the corners and centres of polygons."""
    h, w = rgb.shape[:2]
    uv = obj.data.uv_layers.active.data
    points = []
    for p in polys:
        corners = [np.array(uv[l].uv) for l in obj.data.polygons[p].loop_indices]
        centre = sum(corners) / len(corners)
        points += [centre] + [centre * 0.5 + c * 0.5 for c in corners]
    points = np.array(points)
    x = np.clip((points[:, 0] * w).astype(int), 0, w - 1)
    y = np.clip((points[:, 1] * h).astype(int), 0, h - 1)
    return rgb[y, x]


def part_of(obj, polys, name):
    """A temporary object with some polygons of obj (for the texel positions)."""
    me = obj.data.copy()
    keep = set(polys)
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.index not in keep], context="FACES")
    bm.to_mesh(me)
    bm.free()
    out = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(out)
    out.matrix_world = obj.matrix_world.copy()
    return out


def main_material(stem, folder, suffix, label=""):
    mat = bpy.data.materials.new("M_" + stem + label)
    mat.use_nodes = True
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    for key, tail in (("diffuse", ""), ("specular", "_SC"), ("glossiness", "_GLO"), ("normal", "_NM")):
        name = stem + label + suffix + tail + ".png"
        mat["eug_" + key] = name
        image = bpy.data.images.load(os.path.join(folder, name))
        image.filepath = "//textures/" + name
        image.use_fake_user = True
        if key == "diffuse":
            node = mat.node_tree.nodes.new("ShaderNodeTexImage")
            node.image = image
            mat.node_tree.links.new(node.outputs["Color"], bsdf.inputs["Base Color"])
        else:
            image.colorspace_settings.name = "Non-Color"
    return mat


def mesh_object(name, part, faces, pivot):
    used = np.unique(faces)
    index = {int(v): k for k, v in enumerate(used)}
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(part["xyz"][v] - pivot) for v in used], [], [tuple(index[int(v)] for v in f) for f in faces])
    me.update()
    layer = me.uv_layers.new(name="UVMap")
    for loop in me.loops:
        u, v = part["uv"][used[loop.vertex_index]]
        layer.data[loop.index].uv = (min(max(u, 0.0), 1.0), min(max(1.0 - v, 0.0), 1.0))
    # The compiled mesh is split at every texture seam; welding keeps the corner UVs.
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0004)
    bm.to_mesh(me)
    bm.free()
    me.shade_smooth()
    me.set_sharp_from_angle(angle=math.radians(45))
    obj = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(obj)
    obj.location = pivot
    return obj


def pictures(archives, base, number="01"):
    """A material's textures, rows from the bottom, 0-1: diffuse, specular, glossiness, normal.
    number: "01" for the main material, "02" for the next (the tracks of a tank)."""
    path = r"pc\texturegroup\%s\%s.tgv"
    ds, glo, nm = (SD2.read_texture(archives, path % (base, f))[::-1].astype(np.float32) / 255 for f in
                   ("tsccombds_combineddstexture" + number, "tscglossiness_glossinesstexture" + number, "tscnm_normaltexture" + number))
    xy = nm * 2 - 1
    z = np.sqrt(np.clip(1 - (xy ** 2).sum(-1), 0, 1))
    normal = np.concatenate([nm, z[..., None] * 0.5 + 0.5], 2)
    return ds[..., :3], np.repeat(ds[..., 3:], 3, 2), np.repeat(glo, 3, 2), normal


def decimate(objects, target):
    """Reduce the triangles of objects to about target together."""
    total = sum(len(o.data.polygons) for o in objects)
    for obj in objects:
        bpy.context.view_layer.objects.active = obj
        mod = obj.modifiers.new("low", "DECIMATE")
        mod.ratio = min(1.0, target / total)
        bpy.ops.object.modifier_apply(modifier=mod.name)
