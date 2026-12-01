# The video factory

This project is a production line. Each run of the line makes one episode: a wide film for TV and
the YouTube main feed, a tall Short that points to it, a thumbnail, and the title and description
text. Everything is made in code on this Mac and costs nothing. The owner's rule (30 Nov 2026):
only tools that are free and light on the Mac. A tool or model that needs a big download, a large
graphics card or a paid service is not used, however good; ask the owner before adding any new one.

A new session should read this file, then the series' own files, and carry on from the ledger.
Nothing about the story world lives only in someone's memory.

Two commands tell you where you are: `tools/.venv/bin/python tools/factory.py status` (every
episode, its line in the ledger, and the faults not yet closed) and `factory.py doctor` (is
everything installed). Below, `factory.py` is short for `tools/.venv/bin/python tools/factory.py`,
run from the project folder.

## Setting up a Mac

A fresh clone of the repository has the code, the stories, the voices and the music, but not the
programs, the Python environments, the model weights or the Mixkit sounds. To get them:

1. **Programs.** Blender 5.3 in `/Applications/Blender.app` (from blender.org), Google Chrome (it
   draws the Kannada lettering), and from Homebrew: `brew install ffmpeg uv`.
2. **The tools' Python** (numpy, OpenCV, the English speech checker):
   `uv venv --python 3.12 tools/.venv && uv pip install --python tools/.venv/bin/python -r tools/requirements/tools.txt`
3. **The IndicF5 voice Python** (the narrator, Chukki and the children):
   `uv venv --python 3.10 tools/.venv-indicf5 && uv pip install --python tools/.venv-indicf5/bin/python -r tools/requirements/indicf5.txt`.
   This installs IndicF5 from the makers' own GitHub (`ai4bharat/IndicF5`) at a fixed commit. The
   model on Hugging Face is gated: the owner accepts its terms on the website and logs in in their
   own Terminal with `tools/.venv-indicf5/bin/hf auth login`. Never type or paste a token for them.
   The first line spoken downloads the model.
4. **The music model** ACE-Step 1.5 (about 10 GB; ask the owner before downloading):
   `git clone https://github.com/ace-step/ACE-Step-1.5 tools/ext/ACE-Step-1.5`, then
   `git -C tools/ext/ACE-Step-1.5 checkout ca1e85fe9430179831e6bc6be790c332190a3866` (the version
   used for episode 1), then inside that folder `uv sync` and `uv run acestep-download`.
   `checkpoints/` should then hold `acestep-v15-turbo`, `acestep-5Hz-lm-1.7B`,
   `Qwen3-Embedding-0.6B` and `vae`.
5. **Recorded sounds.** The Mixkit sounds are not in git (their licence allows use in our films,
   not passing the files on). Download each one named in `assets/sounds/mixkit/SOURCES.md` into
   that folder under the file name listed there. Ask the owner first.
6. **The character voices** Minchu, Kitti and the driver come from Microsoft's edge-tts, run with
   `uvx edge-tts` (nothing to install; it needs the internet and sends each line's text to Microsoft).
7. Run `factory.py doctor` until it says "everything is in place".

Then `factory.py all series/minchu/e01_bus_and_bridge` rebuilds episode 1. The voices and the
music are kept in git, so nothing is recorded or composed again. It takes about seven minutes.

## Where everything lives

| Path | What it holds |
|---|---|
| `series/CONCEPTS.md` | The borrowed formats and the idea lists for every series |
| `series/CORRECTIONS.md` | Every fault ever found, how it was fixed, and what stops it coming back |
| `templates/review_brief.md` | The brief for the cold picture reviewer (`factory.py review` fills it in) |
| `templates/script_review_brief.md` | The brief for the cold script reader (`factory.py review --script`) |
| `templates/code_episode/script.json` | The starter script that `factory.py new` copies, with the format explained |
| `templates/comedy_reel/script.json` | The starter script for a comedy Reel (hook, rise, reveal, twist, callback, and the `catch`) |
| `series/<name>/series.json` | What makes a series different: its shapes, captions, audience, checklist, template, voice settings (see "A series of its own") |
| `tools/requirements/` | The exact Python packages of `tools/.venv` and `tools/.venv-indicf5` |
| `series/<name>/WORLD.md` | The canon: the one idea, the characters, the town, what repeats |
| `series/<name>/cast.json` | One fixed voice per character. Never change a voice once an episode is posted |
| `series/<name>/EPISODES.md` | The ledger: every episode, its state, and what it added to the world |
| `series/<name>/BACKLOG.md` | The queue of episode ideas, in the order to make them |
| `series/<name>/eNN_title/` | One episode (see below) |
| `tools/blender/minchu_kit.py` | The framework every episode is built from: kinds of body (child, adult, dog), the characters, the named gestures, the hand guard, lip sync from the recordings, walking and trotting, the bus, the town set, sky, cameras (see "The framework") |
| `tools/blender/test_kit.py` | The kit's own test: every gesture on every character, measured (`factory.py kit`) |
| `tools/blender/cast_sheet.py` | The cast sheet: every character of a series, full length and face, in the kit's light, each in the pose `CHARACTERS` gives them (`factory.py cast series/<name>`, about 6 s; writes `series/<name>/look/cast_vN/sheet.png`) |
| `tools/blender/check_scene.py` | Measures every frame of an episode's scene (run by `factory.py check`) |
| `tools/factory.py` | One command per step of the line |
| `assets/sounds/`, `assets/voices/` | Real recorded sounds and the voice references |
| `episodes/` | The old AI-video attempts. History only; do not build there |

An episode folder:

| File | Made by | What |
|---|---|---|
| `script.json` | a person or Claude | Beats, and the lines in each beat: who says what (format in `templates/code_episode/script.json`) |
| `voice/`, `timeline.json` | `factory.py voices` | Every line spoken; the start and end of every beat |
| `scene.py` | Claude | The picture, placed from the time alone; one camera per beat (see "Writing scene.py") |
| `check_feet.py` | Claude | The episode's own measurements: feet that slide, turns that snap, top speeds |
| `events.json` | `scene.py` | When each sound happens (barks, horn, the bus's distance) |
| `look/vN/sheet.png` | `factory.py look` | One picture per shot |
| `sound.json` | Claude | Which music and which recorded sound plays at which moment |
| `sound/music_*/` | `tools/make_music.py` | Music takes from the local music model |
| `build/` | `factory.py film`, `mix` | The silent picture, the film with sound, the sound report |
| `assessment/` | `factory.py check` | Motion report, shot strips, cut strips; `check_scene.txt` and the episode's own measurements |
| `thumbnail/`, `publish.md` | Claude | Thumbnail, title, description, tags |
| `POSTED.md` | after the owner posts | The links and the date |

## The line, step by step

1. **Pick.** Take the top idea in `BACKLOG.md`. Read `WORLD.md`, `EPISODES.md` and
   `series/CORRECTIONS.md` first, so that no old fault is made again. Then
   `factory.py new series/minchu eNN_short_name` makes the folder with a starter script and the
   last episode's sound plan.
2. **Script.** Write `script.json`. Rules are in "Writing rules" below. Then
   `factory.py review series/minchu/eNN_name --script` prints the brief for a cold reader: give it
   to a fresh agent and fix what it finds, before any voice is recorded. The script is the
   cheapest thing to change and the first thing a viewer judges. Show the lines to the owner too.
3. **Voices.** `tools/.venv/bin/python tools/factory.py voices series/<name>/eNN_title`.
   The voices decide how long each beat is. Change the script, run it again: `voice/made_from.json`
   remembers the text and voice of every recording, so only the lines that changed are recorded
   again (`--only L3,L7` forces some). It also writes `build/<episode>_voices_only.m4a`, every line
   at its time and at the same loudness, for the owner to hear the script before any picture.
   A held beat inside a line is written "..." between parts of at least three words each; between
   lines it is the next line's `gap`.
4. **Scene.** For a new series, and after any change to how a character looks, first show the
   owner the cast sheet (`factory.py cast series/<name>`) and get a yes: no scene uses a character
   whose look the owner has not seen. Then write `scene.py` on the kit's `K.Episode` frame (see
   "Writing scene.py"), and run `check_scene.py` on it before any picture.
   It only says who does which gesture when, where people stand and what the cameras see. What
   someone wears differently in this episode goes in `script.json` "dress" ({name: {prop: value}},
   the props of the character's builder, such as an aunty's `saree`, `border`, `blouse`), read by
   the scene and by `factory.py cast <episode folder>`, which shows the cast so dressed. New
   people, gestures, vehicles or places go into the kit, not into the episode, so the next episode
   can use them; run `factory.py kit` after any change to the kit. Copy `check_feet.py` too and
   point it at the new scene's walkers and runners.
5. **Look sheet.** `factory.py look ...`. Look at every picture. A doubt about a still is a stop
   sign: fix it before going on.
6. **Draft picture.** `factory.py film ...` (480p).
7. **Music.** `tools/make_music.py`, run inside `tools/ext/ACE-Step-1.5` with `uv run python`.
   Make two takes of each mood and list them in `sound.json` (a second plan, `sound_b.json`, uses
   the other takes so the owner can compare by ear). Episode 1's two moods, which the owner liked:
   `cd tools/ext/ACE-Step-1.5 && uv run python ../../make_music.py --caption "tense fast chase music for a children's cartoon, instrumental, pizzicato strings, bansuri flute, tabla and dholak percussion, urgent rising melody, playful not scary, clean bright mix" --seconds 28 --bpm 132 --key "D minor" --takes 2 --seed 21 --out-dir <episode>/sound/music_chase`
   and the same with `--caption "happy triumphant celebration music for a children's cartoon, instrumental, bright bansuri flute melody, hand claps, tabla and dholak, shehnai, joyful and catchy, clean bright mix" --seconds 20 --bpm 132 --key "D major" --takes 2 --seed 31 --out-dir <episode>/sound/music_happy`.
   Use an absolute path for `--out-dir`. Make the chase piece at least as long as the danger lasts.
8. **Sound.** `factory.py mix ...`. Read `build/sound_report_wide.txt`: every line should be at
   least 8 dB above the rest, and no second should be silent.
9. **Checks.** `factory.py check ...`. Besides the strips and the motion report it runs
   `tools/blender/check_scene.py` and the episode's own `check_*.py` inside the scene, frame by
   frame. Read `assessment/check_scene.txt`. Its last line, "ON SCREEN: ...", should say 0 for
   pass-through (a part inside another, measured on the real surfaces), touching (one figure's
   hand on another), heads (a lamp post, tree, window frame or balloon crossing a head's outline),
   still (a figure whose body does not move for over a second), sliding feet, faces (the one
   speaking turned away from the camera or in profile, hidden behind someone or outside the clear
   part of the picture, anyone's back filling it, or a face in shade as the camera sees it; for a
   line said together one face is enough), held things (something in a hand seen against another
   person, so that it reads as hers), gestures out of the picture (the one the shot is on gestures
   with a hand the picture does not show), loose hands (a hand or arm in the picture with
   nothing else of its owner), jerks (a head, hand, foot or held thing that jumps in one frame,
   far more than in the frames round it) and held things covered (something held hidden behind
   someone else's hand). Fast turns, jumps and "cuts to look at" need a
   careful look at those moments in the strips. Then look at every shot strip and every cut strip,
   then `factory.py review ...` prints the brief for a fresh review agent that has not seen the
   plan. The reviewer is not given `check_scene.txt`, so that its eyes stay its own. Afterwards,
   any fault the reviewer found that no tool caught is a gap in the tools: add a measurement. Say plainly what passed and what did
   not. Every fault found goes into `series/CORRECTIONS.md` as a row, with its guard. Fix, build
   again, and review again with a new agent until the verdict is "fit to show".

   Steps 6 to 9 and 12 to 13 in one go: `factory.py all series/minchu/eNN_name` makes the wide
   film, every sound plan, the checks, the tall Short and the thumbnail (about seven minutes for a
   72-second episode at 480p). The looking and the review are still yours to do.
10. **Owner watches the draft.** Voices and music can only be judged by ear. Stop here.
11. **Final picture.** `factory.py film ... --scale 100 --samples 32`, then `mix` again.
12. **Short.** `factory.py film ... --tall`, `mix ... --tall`. The Short is a tall cut of the same
    scene. It ends on the cliffhanger and tells the viewer to watch the full video.
13. **Thumbnail and text.** `thumbnail/` and `publish.md`.
14. **Post.** The owner posts, or says yes to each upload. Write `POSTED.md`.
15. **Log.** Add the episode to `EPISODES.md`, add what the world gained to `WORLD.md`, add the
    attempt to `LEARNINGS.md`, and move the idea out of `BACKLOG.md`. Add the owner's corrections
    to `series/CORRECTIONS.md` and fill in the scoreboard there.

`factory.py status` shows how far every episode has got.

## A series of its own: series.json

The line above is the same for every series. What differs lives in `series/<name>/series.json`,
which `factory.py` reads for every step; a series without one gets the defaults below. The last
four defaults were learned on the comedy and hold for every series: what one series learns goes to
all of them (the owner, 30 Nov 2026), so a `series.json` keeps only what makes its series differ.
The keys:

| Key | Default | What it does |
|---|---|---|
| `shapes` | `["wide", "tall"]` | `["tall"]` makes only the tall 9:16 film: `voices`, `film`, `mix`, `check` and `thumb` add `--tall` themselves, `all` runs the tall line, and `thumb` makes a 1080 by 1920 cover |
| `captions` | `false` | `true` lays each spoken line over the film as Kannada lettering (drawn by Chrome, bottom edge at 59% of the height, 8% to 82% of the width, clear of Instagram's buttons) |
| `audience` | children of four to eight | Who the cold script reader imagines |
| `script_checklist` | "The script checklist" | Which checklist of `series/CORRECTIONS.md` the cold reader answers |
| `template` | `templates/code_episode/script.json` | The starter script `factory.py new` copies |
| `read_by_ear` | `true` | The cold script reader gets the lines without the picture notes, as the owner first hears them (row 74); `false` gives the notes too |
| `max_line_seconds` | none | `voices` lists every line longer than this (too long to read as a caption) |
| `seconds` | none | `[low, high]`: `voices` says whether the whole film falls inside |
| `max_pause` | 0.35 | Seconds: `voices.py` cuts the middle of any pause inside a line longer than this (the Microsoft voice pauses a second at every full stop) |
| `dots_pause` | 0.45 | Seconds: a line with "..." is spoken in parts and joined with exactly this pause. Each part is said on its own, even a single word ("ಶಾಂತಾ... ನೋಡಿ!"), so it ends and starts the way people speak; silence is never cut into a recording, because a line said in one go jerks where it is cut (rows 86, 93). The tool names every part under three words: listen that it is clear (row 75). IndicF5 talks right up to the end of the time it gives itself and often stops while still loud, so every line and part fades in over 10 ms and out over 50 ms where it is joined or placed; a doubled vowel (ಹೌದಾಆಆ) is said at speed 0.6 so it drags (row 94) |
| `first_gap` | 0.8 | Seconds: the least quiet before any voice's first line, so the ear notices a new person (row 89) |

**The comedy Reels** (`series/sukha_samsara/`, Sukha Samsara Apartments) use `["tall"]`,
captions, the comedy checklist and template, lines of at most 3.2 seconds, and 40 to 60 seconds in
all. No picture is made until the owner approves the script.

**Every script has a `catch`** (both starter scripts carry one): the whole joke, or the story and
its point, in one or two sentences, written before the lines. The cold reader is never shown it; its
first answer is the story in one sentence, and `factory.py review --script` prints the catch
afterwards (to the terminal, not into the brief) so the two can be compared. If the reader's
sentence is not the catch, the script is not clear yet. The reader answers "The checklist for every
script" in `series/CORRECTIONS.md` first, then the series' own list.

**A finished episode is locked.** A `FINAL.md` in an episode's folder holds the owner's words and
the date; `voices`, `look`, `film`, `mix`, `thumb` and `all` then refuse to run on it, so nothing
remakes it by mistake (LEARNINGS.md rule 31). Minchu episode 1 has one.

## Writing scene.py

A scene holds only its story: where people stand, who does what on which line, and what the cameras
see. Everything else is the kit's, so each episode needs less hand work than the last. The model is
`series/sukha_samsara/e01_kitty_party/scene.py`. (Minchu episode 1, which is final, keeps an older
frame written out by hand; a new Minchu episode uses `K.Episode` too.)

- **The frame**, `ep = K.Episode(__file__)`: it reads the command line (`--stills DIR [--at
  12.5,30.1]` for one picture per shot, `--frames DIR --from A --to B` for numbered frames,
  `--scale`, `--samples`, `--tall`), `timeline.json`, `script.json` with its "dress", and the
  series' shapes (a tall-only series is always tall), makes the scene at its size and loads the
  voices (`ep.voices`). `ep.line(id)` and `ep.beat(id)` give start and end; `ep.build(name, spot)`
  makes a character in this episode's dress; `ep.on_frame(t)` rounds a time to a frame. The scene
  ends with `ep.run(set_frame, shot_name)`, which renders and writes `events.json` (`cuts` and
  `shots`, from the series' main shape; the times of sounds go in through `events=`). `factory.py
  look`, `film` and `thumb` call the scene this way.
- **No keyframes.** `pose(t)` places everything from the time alone, so any frame can be made on its
  own and several Blenders share the work. `set_frame(f)` poses, sets the camera and returns the
  shot's name; `FPS` and `NF` are module globals. Figures are named by the kit (`padma_head`,
  `minchu_arm-1`), and `check_scene.py` finds everyone by those names. One clock: speeds come from
  physics written once (Minchu episode 1: the bus coasts, `bus_at(t)`), never from "arrive on this
  frame".
- **Timing**: `K.on(t, a, b, up, down)` is the weight of a gesture or a look that comes and goes,
  eased in and out; a big arm move needs 0.6 s or more. `K.smooth(t, a, b)` for one-way changes.
  A move starts after a cut or ends before it.
- **Standing and turning**: `K.cheat(from, to, w)` faces someone while staying open the fraction w
  to the cameras, as actors "cheat out", so two who talk show both faces, not two profiles.
  `K.turn_between` turns the short way. People turn on the spot only with both feet down.
- **Walking**: `K.walk_between(P, a, b, t, t0, t1)` walks from spot a to spot b with each planted
  foot staying put (turn first, then walk, then turn), and ends with the feet together, so the
  next walk starts from the same pose. Two who walk keep a metre apart.
- **Looking**: `K.gaze(P, looks, t, nod, turn, wide)` turns the head half way and the eyes the
  rest, and blinks. `looks` is a point or a chain `[p0, (p1, w1), (p2, w2), ...]` blended as
  angles, so a look never swings through the person's own head. `ep.voices.listen(t, me, heads,
  default)` gives the chain for whoever holds the floor; add the scene's own looks after it.
- **Arms**: only the kit's named gestures, `K.arms(P, t, ("present", w, 1), ...)`. An arm whose hand
  holds something starts from the way that thing is carried (the prop's own "carry", given by
  `K.hold()`), so a scene adds only what the story needs.
  `K.point_at(P, side, spot)` aims an arm, choosing its way by how high the spot is, so it never
  flips while she turns. `K.reach_for(P, side, thing, t)` reaches for something she cannot get (a
  phone held up): the hand stops below it, so it stays in sight, and jabs up toward it. `K.hold` for what a hand holds, `K.swing_arms` while walking, `K.idle`, and
  last thing in `pose(t)` `K.clear_all(everyone)`, the hand guard. `factory.py check` warns when a
  scene sets arm angles by hand; a missing gesture goes into the kit's `GESTURES`.
- **Mouths**: `ep.voices(t, name)` gives (open, wide) from the recorded sound, for `K.mouth`; the
  head nods with `ep.voices.nod(t, name)` (the loudness smoothed), never with the mouth's own value;
  `K.smile` turns the smile off for fear or worry.
- **Cameras**: `K.aim_face(cam, head, dist, lens, turn, rise, at)` puts a face `at` of the way down
  a tall frame, under Instagram's top bar and above the captions; `K.aim_group(cam, heads, lens,
  turn, ..., also=points)` fits one or more heads, and `also` the points that must be in the picture
  too (the hands of a gesture, a phone), without moving where the heads sit. `K.reach(P, spot,
  heading, gesture)` gives where her hands are in that gesture: a shot whose line has a gesture is
  framed on her face and those hands, or the gesture is lost. Every camera stays on one side of the
  line between those who talk.
- **Measure before rendering**: `Blender -b -P tools/blender/check_scene.py -- <scene.py> [--tall]`
  takes about 20 seconds for a minute of film. Run it after every change to the scene, before the
  look sheet and the film, and fix what it finds; then the look sheet; then the film.
- The kit's parts are listed at the top of `tools/blender/minchu_kit.py`.

## The kit stages a scene: auto_stage.py

A talk between characters needs no scene written by hand. `factory.py new` gives a new episode a `scene.py` of four
lines (`templates/staged_scene.py`) that hands the work to `tools/blender/auto_stage.py`, which reads `script.json`:

- `"stage"`: `"set"` (the place), `"cast"` (who stands where, left to right), `"places"` (a spot of her own for someone
  outside the row), `"enter"` (who walks in, and on which line), `"holds"` (what someone carries), `"gap"`.
- on a line: `"do"` (a gesture name from the kit, or several in turn), `"to"` (whom she says it to, or `"camera"`),
  `"eyes": "wide"`, `"shock": true`, `"mood"`, and `"shot"` where the kit's own camera choice is not wanted.

The kit decides the rest: the row, the bodies turned half to each other and half to us, heads and eyes on whoever
speaks, lips and nods from the voices, the gesture hand, and every camera (everyone at the start and the end, the
speaker alone, two together, never a stranger's hand at the edge, never the same picture twice running). A
`stage.json` beside the script lays other staging over it without touching the script. `check_scene.py` measures the
result like any scene; a fault it finds is fixed in `auto_stage.py`, for every episode (row 128 lists the first eight).
Measured 30 Nov 2026: a new 17-second script became a film in 80 seconds (voices 55 s, check 4 s, film and mix 21 s),
and episode 1's script, restaged from 12 lines of `stage.json`, measures 0. Since 1 Dec 2026 it also stages a simple Minchu rescue: `"set": "park"` (Honnooru's park, the river and the bridge behind the row),
`"enter": {"minchu": {"line": "L7", "how": "fly"}}` (he flies down from our side and lands as his line starts),
`"things"` (a `tree`, a `kite`: the kit's builders, placed where the script says), `"beams"` (light from a hand to someone
or something; `"brings"` carries the thing down into a hand), and on a line `"see": "kite"`. It writes the moments
`whoosh` and `sparkle` into `events.json` for the sound mix. Measured that day: a new comedy episode
(`e02_morning_walk`, 55 s) took about 10 minutes from idea to film, of which the computer worked about 6 (voices twice,
after the cold read changed lines, 5 minutes; film and mix 1); the owner: "this is fine it took 10 min". The first Minchu
episode staged this way (`e02_kite_in_tree`) took about 17 more, most of it teaching the staging the things above, once (both episodes were films 26 minutes after the owner asked).
What it cannot do yet: vehicles and chases, a walk or a run in the middle of a line, props other than a cup, and
things of light other than a beam (a bridge, a net). Wide shots of three people are small on a phone. A child's
raised arm can still jerk for a frame (row 130).

## Speed: what a minute of film costs the computer

Measured on this Mac (M4 Pro) on the comedy's 54-second film, 30 Nov 2026. The owner: "quality is fine the speed is
required". Before: about 14 minutes. Now: about 4.

| Step | Before | Now | How |
|---|---|---|---|
| Voices (26 pieces) | about 13 min (30 s a piece) | 176 s | `voices.py` puts IndicF5 on the Mac's graphics chip (its own code only looks for an Nvidia card: 30 s a piece becomes 12) and takes 16 refinement steps, not 32 (`"steps"` in `settings_of()`; a series may set its own): 6 s a piece |
| Picture, 480p | 160 s | 65 s | `factory.py film`: 6 Blenders and 4 smoothing samples (3 and 16 before; `--jobs`, `--samples`); the kit renders each run of frames in one go (the same pictures, pixel for pixel); the captions are all drawn at once |
| Mix | 4 s | 4 s | The series' music is made once and reused (`series.json` "music") |
| The scene, by hand | hours for episode 1 | minutes | `auto_stage.py` stages a talk from the script (see above) |

Tried and of no use: two or four voice processes at once, several lines in one pass of the model, half precision,
more than 6 Blenders, a smaller picture, PNGs not compressed. One line of speech fills the graphics chip, and so do 6
Blenders. Not yet the rule, because the owner has not heard it: each voice's sample cut to its first 5 seconds (its
first clause) halves the voices again, to about 80 s, and makes the speech about a tenth faster; 12 or 8 steps cut
more. `build/voice_speed_compare.wav` in the comedy's episode 1 holds four lines, each four ways, for the owner's ears.
A Blender that dies as it starts has its part made again by the film step (row 126). The voices and the picture cannot run at once: the picture is built to the voices' timeline. What still costs most is
the hand work of a scene (about an hour); the next step is a kit that stages a scene itself.

## The framework: kinds, characters, gestures

Everything that is true of more than one film lives in the kit, `tools/blender/minchu_kit.py`, so
a new episode never repeats work and every fix reaches every later episode. It has three layers:

1. **Kinds** (`KINDS`): how a kind of body moves. `child` and `adult` are people (two arms, two
   legs; adults fidget less and move slower), `dog` is the puppy. A kind holds its idle sway, its
   pace, its shape for the hand guard and, for people, the gestures.
2. **Characters** (`CHARACTERS` and one builder each: `minchu()`, `chukki()`, `kitti()`,
   `biscuit()`): each is one of a kind, with their look, a seed (so two children never wave as
   one), what only they can do (`"can": ("fly",)` for Minchu), and the parts that stick out of
   their head that the hand guard must know about (`guard(P, cap, brim)`, Chukki's plaits). Extras
   (the bus children, the driver) are `person(..., kind=..., seed=...)`. Grown-ups have a smaller
   head than children (`KINDS["adult"]["head"]`, 0.86), or they read as children. The comedy's
   aunties (`padma()`, `saroja()`, `vimala()`, `shanta()`) are built on `aunty()`: a saree (a skirt
   the guard treats as body, the loose end over the shoulder), blouse sleeves, a hairdo (bun, top
   knot or bob), glasses, bindi and earrings, each with her own colours.
3. **Gestures** (`GESTURES`): every person's named arm poses, written once with the angles right:
   rest, fly, drive, scared, arms_up, hands_by_face, cheer, shrug, hand_to_mouth, wave, calm_down,
   stop (a hand pushed forward: "wait!"), flap, reach_out, fist_pump, fist_up, hold_high, arms_out,
   present (showing something off), explain, hold_up (a phone or a cup held high). A scene blends
   them with `K.arms`, which marks each arm's strongest one for `check_scene.py`. In a tall frame a
   hand thrown up or out (scared, calm_down, cheer) leaves a close shot; one by the face, forward or
   a shrug stays in it.

Things in a hand: `K.hold(P, side, obj, level=False)` tells the guard about it, so a held cup or
phone never goes into anyone; `level=True` keeps a cup or plate upright whatever the arm does. The
props are `cup`, `plate_of_bondas`, `phone` and `flask`. The comedy's room is `clubhouse_set()`: a
closed room (walls, ceiling, a door) with a window (`window_x=None` leaves it out), bunting,
balloons, a clock and the tea table, lit as a stage (`stage_light()`: a key from each side of the
cameras, so every face turned to one side is lit; any room calls it); its window frame, balloons and
clock carry `against_heads`, so
`check_scene.py` reports them when seen right against a head, as it does lamp posts and trees.
Heads and bodies turn to a spot with `gaze()` (head half way, eyes the rest, blinking), `cheat()`,
`head_toward(P, spot)` and `turn_to(from, spot)`. `aim_face(cam, head, dist, lens, turn, rise, at)`
places a camera so a face sits `at` of the way down a tall frame, under Instagram's top bar and
above the captions. `K.Voices(folder, lines, groups)` moves both mouths for a line two people say
together (`_groups` in the series' `cast.json`), and `voices.pieces(id)` gives when each part of a
line spoken in parts starts and ends.

Under them, the hand guard (`keep_clear`, run for everyone by `clear_all`) stops every hand at a
body, its own or anyone's: it tests the corners of the arm and hand, pushes a hand out through
the nearest face of what it touches, and turns a hand smoothly away from anyone who comes near, so
it does not snap. It is a safety net: a gesture that would drive a hand deep into someone is a
staging fault. Stand people further apart, or pick another gesture.

**The rule: a fix goes into the lowest layer where it is true.** How an arm waves is fixed in
`GESTURES` for everyone, never in one scene. A cap that arms hit is declared in Kitti's builder. A
puppy that sits under a hand is the scene's staging. Only what belongs to one story stays in the
episode: who does what when, where they stand, and the cameras.

**After any change to the kit, run `factory.py kit`.** `tools/blender/test_kit.py` builds every
character and a grown-up, and measures, with the hand guard on as a scene uses it:
- hold: every gesture, with both arms and each arm alone, at several moments; no hand, arm or held
  thing may go into the figure's own head, body, legs, skirt, cap or plaits;
- swing: every change from one gesture to another in 0.8 s; the guard may not jerk an arm;
- pass: the puppy trotting under a resting hand, and a friend stepping into an outstretched arm;
  the hand must ease away (under 30 degrees a frame) and never go in;
- dog: the puppy barking and looking about; his head stays out of his body;
- room: how far each gesture reaches to the side and forward (metres, for size 1.0). Stand people
  at least that far apart, or the guard has to push their arms away.
It ends PASS or FAIL. A new gesture, kind or character is tested there before a scene uses it.
It takes about five seconds.

To add a gesture: write it in `GESTURES` with a comment saying what it means, lifting the arm out
to the side (`b = -sx * angle`) or forward (`a < 0`), never across the chest (`b = +sx * angle`
below shoulder height). Run `factory.py kit`. To add a character: write the builder next to the
others, add them to `CHARACTERS` with the pose that shows who they are on the cast sheet, call
`guard()` for whatever sticks out of the head, and run `factory.py kit` and `factory.py cast`. A
builder takes what can change as props, with the character's own as the default: an aunty's
clothes (`dress` "saree" or "churidar", and their colours), so an episode can dress her
differently without copying her; list her clothes in `parts["clothes"]`, and the kit test counts
them as solid. A grown-up gets a grown-up's face with `person(face={...})`, and three still fingers
and a thumb with `person(fingers=True)`. A hand with fingers grips whatever `hold()` gives it (the
fingers fold away, the thumb lies along the thing); a scene that makes it let go calls
`hand_shape(parts, sx, "open")`. To add a kind (a cat, a cow, a grown-up who walks with a stick): add it to
`KINDS`, give it its builder and its own pose function like `dog_pose`, and add it to the test.

## Ending a session

So that the next session can carry on from the files alone:

1. In `EPISODES.md`, bring the episode's State up to date and end it with "Next: ...".
2. Add every fault found to `series/CORRECTIONS.md`, and every approval to "Keep"; fill in the
   scoreboard when a review round ends.
3. Add the attempt to the log in `LEARNINGS.md`.
4. If the factory itself changed (a command, a kit part, a check, a rule), update this file and
   `CLAUDE.md` now, and run `factory.py doctor` and `factory.py status` to see that they still work.
5. Commit and push only if the owner asked (the GitHub repository is public). Never commit
   `key.txt`; `.gitignore` keeps it, the environments, the model weights, the rendered frames and
   the Mixkit files out.

## Writing rules

- One narrator. Every character has one voice, fixed in `cast.json`. The characters talk to each
  other; the narrator only joins the scenes together.
- Everyday spoken Kannada mixed with the English words children really use (bus, brake, bridge,
  light, friends). Short lines. Endings as children say them, not as a textbook writes them.
- The story is told by the characters talking. The narrator only opens, joins and closes. Aim for
  a spoken line about every three seconds, and no line longer than about three seconds.
- The one in danger speaks first: sees the danger, tries, fails, and still comforts the others.
- Each line answers the line before it. Every character gets at least one line with attitude:
  hopeful, cheeky or funny. The episode ends on the chant.
- At most two "!" in a line. The Gagan voice stops at each one, and the line drags.
- Before recording, a fresh agent reads the script cold with `templates/script_review_brief.md`.
- Every episode has the fixed moments listed in `WORLD.md`: the mirror call "ಮಿಂಚೂ! ಬೇಗ ಬಾ!", Minchu says "ಮಿಂಚು ಬಂದ!",
  Kitti's joke, and one lesson line from the narrator.
- The friends must do something that matters. Minchu's light needs their light.
- Minchu's power makes things. It never hits anyone.
- One clock. Nothing moves faster or slower than it really would, unless the story says so aloud.
- Each episode adds at most one new place, one new character or one new thing Minchu can weave.
- Whatever an episode shows stays true afterwards. The ledger records it.
- Read two lines that follow each other as one sentence, the way a listener hears them. If they
  join into something silly ("I am going home" then "Minchu!"), change one of them.
- A joke must not hide what the scene is about. In danger, a child shouts about the danger.

For the comedy Reels, the comedy checklist in `series/CORRECTIONS.md` holds the rules. The ones the
owner taught (30 Nov 2026): one joke, written first as the script's `catch`; every step of it said
aloud, because the owner first hears the voices with no picture; the characters name each other,
and two who share a voice do not trade lines without a name; words written in full (ನನ್ನ, not
ನನ್), English words only when everyday, and no part between "..." under three words.

## Picture rules

- Every camera stays on the same side of the road, so things keep their direction across cuts.
- Positions come from the script's numbers, never from the eye.
- Characters keep their look sheet. A change to a character is a new look sheet for the owner.
- Nobody slides. A person who moves uses `walk` from the kit, the puppy uses `trot` along a `path`,
  and the episode's `check_feet.py` measures that a planted foot stays where it is (copy the one in
  episode 1). Nothing turns on the spot in a few frames, and nothing stops dead.
- A hand stops at the surface it touches: hands on hips, on a head or on a chest rest on it, not
  in it, and nobody's hand rests on someone else's head unless the story says so.
- Behind a head there is sky, a wall or a building, never a lamp post or a tree trunk that seems
  to grow out of it. Move the camera a little, not the town.
- Nobody on screen stands like a statue for more than about a second. Whoever is working (Minchu
  weaving, Minchu holding the net) shows the work in the body.
- The danger must be seen, not only told: one picture with the thing in danger and the danger in
  the same frame, large enough to read on a phone.

## Getting better with every episode

The factory keeps one list of its mistakes, `series/CORRECTIONS.md`, and one number per episode,
the count of faults in the first cold review. The number should fall.

- A fault is closed only when something stops it coming back: a measuring tool, a part in the
  kit, or a line in the reviewer's checklist. A tool is better than a part, and a part is better
  than a checklist line.
- A fault that comes back moves up to a stronger guard.
- A fix that would help the next episode goes into `tools/` or the kit, not into the episode, at
  the lowest layer where it is true (see "The framework"). A new check belongs in
  `factory.py check` (for every episode), in `test_kit.py` (for the kit), or in the episode's
  `check_*.py` (for that story's movers), and its worst number is printed so a person sees it.
- Open rows in `CORRECTIONS.md` are the factory's to-do list. When an episode is finished, pick
  one or two open rows and close them with a stronger guard before starting the next.
- What the owner says about a film is a correction like any other, and gets a row.
- The list covers four crafts: script, voices and sound, picture and motion, and packaging
  (thumbnail, title, Short). Each craft has its own checklist there, and each grows.
- What the owner approves is written down too, under "Keep", so that a later episode does not
  "improve" something that was already right.
- After an episode is posted, its numbers go in the ledger: views, how long people watch, and the
  second where most of them leave. The next script is written with those numbers in hand.

## What needs the owner

- Any new download, model or tool, and it must be light on the Mac (the owner's rule).
- Listening: voices, music and sound levels.
- Watching each draft before the sharp render.
- Posting. Every upload is public and needs a yes.
