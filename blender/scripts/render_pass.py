"""Render flick-scene.blend at a chosen quality, without rebuilding the scene.

Usage (headless, no UI = less RAM):
  blender -b flick-scene.blend --python render_pass.py -- <preset> [start end] [step]

Presets:
  draft  33% res, 2 samples, no bloom/SSR/AO/soft shadows/DOF, JPEG  -> renders/draft/
  still  full quality, for single key frames                         -> renders/still/
  final  full quality, 8 samples, PNG sequence, resumable           -> renders/final/

Examples:
  ... -- draft 51 100 2      every 2nd frame of shot 2, fast check
  ... -- still 75 75         one full-quality frame
  ... -- final 51 100        final frames for shot 2 (skips frames already on disk)
"""
import os
import sys

import bpy

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
preset = argv[0] if argv else "draft"
scene = bpy.context.scene
start = int(argv[1]) if len(argv) > 1 else scene.frame_start
end = int(argv[2]) if len(argv) > 2 else scene.frame_end
step = int(argv[3]) if len(argv) > 3 else 1

if preset not in ("draft", "still", "final"):
    sys.exit(f"Unknown preset {preset!r}: use draft, still or final")

stem = os.path.splitext(os.path.basename(bpy.data.filepath))[0]
out_dir = os.path.join(os.path.dirname(bpy.data.filepath), "renders", stem, preset)
os.makedirs(out_dir, exist_ok=True)

r = scene.render
ev = scene.eevee
img = r.image_settings

if preset == "draft":
    r.resolution_percentage = 33
    ev.taa_render_samples = 2
    ev.use_bloom = False
    ev.use_ssr = False
    ev.use_gtao = False
    ev.use_soft_shadows = False
    ev.shadow_cube_size = "256"
    ev.shadow_cascade_size = "512"
    for cam in bpy.data.cameras:
        cam.dof.use_dof = False
    img.file_format = "JPEG"
    img.quality = 80
else:
    # Settings saved by build_flick_scene.py are the full-quality look.
    r.resolution_percentage = 100
    ev.taa_render_samples = 8 if preset == "final" else 14
    img.file_format = "PNG"
    img.compression = 15

# Resumable: an interrupted final render keeps finished frames and continues.
r.use_overwrite = preset != "final"
r.use_placeholder = preset == "final"

scene.frame_start = start
scene.frame_end = end
scene.frame_step = step
r.filepath = os.path.join(out_dir, "f_")

print(f"[render_pass] {preset}: frames {start}-{end} step {step} -> {out_dir}")
bpy.ops.render.render(animation=True)
