"""UI sound effects for the v4 video: generated once with ElevenLabs, cached in assets/sound/fx/.

Usage:  python3 sfx_events.py      fetch any missing effects, print the cue list
Times are frame/20 s (20 fps); main-story frames are v3 frames + 440.
"""
import json
import os
import re
import subprocess
import urllib.request

import voiceover

HERE = os.path.dirname(os.path.abspath(__file__))
SOUND = os.path.join(HERE, "..", "..", "assets", "sound")
FX_DIR = os.path.join(SOUND, "fx")

# name -> (prompt, seconds)
SOUNDS = {
    "notify": ("short soft smartphone app notification pop, clean modern UI sound", 0.6),
    "confirm": ("bright short positive UI confirmation ding, mobile app vote accepted", 0.5),
    "tick": ("tiny quick UI counter tick click, very short", 0.5),
    "step": ("short rising two-note UI chime, progress step completed", 0.6),
    "build": ("cartoon magical whoosh and pop, object appears out of the ground", 1.2),
    "levelup": ("video game level up fanfare, short cheerful arcade sparkle jingle", 1.8),
    "nfc": ("short contactless NFC tap beep, access granted, modern", 0.6),
    "door": ("soft automatic glass sliding door whoosh", 1.0),
    "switch": ("light switch click followed by lights powering on with soft electric hum", 1.0),
    "achieve": ("achievement unlocked chime, bright sparkling success sound, short", 1.5),
}

# (time s, sound, gain)
CUES = [
    (6.0, "notify", 0.7),      # proposal card pops up
    (9.75, "confirm", 0.8),    # Marta +1
    (11.7, "confirm", 0.8),    # Jordi +1
    (13.6, "confirm", 0.8),    # Pau +1
    (14.75, "tick", 0.5),      # 12 votes
    (15.05, "tick", 0.5),      # 27 votes
    (15.35, "tick", 0.5),      # 41 votes
    (16.7, "step", 0.6),       # APPROVED
    (18.4, "build", 0.8),      # bike room pops out of the ground
    (19.9, "levelup", 0.9),    # tracker DONE ✓ — Sofia cheers
    (27.75, "nfc", 0.7),       # Marta's key card, front door
    (27.9, "door", 0.5),       # door slides open
    (29.95, "nfc", 0.6),       # Jordi scans the bottle
    (31.65, "confirm", 0.8),   # ✓ pops over the yellow bin
    (34.3, "switch", 0.7),     # rooftop lights on
    (39.4, "nfc", 0.8),        # Sofia's one tap
    (39.6, "confirm", 0.7),    # LED amber -> mint
    (41.4, "door", 0.6),       # bike room door slides
    (47.05, "achieve", 0.9),   # flick end card
    (52.5, "notify", 0.7),     # next vote card
    (54.1, "confirm", 0.8),    # Pau +1 on the rooftop garden
]


def path(name):
    return os.path.join(FX_DIR, name + ".mp3")


def normalized(name):
    """Peak-normalised copy (-3 dB) so cue gains mean the same thing for every effect."""
    out = os.path.join(FX_DIR, "norm", name + ".wav")
    if not os.path.exists(out):
        os.makedirs(os.path.dirname(out), exist_ok=True)
        log = subprocess.run(["ffmpeg", "-i", path(name), "-af", "volumedetect", "-f", "null", "-"],
                             capture_output=True, text=True).stderr
        peak = float(re.search(r"max_volume: ([-0-9.]+) dB", log).group(1))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", path(name), "-af",
                        f"volume={-3 - peak:.1f}dB", "-ar", "44100", out], check=True)
    return out


def fetch_all():
    os.makedirs(FX_DIR, exist_ok=True)
    for name, (prompt, secs) in SOUNDS.items():
        if os.path.exists(path(name)):
            continue
        body = json.dumps({"text": prompt, "duration_seconds": secs,
                           "prompt_influence": 0.6}).encode()
        req = urllib.request.Request(
            "https://api.elevenlabs.io/v1/sound-generation", data=body, method="POST",
            headers={"xi-api-key": voiceover.api_key(), "Content-Type": "application/json",
                     "Accept": "audio/mpeg"})
        with urllib.request.urlopen(req, timeout=90) as r, open(path(name), "wb") as f:
            f.write(r.read())


if __name__ == "__main__":
    fetch_all()
    for t, name, g in CUES:
        print(f"{t:6.2f}  {name:8s} x{g}  {voiceover.duration(path(name)):.2f}s")
