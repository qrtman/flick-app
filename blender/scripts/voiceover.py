"""Male narrator for the v4 video, made with ElevenLabs (cached in assets/sound/voiceover/).

Usage:  python3 voiceover.py        fetch any missing lines, print their lengths
Needs ELEVENLABS_API_KEY (read from the repo-root .env when not set).
"""
import hashlib
import json
import os
import subprocess
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
SOUND = os.path.join(HERE, "..", "..", "assets", "sound")
VO_DIR = os.path.join(SOUND, "voiceover")
VOICE_ID = os.environ.get("VO_VOICE_ID", "TX3LPaxmHKxFdv7VOQHJ")  # Liam: young, social-media creator

# (start s, spoken text) — starts are chosen so no line overlaps a "huss"
LINES = [
    (0.3, "Last spring, Sofia's e-bike slept outside."),
    (3.1, "So she locked in."),
    (5.6, "She proposed a secure bike room on Flick Improve."),
    (14.6, "Approved... in progress..."),
    (17.6, "...and the bike room got built!"),
    (22.3, "In this town..."),
    (25.0, "...everybody uses Flick."),
    (29.2, "Jordi scans the bottle. Yellow bin."),
    (33.1, "Pau runs the rooftop lights from the app."),
    (36.1, "Even Sofia."),
    (38.8, "One tap."),
    (41.5, "Bike room unlocked. Parked. Charging."),
    (47.3, "Flick. One tap. The whole building."),
    (53.8, "Next vote: a rooftop garden."),
    (56.2, "Your building decides. Flick builds it."),
]


def api_key():
    if "ELEVENLABS_API_KEY" not in os.environ:
        for line in open(os.path.join(HERE, "..", "..", ".env")):
            if line.startswith("ELEVENLABS_API_KEY="):
                os.environ["ELEVENLABS_API_KEY"] = line.split("=", 1)[1].strip().strip('"\'')
    return os.environ["ELEVENLABS_API_KEY"]


def path(text):
    return os.path.join(VO_DIR, hashlib.sha1(text.encode()).hexdigest()[:10] + ".mp3")


def duration(f):
    return float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]))


def fetch_all():
    os.makedirs(VO_DIR, exist_ok=True)
    for _, text in LINES:
        if os.path.exists(path(text)):
            continue
        body = json.dumps({
            "text": text, "model_id": "eleven_multilingual_v2",
            "voice_settings": {"stability": 0.4, "similarity_boost": 0.75, "style": 0.45},
        }).encode()
        req = urllib.request.Request(
            f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE_ID}", data=body, method="POST",
            headers={"xi-api-key": api_key(), "Content-Type": "application/json",
                     "Accept": "audio/mpeg"})
        with urllib.request.urlopen(req, timeout=60) as r, open(path(text), "wb") as f:
            f.write(r.read())


if __name__ == "__main__":
    fetch_all()
    for i, (t0, text) in enumerate(LINES):
        d = duration(path(text))
        print(f"{i:02d} {t0:5.1f} -> {t0 + d:5.2f}  ({d:.2f}s)  {text}")
