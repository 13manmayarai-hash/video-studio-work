# The Raid (1987 Opera House fake CBI raid): shot render on GitHub

Blender (bpy 5.3.1, Cycles CPU) scene code for scenes 01-05 of The Raid, from Rajiv's blueprint, 1920x1080 at 24 fps.
`render-jobs.json` splits the five shots into 12-frame batches; `.github/workflows/render-the-raid.yml` renders each batch on its own
runner, grades it (`gritty` street, `cool` fluorescent interior) and uploads it as a short MP4 chunk (kept 7 days).
The chunks are joined and checked outside GitHub.

- `scenes/cold.py` shots S01-S05 (`"frames":[...]` renders a batch; without it, one still). Helpers in `scenes/rlib.py`, sets in `scenes/sets.py`.
- Reuses The Call's studio code in `the-call/scenes` (common, figures, ph, lib2) and the mannequin module; `call_overrides/ph.py` adds albedo/col maps.
- Mannequins: smooth faceless heads with ears, finger bones (relaxed, gripping handles, cupping boxes).
- Assets: Poly Haven CC0 (`ph_assets.txt`, fetched on the runner), MakeHuman CC0, Sketchfab CC BY models in `assets/sf` (see `CREDITS.md`).
