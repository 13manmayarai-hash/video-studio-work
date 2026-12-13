# Art director notes, v4 (to the builder)

**Overall:** this is a real step up. The map, i12 and i11 now read at a glance, and the exterior world is consistent. What still breaks the illusion:
- **Gang heads.** They read as red berries in x04 and as pale eggs in x13.
- **Hands and props.** There are floating or oversized hands with no grip (x09, x10, i06b, i12b).
- **Continuity.** The red aspect is lit before the battery is connected (x03b), and Mills's face is gang-red (x08b).

## Shot by shot

**MAP: APPROVE.** Land and sea now separate, the pin is red with its ring, and the black disc is gone.
- Minor: the route is cream-white, not amber. Set the emission colour to (1.0, 0.55, 0.15) and strength ×1.5.
- Hide the white vertex squares along the line.
- Push the pin head to pure red (0.8, 0.05, 0.03); it reads salmon.
- Cut the grid alpha to 0.15.

**x02: FIX (minor).** The signal is readable and the broadleaf treeline is good.
- The cage is an empty wire rectangle floating left of the post with no floor, and its ladder ends in mid-air. Add a 0.6×0.6 m grated deck at z = cage base, tied to the post with two stays.
- The lens hoods are invisible at this size. Lengthen them to 0.25 m with a top-half visor.
- 60% of the frame is empty sky. Retarget the camera 1.5 m lower, or use lens 50 on the head.

**x03b: FIX.**
- The **red lens at the bottom is already lit.** The battery comes in the next shot, so `sig_red` emission must be 0 here.
- The glove reads as a grey hand. Model a separate brown leather glove (0.12, 0.06, 0.03, roughness 0.5) stretched over the hood, and pull the hand clear by the end of the shot.
- Hoods are full tubes. Cut them to a top-half visor to match x02.

**x03c: FIX.**
- At the start, the gloved hand hovers about 10 cm from the clips, which lie dead on the deck. Pose the hand closed on the red clip at frame 1 and animate it to the terminal by frame 40.
- The deck reads as a grey plane with a hard edge at bottom left. Add a grating texture and a 3 cm thickness.
- The end tilt (t5b) is good, but the lit red reads as a hollow tube. Put an emissive disc lens at 0.02 m inside the hood mouth, with a slight fresnel.

**x04: FIX.**
- The train pinprick works.
- The gang reads as **six red berries on a lit hedge.** Lower the hedge to shoulder height (−0.4 m), and give every figure a dark cap or a hood rolled up as a beanie so only face slivers show red.
- Raise the figure count to 9, with shoulders visible.
- The hedge face is over-lit by a fill. Cut it 60%.
- The pale concrete "kerb" strip beside the hedge reads as a platform. Re-material it as ballast shoulder or grass.
- The signal still throws no red pool on the rails. `sig_red` spot energy ×4, aimed at the Up rails.

**x08: REDO.**
- Still no Mills shoulder or cap; only a white hand sits at bottom right.
- The centre-pillar hotspot is still there. Delete or aim away the cab fill at about (0, 0.3, 2.4).
- The dials are white; make them black with white ticks.
- A dark cylinder floats at bottom left.
- Place Mills (BR cap) on the right third, 0.5 m from the lens, silhouetted. Keep the red signal on the centre third.

**x08b: FIX.**
- The face is uniformly red, so it reads as **gang**. Mills is a white mannequin. Make the red a single spot from frame left (energy rising 0→40 W) and add a cool 2 W rim on frame right, so the white base shows.
- The cap peak cuts through the eyes and glows like a visor. Raise the cap 3 cm, tilt it back 8°, and set the peak to matte black (roughness 0.8).

**x09: REDO.**
- A disembodied hand perches on top of a brown pole and does not grip it.
- Model the vacuum brake valve: a horizontal handle on a brass quadrant.
- Set `HAND_CURL` 1.3, parent the hand to the handle, and rotate it 40°.
- Add a navy serge cuff.
- Light the knuckles from the signal (a red rim).

**x10a / x10b: FIX.**
- The arms are inflated black pillows about 1.5× scale. Fix the shoulder and forearm scale and widen the elbows less (pose like a man pulling on a balaclava).
- The hood is a glossy hard helmet with a brow slit, and the eyes are covered. Set roughness to 0.9 and sheen to 0.1, and add a cloth-sim or shape-key fold.
- Move the slit down 4 cm onto the eye line.
- The face key is good. The leaf in the foreground is good.

**x13: REDO.**
- Heads render **pale grey**. The hoods need the navy material (0.012, 0.012, 0.015). Check that the material is actually assigned; it looks like the default.
- They still walk away from camera in a single queue.
- Apply the v3 poses: 8 figures, rotz toward the cab, 3 half-risen, a pickaxe handle.
- The foreground nettles and the low camera are good; keep them.

**i06: FIX.**
- Better: the sorters vary and the read is cleaner.
- The right-wall "sacks" read as hanging white torsos. Apply `hessian_230` and tie the necks, scaled to 0.6 m tall.
- Still a barrel vault with centre saucer lights. Use roof 0.2, and one shaded 40 W lamp per sorting frame.
- The front figure's head is dark grey. Use the postal white material.

**i06b: REDO.**
- A featureless pale tube enters an empty pigeonhole: no hand, no letter, no cuff. Pull the camera back 15 cm, show the hand holding a letter (0.14×0.09×0.002, not brick-thick), and add a rolled shirt cuff.
- Thin the existing letters to 2 mm.

**i07: FIX.**
- Exposure is now good.
- The sacks are oversized beanbags (about 1.4 m) with red "corks". Scale them to 0.8 m, use grey-white canvas, set the seals to lead grey, and add paper tags.
- The ceiling is wood planks while i06's is cream: match the coach profile and material.

**i11: APPROVE for test. The brightening works; the farmhouse now reads.** Polish:
- The windows are flat glowing slabs. Add half-drawn curtains and a dim interior plane 0.3 m behind the glass.
- Drop the emission ×0.6 and add one area light per window that throws a warm spill on the ground.
- Kill the hard black rectangle in front of the door.
- The left barn is a flat beige card. Use corrugated dark metal.
- The yard is still a flat grey slab. Swap to `gravel_floor_02` with ruts.
- Check that the brightening came from moon and practicals, not an exposure bump (keep 0.3).

**i12a: APPROVE with fixes.** The OS map, battery callback and lamp key are lovely.
- A **disembodied red finger** floats at the top centre. Attach it to an arm or delete it.
- The left red hand should hold the pencil.
- The grey card at the left edge floats. Drop it onto the table.

**i12b: FIX.** The "hand" is a single red finger capsule. Use a full red hand holding a pencil, with the tip on the red line, and animate the line drawing.

**i12c: APPROVE.**
- Put a PIL signal sketch (4-aspect head, arrow, "6V") on the blank white sheet.
- Match the battery colour to x03c (yellow).

**i14: FIX.**
- Players are present, the lamp key works, and the teapot carries continuity from i12.
- The board is a blank green square with scattered pale cards. Apply the board texture and make the notes coloured (£5 blue, £1 green).
- The two players are clone poses (same head tilt). Turn one 20° toward the other.
- The camera is at eye level. Use the v3 low move.
- The bottom-right red hand is empty. Give it a note.
- The brick wall versus i12's dark wall: match them.

## Checklist failures

- #1 (noun shown): x03b glove, x09 brake, i14 money.
- #6 (continuity of the 1963 story): x03b red lit early, x08b gang-red driver.
- #8 (floating objects, clones): x02 cage, x03c deck, i12a/b finger, x08 cylinder, i14 clone poses.

## Ready for 640×360 animation tests (frames 1/50/100)

MAP, x02 (after the deck fix), i11, i12a, i12c, x03c end tilt.

## Still re-test as stills first

x03b, x03c start, x04, x08, x08b, x09, x10a/b, x13, i06, i06b, i07, i12b, i14.
