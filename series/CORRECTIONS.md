# Corrections: every fault found, and how it stays fixed

This is the factory's memory of its mistakes. Every fault that anyone finds goes in here: the
maker, a review agent, a measuring tool or the owner. A fault is not closed when the film is
fixed. It is closed when something stops it coming back: a part in the kit, a check a tool runs,
or a line in the reviewer's checklist.

## How to use it

- **Before writing an episode**, read the table and the checklist at the bottom.
- **After every look sheet, every review and every word from the owner**, add a row for each
  fault. Write what was seen, not what was guessed.
- **Choose the strongest guard that fits.** A tool that measures is best. A part in the kit that
  cannot do the wrong thing is next. A checklist line for the reviewer is the weakest, and is for
  things only eyes can judge.
- **A fault that comes back** in a later episode must move up to a stronger guard. Mark the row
  "came back in eNN".
- **Update the scoreboard** when an episode's reviews are finished.
- `tools/.venv/bin/python tools/factory.py status` prints how many rows are open.

## Scoreboard: is each episode better than the last?

The aim is fewer faults in the first cold review, and fewer review rounds, with every episode.

| Episode | Faults in review 1 | Review 2 | Review 3 | Rounds until "fit to show" | Owner's corrections |
|---|---|---|---|---|---|
| e01_bus_and_bridge, draft 1 | 8 | 5 | 9 smaller ones; verdict "fit to show" | 3 | 3, all about the script (rows 33 to 35). Picture, voices and bus sound approved. |
| e01_bus_and_bridge, draft 2 (new script) | 15 (rows 39 to 53; row 54 measured as no fault). A stricter reviewer that measured with scripts; verdict "not fit to show yet". The new scene check then found 3 more the reviewer had not (rows 55 to 57) | | | | none so far: "Awesome, this is great. So basically this is very good." |

## The table

Guard: **tool** = a program measures it; **kit** = the shared parts make the right thing the easy
thing; **rule** = written in `FACTORY.md`; **checklist** = the reviewer is asked about it.

| # | Found in | Found by | Fault | Fix | Guard | State |
|---|---|---|---|---|---|---|
| 1 | e01 look sheet | maker | The puppy was cut off at the edge of the frame | Camera moved | checklist | closed |
| 2 | e01 look sheet | maker | The hero's shadow smeared across the bus | Hero hovers to the side of the road | checklist | closed |
| 3 | e01 look sheet | maker | The net of light crossed the children's faces | Net bars lowered | checklist | closed |
| 4 | e01 look sheet | maker | A far-away bus shot showed nothing | Replaced by the scared children in the bus | rule (danger must be seen) | closed |
| 5 | e01 strips | maker | The net was still letting go across a cut | The release ends before the cut | checklist | closed |
| 6 | e01 review 1 | review agent | The friends' park did not read as the same place as the bridge | Bridge wall and lamps stand behind the friends | checklist | closed |
| 7 | e01 review 1 | review agent | The gap could not be seen when the girl spoke of it | A shot of the broken bridge inside her line | rule (danger must be seen) | closed |
| 8 | e01 review 1 | review agent | The hero was tiny in his own entrance | The camera pushes in on him | checklist | closed |
| 9 | e01 review 1 | review agent | People stood like statues | Everyone has something to do in every shot | rule (no statues) + checklist | closed |
| 10 | e01 review 1 | review agent | The boy and the puppy turned in a single frame | Turns take time; `travel` in the kit eases starts and stops | kit + checklist | closed |
| 11 | e01 review 1 | review agent | The net hung in the air with nothing holding it | Two pillars of light planted on the bridge walls | checklist | closed |
| 12 | e01 review 1 | review agent | The hero flew through the bus roof on his way down | He lands beside the bus | checklist | came back (row 20) |
| 13 | e01 review 2 | review agent | The boy's legs swung but his feet slid on the ground | `walk` in the kit keeps the planted foot on its spot | **tool** (`check_feet.py`, run by `factory.py check`) + kit | closed |
| 14 | e01 review 2 | review agent | The puppy glided with stiff legs, turned on the spot, and ran in front of the boy's legs | `trot` and `path` in the kit; the path passes on the far side | kit + checklist | closed |
| 15 | e01 review 2 | review agent | A jump cut between the last two shots | One slow pull-back | rule (no two cuts of the same framing) + checklist | closed |
| 16 | e01 review 2 | review agent | The danger picture was too small to read | The bus is shown coming at the half-made bridge | rule (danger must be seen) | closed |
| 17 | e01 review 2 | review agent | In the tall Short the people were small in the middle of the phone | Raised camera, far person above near person | rule + checklist | closed |
| 18 | e01 | maker | Arms pointed the wrong way (across the body) | Signs corrected; convention written down | rule 11 in `LEARNINGS.md` | open: should become kit helpers `point` and `reach` |
| 19 | e01 | maker | A speaker stood in profile while speaking | Friends face a little toward the camera | checklist | closed |
| 20 | e01 strips, round 3 | maker | The hero crossed in front of the bus while landing (row 12 again) | He flies up and over in an arc | checklist | open: should become a tool check that no flight path passes through the bus |
| 21 | e01 | maker | The thumbnail title covered the hero's head | Smaller title for this episode | checklist | closed |
| 22 | e01 | tool limit | Kannada lines cannot be checked by machine; `transcribe.py` knows only English | none yet | owner's ears | open |
| 23 | e01 | tool limit | The motion report cries "frozen" when the camera rides with the bus | Known false alarm, noted in the report reading | none yet | open: the report should use the scene's own bus speed from `events.json` |
| 24 | e01 review 3 | review agent | The puppy turned 90 degrees in one frame at the end of its run | It faces along a 0.8 m chord of its path and steps while it turns | **tool** (`check_feet.py` prints the fastest turn of every figure) | closed |
| 25 | e01 review 3 | review agent | The bus popped from nose-down to level in one frame when it stopped | It rocks back on its springs over half a second | checklist | open: the tool should measure the bus's tilt frame to frame |
| 26 | e01 review 3 | review agent | The hero was dark navy, seen from his unlit side | The light he weaves with now shines on him | checklist | closed |
| 27 | e01 review 3 | review agent | The hero's head was against the top edge for a whole shot | He hovers lower and the camera tilts up | checklist | closed |
| 28 | e01 review 3 | review agent | The mirror beam ended in mid-air for two frames after a cut | It is gone before the cut | checklist (row 5's line) | came back from row 5: needs a tool that lists what is still changing at each cut |
| 29 | e01 review 3 | review agent | Three people changed pose in the same frames | Each starts a third of a second after the other | rule (no unison, unless startled) + checklist | closed |
| 30 | e01 review 3 | review agent | A lamp post rose out of the girl's head | Cameras moved | checklist | closed |
| 31 | e01 review 3 | review agent | The mirror did not read as a mirror; no close view of it | A close shot of Chukki with the mirror, and she speaks into it | rule (show the thing that matters close, once) | closed |
| 32 | e01 review 3 | review agent | Water never moves; clouds never moved | Clouds drift now | none yet | open: the water |
| 33 | e01 draft 1 | **owner** | Two lines in a row joined into a silly sentence: "I am going home" then "Minchu!" | Script rewritten | script checklist + cold script review | closed |
| 34 | e01 draft 1 | **owner** | Too few lines, and no hopeful punch lines. The driver should also say "do not be afraid, children" | 11 lines became 20; the driver, Chukki and Minchu each got one; a closing chant | rule (a line every three seconds; attitude for everyone) | closed |
| 35 | e01 draft 1 | **owner** | The story was told in the wrong order and by the wrong people. The driver should see the danger first; Kitti should tell Chukki to call; Chukki should call Minchu by magic | Rewritten to that order; Chukki's mirror is now how she calls him | rule (the one in danger speaks first) + `WORLD.md` | closed |
| 36 | e01 script 2 | maker | Lines with three "!" ran a second too long in the Gagan voice | Shorter lines, fewer "!" | rule (at most two "!") | closed |
| 37 | e01 script 2 | cold script reader | Bookish words ("ಮುರಿದಿದೆ", "ಅಪಾಯದಲ್ಲಿದೆ"); "this light" before the mirror was ever named; one narrator line told two events; "ಅಯ್ಯೋ" opened three lines; the bus children had no line with attitude | Everyday forms ("ಮುರಿದುಹೋಗಿದೆ", "ಡೇಂಜರ್‌ನಲ್ಲಿದೆ"); "my mirror's light"; the narrator line split in two, each on its own event; "ಅಮ್ಮಾ!" for Kitti; "ನೀನು ಸೂಪರ್!" for the children | script checklist (new lines below) | closed |
| 38 | e01 draft 2 | maker | The driver's raised fist on "ಹೆದರಬೇಡಿ ಮಕ್ಕಳೇ" cannot be seen: his far arm is hidden behind his body and the window frame, so only the steering arm moves | none yet: raise the near arm, or turn him toward the camera, before the sharp render | checklist ("Does each speaker's body act out the line") | open |
| 39 | e01 draft 2 | review agent, measured by maker | Chukki's mirror arm swung 215 degrees across her body in 8 frames, so the mirror passed through her own head (27.42 to 27.50 s), and the swing straddled a cut | Lift it on her own side, more slowly, and finish before the cut | **tool**: `tools/blender/check_scene.py` (pass-through, fast turns, cuts to look at), run by `factory.py check` | open |
| 40 | e01 draft 2 | review agent, measured by maker | Kitti's pointing hand rested inside Chukki's head for 3.8 s (18.5 to 22.2 s), so "look there" read as a pat on her head | Point past her, to the side away from her | **tool**: `check_scene.py` (touching another figure) | open |
| 41 | e01 draft 2 | review agent | Both children stood still for 4 s in kitti_sees; only mouths and heads moved | Breathing, weight shifts, a hand to the mouth, a step | came back (row 9), so now a **tool**: `check_scene.py` (still figure on screen) | open |
| 42 | e01 draft 2 | review agent | The catch read as the bus driving through a fence. The camera stood beyond the net looking back, so on screen the bus covered the straight net before it touched it, then hid the far post. Measured: the bus front reaches the net at 50.65 s, the moment the net starts to bend, and nothing passes through in 3D | Put the catch camera before the net, so the contact and both posts are seen | checklist: a contact is filmed from a side where the space between the two things can be seen | open |
| 43 | e01 draft 2 | review agent, measured by maker | Minchu seemed to jump across the net at the cut from cross to catch (on screen from right of both posts to left of both). He did not move | The camera of row 42 | checklist: across a cut, a figure stays on the same side of the landmark beside it | open |
| 44 | e01 draft 2 | review agent | The danger was out of the picture from 17.7 to 44.8 s while the friends spoke of it: no shot of the bus heading for the gap during Kitti's lines | Cut to the bus and the gap inside Kitti's lines | rule (danger must be seen) came back (rows 7, 16): `script.json` beats should say what they show ("shows"), and a line about the bus or the bridge needs a shot of it | open |
| 45 | e01 draft 2 | review agent | Lamp posts and trees rose out of heads: a lamp globe on Chukki's head (call, call_back), a lamp post out of Kitti's cap (22.2 to 23.4 s, and in the Short), a tree crown on Kitti's cap through the whole ending, one by Minchu's ear | Move the cameras or the props | came back (row 30), so now a **tool**: `check_scene.py` (lamp post or tree against a head). It also found lamp posts behind the bus children's and the driver's heads in cross and catch, and a tree behind Biscuit's head in call | open |
| 46 | e01 draft 2 | review agent | The mirror beam's launch was shown twice: it had already left the close shot, and the wide shot then showed it still on its way. Continuous in 3D, but it reads as a restart | The beam reaches Minchu before the cut, or the cut waits until it arrives | came back (rows 5, 28), so now a **tool**: `check_scene.py` (cuts to look at) | open |
| 47 | e01 draft 2 | review agent | The driver made the same arm loop for all three lines, the brake failing was never shown, and he never turned to the children; the same close-up came three times in 14 s (row 38 too) | A shot of his foot on the dead pedal; he turns to the children for "do not be afraid"; a new framing each time | checklist ("does each speaker's body act out the line") | open |
| 48 | e01 draft 2 | review agent | The children thanked Minchu after he had flown away | He stays by the bus until the thanks | checklist | open |
| 49 | e01 draft 2 | review agent | In the Short the people are small in bus_kids, kitti_sees, kitti_runs, mirror and weave | Closer tall framings | came back (row 17) | open |
| 50 | e01 draft 2 | review agent | The tall assessment used the wide film's cut times (shots listed after the Short ends, the end card called a frozen bus) and squashed tall frames into wide tiles | `factory.py check --tall` uses the Short's own cuts and keeps the tall shape | tool: done in `factory.py` and `assess_video.py` (30 Nov) | closed |
| 51 | e01 draft 2 | review agent | The thumbnail says "Brake fail! No bridge!" over a finished bridge of light, and the bus is mostly cut off | A frame while the gap is still open and the bus is coming | checklist (packaging): the picture must not contradict the words | open |
| 52 | e01 draft 2 | review agent | The reviewer took "ಅಮ್ಮಾ!" for "Mummy!" because the meaning given was the word, not the cry | The meaning now says it is a cry | template: a meaning translates the sense, not the words | closed |
| 53 | e01 draft 2 | review agent | The ending is a 13.6 s line-up with little movement | More movement in the ending: Biscuit runs round, the camera moves | checklist | open |
| 54 | e01 draft 2 | review agent | The bus seemed to slow to half speed although "the brakes have failed". Measured: 15.1 m/s at the start and 8 m/s at the edge, which is the planned coasting (no brakes, 0.15 m/s2 for 47 s), so the physics is right | Not a physics fault. If the owner wants a runaway that keeps its speed, lower the drag and start the bus nearer | none needed | owner to decide |
| 55 | e01 draft 2 | `check_scene.py` | Hands sunk into their own bodies: Minchu's 0.20 m into his chest (cross, catch, kitti_hero), Kitti's 0.16 m into his head (call_back) and 0.19 m into his chest (kitti_hero), the driver's and the bus children's 0.11 m into their heads; Chukki's mirror 0.07 m into her side for 16 s and through her head a second time at 64.0 s | Arm angles that stop the hand at the surface; a kit helper that does it | **tool**: `check_scene.py` (pass-through) | open |
| 56 | e01 draft 2 | `check_scene.py` | Kitti stands still for 4.2 s in the mirror shot (38.25 to 42.42 s) | Weight shifts, a step, a hand that moves | **tool**: `check_scene.py` (still figure on screen) | open |
| 57 | e01 draft 2 | `check_scene.py` | Kitti starts to move one frame before the cut from kitti_runs to call (25.46 s), and Minchu's arm whips 50 degrees in one frame at 53.17 s (catch) | Start moves after a cut, or well before it; ease the arm | **tool**: `check_scene.py` (cuts to look at, fast turns) | open |

## Keep: what the owner has approved

Do not change these without being asked. Write the date and the owner's words.

| What | Where it lives | Owner said (29 Nov 2026 unless dated) |
|---|---|---|
| The voices: the narrator and every character | `series/minchu/cast.json` | "the voice the video and everything is great"; "bus sound especially voice all great" |
| The bus engine sound, louder when near | `sound.json` ("bus"), `tools/mix_episode.py` | "bus sound ... all great" |
| The look and the motion of the picture | `tools/blender/minchu_kit.py` | "I think the video is very good. No concerns there." |
| The concept: Minchu, his friends, light needs light | `series/minchu/WORLD.md` | "the concept all good" |
| The script of e01 draft 2, and its shape (danger first, Kitti says call, the mirror call, punch lines, the chant) | `series/minchu/e01_bus_and_bridge/script.json`, `WORLD.md` | 30 Nov 2026: "Awesome, this is great. So basically this is very good." |

## The script checklist

`templates/script_review_brief.md` carries this list to a cold reader before any voice is recorded.

- Read each pair of neighbouring lines as one sentence. Does any pair join into something silly?
- Does the one in danger speak first, and say what the danger is?
- Does each line answer the line before it?
- Is there a line about every three seconds? Is any line longer than three seconds?
- Does every character have a line with attitude: hopeful, cheeky or funny?
- Is there a call for Minchu through the mirror, his answer, his arrival line, Kitti's joke with
  Chukki's comeback, the lesson, and the chant?
- Would a six-year-old who only listens, without the picture, follow the story?
- Is every word one a child in Karnataka says at home or at school?
- Is every thing named the first time it matters (the mirror, the net), not later by the narrator?
- Does any line tell two events? Split it, and put each half on its own moment in the picture.
- Does the same cry ("ಅಯ್ಯೋ") open more than two lines?

## The sound checklist

- Is every line at least 8 dB above the music and sounds (`build/sound_report_*.txt`)?
- Is any second silent?
- Does any bark, horn or laugh land on top of a line?
- Only the owner can judge how a voice sounds. Ask, and write the answer under "Keep" or as a row.

## The reviewer's checklist

`templates/review_brief.md` carries this list to every cold review. Add a line whenever a row's
guard is "checklist".

- Does a foot on the ground stay on its spot? Does anything slide, glide or skate?
- Does anyone turn, start or stop within a frame or two?
- Does anyone stand still like a statue for more than a second?
- Does anything pass through anything else (a flier through a vehicle, an animal through legs)?
- Does every made thing (net, bridge, beam) stand on or hang from something?
- Is anything still changing across a cut that should have finished or should carry on?
- Do two shots in a row have almost the same framing?
- Does every place read as the same place in every shot (same landmarks behind people)?
- Can the danger be seen in the picture at the moment someone speaks of it?
- Is the hero large enough in his entrance? Is anyone cut off by the frame edge?
- Is the speaker's face visible while speaking?
- Does each speaker's body act out the line (a gesture you can see), or does only the mouth move?
- Does a lamp post, a tree or anything else rise out of someone's head?
- Is a contact (a catch, a hand on something) filmed from a side where the space between the two things can be seen?
- Across each cut, does every figure stay on the same side of the landmark beside it?
- When someone speaks of the danger, is it in the picture?
- Does a shadow or a beam fall across a face or smear over a vehicle?
- In the tall version: do the people fill the phone, or are they small with empty sky and ground?
- On the thumbnail: do the words cover a face? Does the picture contradict the words?
