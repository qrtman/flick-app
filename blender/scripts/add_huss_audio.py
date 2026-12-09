"""Make a chipmunk "huss huss huss" with ElevenLabs and mix it under the v4 bubbles.

Usage:  ELEVENLABS_API_KEY=... python3 add_huss_audio.py <in.mp4> <out.mp4>
        (or put the key in the file named by ELEVENLABS_KEY_FILE)
Optional: VOICE_ID=<elevenlabs voice id>  (default: a premade voice)
The clip is cached in assets/sound/huss/huss_raw.mp3, so re-mixing costs no extra credits.
"""
import json
import os
import subprocess
import sys
import urllib.request

from add_captions import BUBBLES_V4
import sfx_events
import voiceover

HERE = os.path.dirname(os.path.abspath(__file__))
SOUND = os.path.join(HERE, "..", "..", "assets", "sound")
SFX = os.path.join(SOUND, "huss")
RAW = os.path.join(SFX, "huss_raw.mp3")
# the original meme clip wins when present; HUSS_CLIP picks another file
MEME = os.environ.get("HUSS_CLIP", os.path.join(SFX, "huss_meme.wav"))
VOICE_ID = os.environ.get("VOICE_ID", "JBFqnCBsd6RMkjVDRZzb")
# Narrator matched to the meme voice as heard (match_voice.py): pitch 139 -> 214 Hz,
# then an EQ that copies the meme's tone (less boom, more 2-3 kHz / 6 kHz edge).
# PITCH_SCALE lowers the narrator and the huss together, so they stay matched.
PITCH_SCALE = 0.85
VO_PITCH = 1.54 * PITCH_SCALE
FX_GAIN = 1.1  # effects loud and clear (user asked for louder)
VO_EQ = "entry(125,-6.3);entry(157,-6.5);entry(198,-5.0);entry(250,-2.6);entry(315,-0.9);entry(397,0.9);entry(500,2.0);entry(630,1.7);entry(794,1.8);entry(1000,2.3);entry(1260,1.5);entry(1587,0.8);entry(2000,1.8);entry(2520,2.9);entry(3175,2.4);entry(4000,0.0);entry(5040,0.5);entry(6350,3.4);entry(8000,1.3);entry(10079,-2.1)"
HUSS_SPEED = 1.1  # pitch goes up, speed only a little (was = pitch, too fast)
# one pitch per bubble: Sofia, Marta, Jordi, Pau, Pau again (x1.0 = normal voice)
PITCHES = [1.65, 1.8, 1.5, 1.6, 1.6]


def api_key():
    key = os.environ.get("ELEVENLABS_API_KEY")
    path = os.environ.get("ELEVENLABS_KEY_FILE")
    if not key and path:
        key = open(os.path.expanduser(path)).read().strip()
    if not key:
        sys.exit("Set ELEVENLABS_API_KEY or ELEVENLABS_KEY_FILE")
    return key


def fetch_huss():
    if os.path.exists(RAW):
        return
    os.makedirs(SFX, exist_ok=True)
    body = json.dumps({
        "text": "huss, huss, huss!",
        "model_id": "eleven_multilingual_v2",
        "voice_settings": {"stability": 0.3, "similarity_boost": 0.7, "style": 0.6},
    }).encode()
    req = urllib.request.Request(
        f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE_ID}",
        data=body, method="POST",
        headers={"xi-api-key": api_key(), "Content-Type": "application/json",
                 "Accept": "audio/mpeg"})
    with urllib.request.urlopen(req, timeout=60) as r, open(RAW, "wb") as f:
        f.write(r.read())
    print("fetched", RAW)


def main():
    src, out = sys.argv[1], sys.argv[2]
    clip = MEME if os.path.exists(MEME) else RAW
    if clip == RAW:
        fetch_huss()
    dur = float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src]))
    voiceover.fetch_all()
    parts, labels = [], []
    sfx_events.fetch_all()
    for i, ((t0, *_), p) in enumerate(zip(BUBBLES_V4, PITCHES)):
        p *= PITCH_SCALE
        # asetrate raises the pitch; atempo then slows it back to HUSS_SPEED
        parts.append(f"[1:a]aresample=44100,asetrate={int(44100 * p)},aresample=44100,"
                     f"atempo={HUSS_SPEED / p:.4f},volume=0.8,adelay={int(t0 * 1000)}:all=1[h{i}]")
        labels.append(f"[h{i}]")
    inputs = ["-i", src, "-i", clip]
    for j, (t0, text) in enumerate(voiceover.LINES):
        inputs += ["-i", voiceover.path(text)]
        parts.append(f"[{j + 2}:a]aresample=44100,asetrate={int(44100 * VO_PITCH)},aresample=44100,"
                     f"atempo={1 / VO_PITCH:.4f},firequalizer=gain_entry='{VO_EQ}',"
                     f"acompressor=threshold=0.1:ratio=3:attack=5:release=80,volume=1.6,adelay={int(t0 * 1000)}:all=1[v{j}]")
        labels.append(f"[v{j}]")
    n = len(inputs) // 2
    fx_files = sorted({name for _, name, _ in sfx_events.CUES})
    for name in fx_files:
        inputs += ["-i", sfx_events.normalized(name)]
    for k, (t0, name, g) in enumerate(sfx_events.CUES):
        parts.append(f"[{n + fx_files.index(name)}:a]aresample=44100,volume={g * FX_GAIN:.2f},"
                     f"adelay={int(t0 * 1000)}:all=1[f{k}]")
        labels.append(f"[f{k}]")
    graph = ";".join(parts) + ";" + "".join(labels) + \
        f"amix=inputs={len(labels)}:normalize=0,alimiter=limit=0.95,apad=whole_dur={dur}[a]"
    subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs,
                    "-filter_complex", graph, "-map", "0:v", "-map", "[a]",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
                    "-movflags", "+faststart", out], check=True)
    print("wrote", out)


if __name__ == "__main__":
    main()
