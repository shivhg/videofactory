# Loop films: learning log

This file records what we tried, what went wrong, why, and the rules we follow now.
Add to it after every attempt. Newest entries go at the bottom of the "Attempt log".

---

## 1. The goal

A short 3D-style kids' film, up to 30 seconds, starring Loop (11-year-old superhero, purple suit,
golden goggles, turquoise knot emblem, weaves ribbons of light). A runaway school bus heads for a
broken bridge and Loop saves it.

What matters most, in order:

1. **The physics and the story must make sense.** The bus moves the same way all the time, the
   bridge is where it should be, things do not jump, stop or change size between shots.
2. Loop looks like Loop in every shot.
3. Low cost. Lower picture quality is acceptable. Wrong physics is not.

---

## 2. Rules we follow now

### Story and staging

- **One map, written down before any picture is made.** Where the road is, where the river is,
  which way the bridge runs, which way the bus travels, where Loop is. Every shot is checked
  against this map.
- **The bridge is part of the road.** It runs in the same direction the bus travels. A bridge
  drawn across the bus's path (left to right while the bus drives "north") is wrong.
- **The bus never stops and never changes speed** unless the story says so. If the bus is visible
  in a shot, it must be moving in that shot, including when it is small in the background.
- **If something cannot be kept moving correctly in a shot, keep it out of the frame.** (The
  rooftop shot is about Loop. Do not show the bus behind him.)
- **Do not drop a story element.** If the bridge is the danger, the bridge must be visible in the
  rescue shots too. In attempt 2 the bridge appeared in one shot and never again.
- **Prefer side views for anything that moves.** A bus driving toward the camera only gets
  bigger; it reads as "the bus swells", not "the bus drives". Sideways motion reads as motion and
  can be measured.
- **Keep the camera on one side of the road** so the bus always travels the same way on screen
  (left to right).
- **Only one strongly yellow thing in the world: the bus.** Yellow buildings confuse both the eye
  and the checking tool.

### Making the pictures

- **Stills first, then video.** Make a still picture of the start and the end of each shot, check
  them, then let the video model animate between them. This is what stopped the bus from flying
  and the net from lying flat.
- **A shot with only a start picture can overrun.** The bus drove into the river that way. Give
  an end picture whenever the action must stop somewhere.
- **Make the end picture by editing the start picture**, so the place stays identical.
- **Say which way a vehicle faces** in every edit ("we still see its rear", "front on the right").
  Otherwise the image model turns it round.
- **A doubt about a still is a stop sign.** In attempt 2 I noticed the bridge ran the wrong way in
  the still and carried on. That doubt became the worst fault in the film.
- Describe only what should be seen. "Not a horizontal bridge" puts a horizontal bridge in the
  model's head.
- The word "Loop" in a video prompt can be read as "make a looping video". Say "the boy".
- Ask for a plain bus with no lettering, or the model writes garbled text on it.

### Checking a video (see section 3)

- **Never judge a video from a few frames.** Two frames per second hid every fault you found.
- **Measure the bus** (speed, direction, size) in every shot and across every cut.
- **Look at every cut**, not only at each shot on its own. A film can be six good shots and still
  be a bad film.
- **Check the dialogue with speech-to-text.** I cannot hear.
- **Get a second opinion that has not seen my plan** before showing you a film.
- Then you watch it. Your eye is the final check, and what you report goes back into this file.

---

## 3. How a video is checked now

Tools are in `tools/`. They need the private Python environment in `tools/.venv`.

| Step | What it checks | How |
|---|---|---|
| 1. Motion report | Bus speed in bus-lengths per second, direction, size, "visible but frozen", and the change across each cut | `tools/.venv/bin/python tools/assess_video.py FILM.mp4 OUT_DIR --cuts 4,8,15 --names A,B,C,D` |
| 2. Dense strips | Six frames per second of every shot, time-stamped, looked at by eye | written by step 1 as `shot_X_strip.jpg` |
| 3. Cut strips | Last frames of one shot next to the first frames of the next | written by step 1 as `cut_N_X_to_Y.jpg` |
| 4. Dialogue | The words actually spoken, with times | `tools/.venv/bin/python tools/transcribe.py shots/*.mp4` |
| 5. Story checklist | The questions below, answered shot by shot | by eye, against the map |
| 6. Second opinion | A fresh reviewer gets the strips and the story, not my notes, and lists what looks wrong | separate review agent |
| 7. You | Final say | your notes go into the attempt log |

Speed is measured in **bus lengths per second** so that a close shot and a wide shot can be
compared. The opening shot you liked runs at about 0.9 to 1.0. That is the target for every shot.

Story checklist for every shot:

1. Is the bus moving, at about the same speed as the shot before, in the same direction?
2. Is the bus on the road, with all wheels on it?
3. Is the bridge in line with the road, and is it where the last shot left it?
4. Has anything changed size, colour or place across the cut that should not have?
5. Does the shot show what the story says happens here, and nothing that contradicts it?
6. Does Loop match his reference pictures?
7. Are the spoken lines the right words?

Known limits of the tools:

- The bus is found by its colour (strong yellow). A second strongly yellow object will confuse it.
- A bus driving straight toward or away from the camera barely registers as "speed". This is one
  more reason to stage movement sideways.
- The speech-to-text tool invents a phrase when there is no speech (it wrote "Thanks for
  watching!" over a bus horn). Trust it only in shots where someone is meant to speak.
- None of this judges whether the film is *good*. It only catches things that are *wrong*.

The checker was tested against attempt 2, after you described its faults. It flags them:

| What you saw | What the checker reports |
|---|---|
| 0 to 4 s is great, bus fast | 0.9 to 1.0 bus-lengths per second, moving right |
| At the switch the bus stops, then moves slowly | 0.00 for the first second of the next shot, then 0.2 to 0.5. Flag: "BUS STOPS AT THE CUT" |
| Rooftop shot: bus stopped, then suddenly moves | "FROZEN" for the first 2.5 seconds, then a jump at 12.5 to 13.5 s |
| Bus becomes bigger and the mesh expands | Bus size goes from 7% to 23% of the frame width with almost no sideways speed |

The bridge running the wrong way is not something the numbers can catch. That is what the story
checklist and the second opinion are for.

---

## 4. Tools, models and prices

All through the Higgsfield API (`https://api.higgsfield.ai`), key in `key.txt` in the parent folder.
Prices are the listed rates on 28 Nov 2026.

| Use | Model | Price | Notes |
|---|---|---|---|
| Still pictures | `kling-image/v4.0/edit` | about $0.063 each | Takes reference pictures, called `@image_1`, `@image_2` in the prompt. About 75 seconds each. Kept Loop on-model. |
| Video | `alibaba/wan-3.0/image-to-video` | $0.0375/s at 480p, $0.075/s at 720p, $0.15/s at 1080p | Start picture plus optional end picture. 2 to 30 seconds. Makes sound and speech. 3 to 9 minutes per clip; several can run at once. |
| Video (not used yet) | `alibaba/wan-3.0/reference-to-video` | same | Takes reference pictures instead of a start frame. |
| Blocked | `sand/magi-2/*` | $0.08/s | Returns `model_unavailable` for this account (contact sales). |
| Down on the day | `bytedance/seedream/v5.0/pro/edit` | $0.108 each | "Temporarily unavailable". Failed requests are not charged. |
| Tried once | `alibaba/qwen-image-3/edit` | $0.04 each | Worked, but the street layout was more confusing than Kling's. |

- A free call, `POST /estimate/<model>`, tells whether the key can use a model. Use it before
  assuming a model is available or blocked.
- Higgsfield has no music model. No film so far has music.
- Outputs are deleted from Higgsfield after seven days. Everything worth keeping is copied here.
- `tools/hf.py` uploads files and runs a model. `tools/film.py render` renders the shots listed in an attempt's `shots.json`; `tools/film.py build` stitches them and runs every check.

---

### The higgsfield.ai website plans (looked at 28 Nov 2026, not used)

- The website has its own credits, separate from the API key. It can be reached from Claude Code
  through Higgsfield's CLI or MCP server with a browser sign-in. Not installed, not tested.
- Lite annual plan: $12 a year, 100 credits a month. By Higgsfield's blog, MAGI-2 costs 2.5 credits
  a second there, so about 40 seconds a month. These figures were not checked in an account.
- Owner's decision: too little volume; stay on the API key.
- MAGI-2 is still unavailable on the API key. Secondary sources say Sand.ai sells MAGI-2 through
  its own API at about $0.08 a second. Not checked.

## 5. Attempt log

### Attempt 1: long text prompts, one generation (before this log; Gemini / Veo, H3-Lite)

- **What was tried:** a single 15-second generation from a text prompt plus Loop's picture. Then
  the same with a time-coded prompt (every 1 to 2 seconds), then with a "strict continuity rules"
  section.
- **What happened:** Loop looked right. The net formed flat across the gap like a bridge. The bus
  dropped onto it from the sky. In other takes the bus jumped around and the bridge appeared
  standing upright with the bus coming out of it. Separate short clips did not match each other
  (dusk in one, a red bus in another).
- **What you said:** Gemini got closest when the story was broken into parts. Everything else was
  "horrible". Google's models are too costly.
- **Lessons:** more words in the prompt did not fix physics. Twelve timed events in 15 seconds is
  too much. Rules written as "must never" did not help.

### Attempt 2: stills first, "net" story (28 Nov 2026) — `episodes/ep01_bus_and_bridge/attempt2_net_story/`

- **What was tried:** MAGI-2 was blocked, so Wan 3.0 for video and Kling Image for stills. Six
  shots, each animated from a start still (most also had an end still), stitched to 30 seconds at
  720p. Loop stops the bus with an upright net across the road. Cost about $3.50.
- **What worked:**
  - The opening shot (bus rolling downhill, side view, camera travelling with it). You called it
    great: fast bus, good background.
  - Loop's look and his expression on the rooftop.
  - The ending shot.
  - Start-and-end stills did stop the bus from flying and kept it on the road within a shot.
  - Both spoken lines came out word for word (confirmed later with speech-to-text).
- **What was wrong (your notes):**
  1. At the first cut the bus stops, then starts moving slowly.
  2. The bridge runs left to right while the bus drives straight "north". Only water ahead.
     Completely wrong geography.
  3. In the rooftop shot the bus in the background is frozen and nothing behind Loop changes, then
     the bus suddenly moves.
  4. In the rescue there is no bridge at all, only a plain road.
  5. The net looks like a tennis net. When the shot changes the bus just gets bigger and the mesh
     expands.
  6. Overall: "the problem is everything", the bus movement should be the same throughout.
- **Why it went wrong (my analysis):**
  1. I designed six shots, not one film. Each shot was made to look right alone. Nothing fixed the
     bus's speed, the direction it travels on screen, or the place of the bridge from shot to shot.
  2. I checked each shot from ten frames (two per second) and asked only "did the thing I asked
     for happen?". Speed, frozen backgrounds and cuts cannot be seen that way. I told you the film
     was done without having checked any of the things that were wrong.
  3. I saw that the bridge in the still did not line up with the road, and let it pass.
  4. I put the bus in the background of the rooftop shot as decoration and never said it should
     move, so it sat still.
  5. I staged the rescue with the bus driving at the camera. That removed the bridge from the
     picture and turned the bus's motion into "getting bigger".
  6. I changed your story (a net instead of the bridge) to make the physics easier. That made the
     broken bridge pointless.
- **What changed because of it:** the rules in section 2, the checking method in section 3, and
  the new story below.

### Attempt 3: stills first, "Loop repairs the bridge" story (28 Nov 2026) — `episodes/ep01_bus_and_bridge/attempt3_bridge_story/`

Your direction:

- The bus keeps moving the same way throughout.
- Kids inside the bus, shouting "Help! Help!".
- A broken bridge.
- No tennis net. Loop repairs the bridge and the bus drives across it.
- At the end the kids wave and say thanks to Loop.
- Lower animation quality is fine. The physics must work.

The map for this film:

- One straight road. On screen the bus always travels **left to right**.
- The road reaches a river and continues across it as a flat road bridge, in the same straight
  line. The middle of the bridge is missing.
- City on the left bank, where the bus comes from. Park and road on the right bank.
- Loop starts on a rooftop on the left bank.
- The bus is the only yellow thing. No yellow buildings.
- Target bus speed: about 1 bus-length per second in every shot where it is seen, until it has
  crossed the bridge.

Later direction from the owner, same day:

- "the continuity was no where across two clips".
- Scenes of about 4 seconds, each isolated, that still feel like one thing: bus racing; Loop eating
  chocolate and watching the road; bridge ahead and the bus too fast to brake; everyone in the bus
  scared, brakes not enough; Loop slows time and builds the bridge; bus crosses and everyone cheers.
- "make this a project to keep churning more with correct physics and more episodes".
- After seeing how many tries the bus needed: "should we switch to some other concept i mean these
  models strugle with physics and we doing a lot of gravity wont help?"

#### What was made

Eight scenes, 28.1 seconds, 480p draft on Wan 3.0:
`episodes/ep01_bus_and_bridge/attempt3_bridge_story/Loop_ep01_bridge_draft.mp4`. The shot list with
every prompt and trim point is `shots.json` in the same folder.

#### What the checks said (draft of 28 Nov 2026)

| Scene | Result |
|---|---|
| S1 bus racing, kids shout | Take 1: bus slowed at the end, camera zoomed in, "Help" not heard. Take 2: steady 0.6–0.8 bus-lengths/s, "Help! Help!" heard. Kept take 2. |
| S2 Loop and chocolate | Bus sat still for the first 1.2 s, then drove off. Fixed for free by cutting the first 1.5 s. "Uh-oh" heard. |
| S3 high wide view | Both takes: bus reaches the end picture early and then stands still. Fixed by cutting the scene to 1.8 s. The bus slows during the shot. |
| S4 braking | Take 1: frozen start, slow slide. Take 2: lost its smoke and invented a second bridge behind the bus. Take 3: slow slide, then the broken edge comes into view and the front wheel reaches it at 3.2 s (after that the bus floats over the gap). Kept take 3 from 0.5 s to 3.25 s. |
| S5 time slows, deck woven | Worked first time. The bus nose dips and comes level again. Line heard. |
| S6 bus crosses | Worked first time. The bus tilts briefly as it rolls onto the deck. "Yay" heard. |
| S7 closing shot with bus behind Loop | Take 1 failed: the bus drove toward the camera and to the left. Replaced by two shots: bus with waving children seen from the side ("Thank you, Lou!" heard, probably "Loop"), and Loop alone. |
| S8 Loop close-up | Worked. Line heard. The checker reports a "bus" here; it is his golden goggles. |

Cut flags left in the motion report: S6 to S7, the bus is much slower after the cut (2.1 to 0.2
bus-lengths/s). S3 to S4 also slows (0.7 to 0.1). Both happen while the bus is braking or after the
danger, but they are real changes of speed.

**Owner's verdict (28 Nov 2026), after watching the draft:** "this is much better watchable what ever
you did wroked well here". No specific faults were named.

**Not done:** the independent review was started and then stopped by the owner before it reported.
The owner has not commented on the voices or the sound specifically.

#### Cost of attempt 3 (listed rates, not billing records)

13 video renders at 480p, 59 seconds in total: about $2.21. 19 stills: about $1.20. One Kling 4.0
video test: about $0.38. Total about $3.80.

#### What we learned

1. **Wan 3.0 starts slowly and stops early.** With only a start picture the first second is often
   frozen. With an end picture the motion finishes early and the last part stands still. Render 1–2
   seconds extra and trim. This is now `extra_seconds` and `skip_start` in `shots.json`.
2. **A travelling-camera shot with only a start picture lets the model invent the background.** It
   added a second bridge and a park. A fixed camera with start and end pictures did not invent
   anything.
3. **Three takes per hard shot is normal.** The braking scene took three. Each take failed in a
   different way.
4. **A vehicle in the background of a character shot goes wrong** (frozen in attempt 2, wrong way
   in attempt 3). Keep it out of the frame and give it its own shot.
5. **What the models did well:** Loop acting and speaking, the ribbons, the time-slow effect, the
   children's lines. **What they did badly:** a heavy vehicle holding one speed across cuts,
   braking, tipping over an edge.
6. **The project environment needs `certifi`** for HTTPS; `tools/hf.py` now loads it.
7. Measure before fixing: I believed the bus had moved back between the two time-slow pictures
   (36% against 41%). Measured properly it was 41.2% against 41.6%, so no fix was needed.

#### What changes next time

Choose stories the models can do: light, slow or drifting things in one place, with the magic doing
the hard part. Avoid heavy vehicles, speed, braking and falling. See `RESEARCH_TIPS.md` for the
outside advice collected on 28 Nov 2026, including the test of Seedance 2.5 as a single multi-shot
generation.

### Attempt 4: tests of a richer and more realistic look (28 Nov 2026) — `episodes/ep01_bus_and_bridge/attempt4_richer_tests/`

Owner's note after watching the attempt 3 draft and comparing it with YouTube tutorials: "they
generated much rich moving like lot of people and more relistic vides this feels too photo kind
for the price ... all feels very image like". Then: "make it realistic ... give some images to it
... the city the bus the kids in bus".

Why attempt 3 looked like moving photos (my choices): start and end pictures on most shots, empty
streets, fixed cameras, the cheapest model at 480p.

| Test | What | Result |
|---|---|---|
| A `A_wan_rich_5s.mp4` | Wan 3.0, busy cartoon street picture, lively prompt, moving camera, no end picture | Much livelier. Physics broke: the model cut the clip into several shots by itself ("Generate single shot" was ignored), the bus turned to face the camera and travelled right to left for about a second, garbled lettering appeared on the bus. |
| B `B_seedance_rich_10s.mp4` | Seedance 2.5 reference-to-video, 10 s, three shots in one generation, references: Loop, the bus, the bridge view | Just as lively and it held: bus left to right in all three shots (0.5–1.1 bus-lengths/s in the street), Loop on-model from one reference, bridge and gap in the right place. Speech check heard only "Oh". |
| C stills `real_*.png` | Four pictures converted from cartoon stills to "photorealistic" with Kling Image edit | Only the close view of the children came out photoreal. The other three kept a half-cartoon look (cartoon faces in the bus, toy-like houses). |
| C `C_wan_real_street_bus.mp4` | Wan 3.0 from the half-real street picture | Lively, bus left to right throughout (0.5–1.4 bus-lengths/s), "Help" heard. The model again cut and moved the camera by itself; buildings change style and palm trees appear; garbled lettering on the bus. |
| C `C_wan_real_kids_closeup.mp4` | Wan 3.0 from the photoreal close view of the children | Looks like live action; children act differently from each other; "Help! Help! Help!" heard. The houses behind change from pastel townhouses to grey suburban houses. The motion checker cannot judge this shot because the bus fills the frame. |

Cost of these tests at listed rates: about $2.00 (A $0.25, B $1.18, C $0.59).

What we learned:

1. Richness was held back by my prompts and pictures, not by the models. A busy start picture plus
   a lively prompt gives a lively clip even on Wan 3.0.
2. Wan 3.0 without an end picture does what it likes with the camera and the place. Seedance 2.5
   kept direction, character and place across three shots in this one test, at about three times
   the price per second ($0.1177 at 480p).
3. Converting a cartoon picture to "photorealistic" mostly fails. Realistic pictures have to be
   made as realistic from the start; a close view converted best.
4. `assess_video.py` cannot measure a shot where the bus fills the frame. Read its numbers only
   when the whole bus is in view.

### Attempt 5: the whole film on Seedance 2.5, rich world (28 Nov 2026) — `episodes/ep01_bus_and_bridge/attempt5_seedance_rich/`

Owner's direction after the attempt 4 tests: "Test B ... this is best i felt but the bus went over
broken bridge but thats more like you did it i feel as you said you generate more and trim lets
use this and generate full".

How it was made: four Seedance 2.5 reference-to-video drafts (480p), each one generation holding
several shots, with Loop, the bus and the bridge pictures as references. `edit.json` lists which
part of which segment becomes each shot; `tools/cut_segments.py` cuts them and `tools/film.py
build` stitches and checks. Film: `Loop_ep01_rich_draft.mp4`, 28.9 seconds, nine shots.

| Segment | Seconds | Used for | Notes |
|---|---|---|---|
| seg1 (test B) | 10 | S1 busy street, S2 Loop on the wall, S3 high view of the broken bridge | Cut at 7.9 s; from 8.5 s the bus drives out over the gap and floats. |
| seg2 | 12 | S4 braking close view, S5 bus slides to the broken edge | Its third shot (time-slow) was not used: Loop hovered for 3 s and the weaving was unfinished at the end. |
| seg2b | 8 | S6 time slows, Loop weaves the deck | One shot, with attempt 3's two stills given as first and last frame. Worked first time. |
| seg3 | 10 | S7 bus crosses, S8 children thank Loop, S9 Loop close-up | Garbled lettering on the back of the bus in S8. |

Checks: bus travels left to right in every shot; no freezing except the intended time-slow; one
cut flag (S7 to S8, the bus is much slower in the park than when it left the bridge). Speech
check heard "Time to weave some magic!", "Thank you, Lou!" and "Not today, gravity!". It did not
hear "Help! Help!" in S1 (screams and a dog barking) and heard only "Oh" for "Uh-oh!".
Place: S4 shows the braking bus on a road beside the park rather than clearly on the bridge.
Not done: no independent review, and nobody has judged the sound by ear.

Cost at listed rates: 40 seconds of drafts, about $4.71 (seg1 was already counted under attempt 4).
Finalising a draft to 1080p keeps the same motion but costs $0.6518 a second for the whole
segment: about $26 for all four. The request IDs are in `draft_ids.json`; they expire after seven
days.

What we learned:

1. Seedance 2.5 keeps the bus direction, Loop's look and the bridge layout across shots made in
   one generation, and mostly across separate generations given the same references.
2. It still overruns: given time, the bus drives on over the gap. Ask for more seconds than needed
   and cut before the overrun.
3. Three shots in ten seconds works. A long single shot with one line of dialogue leaves dead
   time; give a shot like that timed beats ("0-2s ... 2-4s ... 4-8s").
4. A shot that must match stills exactly can be given a first and a last frame as references.
5. Shots can be re-ordered after the fact. Cutting segments into shots made it possible to put
   the braking shot before the bridge view and remove a repeated approach.
6. Lettering on vehicles comes out garbled when the model shows a new side of them.

### Attempt 6: grey-box blockout in Blender as a motion guide for Seedance (28 Nov 2026) — `episodes/ep01_bus_and_bridge/attempt6_blockout_test/`

Owner's question: "how about generating videos using some Unity + Claude Code?" and then "lets
concentrate on moving bus brakes but cannot break and has to go over bridge and the loop comes
this scene".

Done so far:

- Blender 5.3 installed with Homebrew. It renders without a window:
  `/Applications/Blender.app/Contents/MacOS/Blender -b -P tools/blender/SCRIPT.py -- OUTPUT.mp4`.
- `tools/blender/blockout_brake_weave_cross.py` builds the road, the broken bridge, the river, the
  banks, a box bus, a block for Loop and a slab for the deck of light, animates them with real
  numbers (14 m/s, braking at 2.5 m/s2, time slowed to 3% from 3.8 s to 9.4 s, deck closed at 9 s),
  and renders 14 seconds through three cameras in about 15 seconds. Output:
  `blockout/blockout_scene_14s.mp4`.
- In Blender 5 the video output setting has changed; the script renders PNG frames and joins them
  with ffmpeg. The checker's yellow threshold does not match the blockout's flat colours, so its
  numbers on the blockout itself are not reliable; the script prints the true positions instead.

First try of the Seedance 2.5 generation over the blockout was refused with "Your credit balance is
too low" (nothing charged). The owner topped up and said "try now", then "dont do retake just show
me once done".

Result: `segments/scene_from_blockout.mp4`, 14 s, 480p draft, one take, about $1.94 (14 s at the
with-video rate of $0.1387). Request ID `01a221d7-6562-75e1-8d9c-bd786cfbbd0f`.

| Measured | Blockout guide | Seedance result |
|---|---|---|
| Cuts | 2.6 s and 9.8 s | 2.6 s and about 9.9 s |
| Wide side shot: bus width, centre across the frame once at the edge | 26.7%, 27% creeping to 30% | 27.3%, 26%, standing still |
| High shot: bus centre across the frame at 9.8 / 11.8 / 13.8 s | 32% / 49% / 64% | 30% / 47% / 62% |
| High shot: bus width | 19% shrinking to 17% | 18% shrinking to 15% |

What the strips show: tracking shot with braking smoke, pedestrians and pigeons; the bus slides to
the broken edge and stops by about 4.1 s; a ripple of light; the boy flies in by 6 s, hovers about
a second, ribbons start at 7 s and the deck is woven by the cut; in the high view the bus rolls
over a complete deck onto the far half, people on both banks, boats on the river. Bus direction
left to right throughout. Speech check heard "Time to weave some magic!".

Differences from the guide: the tracking shot is framed differently (bus further left and larger);
the wide side shot puts the bridge higher in the frame; the bus stops fully instead of creeping at
3% speed; the weaving starts about 0.8 s later than the slab in the guide.

Not checked: an independent review; sound by ear; whether a second take would follow the guide as
closely (one take only, by the owner's instruction).

What we learned:

1. Seedance 2.5 does follow a grey-box video for cuts, camera positions, layout and the path and
   timing of the bus, to within about 3% of the frame width in the two fixed shots. This is the
   first time the bus has stopped at the edge and waited for the deck without a trim.
2. It follows fixed cameras more closely than a travelling camera.
3. Wan 3.0 on this API takes only a start picture and an end picture (`image_url`,
   `end_image_url`), so it cannot be given the blockout video. To use a blockout with Wan, turn
   blockout frames into start and end stills.
4. Owner on 28 Nov, after asking about prices: "lets stick to wan 3 for this with ricker text it
   was good only", then "lets keep it if already start with seedance". Nothing was rendered on Wan
   for this scene.

Owner's verdict on the blockout result (28 Nov): "graphs are no where close to what i see in
youtube this is too photo like not good at all, its not even good like same as the
blockout_scene_14s.mp4 scene this is no where close to realistic what are we doing wrong or this
is what is expected?"

So the motion test passed and the look failed. My reading of why, from full-size frames:

1. It is a 480p draft. The bus is about 130 pixels wide in the wide shots and faces are a few
   pixels. The YouTube examples are finalised at 1080p or 4K.
2. The prompt asks for "the same cartoon style as the reference images", and those references are
   simple pastel cartoon pictures. The video model copies their level of detail; it does not add
   any.
3. Two of the three shots are fixed wide views with small subjects, and the grey-box guide passed
   on its straight, centred geometry. The result reads as a toy set. The pasted creature video
   warned about exactly this for locations.
4. The boy's suit came out dark navy, not purple. I did not catch this from the strips.

Rule from this: a blockout fixes motion but flattens the look. Do not judge "does the guide work"
on motion alone; look at full-size frames for the look as well, and settle the look on one short
close shot before spending on a whole scene.

### Attempt 7: Wan 3.0, text only, realistic (28 Nov 2026) — `episodes/ep01_bus_and_bridge/attempt7_wan_text_only/`

Owner's direction: "just give the scenario and lets see what it makes dont tell anything just wan
3.0 just this scene dont even give the character video tell make realistic".

One generation on `alibaba/wan-3.0/text-to-video`: a five-sentence description of the scene, no
pictures, no shot list, 15 s at 720p, about $1.13 (720p instead of the usual 480p draft because
sharpness was the owner's complaint). Output: `shots/scene_wan_text_only.mp4`. Prompt:
`prompts/scene.json`.

What it made, by itself, in seven shots: the bus coming down a tree-lined city road; the driver at
the wheel; a high view of a broken stone bridge over a river with the bus approaching; the front
wheel braking in smoke at the broken edge; a boy in a purple suit hovering over the gap and
shooting beams of blue and gold light that form a glowing deck; the bus driving over it; children
cheering at the windows. It looks like live-action film, far more detailed than any earlier attempt.

Faults seen on a two-frames-a-second sheet (no motion report was run; the shots were not planned,
so there is nothing to compare against): the bus changes screen direction between shots; garbled
lettering on the bus; the hero is a generic small figure, not Loop; the speech check found no
clear words. Not reviewed independently, and sound not judged by ear.

Lesson: for look, a short plain description with "realistic live-action" and no cartoon reference
pictures gives a much richer picture than our directed cartoon pipeline, on the cheapest model.
The cartoon references and the heavy direction were holding the look down. Continuity across
shots is the price: the model chooses its own shots and directions.

Owner's verdict on attempt 7 (28 Nov): "wow this is what we wanted again physics is off but it
looks great ... can pay for these kinds of videos not the crap we got earlier". Three faults named:
around 5 s the bus crosses about 80% of the broken bridge before it is fixed; then the bus is
suddenly stopped before the bridge; the bridge Loop makes disappears before the bus has crossed.
Also: no voices, and the music was good.

Realistic Loop (28 Nov): the owner asked for stills to be made with Gemini (Nano Banana), not
Higgsfield. The owner generated one in the Gemini app from the cartoon front view; it is
`assets/characters/loop_real/loop_real_front_gemini.png` (1696 x 2528, a real boy in the purple
suit, on-model, small Gemini mark in the bottom right corner). Four Kling candidates made just
before that instruction are in `assets/characters/loop_real/candidates/` (about $0.25, not judged).
Gemini CLI 0.71.1 is installed with Homebrew with the `nanobanana` extension 1.0.12; it has no API
key yet. Homebrew marks the `gemini-cli` formula as deprecated (to be disabled 18 Dec 2026,
replacement `antigravity-cli`).

Pictures through Antigravity (28 Nov): the owner installed and signed in to Google Antigravity CLI
(`agy`, version 1.5.18). It has a picture tool that accepts a reference picture and runs on the
owner's Google subscription, with no API key and no per-picture charge that we can see:

    cd FOLDER_WITH_REFERENCE && agy -p "Use your image generation tool with the file X.png in this
    folder as the input reference image ... save as Y.png ..." --model gemini-3.8-flash-low --print-timeout 400s

It made `loop_real_back_agy.png` (848 x 1264) and `loop_real_face_agy.png` (896 x 1200) from the
owner's front picture in one run of about two minutes. Same boy, same suit, same backdrop. Output
is about half the size of the Gemini app's picture. Which picture model it uses is not shown.

### Attempt 8: repair the realistic scene shot by shot (28 Nov 2026, in progress) — `episodes/ep01_bus_and_bridge/attempt8_real_repair/`

Owner: "we can generate the start and ending pictures and try with wan" and "also add better
audio and some speech".

Plan (`shots.json`): keep four parts of the attempt 7 video (bus approach 0-2.0 s, high view
3.47-4.70 s cut before the bus reaches the gap, wheel braking 5.47-7.46 s, bus driving onto the
light 10.97-12.0 s) and make four new Wan 3.0 shots at 720p: S2 driver with a line, S5 Loop weaving
(start and end pictures), S7 high view of the bus finishing the crossing with the light still
there (start and end pictures), S8 children with a line.

Done so far:

- S2 and S8 rendered from frames of the attempt 7 video as start pictures, about $0.68. Both keep
  the look of the original. Speech check heard "The brakes won't hold!" and "Thank you, Lou!"
  (probably "Loop"). In S2 Wan cut by itself to the driver's foot on the brake and back.
- The four start and end pictures for S5 and S7 are NOT made. Antigravity's picture tool stopped
  with "image generation quota exceeded ... Your quota will reset after 167h50m28s" after three
  pictures in total (one of them a test picture of an apple, which was a waste of the allowance).
  The prompts are saved in `prompts/agy_W.txt` and `prompts/agy_X.txt`; the base frames are in
  `stills/base_*.png`.

Mistakes of mine in this attempt: a shell loop that works in bash but not in zsh left the base
frames unsaved on the first run, and a failed file pattern skipped writing one prompt file on the
second. Check that input files exist before starting a generation.

Attempt 8, finished draft (28 Nov): `Loop_ep01_real_draft.mp4`, 21.3 s, 720p, seven shots.

Owner, when the free picture allowance ran out: "lets work with what we have you can also generate
images". The four start and end pictures were then made with Kling image edit (about $0.25) from
frames of the attempt 7 video plus the realistic Loop pictures. Because the bases were realistic,
the results stayed realistic. Each pair lined up within 8 pixels at 1280 wide (template match).

| Shot | Seconds | Source | Result |
|---|---|---|---|
| S1 bus approach | 1.95 | attempt 7, 0-2.0 s | unchanged |
| S2 driver | 3.0 | new, start picture only | "The brakes won't hold!" heard; Wan cut to the foot on the brake and back by itself |
| S3 high view | 1.2 | attempt 7, 3.47-4.70 s | cut before the bus reaches the gap |
| S4 wheel brakes at the edge | 1.95 | attempt 7, 5.47-7.46 s | unchanged |
| S5 Loop weaves | 5.6 | new, start and end pictures | "Time to weave some magic!" heard; beams from 2 s, deck complete by 4.5 s and stays |
| S7 bus crosses, high view | 3.5 | new, start and end pictures | light stays the whole time; first 1.2 s dropped (slow start), last 0.3 s dropped (bus snaps back toward the end picture) |
| S8 children | 4.0 | new, start picture only, mirrored | "Thank you, Lou!" heard |

Removed: the attempt 7 part where the bus drives onto the light (10.97-12.0 s). It travels the
other way on screen and shows the bus on the light before S7 shows it starting across.
S8 was mirrored left-to-right so the bus keeps travelling to screen-left like S3, S4 and S7.

Checks: motion report has one flag left, at the cut into S8 (bus "stops"), which is the known
limit when the bus fills the frame. No independent review. Sound not judged by ear; each new shot
has its own music, so the music may change at cuts.
Cost of attempt 8 at listed rates: four Wan shots $1.51 plus four stills $0.25, about $1.76.

What we learned:

1. The owner's three physics faults were all removed by (a) cutting a kept shot before the
   overrun and (b) giving the two critical shots a start and an end picture. This is the same
   method as attempt 3, now with realistic pictures.
2. Frames from a video the owner likes are the best base for new stills: the look carries over.
3. With an end picture, Wan can overshoot and then snap back in the last few frames. Trim the
   last 0.3 s of any shot that has an end picture, after looking at the final frames.
4. Mirroring a shot is a free fix for screen direction when nothing readable is in frame.
5. Shell commands here run in zsh: a plain `for p in "a b"; do set -- $p` does not split words.

### Attempt 9: code-made cartoon, no AI video model (29 Nov 2026) — `episodes/ep01_bus_and_bridge/attempt9_code_made/`

Owner, after seeing a YouTube comparison of code-made animated shorts: "lets try this first do
research see how its done how people are doing this this is much cheaper you can do most so lets
do this instead of all the ai".

Research is in `RESEARCH_TIPS.md` under "Code-made animation". First test: one Blender script,
`tools/blender/toon_bus_bridge.py`, builds the whole key scene from simple shapes and renders it.

    /Applications/Blender.app/Contents/MacOS/Blender -b -P tools/blender/toon_bus_bridge.py -- --stills DIR --scale 50 --samples 8
    /Applications/Blender.app/Contents/MacOS/Blender -b -P tools/blender/toon_bus_bridge.py -- --out FILM.mp4

Result: `Loop_ep01_code_made_test.mp4`, 15 s, 1280 x 720, four camera set-ups, no sound. The whole
render took 77 seconds on this Mac and cost nothing.

How the physics is kept right: the script has two clocks. The bus, the tyre smoke and the stones
falling from the broken edge follow the world clock; Loop follows the screen clock. From 3.8 s to
9.4 s the world clock runs at 3% speed. The bus position comes from one calculation (14 m/s, brakes
2.5 m/s2 from 1 s, bumper 2 m short of the edge when time slows, rolls on at 5.6 m/s when time
resumes), and every camera films that same bus. The light deck closes at 9.0 s, before the front
wheels leave the stone.

Look faults found on still sheets and fixed before the full render: washed-out colours (too much
sky light), children hidden inside a solid interior block, the time ripple drawn as a disc that
filled the screen, the unbuilt light deck showing as a strip, a grey sky.

Checks: positions printed by the script; motion report (only the intended time-slow is flagged);
one sheet at two frames a second viewed. No independent review. Not yet judged by the owner.

Known limits: Roblox-like look, blocky figures with no faces that move, no sound, no narration,
plain sets. In the shot at the broken edge the camera looks back at the oncoming bus, so the bus
comes toward the viewer instead of travelling left to right.

Rules from this attempt:

1. Render a sheet of stills at half size first (about 20 seconds), fix the look, then render the
   film. This is the "look sheet" gate from the research.
2. Anything scaled to zero on one axis still shows as a flat face. Hide things by scaling all
   three axes.
3. Light the scene with a weak sky and a strong sun, and give the camera its own bright sky colour;
   a strong sky washes every colour out.
4. Ask this Blender version for setting names before using them; several changed in Blender 5.

Owner's verdict on attempt 9 (29 Nov 2026): "this is all good can work very well for youtube viral
shorts ... this is more than acceptable and its free so great". The owner then asked for a Kannada
voice, and said the voice from the earlier project in `/Users/shivhg/kannada-video-studio` (Indic
Parler-TTS, speaker Anu) was one they "did not like".

Kannada voice, first pass: four narration lines in `attempt9_code_made/voice/narration_kn.txt`,
spoken by the Mac's built-in Kannada voice Soumya (`say -v Soumya`), laid onto the film as
`Loop_ep01_code_made_kannada_soumya.mp4`. Checked only that each line fits its slot and that speech
and silence fall where planned. The dialogue checker is English-only, so the Kannada words were not
checked by machine; pronunciation and voice quality need the owner's ears. The Indic Parler model
is no longer on this Mac (4.8 GB to download again).

Owner on the Soumya version: "this i dont like its robotic". With the owner's go-ahead, pulled
Microsoft's two Kannada voices through the free `edge-tts` tool (`uvx edge-tts --voice
kn-IN-GaganNeural` or `kn-IN-SapnaNeural`; unofficial, sends the text to Microsoft). Its files
carry about a second of silence, so trim the ends before timing. Line starts moved to 0.1, 3.75,
5.5 and 10.4 s because these voices speak more slowly than Soumya. Films:
`Loop_ep01_code_made_kannada_gagan.mp4` and `..._sapna.mp4`. Not yet judged by the owner.

Owner's verdict on the Kannada voices (29 Nov 2026): "the gagan is good". Gagan
(`kn-IN-GaganNeural` through `edge-tts`) is the narration voice for the code-made films.

Cloned Kannada voice (29 Nov 2026, owner: "lets try cloned voice if you can"): not made yet. The
model is `ai4bharat/IndicF5` (MIT licence, 1.4 GB, Kannada supported). Its download page is gated:
the owner must sign in to Hugging Face and accept the access request, then log in on this Mac.
Setting up its Python environment was refused by the permission system, so nothing is installed.
Ready and untested: `tools/clone_voice.py`, and the sentence for the owner to record in
`assets/voices/reference_sentence_kn.txt`. Community copies of the model exist without the gate;
do not use them (unknown uploaders, and they go round the maker's gate).

Maya 2 Native check (29 Nov 2026, owner: "I think Maya we can try"): the official model
(`maya-research/maya2-native`, Apache-2.0, 5 GB, not gated, Kannada voice Satvik) cannot run on a
Mac with its makers' code. That code needs Linux and an NVIDIA card: `maya3/engine.py` defaults to
`device="cuda"` and uses Triton kernels. The only Mac routes are ports by individual uploaders
(`justanurag/maya-mac`, `AkashKhamkar/maya2-mlx`), which I did not run. The makers' own Kannada
sample is saved for the owner's ears: `assets/voices/samples/maya2_official_kn_satvik.wav`.
IndicF5 and Indic-Speak both need the owner's Hugging Face sign-in first.

Music and effects for attempt 9 (29 Nov 2026, owner: "can we give music also to this this is too
silent with only voice"): `tools/toon_sound_bus_bridge.py` writes a 15-second track from maths
alone (tense beat for the chase, falling sweep and heartbeats when time slows, rising bells for the
weaving, triumphant beat and long chord for the crossing, plus engine, tyre screech and rolling
sounds). Mixed under Gagan with the music lowered while he speaks:
`Loop_ep01_code_made_kannada_gagan_music.mp4`, about -13 LUFS. First mix lowered the music too
far (bells at -44 dB); fixed by lifting the two quiet sections and a gentler threshold (0.05,
ratio 3). Measured only; whether it sounds good needs the owner's ears. No cheering children yet.

The owner pasted a Hugging Face token into the chat. It was not used or stored by me. Tokens must
be typed by the owner into their own Terminal (`tools/.venv-indicf5/bin/hf auth login`).

IndicF5 running (29 Nov 2026). The owner logged in to Hugging Face in their own Terminal, then said
"dont need voice clone can we use exist kannada voice". Used the makers' own Kannada sample voice
(`assets/voices/samples/indicf5_official_KAN_F_HAPPY.wav` with its transcript, from the official
AI4Bharat GitHub). Four lines took 136 seconds on the processor. Film:
`Loop_ep01_code_made_kannada_indicf5_woman_music.mp4`. Not checked by machine (no Kannada speech
checker here) and not yet judged by the owner.

Set-up notes for `tools/.venv-indicf5` (Python 3.10): `scipy` must be 1.14.1 (1.15.3 fails to load
on this macOS), and `torchcodec` must be installed or the reference audio cannot be read. Run with
`tools/.venv-indicf5/bin/python tools/clone_voice.py REF.wav REF.txt NARRATION.txt OUT_DIR`.
IndicF5 has no "speak young" instruction: age and mood come only from the reference recording.

Also made a younger-sounding Gagan with `edge-tts --pitch=+35Hz --rate=+8%`:
`Loop_ep01_code_made_kannada_gagan_young_music.mp4`. Not yet judged by the owner.

Owner's verdict on the three voiced versions with code-made music (29 Nov 2026): "the music is let
down ... research on to put proper music synchronised for duration"; "voice all 3 are good we can
use all based on concept"; "the script needs fix like we must use kannada mix english like bridge
instead of setuve, and ending words are too kannadaish more fluent kids liking script we must use".

Rules from this:

1. Narration is everyday spoken Kannada mixed with English, the way children in Bengaluru talk:
   English for bus, brake, bridge, school, magic, safe, super hero, thank you; spoken verb endings
   (ಮಾಡಿಬಿಟ್ಟ, ದಾಟಿಬಿಡ್ತು), not book Kannada (ಸೇತುವೆ, ಸುರಕ್ಷಿತವಾಗಿ, ಧನ್ಯವಾದ).
2. Music made from maths is not good enough for the owner. Use a real music source.
3. Gagan, higher-pitched Gagan and the IndicF5 Kannada woman are all approved voices.

Script v2 is `attempt9_code_made/voice/narration_kn_v2.txt`; films `Loop_ep01_code_made_kn_v2_*.mp4`
(still with the code-made music). `tools/mix_voice_music.py` now does the mixing and warns when a
line runs into the next. Not yet judged by the owner.

Music research (29 Nov 2026): the open model ACE-Step 1.5 (official `ACE-Step/Ace-Step1.5`, MIT
licence on its page, 10 GB, not gated, lists Apple Silicon support, instrumental, lengths from
about 10 seconds) is the free local route. The other free route is the YouTube Audio Library, the
only source YouTube itself says will not get a Content ID claim; it needs the owner's YouTube
login. "Royalty-free" tracks from other sites can still be claimed later. Timing method: mark the
story moments (brakes 1.0 s, time slows 3.8 s, Loop arrives 5.5 s, deck closes 9.0 s, time resumes
9.8 s, final chord 13.0 s), pick or generate music whose beats land on them, end on a final hit
instead of a fade, and keep real sound effects (screech, whoosh, cheer) on their own layer.

Owner on script v2 voices (29 Nov 2026): "women is best as narrator and also the gagan, the gagan
young is funny so can use for funny voice, can you make women young". Made two younger women by
raising the pitch of the reference sample before IndicF5 copies it (ffmpeg
`asetrate=48000*R,aresample=48000,atempo=1/R`, R = 1.189 for "young", 1.335 for "younger"):
`Loop_ep01_code_made_kn_v2_indicf5_woman_young.mp4` and `..._younger.mp4`. Not yet judged.

Direction set by the owner (29 Nov 2026): all the voices are kept; the IndicF5 woman is the
narrator and the others are for characters. Plan in the owner's words: "kids super hero kannada
super hero", "for adults we can make think what works viral in english and hindi", "rename loop to
better kannada name", "pick some viral english or hindi context to get concepts and make it kannada
focused", and support for Kannada, Telugu, Tamil and Hindi.

What a first search found (mostly sellers' blogs, so weak evidence): big children's channels grow on
repeatable formats (rhymes, one-lesson stories, gags without dialogue that travel across languages,
a question at the end); Shorts in India pay little per view, with finance highest and comedy
lowest; YouTube removes earnings from whole channels whose videos look templated or mass-produced
with AI, and applies extra quality rules to children's videos. Nothing found on how superhero or
Roblox-style Shorts perform. No existing children's hero called "Minchu" turned up in one search.

Decisions by the owner (29 Nov 2026): "we should just Kannada to start with and then add more later
once it is proved"; "Minchu is good. I can keep it to Minchu"; an adult series as well; "we can
also copy from a lot of Hindi and English channels for both of these. The concepts and then ...
tune it accordingly". Written into `CLAUDE.md` under "Current direction". My advice, given to the
owner: borrow formats (hook, length, structure, kind of topic), never scripts, characters, art,
titles or thumbnails.

Concepts, thumbnail and length (29 Nov 2026). `episodes/CONCEPTS.md` holds the two borrowed formats
(hero rescue for children, one-question 3D explainer for adults) and sixteen original ideas.
Thumbnail method that works with no downloads: render a still with the Blender script, lay Kannada
lettering over it in an HTML page, and take the picture with headless Chrome (it shapes Kannada
correctly; ffmpeg here cannot draw text). Example: `attempt9_code_made/thumbnail/`.

Owner asked which length works best on YouTube (3, 4, 5 or 10 minutes). Search result: YouTube
publishes no best length; the one firm rule is that videos of 8 minutes or more can carry adverts
in the middle; long videos earn more per view than Shorts; blogs suggest 7 to 15 minutes without
real measurements. My advice: Shorts of 30 to 60 seconds first, then join episodes into longer wide
videos, aiming past 8 minutes once enough episodes exist. Our films are wide (16:9); Shorts must be
tall (9:16), so cameras need re-framing for Shorts.

Minchu world started (29 Nov 2026, owner: "we must make like 2/3 friends of minchu and a concept
and keep growing like a minchu world and start"). Proposed in `episodes/MINCHU_WORLD.md`: friends
Chukki, Kitti and the puppy Biscuit, the town Honnooru, and the rule "light needs light". Reusable
character code is now `tools/blender/minchu_kit.py`; look sheet at
`assets/characters/minchu_world/minchu_world_look_sheet.png`. Names, looks and the rule are not yet
approved by the owner. Faults fixed on the first sheet: a raised arm that put the mirror behind the
head (an arm rotation of more than half a turn swings it outward instead of inward), arms held like
wings, and a skin colour that read as white socks.

The owner also asked whether I can post videos to YouTube directly. Posting is public, so each
upload needs the owner's yes; I cannot sign in for them.

Owner (29 Nov 2026): "the concept is great. We can keep it." On posting: maybe two or three Shorts
a week, and "we should post both videos and shorts. Because kids usually watch in TV or ... their
parents might not let them watch shorts". My advice given: wide videos are the main thing for
children, Shorts are for being found; adult explainers are Shorts first. Proposed weekly rhythm:
one Minchu episode (wide), its tall Short, one adult explainer Short; once a month join the
episodes into a longer video. A fuller episode 1 script with the friends is proposed in
`episodes/ep01_bus_and_bridge/script_v3_minchu_world.md`, not yet approved.


### Attempt 10: the factory, and Minchu episode 1 with the friends (29 Nov 2026) — `series/minchu/e01_bus_and_bridge/`

**What the owner asked.** Turn the project into a video factory that makes concepts, videos,
thumbnails and Shorts, keeps the history and the characters, and can be picked up by any session.
Start with Minchu as a series and make the first video. One narrator, one fixed voice per
character, and the characters talk to each other. For sound the owner chose the local music model
(ACE-Step 1.5) and real recordings (Mixkit).

**What was built.**

- `FACTORY.md` (the line), `tools/factory.py` (one command per step), `series/minchu/` with
  `WORLD.md`, `cast.json`, `EPISODES.md` (ledger) and `BACKLOG.md` (queue).
- `tools/voices.py`: speaks every line with its character's voice and writes `timeline.json`.
  The voices set the length of each beat, so words and picture cannot drift apart.
- `scene.py` for the episode: every object is placed from the time alone, with no keyframes. Any
  frame can be made on its own, so three Blenders render at once and a fix re-renders only the
  frames it touches.
- `tools/make_music.py` (ACE-Step 1.5, free, local) and `tools/mix_episode.py`: voices, real
  sounds, a bus engine that gets quieter with distance, music that dips under speech, and a
  report of measured levels.
- The tall Short: the same scene with phone framings, cut at the cliffhanger, then a card with one
  spoken line. The thumbnail: a sharp frame with Kannada lettering drawn by Chrome.

**The story changed to honest physics.** The brakes have failed, so the bus cannot brake and
nothing slows time. It coasts at 11.8 m/s, losing 0.15 m/s each second, reaches the broken edge
at 8 m/s just after the bridge of light is finished, and is stopped by a net of light that slows
it at up to 3.5 m/s2. One clock for everything.

**What the checks said (480p draft, 42.7 s).**

- Look sheets: six rounds. Fixed before animating: Biscuit cut off, Minchu's shadow smeared on the
  bus, the net crossing the children's faces, friends standing too close, a far-away bus shot that
  showed nothing (replaced by the scared children in the bus).
- Motion report: bus speed across the bridge measured 0.6 bus lengths a second, which is the 8 m/s
  the script sets, and the stop is where the script puts it. The report flags "FROZEN" in the two
  close shots that ride with the bus and in the shots after it has stopped. The first is the tool
  not seeing the background behind a bus that fills the frame; the second is true and intended.
- All 13 shot strips and 12 cut strips looked at. One fault found and fixed: the net was still
  letting go across a cut.
- Sound report: every line is 8.5 dB or more above the background; no silent second.
- Dialogue check: not done. `tools/transcribe.py` only knows English, so the Kannada lines were
  not checked by machine.
- Music: the model's takes were measured (level, tempo, tone balance), not heard. The English
  speech checker "heard" two short phrases in the chase music; that checker is known to invent
  phrases on music, so this proves nothing either way. The owner's ears decide.

**Rules that came out of it.**

1. Build the scene as a function of time, not as keyframes.
2. Let the recorded voices set the timeline before any picture is made.
3. When the story takes long, the bus must start far away. Work the distance out backwards from
   the moment it must arrive.
4. A view along the road cannot show a gap in the road. Show the gap from the side.
5. A wide draft whose width is an odd number of pixels cannot be encoded. Crop to even.
6. Text inside an HTML `style="..."` must use single quotes for font names.
7. In zsh, write `${P}` before `[`: `$P[a]` is read as an array.

**Cold reviews after the first draft (same day).** Fresh review agents that had not seen the plan
looked at the strips and the film. Each one said what it saw, listed faults, and gave a verdict.

- *Review 1: not fit to show.* The friends' park did not read as the same place as the bridge; the
  gap could not be seen when the girl spoke of it; the hero was tiny in his own entrance; people
  stood like statues; the boy and the puppy turned in a single frame; one cut jumped; the net hung
  in the air with nothing holding it; the hero flew through the bus roof on his way down.
  Fixed: the bridge wall and lamps are now behind the friends, a shot of the broken bridge sits
  inside the girl's line, the entrance camera pushes in, the net stands on two pillars planted on
  the bridge walls, everyone has something to do in every shot.
- *Review 2: still not fit to show.* It passed the bus's direction, speed and stop, the cuts and
  the place. It failed how the boy and the puppy move: the boy's legs swung but his feet slid, and
  the puppy glided with stiff legs, turned on the spot and ran in front of the boy's legs. It also
  found a jump cut between the last two shots, a danger picture too small to read, and tall
  framings with the people small in the middle of the phone.
  Fixed: a planted-foot walk in the kit (measured: the worst slide of a planted foot is 0.3 mm);
  the puppy trots along a curved path on the boy's far side and faces the way it runs; the last
  two shots are one slow pull-back; the far "map" shot is gone and the bus is seen coming at the
  half-made bridge instead, which is also where the Short now ends; the tall park shot is one
  unbroken shot from above eye height, so the bridge fills the top of the phone.

**More rules.**

8. A leg swing is not a walk. The foot on the ground must stay on its spot: work the feet out
   from the distance walked, then measure them with `check_feet.py`. Do not judge feet from a strip.
9. Lean a walker about the hips, not about the feet, or the planted foot moves.
10. An animal that runs needs a path and faces along it. It never turns on the spot, and it never
    crosses in front of a person's legs (in a blocky world that looks like see-through legs).
11. Arm signs for kit people: turning an arm about Y by `sx * angle` lifts it inward across the
    body. To stretch an arm out sideways use the other sign. About X, positive swings backward.
12. A far bus and a gap in the road cannot both be read in one frame. Show the danger when the bus
    is near the gap.
13. Two cuts in a row of almost the same framing are a jump cut. Make them one moving shot.
14. In a tall frame, people spread out side by side come out small. Raise the camera so the far
    person sits above the near one, and let the place fill the top.
15. Give the reviewer the pictures and the lines only, never the plan. Both reviews found faults
    that six rounds of the maker's own looking had passed.

- *Review 3: fit to show as a first draft.* It measured rather than eyeballed and found nine
  smaller faults: the puppy turned 90 degrees in one frame at the end of its run; the bus popped
  from nose-down to level in one frame as it stopped; the hero was dark, seen from his unlit side;
  his head sat against the top of the frame for a whole shot; the mirror beam hung in mid-air for
  two frames after a cut; three people changed pose in the same frames; a lamp post rose out of
  the girl's head; the mirror did not read as a mirror. All fixed, and the puppy's turn is now
  measured by `check_feet.py` (worst turn 10 degrees a frame).

**What the owner said (29 Nov 2026, after watching the draft).** Picture, voices, bus sound and
concept: good, no concerns. The script: bad. Kitti's "I am going home" followed by the shout
"Minchu!" sounded like one silly sentence. There were too few lines and no hopeful punch lines.
The owner gave the shape the story should have: the driver sees the broken bridge, finds the
brake dead and still tells the children not to be afraid; Kitti sees the bus and tells Chukki to
call Minchu; Chukki calls him by magic; he flies in and mends the bridge; everyone ends on a
punch line. The owner also asked, twice, that the factory keep a record of every correction and
get better with every video, in script, sound and picture alike.

**What changed.**

- The script was rewritten to that shape: 11 lines became 21, and the film grew from 44 to 72
  seconds. Chukki's mirror is now how she calls Minchu, and he answers out of it. The closing
  chant is "ಮಿಂಚು ಬಂದ! ಖುಷಿ ತಂದ!". Six new shots: the driver three times, Chukki close with
  the mirror twice, and the gap as the driver sees it.
- A fresh agent now reads every script cold before any voice is recorded
  (`templates/script_review_brief.md`). Its first read found bookish words, a thing spoken of
  before it was named, and a narrator line that told two events. All were fixed before rendering.
- `series/CORRECTIONS.md` is the factory's memory: every fault with its guard, a scoreboard per
  episode, checklists for script, sound and picture, and a "Keep" table of what the owner approved.

**More rules.**

16. The script is judged first and costs least to change. Show the lines to a cold reader, and to
    the owner, before building the picture.
17. Dialogue tells the story. The narrator opens, joins and closes.
18. Read neighbouring lines as one sentence, the way a listener hears them.
19. A voice program stops at every "!". Three in a line add a second.
20. When a line changes, the timeline changes, and every frame after it must be rendered again.
    Fix the script first.
21. Measure turns as well as feet: a figure that turns more than 20 degrees in a frame has snapped.
22. Write down what the owner approves, not only what the owner corrects.

**Draft 2, with the owner's script (29 to 30 Nov 2026).** 21 lines, 71.6 seconds wide and a
49.5-second Short. The maker's checks passed: every line at least 8.2 dB above the music and
sounds, no silent second, no planted foot sliding (0.0003 m at worst), the fastest turn 10 degrees
a frame (the puppy). Looking at every strip found one fault the tools cannot see: the driver's
raised fist on "do not be afraid" is hidden behind his body (row 38). After the draft was reported
the owner said: "Awesome, this is great. So basically this is very good." The cold review of draft
2 was started twice and stopped by a spending limit both times; a third reviewer on another model
was running when this was written.

**The cold review of draft 2 (30 Nov 2026).** The third reviewer (on Opus) answered "not fit to
show yet" with 15 faults, logged as rows 39 to 53 of `series/CORRECTIONS.md`. Measuring each claim
inside the scene sorted them. Real in 3D: the mirror swings 215 degrees through Chukki's head, Kitti's
pointing hand rests on her head for 4 seconds, both children stand still, lamp posts and trees grow
out of heads. Real on screen only: the catch is filmed from beyond the net, so the bus seems to cover
the net before it touches it; Minchu seems to jump across the net at a cut although he does not move;
the beam seems to launch twice across a cut. By design: the bus slows from 15 to 8 m/s because it
coasts without brakes (row 54, for the owner to decide). Its top three fixes: the catch camera, the
children's scenes, and the bus kept in sight while the friends talk about it.

**What changes next time: a scene check built from the review.** `tools/blender/check_scene.py`
steps through every frame of any kit-built scene and measures what the reviewer saw by eye, counting
only what the camera sees: parts inside other parts (on the real surfaces, with the depth), one
figure touching another, turns over 30 degrees in a frame, jumps, lamp posts and trees crossing a
head's outline, figures whose body is still for over a second, and one-off changes going on across a
cut. `factory.py check` runs it (25 seconds for episode 1). On draft 2 it found every lamp post and
tree the reviewer named, the hand on Chukki's head, the mirror swing, the statue and the beam across
the cut, and four things the reviewer had missed: hands sunk up to 0.20 m into their own bodies, the
mirror through Chukki's head a second time at 64.0 s, Kitti still for 4.2 s in the mirror shot, and a
move that starts one frame before a cut (rows 55 to 57). Its first version had three bugs that the
pictures exposed: it measured the lamp posts before the scene had placed them, it called a 2-degree
turn 358 degrees, and it flagged every hand near a head. A tool's findings are checked against frames
before they are believed. `factory.py check --tall` now uses the Short's own cuts and keeps tall
pictures tall (row 50).

**The factory made ready for any session (30 Nov 2026).** The owner asked that everything needed
be written down so "any claude can continue and do it and use the factory and keep improving the
factory", and that it all be pushed to git. Added: `factory.py doctor` (is everything installed),
`new` (start an episode from `templates/code_episode/`), `review` (prints the cold brief, filled
in from the episode's files and the checklists in `CORRECTIONS.md`), `all` (film, mixes, checks,
Short and thumbnail in one go); `status` now prints each episode's line from the ledger.
`FACTORY.md` gained "Setting up a Mac" (with `tools/requirements/`), "Writing scene.py" and
"Ending a session". The project went to the public GitHub repository `shivhg/videofactory`, with
`key.txt`, the Python environments, the 11 GB music model, the rendered frames and the Mixkit
files kept out by `.gitignore`, after a scan of every file for keys, tokens and email addresses.

23. The factory must run from its files alone. When it changes, change `FACTORY.md` and
    `CLAUDE.md` in the same session, and run `factory.py doctor` and `status`.
24. The repository is public. Before every push, scan what is about to go up for keys, tokens and
    private email addresses, and push only when the owner asks.
25. Every fault a reviewer finds that no tool caught is a gap in the tools. Measure it, so that the
    next film is checked for it before anyone watches.

### Attempt 11: draft 3 of episode 1, and the framework (30 Nov 2026) — `series/minchu/e01_bus_and_bridge/`

**What the owner asked.** Draft 3 with new gestures, using only things that are "low resource low
cost". Then, while it was being fixed shot by shot: "all the fixes you make are generic ... we must
build framework around each character and higher level framework around adults kids dogs and more
and reuse when generating so we get better and better".

**Lip sync with no new tool.** Rhubarb's macOS build is for Intel only and this Mac has no Rosetta
(installing it is the owner's choice). The mouths now follow the recordings with our own code
(`K.Voices`): loudness opens the mouth, brightness makes it wide or round.

**The framework.** `tools/blender/minchu_kit.py` now has three layers: kinds of body (child, adult,
dog), the characters (each one of a kind, with a seed so two never move as one, and what only they
can do: only Minchu flies), and 17 named gestures written once. A scene blends gestures by name
(`K.arms`), and the hand guard (`K.clear_all`) stops every hand at every body, its own or anyone's.
Episode 1's scene lost all its hand-set arm angles but one (row 67). `tools/blender/test_kit.py`
(`factory.py kit`, 5 seconds) puts every gesture on every character and measures: 585 poses with
no hand in its own body, 992 changes of gesture with the guard adding at most 21 degrees in a
frame, the puppy trotting under a hand and a friend stepping into an outstretched arm with no turn
over 5 degrees a frame, and how far each gesture reaches.

**What building the guard taught.** Each of these made a jerk worse than the touch it prevented,
and the kit test caught every one: choosing the smallest of several escape turns (flips of up to
142 degrees); blending arm angles by "the nearest way round" (turns of 338 degrees); `idle()`
adding to itself on every call; an easing push that went into the own body; a push straight at a
person that flipped sides on a tiny sideways part; a skirt that pushed an arm sideways. A fixed
order of escape ways, plain blending of gestures written on the right side, and pushes that never
point into the own body fixed them (rows 58 to 64).

**The scene, draft 3.** New shots for the driver (the gap as he sees it, his foot on the dead
pedal, turning to the children), the bus heading for the gap while the friends talk (bus_coming,
bus_nearer, oncoming), the catch filmed from in front of the net, ripples on the river, Minchu
landing beside the bus and staying for the thanks. Before any review the scene check found a tree
behind Minchu's head in the catch, the last bridge lamp and park trees behind heads, and Kitti's arm
turning 43 degrees in a frame; all fixed. Then: pass-through 0, touching 0, fast turns 0, jumps 0,
heads 0, still 0, cuts to look at 0, in the wide film and in the Short.

26. Fix at the lowest layer where it is true: kinds, then characters, then gestures. An episode
    only stages: who does what when, where they stand, what the cameras see.
27. After any change to the kit, run `factory.py kit`. A new gesture, kind or character is tested
    there before a scene uses it.
28. A safety net must not cause a worse fault than the one it catches. Test it on every pair of
    gestures and with people walking into reach, not only on still poses.
29. Run the scene check after every change to a scene, not only at the end: it is 25 seconds and
    it finds what a reviewer would.
30. Only free, light tools (the owner's rule). Our own code in the kit comes before a new model.

**The owner's verdict (30 Nov 2026).** After watching draft 3 at 480p the owner said "its looks
acceptable so its good", then "dont make more iterations on michu we can improve over course not
all at 1 video so we finalise", and stopped the cold review of draft 3 while it ran. The sharp render
(1280 by 720, and the Short at 720 by 1280) was made from the same scene that passed the scene check;
`factory.py check` was not run again on it. Rows 38, 49 and 53 stay open for the next episode.

31. A finished episode is not iterated. When the owner calls an episode final, what is still wrong
    becomes a row for the next episode, fixed in the kit or the checks, not in the finished film.

### Attempt 12: the comedy Reels, episode 1's script and voices (30 Nov 2026) — `series/sukha_samsara/e01_kitty_party/`

**What the owner asked.** A new series for adults: Kannada comedy of 40 to 60 seconds about groups
such as an aunties' kitty party or the gym, in the Reels shape only, script first, reusing what the
Minchu factory already has ("you can reuse all intellegence for michu series").

**What was built.** The factory learned series of their own (`series.json`: tall only, captions,
the comedy checklist and template, voice settings). The kit got the four aunties on one `aunty()`
builder, a smaller head for grown-ups, things held in a hand that the guard knows about, the
clubhouse, and a camera helper that puts faces where Instagram's bars and the captions leave room.
The kit test passes for eight people and 20 gestures.

**Script draft 2 and its voices.** A cold reader checked draft 1 (rows 68 to 73), and draft 2 fixed
what it found. The voices came to 47 seconds once the Microsoft voice's one-second pauses at full
stops were cut short (row 76).

**What the owner said.** After hearing the voices: "ondu nisha e barbell? e color? i got confused
after this whats the comedy here whats the catch what is happening between ladied nothign is clear
lets get script correct first". Draft 2 had two jokes, left steps to the picture, and line 6 was
garbled (rows 74, 75). The cold reader had not noticed, because it was given the picture notes.

**Draft 3.** One joke, written first as the script's `catch`: Padma mocks Shanta's WhatsApp
sarees; her 40,000-rupee "only one piece" saree and Saroja's 60,000-rupee one turn out to be the
same 900-rupee saree, which Shanta supplied to both shops; then both fall for "only one piece"
again. Every step is said aloud, the aunties name each other, and Vimala has no lines, so there are
three voices to tell apart.

32. A comedy script must work with eyes closed. The picture adds to a joke; it never explains it.
33. One joke per Reel, written first as the `catch`. A cold reader who gets the lines without the
    picture notes must retell the same joke.
34. Give the voice program whole phrases: no part of one or two words, no word cut short with ್,
    English words only when everyday.

**The cold read of draft 3.** The reader was given only the lines, with no picture notes and no
catch, and retold the catch correctly in its first sentence. Its fixes went in (rows 81 to 84):
one lakh instead of sixty thousand, because ನಲವತ್ತು and ಅರವತ್ತು sound alike; Saroja tops Padma in
every line; line 7 names what matches (the peacock border, written ಅಂಚು); line 10 names Shanta;
an exact beat before the price. The voices step now also writes the listening copy that the owner
hears first.

**The owner on the voices of draft 3.** "the first voice which talks who u used that is not natural
and it has most time" (Padma, the Microsoft voice Sapna). Every aunty moved to the IndicF5 woman the
owner approved for Minchu's narrator: Padma as she is, Saroja raised, Shanta lowered (row 85).

35. The Microsoft Kannada woman (Sapna) is not natural to the owner's ear. Main characters use the
    IndicF5 woman; the character who speaks most gets her unchanged.

**The owner on draft 3 with the new voices.** "ok this is promising now"; "the first lady this
opening is much better". Then, line by line: a pause after ಶಾಂತಾ; a drawn-out ಹೌದಾಆಆ before ಎಷ್ಟು
ಕೊಟ್ರಿ; prices people meet in life (six and ten thousand); space before Saroja first speaks, and
"ಅಷ್ಟೇನಾ... ಪದ್ಮಾ, ನಂದು... ಹತ್ತು ಸಾವಿರ" with pride on the number; Saroja's boast rewritten in the
owner's words (a special piece for a regular customer); "ಬರೀ ಒಂಬೈನೂರು"; and Saroja's "ಅಯ್ಯೋ, ನಾನು
ಹತ್ತು ಸಾವಿರ ಕೊಟ್ಟೆ! ಎಂಥಾ ಮೋಸ!" (rows 86 to 91). The voice tool learned to open a pause after a single
word and to leave a beat before a new voice (`first_gap`). Draft 5 has all of it, plus the North
Karnataka lines of draft 4, which a dialect check confirmed.

36. The owner directs the delivery by ear: pauses, drawn-out words, a beat before a new voice. Each
    becomes something the voice tool can do from the script ("...", a repeated vowel, `first_gap`),
    so the next Reel gets it without asking.
37. Comedy numbers must be ones the audience meets in life. Big numbers sound made up.
38. What one series learns, every series gets (the owner, 30 Nov 2026: "all this learning which
    stays for all the seriece anf future vides of michu and this series of apartment"). Rules 32,
    34, 36 and 37 were learned on the comedy and hold for Minchu too. They live in the factory's
    defaults, in "The checklist for every script", in the voice tool and in the kit; a series'
    own files keep only what makes it differ. A finished episode is locked by its `FINAL.md`.

**Pauses after one word, draft 5.** The first pause step put three of five pauses in the wrong
place: inside the drawn-out ಹೌದಾಆಆ, on a hum inside ನಂದು, and after ನೋಡಿ! instead of after ಶಾಂತಾ.
Measuring the sound on both sides of each pause found all three before the owner listened (row 92).
With the fixed step, draft 5's voices run 53.4 s. All three pauses fall in a silence the voice made,
with no retake needed. Lines 1 (3.32 s, with its pause) and 6a (3.24 s) are a little over the 3.2 s
caption limit. The owner: "no not good this is even bad with pause it kind of jerks and stops
uneven". Measuring showed every cut between words, yet the line still jerked: a line said in one go
does not stop where it is cut. Each "..." is now a break between pieces said on their own.

39. Never cut silence into a line the voice said in one go: the words before the cut were said
    leading into the next word, so the pause jerks (the owner: "it kind of jerks and stops uneven",
    row 93). A pause is a break between two pieces, each said on its own. Measure loudness only
    where the voice speaks.
40. IndicF5 talks right up to the end of the time it gives itself, and 12 of 31 recordings stopped
    while the voice was still loud (row 94). More time (a lower speed) did not change that. Every line
    and piece is faded in over 10 ms and out over 50 ms where it is joined or placed. A doubled vowel
    (ಹೌದಾಆಆ) is said at speed 0.6, so it drags.

**Draft 6.** The owner on draft 5 with the pieces and soft ends: "this is good"; and "north karnataka
slang was good to hear but was not consistent throight for the character ... it feels 4 but i think
3". Shanta's first line had the Bengaluru ಹೌದಾ that the owner dictated, so she sounded like two
women. Every Shanta line is now North Karnataka (row 95). ಹೌದೇನ್ರೀಈಈ at speed 0.6 holds its ರೀಈಈ
for about half a second. 55.0 s in all.

41. One way of speaking per character, in every line. Write a line the owner dictates in the
    speaker's own dialect, and say so.

The owner on draft 6: "the audio is good we can move ahead first lets get how characters looks in
image". The script and the voices are approved; the characters' look comes next, before any scene.

**The aunties' cast sheet.** A new step, `factory.py cast`, draws every character of a series full
length and face, each in her own pose, under one camera so sizes compare. Sheet 2 showed four toy
faces (big square eyes, a grin, no forehead, the bindi between the eyes like a red nose), a saree
that was a box skirt with a beauty-contest sash, gold that looked olive, and three aunties in one
saree (rows 96 to 99). I asked whether to keep the blocky look and fix those; the owner answered
about the clothes: "we can keep 2 ladies who bought saree with saree 1 selling saree with saree 1
with other dress as it monotonous like chudi or dress". Made: a grown-up's face for grown-ups who
are given one (Minchu's friends and the bus driver keep theirs), a saree with pleats and a real
pallu, a non-metal gold, Vimala in a churidar, and clothes as props of each builder with the
episode's `script.json` "dress" changing them (e01: Saroja in Padma's saree). The first churidar
dupatta, a V across the chest, read as a collar badge; its two ends now hang down the front. The
first grown-up mouth looked open at rest; it is now a line between closed lips. Kit test PASS
with every piece of clothing counted as solid.

42. What a character wears is a prop of the character, with their own as the default; an episode
    changes it in one place (`script.json` "dress"), so the same joke costume is never copied into
    the kit, and every series' characters keep their own look between episodes.
43. Look at a still's face from the close-up, not the full shot: at Reel size a dark mouth line half
    the lips' height reads as an open mouth.

**Fingers.** The owner: "adding fingers is difficult?", then "at least 2-3 fingers make it better",
still fingers being enough. The aunties' hands now have three still fingers and a thumb, the palm to
the front where the kit's hands hold things. A hand that holds something grips it: its fingers fold
away so none goes through the phone or the bonda. The first gripping thumb stuck out sideways like a
thumbs-up; it now lies along what the hand holds. The hand guard tests the fingertips; kit test PASS
(1,377 poses, nothing deeper than 0.000 m). Seen in close-ups of six hands, not only in the sheet.

44. Check a small part (a hand, an earring) in a close-up render of its own; on the full sheet it is
    a few pixels and its faults do not show.

The owner on cast sheet 4 with the hand close-ups: "ok looks good lets keep this". The aunties'
look is approved (CORRECTIONS.md "Keep").

### Attempt 13: the comedy episode 1's picture, drafts 1 and 2 (30 Nov 2026) — `series/sukha_samsara/e01_kitty_party/`

**The scene.** `scene.py` on the kit's `Episode` frame holds only the story: where the aunties stand, who does what on
which line, and what the cameras see. The kit gained looks blended as angles (`gaze`), cheating out (`cheat`), walking
from spot to spot (`walk_between`), the weight of a gesture (`on`) and framing faces and groups (`aim_face`,
`aim_group`). `check_scene.py` measured the scene before any picture, in about 20 seconds, and found the physics faults
before the look sheet: arms flipping, a head spinning through its own look, a window frame behind heads, collisions in
the rush, a shock begun before its cut, backs to the camera, faces not seen (rows 101 to 108).

**Draft 1.** 480p, tall, 55 seconds, the approved voices only (`sound.json`: no music until the owner has seen the
picture), Kannada captions. The scene check: 0 in every count but one cut to look at (a continuing bite). Looking at
every shot strip and cut strip still found four faults: Shanta's face grey-green in all her own shots, because the light
came from the side she turned away from; her phone reading as Vimala's; Saroja hidden behind Padma in the rush; and a
last shot without the two buyers in it (rows 109 to 111).

**Draft 2.** Each fault went to the factory first. The kit lights a room as a stage, a key from each side of the
cameras (`stage_light()`); it marks what a hand holds, and each prop says how it is carried (`hold()`, `arms()`). The
scene check measures a face in shade as the camera sees it, and a held thing seen against someone else. Both new
measures were run on draft 1's scene with the old light: they flag what was seen by eye (Shanta for 21.9 s, Vimala, the
phone, the cup) and pass the faces that looked right. A first measure of the face's front alone flagged faces that
looked right, and a first ray through the phone's middle saw Shanta's own arm and missed the fault; both were changed
before they were trusted. A gesture to carry a cup close in front failed the kit's own test (row 112) and was not
kept. Then the story: Vimala by the chairs, the rush in a line seen side by side, the last shot from the front. The scene
check: 0 in every count.

The owner, twice while this was being fixed: "hope all the fixes are generic we dont have to do it across series same
fixes", then "all things should be fixed at factory if its factory specific or char like this like react components".

45. Light a room as a stage or a sitcom set: a key from each side of the cameras. People who talk face each other,
    sideways to the cameras: one key from the side leaves whoever faces away grey, and one from the front lights
    neither face well.
46. Measure what the camera sees, not a stand-in for it: a blocky head turned away shows its cheek more than its front;
    a thing held out toward the camera has its holder's own arm right behind it and is read by what is round it.
47. Before trusting a new measure, run it on the fault that called for it (the old scene, the old light). It must flag
    what was seen by eye and pass what looked right.
48. Looking at every strip still finds faults the measures miss. Each one found becomes a measure, so the next
    episode's check finds it with nobody looking.

**Draft 3 (the scene).** One full-size frame of draft 2 showed a fist beside Shanta's head: Padma's hand, still up from
her shock across the cut, 0.8 m from the next camera. Three measures went into the factory (rows 113 to 115): a hand or
arm in the picture with nothing else of its owner; a gesture made while the shot is on her, with the hand out of the
picture (the kit's `arms()` now marks each arm's gesture); and a speaker in profile. On draft 2 they found 14 more
stretches nobody had seen, most of them close shots framed on the face alone, which cut off the gesture that went with
the line. The kit's `aim_group(also=...)` and `reach()` now frame a face with its gesture's hands, and a "stop" gesture
stays in a two-shot. Each measure was first made to flag only what a look at the frames confirmed: a fingertip two
pixels wide at the edge, and Vimala small in the background of a close shot, were taken out. A fix that moved one
camera made a new fault elsewhere twice (a wider shot took in Shanta's phone; another angle put Padma in profile); the
check after each change caught both before any render.

49. In a tall frame a gesture needs room: a hand thrown up or out leaves a close shot. Frame the face and the hands
    together (`aim_group(also=reach(...))`), or give the line a gesture that stays near the body.
50. A speaker in profile is a face not seen: a blocky face at 80 degrees shows one eye and no mouth. Two who talk
    cheat out, and the camera sits on the side they turn to. For a line said together, one face is enough.
51. Every camera change is measured before the next: moving a camera to fix one thing moves everything else in it.

**Draft 3 (the film) and the cold review of draft 2 (30 Nov 2026).** Draft 3 was rendered with the scene check at 0. The
cold review of draft 2 (31 minutes) found three faults no measure had caught: Saroja's leg and hand jumping 21 cm in one
frame where one walk gave way to the next, Shanta's head jumping at loud syllables, and the phone covered by Padma's
fist for the last 3.7 s. All three were in the kit or in how every scene used it: the walk ended feet together only
when the distance fitted its steps, and every scene nodded the head with the mouth's own opening. Fixed in the kit for
every character (`steps()`, `Voices.nod()`, `reach_for()`), with two new measures (jerks, held things covered) that find
all three in draft 2. Fixing the walk moved something else: Saroja now stands 3 cm taller after her walk, and the hand
guard swings her resting arm in two frames (row 118, open). The owner, two hours into the picture: "does every video
takes this long like 2 hours i can giveup if its getting this long its not feasible or all of this is 1 time?" Most of
the two hours built things every later video reuses (the aunties, the clubhouse, gestures, carrying, the light, nine
measures). What each episode still needs by hand is placing people, a gesture per line and a camera per shot; the
camera was the biggest hand job. Next time: the kit chooses the camera from who speaks and her gesture; the fresh review
only on the draft about to be approved (asked of the owner).

52. Anything that moves a body from a value that can jump (a mouth's opening, a weight switched on) is smoothed over
    0.3 s or more first, or it jerks.
53. A move ends in the pose the next move starts from: a walk ends feet together, so nothing snaps when the next begins.
54. The owner counts the hours per video. Every fix goes where the next video needs no hand work for it.

**The speed trial (30 Nov 2026).** The owner asked for a one-minute video in five minutes and left for an hour: "get time
down as much as possible". Measured on the 54-second film: voices from about 13 minutes to 176 s, picture from 160 s to
65 s, mix 4 s: about 14 minutes down to about 4 (the table is in FACTORY.md, "Speed"). What worked: the voice model on
the Mac's graphics chip, half its refinement steps, fewer smoothing samples with more Blenders, rendering runs of
frames, captions drawn at once. What did nothing: more processes or bigger batches on a graphics chip that one job
already fills. A scratch file named `profile.py` beside a test script broke Python's own `profile` module for torch.

55. Before making anything parallel, find what is full. Here it was the graphics chip, so doing less per item (steps,
    samples, a shorter voice sample) paid and doing more at once did not.
**The night of 30 Nov 2026: draft 4, and the kit stages a scene.** The owner watched the fast trial ("this is good
almost same quality"), said "experiment with different kidn sof videso ... experiment and finalise", and slept.
Done: draft 4 of the comedy's episode 1 measures 0 (the hand guard's arm swing, a head shake that jerked, a false
pass-through in the check, short steps under a saree); the series got its music, made once; the film step renders a
crashed part again. Then `tools/blender/auto_stage.py`: a talk staged from the script alone. Its first try had 8 kinds
of fault, every one found by `check_scene.py` and turned into a rule of the staging in four rounds (row 128). Episode
1 restaged from 12 lines of stage.json measures 0, and a new 17-second script became a film in 80 seconds. The cold
review of draft 4 found look faults the measures do not see: grey forearms (the same at 32 samples, so not the speed
settings), legs through sarees (fixed), a sip that misses the mouth. Not done: a Minchu trial (its rescues need
flying and light, which the staging cannot do yet); the grey forearm's cause. The owner has not yet seen or heard any
of this: draft 4, the two trials, the music, the faster voices.

**1 Dec 2026: one new concept for each series, timed.** The owner: "can you do 1 new concept for both the series see how long
it takes". Comedy `e02_morning_walk`: idea and script 2 minutes, voices 3 (while a cold reader read the script, 1 minute),
its fixes and the changed lines' voices 2, scene check, film, mix and check 2.5: about 10 minutes, and the owner said
"this is fine it took 10 min we are good with this". Then the generic rules the two scripts taught changed the staging, so
the comedy was rendered twice more (a minute each). Minchu `e02_kite_in_tree`: script and voices as fast, but the staging
could not fly anyone in, place a tree or draw light; teaching it took about 15 minutes and five rounds of the scene check
(row 129), and the owner asked "where are we again this too long" before it was done. What changes next time: show the
first video the moment it exists, before starting the second; and when a script needs something the staging cannot do,
say so and give the time it will cost before starting.

57. The measures are what made automatic staging possible: each fault the check found became a rule in one place,
    and the next script got it free. Build the check first, then the generator.
58. A rule that fixes one scene must pass the kit's own test before it stays: two of three tries at the hand guard
    fixed the arm swing and broke twenty gesture changes.

56. Time a step with its real tool, not only the trial script: the factory's voice tool at first took the slow road
    (a setting of the model sent it back to 32 steps), which only timing the tool itself showed.
