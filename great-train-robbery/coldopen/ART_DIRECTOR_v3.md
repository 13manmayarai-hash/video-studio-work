# Art director notes, v3 to v4 (to the builder)

Verdict: the shared exterior world is the right fix and it works: x02, x05 and x13 now look like the same place. What still reads as "not Blender, not taste" is four things: (1) the interiors are lit and furnished like empty test rooms; (2) the hero shots have no people doing anything (the board-game table has no players, the brake shot has no brake, the hood shot has no hood); (3) the track, ground and trees read as a model railway in a pine forest, not Buckinghamshire; (4) the VO says "embankment", "climbs up the post", "pulls a leather glove over the green lamp", "wires a battery" and "fifteen men", and we show none of these. The x04 moving test has no visible train light in any of frames 1, 50 or 100.

## 1. Shots, ranked by visual impact

**1. i14 board game: REBUILD.** Right now it is a daylit empty room with a pale tray and post-it cards. Cause: `kitchen()` leaves `dawn` (260 W) and `sunbeam` (900 W) on. i12 dims them, i14 doesn't. Changes:
- Delete both lights for every night kitchen shot.
- Key: the oil lamp. Add a 60 W point light inside the glass at (0.75, 0.32, 0.95), colour (1, 0.62, 0.3), radius 0.03, and raise the flame emission so it reads. Add one 5 W cool fill from the window.
- Add three seated gang members (red mannequins, shirtsleeves, **bare hands, no gloves**). This contrasts with the gloves at the track and sets up the fingerprint payoff. Keep them mostly cropped and soft: forearms, a beer bottle (`wine_bottles_01` retinted brown) and a cigarette with a thin volume smoke wisp.
- Board: a new PIL texture. 40 squares, four corner squares, coloured property bands, and a darker centre with two card stacks. No text and no brand tokens. Add small green houses and red hotels as boxes, plus generic pawns.
- Money: the story is that they played with real money. Make PIL textures for 1963 £5 (blue), £1 (green) and 10s (red-brown) notes: right size, guilloche linework, no portrait or text. Stack them in bundles with paper bands and lay some fanned in a hand.
- Camera: `move((0.75,-0.55,0.98),(0.55,-0.35,0.93),(0.22,0.02,0.80),(0.18,0.05,0.79), lens=50, dof=(0.55,2.0))`. That is low across the board.
- Action: the dice tumble to rest in the first 0.8 s, then a red hand slides a £5 note onto the board. End with a rack focus to a glossy smudge on the board corner; this is where the edit's fingerprint glow goes.

**2. x04 the hide-out: REBUILD the composition.** The gang sits in a bare clearing on bright gravel in front of a hedge wall, shot from behind. It is not "crouched in bushes". Changes:
- Fill the `gang_clear` zone with `nettle_plant`, `fern_02` and long grass so the figures are hidden to chest height. Put a near leaf mass 0.6 m in front of the lens for foreground framing.
- Raise the gang from 5 to at least 9 figures, staggered in depth (y 3 to 14). The VO says fifteen.
- Camera at crouch height: `move(g(-8.9,12.5,0.75), g(-8.6,11.6,0.80), (1.2,-60,1.0), (1.0,-60,1.05), lens=40, dof=(2.6,2.8))`. This puts the track's vanishing point on the left third and the heads on the right.
- Signal: its lamps face down-line, so from here the head is just a black box. Raise the red `sig_red` spot energy so it throws a visible red pool onto the Up rails.
- Train light: no light appears in any of frames 1/50/100. The loco at y=-230 is lost in mist and blocked by the frame centre. Animate it from y=-150 to -80. The marker lamps must read as a 2-3 px pinprick at frame 1 and as two separate lamps by frame 100. Check with `mist_d=0` before the final render.
- One figure turns his head toward the light at about 60% of the shot.

**3. i06 sorting van: REBUILD.** It still reads as a tunnel or wine cellar with three clones. Changes:
- `mk1_profile(..., roof=0.32)` gives the deep vault. Use roof ≤0.2 with side walls to 2.1 m.
- Replace the brown seat-like panels on the +X wall with black iron bag racks holding **open** hessian sacks hung by their necks.
- Lighting: one lamp per sorting frame (warm-white, 40 W, small shades) instead of a centre row of saucer lights.
- 6-8 sorters with varied poses: reaching high, reaching low, reading an envelope, tying a bag. Use shirtsleeves and waistcoats, not boiler suits.
- Split into two shots:
  - a) ECU of hands flicking letters into pigeonholes, about one every 0.6 s. Lens 50, f/2, camera 0.45 m from the hand.
  - b) Aisle, lens 28 not 24, a 1.2 m dolly at 1.45 m height, background men soft.
- Coach sway: camera roll ±0.4° at about 1 Hz, and the hanging bags swing in phase.

**4. Track, ground and trees (every exterior): FIX the world once.**
- Ballast:
  - Fill the crib to 2/3 of the sleeper height and add a 1:1.5 shoulder.
  - Scale `rocky_gravel` so 1 m shows about 25 stones.
  - Add a dark oily strip down the four-foot.
- Sleepers:
  - Jitter spacing ±2 cm, height ±1 cm and rotation ±1°.
  - Vary their colour.
  - Model the chairs and keys visibly at rail level.
- Trees: Buckinghamshire is broadleaf. Cut the near `fir_tree_01` to 0 and far firs to ≤10%. Use `TREE_SPOTS` crowns (rounded canopies) for the treeline.
- Ground: `ground_mat` renders beige at a distance (x01, i11). Tint `leafy_grass` to about (0.06, 0.09, 0.04) and make it dominant.
- Embankment: the VO says "embankment". Invert `bank_h` so the fields sit about 3 m below the track and the gang crouches on the slope with their eyes near rail level. It is one function, everything follows it, and it makes x04 and x13 far stronger.
- Exposure: lock it at 0.3 for all exteriors (it currently varies 0.2-0.4) and grade in the edit.

**5. Map intro: FIX.** It is flat and does not grab attention. Land and sea are the same value, the grid is too bright, and the pin is white.
- Land should be 2 stops brighter than the sea, with relief. Grid at 15% opacity.
- Make the route a hot amber line with a moving "train-head" comet, drawn from Glasgow over 0-2 s.
- Pin: red head with a pulsing ring.
- Remove the black disc under the pin and the black slash artefact across Wales/Cheshire.
- Open low and close on the line racing toward the lens, pull up to reveal Britain, then dive into the pin. Total 3 s, then match-dissolve the pin into the signal's green dot in x01.

**6. x13 gang faces the train: FIX.** They stand in a straight queue in the cess with egg-like hoods. Changes:
- Hood material: near-black navy wool (0.012, 0.012, 0.015), sheen 0.1, with an eye slit showing the red skin. Kill the rim halo.
- Give the figures trousers; the legs read as bare red.
- Poses for 8 figures: 3 half-risen, 3 standing, 2 moving down the slope. Face them at the cab (-2,-9): rotz ≈ 18° for a figure at (-7,6). One carries a pickaxe handle.
- Backlight them only from the marker lamps and the lit TPO windows.
- Camera: low on the slope, `g(-9.5,3.0,0.9)` to `g(-9.3,3.4,1.7)`, rising with them. Target (-2,-9,2.2), lens 32.

**7. i11 farm: REBUILD the surroundings.** A box house on a grey car park.
- Ground: rolling terrain with `leafy_grass` plus a gravel/mud yard and a rutted lane.
- Add:
  - a five-bar gate in the foreground;
  - a barn with a corrugated roof;
  - an ex-army lorry and two Land Rover silhouettes (box-modelled);
  - broadleaf trees behind.
- Window: half-drawn curtains, warm spill on the ground, and the upper glass catching the moon.
- Hide the plane edge on the right.
- Camera: `move((x,y-22,z+1.4)…)` from behind the gate bars, push in 2 m, lens 35 to 40.

**8. x08 Mills sees red: REBUILD.** There is no driver in a shot that is "from behind the driver". The train is already stopped 9 m from the signal.
- Put the camera over Mills's left shoulder, with his BR cap and ear in silhouette on the right third.
- Parent the camera to the loco group, then animate the loco from y=-120 to -60 so the red grows from a dot.
- Kill the hotspot on the centre pillar.
- Gauges: black dials, white ticks, brass bezels, a 2 W gauge lamp.
- The black headcode boxes must sit below the track's vanishing point.
- Add a second shot, x08b: a CU of his eyes and cap peak, with red light rising on his face.

**9. x10 hoods: FIX.** It is unreadable: 95% black, hands up like a surrender, no fabric.
- Lens 50 on one man, 3/4 front.
- Animate the hood mesh from 0.25 m above the crown down over the face over 1.5 s, with the hands following its rim.
- Raise the key on the hood to about 3× its current level. The warm light should come only from the train, through the leaves.
- Show two more men soft behind.

**10. i12 the plan: REBUILD.** It is nearly black, and the blob map looks like a fantasy map.
- Map: a PIL OS-style texture with a field grid, thin contours, a road, the railway with tick-marks, a bridge symbol, and a red pencil ring at the signal.
- Add a ruler, pencil, timetable sheets, a pocket stopwatch, a 6 V lantern battery with croc clips (a callback to x03c), and an ashtray.
- Light: the lamp at 150 W equivalent in the frame edge. The table centre should be about mid-grey.
- Three shots:
  - a) a red hand traces the route in pencil;
  - b) the battery and the signal sketch;
  - c) the stopwatch ticking on the timetable.

**11. i07 HVP coach: FIX.**
- Expose up: the sacks currently read as pillows.
- Move the bulb out of the top of frame.
- Sacks: grey-white canvas, drawstring necks, swinging label tags, lead seals.
- Add two GPO men sitting on the sacks.
- Low dolly 1 m along the aisle, with the sway matching i06.

**12. x03a/x03b, plus a new x03c: FIX.** "A man in a boiler suit climbs up the post and pulls a leather glove over the green lamp. Then he wires a battery to the red one."
- Costume: a one-piece boiler suit with long sleeves, dark navy, not bright blue bib-and-brace.
- x03a: start with his feet on the ladder; he climbs into frame. Dim the white platform floor.
- x03b: he stretches a **brown leather glove over the lens**, not wearing it. The empty glove stays hanging, with a thin green leak. Frame so the **red** lens is in shot, not the amber.
- x03c (new): CU of croc clips snapping onto the terminals of a square lantern battery on the platform. The red aspect blooms on.

**13. x02 signal: FIX.** It reads as a road traffic light.
- Make the lens hoods 0.25 m long, top-half visors.
- Add a blank enamel number plate and a signal-post telephone box at the base.
- Give the cage platform a hooped ladder.
- Add x02b: an ECU of the green lens for "right now, it's green".

**14. x05 rail level: FIX.** The ballast is flat black.
- Use the track fixes from item 4.
- Period accuracy: 1963 BR diesels had no car-style headlight. Set `beam` ≤300 W and wide, and let the two marker lamps plus the lit headcode panel carry it.
- Animate the loco from y=-120 to -40, with a slight camera shake growing at the end.

**15. x09 brake: FIX.** The hand hovers over a bar.
- Model a proper vacuum brake valve handle.
- Set `HAND_CURL` ≥1.2 so the fingers close round it.
- Parent the hand target to the handle and rotate the handle 40° over the shot.
- Show a dark serge uniform cuff and a red glint on the knuckles.
- Put the vacuum gauge needle dropping, soft in the background.

**16. x01 aerial: FIX.** It reads as a beige desert with hard moon shadows and the world's edge visible at the top.
- Use the item 4 ground and trees.
- Field patchwork: stubble gold and pasture, all dark.
- Moon `angle` 3° (softer shadows).
- Lower the camera end to (14,-38,16), or add a mist falloff so the terrain edge never shows.

## 2. Continuity

- Exteriors: one `world()`, one exposure (0.3), one moon angle and one mist density. A waning gibbous moon (4 days past full) high in the south at 3 a.m. is accurate. Use a cool moon key everywhere and keep warm light only for practicals.
- Interiors:
  - i06 and i07 share the coach profile, the sway and a warm-white lamp colour (1, 0.8, 0.55).
  - i12 and i14 are the same kitchen at the same hour, so use the same lamp key and the same dark window.
- Costume:
  - gang: dark clothes, gloves on at the track, no gloves at the farm;
  - signal man: boiler suit;
  - Mills: BR uniform and cap;
  - postal staff: pale mannequins in shirtsleeves.
- The train: the same loco in x04/x05/x08/x10/x13, with marker lamps only and the same headcode-panel glow.

## 3. Choreography and timing (narration seconds; median about 3.4 s)

| Time (s) | Shot | What moves |
|---|---|---|
| 0.0-3.0 | MAP | Route draws, comet, pin pulse |
| 3.0-6.1 | x01 | Slow descend |
| 6.1-9.3 | x02 | Push toward the head |
| 9.3-12.8 | x02b | Green lens, slow push |
| 12.8-15.4 | x03a | Climb |
| 15.4-18.0 | x03b | Glove over the lens |
| 18.0-21.0 | x03c | Clips, red on |
| 21.0-24.6 | x04 | Light appears, head turn |
| 24.6-27.8 | x05 | Lamps grow |
| 27.8-31.0 | i06a | Hands sorting |
| 31.0-33.6 | i06b | Aisle dolly |
| 33.6-36.3 | x06 (new) | Low exterior: loco and the coach behind it slide past; lit windows strobe |
| 36.3-40.4 | i07 | Sacks dolly |
| 41.2-44.6 | x08 | Red grows |
| 44.6-48.4 | x08b | Mills's face, red rising |
| 48.4-50.4 | x09 | Hand pulls the brake |
| 50.4-53.2 | x10a | POV through leaves: the train slides to a halt |
| 53.2-56.8 | x10 | Hood pulled on |
| 56.8-71.1 | i12a / i12b / i12c | About 4.7 s each |
| 71.1-74.3 | x13 | They rise |
| 75.1-79.5 | x01b | Pull-up from the stopped train |
| 79.5-84.0 | i11 | Push through the gate |
| 84.0-88.5 | i14 | Dice, note, fingerprint |
| 89.3 | Title | |

Every shot moves: either a push of 3-6% of the distance, or a drift of ≤0.5 m. Figures breathe (keep `alive()`, but raise it to 2.5° plus a head turn). Practical lamps flicker ±8% with noise.

## 4. Asset wishlist (only where it fixes something visible)

- Already fetched, use more:
  - `nettle_plant`, `shrub_01/03/04`, `fern_02` for the hide-out;
  - `hessian_230` for the sacks;
  - `Lantern_01`, `cardboard_box_01`, `wooden_crate_01` for the farm;
  - `gravel_floor_02` for the yard.
- To fetch (verify the ids with `ph_get.py`): broadleaf trees `island_tree_01/02`, and a corrugated metal texture for the barn.
- Procedural builds:
  - PIL: banknote, board and OS-map textures;
  - modelled: lantern battery and croc clips, glove, hood with eye slit, BR cap, vacuum brake handle, five-bar gate, lorry/Land Rover silhouettes, signal hoods and telephone, bag racks.

## 5. Pre-render checklist (every shot)

1. Does the frame show the noun or verb in its VO line (glove, battery, brake, hoods, fifteen men, embankment)?
2. One motivated key. Name the practical, and check that no unmotivated daylight source is left on.
3. The subject is readable: mid-tones around 0.18 on the subject at the intended exposure, checked on a phone-brightness monitor.
4. There is foreground, midground and background depth (leaves, figure, light).
5. The camera moves (a→b differs); figures and practicals are alive.
6. 1963 check: no headlights, no modern signage, correct costume, gloves on or off as the story needs.
7. Continuity: same exposure, moon and mist (exteriors), or the same lamp colour (interiors), as the neighbouring shots.
8. No plane edges, floating objects, clone poses, or halo rims on the figures.
9. Render a 640×360 animation test at frames 1/50/100 before any full-res still.
