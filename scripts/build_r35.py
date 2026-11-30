"""Build the Polish Renault R35 from the game's captured German one.

  blender --background --factory-startup --python build_r35.py -- <output folder>

The game's model (Steel Division Modding Assets, GER/Char.zip, Char/Beutepanzer_35R) keeps its
shape, nodes and tracks. Its German three-colour camouflage with crosses and numbers becomes a
plain olive green: the tanks of the 21st Light Tank Battalion came from France in July 1939 and
kept their factory paint (the exact shade is an estimate). Output in build/ (game data).
"""

import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import game_gun as G  # noqa: E402
import sd2_build as B  # noqa: E402

OLIVE = np.array([68, 72, 46], np.float32) / 255  # as dark as the game's own paint
LUMA = np.array([0.299, 0.587, 0.114], np.float32)


def painter(image, objects, target):
    w, h = image.size
    px = np.array(image.pixels[:], np.float32).reshape(h, w, 4)
    rgb = px[..., :3]
    covered = np.ones((h, w), bool)  # the padding around the UV islands is repainted too
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    lum = rgb @ LUMA
    mx, mn = rgb.max(-1), rgb.min(-1)
    sat = (mx - mn) / np.maximum(mx, 1e-4)
    # The three German colours; each has its own brightness, which must not show through.
    ratio = r / np.maximum(g, 1e-4)
    green = (ratio <= 1.03) & (g > 1.08 * b) & (lum > 0.08)
    brown = (ratio > 1.3) & (sat > 0.36) & (lum > 0.13)
    yellow = (ratio > 1.03) & (ratio <= 1.25) & (g > 1.2 * b) & (lum > 0.27)
    paint = yellow | green | brown
    reach = max(2, w // 256)
    share = B.blur((paint & covered).astype(np.float32), reach) / np.maximum(B.blur(covered.astype(np.float32), reach), 1e-3)
    mask = covered & (share > 0.5)
    detail = np.ones((h, w), np.float32)
    for colour in (yellow, green, brown):
        chosen = colour & mask
        if chosen.any():
            detail[chosen] = lum[chosen] / float(np.median(lum[chosen]))
    rest = mask & ~paint  # chips, dirt, lines
    detail[rest] = np.minimum(lum[rest] / float(np.median(lum[mask & yellow])), 1.0)
    detail = np.clip(detail, 0.45, 1.3)
    # Crosses and numbers: white paint and what lies next to it gives no detail.
    white = (lum > 0.48) & (sat < 0.12)
    badge = B.blur(white.astype(np.float32), max(3, w // 170)) > 0.03
    number = (ratio > 1.9) & (sat > 0.5)  # dark red digits
    badge |= B.blur(number.astype(np.float32), max(2, w // 340)) > 0.08
    mask |= badge & (share > 0.3)
    detail[badge] = 1.0
    # The borders between the blotches leave thin lines: smooth the detail a little across them.
    edge = (B.blur(yellow.astype(np.float32), 1) > 0.1) & (B.blur((green | brown).astype(np.float32), 1) > 0.1)
    soft = B.blur(detail * mask, 2) / np.maximum(B.blur(mask.astype(np.float32), 2), 1e-3)
    detail = np.where(edge, soft, detail)
    out = rgb.copy()
    out[mask] = np.clip(OLIVE * detail[mask][:, None], 0, 1)
    px[..., :3] = out
    new = bpy.data.images.new(os.path.basename(target), w, h, alpha=True)
    new.colorspace_settings.name = image.colorspace_settings.name
    new.pixels.foreach_set(px.ravel())
    new.filepath_raw = target
    new.file_format = "PNG"
    new.save()
    print("REPAINTED", os.path.basename(target), w, h, "paint texels %.0f%%" % (100.0 * mask.sum() / max(covered.sum(), 1)))
    return new


G.build("R35", os.path.join("GER", "Char.zip"),
        [("Char/Beutepanzer_35R/Beutepanzer_35R", ""), ("Char/Beutepanzer_35R_MID/Beutepanzer_35R_MID", "_MID"),
         ("Char/LODS/Beutepanzer_35R_LOW", "_LOW")],
        None, os.path.abspath(sys.argv[sys.argv.index("--") + 1]), None, painter=painter)
print("R35_DONE")
