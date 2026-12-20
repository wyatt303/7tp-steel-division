"""Build the karabin przeciwpancerny wz. 35 ("Ur") as a hand weapon of the infantry.

  blender --background --factory-startup --python build_ur.py -- <output folder>

Our own model, made here from numbers (no game data). It stands in for the game's PzB 39, whose
place in the soldier's hands and on the ground it keeps: origin at the firing hand, butt 0.48 m
behind it, barrel axis 0.105 m above it, the feet of the open bipod 0.33 m under the origin.

Kb ppanc wz. 35: 1760 mm long, barrel 1200 mm, 7.92 mm, about 9 kg, a Mauser-type bolt action in
a rifle stock, a 4-round box magazine under the receiver, a long thin barrel with a muzzle brake,
a folding bipod at the front of the stock.
"""

import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hand_weapon as H  # noqa: E402

OUT = os.path.abspath(sys.argv[sys.argv.index("--") + 1])
STEM = "UR35"
AXIS = 0.105                       # barrel axis above the origin
BUTT, MUZZLE = -0.48, 1.28         # 1760 mm
BREECH = MUZZLE - 1.20             # the barrel is 1200 mm
STOCK_END = 0.52                   # front of the wooden fore-end
BIPOD = (0.57, 0.22, -0.331)       # y of the pivot, half spread of the feet, their height
W, S, M = H.WOOD, H.STEEL, H.MAGAZINE


def build():
    g = H.Gun(BUTT, MUZZLE, AXIS)
    # Stock in one piece: butt, comb, wrist with a shallow pistol grip, fore-end under the barrel.
    g.prism([(-0.48, -0.050), (-0.45, -0.058), (-0.20, 0.000), (-0.150, -0.012), (-0.105, 0.030), (0.00, 0.040),
             (STOCK_END, 0.058), (STOCK_END, 0.092), (0.10, 0.092), (-0.13, 0.086), (-0.19, 0.078), (-0.25, 0.092),
             (-0.48, 0.080)], -0.021, 0.021, W)
    # Steel butt plate.
    g.box((0.0, -0.4825, 0.012), (0.044, 0.005, 0.136), S)
    # Receiver, with the bolt behind it and its handle turned down on the right.
    g.tube([(-0.135, 0.017), (-0.125, 0.021), (BREECH + 0.06, 0.021), (BREECH + 0.07, 0.017)], 8, S)
    g.tube([(-0.170, 0.011), (-0.135, 0.011)], 6, S)
    g.rod((0.020, -0.085, AXIS), (0.050, -0.090, AXIS - 0.040), 0.0055, 5, S)
    g.tube([(-0.100, 0.011), (-0.080, 0.011)], 6, S, z=AXIS - 0.046, x=0.052)
    # Barrel: thick at the breech, long and thin, then the muzzle brake.
    g.tube([(BREECH + 0.07, 0.0165), (0.34, 0.0135), (STOCK_END + 0.02, 0.0115), (MUZZLE - 0.085, 0.0095)], 8, S)
    g.tube([(MUZZLE - 0.085, 0.0125), (MUZZLE - 0.078, 0.0165), (MUZZLE - 0.004, 0.0165), (MUZZLE, 0.0125)], 8, S)
    # Box magazine for four rounds, in front of the trigger guard.
    g.prism([(-0.005, -0.030), (0.075, -0.022), (0.078, 0.045), (-0.008, 0.045)], -0.012, 0.012, M)
    # Trigger guard and trigger.
    g.prism([(-0.105, 0.030), (-0.092, -0.012), (-0.030, -0.014), (-0.012, 0.038), (-0.020, 0.038), (-0.036, -0.006),
             (-0.086, -0.004), (-0.097, 0.030)], -0.006, 0.006, S)
    g.prism([(-0.066, 0.034), (-0.072, 0.004), (-0.064, 0.004), (-0.054, 0.034)], -0.003, 0.003, S)
    # Sights: a notch on the receiver ring, a blade with its ring behind the muzzle brake.
    g.box((0.0, BREECH + 0.045, AXIS + 0.026), (0.016, 0.030, 0.012), S)
    g.prism([(MUZZLE - 0.125, AXIS + 0.010), (MUZZLE - 0.100, AXIS + 0.010), (MUZZLE - 0.108, AXIS + 0.034),
             (MUZZLE - 0.116, AXIS + 0.034)], -0.003, 0.003, S)
    # Band at the front of the stock and the bipod on it: a cross piece and two legs with feet.
    g.box((0.0, STOCK_END - 0.012, 0.078), (0.047, 0.024, 0.046), S)
    y, spread, ground = BIPOD
    top = (0.0, y, 0.062)
    g.box((0.0, y - 0.012, 0.064), (0.030, 0.050, 0.016), S)
    for side in (-1, 1):
        foot = (side * spread, y + 0.035, ground + 0.008)
        g.rod((side * 0.012, top[1], top[2]), foot, 0.0065, 5, S)
        g.box((foot[0] + side * 0.012, foot[1], ground + 0.004), (0.050, 0.030, 0.008), S)
    # Sling swivels.
    g.box((0.0, -0.385, -0.045), (0.008, 0.024, 0.012), S)
    g.box((0.0, 0.330, 0.045), (0.008, 0.020, 0.012), S)
    return g.mesh()


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mesh = build()
    tris = H.finish(OUT, STEM, mesh, (0.0, MUZZLE + 0.02, AXIS), 1.0, wood=(0.36, 0.21, 0.10))
    print("UR35 tris=%d length=%.3f" % (tris, MUZZLE - BUTT))
    print("UR35_DONE")


main()
