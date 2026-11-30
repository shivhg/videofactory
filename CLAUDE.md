# Minchu video factory

Short 3D cartoon films in Kannada, made in code on this Mac, starring **Minchu** (ಮಿಂಚು, "flash of
lightning"), an 11-year-old superhero who weaves things out of light, and his friends. Each
episode is a wide film for YouTube and TV and a tall Short that points to it. The project used to
be called "Loop kids animation"; older files and folders still say Loop.

## Start here, every session

1. `tools/.venv/bin/python tools/factory.py status` shows where every episode stands, with its
   line from the ledger, and the faults not yet closed.
2. `tools/.venv/bin/python tools/factory.py doctor` checks that everything the factory needs is
   installed. On a new Mac, or after a fresh clone, follow "Setting up a Mac" in `FACTORY.md`.
3. Read `FACTORY.md` (the production line, its commands and rules), then `series/CORRECTIONS.md`
   (every fault ever found and the checklists), then the series' `WORLD.md`, `EPISODES.md` and
   `BACKLOG.md`.
4. Carry on from the ledger's "Next:" in `EPISODES.md`. A new episode starts with
   `factory.py new series/minchu eNN_short_name`.

The factory must work for any session that reads these files, with nothing kept only in memory or
in a chat. When you change how it works, change `FACTORY.md` and this file in the same session.

## Current direction (decided by the owner, 29 Nov 2026)

- Films are made in code (Blender scripts), not with AI video models. See attempt 9 in
  `LEARNINGS.md`. Everything is free and local except where noted.
- Kannada only for now. Telugu, Tamil and Hindi come later, once a format has proved itself.
- Everyday spoken Kannada mixed with the English words children use. The characters tell the story
  by talking to each other; one narrator (the IndicF5 Kannada woman) only opens, joins and closes.
  One fixed voice per character, in `series/minchu/cast.json`.
- Two lines of videos: Minchu rescues for children, and short explainers for adults (not started).
- Concepts may borrow the format of successful Hindi and English channels. Stories, scripts,
  characters and pictures must be our own.
- Episode 1 shows the shape the owner wants: the one in danger speaks first; Kitti tells Chukki to
  call; Chukki calls Minchu through her magic mirror; he flies in and makes something of light with
  the friends' light; thanks, Kitti's boast and Chukki's comeback, the lesson, and the chant
  "ಮಿಂಚು ಬಂದ! ಖುಷಿ ತಂದ!". After its second script the owner said: "Awesome, this is great. So
  basically this is very good" (30 Nov 2026).

## What the owner cares about, in order

1. **Physics and continuity.** Things move the same way from shot to shot, the place stays the same
   place, nothing jumps, freezes, slides or changes size at a cut.
2. Each character looks like themselves in every shot.
3. Low cost. Lower picture quality is fine. Wrong physics is not.

The owner judges a film first by what the characters say. A clean picture does not make up for a
thin script, so the script gets a cold read before any voice is recorded.

## Hard rules

- Never call a film done from a few sampled frames. Run `factory.py check`, read the motion report
  and the measurements in `assessment/` (`check_scene.txt` measures parts passing through each
  other, hands on other people, lamp posts behind heads, still figures and changes across cuts), look at every shot strip and every cut strip, read the
  sound report, and get a second opinion from a fresh review agent that has not seen your plan
  (`factory.py review` prints its brief). Say plainly which checks passed and which did not.
- A doubt about a still picture is a stop sign. Fix the still before animating it.
- Measure positions, speeds and turns with the tools. Do not estimate them by eye.
- Draft at 480p first. Render sharper only after the draft has passed the checks and the owner has
  seen it.
- Paid services (Higgsfield) are not used by the factory. If one is ever used again, say the
  estimated cost before each batch and keep `tools/requests.jsonl` as the spending record.
- Every fault found by anyone (you, a review agent, a tool, the owner) gets a row in
  `series/CORRECTIONS.md` with a guard that stops it coming back. Write down what the owner
  approves too, under "Keep", and do not change those things unasked.
- After every attempt, add to the attempt log in `LEARNINGS.md`: what was tried, what the checks
  said, what the owner said, what changes next time.
- You cannot hear. Kannada speech, voices and music need the owner's ears, so say so.
- The owner's original material (top-level `image_*.png`, `*.mp4`, `prmpt.txt`) stays in place.

## Secrets, safety and the public repository

- `key.txt` is the Higgsfield API key. Never print it, copy it into another file or commit it. It
  is listed in `.gitignore`.
- The git repository `github.com/shivhg/videofactory` is **public**: anyone can read what is pushed.
  Commit and push only when the owner asks. Before a push, check that no secret, token or private
  email address is in the files. This folder's `.git/config` already pushes with the owner's
  `shivhg` SSH key and commits as shivhg's GitHub no-reply address; leave the owner's global git
  and SSH settings alone.
- The owner logs in to Hugging Face, Google, YouTube and other services in their own Terminal or
  browser. Never use a token or password pasted into the chat.
- Downloads, new models and new tools need the owner's go-ahead. Use only the model makers'
  official code, never community copies or ports.
- Posting is public: every upload to YouTube needs the owner's yes, and the owner posts or signs
  in themselves.

## Where things are

| Path | What |
|---|---|
| `FACTORY.md` | The production line: set-up, steps, commands, writing and picture rules, how it improves |
| `series/CORRECTIONS.md` | Every fault found, its fix and its guard; the scoreboard; "Keep"; the checklists |
| `series/CONCEPTS.md` | Borrowed formats and idea lists for every series |
| `series/minchu/` | The Minchu series: `WORLD.md`, `cast.json`, `EPISODES.md` (ledger), `BACKLOG.md`, one folder per episode |
| `series/minchu/e01_bus_and_bridge/` | Episode 1, the model for later episodes: `script.json`, `scene.py`, `check_feet.py`, `sound.json` |
| `tools/factory.py` | One command per step: status, doctor, new, review, voices, look, film, mix, check, thumb, all |
| `tools/blender/minchu_kit.py` | The kit: characters, the bus, the town and bridge set, sky, cameras, light, walking and trotting |
| `tools/blender/check_scene.py` | Measures every frame of a scene: pass-through, touches, fast turns, jumps, lamp posts and trees behind heads, still figures, changes across cuts |
| `tools/voices.py`, `tools/mix_episode.py`, `tools/make_music.py`, `tools/assess_video.py` | Voices and timeline; sound mix; music; motion report and strips |
| `tools/requirements/` | The exact Python packages of the two environments |
| `templates/` | `code_episode/script.json` (starter script), `review_brief.md`, `script_review_brief.md` |
| `assets/` | Voice samples, recorded sounds (with `SOURCES.md`), reference pictures |
| `LEARNINGS.md` | Rules (section 2), checking method (section 3) and the attempt log (section 5) |
| `PLAYBOOK.md`, `episodes/`, `tools/hf.py`, `tools/film.py` | The older AI-video line, kept as history |
| `RESEARCH_TIPS.md` | Tips from tutorials, model makers' guides and practitioners (28 Nov 2026) |

Run Python tools with the project environment: `tools/.venv/bin/python tools/factory.py ...`.
