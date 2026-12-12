# Cold open rough cut (v2)

The first 1:36 of the Great Train Robbery, timed to the approved narration v2 and following `../shot_list_v1.md` beats 1–12.

- `world.py`: the night railway (embankment, ballast, sleepers, rails, bushes, trees, mist, colour-light signal, Class 40 style loco, TPO coaches)
- `figs.py`: v7 mannequins in MakeHuman CC0 clothing; the skin is tinted by the script's colour code; hood = balaclava
- `shots.py`: one function per shot (s02 … s11); `render_all.sh W H SPP suffix [shots]` renders them (Cycles, CPU)
- `make_board.py`: generic board-game texture (no logo, no text)
- `edit.py`: assembly. Map (Natural Earth 1:10m, public domain → `britain_ne10m.json`), date card, £ counter, fingerprint glow, title, camera moves, crossfades, bloom/vignette/grain, and the sound mix
- `stills/`: the 1600x900, 128-sample renders used in v2 (v7 quality, v7-style key/rim lighting)

Build (from the scratchpad that holds the narration and preview audio):

    ./render_all.sh 1600 900 128 hi
    python3 make_board.py   # once, before s11
    VO=<narration>/00_cold_open.wav AUD=<preview audio dir> python3 edit.py gtr_cold_open_roughcut_v1.mp4

Temporary in v1: the music and SFX are Epidemic preview MP3s (private test only). The air release, the battery click, the low note and the title hit are synthesised stand-ins. The camera moves are pans and zooms over stills, not animated 3D.

v2 changes (owner feedback: "nothing like the stills", "why is the lamp man size"):
- Signal rebuilt to the owner's size reference: 4.5 m overall, slim 3-aspect head (0.45 m wide, 0.2 m lenses, green top / red bottom as on British signals), platform at 2.4 m. The 1.5 m backboard is gone.
- Every figure shot has a v7-style lighting rig (cool key, rim from behind); mist much thinner; renders at v7 quality.
- The robber wears leather gloves (hands only) instead of a dark-skinned stand-in.
- Edit crops from the full-size renders; grain and bloom reduced.
