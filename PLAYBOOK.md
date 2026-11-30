# Playbook: how an episode is made

Follow the steps in order. Each step has a check that must pass before the next step starts.
The reasons behind these steps are in `LEARNINGS.md`.

## Step 1. Write the episode plan

Copy `templates/episode.md` to `episodes/epNN_name/episode.md` and fill it in.

- **Story in scenes.** Five to seven scenes of 2 to 7 seconds, 30 seconds in total. One or two
  actions per scene. Each scene is its own clip, but together they must read as one story.
- **The map.** One fixed layout for the whole episode: where the road, river, buildings and
  characters are, and which way everything travels on screen. Write it in words.
- **Continuity table.** For every moving thing (the bus, Loop), write for every scene: is it
  visible, where is it, which way is it going, how fast. Read down the column: positions must only
  move forward, speed must not change without a story reason.
- **Lines.** Every spoken line, word for word, and who says it.

Check: could a stranger draw the map and the path of the bus from the plan alone?

Staging rules:

- Moving things travel sideways across the screen, always the same way (left to right).
- If a moving thing is in the frame, it moves. If it cannot be made to move correctly in a scene,
  keep it out of the frame.
- Work out the speed before making stills: speed = distance travelled ÷ seconds, in lengths of the
  moving object. Keep it near the same number in every scene (the bus: about 1 length per second).
  A big object in a tight frame has little room to travel, so the scene must be short or the object
  must enter or leave the frame.
- If the story needs something to wait (the bus must not reach the gap yet), give the story a
  reason the audience can see: time slows, the camera cuts away.
- Only one strongly coloured thing of each colour. The bus is the only yellow thing.

## Step 2. Collect the assets

Reuse `assets/` first. Make new reference pictures only for what is new in this episode.

- Character: front view and action view exist for Loop. A back view and a face close-up would help.
- Vehicles and props: a clean side view and a three-quarter view.
- Location: one master picture per camera position, with nobody in it.

## Step 3. Make the stills

Tool: `kling-image/v4.0/edit` through `tools/hf.py run` (about $0.063 a still).

For every scene make a **start still**, and an **end still** whenever something must arrive
somewhere. Make the end still by editing the start still, so the place stays identical.

- Say which way every vehicle faces and that it keeps facing that way.
- Say "keep every part of the background exactly where it is".
- Ask for "no text, no lettering, no numbers".
- Describe only what should be seen.

Checks on every still, before any video:

1. Against the map: is everything where the plan says, facing the right way?
2. Measure, do not eyeball: bus position and size with `bus_mask` from `tools/assess_video.py`;
   alignment of a start/end pair with template matching (a few pixels of drift is fine, a shifted
   bridge is not).
3. Speed: (end position − start position) ÷ seconds ÷ bus length. Is it near the target?
4. Loop on-model, no stray text, nothing extra in the background.

If two stills of the same place disagree, fix them or build one from the other by pasting the
matching part across (they line up to within a few pixels).

## Step 4. Write `shots.json`

Copy `templates/shots.json`. One entry per scene: name, seconds, start still, end still, the
expected lines, the prompt.

Clips start slowly and slow down into the end still. So for every shot with a moving vehicle set
`"extra_seconds": 1` or `2` (render longer than needed) and, after looking at the motion report,
set `"skip_start"` to the second where the vehicle is up to speed. `"seconds"` is the length that
goes into the film; the rest is thrown away.

Prompt pattern, in this order:

0. "Generate single shot. Real-time motion, no slow motion. The bus travels from screen-left to
   screen-right for the whole shot and never reverses or stops." (Leave out "no slow motion" only
   in a shot that is meant to be slow.)
1. Style in four words. Camera: where it is, how it moves, for the whole shot.
2. What moves, which way, how fast, and that it is already moving in the first frame.
3. What stays put.
4. Dialogue word for word, with the voice described the same way in every scene.
5. Different action for each background character, so they do not move in step.
6. Sounds. "No music." (Higgsfield has no music model; music is added afterwards if wanted.)
   In a shot with no lines write "No dialogue." or the model invents some.

Say "the boy", not "Loop", outside quoted dialogue.

## Step 5. Draft render at 480p

```
tools/.venv/bin/python tools/film.py render episodes/epNN_name/attemptN
```

About $0.0375 per second on Wan 3.0, so a 30-second draft is about $1.13. All scenes render at once
in a few minutes. To redo single scenes: add `--only S3,S5`.

## Step 6. Build and check

```
tools/.venv/bin/python tools/film.py build episodes/epNN_name/attemptN
```

This stitches the film and writes `assessment/`. Then, every time:

1. **Motion report** (`assessment/report.txt`): speed, direction, size, FROZEN flags, and what
   changes across each cut. Every flag needs either a fix or a story reason.
2. **Shot strips** (`shot_*_strip.jpg`): look at every one, six frames a second.
3. **Cut strips** (`cut_*.jpg`): look at every one.
4. **Dialogue** (`dialogue.txt`): expected line next to what was heard.
5. **Story checklist** from `LEARNINGS.md` section 3, scene by scene.
6. **Second opinion:** start a fresh review agent. Give it the strips and the episode plan, not
   your notes or your opinion. Ask it to list everything that contradicts the plan or looks
   physically wrong.

Fix what fails by re-rendering only those scenes. First try trimming (`skip_start`, a shorter
`seconds`), which is free. Expect about three takes per usable shot; earlier takes are kept in
`shots/earlier_takes/`. If the same scene fails twice, change the stills or the staging, not just
the prompt.

## Step 7. Show the owner the draft

Say what passed, what did not, and what could not be checked (sound quality, music). The owner's
notes go into the attempt log in `LEARNINGS.md` in their own words.

## Step 8. Final render

Only after the draft is approved: `film.py render ... --res 720p` (about $2.25 for 30 seconds), then
build and check again, because a new render is a new take and can fail differently.

## Step 9. Log it

Add the attempt to `LEARNINGS.md`: what was tried, check results, owner's verdict, cost from
`tools/requests.jsonl`, and any new rule. Copy reusable stills into `assets/`.

## The richer route: Seedance 2.5 multi-shot segments (added 28 Nov 2026)

The owner preferred this look to the stills-and-Wan route above. Use it when the episode should
feel alive (crowds, camera movement) and the budget allows about three times the cost per second.

1. Plan and stills as in steps 1 to 3. Fewer stills are needed: one clean picture each of Loop, the
   vehicle or prop, and each camera view of the place.
2. Write one prompt per segment of 8 to 12 seconds, holding two or three shots: say what each
   reference picture is for ("@Image 1 is ..."), a direction lock, then "Shot 1 (0-4s): ...",
   "Shot 2 (4-7s): Cut to ...". Fill the world: people, animals, things that react.
3. Render with `draft: true` on `bytedance/seedance-2.5/reference-to-video` (480p, $0.1177 a
   second). See `attempt5_seedance_rich/run_segments.sh` for a working example.
4. Find the cuts and the overruns, write `edit.json`, run `tools/cut_segments.py ATTEMPT`, then
   `tools/film.py build ATTEMPT` and do every check in step 6.
5. A draft can be finalised to 1080p with the same motion, at $0.6518 a second for the whole
   segment. Ask the owner first; it is the most expensive step in the project.

