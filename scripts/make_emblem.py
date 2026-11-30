"""Make the battlegroup emblem from a drawing of the army eagle.

    blender --background --factory-startup --python scripts/make_emblem.py -- <drawing>

The drawing (white eagle with black lines on a black background, e.g. the eagle of the land
forces supplied by the author) is cut out of its background and scaled into
graphic/battlegroup/Emblem.png, 256 x 256 with transparency. The installer places that file in
the mod through scripts/apply_graphics.py, which also corrects the colours for the game.
"""
import os
import sys

import bpy
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE = sys.argv[sys.argv.index("--") + 1]
SIZE = 256


def spread(mask, steps=1):
    """The mask grown by one pixel in all eight directions, `steps` times."""
    for _ in range(steps):
        grown = mask.copy()
        grown[1:] |= mask[:-1]
        grown[:-1] |= mask[1:]
        mask = grown.copy()
        mask[:, 1:] |= grown[:, :-1]
        mask[:, :-1] |= grown[:, 1:]
    return mask


def outside_of(dark):
    """The background: dark pixels reachable from the border through wide dark areas only, so
    the thin black lines of the drawing stay part of the figure."""
    h, w = dark.shape
    block = 4
    hb, wb = h // block, w // block
    wide = dark[:hb * block, :wb * block].reshape(hb, block, wb, block).all((1, 3))
    wide = ~spread(~wide, 1)
    reached = np.zeros_like(wide)
    reached[0], reached[-1], reached[:, 0], reached[:, -1] = wide[0], wide[-1], wide[:, 0], wide[:, -1]
    while True:
        grown = spread(reached) & wide
        if (grown == reached).all():
            break
        reached = grown
    full = np.zeros_like(dark)
    full[:hb * block, :wb * block] = np.repeat(np.repeat(reached, block, 0), block, 1)
    full[hb * block:], full[:, wb * block:] = True, True
    return spread(full, 2 * block) & dark


def main():
    image = bpy.data.images.load(SOURCE)
    w, h = image.size
    px = np.empty(w * h * 4, np.float32)
    image.pixels.foreach_get(px)
    light = px.reshape(h, w, 4)[::-1, :, :3].mean(2)
    factor = -(-h // SIZE)  # whole pixels of the drawing per emblem pixel
    rows, cols = SIZE * factor, (w // factor) * factor
    canvas = np.zeros((rows, cols), np.float32)
    top, left = (rows - h) // 2, (w - cols) // 2
    canvas[top:top + h] = light[:, left:left + cols]
    alpha = (~outside_of(canvas < 0.35)).astype(np.float32)
    small = canvas.reshape(SIZE, factor, cols // factor, factor).mean((1, 3))
    small_alpha = alpha.reshape(SIZE, factor, cols // factor, factor).mean((1, 3))
    out = np.zeros((SIZE, SIZE, 4), np.float32)
    x0 = (SIZE - small.shape[1]) // 2
    # A light silver instead of pure white; the lines keep their black.
    out[:, x0:x0 + small.shape[1], :3] = small[..., None] * np.array([0.93, 0.93, 0.90], np.float32)
    out[:, x0:x0 + small.shape[1], 3] = small_alpha
    result = bpy.data.images.new("Emblem", SIZE, SIZE, alpha=True)
    result.colorspace_settings.name = "Non-Color"
    result.alpha_mode = "STRAIGHT"
    result.pixels.foreach_set(np.ascontiguousarray(out[::-1]).ravel())
    result.filepath_raw = os.path.join(ROOT, "graphic", "battlegroup", "Emblem.png")
    result.file_format = "PNG"
    result.save()
    print("EMBLEM", result.filepath_raw, w, h, factor)


main()
