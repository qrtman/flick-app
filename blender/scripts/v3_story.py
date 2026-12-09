# =========================================================================
# FLICK v3 — "In this town, everybody uses Flick. Including me."
# Story, characters, animation and cameras. Appended to the scene setup
# (sections 1-6 of build_flick_scene.py) by make_v3.py.
#
# Timeline @ 20 fps, 600 frames = 30 s  (captions are burned in later by ffmpeg)
#   C1   1-60   Wide push-in on the courtyard           "In this town..."
#   C2  61-140  Marta taps a key card, front door opens  "...everybody uses Flick."
#   C3 141-220  Jordi scans a bottle -> yellow bin lid   "Plastic? Yellow bin."
#   C4 221-280  Pau switches on the rooftop lights      "Rooftop lights? From the app."
#   C5 281-334  Sofia walks her e-bike home              "Including me."
#   C6 335-385  Close-up: one tap on the NFC pillar      "One tap."
#   C7 386-500  Door slides, bike parked, she walks out  "Bike Room B: parked & charging"
#   C8 501-600  Crane-up finale, everyone waves          "flick — one tap, whole building"
#
# Animation rules used (walk-cycle references: contact/down/passing/up poses,
# stride locked to travel speed so feet don't slide; BACK/EXPO easing for snap):
#   * Root travel is LINEAR during walks; step length == distance per step.
#   * Anticipation before every action, overshoot on pops, holds after hits.
# =========================================================================

FPS = 20


# -------------------------------------------------------------------------
# 7. R6 CHARACTERS
# -------------------------------------------------------------------------
def build_roblox_char(name, loc, rot_z_deg, shirt_mat, pants_mat, skin_mat=M_SKIN_LIGHT, scale=0.86,
                      phone_hand=None, screen_mat=None, backpack=False):
    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)
    root.location = loc
    root.rotation_euler = (0, 0, math.radians(rot_z_deg))
    root.scale = (scale, scale, scale)

    body = bpy.data.objects.new(f"{name}_Body", None)
    bpy.context.collection.objects.link(body)
    body.parent = root

    legs = []
    for side, lx in [("L", -0.16), ("R", 0.16)]:
        leg = bpy.data.objects.new(f"{name}_Leg{side}", None)
        bpy.context.collection.objects.link(leg)
        leg.parent = body
        leg.location = (lx, 0, 0.72)
        add_box(f"{leg.name}_Mesh", (0.28, 0.28, 0.72), (0, 0, -0.36), pants_mat, bevel=0.035, parent=leg)
        legs.append(leg)

    add_box(f"{name}_Torso", (0.62, 0.32, 0.72), (0, 0, 1.08), shirt_mat, bevel=0.04, parent=body)

    arms = []
    for side, ax in [("L", -0.46), ("R", 0.46)]:
        arm = bpy.data.objects.new(f"{name}_Arm{side}", None)
        bpy.context.collection.objects.link(arm)
        arm.parent = body
        arm.location = (ax, 0, 1.38)
        add_box(f"{arm.name}_Sleeve", (0.24, 0.26, 0.42), (0, 0, -0.18), shirt_mat, bevel=0.03, parent=arm)
        add_box(f"{arm.name}_Hand", (0.22, 0.24, 0.28), (0, 0, -0.50), skin_mat, bevel=0.03, parent=arm)
        arms.append(arm)

    head = bpy.data.objects.new(f"{name}_HeadPivot", None)
    bpy.context.collection.objects.link(head)
    head.parent = body
    head.location = (0, 0, 1.66)
    add_cyl(f"{name}_Head", 0.24, 0.42, (0, 0, 0), skin_mat, verts=24, bevel=0.08, parent=head)
    add_box(f"{name}_EyeL", (0.045, 0.03, 0.07), (-0.085, 0.23, 0.03), M_EYE_BLACK, bevel=0.012, segs=1, parent=head)
    add_box(f"{name}_EyeR", (0.045, 0.03, 0.07), (0.085, 0.23, 0.03), M_EYE_BLACK, bevel=0.012, segs=1, parent=head)
    add_box(f"{name}_BrowL", (0.075, 0.025, 0.022), (-0.085, 0.232, 0.095), M_HAIR_DARK, bevel=0.006, segs=1, parent=head)
    add_box(f"{name}_BrowR", (0.075, 0.025, 0.022), (0.085, 0.232, 0.095), M_HAIR_DARK, bevel=0.006, segs=1, parent=head)
    add_box(f"{name}_SmileC", (0.11, 0.025, 0.024), (0, 0.232, -0.065), M_EYE_BLACK, bevel=0.008, segs=1, parent=head)
    add_box(f"{name}_SmileL", (0.035, 0.025, 0.024), (-0.062, 0.228, -0.052), M_EYE_BLACK, bevel=0.006, segs=1, rot=(0, math.radians(-25), 0), parent=head)
    add_box(f"{name}_SmileR", (0.035, 0.025, 0.024), (0.062, 0.228, -0.052), M_EYE_BLACK, bevel=0.006, segs=1, rot=(0, math.radians(25), 0), parent=head)
    add_box(f"{name}_HairTop", (0.48, 0.48, 0.14), (0, -0.02, 0.19), M_HAIR_DARK, bevel=0.05, parent=head)
    add_box(f"{name}_HairBack", (0.46, 0.14, 0.34), (0, -0.22, 0.04), M_HAIR_DARK, bevel=0.04, parent=head)

    if backpack:
        add_box(f"{name}_Backpack", (0.44, 0.18, 0.50), (0, -0.24, 1.08), M_AMBER_HANDLE, bevel=0.04, parent=body)

    if phone_hand:
        arm = arms[0] if phone_hand == "left" else arms[1]
        holder = bpy.data.objects.new(f"{name}_Phone", None)
        bpy.context.collection.objects.link(holder)
        holder.parent = arm
        holder.location = (0, 0.11, -0.68)
        holder.rotation_euler = (math.radians(82), 0, 0)
        add_box(f"{name}_PhoneBody", (0.17, 0.026, 0.34), (0, 0, 0), M_SLATE, bevel=0.015, parent=holder)
        add_box(f"{name}_PhoneScr", (0.14, 0.01, 0.29), (0, 0.014, 0), screen_mat or M_PHONE_SCREEN, bevel=0.006, segs=1, parent=holder)

    return {"root": root, "body": body, "leg_l": legs[0], "leg_r": legs[1],
            "arm_l": arms[0], "arm_r": arms[1], "head": head}


def facing(dx, dy):
    """Root Z rotation (deg) that makes an R6 character (face = +Y) look along (dx, dy)."""
    return math.degrees(math.atan2(-dx, dy))


ROOF_TOP = 0.12 + roof_z + 0.14
GROUND = 0.13

sofia = build_roblox_char("Sofia", (-0.52, -30.0, GROUND), 0, M_SHIRT_TEAL, M_PANTS_DARK, M_SKIN_LIGHT,
                          phone_hand="right", screen_mat=M_SCREEN_SOFIA, backpack=True)
marta = build_roblox_char("Marta", (1.6, -0.5, GROUND), 90, M_SHIRT_CORAL, M_PANTS_DENIM, M_SKIN_WARM)
add_box("Marta_KeyCard", (0.16, 0.03, 0.11), (0, 0.13, -0.62), M_CARD, bevel=0.01, segs=1, parent=marta["arm_r"])
jordi = build_roblox_char("Jordi", (1.75, -3.35, GROUND), 180, M_SHIRT_AMBER, M_PANTS_DENIM, M_SKIN_WARM,
                          phone_hand="left", screen_mat=M_SCREEN_JORDI)
bottle = add_cyl("Jordi_Bottle", 0.055, 0.26, (0, 0.10, -0.64), M_BOTTLE, verts=14, bevel=0.01, parent=jordi["arm_r"])
# Pau stands in the open, clear of the pergola beams (old version clipped his head through them).
pau = build_roblox_char("Pau", (0.6, 0.9, ROOF_TOP), 180, M_SHIRT_MINT, M_PANTS_DARK, M_SKIN_LIGHT,
                        phone_hand="right", screen_mat=M_SCREEN_PAU)
walker = build_roblox_char("Walker", (-10.0, -11.4, -0.18), -90, M_TEAL, M_PANTS_DENIM, M_SKIN_WARM)


def build_rolling_bike(name, frame_mat):
    """E-bike whose front faces local -Y, with spinning wheel pivots."""
    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)
    wheels = []
    for label, wy in [("Front", -0.52), ("Rear", 0.48)]:
        piv = bpy.data.objects.new(f"{name}_{label}Wheel", None)
        bpy.context.collection.objects.link(piv)
        piv.parent = root
        piv.location = (0, wy, 0.34)
        add_torus(f"{name}_{label}Tire", 0.30, 0.042, (0, 0, 0), M_TIRE, rot=(0, math.radians(90), 0), parent=piv)
        add_torus(f"{name}_{label}Rim", 0.24, 0.016, (0, 0, 0), M_ALUM, rot=(0, math.radians(90), 0), parent=piv)
        add_box(f"{name}_{label}Spoke1", (0.02, 0.46, 0.03), (0, 0, 0), M_ALUM, bevel=0.0, parent=piv)
        add_box(f"{name}_{label}Spoke2", (0.02, 0.03, 0.46), (0, 0, 0), M_ALUM, bevel=0.0, parent=piv)
        wheels.append(piv)
    add_box(f"{name}_DownTube", (0.07, 0.76, 0.11), (0, -0.08, 0.56), frame_mat, bevel=0.02, rot=(math.radians(34), 0, 0), parent=root)
    add_box(f"{name}_Battery", (0.085, 0.36, 0.125), (0, -0.10, 0.57), M_MINT_GLOW, bevel=0.015, rot=(math.radians(34), 0, 0), parent=root)
    add_box(f"{name}_TopTube", (0.055, 0.72, 0.06), (0, -0.02, 0.78), frame_mat, bevel=0.015, rot=(math.radians(-6), 0, 0), parent=root)
    add_box(f"{name}_SeatTube", (0.055, 0.06, 0.56), (0, 0.24, 0.62), frame_mat, bevel=0.015, rot=(math.radians(-14), 0, 0), parent=root)
    add_box(f"{name}_Fork", (0.11, 0.06, 0.64), (0, -0.42, 0.66), M_SLATE, bevel=0.012, rot=(math.radians(18), 0, 0), parent=root)
    add_box(f"{name}_Saddle", (0.16, 0.28, 0.06), (0, 0.28, 0.94), M_OAK, bevel=0.02, parent=root)
    add_cyl(f"{name}_Handlebar", 0.022, 0.62, (0, -0.34, 0.99), M_SLATE, verts=14, rot=(0, math.radians(90), 0), parent=root)
    add_cyl(f"{name}_Headlight", 0.036, 0.06, (0, -0.44, 0.88), M_WHITE_GLOW, verts=14, rot=(math.radians(90), 0, 0), parent=root)
    return root, wheels


bike, bike_wheels = build_rolling_bike("SofiaBike", M_EBIKE)
bike.rotation_euler = (0, 0, math.radians(180))   # front now faces +Y (towards the locker)
bike.location = (-0.97, -30.0, GROUND)

# ✓ confirmation badge that pops above the yellow bin
check = bpy.data.objects.new("CheckBadge", None)
bpy.context.collection.objects.link(check)
check.location = (1.75, -2.5, 2.3)
check.scale = (0.001, 0.001, 0.001)
add_cyl("CheckDisc", 0.24, 0.03, (0, 0.03, 0), M_WHITE_GLOW, verts=32, rot=(math.radians(90), 0, 0), bevel=0.0, parent=check)
add_box("CheckShort", (0.13, 0.03, 0.05), (-0.075, -0.01, -0.03), M_CHECK, bevel=0.0, rot=(0, math.radians(45), 0), parent=check)
add_box("CheckLong", (0.27, 0.03, 0.05), (0.05, -0.01, 0.02), M_CHECK, bevel=0.0, rot=(0, math.radians(-48), 0), parent=check)


# -------------------------------------------------------------------------
# 8. GOLDEN-HOUR LIGHTING
# -------------------------------------------------------------------------
def add_light(name, ltype, loc, rot, energy, color, size=None, angle=None):
    ldata = bpy.data.lights.new(name=name, type=ltype)
    ldata.energy = energy
    ldata.color = color
    if ltype == "AREA" and size is not None:
        ldata.size = size
    if ltype == "SUN" and angle is not None:
        ldata.angle = angle
    lobj = bpy.data.objects.new(name=name, object_data=ldata)
    bpy.context.collection.objects.link(lobj)
    lobj.location = loc
    lobj.rotation_euler = tuple(math.radians(a) for a in rot)
    return lobj


add_light("KeySun", "SUN", (10, -10, 10), (60, 10, 38), energy=3.7, color=(1.0, 0.88, 0.72), angle=math.radians(3.8))
add_light("SkyFill", "AREA", (-10, -8, 11), (52, 0, -48), energy=320, color=(0.78, 0.90, 1.0), size=10.0)
add_light("RimWarm", "AREA", (8, 9, 10), (125, 0, 140), energy=220, color=(1.0, 0.85, 0.68), size=7.0)
add_light("LockerInteriorLight", "POINT", (-1.3, -2.1, 2.0), (0, 0, 0), energy=44, color=(0.82, 1.0, 0.95))
roof_glow = add_light("RooftopGlow", "POINT", (-2.0, 0.5, ROOF_TOP + 1.1), (0, 0, 0), energy=0.0, color=(1.0, 0.82, 0.55))


# -------------------------------------------------------------------------
# 9. ANIMATION TOOLKIT
# -------------------------------------------------------------------------
def _shape_into(fcurves, data_path, frame, interp, easing, back):
    """Blender stores the curve shape on the keyframe that STARTS a segment.
    We want "move INTO this pose with <interp>", so set it on the previous key."""
    for fc in fcurves:
        if fc.data_path != data_path:
            continue
        kps = sorted(fc.keyframe_points, key=lambda k: k.co.x)
        for i, kp in enumerate(kps):
            if abs(kp.co.x - frame) < 0.01 and i > 0:
                prev = kps[i - 1]
                prev.interpolation = interp
                prev.easing = easing
                if interp == "BACK":
                    prev.back = back
                if interp == "BEZIER":
                    prev.handle_right_type = "AUTO_CLAMPED"
                    kp.handle_left_type = "AUTO_CLAMPED"


def key(obj, prop, frame, value=None, interp="BEZIER", easing="AUTO", back=1.4):
    """Key `prop` at `frame` (optionally setting `value` first); the move INTO it uses `interp`."""
    if value is not None:
        setattr(obj, prop, value)
    obj.keyframe_insert(prop, frame=frame)
    _shape_into(obj.animation_data.action.fcurves, prop, frame, interp, easing, back)


def rot(deg_xyz):
    return tuple(math.radians(a) for a in deg_xyz)


def node_key(mat, socket, frame, value, interp="BEZIER", easing="AUTO"):
    inp = mat.node_tree.nodes["Principled BSDF"].inputs[socket]
    inp.default_value = value
    inp.keyframe_insert("default_value", frame=frame)
    _shape_into(mat.node_tree.animation_data.action.fcurves, inp.path_from_id("default_value"),
                frame, interp, easing, 1.4)


def walk(ch, path, start_f, speed=0.055, step_len=0.52, swing=26, arms=("l", "r"), z_path=None):
    """Walk along `path` [(x, y), ...] at constant speed.

    Root travel is LINEAR and each half-step covers exactly step_len metres, so the
    planted foot doesn't slide.  Poses per step: contact (legs apart, body low),
    down (lowest), passing (legs together), up (highest).  Returns the end frame.
    """
    root = ch["root"]
    f = start_f
    pts = []
    for i, (x, y) in enumerate(path):
        if i:
            px, py = path[i - 1]
            f += math.hypot(x - px, y - py) / speed
        pts.append((round(f), x, y))
    end_f = pts[-1][0]

    for i, (fr, x, y) in enumerate(pts):
        z = z_path(y) if z_path else root.location.z
        key(root, "location", fr, (x, y, z), interp="LINEAR")
        if i + 1 < len(pts):
            nx, ny = pts[i + 1][1], pts[i + 1][2]
            key(root, "rotation_euler", fr + 3, rot((0, 0, facing(nx - x, ny - y))),
                interp="BACK", easing="EASE_OUT", back=1.0)
    if z_path:  # extra Z samples so ramps/steps follow the ground
        for (fa, xa, ya), (fb, xb, yb) in zip(pts, pts[1:]):
            for k in range(1, 8):
                t = k / 8.0
                fr = fa + (fb - fa) * t
                yy = ya + (yb - ya) * t
                key(root, "location", round(fr), (xa + (xb - xa) * t, yy, z_path(yy)), interp="LINEAR")

    frames_per_step = max(5, round(step_len / speed))
    phase = 1
    fr = start_f
    while fr < end_f:
        a = swing * phase
        key(ch["leg_l"], "rotation_euler", fr, rot((a, 0, 0)))
        key(ch["leg_r"], "rotation_euler", fr, rot((-a, 0, 0)))
        if "r" in arms:
            key(ch["arm_r"], "rotation_euler", fr, rot((a * 0.8, 0, 0)))
        if "l" in arms:
            key(ch["arm_l"], "rotation_euler", fr, rot((-a * 0.8, 0, 0)))
        # contact (0) -> down (low) -> passing -> up (high)
        q = frames_per_step / 4.0
        key(ch["body"], "location", fr, (0, 0, 0.0))
        key(ch["body"], "location", round(fr + q), (0, 0, -0.035))
        key(ch["body"], "location", round(fr + 2.5 * q), (0, 0, 0.06))
        key(ch["body"], "rotation_euler", fr, rot((4, 3 * phase, 0)))
        fr += frames_per_step
        phase *= -1
    for part in ("leg_l", "leg_r") + tuple("arm_" + s for s in arms):
        key(ch[part], "rotation_euler", end_f + 2, rot((0, 0, 0)))
    key(ch["body"], "location", end_f + 2, (0, 0, 0))
    key(ch["body"], "rotation_euler", end_f + 2, rot((0, 0, 0)))
    return end_f


def idle_breath(ch, f0, f1, period=24, amp=0.012):
    fr, up = f0, True
    while fr <= f1:
        key(ch["body"], "location", fr, (0, 0, amp if up else 0.0), interp="SINE", easing="EASE_IN_OUT")
        fr += period // 2
        up = not up


def wave(arm, f0, f1, side=1, up=155, raise_arm=True):
    """Raise arm with anticipation + overshoot, then wag it side to side."""
    key(arm, "rotation_euler", f0)                     # hold whatever pose it is in
    if raise_arm:
        key(arm, "rotation_euler", f0 + 2, rot((-12, 0, 0)), interp="EXPO", easing="EASE_OUT")
        key(arm, "rotation_euler", f0 + 7, rot((up, 0, 18 * side)), interp="BACK", easing="EASE_OUT")
    fr, s = f0 + (12 if raise_arm else 5), -1
    while fr < f1 - 6:
        key(arm, "rotation_euler", fr, rot((up, 0, 28 * s * side)), interp="SINE", easing="EASE_IN_OUT")
        fr += 5
        s *= -1
    key(arm, "rotation_euler", f1, rot((0, 0, 0)), interp="BEZIER")


# -------------------------------------------------------------------------
# 10. CHOREOGRAPHY
# -------------------------------------------------------------------------
# ---- C2: MARTA — key card on the front door (f61-140) ------------------
idle_breath(marta, 1, 46)
end = walk(marta, [(1.6, -0.5), (-2.0, -0.5)], 48, speed=0.07)              # ~f99
key(marta["root"], "rotation_euler", end + 1, rot((0, 0, 90)))
key(marta["root"], "rotation_euler", end + 7, rot((0, 0, -20)), interp="BACK", easing="EASE_OUT")  # turn to door
key(marta["head"], "rotation_euler", end - 1, rot((0, 0, 0)))
key(marta["head"], "rotation_euler", end + 4, rot((0, 0, 25)), interp="EXPO", easing="EASE_OUT")   # head leads
key(marta["head"], "rotation_euler", end + 10, rot((0, 0, 0)))
ar = marta["arm_r"]
key(ar, "rotation_euler", 106, rot((0, 0, 0)))
key(ar, "rotation_euler", 109, rot((-14, 0, 0)), interp="EXPO", easing="EASE_OUT")          # anticipation
key(ar, "rotation_euler", 113, rot((88, 0, -18)), interp="BACK", easing="EASE_OUT")         # card to reader
key(ar, "rotation_euler", 124, rot((88, 0, -18)))                                            # hold on the hit
key(ar, "rotation_euler", 130, rot((0, 0, 0)))
node_key(M_DOOR_NFC, "Emission Strength", 112, 2.0)
node_key(M_DOOR_NFC, "Emission Strength", 115, 14.0, interp="EXPO", easing="EASE_OUT")      # reader flashes
node_key(M_DOOR_NFC, "Emission Strength", 128, 4.0)
key(main_door_glass, "location", 117, interp="BEZIER")
key(main_door_glass, "location", 131, (main_door_glass.location.x - 1.15, main_door_glass.location.y, main_door_glass.location.z),
    interp="BACK", easing="EASE_OUT", back=0.8)
key(marta["root"], "rotation_euler", 129, rot((0, 0, -20)))
end = walk(marta, [(-2.0, -0.5), (-2.6, 0.55)], 130, speed=0.06, arms=("l",))
key(marta["root"], "scale", 1, interp="CONSTANT")
key(marta["root"], "scale", end + 1, (0.001, 0.001, 0.001), interp="CONSTANT")               # she's inside
key(main_door_glass, "location", 170, interp="BEZIER")
key(main_door_glass, "location", 182, (main_door_glass.location.x + 1.15, main_door_glass.location.y, main_door_glass.location.z))
# Her flat lights up a moment later (visible in the finale)
node_key(M_MARTA_WIN, "Emission Strength", 1, 0.0, interp="CONSTANT")
node_key(M_MARTA_WIN, "Emission Strength", 175, 0.0)
node_key(M_MARTA_WIN, "Emission Strength", 181, 2.4, interp="EXPO", easing="EASE_OUT")
node_key(M_MARTA_WIN, "Base Color", 1, (*hex_rgb("#0A3840"), 1.0), interp="CONSTANT")
node_key(M_MARTA_WIN, "Base Color", 177, (*hex_rgb("#FFE4B5"), 1.0), interp="CONSTANT")

# ---- C3: JORDI — scan bottle, yellow lid flips, ✓ (f141-220) ------------
idle_breath(jordi, 1, 140)
al, ar, hd = jordi["arm_l"], jordi["arm_r"], jordi["head"]
key(al, "rotation_euler", 1, rot((68, 0, 12)))                     # phone up
key(ar, "rotation_euler", 1, rot((40, 0, 0)))                      # bottle low
key(hd, "rotation_euler", 1, rot((14, 0, 0)))                      # looking at phone
key(ar, "rotation_euler", 148, rot((40, 0, 0)))
key(ar, "rotation_euler", 151, rot((30, 0, 0)), interp="EXPO", easing="EASE_OUT")        # anticipation
key(ar, "rotation_euler", 156, rot((70, 0, 14)), interp="BACK", easing="EASE_OUT")       # bottle in front of camera
key(ar, "rotation_euler", 166, rot((70, 0, 14)))
node_key(M_SCREEN_JORDI, "Emission", 157, (*hex_rgb("#22C9B2"), 1.0), interp="CONSTANT")
node_key(M_SCREEN_JORDI, "Emission", 159, (*hex_rgb("#FFD23F"), 1.0), interp="CONSTANT")  # screen says: YELLOW
node_key(M_SCREEN_JORDI, "Emission Strength", 158, 2.4)
node_key(M_SCREEN_JORDI, "Emission Strength", 160, 7.0, interp="EXPO", easing="EASE_OUT")
key(hd, "rotation_euler", 160, rot((14, 0, 0)))
key(hd, "rotation_euler", 164, rot((0, 0, 30)), interp="EXPO", easing="EASE_OUT")         # glance at the bins
jr = jordi["root"]
key(jr, "rotation_euler", 165, rot((0, 0, 180)))
key(jr, "rotation_euler", 173, rot((0, 0, 360)), interp="BACK", easing="EASE_OUT", back=1.1)  # turn to bins
key(hd, "rotation_euler", 170, rot((0, 0, 0)))
key(al, "rotation_euler", 166, rot((68, 0, 12)))
key(al, "rotation_euler", 172, rot((10, 0, 0)))
key(yellow_lid, "rotation_euler", 172, rot((0, 0, 0)))
key(yellow_lid, "rotation_euler", 177, rot((-78, 0, 0)), interp="BACK", easing="EASE_OUT")  # lid pops open
key(yellow_lid, "rotation_euler", 190, rot((-78, 0, 0)))
key(yellow_lid, "rotation_euler", 196, rot((0, 0, 0)), interp="BOUNCE", easing="EASE_OUT")  # slams with a bounce
key(ar, "rotation_euler", 174, rot((70, 0, 14)))
key(ar, "rotation_euler", 182, rot((128, 0, 0)), interp="BACK", easing="EASE_OUT")         # over the bin
key(ar, "rotation_euler", 188, rot((128, 0, 0)))
key(ar, "rotation_euler", 194, rot((15, 0, 0)))
key(bottle, "scale", 185, (1, 1, 1))
key(bottle, "scale", 189, (0.001, 0.001, 0.001), interp="EXPO", easing="EASE_IN")         # dropped in
key(check, "scale", 193, (0.001, 0.001, 0.001))
key(check, "scale", 201, (1.0, 1.0, 1.0), interp="BACK", easing="EASE_OUT", back=2.2)      # ✓ pops
key(jr, "rotation_euler", 200, rot((0, 0, 360)))
key(jr, "rotation_euler", 208, rot((0, 0, 540)), interp="BACK", easing="EASE_OUT", back=1.1)  # back to camera
key(ar, "rotation_euler", 206, rot((15, 0, 0)))
key(ar, "rotation_euler", 211, rot((105, 0, -20)), interp="BACK", easing="EASE_OUT")       # thumbs-up pose
key(ar, "rotation_euler", 222, rot((105, 0, -20)))
key(ar, "rotation_euler", 230, rot((0, 0, 0)))
key(jordi["body"], "location", 208, (0, 0, 0))
key(jordi["body"], "location", 212, (0, 0, 0.12), interp="QUAD", easing="EASE_OUT")        # little hop
key(jordi["body"], "location", 216, (0, 0, 0), interp="BOUNCE", easing="EASE_OUT")

# ---- C4: PAU — rooftop lights from the app (f221-280) -------------------
idle_breath(pau, 1, 230)
ar, al, hd = pau["arm_r"], pau["arm_l"], pau["head"]
key(ar, "rotation_euler", 1, rot((62, 0, 0)))
key(hd, "rotation_euler", 1, rot((16, 0, 0)))
key(ar, "rotation_euler", 234, rot((62, 0, 0)))
key(ar, "rotation_euler", 236, rot((54, 0, 0)), interp="EXPO", easing="EASE_OUT")
key(ar, "rotation_euler", 239, rot((70, 0, 0)), interp="BACK", easing="EASE_OUT")           # tap
node_key(M_BULB, "Emission Strength", 1, 0.0, interp="CONSTANT")
node_key(M_BULB, "Emission Strength", 240, 0.0)
node_key(M_BULB, "Emission Strength", 246, 9.0, interp="BACK", easing="EASE_OUT")           # lights pop on
key(roof_glow.data, "energy", 1, 0.0, interp="CONSTANT")
key(roof_glow.data, "energy", 240, 0.0)
key(roof_glow.data, "energy", 246, 260.0, interp="EXPO", easing="EASE_OUT")
key(hd, "rotation_euler", 242, rot((16, 0, 0)))
key(hd, "rotation_euler", 247, rot((-10, 0, 20)), interp="EXPO", easing="EASE_OUT")         # looks up at the lights
key(hd, "rotation_euler", 258, rot((0, 0, 0)))
key(al, "rotation_euler", 246, rot((0, 0, 0)))
key(al, "rotation_euler", 252, rot((150, 0, 25)), interp="BACK", easing="EASE_OUT")          # "ta-da!"
key(ar, "rotation_euler", 246, rot((70, 0, 0)))
key(ar, "rotation_euler", 252, rot((150, 0, -25)), interp="BACK", easing="EASE_OUT")
key(al, "rotation_euler", 266, rot((150, 0, 25)))
key(al, "rotation_euler", 274, rot((0, 0, 0)))
wave(ar, 258, 330, side=-1, up=150, raise_arm=False)

# ---- C5-C7: SOFIA — "Including me." -------------------------------------
sr, sb = sofia["root"], sofia
for obj in (sr, bike):  # hidden far away until her scene
    key(obj, "location", 1, interp="CONSTANT")


def ground_z(y):
    """Road -> curb ramp -> courtyard -> locker plinth."""
    if y < -5.85:
        return -0.15
    if y < -5.10:
        return -0.15 + (y + 5.85) / 0.75 * 0.28
    if y < -3.45:
        return GROUND
    if y < -3.25:
        return GROUND + (y + 3.45) / 0.20 * 0.12
    return GROUND + 0.12


def bike_z(y):
    return ground_z(y) + (0.06 if y > -3.25 else 0.0)   # rides up onto the bay rail


BIKE_BEHIND = 0.45  # bike centre trails her by this much (handlebar at her left hand)
key(sr, "location", 280, (-0.52, -6.9, ground_z(-6.9)), interp="CONSTANT")
key(bike, "location", 280, (-0.97, -6.9 - BIKE_BEHIND, bike_z(-6.9 - BIKE_BEHIND)), interp="CONSTANT")
key(sr, "rotation_euler", 280, rot((0, 0, 0)))
key(sb["arm_l"], "rotation_euler", 280, rot((12, 0, 14)))      # left hand on the handlebar
key(sb["arm_r"], "rotation_euler", 280, rot((48, 0, 0)))       # phone ready in the right hand
end = walk(sofia, [(-0.52, -6.9), (-0.52, -4.0)], 281, speed=0.055, arms=(), z_path=ground_z)   # ~f334


def roll_bike(f0, f1, y0, y1):
    for fr in range(f0, f1 + 1, 2):
        t = (fr - f0) / max(1, (f1 - f0))
        y = y0 + (y1 - y0) * t
        key(bike, "location", fr, (-0.97, y, bike_z(y)), interp="LINEAR")
    spin = (y1 - y0) / 0.30        # rolling forward = +X rotation for this wheel orientation
    for w in bike_wheels:
        key(w, "rotation_euler", f0, interp="LINEAR")
        key(w, "rotation_euler", f1, rot((math.degrees(w.rotation_euler.x + spin), 0, 0)), interp="LINEAR")


roll_bike(281, end, -6.9 - BIKE_BEHIND, -4.0 - BIKE_BEHIND)

# C6: the tap — anticipation, snap, hold, ring burst, LED amber -> mint
key(sr, "rotation_euler", end + 1, rot((0, 0, 0)))
key(sr, "rotation_euler", end + 6, rot((0, 0, -14)), interp="BACK", easing="EASE_OUT")
key(sb["head"], "rotation_euler", end, rot((0, 0, 0)))
key(sb["head"], "rotation_euler", end + 4, rot((-6, 0, -22)), interp="EXPO", easing="EASE_OUT")   # eyes on the pillar
ar = sb["arm_r"]
key(ar, "rotation_euler", 340, rot((48, 0, 0)))
key(ar, "rotation_euler", 344, rot((30, 0, 0)), interp="EXPO", easing="EASE_OUT")          # anticipation
key(ar, "rotation_euler", 348, rot((96, 0, -16)), interp="BACK", easing="EASE_OUT", back=1.8)  # TAP
key(ar, "rotation_euler", 362, rot((96, 0, -16)))                                           # hold
key(ar, "rotation_euler", 370, rot((40, 0, 0)))
for idx, ring in enumerate(nfc_rings):
    sf = 348 + idx * 4
    key(ring, "scale", 1, (0.01, 0.01, 0.01), interp="CONSTANT")
    key(ring, "scale", sf, (0.01, 0.01, 0.01), interp="EXPO", easing="EASE_OUT")
    key(ring, "scale", sf + 14, (1.8 + idx * 0.5, 1.8 + idx * 0.5, 1.0), interp="EXPO", easing="EASE_OUT")
    key(ring, "scale", sf + 20, (0.01, 0.01, 0.01), interp="EXPO", easing="EASE_IN")
node_key(M_STATUS_LED, "Base Color", 1, (*hex_rgb("#FFB020"), 1.0), interp="CONSTANT")
node_key(M_STATUS_LED, "Emission", 1, (*hex_rgb("#FFB020"), 1.0), interp="CONSTANT")
node_key(M_STATUS_LED, "Base Color", 352, (*hex_rgb("#36F1D8"), 1.0), interp="CONSTANT")
node_key(M_STATUS_LED, "Emission", 352, (*hex_rgb("#36F1D8"), 1.0), interp="CONSTANT")
node_key(M_SCREEN_SOFIA, "Emission Strength", 347, 2.4)
node_key(M_SCREEN_SOFIA, "Emission Strength", 350, 9.0, interp="EXPO", easing="EASE_OUT")
node_key(M_SCREEN_SOFIA, "Emission Strength", 362, 2.4)
key(sb["head"], "rotation_euler", 354, rot((-6, 0, -22)))
key(sb["head"], "rotation_euler", 358, rot((6, 0, -8)), interp="BACK", easing="EASE_OUT")       # happy nod
key(sb["head"], "rotation_euler", 364, rot((0, 0, 0)))

# C7: door slides, she rolls the bike into bay 05, walks back out
key(door_root, "location", 1, (0, 0, 0), interp="CONSTANT")
key(door_root, "location", 388, (0, 0, 0))
key(door_root, "location", 404, (-1.62, 0, 0), interp="BACK", easing="EASE_OUT", back=0.9)
key(sr, "rotation_euler", 400, rot((0, 0, -14)))
key(sr, "rotation_euler", 405, rot((0, 0, 0)))
key(ar, "rotation_euler", 402, rot((40, 0, 0)))
key(ar, "rotation_euler", 406, rot((14, 0, -10)))      # both hands on the bike
end = walk(sofia, [(-0.52, -4.0), (-0.52, -1.75)], 406, speed=0.055, arms=(), z_path=ground_z)   # ~f447
roll_bike(406, end, -4.0 - BIKE_BEHIND, -1.75 - BIKE_BEHIND)
key(sb["arm_l"], "rotation_euler", end + 1, rot((12, 0, 14)))
key(sb["arm_l"], "rotation_euler", end + 5, rot((0, 0, 0)))
key(ar, "rotation_euler", end + 5, rot((0, 0, 0)))
key(sr, "rotation_euler", end + 2, rot((0, 0, 0)))
key(sr, "rotation_euler", end + 9, rot((0, 0, 180)), interp="BACK", easing="EASE_OUT")         # turn around
out_start = end + 10
end = walk(sofia, [(-0.52, -1.75), (-0.52, -4.3)], out_start, speed=0.07, z_path=ground_z)
key(door_root, "location", end, (-1.62, 0, 0))
key(door_root, "location", end + 14, (0, 0, 0), interp="BACK", easing="EASE_OUT", back=0.9)   # closes behind her
node_key(M_STATUS_LED, "Base Color", end + 15, (*hex_rgb("#FFB020"), 1.0), interp="CONSTANT")
node_key(M_STATUS_LED, "Emission", end + 15, (*hex_rgb("#FFB020"), 1.0), interp="CONSTANT")   # locked again
idle_breath(sofia, end + 3, 500)

# ---- C8: finale — everyone waves (f501-600) ------------------------------
wave(sb["arm_r"], 506, 575, side=-1)
key(sb["body"], "location", 506, (0, 0, 0))
key(sb["body"], "location", 510, (0, 0, 0.14), interp="QUAD", easing="EASE_OUT")
key(sb["body"], "location", 515, (0, 0, 0), interp="BOUNCE", easing="EASE_OUT")
wave(jordi["arm_l"], 515, 590, side=1)
wave(pau["arm_l"], 520, 598, side=1)

# Far-side boulevard walker for life in the wides
walk(walker, [(-10.0, -11.4), (9.5, -11.4)], 1, speed=0.0326, step_len=0.5)

# -------------------------------------------------------------------------
# 11. CAMERAS (hard cuts on timeline markers)
# -------------------------------------------------------------------------
def make_shot_cam(name, start_f, end_f, loc_a, loc_b, tgt_a, tgt_b, lens=32.0, fstop=5.6, ease="SINE"):
    tgt = bpy.data.objects.new(f"{name}_Target", None)
    bpy.context.collection.objects.link(tgt)
    key(tgt, "location", start_f, tgt_a, interp=ease, easing="EASE_IN_OUT")
    key(tgt, "location", end_f, tgt_b, interp=ease, easing="EASE_IN_OUT")
    cdata = bpy.data.cameras.new(name)
    cdata.lens = lens
    cdata.dof.use_dof = True
    cdata.dof.focus_object = tgt
    cdata.dof.aperture_fstop = fstop
    cobj = bpy.data.objects.new(name, cdata)
    bpy.context.collection.objects.link(cobj)
    key(cobj, "location", start_f, loc_a, interp=ease, easing="EASE_IN_OUT")
    key(cobj, "location", end_f, loc_b, interp=ease, easing="EASE_IN_OUT")
    tr = cobj.constraints.new(type="TRACK_TO")
    tr.target = tgt
    tr.track_axis = "TRACK_NEGATIVE_Z"
    tr.up_axis = "UP_Y"
    scene.timeline_markers.new(name, frame=start_f).camera = cobj
    return cobj


c1 = make_shot_cam("C1_Town", 1, 60, (-9.5, -13.5, 5.6), (-6.8, -11.2, 4.3), (-0.4, -0.8, 2.4), (-0.8, -1.6, 1.8), lens=30)
make_shot_cam("C2_Marta", 61, 140, (-5.3, -0.3, 1.6), (-5.0, -0.3, 1.55), (-1.4, -0.5, 1.0), (-2.2, -0.15, 1.05), lens=30)
make_shot_cam("C3_Jordi", 141, 220, (2.5, -6.6, 1.75), (2.4, -6.3, 1.7), (1.85, -3.0, 1.5), (1.85, -2.9, 1.6), lens=32)
make_shot_cam("C4_Pau", 221, 280, (1.7, -4.9, 8.3), (1.3, -4.4, 8.0), (-0.9, 0.6, 7.3), (-0.6, 0.6, 7.35), lens=30)
make_shot_cam("C5_Sofia", 281, 334, (1.1, -3.6, 1.45), (1.2, -3.5, 1.45), (-0.65, -6.6, 1.05), (-0.65, -4.1, 1.1), lens=26, ease="LINEAR")
make_shot_cam("C6_Tap", 335, 385, (1.25, -4.75, 1.62), (1.05, -4.55, 1.58), (-0.05, -3.5, 1.38), (0.0, -3.4, 1.42), lens=40, fstop=4.0)
make_shot_cam("C7_Park", 386, 500, (1.6, -7.0, 2.1), (1.3, -6.6, 2.0), (-0.9, -2.8, 1.15), (-0.8, -3.1, 1.1), lens=30)
make_shot_cam("C8_Finale", 501, 600, (0.6, -7.4, 1.7), (7.5, -15.5, 8.5), (-0.6, -4.0, 1.3), (-0.3, 0.2, 3.8), lens=30)
scene.camera = c1

bpy.ops.wm.save_as_mainfile(filepath=BLEND_PATH)
print("Saved v3:", BLEND_PATH)
