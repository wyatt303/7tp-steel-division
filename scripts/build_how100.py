"""Build the 100 mm wz. 14/19 howitzer from the game's 10 cm leFH 14/19(t).

  blender --background --factory-startup --python build_how100.py -- <output folder>

Poland, like Czechoslovakia, used the Skoda 100 mm howitzer vz. 14/19; the German leFH 14/19(t)
is the captured Czechoslovak one. The game's model (Steel Division Modding Assets, GER/Canon.zip,
Canon/leFH_14_19t) keeps its shape and animations; its blue-grey paint becomes the Polish 1936
camouflage, see game_gun.py. Output in build/ (game data).
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import game_gun as G  # noqa: E402

G.build("HOW100", os.path.join("GER", "Canon.zip"),
        [("Canon/leFH_14_19t/leFH_14_19t", ""), ("Canon/leFH_14_19t_MID/leFH_14_19t_MID", "_MID"),
         ("Canon/LODS/leFH_14_19t_LOW", "_LOW")],
        "Canon/leFH_14_19t/Boites_leFH_14_19t", os.path.abspath(sys.argv[sys.argv.index("--") + 1]),
        G.blue_paint, brightness=1.1, metal=0.55)
print("HOW100_DONE")
