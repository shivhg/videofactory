"""The kit's own test: every gesture on every character, measured. Run it after any change to minchu_kit.py:

    tools/.venv/bin/python tools/factory.py kit          (or: Blender -b -P tools/blender/test_kit.py)

It builds every person in CHARACTERS and a grown-up (so both kinds, child and adult), and the puppy. Then (each
person only with the gestures they can do: only those whose "can" lists it fly):
  hold    every gesture in GESTURES, with both arms and with each arm alone, at a few moments, with idle() and the hand
          guard as a scene uses them: how deep any hand, arm or held thing goes into the figure's own head, body, legs
          or skirt (nothing may);
  swing   from every gesture into every other in 0.8 s (20 frames): how much the hand guard adds to the fastest turn
          of an arm in one frame. A jerk the guard makes fails; how fast a plain change of gesture is, is the scene's
          timing (the film check, check_scene.py, allows 30 degrees in a frame);
  pass    the puppy trots under a resting hand, and a friend steps a quarter metre into an arm reaching out to them:
          the hand must ease round them (no frame turns over 30 degrees) and never go into them;
  dog     barks, wags and looks about: his head must not go into his body;
  room    how far each gesture reaches out to the side and forward, in metres for a figure of size 1.0: stand people at
          least that far apart, or the hand guard has to push their arms away (and may jerk them).
It ends with PASS, or FAIL and the worst cases (Blender then exits with an error, so factory.py stops).
A new gesture, kind or character is tested here before a scene uses it.
"""
import sys, os, math, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, minchu_kit as K
from mathutils import Vector
from mathutils.bvhtree import BVHTree

DEEP, TURN, FPS = 0.005, 30.0, 24          # metres a hand may go into a body (rounding), degrees an arm may turn in a frame
started = time.time()
K.new_scene(seconds=2)
O = bpy.data.objects

# the cast, well apart: every person in the series and a grown-up; a friend and the puppy, far off until the pass test
people = {}
x = 0.0
for name, c in K.CHARACTERS.items():
    if K.KINDS[c["kind"]]["body"] == "person": people[name] = getattr(K, name)((x, 0.0, 0.0))[1]; x += 8.0
people["grown-up"] = K.person("grownup", (x, 0.0, 0.0), "khaki", "skin_b", "hair_black", 1.0, bottom="khaki", kind="adult", seed=9)[1]
friend = K.person("friend", (0.0, 50.0, 0.0), "c1", "skin_a", "hair_black", 1.05, seed=20)[1]
pup, dog = K.biscuit((0.0, -50.0, 0.0), scale=1.25)

def solids_of(P):
    """The solid parts of a person() that hands must stay out of: head (with hair, cap, plaits), body, skirt, legs, the
    clothes its builder lists (parts["clothes"]: a saree's pleats and pallu, a dupatta), and every part its builder gave
    the hand guard (guard(): earrings, glasses, ribbons...)."""
    name = P["root"].name; head = P["head"]
    out = [head] + [c for c in head.children if any(w in c.name for w in ("hair", "cap", "goggle", "plait"))]
    out += [o for o, _, _ in P.get("guard", []) if o not in out]
    out += [o for o in P.get("clothes", []) if o not in out]
    return out + [o for o in (O.get(f"{name}_torso"), O.get(f"{name}_skirt"), P["leg-1"], P["leg1"]) if o and o not in out]

def movers_of(P):
    """A person's hands and arms, and what the hands hold."""
    hands = [P["hand-1"], P["hand1"]]
    return hands + [P["arm-1"], P["arm1"]] + [c for h in hands for c in h.children]

TREES = {}
def tree(o):
    if o.name not in TREES: TREES[o.name] = BVHTree.FromObject(o, bpy.context.evaluated_depsgraph_get())
    return TREES[o.name]

RAY = Vector((0.123, 0.456, 0.881)).normalized()       # a slant no box edge lines up with
def inside(t, q):
    """Whether point q (in the solid's own frame) is inside the closed mesh t: a ray from it crosses the surface an odd
    number of times. (The nearest face alone can say "inside" wrongly near a corner of a small part, such as an earring.)"""
    n, o = 0, q.copy()
    for _ in range(32):
        hit = t.ray_cast(o, RAY)[0]
        if hit is None: break
        n += 1; o = hit + RAY * 1e-5
    return n % 2 == 1

def deepest(mover, solid, joint=0.0):
    """How deep (metres) the mover's corners go into the solid; 0 if none is inside. Corners within `joint` metres of
    the mover's own pivot are left out: an arm's top meets its body at the shoulder, as a joint does."""
    Mi = solid.matrix_world.inverted(); M = solid.matrix_world; Mm = mover.matrix_world; t = tree(solid); deep = 0.0
    if (Mm.translation - M.translation).length > 1.6: return 0.0                  # too far apart to touch
    for v in mover.data.vertices:
        w = Mm @ v.co
        if joint and (w - Mm.translation).length < joint: continue
        q = Mi @ w; loc, nor, _, _ = t.find_nearest(q)
        if loc is not None and (loc - q).dot(nor) > 0 and inside(t, q): deep = max(deep, (M @ loc - w).length)
    return deep

def pose(P, t, *layers, near=(), guard=True):
    K.arms(P, t, *layers); K.idle(P, t)
    if guard: K.clear_all([P, *near])

def turned(prev, P):
    q = {sx: P[f"arm{sx}"].rotation_euler.to_quaternion() for sx in (-1, 1)}
    return q, (max(math.degrees(prev[sx].rotation_difference(q[sx]).angle) for sx in (-1, 1)) if prev else 0.0)

bad = []
def worse(worst, value, what, limit, line):
    if value > limit: bad.append((value / limit, line))
    return (value, what) if value > worst[0] else worst

# hold: every gesture, both arms and each arm alone, at a few moments, against the figure's own body
worst_hold, n_hold = (0.0, ""), 0
gestures = list(K.GESTURES)
for name, P in people.items():
    for g in gestures:
        if g in K.ONLY_IF and K.ONLY_IF[g] not in K.CHARACTERS.get(name, {}).get("can", ()): continue
        for side in (0, -1, 1):
            for t in (0.0, 0.43, 0.91):
                pose(P, t, (g, 1.0, side)); bpy.context.view_layer.update(); n_hold += 1
                how = f"{name} {g} ({'both arms' if not side else f'arm{side} alone'}, t={t})"
                for m in movers_of(P):
                    for s in solids_of(P):
                        d = deepest(m, s, joint=0.2 * P["root"].scale[0] if m.name.endswith(("arm-1", "arm1")) else 0.0)
                        worst_hold = worse(worst_hold, d, f"{how}: {m.name} in {s.name}", DEEP, f"hold: {how}: {m.name} {d:.3f} m into {s.name}")

# swing: from every gesture into every other in 0.8 s, both arms
worst_swing, n_swing, plain = (0.0, ""), 0, 0.0
smooth = lambda u: u * u * (3 - 2 * u)
can = lambda name, g: g not in K.ONLY_IF or K.ONLY_IF[g] in K.CHARACTERS.get(name, {}).get("can", ())   # Chukki never flies
for name, P in people.items():
    for g1 in gestures:
        for g2 in gestures:
            if g1 == g2 or not (can(name, g1) and can(name, g2)): continue
            n_swing += 1; top = {}
            for guard in (False, True):
                prev = None; top[guard] = 0.0
                for f in range(21):
                    pose(P, 1.0 + f / FPS, (g1, 1.0), (g2, smooth(f / 20)), guard=guard)
                    prev, a = turned(prev, P); top[guard] = max(top[guard], a)
            plain = max(plain, top[False]); added = top[True] - top[False]
            worst_swing = worse(worst_swing, added, f"{name} {g1} -> {g2}", 8.0 if top[True] > TURN else 99.0,
                                f"swing: {name} {g1} -> {g2}: the hand guard makes an arm turn {top[True]:.0f} degrees in one frame ({top[False]:.0f} without it)")

# pass: the puppy trots under a resting hand; a friend walks up to someone reaching out to them
worst_pass, worst_touch = (0.0, ""), (0.0, "")
for name, P in people.items():
    px = P["root"].location.x; s = P["root"].scale[0]
    for what, g, mover, walk in (("the puppy trots past under the hand", "rest", pup,
                                   lambda u: ((px - 1.6 + 3.2 * u, -0.5 * s, 0.0), (0, 0, -math.pi / 2))),
                                  ("a friend steps a quarter metre into an arm reaching out", "reach_out", friend.get("root"),
                                   lambda u: ((px + 2.6 * s - (2.6 * s - (1.23 * s + 0.38 * 1.05 - 0.25)) * u, 0.0, 0.0), (0, 0, 0)))):
        prev = None; top = 0.0
        for f in range(73):                                          # 3 s
            loc, rot = walk(f / 72); mover.location = loc; mover.rotation_euler = rot
            pose(P, f / FPS, (g, 1.0, 1 if g == "reach_out" else 0), near=(dog, friend))
            prev, a = turned(prev, P); top = max(top, a)
            if f % 3 == 0:
                bpy.context.view_layer.update()
                solids = [dog["head"], O["biscuit_body"]] if mover is pup else [friend["head"], O["friend_torso"]]
                for m in movers_of(P):
                    for so in solids:
                        d = deepest(m, so)
                        worst_touch = worse(worst_touch, d, f"{name}: {what}: {m.name} in {so.name}", DEEP, f"pass: {name}, {what}: {m.name} {d:.3f} m into {so.name}")
        worst_pass = worse(worst_pass, top, f"{name}: {what}", TURN, f"pass: {name}, {what}: an arm turns {top:.0f} degrees in one frame")
    pup.location = (0.0, -50.0, 0.0); friend["root"].location = (0.0, 50.0, 0.0)

# the dog: barks, wags, looks about; his head must not go into his body
worst_dog = (0.0, "")
for bark in (0.0, 1.0):
    for look in ((0.0, 0.0), (0.4, 0.0), (-0.3, 0.0), (0.2, 0.5), (0.2, -0.5)):
        for t in (0.0, 0.3, 0.7):
            K.dog_pose(dog, t, bark=bark, wag=1.0, look=look); bpy.context.view_layer.update()
            for m in [dog["head"]] + list(dog["head"].children):
                d = deepest(m, O["biscuit_body"])
                worst_dog = worse(worst_dog, d, f"bark {bark}, look {look}: {m.name}", DEEP, f"dog: bark {bark}, look {look}, t={t}: {m.name} {d:.3f} m into his body")

# room: how far each gesture reaches, for a figure of size 1.0 (the corners of the arm and hand, at a few moments)
P = people["grown-up"]; room = []
for g in gestures:
    side = fwd = 0.0
    for t in [i / 8 for i in range(8)]:
        K.arms(P, t, (g, 1.0))
        R = P["arm1"].rotation_euler.to_matrix(); s0 = Vector((K.SHOULDER_X, 0.0, K.SHOULDER_Z))
        for q, r in K.ARM_PTS:
            p = s0 + R @ Vector(q); side = max(side, p.x + r); fwd = max(fwd, -p.y + r)
    room.append(f"{g} {side:.2f}/{fwd:.2f}")

print(f"\nkit test: {len(people)} people ({', '.join(people)}), {len(gestures)} gestures, the puppy; {time.time() - started:.0f} s")
print(f"hold:  {n_hold} poses; deepest {worst_hold[0]:.3f} m" + (f" ({worst_hold[1]})" if worst_hold[0] > 0 else ""))
print(f"swing: {n_swing} changes of gesture; the guard adds at most {worst_swing[0]:.1f} degrees in a frame ({worst_swing[1]}); plain blends up to {plain:.0f}")
print(f"pass:  fastest turn {worst_pass[0]:.1f} degrees in a frame ({worst_pass[1]}); deepest {worst_touch[0]:.3f} m" + (f" ({worst_touch[1]})" if worst_touch[0] > 0 else ""))
print(f"dog:   deepest {worst_dog[0]:.3f} m" + (f" ({worst_dog[1]})" if worst_dog[0] > 0 else ""))
print("room:  reach to the side / forward from the body's middle, metres, size 1.0 (a body is 0.30 wide each side):")
for i in range(0, len(room), 6): print("       " + "   ".join(room[i:i + 6]))
if bad:
    print(f"FAIL: {len(bad)} case(s); the worst:")
    for _, line in sorted(bad, reverse=True)[:12]: print("  " + line)
    raise SystemExit("kit test failed")
print("PASS")
