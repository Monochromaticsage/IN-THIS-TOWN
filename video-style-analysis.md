# Visual analysis of the 3 reference videos

| File | Channel | Story | Length | Views |
|---|---|---|---|---|
| snaptik_7712875729075162407 | Zay | Loyalty % over everyone's head | 2:24, 30 fps | 1.5M |
| snaptik_7713286033697246503 | HUSS HERO | Every hush gives you $1 | 1:06, 24 fps | 1.2M |
| snaptik_7706894821323033889 | Zay | Everyone watches "In this town" videos (an ad for his academy) | 1:48, 30 fps | 8.9M |

All three are 576×1024 vertical (9:16).

## 1. Editing rhythm (the most important part)
- **One shot per sentence.** Scene-cut detection found a new shot every **~2.0 s** (the loyalty video has 68 cuts in 144 s; hush $1 has 46 in 66 s, about every 1.4 s).
- The cut lands exactly when a new line of narration starts. The picture shows **literally what the words say** ("grandma" means a shot of grandma, "sausage" means a close-up of the sausage, "8 AM" means a close-up of a clock at 8).
- There are no transitions, fades or zooms between shots. Every cut is a hard cut.
- No dead air. The narration never stops, so the video is always moving.

## 2. Camera
- **Each shot is a 2-second clip with slow camera movement:** a push-in (dolly forward), a slight orbit or a slow pan. The camera is never fully static.
- Mostly **eye-level, low-angle "kid's view" shots**, with characters framed from the waist or chest up.
- Frequent **extreme close-ups** for reactions (a shocked face with white eyes) and for objects (burger, clock, piggy bank, loyalty bubble).
- **Wide establishing shots** for "the whole town" moments (aerial views of rows of houses, the street, the town hall).
- Shallow depth of field in the Zay videos (blurry background), a soft "toy" look.

## 3. Art style
- **Roblox-style blocky characters:** a square head, a simple painted face (dot eyes, curved mouth), square torso and arms, no fingers. The dog is blocky too, with big shiny anime eyes.
- **Bright, saturated pastel world:** mint-green and pink houses, very blue sky with puffy clouds, round lollipop trees, a white sidewalk, a picket fence.
- Clean, simple shapes and almost no textures. Soft global lighting with gentle shadows.
- **Floating UI over heads:** the story's "rule" is shown visually (a green speech bubble with a heart and "100%", a "$1" sign). It turns orange or red when the number drops.
- Props are oversized and readable (giant burger, giant clock, BANK and TOWN HALL signs written in big letters).

## 4. Movement and animation
- Simple, bouncy animation: walking, waving, pointing, a fitness trainer curling dumbbells, a dog running.
- Expressions change on the painted face (smile, then shock with wide white eyes, then a frown).
- Physical gags: the bank explodes into rigid blocks, a wave of money rolls toward the houses, money rains from the sky.
- The two channels do it differently:
  - **Zay (2 videos):** a soft, glossy, slightly dreamy look and smooth camera moves. Zay says in his own video that they are "brought to life with **AI**" (he sells a course called Block Frame Academy). They are AI image-to-video clips: first a still image is generated, then it is animated into a 2–5 s clip.
  - **HUSS HERO:** flatter lighting, hard-edged low-poly models, real rigid-body physics (the bank breaks apart into blocks). This looks like a **real 3D scene** (Blender or Roblox Studio) with simple animation.

## 5. Captions
- **One word at a time** in the centre of the screen (slightly below the middle), synced exactly to the voice.
- Zay: thick rounded bold font, **yellow** fill with a black outline, and some keywords bigger ("percentage", "morning", "academy").
- HUSS HERO: smaller white text with a black outline.

## 6. Story structure (the same in all 3)
1. **0–3 s, the hook:** "In this town, [rule]."
2. **3–40 s:** 3–5 quick funny examples of the rule (dog, best friend, grandma, mailman, mayor).
3. **Turn:** "But my parents were always different… until last Monday."
4. **Mystery and escalation:** the narrator investigates, or things get out of control.
5. **Twist or climax:** often a double twist (mom and dad are both secretly eating fast food), or the hero saves grandma.
6. **Last line is a punchline or a loop** ("Sorry, mom." / "So I started over. Huss!") that sends you back to the start.

## 7. How to copy it (production pipeline)
1. Script: around 150–350 words, split into one sentence per shot.
2. Shot list: one visual for each sentence (40–70 shots).
3. Visuals, one of two routes:
   - **A. Blender (HUSS HERO look):** build a reusable blocky character rig, a town kit (houses, trees, street) and props, then render each 2-second shot with a slow camera move. This is free and works the same way every time, but it is slower to build at first.
   - **B. AI image-to-video (Zay look):** generate a still for each shot in the same style with the same character, then animate it into a 2–3 s clip. This is faster and gives the glossy look, but it costs credits per clip.
4. Voice: ElevenLabs text-to-speech with timestamps (a female voice this time).
5. Captions: word-by-word, timed from the ElevenLabs word timestamps.
6. Assembly: ffmpeg stitches the clips to the voice timing at 1080×1920, adds captions, a light background beat and sound effects.
