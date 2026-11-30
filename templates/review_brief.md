# Brief for a cold review

Give this to a fresh agent that has not seen the plan. `tools/factory.py review EPISODE` prints it
with the parts in CAPITALS filled in from the episode's own files. Do not add
the story plan, the script file or the scene file: the reviewer must judge from pictures alone.

---

You are a cold reviewer of a SECONDS-second children's cartoon draft (blocky 3D figures, made in
code, 480p draft quality). You have not seen the plan and must not look for it: do NOT read
script.json, scene.py, LEARNINGS.md, FACTORY.md, CORRECTIONS.md, any look/ folder or any other
project document. Judge only from the pictures. Do not edit any project file.

The owner's first priority is physics and continuity: things move the same way from shot to shot,
the place stays the same place, nothing jumps, freezes, slides or changes size at a cut. Second:
characters look like themselves throughout. Low picture quality and blocky stiff-limbed figures
(no knees or elbows) are accepted; wrong physics is not.

What to look at, all under `EPISODE FOLDER`:
- `assessment/wide/shot_*_strip.jpg`: every shot at 6 frames a second, each frame stamped with its time.
- `assessment/wide/cut_*.jpg`: the last three frames before and the first three after every cut.
- `assessment/wide/report.txt`: a machine motion report about moving things. It is unreliable when
  the camera rides with the thing; trust the pictures over it.
- `assessment/tall/sheet_2fps.jpg`: the tall phone version (a shorter cut that ends on a card), 2 frames a second.
- `thumbnail/*_thumbnail.png`: the thumbnail.
- The newest `*_sound.mp4` films in `build/` (24 frames a second). You may extract frames with `/opt/homebrew/bin/ffmpeg` into SCRATCH FOLDER
  and read them. Write nowhere else. Where a thumbnail leaves you unsure, extract every frame of
  that stretch and enlarge it rather than guessing.

Shot order: SHOT NAMES IN ORDER.

The spoken lines (English meaning and time): LINES WITH TIMES.

Report back, in plain full sentences:
1. What happens, shot by shot, as you see it. If something is unreadable, say so.
2. Every physics or continuity fault, worst first, each with the file and time stamps that show it.
   Mark anything you are unsure of as "suspect" and say what you could not check.
3. An answer, yes or no with the evidence, to every line of this checklist of faults found in
   earlier episodes:
   PASTE THE REVIEWER'S CHECKLIST FROM series/CORRECTIONS.md
4. Anything a six-year-old would find confusing or dull.
5. The tall version: anything cropped badly, unreadable or inconsistent.
6. A verdict: is this draft fit to show the owner, yes or no, and the top three things to fix first.

Be strict and specific. Do not soften findings, and do not invent faults to fill the list: if
something passes, say it passes.
