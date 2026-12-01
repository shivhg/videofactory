# Minchu: the episode ledger

Read this before writing a new episode. It says what has happened and what must stay true.

| # | Folder | Title | State | What the world gained |
|---|---|---|---|---|
| 1 | `e01_bus_and_bridge` | ಬ್ರೇಕ್ ಫೇಲ್! ಬ್ರಿಡ್ಜ್ ಇಲ್ಲ! (Brakes failed! No bridge!) | Final, 30 Nov 2026: draft 3 rendered sharp (1280 by 720, and the Short at 720 by 1280; `publish.md` names the files). The owner watched draft 3 and said "its looks acceptable so its good" and "dont make more iterations ... we can improve over course not all at 1 video so we finalise". Draft 3 rebuilt the scene on the kit's framework (kinds, characters, named gestures, the hand guard) and fixed the review of draft 2; the scene check then found 0 faults in the film and the Short. What is still open goes into the next episodes, not this one (rows 38 to 67 of `series/CORRECTIONS.md`). Next: the owner listens, picks the music version (`sound.json` or `sound_b.json`), and posts, or says yes to each upload. Not posted. | The river and the old stone bridge; the school bus and its driver; the bridge of light; the net of light |
| 2 | `e02_kite_in_tree` | ಗಾಳಿಪಟ ಮರದಲ್ಲಿ! (The kite in the tree!) | Draft 1, 1 Dec 2026, made at the owner's request to time a new concept. Script written by Claude and NOT yet approved by the owner; a cold reader retold the story and lesson correctly and its fixes are in. The first Minchu episode staged by the kit alone: `auto_stage.py` learned the park, flying in, a tree and a kite, and beams of light for it (about 15 minutes, once). `build/e02_kite_in_tree_wide_67_sound.mp4` and the Short `build/e02_kite_in_tree_tall_67_sound.mp4`, both films ready 23 minutes after the owner asked. Open faults in row 130 of `series/CORRECTIONS.md` (small one-frame arm jerks; the mirror at Minchu's face; an arm into the tree trunk; the first wide shot too close). Music: episode 1's happy piece, which the owner has not yet picked. Next: the owner watches and listens; then row 130 | Kitti flies kites in the park; a small tree stands by the river bank; Minchu can make a long hand of light that brings a thing down gently |

## What is true after each episode

**After episode 1**

- The stone bridge over the river is broken in the middle. A bridge of light fills the gap for now.
  A later episode may show it being repaired in stone.
- The town is on the left bank (west). The park is on the right bank (east). The school bus drives
  from the town toward the park.
- Chukki's mirror is magic. She calls Minchu through it and he answers out of it. It also sends him
  sunlight from far away, and he needs that light to weave.
- Minchu can weave a flat bridge and a net. The net stretches and slows a heavy thing gently.
- Kitti panics and runs first ("the bus will fall into the river!"), and claims to be the hero afterwards. Biscuit races round in front of him and
  barks until he stops, and barks again when he boasts.
- The bus driver has a moustache and a khaki shirt. He has no name yet.
- Gadibidi Gopi, the auto driver in `WORLD.md`, has not appeared yet.

## Parts in the kit after episode 1

`tools/blender/minchu_kit.py` has: Minchu, Chukki, Kitti, Biscuit, any plain person, the school bus
with its driver and four children, the river-and-bridge set, the sky and sun, cameras, and rods of
light for beams, ribbons and nets. For movement it has `walk` (a planted foot stays on its spot),
`trot` (the puppy's legs), `path` (a curve to run along, facing the way it goes) and `travel`
(set off, cruise, slow down).

Since draft 3 the kit is a framework (see "The framework" in `FACTORY.md`): kinds of body (child, adult, dog), the characters with what only they can do (only Minchu flies), 17 named gestures, the hand guard that stops every hand at every body, idle sway, the dog's pose, mouths that follow the recorded voices (`Voices`) and ripples on water (`water_ripples`). `factory.py kit` tests every gesture on every character.
