# Video studio work

Scripts, notes and code for the documentary / mannequin video projects.
Everything visual is built in code or from free CC0 / public-domain assets (no AI-generated images).

## Folders

| Folder | What's in it |
|---|---|
| `great-train-robbery/` | Script v1–v3 (v3 approved), VO text, cold-open test, sound cue sheet (Epidemic Sound track IDs), research notes, sound-stage test builder |
| `mannequin/` | Blender + MakeHuman mannequin pipeline (`mannequin.py`, `mhclothes.py`, `mhload.py`, `test_mh.py`) and the v7 stills |
| `acorn-story/` | Acorn bedtime story: Remotion/TypeScript source, voice timings, score script, HTML v1 |
| `style-notes/` | Style bible, reference-video style notes, script-structure breakdown |
| `experiments/` | Ice valley, Alcatraz and blood-cell stills and their scripts |
| `archive/` | Abandoned "81 Minutes" cue sheet and other old notes |
| `setup/setup_env.sh` | Reinstalls Blender (bpy 5.3.1) and the MakeHuman CC0 data |

## Getting set up in a new session

Run from the folder that holds this repo (in a cloud session: `/home/user`):

```bash
bash video-studio-work/setup/setup_env.sh
```

This creates `realviz/.venv` (Python with bpy) and `mhdata/` (MakeHuman data), which the
mannequin scripts expect at `/home/user/realviz/.venv` and `/home/user/mhdata`.

Render a mannequin test (output PNG, width, height, samples):

```bash
cd mannequin && /home/user/realviz/.venv/bin/python test_mh.py out.png 1600 900 64
```

Camera options: `CLOSE=1`, `SIDE=1`, `HAND=1`; `NORENDER=1` saves a .blend only.

## Not in this repo

- Large videos (acorn_story_v2.mp4, full-size sound tests) — download/keep locally.
- Epidemic Sound preview audio — temporary, private testing only; final audio needs the paid plan.
- Reference-channel frames and transcripts — private study material, not stored here.
