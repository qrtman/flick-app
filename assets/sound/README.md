# Sound assets

Used by `blender/scripts/` to mix the promo video. All generated clips are cached here so
re-mixing never spends ElevenLabs credits again.

| Folder | Contents | Made by |
|---|---|---|
| `fx/` | UI effects: notify, confirm, tick, door, nfc, step, switch, build, achieve, levelup | `sfx_events.py` (ElevenLabs sound generation); cue times live in that script |
| `voiceover/` | Narrator lines, file name = first 10 hex chars of the SHA-1 of the line's text; `vo_pitch_sample.wav` is a pitch-matching test | `voiceover.py` (ElevenLabs, voice "Liam") |
| `huss/` | `huss_meme*.wav` the original "huss huss huss" meme clip and variants; `huss_raw.mp3` / `huss_preview.mp3` the ElevenLabs fallback | `add_huss_audio.py` |

`fx/norm/` (loudness-normalized WAVs) is regenerated automatically and git-ignored.
