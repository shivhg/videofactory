# Minchu: the episode ledger

Read this before writing a new episode. It says what has happened and what must stay true.

| # | Folder | Title | State | What the world gained |
|---|---|---|---|---|
| 1 | `e01_bus_and_bridge` | ಬ್ರೇಕ್ ಫೇಲ್! ಬ್ರಿಡ್ಜ್ ಇಲ್ಲ! (Brakes failed! No bridge!) | Draft 2 at 480p, 30 Nov 2026. Draft 1 (29 Nov): picture, voices, bus sound and concept approved, script not. Draft 2 has the script in the owner's shape; after it was reported the owner said "Awesome, this is great. So basically this is very good." Cold review of draft 2 (30 Nov): not fit to show yet, 15 faults logged as rows 38 to 53 of `series/CORRECTIONS.md`. Next: fix them, starting with the review's top three (the catch camera, rows 42 and 43; the children's scenes, rows 39, 40, 41 and 45; the bus seen while the friends speak of it, row 44), rebuild until `assessment/check_scene.txt` says 0 for pass-through, touching, heads and still, and send a new cold review; then the sharp render with `factory.py all series/minchu/e01_bus_and_bridge --scale 100 --samples 32`, then the owner listens and says yes to each upload. Not posted. | The river and the old stone bridge; the school bus and its driver; the bridge of light; the net of light |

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
