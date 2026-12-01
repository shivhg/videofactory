"""Measure, frame by frame, the faults that cold reviews kept finding only by eye. It works on any episode scene built
from the kit. `factory.py check` runs it on the wide film and writes assessment/check_scene.txt.

  Blender -b -P tools/blender/check_scene.py -- series/minchu/eNN_name/scene.py [--every N] [--tall --until SECONDS]

Only what the camera sees counts. Each section's first line starts with WORST, so `factory.py check` prints it.
  pass-through  a part of one figure inside another figure; a hand, or what it holds, inside its own head or body;
                a figure or a net strand inside the bus. Measured against the real surfaces, with how deep it goes
                (series/CORRECTIONS.md rows 12, 20, 39)
  touching      a part of one figure touching another figure: a hand resting on someone's head reads as a pat (row 40)
  fast turns    an arm, a leg, a head or a whole figure turning more than 30 degrees in one frame (row 39)
  jumps         a figure moving much farther in one frame than in the frames either side
  heads         a lamp post or a tree seen right against the outline of a head, so that it seems to grow out of it
                (rows 30, 45). Rays from the camera just outside the head's outline find what is really seen there, so a
                post hidden behind the bus wall or behind someone in front does not count. The props are named.
  still         a figure on screen whose body does not move for more than a second; its head and face do not count
                (rows 9, 41)
  feet          a planted foot that moves while its owner walks (the kit's walk() marks each leg planted or not, so
                every walk in every episode is measured, with no check of its own): nobody slides
  faces         the one speaking (timeline.json, with the series' cast.json "_groups"), when her head is on screen:
                her face turned more than 100 degrees from the camera, or in profile (more than 75: a blocky face shows
                one eye and no mouth; row 115), hidden behind someone or something (a ray from
                the camera to the middle of her head), or outside the clear part of the picture (tall: under Instagram's
                top bar, above the captions); and anyone's back filling the picture (turned away, head over 12% of the
                picture's height). A reaction shot, with the one speaking off screen, is no fault; nor is one of a line
                said together (cast.json "_groups"), while another of them shows her face. Also a face in
                shade: the one speaking, or anyone whose face fills over 12% of the picture's height, turned less than
                75 degrees from the camera, whose face as the camera sees it (the front and both cheeks of the head,
                each as much as it faces the camera) gets under 45% of the light on the best-lit way to face (row 109:
                a key light from one side leaves whoever faces away from it grey in her close-ups)
  held things   something in someone's hand (the kit's hold() marks it), with the hand, seen against another person:
                rays just outside their outline, as for heads, and 40% of them on that person, so that it reads as
                theirs (row 110: Shanta's phone in front of Vimala's chest); 0.5 s or more
  gestures      the one the shot is on (speaking, or the biggest head, over 12% of the picture's height) makes a gesture
                (the kit's arms() marks each arm's strongest one; weight 0.6 or more) with that hand outside the picture,
                so the beat is lost (row 114: Shanta's sip, at the edge of her own close shot); 0.5 s or more
  loose hands   someone's arm or hand (with what it holds) seen in the picture while nothing else of her is in it: a fist
                floating in from the edge, often very near the camera (row 113: Padma's hand, still up from her shock,
                beside Shanta's head in the next shot); as much of the picture as a square 2% of it across, or more (rays
                1% apart; a fingertip at the edge is not seen), for 0.1 s or more
  jerks         a part (a head, a body, a hand, a foot, what a hand holds) that moves over 1.5% of the picture's
                height in one frame, more than 3 times as far as it moves two frames before and two after: a snap, not a
                move (row 116: Saroja's leg and arm when one walk gave way to the next; a head that nodded with each loud
                syllable). Measured on the corners of each part as the camera sees them, so a small turn shows in a
                close-up and not in a wide shot. Only with --every 1
  held covered  something in someone's hand hidden, as the camera sees it, half or more behind someone else's hand or arm,
                0.5 s or more: it seems taken, or gone (row 117: Shanta's phone under Padma's fist at the end)
  at the cuts   a one-off change (a beam growing, an arm lifting) still going on across a cut and seen on both sides
                of it (rows 5, 28, 46): bigger than that object's own steady movement (a sway, a wave). The cut strips
                of those cuts need a careful look.

What the scene must provide: set_frame(f), which poses everything and sets the camera for frame f and returns the
shot's name; FPS and NF; figures made with the kit (minchu, chukki, kitti, biscuit, driver, kid0 ...). See FACTORY.md,
"Writing scene.py".
"""
import json, math, os, re, runpy, sys
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view

args = sys.argv[sys.argv.index("--") + 1:]; sys.argv = sys.argv[:sys.argv.index("--") + 1] + (["--tall"] if "--tall" in args else [])
scene_path = os.path.abspath(args[0])
EVERY = int(args[args.index("--every") + 1]) if "--every" in args else 1
UNTIL = float(args[args.index("--until") + 1]) if "--until" in args else None      # the Short: only up to its last picture
g = runpy.run_path(scene_path)
set_frame, FPS, NF, sc = g["set_frame"], g["FPS"], g["NF"], bpy.context.scene
if UNTIL: NF = min(NF, int(round(UNTIL * FPS)))
O = bpy.data.objects
TURN_LIMIT, STILL_LIMIT = 30.0, 1.0        # degrees in one frame; seconds
DEEP, TOUCH = 0.02, 0.015                  # metres: deeper than DEEP is a pass-through, nearer than TOUCH is a touch
AWAY, BACK, BIG, FACE_MIN = 100.0, 110.0, 0.12, 0.25   # faces: degrees from the camera; a back's head this tall; seconds
SHADE, FRONT, HELD_MIN, LOOSE_MIN = 0.45, 75.0, 0.5, 0.1   # a face lit under this share of full light, seen within FRONT
                                           # degrees; seconds
LOOSE_SIZE = 0.02                          # a loose hand taking a square this much of the picture across, or more, is seen
GEST_W, GEST_MIN = 0.6, 0.5                # a gesture this strong, out of the picture this long (seconds), is lost
JERK, JERK_X = 0.015, 3.0                  # a part that moves over 1.5% of the picture's height in one frame, 3 times as far
                                           # as it moves two frames before and two after, jerks
COVER, COVER_MIN = 0.5, 0.5                # a held thing this much hidden behind someone else's hand, this long (seconds)
CLEAR = ((0.06, 0.94), (0.52, 0.86)) if "--tall" in args else ((0.04, 0.96), (0.12, 0.96))   # the middle of a speaking
                                           # head, across and up from the bottom left: a Reel's top bar and captions
_ep = os.path.dirname(scene_path); _tl = os.path.join(_ep, "timeline.json"); _cast = os.path.join(os.path.dirname(_ep), "cast.json")
LINES = list(json.load(open(_tl, encoding="utf-8"))["lines"].values()) if os.path.exists(_tl) else []
GROUPS = json.load(open(_cast, encoding="utf-8")).get("_groups", {}) if os.path.exists(_cast) else {}
def speaking(t): return {n for v in LINES if v["start"] <= t <= v["end"] for n in GROUPS.get(v["who"], [v["who"]])}
def choruses(t): return [GROUPS[v["who"]] for v in LINES if v["start"] <= t <= v["end"] and v["who"] in GROUPS]   # lines said together

# ---- who and what -------------------------------------------------------------------------------------------------
FIGURES = sorted({o.name[:-5] for o in O if o.name.endswith("_head") and o.name[:-5] in O})
def part(p, k): return O.get(f"{p}_{k}")
def meshes(p, keys): return [o for o in (part(p, k) for k in keys) if o and o.type == "MESH"]
HANDS, LIMBS = ("hand-1", "hand1"), ("arm-1", "arm1", "leg-1", "leg1", "head")
in_bus = {p for p in FIGURES if O[p].parent and O[p].parent.name.startswith("bus")}
held = {p: [c for h in meshes(p, HANDS) for c in h.children_recursive if c.type == "MESH"] for p in FIGURES}
movers = {p: meshes(p, ("head", "torso", "body", "skirt", "arm-1", "arm1", "leg-1", "leg1") + HANDS) + held[p] for p in FIGURES}
solids = {p: meshes(p, ("head", "torso", "body", "skirt", "leg-1", "leg1"))                    # a frock or a saree is solid too,
             + [o for o in O[p].children_recursive if o.type == "MESH" and o.get("cloth")] for p in FIGURES}   # and the clothes a builder marks
own = {p: meshes(p, HANDS) + held[p] for p in FIGURES}        # these must not go into their own head or body
BUS_SOLID = [O[n] for n in ("b_lower", "b_hood", "b_roof") if n in O]
RODS = [o for o in O if o.name.startswith(("net_strand", "net_up")) and o.type == "MESH"]
AGAINST = lambda o: bool(re.match(r"(post|bulb|trunk|leaf|lamp|tree|pole)", o.name)) or "against_heads" in o   # a set marks the rest: a clock, balloons
PROPS = [o for o in O if AGAINST(o) and o.type == "MESH"]
ROUND = ("bulb", "leaf")                                       # balls: on screen an ellipse, not a box
KIND = lambda o: o.get("against_heads") or ("lamp post" if o.name.startswith(("post", "bulb", "lamp", "pole")) else "tree")
def body_of(p):                                                # everything of a figure except its head and face
    h = part(p, "head"); face = {h} | set(h.children_recursive)
    return [o for o in [O[p]] + list(O[p].children_recursive) if o not in face and o.type in ("MESH", "EMPTY")]
BODY = {p: body_of(p) for p in FIGURES}
PEOPLE = [p for p in FIGURES if part(p, "arm1")]                # those with a face to show (not a dog)
HELD = [o for o in O if o.get("held") and o.type == "MESH"]      # what the kit's hold() put in a hand
LIMB = {p: [o for a in meshes(p, ("arm-1", "arm1")) for o in [a] + list(a.children_recursive) if o.type == "MESH"]
        for p in PEOPLE}                                         # her arms, hands and fingers, and what they hold
TRACK = [o for p in FIGURES for o in meshes(p, ("head", "torso", "body", "hand-1", "hand1", "shoe-1", "shoe1", "leg-1", "leg1", "tail"))] + HELD
ASPECT = sc.render.resolution_x / sc.render.resolution_y        # the picture's width over its height
SUNS = [o for o in O if o.type == "LIGHT" and o.data.type == "SUN"]
def light_on(fwd):                                               # the sunlight on a surface facing fwd
    return sum(s.data.energy * max(0.0, fwd.dot((s.matrix_world.to_3x3() @ Vector((0.0, 0.0, 1.0))).normalized())) for s in SUNS)
def owner(o):                                                  # the figure an object belongs to, or the object itself
    r = o
    while r.parent: r = r.parent
    return r.name if r.name in FIGURES else o.name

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
    deep, at, near = 0.0, None, 1e9; lo, hi = local_box(solid)
    for p in samples(mover):
        w = Mm @ p; q = Mi @ w
        loc, nor, _, _ = t.find_nearest(q)
        if loc is None: continue
        d = (Ms @ loc - w).length
        if all(lo[i] - 1e-4 <= q[i] <= hi[i] + 1e-4 for i in range(3)) and (loc - q).dot(nor) > 0.5 * (loc - q).length:
                                                               # (nothing outside a thing's box is inside the thing: an open
                                                               # drape's far side read an arm 0.7 m away as 0.54 m deep, row 122)
                                                               # the nearest surface faces away from the point, along the way
                                                               # to it: inside. (A point in the plane of a face, beside its
                                                               # edge, gives a dot of about 0 either way: outside, not 0.7 m deep)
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
FULL = max(light_on(Vector((math.sin(math.radians(a)), -math.cos(math.radians(a)), 0.0))) for a in range(0, 360, 5))   # the best-lit way an
                                                               # upright face can turn, in this set's light
for p in FIGURES:                                              # the inside test needs outward-facing surfaces
    h = part(p, "head"); c = sum(local_box(h), Vector()) / 2; loc, nor, _, _ = tree(h).find_nearest(c)
    assert loc is not None and (loc - c).dot(nor) > 0, f"{h.name}: its surface faces inwards, so the pass-through test cannot work"

# ---- step through the film ----------------------------------------------------------------------------------------
through, touches, turns, moves, heads, shot_at, faces, against, loose, unseen = {}, {}, {}, {}, {}, {}, {}, {}, {}, {}
track, covered = {o.name: {} for o in TRACK}, {}               # each tracked part's corners in the picture, frame by frame
still_from, still_best, last_pose, prev_rot, prev_pos = {}, {}, {}, {}, {}
WATCH = ("net_", "mirror_beam", "weave_beam", "beam", "light", "jag", "glow", "spark", "sun")
watched = [o for o in O if o.name.startswith(WATCH)] + [o for p in FIGURES for o in [O[p]] + meshes(p, LIMBS)] + \
          ([O["bus"]] if "bus" in O else [])
state = {o.name: {} for o in watched}                          # frame -> (shown, matrix, on screen)
prev_shot = None
LEGS = [O[f"{p}_leg{sx}"] for p in FIGURES for sx in (-1, 1) if f"{p}_leg{sx}" in O]
foot_spot, slid = {}, {}                                       # where each planted foot was put down; its worst slide

for f in range(1, NF + 1, EVERY):
    shot = shot_at[f] = set_frame(f); bpy.context.view_layer.update()
    cut = prev_shot is not None and shot != prev_shot; prev_shot = shot
    for leg in LEGS:                                           # a planted foot of someone walking stays on its spot
        if not (leg.get("walking") and leg.get("planted")): foot_spot.pop(leg.name, None); continue
        foot = leg.matrix_world @ Vector((0.0, 0.0, -0.82)); spot = foot_spot.setdefault(leg.name, foot.copy())
        if (foot - spot).length > slid.get(leg.name, (0.0, 0))[0]: slid[leg.name] = ((foot - spot).length, f)
    for o in watched:
        state[o.name][f] = (shown(o), o.matrix_world.copy(), seen(o))
    for o in TRACK:                                            # jerks: where each part's corners are in the picture
        if not shown(o): continue
        vs = [view(x) for x in corners(o)]
        if all(v.z > 0 for v in vs) and any(0 <= v.x <= 1 and 0 <= v.y <= 1 for v in vs):
            track[o.name][f] = (shot, [(v.x * ASPECT, v.y) for v in vs])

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

    # heads against lamp posts and trees: what the camera sees just outside each head's outline. Rays from the camera pass
    # a little outside the head's outline on screen; a lamp post or tree that is hit (and not hidden behind a wall or
    # someone in front) is right against the head in the picture, so it seems to grow out of it.
    cam = sc.camera; cm = cam.matrix_world; frame = [Vector(c) for c in cam.data.view_frame(scene=sc)]   # corners: top right, bottom right, bottom left, top left
    def ray(x, y):                                             # the direction through screen point (x, y), 0..1 from the bottom left
        top = frame[3].lerp(frame[0], x); bottom = frame[2].lerp(frame[1], x)
        return (cm.to_3x3() @ bottom.lerp(top, y)).normalized()
    eye = cm.translation
    for p in FIGURES:
        h = part(p, "head")
        if not shown(h): continue
        vs = [view(x) for o in [h] + [c for c in h.children_recursive if c.type == "MESH" and shown(c)] for x in corners(o)]
        if any(v.z <= 0 for v in vs): continue
        m = 0.008
        x0, x1, y0, y1 = min(v.x for v in vs) - m, max(v.x for v in vs) + m, min(v.y for v in vs) - m, max(v.y for v in vs) + m
        if x1 < 0 or x0 > 1 or y1 < 0 or y0 > 1: continue
        dist = (h.matrix_world.translation - eye).length
        ring = [(x0 + (x1 - x0) * k / 6, y) for k in range(7) for y in (y0, y1)] + [(x, y0 + (y1 - y0) * k / 6) for k in range(1, 6) for x in (x0, x1)]
        for x, y in ring:
            if not (0 <= x <= 1 and 0 <= y <= 1): continue
            hit, loc, _, _, o, _ = sc.ray_cast(DG, eye, ray(x, y))
            if hit and o is not None and AGAINST(o) and (loc - eye).length > dist + 0.3:
                heads.setdefault((h.name, KIND(o)), {}).setdefault(f, set()).add(o.name)

    # faces: the one speaking shows her face when she is on screen; nobody's back fills the picture
    talking, said = speaking(T(f)), {}                         # said: what is wrong with each speaker's face now
    for p in PEOPLE:
        h = part(p, "head")
        if not shown(h): continue
        lo, hi = local_box(h); c = h.matrix_world @ ((lo + hi) / 2); v = view(c)
        if not (v.z > 0 and 0 <= v.x <= 1 and 0 <= v.y <= 1): continue
        away = math.degrees((h.matrix_world.to_3x3() @ Vector((0.0, -1.0, 0.0))).angle(eye - c))
        if p in talking:
            why = said.setdefault(p, [])
            if away > AWAY: why.append(f"turned away from the camera (over {AWAY:.0f} degrees) while speaking")
            elif away > FRONT: why.append(f"in profile (turned over {FRONT:.0f} degrees from the camera) while speaking")
            hit, loc, _, _, o, _ = sc.ray_cast(DG, eye, (c - eye).normalized())
            if hit and o is not None and o != h and o not in h.children_recursive and (loc - eye).length < (c - eye).length - 0.05:
                why.append(f"hidden behind {owner(o)} while speaking")
            (x0, x1), (y0, y1) = CLEAR
            if not (x0 <= v.x <= x1 and y0 <= v.y <= y1):
                why.append("outside the clear part of the picture while speaking" + (" (under the top bar or behind the captions)"
                           if "--tall" in args else ""))
        elif away > BACK:
            ys = [view(x).y for x in corners(h)]
            if max(ys) - min(ys) > BIG: faces.setdefault((p, f"her back fills the picture (head over {BIG:.0%} of its height)"), []).append(f)
        if away < FRONT and SUNS and (p in talking or max(view(x).y for x in corners(h)) - min(view(x).y for x in corners(h)) > BIG):
            M3, to_cam = h.matrix_world.to_3x3(), (eye - c).normalized()   # the light on her face as the camera sees it: the
            sides = [(M3 @ Vector(n)).normalized() for n in ((0, -1, 0), (1, 0, 0), (-1, 0, 0))]   # front and both cheeks,
            w = [max(0.0, n.dot(to_cam)) for n in sides]                          # each as much as it faces the camera
            got = sum(a * light_on(n) for a, n in zip(w, sides)) / max(sum(w), 1e-6)
            if FULL > 0 and got < SHADE * FULL:                                   # against the best-lit way to face
                faces.setdefault((p, f"her face in shade (under {SHADE:.0%} of the light on a face turned to the sun)"), []).append(f)

    for p, why in said.items():                                 # a line said together needs one face that shows
        if any(p in grp and any(q != p and q in said and not said[q] for q in grp) for grp in choruses(T(f))): continue
        for w in why: faces.setdefault((p, w), []).append(f)

    # held things: what someone holds, seen against another person, reads as theirs
    for o in HELD:                                              # a ring of rays just outside the hand and what it holds
        hand = o.parent                                          # (held toward the camera, her own hand and arm are right
        if not (hand and shown(o)): continue                    # behind it: what shows is what is round it)
        group = [x for x in [hand] + list(hand.children_recursive) if x.type == "MESH" and shown(x)]
        vs = [view(x) for g_ in group for x in corners(g_)]
        if any(v.z <= 0 for v in vs): continue
        m = 0.01; x0, x1 = min(v.x for v in vs) - m, max(v.x for v in vs) + m; y0, y1 = min(v.y for v in vs) - m, max(v.y for v in vs) + m
        if x1 < 0 or x0 > 1 or y1 < 0 or y0 > 1: continue
        lo, hi = local_box(o); c = o.matrix_world @ ((lo + hi) / 2); dist = (c - eye).length
        hit, loc, _, _, q, _ = sc.ray_cast(DG, eye, (c - eye).normalized())
        if not (hit and q in group): continue                   # hidden behind someone: not seen against anyone
        ring = [(x0 + (x1 - x0) * k / 6, y) for k in range(7) for y in (y0, y1)] + [(x, y0 + (y1 - y0) * k / 6) for k in range(1, 6) for x in (x0, x1)]
        behind, n = {}, 0
        for x, y in ring:
            if not (0 <= x <= 1 and 0 <= y <= 1): continue
            hit, loc, _, _, q, _ = sc.ray_cast(DG, eye, ray(x, y)); n += 1
            if hit and q is not None and owner(q) in PEOPLE and owner(q) != owner(o) and (loc - eye).length > dist + 0.05:
                behind[owner(q)] = behind.get(owner(q), 0) + 1   # someone behind it, round its outline
        for q, k in behind.items():
            if n and k >= 0.4 * n: against.setdefault((o.name, q), []).append(f)

    # held things covered: what someone holds, hidden in the picture behind someone else's hand or arm (taken, or gone)
    for o in HELD:
        if not (shown(o) and seen(o)) or owner(o) not in PEOPLE: continue
        vs = [view(x) for x in corners(o)]
        if any(v.z <= 0 for v in vs): continue
        x0, x1 = max(0.0, min(v.x for v in vs)), min(1.0, max(v.x for v in vs))
        y0, y1 = max(0.0, min(v.y for v in vs)), min(1.0, max(v.y for v in vs))
        if x1 <= x0 or y1 <= y0: continue
        shows, hid, by = 0, 0, {}
        for i in range(6):
            for j in range(6):
                d = ray(x0 + (x1 - x0) * (i + 0.5) / 6, y0 + (y1 - y0) * (j + 0.5) / 6)
                hit, loc, _, _, q, _ = sc.ray_cast(DG, eye, d)
                if not hit: continue
                if q == o: shows += 1; continue
                w = owner(q) if q is not None else None
                if w in PEOPLE and w != owner(o) and q in LIMB[w]:     # someone else's arm or hand: is the thing behind it?
                    hit2, _, _, _, q2, _ = sc.ray_cast(DG, loc + d * 0.002, d)
                    if hit2 and q2 == o: hid += 1; by[w] = by.get(w, 0) + 1
        if hid and hid >= COVER * (hid + shows):
            covered.setdefault((o.name, max(by, key=by.get)), []).append(f)

    # gestures out of the picture: the one the shot is on gestures with a hand the picture does not show
    tall_ = {}
    for p in PEOPLE:
        h = part(p, "head")
        if shown(h) and on_screen(h.matrix_world.translation):
            ys = [view(x).y for x in corners(h)]; tall_[p] = max(ys) - min(ys)
    big = max(tall_, key=tall_.get) if tall_ and max(tall_.values()) > BIG else None   # the face the shot is on
    for p in tall_:
        if not (p in talking or p == big): continue
        for sx in (-1, 1):
            arm, hand = part(p, f"arm{sx}"), part(p, f"hand{sx}")
            if not (arm and hand and shown(hand)) or arm.get("gesture_w", 0.0) < GEST_W: continue
            if not on_screen(hand.matrix_world @ (sum(local_box(hand), Vector()) / 2)):
                unseen.setdefault((p, arm["gesture"], "right" if sx < 0 else "left"), []).append(f)

    # loose hands: an arm or a hand in the picture with nothing else of its owner, seen (not hidden behind anything)
    for p in PEOPLE:
        if any(shown(o) and seen(o) for o in solids[p]): continue   # her head, body or clothes are in the picture too
        mine = [o for o in LIMB[p] if shown(o)]
        vs = [v for o in mine for v in (view(x) for x in corners(o)) if v.z > 0]
        if not vs: continue
        x0, x1 = max(0.0, min(v.x for v in vs)), min(1.0, max(v.x for v in vs))
        y0, y1 = max(0.0, min(v.y for v in vs)), min(1.0, max(v.y for v in vs))
        if x1 - x0 < LOOSE_SIZE / 2 or y1 - y0 < LOOSE_SIZE / 2: continue
        step = max(0.01, (x1 - x0) / 24, (y1 - y0) / 24)            # rays 1% of the picture apart over where they could be:
        nx, ny = int((x1 - x0) / step) + 1, int((y1 - y0) / step) + 1   # how much of the picture they really take
        hits = sum(1 for i in range(nx) for j in range(ny)
                   if (lambda r: r[0] and r[4] in mine)(sc.ray_cast(DG, eye, ray(x0 + (x1 - x0) * (i + 0.5) / nx, y0 + (y1 - y0) * (j + 0.5) / ny))))
        if hits * (x1 - x0) * (y1 - y0) / (nx * ny) >= LOOSE_SIZE ** 2:   # as much as a square 2% of the picture across
            loose.setdefault(p, []).append(f)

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
print(f"check_scene: {os.path.basename(os.path.dirname(scene_path))}{' (tall)' if '--tall' in sys.argv else ''}, {NF} frames, every {EVERY} frame(s); figures: "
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
    for a, b in v:
        props = sorted(set().union(*(heads[(h, kind)][f] for f in heads[(h, kind)] if a <= f <= b)))
        print(f"  a {kind} behind {h}: {T(a):.2f} to {T(b):.2f} s in {shots(a, b)} ({', '.join(props[:4])})")

long = sorted(((n, p, a, b) for p, (n, a, b) in still_best.items() if n > STILL_LIMIT), reverse=True)
count["still"] = len(long)
print(f"\nWORST still figure on screen: {long[0][0]:.1f} s ({long[0][1]})" if long else f"\nWORST still figure on screen: under {STILL_LIMIT:.0f} s")
for n, p, a, b in long: print(f"  {p}: {n:.1f} s with its body still, {T(a):.2f} to {T(b):.2f} s in {shots(a, b)}")

long_faces = {k: [s for s in spans(v) if (s[1] - s[0] + EVERY) / FPS >= FACE_MIN] for k, v in faces.items()}
long_faces = {k: v for k, v in long_faces.items() if v}
count["faces"] = sum(len(v) for v in long_faces.values())
if long_faces:
    k, v = max(long_faces.items(), key=lambda kv: sum(b - a + EVERY for a, b in kv[1]))
    print(f"\nWORST face not seen or in shade: {sum(b - a + EVERY for a, b in v) / FPS:.1f} s ({k[0]}, {k[1]}); {count['faces']} stretch(es) of {FACE_MIN} s or more")
else: print(f"\nWORST face not seen or in shade: none for {FACE_MIN} s or more" + ("" if LINES else " (no timeline.json, so nobody is known to speak)"))
for (p, why), v in sorted(long_faces.items()):
    for a, b in v: print(f"  {p} {why}: {T(a):.2f} to {T(b):.2f} s in {shots(a, b)}")

long_held = {k: [s for s in spans(v) if (s[1] - s[0] + EVERY) / FPS >= HELD_MIN] for k, v in against.items()}
long_held = {k: v for k, v in long_held.items() if v}
count["held against another"] = sum(len(v) for v in long_held.values())
if long_held:
    k, v = max(long_held.items(), key=lambda kv: sum(b - a + EVERY for a, b in kv[1]))
    print(f"\nWORST held thing seen against someone else: {sum(b - a + EVERY for a, b in v) / FPS:.1f} s ({k[0]} in front of {k[1]}); "
          f"{count['held against another']} stretch(es) of {HELD_MIN} s or more")
else: print(f"\nWORST held thing seen against someone else: none for {HELD_MIN} s or more" + ("" if HELD else " (nobody holds anything)"))
for (o, q), v in sorted(long_held.items()):
    for a, b in v: print(f"  {o} in front of {q}, so it may read as hers: {T(a):.2f} to {T(b):.2f} s in {shots(a, b)}")

long_unseen = {k: [s for s in spans(v) if (s[1] - s[0] + EVERY) / FPS >= GEST_MIN] for k, v in unseen.items()}
long_unseen = {k: v for k, v in long_unseen.items() if v}
count["gestures out of the picture"] = sum(len(v) for v in long_unseen.values())
if long_unseen:
    k, v = max(long_unseen.items(), key=lambda kv: sum(b - a + EVERY for a, b in kv[1]))
    print(f"\nWORST gesture out of the picture: {sum(b - a + EVERY for a, b in v) / FPS:.1f} s ({k[0]}'s {k[1]}, {k[2]} hand); "
          f"{count['gestures out of the picture']} stretch(es) of {GEST_MIN} s or more")
else: print(f"\nWORST gesture out of the picture: none for {GEST_MIN} s or more")
for (p, g_, side), v in sorted(long_unseen.items()):
    for a, b in v: print(f"  {p}'s {g_} ({side} hand), the shot on her, the hand out of the picture: {T(a):.2f} to {T(b):.2f} s in {shots(a, b)}")

long_loose = {p: [s for s in spans(v) if (s[1] - s[0] + EVERY) / FPS >= LOOSE_MIN] for p, v in loose.items()}
long_loose = {p: v for p, v in long_loose.items() if v}
count["loose hands"] = sum(len(v) for v in long_loose.values())
if long_loose:
    p, v = max(long_loose.items(), key=lambda kv: sum(b - a + EVERY for a, b in kv[1]))
    print(f"\nWORST hand seen without its owner: {sum(b - a + EVERY for a, b in v) / FPS:.1f} s ({p}); {count['loose hands']} stretch(es) of {LOOSE_MIN} s or more")
else: print(f"\nWORST hand seen without its owner: none for {LOOSE_MIN} s or more")
for p, v in sorted(long_loose.items()):
    for a, b in v: print(f"  {p}'s arm or hand, with nothing else of her in the picture: {T(a):.2f} to {T(b):.2f} s in {shots(a, b)}")

jerks = {}                                                     # one-frame jerks: a part that moves in one frame much farther
for name, tr in track.items():                                 # than two frames before and two after (all in one shot)
    d = {f: max(math.hypot(a[0] - b[0], a[1] - b[1]) for a, b in zip(tr[f][1], tr[f - 1][1]))
         for f in tr if f - 1 in tr and tr[f - 1][0] == tr[f][0]}
    for f, x in d.items():
        around = [d.get(f - 2), d.get(f + 2)]
        if x >= JERK and None not in around and x > JERK_X * max(around):
            jerks.setdefault(owner(O[name]), []).append((f, x, name.split("_", 1)[-1]))
long_jerks = {p: spans([f for f, _, _ in v]) for p, v in jerks.items()}
count["jerks"] = sum(len(v) for v in long_jerks.values()) if EVERY == 1 else 0
if jerks and EVERY == 1:
    p, v = max(jerks.items(), key=lambda kv: max(x for _, x, _ in kv[1])); w = max(v, key=lambda r: r[1])
    print(f"\nWORST jerk in one frame: {100 * w[1]:.0f}% of the picture's height ({p}'s {w[2]} at {T(w[0]):.2f} s, {shot_at[w[0]]}); "
          f"{count['jerks']} moment(s)")
else: print(f"\nWORST jerk in one frame: none" + ("" if EVERY == 1 else " (measured only with --every 1)"))
for p, sp in sorted(long_jerks.items()):
    for a, b in sp:
        hit = [r for r in jerks[p] if a <= r[0] <= b]; top = max(r[1] for r in hit)
        print(f"  {p}: {', '.join(dict.fromkeys(r[2] for r in hit))} moved up to {100 * top:.0f}% of the picture's height in one frame, "
              f"over {JERK_X:.0f} times as far as the frames round it: {T(a):.2f} s in {shots(a, b)}")

long_cov = {k: [s for s in spans(v) if (s[1] - s[0] + EVERY) / FPS >= COVER_MIN] for k, v in covered.items()}
long_cov = {k: v for k, v in long_cov.items() if v}
count["held things covered"] = sum(len(v) for v in long_cov.values())
if long_cov:
    k, v = max(long_cov.items(), key=lambda kv: sum(b - a + EVERY for a, b in kv[1]))
    print(f"\nWORST held thing hidden behind someone else's hand: {sum(b - a + EVERY for a, b in v) / FPS:.1f} s ({k[0]} behind {k[1]}'s hand); "
          f"{count['held things covered']} stretch(es) of {COVER_MIN} s or more")
else: print(f"\nWORST held thing hidden behind someone else's hand: none for {COVER_MIN} s or more")
for (o, q), v in sorted(long_cov.items()):
    for a, b in v: print(f"  {o} {100 * COVER:.0f}% or more hidden behind {q}'s hand or arm, so it seems taken or gone: {T(a):.2f} to {T(b):.2f} s in {shots(a, b)}")

FOOT_LIMIT = 0.01                                              # metres a planted foot may move while its owner walks
bad_feet = sorted(((d, n, fr) for n, (d, fr) in slid.items() if d > FOOT_LIMIT), reverse=True)
count["sliding feet"] = len(bad_feet)
print(f"\nWORST planted foot moving while walking: {max([d for d, _ in slid.values()] or [0.0]):.3f} m"
      + (f" ({bad_feet[0][1]} at {T(bad_feet[0][2]):.2f} s, {shot_at[bad_feet[0][2]]})" if bad_feet else f", under {FOOT_LIMIT:.2f} m")
      + f"; {len(slid)} leg(s) walked" + ("" if EVERY == 1 else " (measured only with --every 1)"))
for d, n, fr in bad_feet: print(f"  {n}: {d:.3f} m at {T(fr):.2f} s in {shot_at[fr]}")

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
        if now is None or not (st[c][2] and st[c - EVERY][2]): continue                  # not seen on both sides
        before = [change(f) for f in range(c - 12, c, EVERY)]; after = [change(f) for f in range(c + EVERY, c + 13, EVERY)]
        usual = sorted(x for x in before + after if x is not None); base = usual[len(usual) // 4] if usual else 0.0
        if now < max(EPS, 4 * base): continue                  # still, or no more than its usual sway or wave
        calm = max(EPS / 5, 2 * base)
        calm_b = [i for i, x in enumerate(before) if x is not None and x < calm]
        calm_a = [i for i, x in enumerate(after) if x is not None and x < calm]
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
