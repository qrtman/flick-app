"""Burn TikTok-style captions onto a frame sequence and encode an MP4.

Usage:  python3 add_captions.py <frames_glob> <out.mp4> [fps] [v3|v4]
  e.g.  python3 add_captions.py '../scenes/renders/flick-scene-v3/final/f_*.png' ../../demo/flick-blender-30s-v3.mp4 20
        python3 add_captions.py '../scenes/renders/flick-scene-v4/final/f_*.png' ../../demo/flick-blender-60s-v4.mp4 20 v4
Frames are scaled to 1280x720, so drafts and finals get identical caption layout.
"""
import os
import subprocess
import sys
import tempfile

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

# (start s, end s, text, size, y expression)
CAPTIONS = [
    (0.3, 3.0, "In this town…", 64, "h*0.74"),
    (3.0, 7.0, "…everybody uses Flick.", 64, "h*0.74"),
    (3.6, 7.0, "Marta · front door · one tap", 36, "h*0.85"),
    (7.0, 11.0, "Jordi · scan the bottle → yellow bin ✓", 40, "h*0.80"),
    (11.0, 14.0, "Pau · rooftop lights from the app", 40, "h*0.80"),
    (14.0, 16.75, "Including me.", 72, "h*0.74"),
    (16.75, 19.25, "One tap.", 72, "h*0.74"),
    (19.25, 25.0, "Bike Room B → unlocked · parked · charging", 38, "h*0.80"),
    (25.0, 30.0, "flick", 120, "h*0.30"),
    (25.4, 30.0, "One tap. The whole building.", 46, "h*0.30+130"),
]

# v4 (60 s): 22 s prologue + the v3 story shifted by 22 s + 8 s outro.
# Bubbles: (t0, t1, text, size, y, x) -> speech bubble while a character is locked in.
SHIFT = 22.0
BUBBLES_V4 = [
    (4.5, 5.4, "huss huss huss", 40, "h*0.10", "w*0.62"),     # Sofia types the proposal
    (8.9, 9.7, "huss huss huss", 36, "h*0.12", "w*0.62"),     # Marta votes
    (10.9, 11.6, "huss huss huss", 36, "h*0.12", "w*0.66"),   # Jordi votes
    (12.8, 13.6, "huss huss huss", 36, "h*0.22", "w*0.60"),   # Pau votes
    (52.9, 53.8, "huss huss huss", 32, "h*0.42", "w*0.60"),   # Pau, next vote
]
CAPTIONS_V4 = [
    (0.3, 3.1, "Last spring, Sofia's e-bike slept outside.", 48, "h*0.80"),
    (3.1, 5.6, "So she locked in.", 56, "h*0.80"),
    (5.6, 8.6, "Proposal on Flick Improve: a secure bike room", 40, "h*0.84"),
    (8.6, 14.4, "The neighbours voted.", 56, "h*0.80"),
    (14.6, 17.5, "Votes → approved → in progress…", 46, "h*0.82"),
    (17.6, 22.0, "…and the bike room got built.", 56, "h*0.80"),
] + [(a + SHIFT, b + SHIFT, "Even Sofia." if t == "Including me." else t, s, y)
     for a, b, t, s, y in CAPTIONS] + [
    (53.7, 56.1, "Next vote: a rooftop garden.", 50, "h*0.80"),
    (56.1, 60.0, "Your building decides. Flick builds it.", 44, "h*0.80"),
]


def caption_filter(tf, t0, t1, size, y, x="(w-text_w)/2", bubble=False):
    # quick fade in/out (0.2 s) — captions pop like short-form edits
    alpha = f"if(lt(t,{t0}+0.2),(t-{t0})/0.2,if(gt(t,{t1}-0.2),({t1}-t)/0.2,1))"
    if bubble:  # white comic speech bubble, dark text, slight wobble
        style = (f":fontcolor=0x0B2B30:box=1:boxcolor=white@0.95:boxborderw={size // 2}"
                 f":x={x}+4*sin(t*40):y={y}")
    else:
        style = (f":fontcolor=white:borderw={max(3, size // 14)}:bordercolor=0x0B2B30"
                 f":shadowcolor=black@0.45:shadowx=3:shadowy=4:x={x}:y={y}")
    return (f"drawtext=fontfile={FONT}:textfile={tf}:fontsize={size}{style}"
            f":enable='between(t,{t0},{t1})':alpha='{alpha}'")


def main():
    frames, out = sys.argv[1], sys.argv[2]
    fps = sys.argv[3] if len(sys.argv) > 3 else "20"
    version = sys.argv[4] if len(sys.argv) > 4 else "v3"
    captions, bubbles = (CAPTIONS_V4, BUBBLES_V4) if version == "v4" else (CAPTIONS, [])
    tmp = tempfile.mkdtemp()
    filters = ["scale=1280:720:flags=lanczos"]
    for i, (t0, t1, text, size, y) in enumerate(captions):
        tf = os.path.join(tmp, f"c{i}.txt")
        with open(tf, "w") as f:
            f.write(text)
        filters.append(caption_filter(tf, t0, t1, size, y))
    for i, (t0, t1, text, size, y, x) in enumerate(bubbles):
        tf = os.path.join(tmp, f"b{i}.txt")
        with open(tf, "w") as f:
            f.write(text)
        filters.append(caption_filter(tf, t0, t1, size, y, x, bubble=True))
    cmd = ["nice", "-n", "10", "ffmpeg", "-v", "error", "-y", "-framerate", fps,
           "-pattern_type", "glob", "-i", frames, "-vf", ",".join(filters),
           "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
           "-r", fps, "-movflags", "+faststart", out]
    subprocess.run(cmd, check=True)
    print("wrote", out)


if __name__ == "__main__":
    main()
