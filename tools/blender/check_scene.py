"""Measure, frame by frame, the faults that cold reviews kept finding only by eye. It works on any episode scene built
from the kit. `factory.py check` runs it on the wide film and writes assessment/check_scene.txt.

  Blender -b -P tools/blender/check_scene.py -- series/minchu/eNN_name/scene.py [--every N]

Only what the camera sees counts. Each section's first line starts with WORST, so `factory.py check` prints it.
  pass-through  a part of one figure inside another figure; a hand, or what it holds, inside its own head or body;
                a figure or a net strand inside the bus. Measured against the real surfaces, with how deep it goes
                (series/CORRECTIONS.md rows 12, 20, 39)
  touching      a part of one figure touching another figure: a hand resting on someone's head reads as a pat (row 40)
  fast turns    an arm, a leg, a head or a whole figure turning more than 30 degrees in one frame (row 39)
  jumps         a figure moving much farther in one frame than in the frames either side
  heads         on screen, a lamp post or a tree crossing the outline of a head, or just touching it (rows 30, 45)
  still         a figure on screen whose body does not move for more than a second; its head and face do not count
                (rows 9, 41)
  at the cuts   a one-off change (a beam growing, an arm lifting) still going on across a cut and seen on both sides
                of it (rows 5, 28, 46). The cut strips of those cuts need a careful look.

What the scene must provide: set_frame(f), which poses everything and sets the camera for frame f and returns the
shot's name; FPS and NF; figures made with the kit (minchu, chukki, kitti, biscuit, driver, kid0 ...). See FACTORY.md,
"Writing scene.py".
"""
import math, os, re, runpy, sys
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view

args = sys.argv[sys.argv.index("--") + 1:]; sys.argv = sys.argv[:sys.argv.index("--") + 1]
scene_path = os.path.abspath(args[0])
EVERY = int(args[args.index("--every") + 1]) if "--every" in args else 1
g = runpy.run_path(scene_path)
set_frame, FPS, NF, sc = g["set_frame"], g["FPS"], g["NF"], bpy.context.scene
O = bpy.data.objects
TURN_LIMIT, STILL_LIMIT = 30.0, 1.0        # degrees in one frame; seconds
DEEP, TOUCH = 0.02, 0.015                  # metres: deeper than DEEP is a pass-through, nearer than TOUCH is a touch

# ---- who and what -------------------------------------------------------------------------------------------------
FIGURES = sorted({o.name[:-5] for o in O if o.name.endswith("_head") and o.name[:-5] in O})
def part(p, k): return O.get(f"{p}_{k}")
def meshes(p, keys): return [o for o in (part(p, k) for k in keys) if o and o.type == "MESH"]
HANDS, LIMBS = ("hand-1", "hand1"), ("arm-1", "arm1", "leg-1", "leg1", "head")
in_bus = {p for p in FIGURES if O[p].parent and O[p].parent.name.startswith("bus")}
held = {p: [c for h in meshes(p, HANDS) for c in h.children_recursive if c.type == "MESH"] for p in FIGURES}
movers = {p: meshes(p, ("head", "torso", "body", "arm-1", "arm1", "leg-1", "leg1") + HANDS) + held[p] for p in FIGURES}
solids = {p: meshes(p, ("head", "torso", "body", "leg-1", "leg1")) for p in FIGURES}
own = {p: meshes(p, HANDS) + held[p] for p in FIGURES}        # these must not go into their own head or body
BUS_SOLID = [O[n] for n in ("b_lower", "b_hood", "b_roof") if n in O]
RODS = [o for o in O if o.name.startswith(("net_strand", "net_up")) and o.type == "MESH"]
PROPS = [o for o in O if re.match(r"(post|bulb|trunk|leaf|lamp|tree|pole)", o.name) and o.type == "MESH"]
ROUND = ("bulb", "leaf")                                       # balls: on screen an ellipse, not a box
KIND = lambda n: "lamp post" if n.startswith(("post", "bulb", "lamp", "pole")) else "tree"
def body_of(p):                                                # everything of a figure except its head and face
    h = part(p, "head"); face = {h} | set(h.children_recursive)
    return [o for o in [O[p]] + list(O[p].children_recursive) if o not in face and o.type in ("MESH", "EMPTY")]
BODY = {p: body_of(p) for p in FIGURES}

# ---- geometry -----------------------------------------------------------------------------------------------------
def local_box(o): return Vector(o.bound_box[0]), Vector(o.bound_box[6])
def shown(o): return o.matrix_world.to_scale().length > 0.02 and not o.hide_render and not o.hide_get()
def corners(o):
    lo, hi = local_box(o); return [o.matrix_world @ Vector((x, y, z)) for x in (lo.x, hi.x) for y in (lo.y, hi.y) for z in (lo.z, hi.z)]
def ball(o):
    lo, hi = local_box(o); c = o.matrix_world @ ((lo + hi) / 2); return c, max((p - c).length for p in corners(o))
def turn(q1, q2):
    a = math.degrees(q1.rotation_difference(q2).angle); return min(a, 360.0 - a)

DG = bpy.context.evaluated_depsgraph_get()
_tree, _samples = {}, {}
def tree(o):                                                   # the object's real surface, in its own coordinates
    if o.name not in _tree: _tree[o.name] = BVHTree.FromObject(o, DG)
    return _tree[o.name]
def samples(o):
    """Points spread through an object, in its own coordinates: a grid through its box, a line along its longest side
    (a thin rod has no points in its middle otherwise) and its mesh's corners."""
    if o.name not in _samples:
        lo, hi = local_box(o); c = (lo + hi) / 2; h = (hi - lo) / 2 * 0.9
        pts = [c + Vector((a * h.x, b * h.y, d * h.z)) for a in (-1, 0, 1) for b in (-1, 0, 1) for d in (-1, 0, 1)]
        ax = max(range(3), key=lambda i: h[i])
        for k in range(17):
            v = c.copy(); v[ax] = c[ax] + h[ax] * (2 * k / 16 - 1); pts.append(v)
        vs = [v.co.copy() for v in o.data.vertices]; pts += vs[::max(1, len(vs) // 64)]
        _samples[o.name] = pts
    return _samples[o.name]
def depth(mover, solid):
    """How deep the mover's deepest point is inside the solid's surface (metres), where that point is, and how near the
    mover comes to the solid's surface from outside."""
    t, Mi, Ms, Mm = tree(solid), solid.matrix_world.inverted(), solid.matrix_world, mover.matrix_world
    deep, at, near = 0.0, None, 1e9
    for p in samples(mover):
        w = Mm @ p; q = Mi @ w
        loc, nor, _, _ = t.find_nearest(q)
        if loc is None: continue
        d = (Ms @ loc - w).length
        if (loc - q).dot(nor) > 0:                             # the nearest surface faces away from the point: it is inside
            if d > deep: deep, at = d, w
        else: near = min(near, d)
    return deep, at, near

def view(p): return world_to_camera_view(sc, sc.camera, p)
def on_screen(p):
    v = view(p); return v.z > 0 and 0 <= v.x <= 1 and 0 <= v.y <= 1
def seen(o):                                                   # any part of it in the picture (a long beam's end may not be)
    if o.type != "MESH": return on_screen(o.matrix_world.translation)
    lo, hi = local_box(o); return any(on_screen(p) for p in corners(o) + [o.matrix_world @ ((lo + hi) / 2)])
T = lambda f: (f - 1) / FPS

bpy.context.view_layer.update()                                # the set does not move: measure it once, after placing it
PROP_PTS = {o.name: corners(o) for o in PROPS}
for p in FIGURES:                                              # the inside test needs outward-facing surfaces
    h = part(p, "head"); c = sum(local_box(h), Vector()) / 2; loc, nor, _, _ = tree(h).find_nearest(c)
    assert loc is not None and (loc - c).dot(nor) > 0, f"{h.name}: its surface faces inwards, so the pass-through test cannot work"

# ---- step through the film ----------------------------------------------------------------------------------------
through, touches, turns, moves, heads, shot_at = {}, {}, {}, {}, {}, {}
still_from, still_best, last_pose, prev_rot, prev_pos = {}, {}, {}, {}, {}
WATCH = ("net_", "mirror_beam", "weave_beam", "beam", "light", "jag", "glow", "spark", "sun")
watched = [o for o in O if o.name.startswith(WATCH)] + [o for p in FIGURES for o in [O[p]] + meshes(p, LIMBS)] + \
          ([O["bus"]] if "bus" in O else [])
state = {o.name: {} for o in watched}                          # frame -> (shown, matrix, on screen)
prev_shot = None

for f in range(1, NF + 1, EVERY):
    shot = shot_at[f] = set_frame(f); bpy.context.view_layer.update()
    cut = prev_shot is not None and shot != prev_shot; prev_shot = shot
    for o in watched:
        state[o.name][f] = (shown(o), o.matrix_world.copy(), seen(o))

    # pass-through and touching
    spheres = {}
    def sph(o):
        if o.name not in spheres: spheres[o.name] = ball(o)
        return spheres[o.name]
    def test(m, s, label, touch=None):
        if not (shown(m) and shown(s)): return
        (c1, r1), (c2, r2) = sph(m), sph(s)
        if (c1 - c2).length > r1 + r2 + TOUCH: return
        deep, at, near = depth(m, s)
        if deep >= DEEP: through.setdefault(label, []).append((f, deep, on_screen(at)))
        elif touch and (deep > 0 or near <= TOUCH): touches.setdefault(touch, []).append((f, on_screen(m.matrix_world.translation)))
    where = {p: part(p, "head").matrix_world.translation for p in FIGURES}
    for p in FIGURES:
        for q in FIGURES:
            if p == q or (p in in_bus and q in in_bus) or (where[p] - where[q]).length > 3.5: continue
            for m in movers[p]:
                for s in solids[q]: test(m, s, f"{m.name} inside {s.name}", " touching ".join(sorted((m.name, s.name))))
        for m in own[p]:
            for s in meshes(p, ("head", "torso", "body")): test(m, s, f"{m.name} inside its own {s.name.split('_')[-1]}")
        if p not in in_bus:
            for m in movers[p]:
                for s in BUS_SOLID: test(m, s, f"{m.name} inside the bus ({s.name})")
    for r in RODS:
        for s in BUS_SOLID: test(r, s, f"{r.name} inside the bus ({s.name})")

    # fast turns and jumps
    for p in FIGURES:
        for o in [O[p]] + meshes(p, LIMBS):
            if not shown(o): prev_rot.pop(o.name, None); continue
            q = o.matrix_world.decompose()[1]
            if o.name in prev_rot and on_screen(o.matrix_world.translation):
                a = turn(prev_rot[o.name], q) / EVERY
                if a > TURN_LIMIT: turns.setdefault(o.name, []).append((a, f, cut))
            prev_rot[o.name] = q
        if p not in in_bus:
            pos = O[p].matrix_world.translation.copy()
            if p in prev_pos: moves.setdefault(p, []).append((f, (pos - prev_pos[p]).length, on_screen(where[p])))
            prev_pos[p] = pos

    # heads against lamp posts and trees, on screen (the head's box is widened a little so that a near-touch counts)
    props = None
    for p in FIGURES:
        h = part(p, "head")
        if not shown(h): continue
        vs = [view(x) for o in [h] + [c for c in h.children_recursive if c.type == "MESH" and shown(c)] for x in corners(o)]
        if any(v.z <= 0 for v in vs): continue
        m = 0.006
        x0, x1, y0, y1 = min(v.x for v in vs) - m, max(v.x for v in vs) + m, min(v.y for v in vs) - m, max(v.y for v in vs) + m
        if x1 < 0 or x0 > 1 or y1 < 0 or y0 > 1: continue
        dist = view(h.matrix_world.translation).z
        if props is None:
            props = {}
            for o in PROPS:
                ps = [view(x) for x in PROP_PTS[o.name]]
                if all(v.z > 0 for v in ps):
                    props[o.name] = (min(v.x for v in ps), max(v.x for v in ps), min(v.y for v in ps), max(v.y for v in ps), min(v.z for v in ps))
        for n, (a0, a1, b0, b1, z) in props.items():
            if z <= dist + 0.3 or a1 < x0 or a0 > x1 or b1 < y0 or b0 > y1: continue       # in front, or apart on screen
            if a0 >= x0 + m and a1 <= x1 - m and b0 >= y0 + m and b1 <= y1 - m: continue     # wholly hidden behind the head
            if n.startswith(ROUND):
                cx, cy, rx, ry = (a0 + a1) / 2, (b0 + b1) / 2, (a1 - a0) / 2, (b1 - b0) / 2
                inside = lambda x, y: ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1
                if not inside(min(max(cx, x0), x1), min(max(cy, y0), y1)): continue
                if all(inside(x, y) for x in (x0, x1) for y in (y0, y1)): continue           # the head is wholly against it
            elif a0 <= x0 and a1 >= x1 and b0 <= y0 and b1 >= y1: continue                   # the head is wholly against it
            heads.setdefault((h.name, KIND(n)), set()).add(f)

    # still figures on screen
    for p in FIGURES:
        if p in in_bus: continue
        h = part(p, "head"); on = shown(h) and on_screen(h.matrix_world.translation)
        now = [o.matrix_world.decompose()[:2] for o in BODY[p]]
        before = last_pose.get(p); last_pose[p] = now
        moving = before is None or any((a[0] - b[0]).length > 0.002 * EVERY or turn(a[1], b[1]) > 0.25 * EVERY
                                       for a, b in zip(now, before))
        if on and not moving and not cut:
            still_from.setdefault(p, f); n = (f - still_from[p] + EVERY) / FPS
            if n > still_best.get(p, (0,))[0]: still_best[p] = (n, still_from[p], f)
        else: still_from.pop(p, None)

# ---- report -------------------------------------------------------------------------------------------------------
def spans(frames):
    out = []
    for f in sorted(frames):
        if out and f - out[-1][1] <= 2 * EVERY: out[-1][1] = f
        else: out.append([f, f])
    return out
def shots(a, b): return ", ".join(dict.fromkeys(shot_at[f] for f in range(a, b + 1) if f in shot_at))
def who(label): return label.split("_")[0]
def bus_note(label): return " (in the bus, seen through its windows)" if who(label) in in_bus else ""
count = {}
print(f"check_scene: {os.path.basename(os.path.dirname(scene_path))}, {NF} frames, every {EVERY} frame(s); figures: "
      f"{', '.join(FIGURES)}" + (f"; riding in the bus: {', '.join(sorted(in_bus))}" if in_bus else ""))
print("Only what is on screen counts. Times are seconds into the wide film.")

seen = {k: [r for r in v if r[2]] for k, v in through.items()}; seen = {k: v for k, v in seen.items() if v}
count["pass-through"] = len(seen)
if seen:
    k, v = max(seen.items(), key=lambda kv: max(r[1] for r in kv[1])); w = max(v, key=lambda r: r[1])
    print(f"\nWORST pass-through: {w[1]:.2f} m deep ({k}, {T(w[0]):.2f} s, {shot_at[w[0]]}); {len(seen)} pair(s) on screen")
else: print("\nWORST pass-through: none on screen")
for k, v in sorted(seen.items(), key=lambda kv: -max(r[1] for r in kv[1]) * len(kv[1])):
    fs = [r[0] for r in v]; sp = spans(fs); a, b = max(sp, key=lambda s: s[1] - s[0])
    print(f"  {k}: up to {max(r[1] for r in v):.2f} m deep; on screen for {len(fs) * EVERY / FPS:.1f} s in {len(sp)} stretch(es)"
          f" between {T(fs[0]):.2f} and {T(fs[-1]):.2f} s; longest {T(a):.2f} to {T(b):.2f} s in {shots(a, b)}{bus_note(k)}")
off = sorted(set(through) - set(seen))
if off: print(f"  (and {len(off)} pair(s) only off screen, such as {', '.join(off[:3])})")

seen = {k: [f for f, on in v if on] for k, v in touches.items()}; seen = {k: v for k, v in seen.items() if v}
count["touching"] = len(seen)
if seen:
    k, v = max(seen.items(), key=lambda kv: len(kv[1]))
    print(f"\nWORST touching another figure: {len(v) * EVERY / FPS:.1f} s ({k}); {len(seen)} pair(s) on screen")
else: print("\nWORST touching another figure: none on screen")
for k, v in sorted(seen.items(), key=lambda kv: -len(kv[1])):
    sp = spans(v); a, b = max(sp, key=lambda s: s[1] - s[0])
    print(f"  {k}: {len(v) * EVERY / FPS:.1f} s between {T(v[0]):.2f} and {T(v[-1]):.2f} s; longest {T(a):.2f} to {T(b):.2f} s in {shots(a, b)}")

count["fast turns"] = len(turns)
if turns:
    k, v = max(turns.items(), key=lambda kv: max(r[0] for r in kv[1])); w = max(v)
    print(f"\nWORST turn in one frame: {w[0]:.0f} degrees ({k} at {T(w[1]):.2f} s, {shot_at[w[1]]}); {len(turns)} part(s) over {TURN_LIMIT:.0f}")
else: print(f"\nWORST turn in one frame: under {TURN_LIMIT:.0f} degrees")
for k, v in sorted(turns.items(), key=lambda kv: -max(r[0] for r in kv[1])):
    top = sorted(v, reverse=True)[:3]
    print(f"  {k}: {len(v)} frame(s) over {TURN_LIMIT:.0f} degrees, up to {top[0][0]:.0f}; at "
          + ", ".join(f"{T(f):.2f} s in {shot_at[f]}" + (" (at a cut)" if c else "") for _, f, c in top) + bus_note(k))

jumps = []
for p, mv in moves.items():
    for i in range(1, len(mv) - 1):
        f, d, on = mv[i]
        if d > 0.3 and d > 3 * max(mv[i - 1][1], mv[i + 1][1], 0.05): jumps.append((d, p, f, on))
count["jumps"] = sum(1 for j in jumps if j[3])
jumps.sort(reverse=True)
print(f"\nWORST jump in one frame: {jumps[0][0]:.2f} m ({jumps[0][1]} at {T(jumps[0][2]):.2f} s)" if jumps else "\nWORST jump in one frame: none")
for d, p, f, on in jumps[:8]: print(f"  {p}: {d:.2f} m at {T(f):.2f} s in {shot_at[f]}" + ("" if on else " (off screen)"))

long_heads = {k: [s for s in spans(v) if s[1] - s[0] + 1 >= 3 * EVERY] for k, v in heads.items()}
long_heads = {k: v for k, v in long_heads.items() if v}
count["heads"] = len(long_heads)
if long_heads:
    k, v = max(long_heads.items(), key=lambda kv: sum(b - a + 1 for a, b in kv[1]))
    print(f"\nWORST lamp post or tree against a head: {sum(b - a + 1 for a, b in v) / FPS:.1f} s (a {k[1]} behind {k[0]}); {len(long_heads)} head(s)")
else: print("\nWORST lamp post or tree against a head: none")
for (h, kind), v in sorted(long_heads.items()):
    for a, b in v: print(f"  a {kind} behind {h}: {T(a):.2f} to {T(b):.2f} s in {shots(a, b)}")

long = sorted(((n, p, a, b) for p, (n, a, b) in still_best.items() if n > STILL_LIMIT), reverse=True)
count["still"] = len(long)
print(f"\nWORST still figure on screen: {long[0][0]:.1f} s ({long[0][1]})" if long else f"\nWORST still figure on screen: under {STILL_LIMIT:.0f} s")
for n, p, a, b in long: print(f"  {p}: {n:.1f} s with its body still, {T(a):.2f} to {T(b):.2f} s in {shots(a, b)}")

EPS, found = 0.02, []
cut_frames = [f for f in sorted(shot_at) if f - EVERY in shot_at and shot_at[f] != shot_at[f - EVERY]]
for c in cut_frames:
    here = []
    for o in watched:
        st = state[o.name]
        def change(f):                                         # hidden on both frames is no change; appearing is a big one
            if f not in st or f - EVERY not in st: return None
            (s0, a, _), (s1, b, _) = st[f - EVERY], st[f]
            if not (s0 or s1): return 0.0
            if s0 != s1: return 10 * EPS
            return sum(abs(a[i][j] - b[i][j]) for i in range(4) for j in range(4)) / EVERY
        now = change(c)
        if now is None or now < EPS or not (st[c][2] and st[c - EVERY][2]): continue       # still, or not seen on both sides
        before = [change(f) for f in range(c - 12, c, EVERY)]; after = [change(f) for f in range(c + EVERY, c + 13, EVERY)]
        calm_b = [i for i, x in enumerate(before) if x is not None and x < EPS / 5]
        calm_a = [i for i, x in enumerate(after) if x is not None and x < EPS / 5]
        if not calm_b and not calm_a: continue                 # it moves all the time (a wave, a bob): not a one-off change
        here.append((o.name, (len(before) - calm_b[-1]) * EVERY / FPS if calm_b else None, (calm_a[0] + 1) * EVERY / FPS if calm_a else None))
    if here:
        b = [x[1] for x in here if x[1] is not None]; a = [x[2] for x in here if x[2] is not None]
        found.append(f"  {T(c):.2f} s, {shot_at[c - EVERY]} to {shot_at[c]}: {', '.join(x[0] for x in here)}"
                     f" ({f'began {min(b):.2f} s before the cut' if b else 'began earlier'}; "
                     f"{f'settles {max(a):.2f} s after it' if len(a) == len(here) else 'goes on longer'})")
count["cuts to look at"] = len(found)
print(f"\nWORST cuts with a one-off change going on across them, seen on both sides: {len(found)}. A move that starts a frame"
      " or two before a cut, or a beam that is still growing, can look like a jump or a restart: look at these cut strips")
print("\n".join(found))
print("\nON SCREEN: " + ", ".join(f"{k} {v}" for k, v in count.items()))
