# Style notes: reference video 1 ("The Man Who…", heist documentary)

These notes come from watching the whole 23:48 video: 145 frames sampled every 10 s, plus measurements of cuts and audio.
The narration was NOT transcribed: the speech model download was blocked by this session's network.

## Format
- 1280×720, 24 fps, 23 min 48 s. A true-crime story (a bank tunnel heist in Brazil, 2005) told in time order.
- Structure: cold open (the van and the "fake shop" front), then a "SIX MONTHS EARLIER" flashback, the planning, the dig,
  the break-in, the escape, the police investigation, arrests, and an epilogue ("15 Years").
- Narration runs almost without a break: only 5 pauses longer than 1.5 s in 24 min. Music sits underneath it.

## Look
- **All people are faceless white mannequins.** They wear real, detailed clothes: work shirts, hard hats, police uniforms.
  Some wear glasses or caps to tell them apart. There are no faces, so there are no expressions or lip-sync.
- **Photoreal environments**: a Brazilian street, a van, a bar, the tunnel, the vault, an office, a police station.
- **Lighting**: warm and cinematic. There are practical lights in the frame (hanging bulbs, headlamps, work lights),
  the backgrounds are often dark, and depth of field is shallow.
- **Colour by act**:
  - Planning: warm amber and brown.
  - Dig: terracotta, red earth, and the yellow of hard hats.
  - Vault: cold grey and steel.
  - Police: cool blue-grey.
  - Epilogue: soft daylight.
- **Many close-ups of hands and objects**: maps, notebooks with handwritten plans, blueprints, cash bundles,
  tools laid out, drills, gloves.
- **Aerial city shots** with a short text label or a measurement line ("256 feet").
- **Text on screen is rare and punchy**:
  - bold white italic for time jumps ("SIX MONTHS EARLIER", "FEBRUARY 2005");
  - green italic for names ("Luís Fernando Ribeiro") and durations ("15 Years").

## Pace and camera
- 358 shots, with a median shot length of 3.8 s (most between 1.9 and 6.6 s). There is a new picture every few seconds.
- Each shot is a short moving clip with a slow push-in or drift, and the figures move a little
  (digging, carrying sacks, writing).
- The visuals follow the narration literally: whatever is said appears on screen.

## Production notes
- The reference is almost certainly **AI-generated video**. Clues:
  - garbled text ("AWEDDENCE", "POLICERIALE", "EVEDENCE");
  - US dollar bills and a Honda interior in a Brazilian story;
  - shapes that morph between frames.
- To get this look WITHOUT AI images, we would build it in code with Blender:
  - Mannequins suit code-built animation well: no faces, no lip-sync, and simple poses.
  - Environments come from free CC0 assets (Poly Haven is reachable here) plus procedural modelling.
  - Rendering needs a GPU (the Kaggle notebook).
- Scale: about 350 shots for 24 min, so a pilot should be about 60 s (about 15 shots).
- Don't copy this channel's specific video, story beats or titles. Use the genre's look with our own stories.
