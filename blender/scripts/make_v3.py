"""Assemble build_flick_v3.py = scene setup from build_flick_scene.py (sections 1-6, patched) + v3_story.py.

Run:  python3 make_v3.py   (plain Python, no Blender needed)
Then: blender -b --python build_flick_v3.py
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "build_flick_scene.py")).read()
head = src[: src.index("# -------------------------------------------------------------------------\n# 7. EXPRESSIVE ROBLOX")]


def rep(a, b):
    global head
    assert head.count(a) == 1, f"expected exactly one match for: {a[:70]!r} (found {head.count(a)})"
    head = head.replace(a, b)


rep('"flick-scene.blend"', '"flick-scene-v3.blend"')
rep('"storyboard-v2"', '"storyboard-v3"')
rep("scene.render.fps = 10", "scene.render.fps = 20")
rep("scene.frame_end = 300", "scene.frame_end = 600")

# New per-object materials so each light / screen can be animated on its own
rep('M_EYE_BLACK = make_pbr("EyeBlack", hex_rgb("#111418"), roughness=0.25)\n', '''M_EYE_BLACK = make_pbr("EyeBlack", hex_rgb("#111418"), roughness=0.25)
M_BULB = make_pbr("RoofBulb", hex_rgb("#FFE6B3"), roughness=0.15, emission=hex_rgb("#FFD175"), emission_strength=0.01)
M_MARTA_WIN = make_pbr("MartaWindow", hex_rgb("#FFE4B5"), roughness=0.15, emission=hex_rgb("#FFCF82"), emission_strength=0.01)
M_SCREEN_SOFIA = make_pbr("ScreenSofia", hex_rgb("#0F525C"), roughness=0.1, emission=hex_rgb("#22C9B2"), emission_strength=2.4)
M_SCREEN_JORDI = make_pbr("ScreenJordi", hex_rgb("#0F525C"), roughness=0.1, emission=hex_rgb("#22C9B2"), emission_strength=2.4)
M_SCREEN_PAU = make_pbr("ScreenPau", hex_rgb("#0F525C"), roughness=0.1, emission=hex_rgb("#22C9B2"), emission_strength=2.4)
M_CHECK = make_pbr("CheckGreen", hex_rgb("#16A34A"), roughness=0.3, emission=hex_rgb("#22C55E"), emission_strength=1.6)
M_CARD = make_pbr("KeyCard", hex_rgb("#2DD4BF"), roughness=0.2, emission=hex_rgb("#36F1D8"), emission_strength=1.5)
M_BOTTLE = make_pbr("Bottle", hex_rgb("#9FD8E8"), roughness=0.2)
M_DOOR_NFC = make_pbr("DoorNfc", hex_rgb("#2DD4BF"), roughness=0.2, emission=hex_rgb("#36F1D8"), emission_strength=2.0)
M_DOOR_GLASS = make_pbr("DoorGlass", hex_rgb("#6FAAB5"), roughness=0.12, metallic=0.2, alpha=0.75)
''')

# Curb ramp so Sofia can roll her bike from the bike lane up into the courtyard
rep('add_box("CourtyardPaving", (13.0, 8.8, 0.08), (-0.4, -0.5, 0.08), M_LIMESTONE, bevel=0.02)\n',
    'add_box("CourtyardPaving", (13.0, 8.8, 0.08), (-0.4, -0.5, 0.08), M_LIMESTONE, bevel=0.02)\n'
    'add_box("CurbRamp", (1.9, 0.82, 0.06), (-0.75, -5.47, -0.03), M_LIMESTONE, bevel=0.01, rot=(math.radians(19.5), 0, 0))\n')

# Bay 05 is empty (Sofia's bike goes there): keep only its rail + charger
rep('build_ebike("EBike_Bay05", 0.18, M_AMBER_HANDLE)\n', '''add_box("Bay05_Rail", (0.24, 1.65, 0.05), (0.18, 0.0, 0.155), M_ALUM, bevel=0.008, parent=locker_root)
add_box("Bay05_Charger", (0.34, 0.12, 0.48), (0.18, 0.84, 0.58), M_SLATE, bevel=0.02, parent=locker_root)
add_box("Bay05_ChargeLED", (0.18, 0.02, 0.04), (0.18, 0.77, 0.69), M_MINT_GLOW, bevel=0.005, parent=locker_root)
''')

# Bin lids on hinges (back edge) so the yellow one can flip open
rep('for bname, bx, bmat in [\n    ("Yellow"', 'bin_lids = {}\nfor bname, bx, bmat in [\n    ("Yellow"')
rep('    add_box(f"BinLid_{bname}", (0.50, 0.60, 0.07), (bx, -0.02, 0.92), M_SLATE, bevel=0.02, parent=rec_root)\n', '''    lid_pivot = bpy.data.objects.new(f"BinLidHinge_{bname}", None)
    bpy.context.collection.objects.link(lid_pivot)
    lid_pivot.parent = rec_root
    lid_pivot.location = (bx, 0.28, 0.955)
    add_box(f"BinLid_{bname}", (0.50, 0.60, 0.07), (0, -0.30, 0), M_SLATE, bevel=0.02, parent=lid_pivot)
    bin_lids[bname] = lid_pivot
''')
rep('bldg_root = bpy.data.objects.new("BarcelonaBuilding", None)\n',
    'yellow_lid = bin_lids["Yellow"]\n\nbldg_root = bpy.data.objects.new("BarcelonaBuilding", None)\n')

# A real front door: frame bars, dark doorway, sliding glass in front, its own NFC reader
rep('''add_box("MainDoorFrame", (1.35, 0.18, 1.48), (-2.6, -1.55, 0.78), M_SLATE, bevel=0.02, parent=bldg_root)
add_box("MainDoorGlass", (1.12, 0.08, 1.32), (-2.6, -1.58, 0.78), M_GLASS, bevel=0.01, parent=bldg_root)
add_box("MainDoorNfc", (0.14, 0.05, 0.14), (-1.75, -1.60, 0.82), M_MINT_GLOW, bevel=0.01, parent=bldg_root)''',
'''add_box("MainDoorway", (1.16, 0.02, 1.36), (-2.6, -1.575, 0.76), M_EYE_BLACK, bevel=0.0, parent=bldg_root)
add_box("MainDoorFrameL", (0.10, 0.18, 1.48), (-3.225, -1.55, 0.78), M_SLATE, bevel=0.015, parent=bldg_root)
add_box("MainDoorFrameR", (0.10, 0.18, 1.48), (-1.975, -1.55, 0.78), M_SLATE, bevel=0.015, parent=bldg_root)
add_box("MainDoorFrameT", (1.35, 0.18, 0.10), (-2.6, -1.55, 1.47), M_SLATE, bevel=0.015, parent=bldg_root)
main_door_glass = add_box("MainDoorGlass", (1.12, 0.04, 1.34), (-2.6, -1.67, 0.75), M_DOOR_GLASS, bevel=0.01, parent=bldg_root)
add_box("MainDoorNfcPlate", (0.20, 0.04, 0.26), (-1.75, -1.60, 0.84), M_SLATE, bevel=0.01, parent=bldg_root)
add_box("MainDoorNfc", (0.12, 0.05, 0.12), (-1.75, -1.63, 0.84), M_DOOR_NFC, bevel=0.01, parent=bldg_root)''')

# Marta's flat (floor 0, left window) starts dark and lights up when she gets home
rep('        win_mat = M_WARM_WIN if (is_sofia or (floor + widx) % 2 == 0) else M_TEAL_DARK\n',
    '        win_mat = M_WARM_WIN if (is_sofia or (floor + widx) % 2 == 0) else M_TEAL_DARK\n'
    '        if floor == 0 and widx == 0:\n            win_mat = M_MARTA_WIN\n')

# Rooftop string lights start OFF (switched on by Pau)
rep('M_WARM_LAMP, bevel=0.03, parent=bldg_root)\n', 'M_BULB, bevel=0.03, parent=bldg_root)\n')

story = open(os.path.join(HERE, "v3_story.py")).read()
out = os.path.join(HERE, "build_flick_v3.py")
open(out, "w").write(head + "\n" + story)
print("wrote", out)
