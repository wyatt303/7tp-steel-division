"""Build the 40 mm wz. 36 Bofors anti-aircraft gun from the game's Bofors 40 mm (QF Mk I/III).

  blender --background --factory-startup --python build_bofors40.py -- <output folder>

The Polish wz. 36 is the same Swedish 40 mm L/60 Bofors on the same two-axle carriage, so the
game's model (Steel Division Modding Assets, USA/Canon.zip, Canon/Bofors_40mm) is used as it is
and only repainted in the Polish 1936 camouflage, see game_gun.py. Output in build/ (game data).
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import game_gun as G  # noqa: E402

G.build("B40WZ36", os.path.join("USA", "Canon.zip"),
        [("Canon/Bofors_40mm/Bofors_40mm", ""), ("Canon/Bofors_40mm_MID/Bofors_40mm_MID", "_MID"),
         ("Canon/LODS/Bofors_40mm_LOW", "_LOW")],
        "Canon/Bofors_40mm/Boites_Bofors_40mm", os.path.abspath(sys.argv[sys.argv.index("--") + 1]), G.olive_paint)
print("BOFORS40_DONE")
