"""Sokół 1000 (CWS M111) with sidecar and a Browning wz. 28 light machine gun, in metres.

Faces +Y, right +X, ground Z=0. The motorcycle sits on the left and the sidecar on the
right, as on the game's BMW R75, whose node layout this copies:
Chassis, Axis (steering: fork, handlebar, front mudguard, headlamp), no Motard (rider),
Tourelle_01 -> Axe_Canon_01 -> Canon_01 (the gun on the sidecar mount), wheels
Roue_Droite_01 (front, steered), Roue_03 (rear), Roue_02 (sidecar) without parents,
helpers Roue_Gauche_01, Tireur, Fx_Stress_01/02 and FX_Fumee_Roue_D1/G1.

Sources: Kraków Museum of Engineering and Transport data for the CWS M111 with sidecar
(length 2230 mm, width 1680 mm, height 1230 mm), and photographs on Wikimedia Commons,
viewed in a browser, a three-view blueprint from the-blueprints.com with the 1464 mm
wheelbase dimension (supplied by the author, measured at 2.614 mm per pixel), a museum side view (Sokół1000 MSPO14 DSC02336), which gives the
wheelbase as about twice the wheel diameter and the tank, saddle, handlebar and headlamp
heights, and two period photos of the military version (Rkm wz.28 na motocyklu Sokół,
CWS M111 z ckm wz. 30) showing the tall gun pintle. The painting guide of a CWS M-111
model kit (front, rear, both sides and top views, supplied by the author) gives the
sidecar layout: cockpit in front, spare wheel lying flat on the rear deck, a can on the
sidecar frame and a pillion pad on the motorcycle's carrier.
"""

STEM = "SOKOL1000"
VARIANT = "rkm"
TRACKED = False
DUST = 0.4

BIKE_X = -0.52
SIDE_X = 0.30            # sidecar body centre line
SIDE_WHEEL_X = 0.74
FRONT_Y, REAR_Y, SIDE_WHEEL_Y = 0.732, -0.732, -0.20   # wheelbase 1464 mm
WHEEL_R, WHEEL_W = 0.345, 0.10                          # 4.40-19 tyres
SIDE_WHEEL_R = 0.34
ROAD_R = WHEEL_R

STEER_HEAD = (BIKE_X, 0.43, 0.84)    # Axis pivot, as on the R75
HANDLEBAR_Z, HANDLEBAR_HALF, GRIP_Y = 0.97, 0.35, 0.10
HEADLAMP = (BIKE_X, 0.55, 1.01)

# Sidecar body: plan stations (Y, half width, bottom Z, top Z), nose to tail.
SIDECAR = [(0.80, 0.04, 0.46, 0.54), (0.55, 0.20, 0.32, 0.68), (0.20, 0.29, 0.27, 0.73), (-0.30, 0.30, 0.27, 0.75),
           (-0.70, 0.27, 0.30, 0.73), (-0.88, 0.16, 0.38, 0.66), (-0.94, 0.06, 0.46, 0.58)]
SEAT_OPENING = (0.30, -0.25)           # Y range of the sidecar cockpit
TUB_RATIO = 0.72                       # cockpit width as a share of the body width
TUB_FLOOR = 0.10                       # cockpit floor above the body's bottom

MOUNT = (SIDE_X + 0.06, 0.40, 1.00)    # gun pivot on the tall sidecar pintle
MUZZLE_Y = MOUNT[1] + 0.78
SPARE = (SIDE_X, -0.60)                # spare wheel lying flat on the rear deck
CANISTER = (SIDE_X + 0.37, 0.38, 0.40) # fuel canister on the sidecar frame
TIREUR = (SIDE_X, -0.05, 0.55)
TURRETS = {1: {"center": MOUNT, "mount": MOUNT, "muzzle_y": MUZZLE_Y}}

MUFFLER = (BIKE_X + 0.14, -0.80, 0.16)

# Paint. build_sokol.py gives every face one of these numbers (face attribute paint_id) and
# texture_tk.py passes it to paint_color as the part. 1 and 2 are taken (tyres and tracks).
P_KHAKI, P_ALU, P_IRON, P_EXHAUST, P_LEATHER, P_BAG, P_WOOD, P_GUN, P_RUBBER, P_GLASS, P_RED, P_DARK, P_PLATE, P_SPARE = range(10, 24)
PART_RIDER = 5
KHAKI = (0.39, 0.38, 0.24)             # Polish army khaki, as it reads next to the game's vehicles
PAINT = {
    P_KHAKI: KHAKI,
    P_ALU: (0.56, 0.56, 0.53),         # crankcase, gearbox, caps
    P_IRON: (0.15, 0.15, 0.15),        # cylinders, springs, chain case, footboards
    P_EXHAUST: (0.24, 0.20, 0.17),
    P_LEATHER: (0.17, 0.11, 0.07),     # saddle, pads, sidecar seat
    P_BAG: (0.40, 0.25, 0.12),         # saddlebags
    P_WOOD: (0.36, 0.22, 0.11),        # butt, fore-end and grip of the rkm
    P_GUN: (0.11, 0.11, 0.12),
    P_RUBBER: (0.09, 0.09, 0.09),
    P_GLASS: (0.60, 0.62, 0.58),       # lamp lenses
    P_RED: (0.50, 0.06, 0.05),         # tail lamp
    P_DARK: (0.23, 0.23, 0.17),        # wheel rims, hubs, spokes
    P_PLATE: (0.07, 0.07, 0.07),       # number plates: black, white edge
}
AO_FLOOR = 0.50      # thin tubes shade each other; the tankettes' 0.32 leaves the frame almost black
TYRE_TREAD = 46      # tread blocks round a tyre
TYRE_INNER = 0.80    # the rubber starts here (share of the radius); inside are the rim and spokes


def is_tyre(name):
    if name in ("Roue_Droite_01", "Roue_03"):
        return WHEEL_R
    if name == "Roue_02":
        return SIDE_WHEEL_R
    return False


def paint_color(pos, nrm, np, part=None):
    color = np.tile(np.array(KHAKI, np.float32), (len(pos), 1))
    if part is None:
        return color
    for number, rgb in PAINT.items():
        color[part == number] = rgb
    color[part == 1] = PAINT[P_DARK]   # wheels: rim, hub and spokes; texture_tk.py adds the rubber
    # Cooling fins on the cylinders: light and dark rings.
    iron = (part == P_IRON) & (pos[:, 2] > 0.38) & (pos[:, 2] < 0.61) & (np.abs(pos[:, 1] - 0.03) < 0.24) & (np.abs(pos[:, 0] - BIKE_X) < 0.09)
    fins = 0.75 + 0.5 * (np.sin(pos[iron, 2] * 2 * np.pi / 0.022) > 0)
    color[iron] = color[iron] * fins[:, None]
    # Dark cockpit floor and walls of the sidecar.
    inside = ((part == P_KHAKI) & (np.abs(pos[:, 0] - SIDE_X) < 0.215) & (pos[:, 1] < SEAT_OPENING[0] - 0.003)
              & (pos[:, 1] > SEAT_OPENING[1] + 0.003) & (pos[:, 2] < 0.69) & (pos[:, 2] > 0.33) & (nrm[:, 2] > -0.5))
    wall = inside & ((np.abs(nrm[:, 0]) > 0.5) | (nrm[:, 2] > 0.5) | (np.abs(nrm[:, 1]) > 0.5))
    inner = wall & (np.abs(pos[:, 0] - SIDE_X) < 0.212)
    color[inner] = color[inner] * 0.55
    # Spare wheel: the disc inside the tyre is painted as rim, crossed spokes and hub on black.
    spare = part == P_SPARE
    if spare.any():
        dx, dy = pos[spare, 0] - SPARE[0], pos[spare, 1] - SPARE[1]
        radius, angle = np.hypot(dx, dy), np.arctan2(dy, dx)
        rim = (SIDE_WHEEL_R - 0.01) * 0.76
        shade = np.full(len(radius), 0.03, np.float32)
        for slant in (-0.5, 0.5):
            phase = (angle + slant * (1 - radius / rim)) * 9 / np.pi + (0.5 if slant > 0 else 0.0)
            across = np.abs(phase - np.round(phase)) * 2 * np.pi / 18 * radius   # metres from the spoke's axis
            shade[across < 0.0045] = 0.42
        shade[radius < 0.075] = 0.30
        shade[radius < 0.03] = 0.15
        shade[radius > rim - 0.035] = 0.33
        color[spare] = shade[:, None] * np.array((1.0, 1.0, 0.82), np.float32)
    # White edge of the number plates.
    plate = part == P_PLATE
    rear = plate & (pos[:, 1] < -0.9)
    edge = rear & ((np.abs(pos[:, 0] - BIKE_X) > 0.088) | (np.abs(nrm[:, 1]) < 0.5))
    color[edge] = (0.75, 0.75, 0.72)
    return color


def rivet_lines(Vector):
    return [], []


RENDER_VIEWS = {
    "przod_3_4": ("PERSP", (3.2, 3.4, 1.7), (0.0, 0.0, 0.65), 45),
    "tyl_3_4": ("PERSP", (-2.8, -3.6, 1.8), (0.0, -0.1, 0.65), 45),
    "bok": ("ORTHO", (-8, -0.06, 0.72), (0.0, -0.06, 0.72), 2.7),
    "zblizenie": ("PERSP", (1.8, 2.2, 1.5), (0.2, 0.3, 0.85), 45),
}
