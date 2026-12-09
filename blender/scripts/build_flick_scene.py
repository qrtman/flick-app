import bpy
import math
import os

BLENDER_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(BLENDER_DIR, "scenes")
os.makedirs(OUT_DIR, exist_ok=True)
BLEND_PATH = os.path.join(OUT_DIR, "flick-scene.blend")
BOARD_DIR = os.path.join(BLENDER_DIR, "storyboards", "storyboard-v2")
os.makedirs(BOARD_DIR, exist_ok=True)

# -------------------------------------------------------------------------
# 1. RESET SCENE & CONFIGURE LEAN 10 FPS (30 SECONDS = 300 FRAMES) EEVEE
# -------------------------------------------------------------------------
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE"
scene.render.resolution_x = 1280
scene.render.resolution_y = 720
scene.render.resolution_percentage = 100
scene.render.fps = 10
scene.frame_start = 1
scene.frame_end = 300

eevee = scene.eevee
eevee.taa_render_samples = 14
eevee.taa_samples = 14
eevee.use_gtao = True
eevee.gtao_distance = 0.65
eevee.gtao_factor = 1.15
eevee.use_bloom = True
eevee.bloom_threshold = 0.85
eevee.bloom_intensity = 0.16
eevee.bloom_radius = 4.6
eevee.use_ssr = True
eevee.use_ssr_refraction = False
eevee.shadow_cube_size = "512"
eevee.shadow_cascade_size = "1024"
eevee.use_soft_shadows = True

scene.view_settings.view_transform = "Filmic"
scene.view_settings.look = "Medium High Contrast"
scene.view_settings.exposure = 0.12


def hex_rgb(h):
    h = h.lstrip("#")
    vals = [int(h[i : i + 2], 16) / 255.0 for i in (0, 2, 4)]
    return tuple(v ** 2.2 for v in vals)


# Golden-Hour Mediterranean Sky Gradient
world = bpy.data.worlds.new("FlickGoldenSky")
scene.world = world
world.use_nodes = True
wnodes = world.node_tree.nodes
wlinks = world.node_tree.links
wnodes.clear()

w_out = wnodes.new("ShaderNodeOutputWorld")
w_bg = wnodes.new("ShaderNodeBackground")
w_bg.inputs["Strength"].default_value = 0.80

w_coord = wnodes.new("ShaderNodeTexCoord")
w_sep = wnodes.new("ShaderNodeSeparateXYZ")
w_ramp = wnodes.new("ShaderNodeValToRGB")
ramp = w_ramp.color_ramp
ramp.elements[0].position = 0.0
ramp.elements[0].color = (*hex_rgb("#F6C39B"), 1.0)
e_mid = ramp.elements.new(0.16)
e_mid.color = (*hex_rgb("#E8D6C3"), 1.0)
e_sky = ramp.elements.new(0.42)
e_sky.color = (*hex_rgb("#8AB9D6"), 1.0)
ramp.elements[-1].position = 0.85
ramp.elements[-1].color = (*hex_rgb("#497A9C"), 1.0)

wlinks.new(w_coord.outputs["Generated"], w_sep.inputs["Vector"])
wlinks.new(w_sep.outputs["Z"], w_ramp.inputs["Fac"])
wlinks.new(w_ramp.outputs["Color"], w_bg.inputs["Color"])
wlinks.new(w_bg.outputs["Background"], w_out.inputs["Surface"])


# -------------------------------------------------------------------------
# 2. MATERIALS
# -------------------------------------------------------------------------
def make_pbr(name, color, roughness=0.45, metallic=0.0, alpha=1.0, emission=None, emission_strength=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if alpha < 1.0:
        bsdf.inputs["Alpha"].default_value = alpha
        mat.blend_method = "BLEND"
        mat.shadow_method = "NONE"
    if emission is not None and emission_strength > 0:
        bsdf.inputs["Emission"].default_value = (*emission, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    return mat


M_TEAL = make_pbr("FlickTeal", hex_rgb("#0F525C"), roughness=0.34, metallic=0.22)
M_TEAL_DARK = make_pbr("FlickTealDark", hex_rgb("#0A3840"), roughness=0.38, metallic=0.30)
M_SLATE = make_pbr("SlateMetal", hex_rgb("#1B2635"), roughness=0.32, metallic=0.55)
M_ALUM = make_pbr("BrushedAlum", hex_rgb("#B8C4CE"), roughness=0.28, metallic=0.75)
M_OAK = make_pbr("WarmOak", hex_rgb("#C6925C"), roughness=0.58)
M_LIMESTONE = make_pbr("Limestone", hex_rgb("#DDD7CB"), roughness=0.76)
M_CONCRETE = make_pbr("Concrete", hex_rgb("#B8B5AE"), roughness=0.80)
M_STUCCO = make_pbr("Stucco", hex_rgb("#F2EFE8"), roughness=0.72)
M_GLASS = make_pbr("FrostedGlass", hex_rgb("#DDF1F4"), roughness=0.14, metallic=0.05, alpha=0.30)
M_TIRE = make_pbr("RubberTire", hex_rgb("#181C22"), roughness=0.75)
M_EBIKE = make_pbr("EBikeBlue", hex_rgb("#1E7A8C"), roughness=0.25, metallic=0.55)
M_LEAF = make_pbr("MedLeaf", hex_rgb("#3C7D52"), roughness=0.65)
M_LEAF_LIGHT = make_pbr("MedLeafLight", hex_rgb("#5EA16A"), roughness=0.62)
M_SOIL = make_pbr("Soil", hex_rgb("#5A4230"), roughness=0.90)
M_CURTAIN = make_pbr("CurtainLinen", hex_rgb("#EAE4D8"), roughness=0.85)

M_ASPHALT = make_pbr("Asphalt", hex_rgb("#363D47"), roughness=0.84)
M_BIKE_LANE = make_pbr("BikeLaneTerracotta", hex_rgb("#C86D51"), roughness=0.75)
M_ROAD_STRIPE = make_pbr("RoadStripe", hex_rgb("#EFECE6"), roughness=0.70)
M_SIDEWALK = make_pbr("Sidewalk", hex_rgb("#CEC8BD"), roughness=0.80)
M_NEIGHBOR_TERRA = make_pbr("NeighborTerra", hex_rgb("#D99B78"), roughness=0.76)
M_NEIGHBOR_SAND = make_pbr("NeighborSand", hex_rgb("#E5D2B5"), roughness=0.76)
M_NEIGHBOR_SAGE = make_pbr("NeighborSage", hex_rgb("#B6C4B4"), roughness=0.76)
M_NEIGHBOR_CREAM = make_pbr("NeighborCream", hex_rgb("#E9E2D4"), roughness=0.76)
M_CLOUD = make_pbr("CloudMat", hex_rgb("#FFF6EC"), roughness=0.92)
M_CAR_WHITE = make_pbr("CarWhite", hex_rgb("#EAECEF"), roughness=0.25, metallic=0.35)
M_CAR_TEAL = make_pbr("CarTeal", hex_rgb("#246A73"), roughness=0.25, metallic=0.35)

M_AMBER_GLOW = make_pbr("AmberGlow", hex_rgb("#F59E0B"), roughness=0.2, emission=hex_rgb("#FFB020"), emission_strength=3.2)
M_MINT_GLOW = make_pbr("MintGlow", hex_rgb("#2DD4BF"), roughness=0.2, emission=hex_rgb("#36F1D8"), emission_strength=4.5)
M_WARM_WIN = make_pbr("WarmWindow", hex_rgb("#FFE4B5"), roughness=0.15, emission=hex_rgb("#FFCF82"), emission_strength=2.2)
M_WARM_LAMP = make_pbr("WarmLamp", hex_rgb("#FFE6B3"), roughness=0.15, emission=hex_rgb("#FFD175"), emission_strength=5.0)
M_WHITE_GLOW = make_pbr("WhiteGlow", hex_rgb("#FFFFFF"), roughness=0.2, emission=(1.0, 1.0, 1.0), emission_strength=2.5)
M_PHONE_SCREEN = make_pbr("PhoneScreen", hex_rgb("#0F525C"), roughness=0.1, emission=hex_rgb("#22C9B2"), emission_strength=2.4)
M_AMBER_HANDLE = make_pbr("AmberMetal", hex_rgb("#E59315"), roughness=0.28, metallic=0.6)
M_STATUS_LED = make_pbr("StatusLED", hex_rgb("#F59E0B"), roughness=0.18, emission=hex_rgb("#FFB020"), emission_strength=4.2)

M_BIN_YELLOW = make_pbr("BinYellow", hex_rgb("#F2C94C"), roughness=0.40, metallic=0.05)
M_BIN_BLUE = make_pbr("BinBlue", hex_rgb("#2D9CDB"), roughness=0.40, metallic=0.05)
M_BIN_GREEN = make_pbr("BinGreen", hex_rgb("#27AE60"), roughness=0.40, metallic=0.05)
M_BIN_BROWN = make_pbr("BinBrown", hex_rgb("#8D5524"), roughness=0.45, metallic=0.05)

M_SKIN_LIGHT = make_pbr("SkinLight", hex_rgb("#F4C9A0"), roughness=0.55)
M_SKIN_WARM = make_pbr("SkinWarm", hex_rgb("#D8A072"), roughness=0.55)
M_SHIRT_TEAL = make_pbr("ShirtTeal", hex_rgb("#136B78"), roughness=0.65)
M_SHIRT_AMBER = make_pbr("ShirtAmber", hex_rgb("#E59315"), roughness=0.65)
M_SHIRT_MINT = make_pbr("ShirtMint", hex_rgb("#2EB89C"), roughness=0.65)
M_SHIRT_CORAL = make_pbr("ShirtCoral", hex_rgb("#D96B52"), roughness=0.65)
M_PANTS_DARK = make_pbr("PantsDark", hex_rgb("#222C3A"), roughness=0.72)
M_PANTS_DENIM = make_pbr("PantsDenim", hex_rgb("#355070"), roughness=0.72)
M_HAIR_DARK = make_pbr("HairDark", hex_rgb("#2A1E17"), roughness=0.62)
M_EYE_BLACK = make_pbr("EyeBlack", hex_rgb("#111418"), roughness=0.25)


# -------------------------------------------------------------------------
# 3. GEOMETRY HELPERS
# -------------------------------------------------------------------------
def add_box(name, size, loc, mat, bevel=0.025, segs=2, rot=(0, 0, 0), parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = size
    bpy.ops.object.transform_apply(scale=True)
    obj.data.materials.append(mat)
    if bevel > 0:
        mod = obj.modifiers.new("Bevel", "BEVEL")
        mod.width = bevel
        mod.segments = segs
        mod.limit_method = "ANGLE"
    for p in obj.data.polygons:
        p.use_smooth = True
    obj.data.use_auto_smooth = True
    if parent:
        obj.parent = parent
    return obj


def add_cyl(name, radius, depth, loc, mat, verts=22, rot=(0, 0, 0), bevel=0.01, parent=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=depth, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.data.materials.append(mat)
    if bevel > 0:
        mod = obj.modifiers.new("Bevel", "BEVEL")
        mod.width = bevel
        mod.segments = 2
        mod.limit_method = "ANGLE"
    for p in obj.data.polygons:
        p.use_smooth = True
    obj.data.use_auto_smooth = True
    if parent:
        obj.parent = parent
    return obj


def add_torus(name, major_r, minor_r, loc, mat, rot=(0, 0, 0), parent=None):
    bpy.ops.mesh.primitive_torus_add(
        major_radius=major_r,
        minor_radius=minor_r,
        major_segments=28,
        minor_segments=12,
        location=loc,
        rotation=rot,
    )
    obj = bpy.context.active_object
    obj.name = name
    obj.data.materials.append(mat)
    for p in obj.data.polygons:
        p.use_smooth = True
    if parent:
        obj.parent = parent
    return obj


# -------------------------------------------------------------------------
# 4. BARCELONA CITY NEIGHBORHOOD
# -------------------------------------------------------------------------
bpy.ops.mesh.primitive_plane_add(size=120, location=(0, 4, -0.22))
city_ground = bpy.context.active_object
city_ground.name = "CityGround"
city_ground.data.materials.append(M_SIDEWALK)

add_box("MainRoad", (68.0, 5.6, 0.06), (0, -8.2, -0.19), M_ASPHALT, bevel=0.0)
add_box("CrossRoad", (5.4, 48.0, 0.06), (10.8, 4.0, -0.19), M_ASPHALT, bevel=0.0)
add_box("BikeLane", (68.0, 1.35, 0.07), (0, -5.95, -0.18), M_BIKE_LANE, bevel=0.0)
add_box("BikeLaneLine", (68.0, 0.08, 0.075), (0, -6.62, -0.178), M_ROAD_STRIPE, bevel=0.0)
for rx in range(-24, 26, 4):
    add_box(f"Dash_{rx}", (1.9, 0.14, 0.075), (rx, -8.8, -0.178), M_ROAD_STRIPE, bevel=0.0)

add_box("CourtyardBase", (13.4, 9.2, 0.24), (-0.4, -0.5, -0.06), M_CONCRETE, bevel=0.04)
add_box("CourtyardPaving", (13.0, 8.8, 0.08), (-0.4, -0.5, 0.08), M_LIMESTONE, bevel=0.02)
for gx in range(-5, 5):
    for gy in range(-3, 2):
        add_box(f"Tile_{gx}_{gy}", (0.98, 0.98, 0.02), (gx * 1.06, -1.6 + gy * 1.06, 0.125), M_LIMESTONE, bevel=0.008, segs=1)

add_box("WallLeft", (0.28, 4.6, 0.48), (-6.8, -2.5, 0.34), M_STUCCO, bevel=0.02)
add_box("HedgeLeft", (0.48, 3.8, 0.44), (-6.4, -2.5, 0.34), M_LEAF, bevel=0.14, segs=3)
add_box("WallRight", (0.28, 3.2, 0.48), (5.8, -2.8, 0.34), M_STUCCO, bevel=0.02)
add_box("HedgeRight", (0.48, 2.6, 0.42), (5.45, -2.8, 0.34), M_LEAF_LIGHT, bevel=0.14, segs=3)

add_box("BenchSeat", (1.35, 0.42, 0.07), (4.65, -3.55, 0.50), M_OAK, bevel=0.015)
add_box("BenchLegL", (0.08, 0.36, 0.38), (4.10, -3.55, 0.31), M_SLATE, bevel=0.01)
add_box("BenchLegR", (0.08, 0.36, 0.38), (5.20, -3.55, 0.31), M_SLATE, bevel=0.01)


def build_tree(name, x, y, z=0.12, scale=1.0, with_planter=True):
    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)
    root.location = (x, y, z)
    root.scale = (scale, scale, scale)
    if with_planter:
        add_box(f"{name}_Planter", (1.35, 1.35, 0.42), (0, 0, 0.21), M_OAK, bevel=0.025, parent=root)
        add_box(f"{name}_Soil", (1.18, 1.18, 0.12), (0, 0, 0.38), M_SOIL, bevel=0.01, parent=root)
    add_cyl(f"{name}_Trunk", 0.08, 1.45, (0, 0, 1.03), M_OAK, verts=12, bevel=0.01, parent=root)
    add_box(f"{name}_Can1", (1.15, 1.15, 0.72), (0, 0, 1.93), M_LEAF, bevel=0.22, segs=3, parent=root)
    add_box(f"{name}_Can2", (0.78, 0.78, 0.56), (0.4, 0.3, 2.36), M_LEAF_LIGHT, bevel=0.18, segs=3, parent=root)
    add_box(f"{name}_Can3", (0.66, 0.66, 0.48), (-0.33, -0.2, 2.26), M_LEAF_LIGHT, bevel=0.16, segs=3, parent=root)


build_tree("TreeCourtyardL", -5.05, -2.25, 0.12, 1.0, with_planter=True)
build_tree("TreeStreetR", 7.2, -4.65, -0.18, 1.15, with_planter=True)
build_tree("TreeStreetL", -9.2, -4.65, -0.18, 1.18, with_planter=True)
build_tree("TreeBgLeft", -11.5, 4.2, -0.18, 1.35, with_planter=False)
build_tree("TreeBgRight", 13.0, 5.2, -0.18, 1.25, with_planter=False)


def build_lamp(name, x, y):
    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)
    root.location = (x, y, -0.18)
    add_cyl(f"{name}_Pole", 0.06, 3.8, (0, 0, 1.9), M_SLATE, verts=12, bevel=0.005, parent=root)
    add_box(f"{name}_Arm", (0.08, 0.65, 0.07), (0, -0.28, 3.78), M_SLATE, bevel=0.01, parent=root)
    add_box(f"{name}_Head", (0.24, 0.36, 0.07), (0, -0.52, 3.72), M_WARM_LAMP, bevel=0.015, parent=root)


build_lamp("Lamp_1", -6.5, -5.0)
build_lamp("Lamp_2", 5.8, -5.0)
build_lamp("Lamp_3", 14.2, -5.0)


def build_boxy_car(name, x, y, mat, rot_z=0.0):
    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)
    root.location = (x, y, -0.15)
    root.rotation_euler = (0, 0, math.radians(rot_z))
    add_box(f"{name}_Body", (2.6, 1.25, 0.62), (0, 0, 0.50), mat, bevel=0.10, segs=3, parent=root)
    add_box(f"{name}_Cabin", (1.45, 1.12, 0.55), (-0.12, 0, 0.98), M_GLASS, bevel=0.09, segs=2, parent=root)
    add_box(f"{name}_Roof", (1.35, 1.08, 0.07), (-0.12, 0, 1.26), mat, bevel=0.03, parent=root)
    add_box(f"{name}_HeadL", (0.06, 0.24, 0.14), (1.30, 0.42, 0.52), M_WARM_LAMP, bevel=0.01, parent=root)
    add_box(f"{name}_HeadR", (0.06, 0.24, 0.14), (1.30, -0.42, 0.52), M_WARM_LAMP, bevel=0.01, parent=root)
    for wx in [-0.78, 0.78]:
        for wy in [-0.60, 0.60]:
            add_cyl(f"{name}_W_{wx}_{wy}", 0.26, 0.16, (wx, wy, 0.26), M_TIRE, verts=16, rot=(math.radians(90), 0, 0), bevel=0.02, parent=root)


build_boxy_car("CityCar_1", -4.2, -9.8, M_CAR_WHITE, rot_z=0)
build_boxy_car("CityCar_2", 4.6, -9.8, M_CAR_TEAL, rot_z=180)


def build_neighbor(name, x, y, w, d, floors, mat):
    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)
    root.location = (x, y, -0.20)
    total_h = 1.6 + floors * 1.45
    add_box(f"{name}_Main", (w, d, total_h), (0, 0, total_h / 2.0), mat, bevel=0.06, parent=root)
    add_box(f"{name}_Roof", (w + 0.25, d + 0.25, 0.22), (0, 0, total_h + 0.11), M_SLATE, bevel=0.03, parent=root)
    cols = max(2, int(w // 2.4))
    for fl in range(floors):
        wz = 2.0 + fl * 1.45
        for c in range(cols):
            wx = -w / 2.0 + (c + 0.5) * (w / cols)
            lit = (fl + c + int(abs(x))) % 3 != 0
            wmat = M_WARM_WIN if lit else M_TEAL_DARK
            add_box(f"{name}_W_{fl}_{c}", (1.15, 0.12, 0.78), (wx, -d / 2.0 - 0.04, wz), wmat, bevel=0.015, segs=1, parent=root)
            add_box(f"{name}_Sill_{fl}_{c}", (1.28, 0.24, 0.08), (wx, -d / 2.0 - 0.10, wz - 0.42), M_LIMESTONE, bevel=0.01, segs=1, parent=root)


build_neighbor("Neighbor_Left1", -11.4, 2.2, 7.6, 5.2, 4, M_NEIGHBOR_TERRA)
build_neighbor("Neighbor_Left2", -19.2, 3.6, 7.2, 5.6, 5, M_NEIGHBOR_SAND)
build_neighbor("Neighbor_Right1", 17.6, 2.4, 7.8, 5.4, 4, M_NEIGHBOR_SAND)
build_neighbor("Neighbor_Right2", 18.2, -4.4, 6.8, 5.0, 3, M_NEIGHBOR_SAGE)
build_neighbor("Skyline_1", -14.0, 12.5, 9.2, 6.0, 5, M_NEIGHBOR_CREAM)
build_neighbor("Skyline_2", -3.0, 13.8, 10.5, 6.2, 6, M_NEIGHBOR_SAGE)
build_neighbor("Skyline_3", 8.5, 13.0, 9.5, 6.0, 5, M_NEIGHBOR_TERRA)
build_neighbor("Skyline_4", 20.5, 13.5, 9.0, 6.0, 6, M_NEIGHBOR_CREAM)

# Far-side buildings across the street (visible when Shot 2 faces Sofia!)
build_neighbor("AcrossStreet_1", -7.5, -17.5, 9.5, 5.5, 4, M_NEIGHBOR_SAND)
build_neighbor("AcrossStreet_2", 4.0, -17.5, 9.5, 5.5, 5, M_NEIGHBOR_TERRA)

for idx, (cx, cy, cz, cs) in enumerate([
    (-12.0, 22.0, 13.2, 1.35),
    (-2.0, 25.0, 14.8, 1.55),
    (11.0, 23.0, 13.6, 1.4),
    (21.0, 26.0, 15.2, 1.2),
]):
    cr = bpy.data.objects.new(f"Cloud_{idx}", None)
    bpy.context.collection.objects.link(cr)
    cr.location = (cx, cy, cz)
    cr.scale = (cs, cs, cs)
    add_box(f"Cloud_{idx}_A", (3.2, 1.4, 0.95), (0, 0, 0), M_CLOUD, bevel=0.38, segs=3, parent=cr)
    add_box(f"Cloud_{idx}_B", (1.9, 1.2, 1.15), (-0.7, 0.1, 0.45), M_CLOUD, bevel=0.40, segs=3, parent=cr)
    add_box(f"Cloud_{idx}_C", (1.6, 1.1, 0.92), (0.95, -0.1, 0.30), M_CLOUD, bevel=0.35, segs=3, parent=cr)


# -------------------------------------------------------------------------
# 5. HERO FLICK NFC BIKE LOCKER POD
# -------------------------------------------------------------------------
locker_root = bpy.data.objects.new("FlickBikeLocker", None)
bpy.context.collection.objects.link(locker_root)
locker_root.location = (-1.15, -2.15, 0.13)

add_box("LockerPlinth", (3.75, 2.45, 0.12), (0, 0, 0.06), M_SLATE, bevel=0.02, parent=locker_root)
add_box("LockerBack", (3.55, 0.14, 2.28), (0, 1.04, 1.24), M_TEAL, bevel=0.02, parent=locker_root)
add_box("LockerLeft", (0.14, 2.22, 2.28), (-1.71, 0, 1.24), M_TEAL, bevel=0.02, parent=locker_root)
add_box("LockerRight", (0.14, 2.22, 2.28), (1.71, 0, 1.24), M_TEAL, bevel=0.02, parent=locker_root)
add_box("LockerRoof", (3.85, 2.52, 0.16), (0, 0, 2.44), M_SLATE, bevel=0.03, parent=locker_root)
add_box("RoofAccentTrim", (3.68, 2.36, 0.04), (0, 0, 2.35), M_OAK, bevel=0.01, parent=locker_root)
add_box("InteriorCeilingLED", (2.6, 0.14, 0.03), (-0.25, 0.1, 2.31), M_WARM_WIN, bevel=0.005, parent=locker_root)

for i in range(8):
    add_box(f"OakSlat_{i}", (0.06, 0.14, 2.12), (1.81, -0.88 + i * 0.25, 1.24), M_OAK, bevel=0.012, segs=2, parent=locker_root)

add_box("InteriorBackOak", (2.95, 0.04, 1.95), (-0.2, 0.94, 1.24), M_OAK, bevel=0.01, parent=locker_root)
add_box("DoorTrackBottom", (3.1, 0.08, 0.03), (-0.15, -1.03, 0.14), M_ALUM, bevel=0.005, parent=locker_root)
add_box("DoorTrackTop", (3.1, 0.08, 0.04), (-0.15, -1.03, 2.33), M_ALUM, bevel=0.005, parent=locker_root)

door_root = bpy.data.objects.new("SlidingDoor", None)
bpy.context.collection.objects.link(door_root)
door_root.parent = locker_root
add_box("DoorGlass", (2.42, 0.04, 2.08), (-0.38, -1.03, 1.23), M_GLASS, bevel=0.005, parent=door_root)
add_box("DoorFrameL", (0.09, 0.08, 2.16), (-1.58, -1.03, 1.23), M_SLATE, bevel=0.012, parent=door_root)
add_box("DoorFrameR", (0.09, 0.08, 2.16), (0.82, -1.03, 1.23), M_SLATE, bevel=0.012, parent=door_root)
add_box("DoorFrameT", (2.48, 0.08, 0.08), (-0.38, -1.03, 2.27), M_SLATE, bevel=0.012, parent=door_root)
add_box("DoorFrameB", (2.48, 0.08, 0.08), (-0.38, -1.03, 0.19), M_SLATE, bevel=0.012, parent=door_root)
add_box("DoorHandle", (0.05, 0.10, 0.44), (0.68, -1.09, 1.22), M_AMBER_HANDLE, bevel=0.015, parent=door_root)

add_box("NfcPillar", (0.76, 0.24, 2.24), (1.28, -1.02, 1.24), M_SLATE, bevel=0.025, parent=locker_root)
add_box("NfcPadFrame", (0.38, 0.06, 0.38), (1.28, -1.15, 1.32), M_TEAL_DARK, bevel=0.02, parent=locker_root)
add_cyl("NfcRingInner", 0.11, 0.03, (1.28, -1.18, 1.32), M_MINT_GLOW, verts=28, rot=(math.radians(90), 0, 0), bevel=0.004, parent=locker_root)
add_cyl("NfcRingCore", 0.085, 0.036, (1.28, -1.182, 1.32), M_SLATE, verts=28, rot=(math.radians(90), 0, 0), bevel=0.004, parent=locker_root)
add_box("StatusLED", (0.48, 0.04, 0.065), (1.28, -1.15, 1.66), M_STATUS_LED, bevel=0.012, parent=locker_root)

nfc_rings = []
for idx in range(3):
    ring = add_torus(
        f"NfcPulseRing_{idx}",
        major_r=0.14,
        minor_r=0.012,
        loc=(1.28, -1.21 - idx * 0.015, 1.32),
        mat=M_MINT_GLOW,
        rot=(math.radians(90), 0, 0),
        parent=locker_root,
    )
    ring.scale = (0.01, 0.01, 0.01)
    nfc_rings.append(ring)


def build_ebike(name, x_offset, frame_mat):
    bike = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(bike)
    bike.parent = locker_root
    bike.location = (x_offset, 0.0, 0.13)
    add_box(f"{name}_Rail", (0.24, 1.65, 0.05), (0, 0.0, 0.025), M_ALUM, bevel=0.008, parent=bike)
    add_box(f"{name}_Charger", (0.34, 0.12, 0.48), (0, 0.84, 0.45), M_SLATE, bevel=0.02, parent=bike)
    add_box(f"{name}_ChargeLED", (0.18, 0.02, 0.04), (0, 0.77, 0.56), M_MINT_GLOW, bevel=0.005, parent=bike)
    for label, wy in [("Front", -0.52), ("Rear", 0.48)]:
        add_torus(f"{name}_{label}Tire", 0.30, 0.042, (0, wy, 0.34), M_TIRE, rot=(0, math.radians(90), 0), parent=bike)
        add_torus(f"{name}_{label}Rim", 0.24, 0.016, (0, wy, 0.34), M_ALUM, rot=(0, math.radians(90), 0), parent=bike)
        add_cyl(f"{name}_{label}Hub", 0.045, 0.10, (0, wy, 0.34), M_ALUM, verts=14, rot=(0, math.radians(90), 0), parent=bike)
    add_box(f"{name}_DownTube", (0.07, 0.76, 0.11), (0, -0.08, 0.56), frame_mat, bevel=0.02, rot=(math.radians(34), 0, 0), parent=bike)
    add_box(f"{name}_Battery", (0.085, 0.36, 0.125), (0, -0.10, 0.57), M_MINT_GLOW, bevel=0.015, rot=(math.radians(34), 0, 0), parent=bike)
    add_box(f"{name}_TopTube", (0.055, 0.72, 0.06), (0, -0.02, 0.78), frame_mat, bevel=0.015, rot=(math.radians(-6), 0, 0), parent=bike)
    add_box(f"{name}_SeatTube", (0.055, 0.06, 0.56), (0, 0.24, 0.62), frame_mat, bevel=0.015, rot=(math.radians(-14), 0, 0), parent=bike)
    add_box(f"{name}_ChainStay", (0.11, 0.46, 0.05), (0, 0.26, 0.35), frame_mat, bevel=0.01, parent=bike)
    add_box(f"{name}_Fork", (0.11, 0.06, 0.64), (0, -0.42, 0.66), M_SLATE, bevel=0.012, rot=(math.radians(18), 0, 0), parent=bike)
    add_box(f"{name}_Saddle", (0.16, 0.28, 0.06), (0, 0.28, 0.94), M_OAK, bevel=0.02, parent=bike)
    add_cyl(f"{name}_Handlebar", 0.022, 0.62, (0, -0.34, 0.99), M_SLATE, verts=14, rot=(0, math.radians(90), 0), parent=bike)
    add_cyl(f"{name}_GripL", 0.028, 0.13, (-0.26, -0.34, 0.99), M_OAK, verts=14, rot=(0, math.radians(90), 0), parent=bike)
    add_cyl(f"{name}_GripR", 0.028, 0.13, (0.26, -0.34, 0.99), M_OAK, verts=14, rot=(0, math.radians(90), 0), parent=bike)
    add_cyl(f"{name}_Headlight", 0.036, 0.06, (0, -0.44, 0.88), M_WHITE_GLOW, verts=14, rot=(math.radians(90), 0, 0), parent=bike)


build_ebike("EBike_Bay04", -0.82, M_EBIKE)
build_ebike("EBike_Bay05", 0.18, M_AMBER_HANDLE)


# -------------------------------------------------------------------------
# 6. SPANISH RECYCLING STATION & HERO BARCELONA BUILDING
# -------------------------------------------------------------------------
rec_root = bpy.data.objects.new("RecyclingStation", None)
bpy.context.collection.objects.link(rec_root)
rec_root.location = (2.65, -2.35, 0.13)
add_box("RecBase", (2.65, 1.15, 0.08), (0, 0, 0.04), M_SLATE, bevel=0.015, parent=rec_root)
add_box("RecBack", (2.60, 0.08, 1.12), (0, 0.50, 0.60), M_OAK, bevel=0.015, parent=rec_root)
add_box("RecRoof", (2.68, 1.12, 0.08), (0, 0.05, 1.18), M_SLATE, bevel=0.02, parent=rec_root)
for bname, bx, bmat in [
    ("Yellow", -0.90, M_BIN_YELLOW),
    ("Blue", -0.30, M_BIN_BLUE),
    ("Green", 0.30, M_BIN_GREEN),
    ("Brown", 0.90, M_BIN_BROWN),
]:
    add_box(f"Bin_{bname}", (0.48, 0.58, 0.82), (bx, -0.02, 0.49), bmat, bevel=0.04, parent=rec_root)
    add_box(f"BinLid_{bname}", (0.50, 0.60, 0.07), (bx, -0.02, 0.92), M_SLATE, bevel=0.02, parent=rec_root)
    add_box(f"BinSlot_{bname}", (0.28, 0.04, 0.09), (bx, -0.32, 0.72), M_SLATE, bevel=0.01, parent=rec_root)

bldg_root = bpy.data.objects.new("BarcelonaBuilding", None)
bpy.context.collection.objects.link(bldg_root)
bldg_root.location = (0.0, 1.65, 0.12)
add_box("BldgGround", (8.8, 3.1, 1.75), (0, 0, 0.88), M_CONCRETE, bevel=0.03, parent=bldg_root)
add_box("MainDoorFrame", (1.35, 0.18, 1.48), (-2.6, -1.55, 0.78), M_SLATE, bevel=0.02, parent=bldg_root)
add_box("MainDoorGlass", (1.12, 0.08, 1.32), (-2.6, -1.58, 0.78), M_GLASS, bevel=0.01, parent=bldg_root)
add_box("MainDoorNfc", (0.14, 0.05, 0.14), (-1.75, -1.60, 0.82), M_MINT_GLOW, bevel=0.01, parent=bldg_root)
add_box("GarageGate", (2.6, 0.14, 1.35), (2.2, -1.55, 0.72), M_SLATE, bevel=0.02, parent=bldg_root)

smart_curtain_l = None
smart_curtain_r = None
for floor in range(3):
    fz = 1.78 + floor * 1.48
    add_box(f"Floor_{floor}", (8.9, 3.2, 1.38), (0, 0, fz + 0.69), M_STUCCO, bevel=0.035, parent=bldg_root)
    add_box(f"FloorSlab_{floor}", (9.15, 3.45, 0.12), (0, -0.08, fz), M_LIMESTONE, bevel=0.02, parent=bldg_root)
    for widx, wx in enumerate([-2.7, 0.0, 2.7]):
        is_sofia = (floor == 1 and widx == 1)
        win_mat = M_WARM_WIN if (is_sofia or (floor + widx) % 2 == 0) else M_TEAL_DARK
        add_box(f"WinFrame_{floor}_{widx}", (1.88, 0.12, 0.98), (wx, -1.58, fz + 0.70), M_SLATE, bevel=0.02, parent=bldg_root)
        add_box(f"WinGlass_{floor}_{widx}", (1.68, 0.06, 0.82), (wx, -1.65, fz + 0.70), win_mat, bevel=0.01, parent=bldg_root)
        add_box(f"BalconyRail_{floor}_{widx}", (1.92, 0.04, 0.34), (wx, -1.86, fz + 0.25), M_GLASS, bevel=0.008, parent=bldg_root)
        add_box(f"BalconyCap_{floor}_{widx}", (1.94, 0.06, 0.04), (wx, -1.86, fz + 0.43), M_SLATE, bevel=0.01, parent=bldg_root)
        if is_sofia:
            smart_curtain_l = add_box("SmartCurtainL", (0.78, 0.04, 0.80), (wx - 0.42, -1.70, fz + 0.70), M_CURTAIN, bevel=0.01, parent=bldg_root)
            smart_curtain_r = add_box("SmartCurtainR", (0.78, 0.04, 0.80), (wx + 0.42, -1.70, fz + 0.70), M_CURTAIN, bevel=0.01, parent=bldg_root)

roof_z = 1.78 + 3 * 1.48
add_box("RoofDeck", (9.15, 3.45, 0.16), (0, -0.05, roof_z + 0.06), M_SLATE, bevel=0.03, parent=bldg_root)
add_box("RoofParapetF", (9.15, 0.10, 0.36), (0, -1.72, roof_z + 0.28), M_STUCCO, bevel=0.02, parent=bldg_root)
for px in [-3.4, -0.6]:
    for py in [-1.1, 0.8]:
        add_box(f"PergolaPost_{px}_{py}", (0.12, 0.12, 1.35), (px, py, roof_z + 0.78), M_SLATE, bevel=0.015, parent=bldg_root)
for b in range(7):
    add_box(f"PergolaBeam_{b}", (3.1, 0.12, 0.09), (-2.0, -1.05 + b * 0.31, roof_z + 1.46), M_OAK, bevel=0.015, parent=bldg_root)
for s in range(6):
    add_box(f"StringBulb_{s}", (0.09, 0.09, 0.09), (-3.2 + s * 0.48, -1.12, roof_z + 1.34), M_WARM_LAMP, bevel=0.03, parent=bldg_root)
add_box("RoofPlanter1", (2.2, 0.95, 0.34), (2.2, -0.35, roof_z + 0.28), M_OAK, bevel=0.02, parent=bldg_root)
add_box("RoofGreens1", (2.0, 0.76, 0.28), (2.2, -0.35, roof_z + 0.50), M_LEAF_LIGHT, bevel=0.08, parent=bldg_root)


# -------------------------------------------------------------------------
# 7. EXPRESSIVE ROBLOX R6 CHARACTERS (WITH SMILE, BROWS & Z-BOUNCE RIG)
# -------------------------------------------------------------------------
def build_roblox_char(name, loc, rot_z_deg, shirt_mat, pants_mat, skin_mat=M_SKIN_LIGHT, scale=0.88, phone_hand=None):
    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)
    root.location = loc
    root.rotation_euler = (0, 0, math.radians(rot_z_deg))
    root.scale = (scale, scale, scale)

    # Separate body bounce pivot (implements proper R6 stride Z-bobbing & torso sway!)
    body = bpy.data.objects.new(f"{name}_Body", None)
    bpy.context.collection.objects.link(body)
    body.parent = root

    leg_l = bpy.data.objects.new(f"{name}_LegL", None)
    leg_r = bpy.data.objects.new(f"{name}_LegR", None)
    for leg, lx in [(leg_l, -0.16), (leg_r, 0.16)]:
        bpy.context.collection.objects.link(leg)
        leg.parent = body
        leg.location = (lx, 0, 0.72)
        add_box(f"{leg.name}_Mesh", (0.28, 0.28, 0.72), (0, 0, -0.36), pants_mat, bevel=0.035, segs=2, parent=leg)

    add_box(f"{name}_Torso", (0.62, 0.32, 0.72), (0, 0, 1.08), shirt_mat, bevel=0.04, segs=2, parent=body)

    arm_l = bpy.data.objects.new(f"{name}_ArmL", None)
    arm_r = bpy.data.objects.new(f"{name}_ArmR", None)
    for arm, ax in [(arm_l, -0.46), (arm_r, 0.46)]:
        bpy.context.collection.objects.link(arm)
        arm.parent = body
        arm.location = (ax, 0, 1.38)
        add_box(f"{arm.name}_Sleeve", (0.24, 0.26, 0.42), (0, 0, -0.18), shirt_mat, bevel=0.03, segs=2, parent=arm)
        add_box(f"{arm.name}_Hand", (0.22, 0.24, 0.28), (0, 0, -0.50), skin_mat, bevel=0.03, segs=2, parent=arm)

    head = bpy.data.objects.new(f"{name}_HeadPivot", None)
    bpy.context.collection.objects.link(head)
    head.parent = body
    head.location = (0, 0, 1.66)
    add_cyl(f"{name}_Head", 0.24, 0.42, (0, 0, 0), skin_mat, verts=24, bevel=0.08, parent=head)
    # Expressive Roblox face facing +Y (eyes, brows, smile!)
    add_box(f"{name}_EyeL", (0.045, 0.03, 0.07), (-0.085, 0.23, 0.03), M_EYE_BLACK, bevel=0.012, segs=1, parent=head)
    add_box(f"{name}_EyeR", (0.045, 0.03, 0.07), (0.085, 0.23, 0.03), M_EYE_BLACK, bevel=0.012, segs=1, parent=head)
    add_box(f"{name}_BrowL", (0.075, 0.025, 0.022), (-0.085, 0.232, 0.095), M_HAIR_DARK, bevel=0.006, segs=1, parent=head)
    add_box(f"{name}_BrowR", (0.075, 0.025, 0.022), (0.085, 0.232, 0.095), M_HAIR_DARK, bevel=0.006, segs=1, parent=head)
    add_box(f"{name}_SmileC", (0.11, 0.025, 0.024), (0, 0.232, -0.065), M_EYE_BLACK, bevel=0.008, segs=1, parent=head)
    add_box(f"{name}_SmileL", (0.035, 0.025, 0.024), (-0.062, 0.228, -0.052), M_EYE_BLACK, bevel=0.006, segs=1, rot=(0, math.radians(-25), 0), parent=head)
    add_box(f"{name}_SmileR", (0.035, 0.025, 0.024), (0.062, 0.228, -0.052), M_EYE_BLACK, bevel=0.006, segs=1, rot=(0, math.radians(25), 0), parent=head)
    # Boxy stylized hair cap
    add_box(f"{name}_HairTop", (0.48, 0.48, 0.14), (0, -0.02, 0.19), M_HAIR_DARK, bevel=0.05, segs=2, parent=head)
    add_box(f"{name}_HairBack", (0.46, 0.14, 0.34), (0, -0.22, 0.04), M_HAIR_DARK, bevel=0.04, segs=2, parent=head)

    if phone_hand in ("left", "right"):
        add_box(f"{name}_Backpack", (0.44, 0.18, 0.50), (0, -0.24, 1.08), M_AMBER_HANDLE, bevel=0.04, segs=2, parent=body)
        target_arm = arm_l if phone_hand == "left" else arm_r
        p_holder = bpy.data.objects.new(f"{name}_PhoneHolder", None)
        bpy.context.collection.objects.link(p_holder)
        p_holder.parent = target_arm
        p_holder.location = (0, 0.11, -0.68)
        p_holder.rotation_euler = (math.radians(82), 0, 0)
        add_box(f"{name}_PhoneBody", (0.17, 0.026, 0.34), (0, 0, 0), M_SLATE, bevel=0.015, segs=2, parent=p_holder)
        add_box(f"{name}_PhoneScr", (0.14, 0.01, 0.29), (0, 0.014, 0), M_PHONE_SCREEN, bevel=0.006, segs=1, parent=p_holder)
        add_box(f"{name}_PhoneDot", (0.038, 0.008, 0.038), (0, 0.018, 0.045), M_AMBER_GLOW, bevel=0.008, segs=1, parent=p_holder)

    return {"root": root, "body": body, "leg_l": leg_l, "leg_r": leg_r, "arm_l": arm_l, "arm_r": arm_r, "head": head}


# Hero Sofia with glowing Flick phone in her LEFT hand (reaches straight to NFC reader!)
sofia = build_roblox_char("Sofia_R6", (2.6, -4.4, 0.13), 65, M_SHIRT_TEAL, M_PANTS_DARK, M_SKIN_LIGHT, 0.86, phone_hand="left")

# Neighbor sorting yellow bottle at Spanish bins
neighbor_rec = build_roblox_char("Neighbor_Recycle_R6", (2.2, -3.45, 0.13), 12, M_SHIRT_AMBER, M_PANTS_DENIM, M_SKIN_WARM, 0.85)
bottle_prop = add_cyl("YellowBottleProp", 0.05, 0.24, (0, 0.07, -0.66), M_BIN_YELLOW, verts=12, bevel=0.01, parent=neighbor_rec["arm_r"])

# Neighbor waving on rooftop terrace
neighbor_roof = build_roblox_char("Neighbor_Roof_R6", (-1.8, 1.35, 0.12 + roof_z + 0.14), 170, M_SHIRT_MINT, M_PANTS_DARK, M_SKIN_LIGHT, 0.85)

# Boulevard walker on the FAR sidewalk across the street (zero camera photobombing!)
neighbor_walk = build_roblox_char("Neighbor_Walk_R6", (-9.5, -11.4, -0.18), -90, M_SHIRT_CORAL, M_PANTS_DENIM, M_SKIN_WARM, 0.86)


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


# -------------------------------------------------------------------------
# 9. ANIMATION KEYFRAMES (300 FRAMES @ 10 FPS = 30 SECONDS!)
# -------------------------------------------------------------------------
def set_bezier(obj):
    if obj.animation_data and obj.animation_data.action:
        for fc in obj.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = "BEZIER"
                kp.handle_left_type = "AUTO_CLAMPED"
                kp.handle_right_type = "AUTO_CLAMPED"


def key_walk_cycle(char, start_f, end_f, step=6, swing_deg=30, include_left_arm=True):
    """R6 walk cycle with authentic Z-axis stride bounce & subtle torso roll."""
    phase = 1
    for f in range(start_f, end_f, step):
        ang = math.radians(swing_deg * phase)
        char["leg_l"].rotation_euler = (ang, 0, 0)
        char["leg_r"].rotation_euler = (-ang, 0, 0)
        char["arm_r"].rotation_euler = (ang * 0.75, 0, 0)
        char["leg_l"].keyframe_insert("rotation_euler", frame=f)
        char["leg_r"].keyframe_insert("rotation_euler", frame=f)
        char["arm_r"].keyframe_insert("rotation_euler", frame=f)
        if include_left_arm:
            char["arm_l"].rotation_euler = (-ang * 0.75, 0, 0)
            char["arm_l"].keyframe_insert("rotation_euler", frame=f)

        # Contact low at stride peak, passing high bounce halfway between!
        char["body"].location = (0, 0, 0.0)
        char["body"].rotation_euler = (0, math.radians(3.5 * phase), 0)
        char["body"].keyframe_insert("location", frame=f)
        char["body"].keyframe_insert("rotation_euler", frame=f)
        mid_f = f + step // 2
        if mid_f < end_f:
            char["body"].location = (0, 0, 0.075)
            char["body"].keyframe_insert("location", frame=mid_f)
        phase *= -1

    for part in ("leg_l", "leg_r", "arm_r"):
        char[part].rotation_euler = (0, 0, 0)
        char[part].keyframe_insert("rotation_euler", frame=end_f)
    if include_left_arm:
        char["arm_l"].rotation_euler = (0, 0, 0)
        char["arm_l"].keyframe_insert("rotation_euler", frame=end_f)
    char["body"].location = (0, 0, 0)
    char["body"].rotation_euler = (0, 0, 0)
    char["body"].keyframe_insert("location", frame=end_f)
    char["body"].keyframe_insert("rotation_euler", frame=end_f)


# --- SOFIA CHOREOGRAPHY ---
# Shot 1 & 2 (f1 -> f98): Walks from courtyard right to NFC pillar (stops at x=0.58, y=-3.72, facing pillar)
sr = sofia["root"]
sr.location = (2.8, -4.45, 0.13)
sr.rotation_euler = (0, 0, math.radians(65))
sr.keyframe_insert("location", frame=1)
sr.keyframe_insert("rotation_euler", frame=1)

# Pause briefly mid-walk facing camera in Shot 2 (f55 -> f95) walking smoothly up!
sr.location = (1.55, -4.15, 0.13)
sr.rotation_euler = (0, 0, math.radians(52))
sr.keyframe_insert("location", frame=52)
sr.keyframe_insert("rotation_euler", frame=52)

sr.location = (0.56, -3.70, 0.13)
sr.rotation_euler = (0, 0, math.radians(28))
sr.keyframe_insert("location", frame=98)
sr.keyframe_insert("rotation_euler", frame=98)
sr.keyframe_insert("location", frame=162)
sr.keyframe_insert("rotation_euler", frame=162)

# Shot 4 (f162 -> f205): Steps smoothly into open Bike Room B toward her e-bike!
sr.location = (-0.75, -3.45, 0.13)
sr.rotation_euler = (0, 0, math.radians(15))
sr.keyframe_insert("location", frame=204)
sr.keyframe_insert("rotation_euler", frame=204)
set_bezier(sr)

key_walk_cycle(sofia, 1, 98, step=6, swing_deg=30, include_left_arm=False)
key_walk_cycle(sofia, 162, 204, step=6, swing_deg=26, include_left_arm=True)

# Sofia holds her glowing Flick phone slightly forward while approaching (Shot 2!), then raises LEFT arm onto NFC reader (Shot 3!)
sofia["arm_l"].rotation_euler = (math.radians(38), 0, 0)
sofia["arm_l"].keyframe_insert("rotation_euler", frame=1)
sofia["arm_l"].rotation_euler = (math.radians(62), 0, math.radians(-10))
sofia["arm_l"].keyframe_insert("rotation_euler", frame=72)
sofia["arm_l"].keyframe_insert("rotation_euler", frame=102)
# Tap right onto NFC reader (f112 -> f148)
sofia["arm_l"].rotation_euler = (math.radians(102), 0, math.radians(-14))
sofia["arm_l"].keyframe_insert("rotation_euler", frame=115)
sofia["arm_l"].keyframe_insert("rotation_euler", frame=148)
sofia["arm_l"].rotation_euler = (0, 0, 0)
sofia["arm_l"].keyframe_insert("rotation_euler", frame=160)

# Expressive head turn & happy nod when locker unlocks!
sofia["head"].rotation_euler = (0, 0, math.radians(-12))
sofia["head"].keyframe_insert("rotation_euler", frame=55)
sofia["head"].rotation_euler = (math.radians(6), 0, math.radians(10))
sofia["head"].keyframe_insert("rotation_euler", frame=110)
sofia["head"].rotation_euler = (math.radians(-16), 0, math.radians(8))
sofia["head"].keyframe_insert("rotation_euler", frame=146)
sofia["head"].rotation_euler = (0, 0, 0)
sofia["head"].keyframe_insert("rotation_euler", frame=156)

for p in sofia.values():
    set_bezier(p)

# --- NFC RINGS, LED COLOR & SLIDING DOOR (SHOT 3: f115 -> f162) ---
for idx, ring in enumerate(nfc_rings):
    sf = 114 + idx * 6
    ring.scale = (0.01, 0.01, 0.01)
    ring.keyframe_insert("scale", frame=1)
    ring.keyframe_insert("scale", frame=sf)
    ring.scale = (1.5 + idx * 0.35, 1.5 + idx * 0.35, 1.0)
    ring.keyframe_insert("scale", frame=sf + 14)
    ring.scale = (0.01, 0.01, 0.01)
    ring.keyframe_insert("scale", frame=sf + 22)
    set_bezier(ring)

led_bsdf = M_STATUS_LED.node_tree.nodes.get("Principled BSDF")
amber_rgba = (*hex_rgb("#FFB020"), 1.0)
mint_rgba = (*hex_rgb("#36F1D8"), 1.0)
led_bsdf.inputs["Base Color"].default_value = amber_rgba
led_bsdf.inputs["Emission"].default_value = amber_rgba
led_bsdf.inputs["Base Color"].keyframe_insert("default_value", frame=1)
led_bsdf.inputs["Emission"].keyframe_insert("default_value", frame=1)
led_bsdf.inputs["Base Color"].keyframe_insert("default_value", frame=122)
led_bsdf.inputs["Emission"].keyframe_insert("default_value", frame=122)
led_bsdf.inputs["Base Color"].default_value = mint_rgba
led_bsdf.inputs["Emission"].default_value = mint_rgba
led_bsdf.inputs["Base Color"].keyframe_insert("default_value", frame=130)
led_bsdf.inputs["Emission"].keyframe_insert("default_value", frame=130)

door_root.location = (0.0, 0.0, 0.0)
door_root.keyframe_insert("location", frame=1)
door_root.keyframe_insert("location", frame=128)
door_root.location = (-1.62, 0.0, 0.0)
door_root.keyframe_insert("location", frame=162)
door_root.keyframe_insert("location", frame=300)
set_bezier(door_root)

# --- NEIGHBOR RECYCLING ACTION (SHOT 4: f165 -> f205) ---
neighbor_rec["arm_r"].rotation_euler = (math.radians(45), 0, 0)
neighbor_rec["arm_r"].keyframe_insert("rotation_euler", frame=1)
neighbor_rec["arm_r"].keyframe_insert("rotation_euler", frame=165)
neighbor_rec["arm_r"].rotation_euler = (math.radians(105), 0, math.radians(-12))
neighbor_rec["arm_r"].keyframe_insert("rotation_euler", frame=185)
neighbor_rec["arm_r"].rotation_euler = (math.radians(35), 0, 0)
neighbor_rec["arm_r"].keyframe_insert("rotation_euler", frame=205)
set_bezier(neighbor_rec["arm_r"])

# Bottle drops cleanly into yellow bin at f185!
bottle_prop.scale = (1, 1, 1)
bottle_prop.keyframe_insert("scale", frame=1)
bottle_prop.keyframe_insert("scale", frame=186)
bottle_prop.scale = (0.001, 0.001, 0.001)
bottle_prop.keyframe_insert("scale", frame=190)

# --- APT 4B SMART CURTAINS & ROOFTOP WAVE (SHOT 5: f210 -> f250) ---
if smart_curtain_l and smart_curtain_r:
    for obj, dx in [(smart_curtain_l, -0.34), (smart_curtain_r, 0.34)]:
        ox = obj.location.x
        obj.keyframe_insert("location", frame=1)
        obj.keyframe_insert("location", frame=214)
        obj.scale.x = 1.0
        obj.keyframe_insert("scale", frame=1)
        obj.keyframe_insert("scale", frame=214)
        obj.location.x = ox + dx
        obj.scale.x = 0.35
        obj.keyframe_insert("location", frame=246)
        obj.keyframe_insert("scale", frame=246)
        set_bezier(obj)

# Rooftop neighbor waves happily
for wf, ang in [(210, 125), (222, 152), (234, 122), (246, 150), (265, 130)]:
    neighbor_roof["arm_l"].rotation_euler = (math.radians(ang), 0, math.radians(-22))
    neighbor_roof["arm_l"].keyframe_insert("rotation_euler", frame=wf)
set_bezier(neighbor_roof["arm_l"])

# Far-side boulevard walker
nw_root = neighbor_walk["root"]
nw_root.location = (-10.0, -11.4, -0.18)
nw_root.keyframe_insert("location", frame=1)
nw_root.location = (9.5, -11.4, -0.18)
nw_root.keyframe_insert("location", frame=300)
key_walk_cycle(neighbor_walk, 1, 300, step=8, swing_deg=28, include_left_arm=True)
for p in neighbor_walk.values():
    set_bezier(p)


# -------------------------------------------------------------------------
# 10. MULTI-CAMERA HARD-CUT DIRECTOR RIG (6 DISTINCT SHOTS VIA MARKERS!)
# -------------------------------------------------------------------------
def make_shot_cam(name, start_f, end_f, loc_a, loc_b, tgt_a, tgt_b, lens=36.0, fstop=4.5):
    tgt = bpy.data.objects.new(f"{name}_Target", None)
    bpy.context.collection.objects.link(tgt)
    tgt.location = tgt_a
    tgt.keyframe_insert("location", frame=start_f)
    tgt.location = tgt_b
    tgt.keyframe_insert("location", frame=end_f)
    set_bezier(tgt)

    cdata = bpy.data.cameras.new(name)
    cdata.lens = lens
    cdata.dof.use_dof = True
    cdata.dof.focus_object = tgt
    cdata.dof.aperture_fstop = fstop
    cobj = bpy.data.objects.new(name, cdata)
    bpy.context.collection.objects.link(cobj)
    cobj.location = loc_a
    cobj.keyframe_insert("location", frame=start_f)
    cobj.location = loc_b
    cobj.keyframe_insert("location", frame=end_f)
    set_bezier(cobj)

    tr = cobj.constraints.new(type="TRACK_TO")
    tr.target = tgt
    tr.track_axis = "TRACK_NEGATIVE_Z"
    tr.up_axis = "UP_Y"

    marker = scene.timeline_markers.new(name, frame=start_f)
    marker.camera = cobj
    return cobj


# Shot 1 (f1–50): Wide establishing Barcelona street & courtyard push-in
c1 = make_shot_cam("Shot1_Establish", 1, 50, (-10.8, -13.6, 5.8), (-7.2, -11.4, 4.4), (-0.2, 0.2, 2.5), (0.3, -1.8, 1.8), lens=34.0)

# Shot 2 (f51–100): FRONT-FACING ¾ medium shot of Sofia in open courtyard (clear of locker!)
# Camera sits ~3.5 m away, left of the locker front, so Sofia (facing the NFC pillar) reads as a full-body 3/4 front view.
make_shot_cam("Shot2_SofiaFront", 51, 100, (-2.70, -5.00, 1.35), (-2.30, -4.75, 1.30), (1.50, -4.10, 0.95), (0.60, -3.75, 0.95), lens=32.0, fstop=5.6)

# Shot 3 (f101–160): Tight action close-up — Left hand NFC tap + Mint Bloom + Door slides open!
make_shot_cam("Shot3_NfcUnlock", 101, 160, (1.85, -5.65, 1.78), (-0.95, -5.95, 1.72), (0.10, -3.15, 1.38), (-0.35, -2.85, 1.35), lens=46.0, fstop=3.8)

# Shot 4 (f161–210): Medium courtyard action — Sofia enters open Bike Bay + Neighbor recycles yellow bottle!
make_shot_cam("Shot4_BikeAndBins", 161, 210, (1.2, -7.8, 2.65), (2.4, -7.4, 2.45), (0.6, -2.6, 1.15), (1.2, -2.6, 1.15), lens=38.0)

# Shot 5 (f211–250): Smart Apt 4B curtains opening + Rooftop community terrace wave!
# Starts framed on Apt 4B's window (world ~(0, 0, 4.08)) while curtains open, then cranes up to the rooftop wave.
make_shot_cam("Shot5_SmartLiving", 211, 250, (0.0, -5.6, 3.5), (-0.6, -7.0, 6.2), (0.0, -0.05, 4.05), (-0.9, 1.0, 6.9), lens=38.0)

# Shot 6 (f251–300): Grand Golden-Hour Hero Ecosystem Pull-Back Finale!
make_shot_cam("Shot6_HeroFinale", 251, 300, (7.2, -12.6, 5.4), (9.8, -15.6, 7.0), (-0.2, 0.2, 2.7), (-0.2, 0.4, 3.0), lens=34.0)

scene.camera = c1

bpy.ops.wm.save_as_mainfile(filepath=BLEND_PATH)
print("Saved 6-shot 30s blend file:", BLEND_PATH)

# Render Shot 2 spot-check frame
scene.render.image_settings.file_format = "PNG"
for pf in [75]:
    scene.frame_set(pf)
    scene.render.filepath = os.path.join(BOARD_DIR, f"s_{pf:03d}.png")
    bpy.ops.render.render(write_still=True)
print("SHOT 2 FIXED")
