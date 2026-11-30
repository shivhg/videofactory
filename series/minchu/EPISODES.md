# Minchu: the episode ledger

Read this before writing a new episode. It says what has happened and what must stay true.

| # | Folder | Title | State | What the world gained |
|---|---|---|---|---|
| 1 | `e01_bus_and_bridge` | ಬ್ರೇಕ್ ಫೇಲ್! ಬ್ರಿಡ್ಜ್ ಇಲ್ಲ! (Brakes failed! No bridge!) | Final, 30 Nov 2026: draft 3 rendered sharp (1280 by 720, and the Short at 720 by 1280; `publish.md` names the files). The owner watched draft 3 and said "its looks acceptable so its good" and "dont make more iterations ... we can improve over course not all at 1 video so we finalise". Draft 3 rebuilt the scene on the kit's framework (kinds, characters, named gestures, the hand guard) and fixed the review of draft 2; the scene check then found 0 faults in the film and the Short. What is still open goes into the next episodes, not this one (rows 38 to 67 of `series/CORRECTIONS.md`). Next: the owner listens, picks the music version (`sound.json` or `sound_b.json`), and posts, or says yes to each upload. Not posted. | The river and the old stone bridge; the school bus and its driver; the bridge of light; the net of light |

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
