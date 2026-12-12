---
name: video-pipeline
description: Make history / true-crime explainer videos the way this studio does — fact-checked script, mannequin "actors" rendered in Blender with MakeHuman CC0 bodies and clothes, music and sound effects per story stage, and narration in a cloned voice. Use for any new video, scene, still, sound test or narration in this repo.
---

# Video pipeline

The studio makes narrated documentary-style videos (e.g. *The Great Train Robbery*).
Everything visual is built in code or from free CC0 / public-domain material.

## House rules (non-negotiable)

1. **No AI-generated images or video.** Visuals are 3D renders (Blender), code-made graphics,
   or public-domain archive material. No GPU is assumed: render on CPU.
2. **Facts must be honest.** Every script carries a fact-check table (claim → source → status).
   Say "months", not "years", if that's what the record says. No invented quotes.
3. **Archive footage/photos: public domain only** (Wikimedia Commons PD, Library of Congress, FBI/DOJ
   public records). No TV-news clips.
4. **Don't copy other channels.** Reference videos are for studying pacing/style only — never copy their
   titles, graphics, frames or transcripts into our work.
5. **Licensed audio:** Epidemic Sound *preview* MP3s are for private tests only. Final videos need the
   paid-plan downloads (WAV for SFX; full mix + stems for music).
6. **Never put API keys or tokens in files or chat.** Cloud sessions get keys as environment network
   secrets (ElevenLabs, Epidemic Sound).
7. **Look before you claim.** Open every render / check every audio file's levels before calling it done.
8. **Don't render on Kaggle or paid services without the owner's go-ahead.**

## Stages

### 1. Script — `great-train-robbery/` is the worked example
- Study the structure in `style-notes/script_breakdown_fern.md` and `style-notes/style_bible.md`.
- Shape: cold open (start at the most dramatic moment) → acts with plain-word headings → epilogue
  that lands the irony. Short spoken sentences, connecting words between beats ("But", "So", "Meanwhile").
- Dramatic irony works: let the audience know the plan's weak spot before the characters do.
- Export a VO-only text file (headings in CAPS are not read aloud), like
  `great-train-robbery/great_train_robbery_VO_v3.txt`.

### 2. Mannequin actors — `mannequin/`
Setup once per machine: `bash setup/setup_env.sh` (from the folder holding this repo) →
Blender Python at `realviz/.venv`, MakeHuman data at `mhdata/`. Override the data path with `MHDATA=`.

```bash
cd mannequin && ../../realviz/.venv/bin/python test_mh.py out.png 1600 900 64
```
Camera presets: `CLOSE=1`, `SIDE=1`, `HAND=1`; `NORENDER=1` saves `out/mh.blend` only.

- `mannequin.py` — body from MakeHuman CC0 base mesh (`assets/base.obj`), rig, `morph()` (use `MALE`
  plus some `maxmuscle`), `scale_hands(0.88)`, `relax_hands(0.45)`, `pose()` by bone aim vectors.
  Mannequin skin = matte warm grey-beige, real MakeHuman head with ears/jaw (`REAL_HEAD=True`).
- `mhclothes.py` — `fit()` wraps any MakeHuman `.mhclo` garment onto the body (skin weights by
  KD-tree, solidify, subsurf). Colour controls: `tint`, `hsv`, `dark_tint` (recolour darks only),
  `blue_to` (jeans), `red_to` (shirts), `weave` (fabric texture). Hidden body under clothes is removed.
- `test_mh.py` — the reference scene: "butler" (dark suit, fedora) and "robber" (field jacket, jeans).
  Copy it for new scenes; change outfits in `dress()` and poses via `pose()`.

What the owner has asked for (keep it):
- relaxed natural hands, hands not oversized, arms hanging straight;
- clothes in rich, period-correct (1960s) colours, not dull or washed out;
- a real face, jawline and ears; hats sized to the head, never covering the eyes;
- no weird face details, no "funny" hat shapes.

### 3. Sound — `great-train-robbery/great_train_robbery_sound_cue_sheet.md`, `sound/`
- Pick music per act and SFX per beat from Epidemic Sound (MCP search tools). Record track IDs in a
  cue sheet with a backup track per act. Where no exact SFX exists, note the stand-in honestly.
- Stage test: `sound/stages_video_build.py` turns stills into slow pan/zoom stages; mix each stage's
  music + SFX with ffmpeg (fades, delays, loudnorm to -16 LUFS). Check per-second levels so the drama
  stages are not quieter than the calm ones.

### 4. Narration — `voice/`
- Owner's voice: "Rajiv Prasad" (cloned in ElevenLabs). ElevenLabs Starter has a small monthly
  character allowance; when it runs out, use the free clone below.
- Free clone: Chatterbox (Resemble AI, MIT licence, CPU OK, ~4 s compute per 1 s of speech).
  `bash setup/setup_voice.sh` then:
  ```bash
  cd voice && HF_HUB_DISABLE_XET=1 .venv/bin/python gen_full.py ../great-train-robbery/great_train_robbery_VO_v3.txt
  .venv/bin/python qc.py     # flags sentences cut short or rambling (chars/sec outside 10–21)
  ```
  Better source (preferred): the owner's own narration-style recording. Clean it first with
  `voice/denoise.py in.wav out.wav` (DeepFilterNet; get the model from raw.githubusercontent.com/Rikorose/
  DeepFilterNet/main/models/DeepFilterNet3.zip into ~/.cache/DeepFilterNet/), then ffmpeg
  `highpass=f=75,equalizer=f=250:t=q:w=1:g=-2,equalizer=f=4500:t=q:w=1.2:g=1.5,deesser=i=0.35,
  acompressor=threshold=-26dB:ratio=2.5:attack=8:release=160:makeup=2,loudnorm=I=-18:TP=-1.5:LRA=7`,
  and cut a stumble-free 11-15 s stretch (Chatterbox only uses ~10 s). Compare candidates by voice
  similarity (Chatterbox `ve` embeddings vs a held-out stretch) and speech-to-text word match.
  After a full run, transcribe every sentence and regenerate weak ones (best of 3 takes).
  Reference audio: ~18 s clean clip of the owner's voice at `voice/ref/ref18.wav`. It is deliberately
  NOT stored in the repo. Make it from the owner's ElevenLabs voice sample (free, uses no characters;
  in the owner's Cloud environment the proxy adds the ElevenLabs key itself, so a dummy header is fine):
  ```bash
  cd voice && mkdir -p ref
  curl -sS -o ref/rec2.mp3 -H "xi-api-key: ${ELEVENLABS_API_KEY:-dummy}" \
    https://api.elevenlabs.io/v1/voices/P6ZTWfNar5FvSy2tPN0m/samples/Erz58fqLLsB2ANgSMAw9/audio
  ffmpeg -v error -y -ss 20 -t 18 -i ref/rec2.mp3 -ac 1 -ar 24000 \
    -af "highpass=f=70,loudnorm=I=-18" ref/ref18.wav
  ```
  (Voice "Rajiv Prasad" = `P6ZTWfNar5FvSy2tPN0m`; if the sample id changes, list it with
  `GET https://api.elevenlabs.io/v1/voices/P6ZTWfNar5FvSy2tPN0m` → `samples`.)
  Settings the owner approved: `exaggeration=0.45`, `cfg_weight=0.5`, sentences joined with 0.35 s
  gaps, 0.45 s extra between paragraphs, max ~220 characters per generated chunk.
  Test first with `gen_test.py` (3 lines, ~2 min) and let the owner listen before a full run.
  A full ~16,500-character script takes about 55–75 min on CPU: run it in the background.
  Delete flagged chunks in `out/chunks/` and re-run to regenerate just those.
  Deliver: per-act WAVs in `voice/out/`, plus loudness-normalised MP3s (`loudnorm=I=-16:TP=-1.5`).
- Chatterbox output carries an inaudible "AI-generated" watermark.

### 5. Assemble and check
- Cut visuals to the narration; music ducks under the voice; each act gets its own music + SFX.
- Before delivering: check frames from every stage, check audio levels per second, and tell the owner
  honestly what is temporary (preview audio, stand-in SFX).

## Cloud-environment notes
Network hosts these tools need (add to the environment's allowlist if blocked): huggingface.co,
us.aws.cdn.hf.co (model downloads; set `HF_HUB_DISABLE_XET=1`), audiocdn.epidemicsound.com (previews),
old-releases.ubuntu.com via package mirrors (MakeHuman data).
