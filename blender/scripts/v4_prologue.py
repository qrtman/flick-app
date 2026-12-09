# =========================================================================
# FLICK v4 (1 minute) — prologue + outro around the v3 story.
#   0-22 s   PROLOGUE  "Last spring, my e-bike slept outside."
#            Sofia proposes a bike room on Flick Improve, neighbours vote
#            ("huss huss huss" when they lock in), tracker -> Done, locker pops up.
#   22-52 s  v3 story shifted by +440 frames ("In this town, everybody uses Flick...")
#   52-60 s  OUTRO     next vote: rooftop garden, end card.
# Appended after v3_story.py (whose save line is stripped by make_v4.py).
# =========================================================================
OFFSET = 440
scene.frame_end = 1200


def shift_all(offset):
    for act in bpy.data.actions:
        for fc in act.fcurves:
            for kp in fc.keyframe_points:
                kp.co.x += offset
                kp.handle_left.x += offset
                kp.handle_right.x += offset
            fc.update()
    for m in scene.timeline_markers:
        m.frame += offset


shift_all(OFFSET)

FONT_B = bpy.data.fonts.load("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")


def add_text(name, body, loc, size, mat, parent=None, rot_deg=(90, 0, 0), extrude=0.008):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = body
    cu.font = FONT_B
    cu.size = size
    cu.align_x = "CENTER"
    cu.align_y = "CENTER"
    cu.extrude = extrude
    ob = bpy.data.objects.new(name, cu)
    bpy.context.collection.objects.link(ob)
    ob.data.materials.append(mat)
    if parent:
        ob.parent = parent
    ob.location = loc
    ob.rotation_euler = rot(rot_deg)
    return ob


def empty(name, loc=(0, 0, 0)):
    e = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(e)
    e.location = loc
    return e


def show_between(obj, f_on, f_off=None, full=(1, 1, 1)):
    """Hard on/off via scale (CONSTANT)."""
    tiny = (0.001, 0.001, 0.001)
    key(obj, "scale", 1, tiny, interp="CONSTANT")
    key(obj, "scale", f_on, full, interp="CONSTANT")
    if f_off:
        key(obj, "scale", f_off, tiny, interp="CONSTANT")


def pop(obj, f_in, f_out=None, back=1.8):
    """TikTok-style pop: overshoot in, quick shrink out."""
    tiny = (0.001, 0.001, 0.001)
    key(obj, "scale", 1, tiny, interp="CONSTANT")
    key(obj, "scale", f_in, tiny, interp="CONSTANT")
    key(obj, "scale", f_in + 7, (1, 1, 1), interp="BACK", easing="EASE_OUT", back=back)
    if f_out:
        key(obj, "scale", f_out, (1, 1, 1))
        key(obj, "scale", f_out + 6, tiny, interp="EXPO", easing="EASE_IN")


def face(name):
    return {k: bpy.data.objects[f"{name}_{k}"] for k in ("BrowL", "BrowR", "EyeL", "EyeR")}


def expression(name, f, mood, ramp=3):
    """mood: neutral | locked (brows down-in, eyes squint) | worried (brows up-in)."""
    fc = face(name)
    tilt, bz, eye = {"neutral": (0, 0.095, 1.0), "locked": (24, 0.078, 0.5), "worried": (-20, 0.11, 1.1)}[mood]
    for side, sgn in (("L", 1), ("R", -1)):
        key(fc[f"Brow{side}"], "location", f - ramp)
        key(fc[f"Brow{side}"], "rotation_euler", f - ramp)
        key(fc[f"Eye{side}"], "scale", f - ramp)
        fc[f"Brow{side}"].location.z = bz
        key(fc[f"Brow{side}"], "location", f, interp="EXPO", easing="EASE_OUT")
        key(fc[f"Brow{side}"], "rotation_euler", f, rot((0, sgn * tilt, 0)), interp="EXPO", easing="EASE_OUT")
        key(fc[f"Eye{side}"], "scale", f, (1, 1, eye), interp="EXPO", easing="EASE_OUT")


def hustle_type(arm, f0, f1, base=70):
    """Fast thumb-typing jitter while locked in."""
    fr, up = f0, True
    while fr < f1:
        key(arm, "rotation_euler", fr, rot((base + (5 if up else -3), 0, 0)), interp="SINE", easing="EASE_IN_OUT")
        fr += 2
        up = not up


def plus_one(name, loc, f, cam):
    t = add_text(name, "▲ +1", loc, 0.30, M_MINT_GLOW, rot_deg=(0, 0, 0), extrude=0.02)
    tr = t.constraints.new("TRACK_TO")
    tr.target = cam
    tr.track_axis = "TRACK_Z"
    tr.up_axis = "UP_Y"
    pop(t, f, f + 16, back=2.4)
    key(t, "location", f, loc)
    key(t, "location", f + 22, (loc[0], loc[1], loc[2] + 0.45), interp="QUAD", easing="EASE_OUT")
    return t


# ---------------------------------------------------------------- the empty courtyard
# Locker (and everything parented to it) does not exist until it is built in P4.
key(locker_root, "scale", 1, (0.001, 0.001, 0.001), interp="CONSTANT")
key(locker_root, "scale", 352, (1, 1, 0.001), interp="CONSTANT")
key(locker_root, "scale", 368, (1, 1, 1), interp="BACK", easing="EASE_OUT", back=1.7)
lil = bpy.data.objects["LockerInteriorLight"].data
key(lil, "energy", 1, 0.0, interp="CONSTANT")
key(lil, "energy", 366, 0.0)
key(lil, "energy", 378, 44.0, interp="EXPO", easing="EASE_OUT")

# Sofia's bike chained to the tree, Sofia beside it
BIKE_P = (-4.05, -2.35, GROUND)
key(bike, "location", 1, BIKE_P, interp="CONSTANT")
key(bike, "location", 440, BIKE_P, interp="CONSTANT")
key(bike, "rotation_euler", 1, rot((0, 0, 0)), interp="CONSTANT")
key(bike, "rotation_euler", 441, rot((0, 0, 180)), interp="CONSTANT")
M_CHAIN = make_pbr("Chain", hex_rgb("#C8CDD3"), roughness=0.3, metallic=0.9)
chain = empty("PrologueChain")
for i in range(7):
    add_torus(f"ChainLink{i}", 0.045, 0.012, (-4.42 + i * 0.065, -2.02, 0.62 - abs(i - 3) * 0.02), M_CHAIN,
              rot=(0, math.radians(90 if i % 2 else 0), 0), parent=chain)
add_box("ChainPadlock", (0.09, 0.05, 0.11), (-3.98, -2.02, 0.55), M_AMBER_HANDLE, bevel=0.012, parent=chain)
show_between(chain, 1, 441)

S_POS = (-3.45, -3.25, GROUND)
sr = sofia["root"]
key(sr, "location", 1, S_POS, interp="CONSTANT")
key(sr, "location", 440, S_POS, interp="CONSTANT")
key(sr, "rotation_euler", 1, rot((0, 0, 198)))
idle_breath(sofia, 1, 110)
hd, ar = sofia["head"], sofia["arm_r"]

# P1 (1-70): looks back at her chained bike, worried, sighs
expression("Sofia", 1, "neutral", ramp=0)
key(hd, "rotation_euler", 8, rot((0, 0, 0)))
key(hd, "rotation_euler", 16, rot((-4, 0, -55)), interp="EXPO", easing="EASE_OUT")
expression("Sofia", 20, "worried")
key(hd, "rotation_euler", 38, rot((-4, 0, -55)))
key(hd, "rotation_euler", 46, rot((10, 0, 0)), interp="BACK", easing="EASE_OUT")
key(sofia["body"], "rotation_euler", 44, rot((0, 0, 0)))
key(sofia["body"], "rotation_euler", 50, rot((8, 0, 0)), interp="QUAD", easing="EASE_OUT")       # sigh / slump
key(sofia["body"], "rotation_euler", 60, rot((0, 0, 0)), interp="BACK", easing="EASE_OUT")
key(ar, "rotation_euler", 1, rot((0, 0, 0)))
key(ar, "rotation_euler", 58, rot((0, 0, 0)))
key(ar, "rotation_euler", 61, rot((-10, 0, 0)), interp="EXPO", easing="EASE_OUT")
key(ar, "rotation_euler", 67, rot((70, 0, 0)), interp="BACK", easing="EASE_OUT")                 # phone up

# P2 (71-115): LOCKED IN — huss huss huss — types the proposal, posts it
expression("Sofia", 74, "locked")
key(hd, "rotation_euler", 70, rot((10, 0, 0)))
key(hd, "rotation_euler", 74, rot((18, 0, 0)), interp="EXPO", easing="EASE_OUT")
hustle_type(ar, 76, 104)
key(ar, "rotation_euler", 106, rot((66, 0, 0)))
key(ar, "rotation_euler", 109, rot((58, 0, 0)), interp="EXPO", easing="EASE_OUT")
key(ar, "rotation_euler", 112, rot((80, 0, 0)), interp="BACK", easing="EASE_OUT", back=2.0)     # POST
node_key(M_SCREEN_SOFIA, "Emission Strength", 110, 2.4)
node_key(M_SCREEN_SOFIA, "Emission Strength", 112, 10.0, interp="EXPO", easing="EASE_OUT")
node_key(M_SCREEN_SOFIA, "Emission Strength", 124, 2.4)
expression("Sofia", 116, "neutral")

# P2b (116-170): the proposal card pops up over the empty spot; Sofia turns to look
key(sr, "rotation_euler", 124, rot((0, 0, 198)))
key(sr, "rotation_euler", 132, rot((0, 0, 250)), interp="BACK", easing="EASE_OUT")
key(hd, "rotation_euler", 124, rot((10, 0, 0)))
key(hd, "rotation_euler", 130, rot((-14, 0, 0)), interp="EXPO", easing="EASE_OUT")               # looks up at it
key(ar, "rotation_euler", 128, rot((80, 0, 0)))
key(ar, "rotation_euler", 136, rot((30, 0, 0)))

# ---------------------------------------------------------------- Flick Improve card
card = empty("ImproveCard", (-1.2, -2.2, 3.7))
card.rotation_euler = rot((0, 0, 24))
add_box("CardPanel", (2.9, 0.06, 1.75), (0, 0, 0), M_SLATE, bevel=0.06, parent=card)
add_box("CardAccent", (2.9, 0.07, 0.08), (0, 0, 0.84), M_MINT_GLOW, bevel=0.0, parent=card)
add_text("CardTitle", "FLICK IMPROVE · PROPOSAL", (0, -0.05, 0.6), 0.14, M_MINT_GLOW, parent=card)
add_text("CardWhat", "Secure bike room", (0, -0.05, 0.3), 0.30, M_WHITE_GLOW, parent=card)
counts = [("1", 120, 295), ("12", 295, 301), ("27", 301, 307), ("41", 307, None)]
for txt, f_on, f_off in counts:
    t = add_text(f"CardVotes{txt}", f"▲ {txt} votes", (0, -0.05, -0.07), 0.28, M_MINT_GLOW, parent=card)
    show_between(t, f_on, f_off)
STEPS = [("SUGGESTED", 120), ("VOTING", 171), ("UNDER REVIEW", 318), ("APPROVED", 334), ("IN PROGRESS", 350), ("DONE ✓", 398)]
for i, (label, f_on) in enumerate(STEPS):
    x = -1.0 + i * 0.4
    add_cyl(f"StepDot{i}", 0.085, 0.03, (x, -0.04, -0.4), M_TEAL_DARK, verts=24, rot=(math.radians(90), 0, 0), parent=card)
    lit = add_cyl(f"StepLit{i}", 0.1, 0.03, (x, -0.07, -0.4), M_MINT_GLOW, verts=24, rot=(math.radians(90), 0, 0), parent=card)
    pop(lit, f_on, back=2.6)
    if i:
        add_box(f"StepBar{i}", (0.3, 0.02, 0.025), (x - 0.2, -0.035, -0.4), M_TEAL_DARK, bevel=0.0, parent=card)
    lab = add_text(f"StepLabel{i}", label, (0, -0.05, -0.66), 0.17, M_WHITE_GLOW, parent=card)
    nxt = STEPS[i + 1][1] if i + 1 < len(STEPS) else None
    show_between(lab, f_on, nxt)
pop(card, 120, 426, back=1.5)

# ---------------------------------------------------------------- P3 vote montage (171-290)
cam_m = make_shot_cam("P3a_MartaVote", 171, 210, (-0.35, -1.3, 1.45), (-0.2, -1.2, 1.42), (1.6, -0.5, 1.35), (1.6, -0.5, 1.4), lens=35)
cam_j = make_shot_cam("P3b_JordiVote", 211, 250, (1.75, -5.5, 1.6), (1.75, -5.3, 1.58), (1.75, -3.35, 1.45), (1.75, -3.35, 1.5), lens=38)
cam_p = make_shot_cam("P3c_PauVote", 251, 290, (1.05, -2.3, ROOF_TOP + 1.55), (0.95, -2.1, ROOF_TOP + 1.5), (0.6, 0.9, ROOF_TOP + 1.3), (0.6, 0.9, ROOF_TOP + 1.35), lens=35)

voters = [  # (char, name, phone arm, base arm pose at OFFSET, lock-in frame, tap frame, camera)
    (marta, "Marta", "arm_l", (0, 0, 0), 177, 194, cam_m),
    (jordi, "Jordi", "arm_l", (68, 0, 12), 216, 232, cam_j),
    (pau, "Pau", "arm_r", (62, 0, 0), 255, 271, cam_p),
]
for ch, nm, arm_name, base, f_lock, f_tap, cam in voters:
    arm = ch[arm_name]
    idle_breath(ch, 1, f_lock - 6)
    expression(nm, 1, "neutral", ramp=0)
    key(arm, "rotation_euler", 1, rot(base))
    key(arm, "rotation_euler", f_lock - 5, rot(base))
    key(arm, "rotation_euler", f_lock, rot((70, 0, 0)), interp="BACK", easing="EASE_OUT")
    key(ch["head"], "rotation_euler", 1, rot((0, 0, 0)))
    key(ch["head"], "rotation_euler", f_lock - 4, rot((0, 0, 0)))
    key(ch["head"], "rotation_euler", f_lock, rot((18, 0, 0)), interp="EXPO", easing="EASE_OUT")
    expression(nm, f_lock, "locked")
    hustle_type(arm, f_lock + 2, f_tap - 4)
    key(arm, "rotation_euler", f_tap - 3, rot((58, 0, 0)), interp="EXPO", easing="EASE_OUT")
    key(arm, "rotation_euler", f_tap, rot((82, 0, 0)), interp="BACK", easing="EASE_OUT", back=2.0)   # UPVOTE
    expression(nm, f_tap + 4, "neutral")
    key(ch["head"], "rotation_euler", f_tap + 6, rot((-6, 0, 0)), interp="BACK", easing="EASE_OUT")
    key(ch["body"], "location", f_tap + 2, (0, 0, 0))
    key(ch["body"], "location", f_tap + 6, (0, 0, 0.12), interp="QUAD", easing="EASE_OUT")          # happy hop
    key(ch["body"], "location", f_tap + 11, (0, 0, 0), interp="BOUNCE", easing="EASE_OUT")
    loc = ch["root"].location
    plus_one(f"PlusOne_{nm}", (loc.x, loc.y, loc.z + 1.95), f_tap + 1, cam)
    # settle back into the pose the main story starts from
    key(arm, "rotation_euler", f_tap + 14, rot((82, 0, 0)))
    key(arm, "rotation_euler", f_tap + 24, rot(base))
    key(arm, "rotation_euler", OFFSET, rot(base))
    key(ch["head"], "rotation_euler", f_tap + 24, rot((0, 0, 0)))
    key(ch["head"], "rotation_euler", OFFSET, rot((0, 0, 0)))
    idle_breath(ch, f_tap + 14, OFFSET - 4)
# Jordi / Pau look down at their phones at the start of the main story
key(jordi["head"], "rotation_euler", OFFSET + 1, rot((14, 0, 0)), interp="CONSTANT")
key(pau["head"], "rotation_euler", OFFSET + 1, rot((16, 0, 0)), interp="CONSTANT")

# P4 (291-440): votes count up, tracker runs, the locker pops out of the ground; Sofia cheers
key(sr, "rotation_euler", 300, rot((0, 0, 250)))
key(sr, "rotation_euler", 308, rot((0, 0, 215)), interp="BACK", easing="EASE_OUT")
key(hd, "rotation_euler", 300, rot((-14, 0, 0)))
key(hd, "rotation_euler", 370, rot((-8, 0, 0)))
for arm_n, side in (("arm_l", 1), ("arm_r", -1)):
    a = sofia[arm_n]
    key(a, "rotation_euler", 372, rot((30 if arm_n == "arm_r" else 0, 0, 0)))
    key(a, "rotation_euler", 375, rot((-12, 0, 0)), interp="EXPO", easing="EASE_OUT")
    key(a, "rotation_euler", 381, rot((160, 0, 22 * side)), interp="BACK", easing="EASE_OUT")    # YES!
    key(a, "rotation_euler", 420, rot((160, 0, 22 * side)))
    key(a, "rotation_euler", 432, rot((0, 0, 0)))
key(sofia["body"], "location", 374, (0, 0, 0))
key(sofia["body"], "location", 380, (0, 0, 0.18), interp="QUAD", easing="EASE_OUT")
key(sofia["body"], "location", 388, (0, 0, 0), interp="BOUNCE", easing="EASE_OUT")
key(sofia["body"], "location", 400, (0, 0, 0))
key(sofia["body"], "location", 405, (0, 0, 0.14), interp="QUAD", easing="EASE_OUT")
key(sofia["body"], "location", 412, (0, 0, 0), interp="BOUNCE", easing="EASE_OUT")

# hold Sofia's pose until the hard cut into the main story (no drift while P4 is on screen)
for obj, prop in ((sr, "rotation_euler"), (hd, "rotation_euler"), (ar, "rotation_euler"), (sofia["arm_l"], "rotation_euler")):
    key(obj, prop, 436)
    key(obj, prop, 440)
key(sr, "rotation_euler", 436, rot((0, 0, 215)))
key(sr, "rotation_euler", 440, rot((0, 0, 215)))
key(hd, "rotation_euler", 436, rot((-8, 0, 0)))
key(hd, "rotation_euler", 440, rot((-8, 0, 0)))
key(ar, "rotation_euler", 440, rot((0, 0, 0)))
key(sofia["arm_l"], "rotation_euler", 440, rot((0, 0, 0)))

make_shot_cam("P1_NoBikeRoom", 1, 70, (-1.4, -9.6, 3.0), (-1.9, -8.6, 2.5), (-2.6, -2.6, 1.1), (-3.2, -2.9, 1.0), lens=30)
make_shot_cam("P2_LockedIn", 71, 115, (-2.5, -5.4, 1.5), (-2.62, -5.1, 1.48), (-3.45, -3.25, 1.3), (-3.45, -3.25, 1.32), lens=40, fstop=3.2)
make_shot_cam("P2b_Card", 116, 170, (1.0, -8.2, 2.3), (0.6, -7.6, 2.2), (-1.8, -2.6, 2.4), (-1.6, -2.4, 2.6), lens=26)
make_shot_cam("P4_Built", 291, 440, (2.7, -8.6, 3.0), (2.0, -7.6, 2.7), (-1.3, -2.3, 2.5), (-1.3, -2.3, 2.2), lens=28)

# ---------------------------------------------------------------- OUTRO (1041-1200): next vote
cam_o = make_shot_cam("C9_NextVote", 1041, 1200, (3.4, -9.4, 8.4), (2.4, -7.8, 8.1), (0.2, 0.2, 8.0), (0.1, 0.2, 8.1), lens=30)
card2 = empty("NextVoteCard", (-1.6, -0.6, 8.9))
tr = card2.constraints.new("TRACK_TO")
tr.target = cam_o
tr.track_axis = "TRACK_NEGATIVE_Y"
tr.up_axis = "UP_Z"
add_box("Card2Panel", (2.6, 0.06, 1.3), (0, 0, 0), M_SLATE, bevel=0.06, parent=card2)
add_box("Card2Accent", (2.6, 0.07, 0.08), (0, 0, 0.62), M_MINT_GLOW, bevel=0.0, parent=card2)
add_text("Card2Title", "NEXT VOTE", (0, -0.05, 0.38), 0.15, M_MINT_GLOW, parent=card2)
add_text("Card2What", "Rooftop garden", (0, -0.05, 0.08), 0.30, M_WHITE_GLOW, parent=card2)
for txt, f_on, f_off in [("26", 1050, 1082), ("27", 1082, None)]:
    t = add_text(f"Card2Votes{txt}", f"▲ {txt} votes", (0, -0.05, -0.32), 0.26, M_MINT_GLOW, parent=card2)
    show_between(t, f_on, f_off)
pop(card2, 1050, back=1.5)
# Pau locks in one more time and upvotes
idle_breath(pau, OFFSET + 600, 1060)
expression("Pau", 1066, "locked")
key(pau["arm_r"], "rotation_euler", 1040, rot((0, 0, 0)))
key(pau["arm_r"], "rotation_euler", 1046, rot((0, 0, 0)))
key(pau["arm_r"], "rotation_euler", 1054, rot((70, 0, 0)), interp="BACK", easing="EASE_OUT")
key(pau["head"], "rotation_euler", 1050, rot((0, 0, 0)))
key(pau["head"], "rotation_euler", 1056, rot((18, 0, 0)), interp="EXPO", easing="EASE_OUT")
hustle_type(pau["arm_r"], 1058, 1076)
key(pau["arm_r"], "rotation_euler", 1078, rot((58, 0, 0)))
key(pau["arm_r"], "rotation_euler", 1081, rot((84, 0, 0)), interp="BACK", easing="EASE_OUT", back=2.0)
expression("Pau", 1085, "neutral")
key(pau["head"], "rotation_euler", 1088, rot((-8, 0, 0)), interp="BACK", easing="EASE_OUT")
plus_one("PlusOne_Pau2", (0.6, 0.9, ROOF_TOP + 1.95), 1082, cam_o)
wave(pau["arm_l"], 1092, 1195, side=1)

scene.camera = bpy.data.objects["P1_NoBikeRoom"]
bpy.ops.wm.save_as_mainfile(filepath=BLEND_PATH)
print("Saved v4:", BLEND_PATH)
