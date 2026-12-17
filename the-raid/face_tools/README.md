# Singh's face from a reference head sheet

Built Dec 17 from Rajiv's 8-view head sheet (`assets/singh_ref/head_8views.png`, an AI reference picture he made for modelling).

1. `split.py` cuts the sheet into 8 views.
2. `lm2.py` finds face landmarks (MediaPipe face landmarker, model `face_landmarker.task`).
3. `facecap.py` renders the code-built head from 6 directions (orthographic) and writes `cams.json`.
4. `facelm3d.py` lifts the front landmarks to 3D on the head and projects them into each view with a visibility flag.
5. `warp.py` warps each photo onto its matching render view; `cmatch.py` matches skin colour to the front view.
6. `rlib.photo_face()` projects the warped views onto the head at build time and blends them by how squarely each surface faces each view. `rlib.hair_strands()` adds particle hair; the hair cap is trimmed back to the photo hairline.

Outputs live in `assets/singh_face/` (w_*.png + cams.json).
