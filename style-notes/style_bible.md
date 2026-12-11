# Style bible: investigative 3D documentaries
Built from 8 references:
- reference video 1, the AI mannequin heist film;
- 7 channels from `reference-video-stills.zip`: 427 stills plus 7 transcripts.

## 1. What the references are
| # | Channel / video | Look | Can I build it in code? |
|---|---|---|---|
| A | Immersive Past: Hitler's Last Soldier | Dark relief maps with portrait pins, B&W archive photos with small source captions, "STILL MISSING" counter cards, date stamps | **Yes, easily.** Maps from free data; archive photos from public-domain libraries |
| B | Primal Space: Europe's Smartest Criminal | Toy-like low-poly town, translucent orange/teal "ghost" people re-enacting events, paper maps with route lines | **Yes** |
| C | Brew: prison escape | Cartoon narrator character, mannequins, mugshots, news clips | Partly. The news clips are copyrighted |
| D | Kaktus: 22 July | Grey miniature-model city, blue figures (victims), a figure with a red head (perpetrator), torn-paper chapter cards, corkboard | **Yes** |
| E | Atrium: Soviet Gulags | Game-engine photoreal humans (Unreal/MetaHuman), snow, mines | **Not to this standard.** Realistic faces are the hardest thing to do |
| F | Shortary: Greatest Hack | Dark 2.5D sets, green terminal screens, red-lit figures, lots of TV news | Sets yes; news footage no (copyright) |
| G | fern: Holocaust Architect | **Glowing x-ray figures on black, colour-coded** (blue = hunters, red/gold = targets), point-cloud environments, archive B&W | **Yes. This is the strongest fit for code** |
| H | Ref video 1 (mannequin heist) | AI-generated photoreal mannequins | Look achievable in Blender; scale is the problem (~350 shots) |

Key finding: references A, B, D, F and G are hand-built 3D or motion graphics (Blender/Unreal/After Effects) plus archive material.
That is the same kind of work I do, so their looks can be reproduced by code without AI images.

## 2. Shared rules
1. **No realistic faces for re-enacted people.** They are stylised instead: mannequins, glowing figures, translucent ghosts, or blank grey figures.
   Real faces appear **only** in real archive photos and mugshots.
2. **Characters are colour-coded** so viewers can follow them without faces:
   - hunters / police = blue;
   - criminal / target = red, orange or gold;
   - bystanders = grey or teal.
3. **Cold open in the middle of the action**, starting with a date and a place: "September the 21st, 1945, Deming, New Mexico."
   In the opening 45 seconds:
   - the hook;
   - the stakes;
   - the question the film will answer ("So how does a wanted man live openly… and why did he turn himself in?").
4. **Date and place stamps** in the top-left whenever time jumps.
5. **Maps tie the film together.** They are dark or paper-textured, with a round portrait pin per person, dotted travel lines and labels.
6. **Archive photos and footage** come with a tiny source caption bottom-left, e.g. "GERMAN PRISONERS, TUNISIA · MAY 1943 · NATIONAL ARCHIVES".
7. **Graphic devices:**
   - counters ("2,222", "12 STILL MISSING", "1 LEFT");
   - name cards;
   - corkboards with string;
   - handwritten notes;
   - torn-paper chapter titles ("CHAPTER 1: THE VANISHING POINT").
8. **Sets lean dark**, with one motivated light per scene: a lamp, a headlamp or a window.
9. **Ending:** an epilogue, often a rhetorical question on a dark card ("Why did he give himself up, when nobody was looking for him any more?").

## 3. Script and pace
- Length: 13–45 min. Most are **15–20 min**.
- Narration speed: **140–182 words per minute**, typically about **160 wpm**. So 2,400–3,200 words per 15–20 min.
- Style:
  - present tense in the cold open;
  - short declarative sentences;
  - sensory detail ("Cuffs dig into his flesh. The air smells of unwashed bodies.");
  - a mini cliffhanger every minute or two.
- A new visual every ~3–5 s (ref 1: median 3.8 s).
- The picture shows exactly what the narrator says at that moment.
- Sponsor slot at 1–3 min in most (ignore for us).

## 4. Rights rules
- Use **public-domain archives only**: US National Archives, Library of Congress, Wikimedia Commons (PD/CC files), FBI records.
  The Library of Congress and Wikimedia can be reached from this environment.
- **No TV news clips** (CNN, NBC, ABC…). They are copyrighted. References C and F use them heavily; we won't.
- We use these looks for our own films and never copy a channel's titles, logos, graphics packages or story order.

## 5. Recommended house style (my proposal)
A mix of **G + A + D**:
- **Re-enactments:**
  - glowing colour-coded figures, built procedurally in Blender;
  - point-cloud / miniature-model environments.
  - These look premium, need no realistic faces, and render far faster than photoreal scenes.
- **Context:** dark relief maps with portrait pins and travel lines.
- **Proof:** public-domain archive photos, with slow push-ins and source captions.
- **Graphics:** date stamps, counters, name cards, torn-paper chapter cards.
- **Sound:** narration at about 160 wpm (Kokoro voice, or the user's own), a low drone score, and sparse sound effects.
