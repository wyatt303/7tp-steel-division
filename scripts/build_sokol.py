"""Build the Sokół 1000 with sidecar and rkm wz. 28 in High, Mid and Low versions.

  blender --background --factory-startup --python build_sokol.py -- <output_dir>

Node layout copied from the game's BMW R75, see spec_sokol.py.

Second version (9 December 2026), after a side-by-side comparison with the R75: round tubes
instead of square beams, a modelled V-twin with gearbox, chain case and exhaust pipes, valanced
mudguards, an open sidecar with a seat, a fuller rkm wz. 28. Every face carries a paint number
(face attribute paint_id, see spec_sokol.PAINT) that texture_tk.py turns into its colour.
"""

import math
import os
import sys

import addon_utils
import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ["TK_SPEC"] = "spec_sokol"
import spec_sokol as S  # noqa: E402
import build_tk as T  # noqa: E402

helper, place = T.helper, T.place
OUT = T.OUT

LODS = {
    "Low": {"detail": 0, "seg": 5, "limit": 1150},
    "Mid": {"detail": 1, "seg": 10, "limit": 3500},
    "High": {"detail": 2, "seg": 18, "limit": 9000},
}
BX = S.BIKE_X
WR = S.WHEEL_R
KHAKI, ALU, IRON, EXHAUST, LEATHER, BAG, WOOD, GUN, RUBBER, GLASS, RED, DARK, PLATE = (
    S.P_KHAKI, S.P_ALU, S.P_IRON, S.P_EXHAUST, S.P_LEATHER, S.P_BAG, S.P_WOOD, S.P_GUN, S.P_RUBBER, S.P_GLASS,
    S.P_RED, S.P_DARK, S.P_PLATE)


class Builder(T.Builder):
    """The shared builder, with a paint number on every face made while self.paint is set."""

    def __init__(self):
        super().__init__()
        self.layer = self.bm.faces.layers.int.new("paint_id")
        self.paint = KHAKI

    def loft(self, rings, closed=False):
        before = len(self.bm.faces)
        super().loft(rings, closed)
        self.bm.faces.ensure_lookup_table()
        for face in self.bm.faces[before:]:
            face[self.layer] = self.paint

    def rod(self, points, radius, n=6, closed=False):
        """Round tube along a polyline; radius is one number or one per point."""
        pts = [Vector(p) for p in points]
        radii = list(radius) if isinstance(radius, (list, tuple)) else [radius] * len(pts)
        rings, u = [], None
        for i, p in enumerate(pts):
            if closed:
                tangent = pts[(i + 1) % len(pts)] - pts[i - 1]
            else:
                tangent = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]
            tangent.normalize()
            if u is not None:
                u = u - tangent * u.dot(tangent)
            if u is None or u.length < 1e-6:
                u = tangent.cross(Vector((1, 0, 0)) if abs(tangent.x) < 0.9 else Vector((0, 0, 1)))
            u.normalize()
            v = tangent.cross(u).normalized()
            rings.append([tuple(p + (u * math.cos(math.tau * k / n) + v * math.sin(math.tau * k / n)) * radii[i])
                          for k in range(n)])
        self.loft(rings, closed=closed)

    def spin(self, start, end, profile, n):
        """Turned shape along any axis: profile is (distance from start, radius)."""
        a, b = Vector(start), Vector(end)
        direction = (b - a).normalized()
        self.rod([a + direction * off for off, _ in profile], [r for _, r in profile], n)


def arc_strip(b, cy, cz, r, a0, a1, x0, x1, steps, thick=0.01):
    outer, inner = [], []
    for i in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * i / steps)
        outer.append((cy + r * math.cos(a), cz + r * math.sin(a)))
        inner.append((cy + (r - thick) * math.cos(a), cz + (r - thick) * math.sin(a)))
    b.prism(outer + inner[::-1], x0, x1)


def mudguard(b, cx, cy, cz, r, a0, a1, half, steps, d, skirt):
    """Mudguard with a rounded top and side valances; a plain strip in the Low version."""
    if d == 0:
        arc_strip(b, cy, cz, r, a0, a1, cx - half, cx + half, steps)
        return
    rings = []
    for i in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * i / steps)
        c, s = math.cos(a), math.sin(a)
        # C-shaped section: a half ellipse outside (segments under 40 degrees, so it shades
        # smooth), a flatter skin inside.
        k = (5, 6)[d - 1]
        section = [(-half * math.cos(math.pi * j / k), r - skirt + skirt * math.sin(math.pi * j / k)) for j in range(k + 1)]
        section += [(half - 0.008, r - skirt), (half * 0.5, r - 0.014), (-half * 0.5, r - 0.014), (-half + 0.008, r - skirt)]
        rings.append([(cx + x, cy + rr * c, cz + rr * s) for x, rr in section])
    b.loft(rings)


def guard_point(cx, cy, cz, r, angle):
    a = math.radians(angle)
    return (cx, cy + r * math.cos(a), cz + r * math.sin(a))


# ---------------------------------------------------------------- sidecar body

def side_station(y):
    """Half width, bottom and top of the sidecar body at y (spec_sokol.SIDECAR, nose to tail)."""
    rows = S.SIDECAR
    if y >= rows[0][0]:
        return rows[0][1:]
    for (y0, *a), (y1, *b) in zip(rows, rows[1:]):
        if y1 <= y <= y0:
            t = (y0 - y) / (y0 - y1)
            return tuple(p + (q - p) * t for p, q in zip(a, b))
    return rows[-1][1:]


RIM_ANGLE = math.acos(S.TUB_RATIO ** (1 / 0.6))  # where the body's section is TUB_RATIO of its half width


def deck_z(y):
    half, lo, hi = side_station(y)
    return (hi + lo) / 2 + (hi - lo) / 2 * math.sin(RIM_ANGLE) ** 0.6


def side_ring(y, tub, m):
    """Section of the body: m points round the outside from the left edge of the deck to the right
    one, then two points that are the cockpit floor (tub) or lie on the flat deck."""
    half, lo, hi = side_station(y)
    cz, hz = (hi + lo) / 2, (hi - lo) / 2
    ring = []
    a0, a1 = math.pi - RIM_ANGLE, math.tau + RIM_ANGLE
    for i in range(m):
        a = a0 + (a1 - a0) * i / (m - 1)
        c, s = math.cos(a), math.sin(a)
        ring.append((S.SIDE_X + half * math.copysign(abs(c) ** 0.6, c), y, cz + hz * math.copysign(abs(s) ** 0.6, s)))
    top = deck_z(y)
    inner, z = (S.TUB_RATIO * half * 0.94, lo + S.TUB_FLOOR) if tub else (S.TUB_RATIO * half * 0.5, top)
    return ring + [(S.SIDE_X + inner, y, z), (S.SIDE_X - inner, y, z)]


def build_sidecar(b, d, seg, n, ns):
    m = {0: 6, 1: 8, 2: 14}[d]
    y0, y1 = S.SEAT_OPENING
    stations = [(y, False) for y, *_ in S.SIDECAR if y > y0] + [(y0 + 0.002, False), (y0, True)]
    stations += [(y, True) for y, *_ in S.SIDECAR if y1 < y < y0] + [(y1, True), (y1 - 0.002, False)]
    stations += [(y, False) for y, *_ in S.SIDECAR if y < y1 - 0.002]
    b.paint = KHAKI
    b.loft([side_ring(y, tub, m) for y, tub in stations])
    floor = side_station(0.0)[1] + S.TUB_FLOOR
    tub_half = S.TUB_RATIO * side_station(y1)[0]
    # Seat cushion and backrest (leather), dark floor comes from the paint.
    b.paint = LEATHER
    b.box((S.SIDE_X, y1 + 0.17, floor + 0.06), (tub_half * 1.75, 0.32, 0.10))
    top = deck_z(y1)
    b.prism([(y1 + 0.07, floor + 0.10), (y1 + 0.03, top + 0.09), (y1 - 0.02, top + 0.09), (y1 - 0.005, floor + 0.10)],
            S.SIDE_X - tub_half * 0.9, S.SIDE_X + tub_half * 0.9)
    if d:
        # Padded coaming round the opening.
        corners = []
        for y in (y0, (y0 + y1) / 2, y1):
            corners.append((S.SIDE_X - S.TUB_RATIO * side_station(y)[0], y, deck_z(y) + 0.008))
        for y in (y1, (y0 + y1) / 2, y0):
            corners.append((S.SIDE_X + S.TUB_RATIO * side_station(y)[0], y, deck_z(y) + 0.008))
        b.rod(corners, 0.017, ns + 1, closed=True)

    # Sidecar chassis: a tube frame under the body, two cross tubes to the motorcycle, struts.
    b.paint = KHAKI
    fz = 0.235
    left, right, front, rear = S.SIDE_X - 0.24, S.SIDE_X + 0.27, 0.44, -0.72
    if d:
        b.rod([(left, front, fz), (right, front, fz), (right, rear, fz), (left, rear, fz)], 0.02, n, closed=True)
    for y in (0.30, -0.50):
        b.rod([(BX + 0.06, y, 0.20), (left, y, fz)], 0.02, n)
    if d:
        b.rod([(BX + 0.03, -0.20, 0.66), (left, -0.22, 0.34)], 0.015, ns)
    if d >= 2:
        b.rod([(BX + 0.03, 0.34, 0.72), (left + 0.02, 0.40, 0.33)], 0.015, ns)
        b.box((S.SIDE_X - 0.36, 0.04, 0.29), (0.10, 0.24, 0.015))  # step
        for side in (-1, 1):  # leaf springs
            x = S.SIDE_X + side * 0.20
            b.prism([(-0.62, fz + 0.02), (-0.30, fz - 0.03), (0.02, fz + 0.02), (0.02, fz + 0.035), (-0.30, fz - 0.015),
                     (-0.62, fz + 0.035)], x - 0.02, x + 0.02)
    wx, wy, wr = S.SIDE_WHEEL_X, S.SIDE_WHEEL_Y, S.SIDE_WHEEL_R
    b.rod([(right, wy, fz), (wx - 0.045, wy, wr)], 0.022, n)
    if d:
        b.rod([(right, wy + 0.30, fz), (wx - 0.045, wy, wr)], 0.016, ns)
        b.rod([(right, wy - 0.30, fz), (wx - 0.045, wy, wr)], 0.016, ns)
    mudguard(b, wx, wy, wr, wr + 0.05, 8, 172, 0.075, (5, 8, 14)[d], d, 0.055)
    if d:
        for angle in (25, 155):
            b.rod([(wx - 0.07, wy, wr), guard_point(wx - 0.07, wy, wr, wr + 0.04, angle)], 0.007, 3)
    if d >= 2:
        b.paint = GLASS
        b.lathe(guard_point(wx, wy, wr, wr + 0.075, 40), "Y", [(-0.03, 0.02), (0.0, 0.03), (0.012, 0.028)], 8)
        b.paint = KHAKI
        # Grab handle on the nose.
        yh = 0.60
        zh = deck_z(yh)
        b.rod([(S.SIDE_X - 0.09, yh - 0.05, zh - 0.01), (S.SIDE_X - 0.09, yh, zh + 0.05), (S.SIDE_X + 0.09, yh, zh + 0.05),
               (S.SIDE_X + 0.09, yh - 0.05, zh - 0.01)], 0.008, 4)

    # Fuel canister on the frame in front of the sidecar wheel.
    cx, cy, cz = S.CANISTER
    b.box((cx, cy, cz), (0.13, 0.30, 0.24))
    if d >= 2:
        b.lathe((cx, cy + 0.09, cz + 0.12), "Z", [(0.0, 0.022), (0.02, 0.022)], 6)
        b.rod([(cx, cy - 0.05, cz + 0.12), (cx, cy - 0.05, cz + 0.15), (cx, cy + 0.03, cz + 0.15), (cx, cy + 0.03, cz + 0.12)],
              0.006, 3)

    # Spare wheel lying flat on the rear deck.
    sx, sy = S.SPARE
    sz = deck_z(sy) + 0.05
    r, w = S.SIDE_WHEEL_R - 0.01, 0.10
    spare_seg = (6, 10, 14)[d]
    if d:
        section = [(-w * 0.30, r * 0.74), (-w / 2, r * 0.82), (-w * 0.42, r * 0.95), (0.0, r), (w * 0.42, r * 0.95),
                   (w / 2, r * 0.82), (w * 0.30, r * 0.74)]
        b.paint = RUBBER
        b.loft([T.circle("Z", (sx, sy, sz), rr, spare_seg, off) for off, rr in section], closed=True)
        b.paint = S.P_SPARE
        b.lathe((sx, sy, sz), "Z", [(-0.025, r * 0.76), (-0.005, r * 0.76), (0.012, 0.07), (0.03, 0.05)], spare_seg)
    else:
        b.paint = RUBBER
        b.lathe((sx, sy, sz), "Z", [(-0.05, r), (0.05, r)], seg + 1)

    # Gun pintle on the front deck, with two braces.
    b.paint = KHAKI
    mx, my, mz = S.MOUNT
    base = deck_z(my)
    b.rod([(mx, my, base - 0.03), (mx, my, mz - 0.06)], 0.022, n)
    if d:
        b.lathe((mx, my, base - 0.005), "Z", [(0.0, 0.06), (0.012, 0.06), (0.02, 0.03)], 8)
        for side in (-1, 1):
            b.rod([(mx + side * 0.15, my - 0.07, deck_z(my - 0.07) - 0.01), (mx, my, mz - 0.14)], 0.009, 4)


# ---------------------------------------------------------------- motorcycle

def build_chassis(cfg, mat):
    d, seg = cfg["detail"], cfg["seg"]
    n = (3, 4, 8)[d]       # sides of a frame tube
    ns = (3, 3, 6)[d]      # sides of a thin tube
    b = Builder()
    hy, hz = S.STEER_HEAD[1], S.STEER_HEAD[2]
    rear = (BX, S.REAR_Y, WR)

    # Frame: steering head, top tube, twin down tubes that run under the engine to the rear axle,
    # seat tube and seat stays.
    b.rod([(BX, hy + 0.03, hz + 0.06), (BX, hy - 0.04, hz - 0.13)], 0.03, n)
    b.rod([(BX, hy - 0.01, hz - 0.02), (BX, -0.18, 0.71)], 0.02, n)
    b.rod([(BX, -0.18, 0.71), (BX, -0.24, 0.18)], 0.02, n)
    for side in (-1, 1):
        x = BX + side * 0.055
        b.rod([(BX + side * 0.01, hy - 0.04, hz - 0.11), (x, 0.27, 0.19), (x, -0.24, 0.16),
               (BX + side * 0.08, S.REAR_Y, WR)], 0.018, n)
        if d:
            b.rod([(BX + side * 0.015, -0.20, 0.70), (BX + side * 0.08, S.REAR_Y, WR)], 0.015, ns)

    # V-twin: crankcase, two finned cylinders 45 degrees apart, dynamo, carburettor.
    es = (6, 8, 16)[d]
    b.paint = ALU
    b.lathe((BX, 0.04, 0.30), "X", [(-0.10, 0.08), (-0.085, 0.125), (0.085, 0.125), (0.10, 0.08)], es)
    if d:
        b.lathe((BX + 0.10, 0.10, 0.33), "X", [(0.0, 0.07), (0.028, 0.06)], es)
    b.paint = IRON
    for start, end in (((BX, 0.07, 0.39), (BX, 0.157, 0.60)), ((BX, -0.01, 0.39), (BX, -0.097, 0.60))):
        length = (Vector(end) - Vector(start)).length
        if d >= 2:
            profile = [(0.0, 0.052)]
            for k in range(4):
                off = 0.035 + k * 0.045
                profile += [(off, 0.052), (off + 0.003, 0.074), (off + 0.02, 0.074), (off + 0.023, 0.052)]
            profile += [(length - 0.012, 0.062), (length, 0.045)]
            b.spin(start, end, profile, 8)
        else:
            b.spin(start, end, [(0.0, 0.06), (length - 0.015, 0.068), (length, 0.05)], (4, 6)[d])
    if d:
        b.lathe((BX, 0.20, 0.27), "X", [(-0.07, 0.035), (-0.06, 0.045), (0.06, 0.045), (0.07, 0.035)], 8)
        b.paint = ALU
        b.lathe((BX - 0.12, 0.03, 0.50), "X", [(-0.035, 0.05), (-0.03, 0.07), (0.01, 0.07), (0.02, 0.04)], 8)
        b.rod([(BX - 0.09, 0.03, 0.50), (BX, 0.03, 0.47)], 0.02, 4)
    # Gearbox behind the engine, primary chain case and rear chain on the left.
    b.paint = ALU
    if d:
        b.lathe((BX, -0.20, 0.29), "X", [(-0.07, 0.06), (-0.06, 0.088), (0.06, 0.088), (0.07, 0.06)], es)
    else:
        b.box((BX, -0.20, 0.29), (0.14, 0.17, 0.17))
    b.paint = IRON
    if d:
        case = []
        k = (4, 6)[d - 1]
        for i in range(k + 1):
            a = -math.pi / 2 + math.pi * i / k
            case.append((0.04 + 0.11 * math.cos(a), 0.30 + 0.11 * math.sin(a)))
        for i in range(k + 1):
            a = math.pi / 2 + math.pi * i / k
            case.append((-0.20 + 0.085 * math.cos(a), 0.29 + 0.085 * math.sin(a)))
        b.prism(case, BX - 0.135, BX - 0.10)
        b.strut((BX - 0.09, -0.22, 0.29), (BX - 0.09, S.REAR_Y, WR), 0.012, 0.075)
    if d >= 2:
        b.rod([(BX + 0.07, -0.20, 0.29), (BX + 0.12, -0.20, 0.29), (BX + 0.135, -0.10, 0.44)], 0.01, 4)
        b.box((BX + 0.155, -0.10, 0.44), (0.05, 0.025, 0.02))

    # Exhaust: a pipe from each cylinder down the right side to one fishtail silencer.
    b.paint = EXHAUST
    mx, my, mz = S.MUFFLER
    b.rod([(BX + 0.04, 0.15, 0.55), (BX + 0.11, 0.25, 0.50), (BX + 0.13, 0.29, 0.24), (mx, 0.12, 0.16),
           (mx, my + 0.20, mz)], 0.02, ns + 1)
    if d:
        b.rod([(BX + 0.04, -0.09, 0.55), (BX + 0.115, -0.10, 0.46), (mx, -0.13, 0.18), (mx, -0.30, 0.16)], 0.02, ns + 1)
    b.lathe((mx, my, mz), "Y", [(-0.25, 0.03), (-0.22, 0.048), (0.12, 0.05), (0.19, 0.028)], max(6, seg // 2))
    if d >= 2:
        b.prism([(my - 0.24, mz + 0.02), (my - 0.33, mz + 0.055), (my - 0.33, mz - 0.055), (my - 0.24, mz - 0.02)],
                mx - 0.012, mx + 0.012)

    # Teardrop tank over the top tube, filler caps, hand gear lever, sprung saddle.
    b.paint = KHAKI
    tank = [(0.38, 0.70, 0.80, 0.05), (0.32, 0.64, 0.84, 0.12), (0.18, 0.61, 0.86, 0.165), (0.0, 0.61, 0.85, 0.16),
            (-0.12, 0.63, 0.81, 0.12), (-0.20, 0.66, 0.76, 0.06)]
    k = (6, 8, 14)[d]
    b.loft([[(BX + h * math.cos(math.tau * i / k), y, (lo + hi) / 2 + (hi - lo) / 2 * math.sin(math.tau * i / k))
             for i in range(k)] for y, lo, hi, h in tank])
    if d >= 2:
        b.paint = ALU
        for side in (-1, 1):
            b.lathe((BX + side * 0.065, 0.14, 0.855), "Z", [(0.0, 0.03), (0.014, 0.03), (0.02, 0.018)], 8)
        b.paint = IRON
        b.rod([(BX + 0.165, 0.06, 0.66), (BX + 0.185, 0.10, 0.86)], 0.008, 4)
        b.lathe((BX + 0.185, 0.10, 0.86), "Z", [(0.0, 0.016), (0.03, 0.016)], 6)
    b.paint = LEATHER
    saddle = [(-0.06, 0.04, 0.775, 0.025), (-0.16, 0.11, 0.785, 0.04), (-0.30, 0.165, 0.795, 0.05), (-0.39, 0.13, 0.80, 0.035)]
    b.loft([[(BX - h, y, z), (BX - h * 0.6, y, z + t), (BX + h * 0.6, y, z + t), (BX + h, y, z),
             (BX + h * 0.6, y, z - 0.025), (BX - h * 0.6, y, z - 0.025)] for y, h, z, t in saddle])
    if d:
        b.paint = IRON
        for side in (-1, 1):
            b.rod([(BX + side * 0.09, -0.35, 0.78), (BX + side * 0.09, -0.38, 0.64)], 0.022, 5)

    # Rear mudguard, carrier with a pillion pad, leather bags, tool box, plate and lamp.
    b.paint = KHAKI
    mudguard(b, BX, S.REAR_Y, WR, WR + 0.06, 12, 190, 0.085, (6, 9, 16)[d], d, 0.06)
    b.box((BX, -0.85, 0.838), (0.22, 0.58, 0.012))
    if d:
        b.rod([(BX - 0.12, -0.55, 0.84), (BX + 0.12, -0.55, 0.84), (BX + 0.12, -1.14, 0.84), (BX - 0.12, -1.14, 0.84)],
              0.011, ns, closed=True)
        for side in (-1, 1):
            b.rod([(BX + side * 0.12, -0.56, 0.84), (BX + side * 0.09, S.REAR_Y + 0.02, WR)], 0.01, 3)
            b.rod([(BX + side * 0.12, -1.13, 0.84), (BX + side * 0.09, S.REAR_Y - 0.02, WR)], 0.01, 3)
        b.paint = LEATHER
        b.box((BX, -0.80, 0.87), (0.18, 0.26, 0.05))
        b.paint = KHAKI
        b.box((BX + 0.13, -0.42, 0.44), (0.09, 0.15, 0.12))
    for side in (-1, 1):
        b.paint = BAG
        b.box((BX + side * 0.17, -0.85, 0.58), (0.10, 0.30, 0.26))
        if d:
            b.paint = LEATHER
            b.box((BX + side * 0.224, -0.85, 0.655), (0.012, 0.31, 0.13))
            if d >= 2:
                b.paint = IRON
                for y in (-0.93, -0.77):
                    b.box((BX + side * 0.232, y, 0.60), (0.008, 0.025, 0.20))
    if d:
        b.paint = PLATE
        px, py, pz = guard_point(BX, S.REAR_Y, WR, WR + 0.075, 152)
        b.box((px, py, pz + 0.03), (0.20, 0.012, 0.11))
        b.paint = RED
        b.lathe(guard_point(BX, S.REAR_Y, WR, WR + 0.085, 132), "Y", [(-0.02, 0.02), (-0.012, 0.03), (0.015, 0.03)], 8)
    # Footboards.
    b.paint = IRON
    for side in (-1, 1):
        b.box((BX + side * 0.215, 0.20, 0.17), (0.10, 0.26, 0.02))
    # Cross tubes under the frame that carry the footboards.
    for y in ((0.12, 0.26) if d else (0.19,)):
        b.rod([(BX - 0.25, y, 0.158), (BX + 0.25, y, 0.158)], 0.011, ns)

    build_sidecar(b, d, seg, n, ns)
    return b.finish("Chassis", mat)


def build_axis(cfg, mat, chassis):
    d, seg = cfg["detail"], cfg["seg"]
    n = (3, 4, 8)[d]
    ns = (3, 3, 6)[d]
    hy, hz = S.STEER_HEAD[1], S.STEER_HEAD[2]
    b = Builder()
    # Girder fork: on each side a front and a rear leg meeting at the axle, two yokes, the
    # central spring in front of the steering head.
    for side in (-1, 1):
        x = BX + side * 0.075
        b.rod([(x, hy + 0.10, hz + 0.10), (x, S.FRONT_Y, WR)], 0.016, n)
        if d:
            b.rod([(x, hy + 0.04, hz - 0.10), (x, S.FRONT_Y - 0.01, WR + 0.02)], 0.013, ns)
    b.box((BX, hy + 0.07, hz + 0.10), (0.19, 0.09, 0.03))
    if d:
        b.box((BX, hy + 0.045, hz - 0.10), (0.19, 0.07, 0.03))
        b.paint = IRON
        top, bottom = (BX, hy + 0.115, hz + 0.08), (BX, hy + 0.165, hz - 0.17)
        if d >= 2:
            length = (Vector(bottom) - Vector(top)).length
            profile = []
            for k in range(6):
                off = 0.01 + k * (length - 0.02) / 6
                profile += [(off, 0.02), (off + 0.012, 0.03), (off + 0.028, 0.03)]
            b.spin(top, bottom, profile + [(length, 0.02)], 6)
        else:
            b.rod([top, bottom], 0.027, 5)
    # Handlebar swept back to the grips, with levers.
    b.paint = KHAKI
    gz, gh, gy = S.HANDLEBAR_Z, S.HANDLEBAR_HALF, S.GRIP_Y
    for side in (-1, 1):
        bar = [(BX, hy + 0.04, hz + 0.12), (BX + side * 0.12, hy + 0.03, gz + 0.05), (BX + side * gh * 0.78, hy - 0.10, gz + 0.03),
               (BX + side * gh, gy + 0.10, gz)]
        b.paint = KHAKI
        b.rod(bar, 0.012, ns)
        b.paint = RUBBER
        b.rod([(BX + side * gh, gy + 0.10, gz), (BX + side * gh, gy, gz - 0.005)], 0.018, ns + 1)
        if d >= 2:
            b.paint = ALU
            b.rod([(BX + side * (gh - 0.03), gy + 0.12, gz + 0.005), (BX + side * (gh + 0.025), gy + 0.02, gz - 0.04)], 0.005, 3)
    # Drum headlamp on two brackets, horn, speedometer.
    lx, ly, lz = S.HEADLAMP
    ls = max(8, seg)
    b.paint = KHAKI
    if d:
        b.lathe((lx, ly, lz), "Y", [(-0.10, 0.03), (-0.06, 0.075), (0.0, 0.095), (0.035, 0.10), (0.042, 0.092)], ls)
        b.paint = GLASS
        b.lathe((lx, ly, lz), "Y", [(0.040, 0.091), (0.052, 0.06), (0.056, 0.004)], ls)
    else:
        b.lathe((lx, ly, lz), "Y", [(-0.09, 0.04), (0.0, 0.095), (0.045, 0.09)], 6)
    if d:
        b.paint = KHAKI
        for side in (-1, 1):
            b.rod([(BX + side * 0.075, hy + 0.09, hz + 0.10), (BX + side * 0.085, ly - 0.02, lz - 0.02)], 0.008, 3)
    if d >= 2:
        b.paint = IRON
        b.lathe((BX - 0.12, hy + 0.12, hz - 0.02), "Y", [(-0.03, 0.02), (0.0, 0.045), (0.02, 0.05), (0.024, 0.03)], 8)
        b.lathe((BX, hy + 0.05, hz + 0.115), "Z", [(0.0, 0.036), (0.03, 0.036), (0.034, 0.03)], 8)
    # Deep front mudguard with stays and the number plate along its top.
    b.paint = KHAKI
    mudguard(b, BX, S.FRONT_Y, WR, WR + 0.05, 12, 182, 0.085, (6, 9, 16)[d], d, 0.075)
    if d:
        for angle in (35, 150):
            for side in (-1, 1):
                x = BX + side * 0.088
                b.rod([(x, S.FRONT_Y, WR), guard_point(x, S.FRONT_Y, WR, WR + 0.04, angle)], 0.007, 3)
        b.paint = PLATE
        b.prism([(S.FRONT_Y - 0.11, 2 * WR + 0.045), (S.FRONT_Y + 0.11, 2 * WR + 0.045), (S.FRONT_Y + 0.09, 2 * WR + 0.10),
                 (S.FRONT_Y - 0.09, 2 * WR + 0.10)], BX - 0.006, BX + 0.006)
    return b.finish("Axis", mat, S.STEER_HEAD, chassis)


def wheel(b, center, r, w, cfg):
    d, seg = cfg["detail"], cfg["seg"]
    if d == 0:
        b.lathe(center, "X", [(-w / 2, r), (w / 2, r)], seg + 1)
        return
    # Tyre and rim as an open ring (closed loft round the cross-section), so the spokes show.
    if d >= 2:
        section = [(-w * 0.28, r * 0.74), (-w * 0.42, r * 0.78), (-w / 2, r * 0.86), (-w * 0.38, r * 0.96), (0.0, r),
                   (w * 0.38, r * 0.96), (w / 2, r * 0.86), (w * 0.42, r * 0.78), (w * 0.28, r * 0.74)]
        around = seg + 2
    else:
        section = [(-w * 0.30, r * 0.74), (-w / 2, r * 0.82), (-w * 0.45, r * 0.95), (0.0, r), (w * 0.45, r * 0.95),
                   (w / 2, r * 0.82), (w * 0.30, r * 0.74)]
        around = seg
    b.loft([T.circle("X", center, rr, around, off) for off, rr in section], closed=True)
    # Hub with the brake drum.
    b.lathe(center, "X", [(-0.05, 0.03), (-0.04, 0.085), (0.015, 0.085), (0.025, 0.05), (0.05, 0.03)], 6 if d < 2 else 8)
    if d >= 2:
        for i in range(14):
            a = math.tau * i / 14
            side = 0.03 if i % 2 else -0.03
            p = Vector((center[0] + side, center[1] + math.cos(a + 0.25) * 0.07, center[2] + math.sin(a + 0.25) * 0.07))
            q = Vector((center[0], center[1] + math.cos(a) * r * 0.76, center[2] + math.sin(a) * r * 0.76))
            b.rod([p, q], 0.004, 3)


def build_wheels(cfg, mat):
    for name, center, r in (("Roue_Droite_01", (BX, S.FRONT_Y, WR), WR),
                            ("Roue_03", (BX, S.REAR_Y, WR), WR),
                            ("Roue_02", (S.SIDE_WHEEL_X, S.SIDE_WHEEL_Y, S.SIDE_WHEEL_R), S.SIDE_WHEEL_R)):
        b = Builder()
        b.paint = DARK
        wheel(b, center, r, S.WHEEL_W, cfg)
        b.finish(name, mat, center, None, sharp=60)


def build_gun(cfg, mat, chassis):
    d = cfg["detail"]
    mount = Vector(S.MOUNT)
    mx, my, mz = mount
    b = Builder()
    b.paint = GUN
    b.lathe(mount, "Z", [(-0.06, 0.02), (-0.012, 0.03), (0.0, 0.034)], 6)
    if d:
        for side in (-1, 1):
            b.box((mx + side * 0.035, my, mz + 0.02), (0.008, 0.05, 0.07))
    turret = b.finish("Tourelle_01", mat, mount, chassis)

    # Browning wz. 28: receiver, wooden butt, fore-end and pistol grip, 20-round magazine,
    # bipod folded back under the barrel.
    b = Builder()
    b.paint = GUN
    b.prism([(my - 0.14, mz + 0.015), (my - 0.14, mz + 0.075), (my + 0.20, mz + 0.075), (my + 0.22, mz + 0.06),
             (my + 0.22, mz + 0.02), (my + 0.10, mz + 0.005), (my - 0.02, mz + 0.005)], mx - 0.022, mx + 0.022)
    b.box((mx, my + 0.085, mz - 0.065), (0.028, 0.075, 0.14))
    if d >= 2:
        b.box((mx, my - 0.09, mz + 0.085), (0.02, 0.03, 0.02))
        b.box((mx - 0.03, my + 0.11, mz + 0.05), (0.02, 0.02, 0.012))
        b.rod([(mx, my - 0.115, mz + 0.012), (mx, my - 0.10, mz - 0.025), (mx, my - 0.04, mz - 0.025), (mx, my - 0.03, mz + 0.005)],
              0.004, 3)
    b.paint = WOOD
    b.prism([(my - 0.14, mz + 0.07), (my - 0.14, mz + 0.02), (my - 0.46, mz - 0.05), (my - 0.50, mz - 0.04),
             (my - 0.50, mz + 0.06), (my - 0.46, mz + 0.07)], mx - 0.02, mx + 0.02)
    b.strut((mx, my - 0.10, mz + 0.015), (mx, my - 0.15, mz - 0.09), 0.028, 0.04)
    b.rod([(mx, my + 0.22, mz + 0.035), (mx, my + 0.42, mz + 0.037)], [0.03, 0.026], 6 if d else 4)
    if d:
        b.paint = GUN
        for side in (-1, 1):
            b.rod([(mx + side * 0.012, my + 0.66, mz + 0.03), (mx + side * 0.03, my + 0.36, mz - 0.005)], 0.006, 3)
    axe = b.finish("Axe_Canon_01", mat, mount, turret)

    b = Builder()
    b.paint = GUN
    length = S.MUZZLE_Y - my
    if d:
        profile = [(0.20, 0.017), (0.42, 0.017), (0.425, 0.014), (length - 0.08, 0.012), (length - 0.075, 0.018),
                   (length - 0.01, 0.016), (length, 0.012)]
    else:
        profile = [(0.20, 0.018), (length, 0.016)]
    b.lathe((mx, my, mz + 0.045), "Y", profile, (4, 6, 8)[d])
    if d >= 2:
        b.rod([(mx, my + 0.40, mz + 0.022), (mx, my + 0.66, mz + 0.024)], 0.009, 5)
        b.box((mx, my + length - 0.09, mz + 0.07), (0.006, 0.02, 0.025))
    canon = b.finish("Canon_01", mat, mount, axe)
    helper("Fx_tourelle1_tir_01", (mx, S.MUZZLE_Y + 0.01, mz + 0.045), canon)
    helper("Roue_Gauche_01", (S.SIDE_X, 0.95, 0.32), canon)


def report(name, limit):
    meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    corners = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
    size = [max(c[i] for c in corners) - min(c[i] for c in corners) for i in range(3)]
    total = 0
    for obj in meshes:
        obj.data.calc_loop_triangles()
        count = len(obj.data.loop_triangles)
        total += count
        print("  %-16s %5d" % (obj.name, count))
    print("REPORT %s %s tris=%d limit=%d objects=%d width=%.3f length=%.3f height=%.3f" % (
        S.STEM, name, total, limit, len(meshes), size[0], size[1], size[2]))


def build(name, cfg):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    addon_utils.enable("io_scene_fbx")
    bpy.context.scene.unit_settings.system = "METRIC"
    collection = bpy.data.collections.new("%s_%s" % (S.STEM, name))
    bpy.context.scene.collection.children.link(collection)
    bpy.context.view_layer.active_layer_collection = bpy.context.view_layer.layer_collection.children[-1]
    main = T.material_main()
    chassis = build_chassis(cfg, main)
    build_axis(cfg, main, chassis)
    build_gun(cfg, main, chassis)
    build_wheels(cfg, main)
    helper("Tireur", S.TIREUR, chassis)
    helper("Fx_Stress_01", (S.SIDE_X, -0.70, 0.55), chassis)
    helper("Fx_Stress_02", (BX, 0.10, 0.70), chassis)
    helper("FX_Fumee_Roue_D1", (S.SIDE_WHEEL_X, S.SIDE_WHEEL_Y, 0.003), None)
    helper("FX_Fumee_Roue_G1", (BX, S.REAR_Y, 0.003), None)
    meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    T.unwrap(meshes)
    report(name, cfg["limit"])
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "%s_%s.blend" % (S.STEM, name)))


if __name__ == "__main__":
    for lod_name, lod_cfg in LODS.items():
        build(lod_name, lod_cfg)
    if not os.environ.get("TK_NO_RENDER"):
        import build_wz34 as W
        W.S = S
        W.render_clay()
    print("BUILD_DONE")
