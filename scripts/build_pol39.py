"""Build the September 1939 riflemen from the game's Polish infantry.

  blender --background --factory-startup --python build_pol39.py -- <output folder>

Unpacks POL/Infanterie.zip of the Steel Division Modding Assets (folder: environment variable
SD44_MODDING_ASSETS), repaints the riflemen with retexture_infantry.py and renders the picture
the unit card is made from. The meshes, skeletons and skin weights are the game's own, so its
infantry animations keep working. Output in build/ (game data): POL39_Rifle, POL39_Rifle_2 and
their _LOW versions with textures, all in one folder.
"""

import os
import runpy
import sys
import zipfile

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import game_gun as G  # noqa: E402
import import_ase2ndfbin as IMP  # noqa: E402

OUT = os.path.abspath(sys.argv[sys.argv.index("--") + 1])
SRC = os.path.join(OUT, "src")
os.makedirs(OUT, exist_ok=True)
with zipfile.ZipFile(os.path.join(G.ASSETS, "POL", "Infanterie.zip")) as archive:
    for member in archive.namelist():
        if "Polish_Rifle" in member:  # Polish_Rifle/ with both riflemen, and their LODS
            archive.extract(member, SRC)

arguments = sys.argv
sys.argv = arguments[:arguments.index("--") + 1] + [os.path.join(SRC, "Infanterie"), OUT]
try:
    runpy.run_path(os.path.join(HERE, "retexture_infantry.py"), run_name="__main__")
finally:
    sys.argv = arguments

bpy.ops.wm.read_factory_settings(use_empty=True)
IMP.import_file(os.path.join(OUT, "POL39_Rifle.Ase2NdfBin"))
G.render_card(os.path.join(OUT, "renders", "render_przod_3_4.png"), 1.6)
print("POL39_DONE")
