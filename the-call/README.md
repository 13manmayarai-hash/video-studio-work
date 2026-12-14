# The Call (Nagarwala 1971): shot render on GitHub

Blender (bpy 5.3.1, Cycles CPU) scene code for the cold open of The Call, rendered in full 16:9 (`CALL_FULL=1`).
`render-jobs.json` splits the shots into small frame batches; `.github/workflows/render-the-call.yml` renders each batch on its own runner
and uploads the PNG frames as artifacts (kept 3 days). Frames are graded and assembled with the voice over outside GitHub.
See `CREDITS.md` for licences.
