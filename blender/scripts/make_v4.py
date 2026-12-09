"""Assemble build_flick_v4.py (1-minute cut) = v3 scene + v3 story (shifted) + v4_prologue.py.

Run:  python3 make_v4.py   then   blender -b --python build_flick_v4.py
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
subprocess.run([sys.executable, os.path.join(HERE, "make_v3.py")], check=True)
v3 = open(os.path.join(HERE, "build_flick_v3.py")).read()


def rep(s, a, b):
    assert s.count(a) == 1, f"expected one match for {a[:70]!r}, found {s.count(a)}"
    return s.replace(a, b)


v3 = rep(v3, '"flick-scene-v3.blend"', '"flick-scene-v4.blend"')
v3 = rep(v3, '"storyboard-v3"', '"storyboard-v4"')
v3 = rep(v3, 'bpy.ops.wm.save_as_mainfile(filepath=BLEND_PATH)\nprint("Saved v3:", BLEND_PATH)\n', "")
# Marta carries a phone (left hand) so she can vote in the prologue
v3 = rep(v3, 'marta = build_roblox_char("Marta", (1.6, -0.5, GROUND), 90, M_SHIRT_CORAL, M_PANTS_DENIM, M_SKIN_WARM)',
         'marta = build_roblox_char("Marta", (1.6, -0.5, GROUND), 90, M_SHIRT_CORAL, M_PANTS_DENIM, M_SKIN_WARM, phone_hand="left")')
pro = open(os.path.join(HERE, "v4_prologue.py")).read()
out = os.path.join(HERE, "build_flick_v4.py")
open(out, "w").write(v3 + "\n" + pro)
print("wrote", out)
