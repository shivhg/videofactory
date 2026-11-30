# The video factory

This project is a production line. Each run of the line makes one episode: a wide film for TV and
the YouTube main feed, a tall Short that points to it, a thumbnail, and the title and description
text. Everything is made in code on this Mac and costs nothing.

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
| `tools/requirements/` | The exact Python packages of `tools/.venv` and `tools/.venv-indicf5` |
| `series/<name>/WORLD.md` | The canon: the one idea, the characters, the town, what repeats |
| `series/<name>/cast.json` | One fixed voice per character. Never change a voice once an episode is posted |
| `series/<name>/EPISODES.md` | The ledger: every episode, its state, and what it added to the world |
| `series/<name>/BACKLOG.md` | The queue of episode ideas, in the order to make them |
| `series/<name>/eNN_title/` | One episode (see below) |
| `tools/blender/minchu_kit.py` | The reusable parts: characters, the bus, the town set, sky, cameras |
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
   The voices decide how long each beat is. Change the script, run it again.
4. **Scene.** Write `scene.py` from the kit, starting from episode 1's (see "Writing scene.py").
   New people, vehicles or places go into the kit, not into the episode, so the next episode can
   use them. Copy `check_feet.py` too and point it at the new scene's walkers and runners.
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
   hand on another), heads (a lamp post or tree crossing a head's outline) and still (a figure
   whose body does not move for over a second). Fast turns, jumps and "cuts to look at" need a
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

## Writing scene.py

`series/minchu/e01_bus_and_bridge/scene.py` is the model. Copy it and change the story parts; keep
the frame of it, because the factory relies on it:

- Blender runs it: `Blender -b -P scene.py -- --stills DIR` (one picture per shot, or at `--at
  12.5,30.1`) or `--frames DIR --from A --to B` (numbered frames), with `--scale`, `--samples` and
  `--tall`. `factory.py look`, `film` and `thumb` call it this way.
- It reads `timeline.json` for the start and end of every beat and line, so the picture follows
  the voices. Nothing is keyframed: `pose(t)` places every object from the time alone, so any frame
  can be made on its own and several Blenders can share the work.
- `shot_name(t)` names the shot at each moment (a beat can hold several shots) and `shot(name, t,
  ...)` gives the camera; `TALL_SHOT` gives the tall Short its own framing of the same moments.
- It writes `events.json` (only for the wide shape): `cuts` and `shots`, the times of every sound
  that `sound.json` names (barks, horn, whoosh, and so on), and, when a vehicle is heard,
  `bus_distance` and `bus_speed` for every frame and `stop`.
- One clock: speeds come from physics written once at the top (episode 1: the bus coasts with no
  brakes, `bus_at(t)`), never from "make it arrive on this frame". The scene prints its plan
  ("PLAN bus starts ... stopped ...") so the numbers can be checked.
- People walk with `K.walk`, the puppy trots with `K.trot` along `K.path`, mouths move with
  `K.speaking` over the lines in `timeline.json`. `check_feet.py` imports the scene and measures them.
- `set_frame(f)` poses frame f, sets the camera and returns the shot's name; `FPS` and `NF` (the
  number of frames) are module globals. Figures come from the kit, so their parts are named
  `minchu_head`, `kitti_arm-1`, `chukki_hand1` and so on. `check_scene.py` runs the scene this
  way and finds everyone by those names: keep them.
- The kit's parts are listed at the top of `tools/blender/minchu_kit.py` and in `EPISODES.md`.
  Arm angles: a Y rotation of `sx * angle` lifts an arm inward and up across the front; the opposite
  sign stretches it outward; a negative X rotation swings it forward.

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
- A fix that would help the next episode goes into `tools/` or the kit, not into the episode.
  A new check belongs in `factory.py check` (for every episode) or in the episode's `check_*.py`
  (for that story's movers), and its worst number is printed so a person sees it.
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

- Listening: voices, music and sound levels.
- Watching each draft before the sharp render.
- Posting. Every upload is public and needs a yes.
