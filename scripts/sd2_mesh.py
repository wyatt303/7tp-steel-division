"""Read unit models and textures from an installed Steel Division 2 (compiled game packs).

  archive = Archives(game folder)      index of the EDat packs (Data/PC/**/*.dat)
  model = read_model(archive, path)    meshes of one compiled .ase2ndfbin, with its nodes
  rgba = read_texture(archive, path)   numpy image, rows from the top

Formats:
- .dat: EDat v2, a trie of file names with offsets;
- mesh_all.spk / skeleton_all.spk: "MESHPCPC" packs. A directory entry of a mesh pack holds the
  mesh index (u16 at +36), of a skeleton pack the node index (u16 at +38). A mesh is a list of
  draws; each has an index buffer (u32 length, zlib, running sums of u16 deltas) and a vertex
  buffer. A packed vertex buffer is a "VBUF" block: an optional prediction table (for every
  vertex, which earlier vertex predicts it), then one "SUBP" element per vertex attribute. Streams
  are LZ coded with N-bit literals; positions and texture coordinates are quantised residuals
  added to the predicted vertex and masked;
- .tgv: mip maps in DXT5 (colour + specular), BC4 (glossiness) or DXN (normal X and Y), zlib.

The vertex codec was first worked out publicly by the warno-blender-plugin project
(github.com/kilivan4iK/warno-blender-plugin); this is an independent implementation.

Positions come out in Blender metres (+Y forward, +X right, Z up). The compiled meshes have Y to
the right, unlike the source .Ase2NdfBin files.
"""

import os
import re
import struct
import zlib

import numpy as np

SCALE = 203.0
DEFAULT = r"C:\Program Files (x86)\Steam\steamapps\common\Steel Division 2"


def game_folder():
    return os.environ.get("SD2_DIR", DEFAULT)


# ---------------------------------------------------------------- archives

class Archives:
    """Every file name in the packs of the game; the newest revision of a file wins."""

    def __init__(self, folder):
        self.files = {}
        base = os.path.join(folder, "Data", "PC")
        if not os.path.isdir(base):
            raise FileNotFoundError("Steel Division 2 not found in " + folder)
        packs = []
        for root, _, names in os.walk(base):
            for name in names:
                if name.lower().endswith(".dat") and not name.startswith("_"):
                    numbers = [int(n) for n in re.findall(r"\d+", os.path.relpath(root, base))]
                    packs.append((numbers[-1] if numbers else 0, os.path.join(root, name)))
        for _, path in sorted(packs):
            try:
                self._index(path)
            except (struct.error, ValueError):
                continue  # not an EDat v2 pack

    def _index(self, path):
        with open(path, "rb") as handle:
            head = handle.read(65)
            if head[:4] != b"edat":
                return
            at, size, base = struct.unpack_from("<3I", head, 25)
            handle.seek(at)
            table = handle.read(size)
        stack = [(10, len(table), "")]
        while stack:
            pos, limit, prefix = stack.pop()
            while pos < limit:
                length, span = struct.unpack_from("<2I", table, pos)
                after = pos + span if span else limit
                start = pos + (8 if length else 40)
                name = prefix + table[start:table.index(b"\0", start)].decode("latin1")
                if length:
                    stack.append((pos + length, after, name))
                else:
                    offset, count = struct.unpack_from("<2Q", table, pos + 8)
                    self.files[name.lower().replace("/", "\\")] = (path, base + offset, count)
                pos = after

    def read(self, name):
        path, offset, size = self.files[name.lower()]
        with open(path, "rb") as handle:
            handle.seek(offset)
            return handle.read(size)


# ---------------------------------------------------------------- packed streams

def unpack_lz(data, unit):
    """One packed stream; unit is the size of its elements in bytes (1 or 2)."""
    total = struct.unpack_from("<I", data, 4)[0] * unit
    if data[2] & 0x80:
        return bytes(data[8:8 + total])  # stored
    bits = data[2] & 0x7f
    shift = (data[3] + 2) & 31
    literals, tokens = (v << shift for v in struct.unpack_from("<2H", data, 16))
    data = bytes(data) + b"\0" * 8
    out = bytearray()
    control, at = 0, 20
    left = 0
    hold, have = 0, 0
    mask = (1 << bits) - 1
    while len(out) < total:
        if not left:
            control = struct.unpack_from("<I", data, at)[0]
            at += 4
            left = 32
        if not control & 1:
            while have < bits:
                hold |= data[literals] << have
                literals += 1
                have += 8
            out += (hold & mask).to_bytes(unit, "little")
            hold >>= bits
            have -= bits
        else:
            token = struct.unpack_from("<I", data, tokens)[0]
            if token & 3 != 3:
                count = (token + 1) & 3
                if token & 4:
                    back, step = token >> 3 & 0x1f, 1
                else:
                    back, step = token >> 3 & 0x1fff, 2
            elif token & 4:
                count, back, step = (token >> 3 & 0xff) + 4, token >> 11 & 0x1fff, 3
            else:
                count, back, step = (token >> 3 & 0xf) + 4, token >> 7 & 0x1ff, 2
            tokens += step
            source = len(out) - (back + 1) * unit
            for k in range(count * unit):
                out.append(out[source + k])
        control >>= 1
        left -= 1
    return bytes(out[:total])


def predictors(stream, count):
    table, at = [0, 0], 0
    while len(table) < count:
        first = stream[at]
        at += 1
        if first:
            first = (first & 0x7f) << 8 | stream[at]
            at += 1
        table.append(len(table) - (first or 1))
    return table


def undo_prediction(residual, table, mask, parts, count):
    res = np.frombuffer(residual, "<u2", count * parts).reshape(count, parts).astype(np.int64)
    out = np.zeros_like(res)
    out[0] = res[0] & mask
    for i in range(1, count):
        out[i] = (out[table[i]] + res[i]) & mask
    return out


ELEMENT_16BIT = {0, 1, 2, 3, 6, 8}


def vertices(block, count, layout):
    """Attributes of a vertex buffer: xyz (game units), uv, bone indices and weights."""
    if block[:4] != b"VBUF" or block[16:18] != b"\x01\x14":
        raise ValueError("unknown vertex buffer")
    elements, flag = struct.unpack_from("<H", block, 9)[0], block[11]
    at = 4 + struct.unpack_from("<H", block, 4)[0]
    # The head ends at the first stream: the prediction table, or the first element.
    table = [0] + list(range(count - 1))

    def stream(at, unit):
        size = struct.unpack_from("<I", block, at)[0]
        return unpack_lz(block[at + 4:at + 4 + size], unit), at + 4 + (size + 3 & ~3)

    if flag:
        packed, at = stream(at, 1)
        table = predictors(packed, count)
    names = layout.split("TVertex__")[1].split("__")
    result = {}
    atlas = None
    for k in range(elements):
        if block[at:at + 4] != b"SUBP":
            raise ValueError("vertex element expected")
        span, kind = struct.unpack_from("<HB", block, at + 4)
        if struct.unpack_from("<H", block, at + 13)[0]:
            raise ValueError("mirrored vertex blocks are not supported")
        data, at = stream(at + 4 + span, 2 if kind in ELEMENT_16BIT else 1)
        name = names[k] if k < len(names) else ""
        if name.startswith("Position"):
            mask = struct.unpack_from("<H", data)[0]
            box = np.frombuffer(data, "<f4", 6, 2).astype(np.float64)
            values = undo_prediction(data[28:], table, mask, 3, count)
            result["xyz"] = box[:3] + values * (box[3:] - box[:3]) / mask
        elif name.startswith("TexCoord0"):
            mask = struct.unpack_from("<H", data)[0]
            values = undo_prediction(data[4:], table, mask, 2, count)
            uv = (values * (65536 // (mask + 1)) & 0xffff) / 8192.0
            result["uv"] = np.where(uv > 1.0, uv % 1.0, uv)
        elif name.startswith("BlIdx"):
            result["bones"] = np.frombuffer(data, np.uint8, count * 4).reshape(count, 4)
        elif name.startswith("BlW"):
            result["weights"] = np.frombuffer(data, np.uint8, count * 4).reshape(count, 4)
        elif name.startswith("TexPackedAtlas0"):
            atlas = np.frombuffer(data, np.uint8, 4) / 255.0
    if atlas is not None:
        result["uv"] = atlas[:2] + result["uv"] * atlas[2:]
    return result


# ---------------------------------------------------------------- mesh packs

class Pack:
    def __init__(self, data):
        if data[:8] != b"MESHPCPC" or self._u(data, 0x34) != 256:
            raise ValueError("not a mesh pack")
        self.data = data
        self.entries = {}
        first = self._u(data, 0x34)
        stack = [(first + self._u(data, first), first + self._u(data, 0x38), "")]
        while stack:
            pos, limit, prefix = stack.pop()
            while pos < limit:
                length, span = self._u(data, pos), self._u(data, pos + 4)
                after = pos + span if span else limit
                start = pos + (8 if length else 40)
                name = prefix + data[start:data.index(b"\0", start)].decode("latin1")
                if length:
                    stack.append((pos + length, after, name))
                else:
                    self.entries[name.lower()] = struct.unpack_from("<2H", data, pos + 36)
                pos = after

    @staticmethod
    def _u(data, at):
        return struct.unpack_from("<I", data, at)[0]

    def u(self, at):
        return self._u(self.data, at)

    def w(self, at):
        return struct.unpack_from("<H", self.data, at)[0]

    def mesh(self, name):
        data, index = self.data, self.entries[name][0]
        first, count = struct.unpack_from("<2H", data, self.u(0x70) + 4 * index)
        parts = []
        for draw in range(first, first + count):
            p = self.u(0x7c) + 12 * draw
            i, v = self.u(0x88) + 16 * self.w(p + 4), self.u(0x9c) + 16 * self.w(p + 6)
            number, total = self.u(v + 8), self.u(i + 8)
            at = self.u(0x40) + 4 + 256 * self.w(v + 12)
            layout = data[at:data.index(b"\0", at)].decode("latin1")
            start = self.u(0xa8) + self.u(v)
            part = vertices(data[start:start + self.u(v + 4)], number, layout)
            start = self.u(0x94) + self.u(i)
            raw = zlib.decompressobj().decompress(data[start + 4:start + self.u(i + 4)])
            deltas = np.frombuffer(raw, "<u2", total).astype(np.int64)
            # The stored triangles turn the other way round: reversed, they face out.
            part["faces"] = (np.cumsum(deltas) & 0xffff).reshape(-1, 3)[:, ::-1]
            part["xyz"] = part["xyz"][:, [1, 0, 2]] / SCALE
            parts.append(part)
        return parts

    def nodes(self, name):
        """[(name, parent index, position in Blender metres)] of a skeleton pack entry."""
        data, index = self.data, self.entries[name][1]
        start, size = struct.unpack_from("<2I", data, self.u(0xb0) + 8 * index)
        start += self.u(0xbc)
        blob = data[start:start + size]
        _, count, matrices, parents, _, letters = struct.unpack_from("<6I", blob)
        lengths = struct.unpack_from("<%dH" % count, blob, 36)
        parent = struct.unpack_from("<%di" % count, blob, parents)
        out, at = [], letters
        for k in range(count):
            label = blob[at:at + lengths[k]].decode("latin1")
            at += lengths[k]
            world = struct.unpack_from("<12f", blob, matrices + (2 * count + k) * 48)
            out.append((label, parent[k], (world[7] / SCALE, world[3] / SCALE, world[11] / SCALE)))
        return out


_packs = {}


def pack(archives, name):
    path = "pc\\mesh\\pack\\gfxdescriptor\\%s.spk" % name
    if path not in _packs:
        _packs[path] = Pack(archives.read(path))
    return _packs[path]


def read_model(archives, name):
    name = name.lower()
    return pack(archives, "mesh_all").mesh(name), pack(archives, "skeleton_all").nodes(name)


# ---------------------------------------------------------------- textures

def _bc4(blocks):
    a, b = blocks[:, 0].astype(int), blocks[:, 1].astype(int)
    bits = np.zeros(len(blocks), np.uint64)
    for k in range(6):
        bits |= blocks[:, 2 + k].astype(np.uint64) << np.uint64(8 * k)
    index = np.stack([(bits >> np.uint64(3 * k) & np.uint64(7)).astype(int) for k in range(16)], 1)
    eight = np.stack([a, b] + [((7 - k) * a + k * b) // 7 for k in range(1, 7)], 1)
    six = np.stack([a, b] + [((5 - k) * a + k * b) // 5 for k in range(1, 5)] + [0 * a, 0 * a + 255], 1)
    palette = np.where((a > b)[:, None], eight, six)
    return palette[np.arange(len(blocks))[:, None], index].astype(np.uint8)


def _bc1(blocks):
    c = blocks[:, :4].copy().view("<u2").astype(int)
    rgb = np.stack([(c >> 11) * 255 // 31, (c >> 5 & 63) * 255 // 63, (c & 31) * 255 // 31], 2)
    a, b = rgb[:, 0], rgb[:, 1]
    palette = np.stack([a, b, (2 * a + b) // 3, (a + 2 * b) // 3], 1)
    bits = blocks[:, 4:].copy().view("<u4").ravel()
    index = np.stack([bits >> 2 * k & 3 for k in range(16)], 1)
    return palette[np.arange(len(blocks))[:, None], index].astype(np.uint8)


def _image(texels, w, h):
    parts = texels.shape[-1]
    return texels.reshape(h // 4, w // 4, 4, 4, parts).swapaxes(1, 2).reshape(h, w, parts)


def read_texture(archives, name):
    """Image of a .tgv: DXT5 -> RGBA, BC4 -> one channel, DXN -> two channels."""
    data = archives.read(name)
    w, h = struct.unpack_from("<2I", data, 8)
    mips, length = struct.unpack_from("<2H", data, 24)
    form = data[28:28 + length].decode("latin1").rstrip("\0")
    at = (28 + length + 3 & ~3) + 16
    start = struct.unpack_from("<%dI" % mips, data, at)[-1]
    raw = data[start:]
    if raw[:4] == b"ZIPO":
        raw = zlib.decompressobj().decompress(raw[8:])
    if form.startswith("BC4"):
        blocks = np.frombuffer(raw, np.uint8, w * h // 2).reshape(-1, 8)
        return _image(_bc4(blocks)[..., None], w, h)
    blocks = np.frombuffer(raw, np.uint8, w * h).reshape(-1, 16)
    if form.startswith("DXT5"):
        return _image(np.concatenate([_bc1(blocks[:, 8:]), _bc4(blocks[:, :8])[..., None]], 2), w, h)
    if form.startswith("DXN"):
        return _image(np.stack([_bc4(blocks[:, :8]), _bc4(blocks[:, 8:])], 2), w, h)
    raise ValueError("texture format " + form)
