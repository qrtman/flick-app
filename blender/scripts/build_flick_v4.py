import bpy
import math
import os

BLENDER_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(BLENDER_DIR, "scenes")
os.makedirs(OUT_DIR, exist_ok=True)
BLEND_PATH = os.path.join(OUT_DIR, "flick-scene-v4.blend")
BOARD_DIR = os.path.join(BLENDER_DIR, "storyboards", "storyboard-v4")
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
scene.render.fps = 20
scene.frame_start = 1
scene.frame_end = 600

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
add_box("CurbRamp", (1.9, 0.82, 0.06), (-0.75, -5.47, -0.03), M_LIMESTONE, bevel=0.01, rot=(math.radians(19.5), 0, 0))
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
add_box("Bay05_Rail", (0.24, 1.65, 0.05), (0.18, 0.0, 0.155), M_ALUM, bevel=0.008, parent=locker_root)
add_box("Bay05_Charger", (0.34, 0.12, 0.48), (0.18, 0.84, 0.58), M_SLATE, bevel=0.02, parent=locker_root)
add_box("Bay05_ChargeLED", (0.18, 0.02, 0.04), (0.18, 0.77, 0.69), M_MINT_GLOW, bevel=0.005, parent=locker_root)


# -------------------------------------------------------------------------
# 6. SPANISH RECYCLING STATION & HERO BARCELONA BUILDING
# -------------------------------------------------------------------------
rec_root = bpy.data.objects.new("RecyclingStation", None)
bpy.context.collection.objects.link(rec_root)
rec_root.location = (2.65, -2.35, 0.13)
add_box("RecBase", (2.65, 1.15, 0.08), (0, 0, 0.04), M_SLATE, bevel=0.015, parent=rec_root)
add_box("RecBack", (2.60, 0.08, 1.12), (0, 0.50, 0.60), M_OAK, bevel=0.015, parent=rec_root)
add_box("RecRoof", (2.68, 1.12, 0.08), (0, 0.05, 1.18), M_SLATE, bevel=0.02, parent=rec_root)
bin_lids = {}
for bname, bx, bmat in [
    ("Yellow", -0.90, M_BIN_YELLOW),
    ("Blue", -0.30, M_BIN_BLUE),
    ("Green", 0.30, M_BIN_GREEN),
    ("Brown", 0.90, M_BIN_BROWN),
]:
    add_box(f"Bin_{bname}", (0.48, 0.58, 0.82), (bx, -0.02, 0.49), bmat, bevel=0.04, parent=rec_root)
    lid_pivot = bpy.data.objects.new(f"BinLidHinge_{bname}", None)
    bpy.context.collection.objects.link(lid_pivot)
    lid_pivot.parent = rec_root
    lid_pivot.location = (bx, 0.28, 0.955)
    add_box(f"BinLid_{bname}", (0.50, 0.60, 0.07), (0, -0.30, 0), M_SLATE, bevel=0.02, parent=lid_pivot)
    bin_lids[bname] = lid_pivot
    add_box(f"BinSlot_{bname}", (0.28, 0.04, 0.09), (bx, -0.32, 0.72), M_SLATE, bevel=0.01, parent=rec_root)

yellow_lid = bin_lids["Yellow"]

bldg_root = bpy.data.objects.new("BarcelonaBuilding", None)
bpy.context.collection.objects.link(bldg_root)
bldg_root.location = (0.0, 1.65, 0.12)
add_box("BldgGround", (8.8, 3.1, 1.75), (0, 0, 0.88), M_CONCRETE, bevel=0.03, parent=bldg_root)
add_box("MainDoorway", (1.16, 0.02, 1.36), (-2.6, -1.575, 0.76), M_EYE_BLACK, bevel=0.0, parent=bldg_root)
add_box("MainDoorFrameL", (0.10, 0.18, 1.48), (-3.225, -1.55, 0.78), M_SLATE, bevel=0.015, parent=bldg_root)
add_box("MainDoorFrameR", (0.10, 0.18, 1.48), (-1.975, -1.55, 0.78), M_SLATE, bevel=0.015, parent=bldg_root)
add_box("MainDoorFrameT", (1.35, 0.18, 0.10), (-2.6, -1.55, 1.47), M_SLATE, bevel=0.015, parent=bldg_root)
main_door_glass = add_box("MainDoorGlass", (1.12, 0.04, 1.34), (-2.6, -1.67, 0.75), M_DOOR_GLASS, bevel=0.01, parent=bldg_root)
add_box("MainDoorNfcPlate", (0.20, 0.04, 0.26), (-1.75, -1.60, 0.84), M_SLATE, bevel=0.01, parent=bldg_root)
add_box("MainDoorNfc", (0.12, 0.05, 0.12), (-1.75, -1.63, 0.84), M_DOOR_NFC, bevel=0.01, parent=bldg_root)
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
        if floor == 0 and widx == 0:
            win_mat = M_MARTA_WIN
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
    add_box(f"StringBulb_{s}", (0.09, 0.09, 0.09), (-3.2 + s * 0.48, -1.12, roof_z + 1.34), M_BULB, bevel=0.03, parent=bldg_root)
add_box("RoofPlanter1", (2.2, 0.95, 0.34), (2.2, -0.35, roof_z + 0.28), M_OAK, bevel=0.02, parent=bldg_root)
add_box("RoofGreens1", (2.0, 0.76, 0.28), (2.2, -0.35, roof_z + 0.50), M_LEAF_LIGHT, bevel=0.08, parent=bldg_root)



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
marta = build_roblox_char("Marta", (1.6, -0.5, GROUND), 90, M_SHIRT_CORAL, M_PANTS_DENIM, M_SKIN_WARM, phone_hand="left")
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
