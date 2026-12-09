# Flick — Blender animation pipeline

Everything here builds the Flick promo animation (a low-poly courtyard with Roblox-style
residents) entirely from Python, so a scene can be rebuilt and re-rendered without hand edits.
The finished 60 s cut is `demo/flick-v4-60s.mp4`.

## Layout

| Path | What it is |
|---|---|
| `scripts/` | All Python: scene builders, story/animation, render presets, captions, sound |
| `scenes/` | Saved `.blend` files (v1/v2 30 s, v3 30 s story, v4 60 s cut) |
| `storyboards/` | Key-frame stills and the storyboard sheet per version, plus early previews |
| `../assets/sound/` | Sound: `fx/` UI effects, `voiceover/` narrator lines, `huss/` the "huss huss" clips |

Renders land in `scenes/renders/` and are git-ignored (they run to gigabytes).

## Requirements

- Blender **2.93**, **EEVEE** only (Cycles is too heavy for a 2-core / 3 GB machine)
- `ffmpeg` / `ffprobe` on PATH, DejaVu Sans Bold font (captions)
- `numpy` for `match_voice.py` only
- `ELEVENLABS_API_KEY` in the environment or in the repo-root `.env` (git-ignored) — only
  needed to generate *new* sounds; everything already generated is cached in `assets/sound/`

## How the scripts fit together

```
build_flick_scene.py   v1/v2 scene: sections 1-6 = scene setup (materials, buildings,
                       characters, lights, cameras), section 7+ = the original 30 s story
v3_story.py            v3 story/animation (20 fps, 600 frames)
make_v3.py             build_flick_scene.py sections 1-6 (patched) + v3_story.py -> build_flick_v3.py
v4_prologue.py         22 s prologue + 8 s outro around the v3 story (shifted +440 frames)
make_v4.py             runs make_v3.py, then v3 + v4_prologue.py -> build_flick_v4.py
render_pass.py         render a saved .blend with a preset: draft / still / final
add_captions.py        burn TikTok-style captions onto a frame sequence, encode MP4
voiceover.py           narrator lines (ElevenLabs), cached by text hash
sfx_events.py          UI sound effects (ElevenLabs) and their cue times
match_voice.py         measure meme voice vs narrator -> pitch factor + EQ curve
add_huss_audio.py      final mix: video + narrator + "huss" + UI effects
```

`build_flick_v3.py` and `build_flick_v4.py` are **generated** — edit `v3_story.py`,
`v4_prologue.py` or `build_flick_scene.py`, then re-run `make_v4.py`.

## Rebuild the v4 video

Run from `blender/scripts/`:

```bash
python3 make_v4.py                                         # assemble build_flick_v4.py
blender -b --python build_flick_v4.py                      # build + save scenes/flick-scene-v4.blend
blender -b ../scenes/flick-scene-v4.blend --python render_pass.py -- draft 1 1200 4   # quick check
blender -b ../scenes/flick-scene-v4.blend --python render_pass.py -- final            # full render (resumable)
python3 add_captions.py '../scenes/renders/flick-scene-v4/final/f_*.png' /tmp/v4-captions.mp4 20 v4
python3 add_huss_audio.py /tmp/v4-captions.mp4 ../../demo/flick-v4-60s.mp4
```

Render one shot at a time (`final <start> <end>`) on a weak PC; `final` skips frames already on disk,
so it can be stopped and resumed.

## What we learned

- **Headless (`-b`) rendering** saves a lot of RAM versus the UI.
- **Draft preset first**: 33 % resolution, 2 samples, no bloom/SSR/AO/DOF, every Nth frame — check
  timing and cameras before paying for a final render.
- **10 fps → 20 fps**: v1/v2 ran at 10 fps to save render time; v3/v4 moved to 20 fps for smoother motion.
- **Per-object emissive materials** (bulbs, windows, phone screens) so each light can be animated alone.
- **Walk cycles**: linear root travel while walking, step length = distance per step (no foot sliding);
  contact/down/passing/up poses; anticipation before actions, BACK/EXPO easing and overshoot on pops.
- **Captions in ffmpeg, not Blender**: frames are scaled to 1280×720 first so drafts and finals share
  the same caption layout, and captions can change without re-rendering.
- **Sound timing** is in seconds = frame / 20. Main-story cues are v3 frames + 440.
- **ElevenLabs costs credits**, so every clip is cached (voiceover files are named by a hash of their
  text); re-mixing is free.
- **Voice matching**: `match_voice.py` measured the meme voice; the narrator is pitched ×1.54 (scaled by
  `PITCH_SCALE`) and EQ'd with the printed curve so narrator and "huss" sound alike.
