"""The kit stages a scene by itself: a talk between characters, from the script alone. An episode's scene.py is then

    import os, sys
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tools", "blender"))
    import auto_stage
    FPS, NF, set_frame, pose = auto_stage.play(__file__)

and everything else is read from script.json (and, to try another staging of a script without touching it, from a
stage.json beside it: {"stage": {...}, "lines": {"L1": {...}}}, which is laid over the script's own):

  "stage": {"set": "clubhouse",                  the place: a name in SETS
            "cast": ["shanta", "padma"],         who stands where, left to right as we see them (left out: in the order
                                                 they first speak); someone who never speaks may stand there too
            "places": {"vimala": [-3.7, 2.2]},   a spot of her own, for anyone not in the row
            "enter": {"saroja": "L5"},           she waits at the back and walks in, there as that line starts;
                      {"minchu": {"line": "L7", "how": "fly"}}   or flies down from the sky and lands as it starts
            "things": {"tree": {"at": [2.7, 2.5]}, "kite": {"at": [2.0, 1.7, 2.25]}},   what stands in the place (THINGS;
                                                 "is" names the kind when the name is not one), where the row's middle
                                                 is x = 0 and the row stands at y = 1
            "beams": [{"from": "minchu", "to": "kite", "at": "L10a", "until": "L10b", "brings": "kitti"}],
                                                 a beam of light from someone's hand to someone or something, from one
                                                 line to the end of another; "brings": the thing comes down the beam
                                                 into that one's hand, and stays there; "colour": a kit colour
            "holds": {"shanta": {"cup": -1}},    what someone carries, and in which hand (-1 her right, 1 her left)
            "gap": 1.3}                          metres between neighbours in the row
  each line: "do": "present" or ["flap", "present"]   the speaker's gesture (the kit's GESTURES), one after the other
             "to": "shanta" | "camera"                 whom she says it to (left out: whoever spoke before her)
             "eyes": "wide"                            the speaker's eyes; "shock": true widens everyone's
             "mood": "cross"                           she does not smile while she says it
             "shot": "close" | "single" | "two" | "all"   the camera, where the kit's own choice is not wanted
             "see": "kite"                             a thing the picture must take in while she says it ("to" may
                                                       name a thing too: she looks at it)

What the kit decides: where everyone stands (a row curved open to us, bodies turned half to each other and half to
us), heads and eyes on whoever speaks, lips and nods from the recorded voices, one gesture hand (the one away from her
neighbour), and the cameras: everyone at the start and the end, the speaker alone (three-quarter face, her gesture's
hands in the picture), two together when the same one speaks on, everyone who says a line together, no shot under a
second, never the same framing twice running. check_scene.py then measures the result like any hand-made scene.
"""
import json, math, os, sys
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import minchu_kit as K

BOTH = {"shrug", "arms_up", "cheer", "scared", "arms_out"}      # gestures made with both arms (a hand to the face is one
                                                                 # hand, the one away from her neighbour: two swept into her)
COVERS = {"hand_to_mouth", "hands_by_face"}                    # a hand over the mouth: made as the line ends, never while
                                                                 # she speaks (the check: "hidden behind" her own hand)
FAST = {"flap", "wave", "fist_pump", "arms_up", "scared"}       # a hand that shakes: jerky in a close picture, so never close
TOWARD = {"reach_out"}                                         # an arm out after someone: the hand on her side, not the
                                                                 # usual one away from the row (it went out of the picture)
SETS = {
    "clubhouse": lambda xs: K.clubhouse_set(table=(min(xs) - 1.7, 2.95), window_x=None, balloons=((-5.4, 3.85), (5.0, 3.85)),
                                            clock_x=0.0),     # the table past the left end of the row; the clock over its
                                                              # middle (on one side it came behind the head of whoever stood
                                                              # at that end, seen from the other side)
}
def _park(xs):
    """Honnooru's park, on the right bank beside the bridge road: the set is moved and turned so that the row stands on
    the grass near where the friends stood in episode 1, with the river, the bridge (on our right) and the far bank
    behind them, and the park's trees behind the cameras (straight behind the row they grew out of every head)."""
    from mathutils import Matrix
    before = set(bpy.data.objects); K.honnooru_bridge_set()
    G = Matrix.Translation((0.0, 1.0, 0.1)) @ Matrix.Rotation(-math.pi / 2, 4, "Z") @ Matrix.Translation((-35.0, 14.0, 0.0))   # (clear of the far lamp posts, which stood behind a head)
    for o in set(bpy.data.objects) - before:
        if o.parent is None: o.matrix_basis = G @ o.matrix_basis
    K.stage_light(up=42.0)                                      # lit like a stage, as a room is: with one sun, whoever faced
                                                                # away from it spoke with her face in shade
SETS["park"] = _park
THINGS = {"tree": K.tree, "kite": K.kite}                       # what can stand in a place: name -> builder(name, loc)
PROPS = {"cup": lambda name, hand: K.cup(name, hand, (0.0, -0.13, -0.04))}

def play(scene_file):
    ep = K.Episode(scene_file); S, on, VO = K.smooth, K.on, ep.voices
    over = os.path.join(ep.here, "stage.json"); over = json.load(open(over, encoding="utf-8")) if os.path.exists(over) else {}
    st = {**(ep.script.get("stage") or {}), **over.get("stage", {})}
    lines = sorted(({**l, **over.get("lines", {}).get(l["id"], {}), "a": ep.line(l["id"])[0], "b": ep.line(l["id"])[1]}
                    for b in ep.script["beats"] for l in b["lines"] if l["id"] in ep.tl["lines"]), key=lambda l: l["a"])
    def people(who): return [n for n in (VO.groups.get(who) or [who]) if n in K.CHARACTERS]
    row = st.get("cast") or list(dict.fromkeys(n for l in lines for n in people(l["who"])))
    row = [n for n in row if n not in st.get("places", {})]; cast = row + list(st.get("places", {}))

    # ---- where everyone stands: a row curved open to us; the set; the people ----
    R, P = {}, {}
    for n in cast: R[n], P[n] = ep.build(n, (0.0, 0.0, 0.0))
    for n, things in st.get("holds", {}).items():
        for thing, sx in things.items(): K.hold(P[n], sx, PROPS[thing](f"{n}_{thing}", P[n][f"hand{sx}"]), level=True)
    carries = {n: set(P[n].get("carry", {})) for n in cast}   # the hands that hold something (-1 her right, 1 her left)
    gap = st.get("gap", 1.9 if len(row) < 3 else 1.1); xs = [0.0]   # close together: a tall picture is narrow
    for a, b in zip(row, row[1:]):                            # more room beside a hand that holds something: a phone seen
        xs.append(xs[-1] + gap + 0.45 * ((1 in carries[a]) + (-1 in carries[b])))   # against her neighbour reads as the neighbour's
    half = xs[-1] / 2
    spot = {n: (x - half, 1.0) for n, x in zip(row, xs)}      # a straight row: curved back in the middle, whoever stood at
                                                              # an end turned past profile to speak to the middle
    spot.update({n: tuple(p) for n, p in st.get("places", {}).items()})
    SETS[st.get("set", "clubhouse")]([p[0] for p in spot.values()])
    how = {n: (v if isinstance(v, dict) else {"line": v}) for n, v in st.get("enter", {}).items()}
    enter = {n: next(l for l in lines if l["id"] == v["line"]) for n, v in how.items()}
    how = {n: v.get("how", "walk") for n, v in how.items()}
    back = {n: (spot[n][0] + (0.35 if spot[n][0] >= 0 else -0.35), spot[n][1] + 1.9) for n in enter}   # where she waits
    sky = {n: Vector((spot[n][0] + (-11.0 if spot[n][0] <= 0 else 11.0), spot[n][1] - 2.0, 10.0)) for n in enter if how[n] == "fly"}   # from our side:
                                                              # from behind the row, heads that followed him turned 63 degrees in a frame
    for n in sky: back[n] = (sky[n].x * 5, sky[n].y)             # a flier waits out of every picture, high up
    def land(n): return enter[n]["a"] - 0.1                     # a flier's feet touch down just before his line
    def here(n, t): return n not in sky or t > land(n) - 1.6    # is he in the place, or coming down into it?
    things, home = {}, {}                                     # what stands in the place, and where
    for name, th in st.get("things", {}).items():
        at = Vector((th["at"][0], th["at"][1], th["at"][2] if len(th["at"]) > 2 else 0.0))
        things[name] = THINGS[th.get("is", name)](name, at, **{k: v for k, v in th.items() if k not in ("at", "is")}); home[name] = at
    K.sky_and_sun(samples=ep.samples)
    people_ = [n for n in cast if K.KINDS[K.CHARACTERS[n]["kind"]]["body"] == "person"]
    HZ = {n: K.where(P[n]["head"]).z for n in cast}
    for l in lines: l["who_"] = people(l["who"])
    for i, l in enumerate(lines):                             # whom each line is said to: named, or whoever spoke before
        prev = next((m["who_"][0] for m in reversed(lines[:i]) if m["who_"] and m["who_"] != l["who_"]), None)
        nxt = next((m["who_"][0] for m in lines[i + 1:] if m["who_"] and m["who_"] != l["who_"]), None)
        l["to"] = l.get("to") or prev or nxt
    def others_mid(n, at):
        o = [spot[m] for m in row if m != n] or [(at[0], at[1] - 1.0)]; m = (sum(p[0] for p in o) / len(o), sum(p[1] for p in o) / len(o))
        if math.dist(m, at) > 0.3: return m                   # the one in the middle of the row (the others' middle is her
        first = next((l["to"] for l in lines if n in l["who_"] and l["to"] in spot and l["to"] != n), None)   # own spot) turns to
        return spot[first] if first else (at[0], at[1] - 1.0)  # whom she first speaks to; a turn to nowhere left her side on
    heading = {n: K.cheat(spot[n], others_mid(n, spot[n]), 0.55) for n in cast}
    def side(n):                                              # her gesture hand: the one away from her nearest neighbour
        near = min((m for m in cast if m != n), key=lambda m: math.dist(spot[m], spot[n]), default=None)
        return 1 if near is None or spot[near][0] < spot[n][0] else -1
    def still_head(n): return Vector((spot[n][0], spot[n][1], HZ[n]))
    def head(n): return Vector((R[n].location.x, R[n].location.y, R[n].location.z * (n in sky) + HZ[n]))
    beams = []                                                # light from a hand to someone or something
    for k, b in enumerate(st.get("beams", [])):
        a, e = ep.line(b["at"])[0] + 0.5, ep.line(b.get("until", b["at"]))[1] + 0.2   # after the cut to its line: the arm too
        tx = spot[b["to"]][0] if b["to"] in spot else home[b["to"]].x
        sx = b.get("hand") or (1 if tx > spot[b["from"]][0] else -1)
        rec = b.get("brings"); rsx = (1 if home[b["to"]].x > spot[rec][0] else -1) if rec else 0
        beams.append({**b, "a": a, "e": e, "sx": sx, "rec": rec, "rsx": rsx, "t0": a + 0.9, "t1": e - 0.6,
                      "rod": K.rod(f"beam{k}", b.get("colour", "beam"), 0.07)})
    def thing_at(name, t, exact=True):
        """Where a thing is at time t: at home, or on its way down a beam to the hand that receives it, or in that
        hand (exact: the hand as it is posed this frame; else about where it hangs, for aiming before the pose)."""
        b = next((b for b in beams if b["to"] == name and b["rec"]), None)
        if b is None or t <= b["t0"]: return home[name].copy()
        if exact: hand = K.where(P[b["rec"]][f"hand{b['rsx']}"]) + Vector((0.12 * b["rsx"], -0.16, 0.24))
        else: hand = Vector((spot[b["rec"]][0] + 0.45 * b["rsx"], spot[b["rec"]][1] - 0.15, 0.95))
        return home[name].lerp(hand, S(t, b["t0"], b["t1"]))
    def aim_of(b, t):                                         # where a beam's far end goes
        if b["to"] in things: return thing_at(b["to"], t, exact=False)
        return Vector((spot[b["to"]][0], spot[b["to"]][1] - 0.2, HZ[b["to"]] - 0.3))

    # ---- each line: who says it, to whom, with which gesture ----
    for i, l in enumerate(lines):
        do = l.get("do") or []; do = [do] if isinstance(do, str) else do; l["layers"] = {}
        for n in l["who_"]:
            sx = l.get("hand") or side(n); tx = spot[l["to"]][0] if l["to"] in spot else None
            if not l.get("hand") and tx is not None and tx != spot[n][0] and TOWARD & set(do): sx = 1 if tx > spot[n][0] else -1
            span = (l["b"] - l["a"]) / max(len(do), 1)
            l["layers"][n] = [[g, l["a"] + k * span, l["a"] + (k + 1) * span, 0 if g in BOTH else sx] for k, g in enumerate(do)]
        l["fast"] = any(g in FAST for g in do)
        l["reach"] = [p for n in l["who_"] for g, _, _, sx in l["layers"][n]
                      for w in [0.7 if g in FAST else 1.0]  # as strong as it is played: softer, an arm up is an arm out
                      for p in K.reach(P[n], spot[n], heading[n], (g, w, sx) if sx else (g, w))]
        l["sees"] = {l["see"]} if l.get("see") else set()     # the things in its picture: the one it names, and
        over = [b for b in beams if l["a"] < b["e"] and l["b"] > b["a"]]   # and the beams of light that shine while it is
        l["sees"] |= {b["to"] for b in over}                  # said, from hand to end: the light is what there is to see
        l["reach"] += [home[x] + Vector((0.0, 0.0, 0.3)) for x in sorted(l["sees"]) if x in home]
        l["reach"] += [q for b in over for q in (aim_of(b, b["a"]), Vector((spot[b["from"]][0] + 0.35 * b["sx"], spot[b["from"]][1] - 0.3, HZ[b["from"]] + 0.1)))]

    # ---- the cameras: one plan of shots from the lines ----
    cam = K.new_camera("cam", 35); ep.sc.camera = cam
    def turn_of(n): return max(-1.1, min(1.1, 1.15 * heading[n]))        # three-quarter on her face, from the front side
    def single(n, close, reach):
        lens, dist = (45, 1.4) if close else (35, 2.0)
        def f(u):
            if reach: return K.aim_group(cam, [still_head(n)], lens, turn=turn_of(n), rise=0.05, at=0.30, margin=0.3, also=reach, tall=ep.tall) + (lens,)
            return K.aim_face(cam, still_head(n), dist - 0.1 * u, lens, turn_of(n), 0.05, 0.30 if not close else 0.34, tall=ep.tall) + (lens,)
        return f
    def group(ns, reach, wide=0.0, turn=0.0):
        def f(u): return K.aim_group(cam, [still_head(n) for n in ns], 32, turn=turn, rise=0.1, at=0.30,
                                     margin=K.lerp(0.6 + wide, 0.4 + wide, u), also=reach, tall=ep.tall) + (32,)
        return f
    def loose(f, ns, t, t1):
        """How many people not in the picture f (of ns) would show an arm or a hand in it without their head: a hand
        with nobody it belongs to. Tested where they stand at time t, arms at rest and in their gestures of that time."""
        n_loose = 0
        def seen(p, e): v = world_to_camera_view(ep.sc, cam, Vector(p)); return v.z > 0 and -e <= v.x <= 1.0 + e and -e <= v.y <= 1.0 + e
        for m, u in ((m, u) for m in people_ for u in (0.0, 1.0)):       # as the shot starts and as it ends (it closes in)
            if m in ns: continue
            f(u); bpy.context.view_layer.update()
            at = back[m] if m in enter and t < enter[m]["a"] - 1.0 else spot[m]; R[m].location.x, R[m].location.y = at; R[m].rotation_euler.z = heading[m]
            K.arms(P[m], 0.0); bpy.context.view_layer.update()
            pts = [P[m][f"{part}{sx}"].matrix_world.translation.copy() for part in ("arm", "hand") for sx in (-1, 1)]
            pts += [p for l in lines if m in l["who_"] and l["a"] < t1 + 0.6 and l["b"] > t - 0.6 for p in l["reach"]]
            if any(seen(p, 0.12) for p in pts) and not seen((at[0], at[1], HZ[m]), -0.04): n_loose += 1   # (0.12: a hand is wider
                                                              # than its middle and sways; one outside by 0.08 showed for 2.7 s)
        return n_loose
    shots = []                                                # [start, name, who is in it, f(u) -> (loc, target, lens)]
    for i, l in enumerate(lines):
        now = [n for n in row if here(n, l["a"])]                # a flier not yet come is in no picture; his voice from
        who = [n for n in l["who_"] if n in now] or ([l["to"]] if l["who_"] and l["to"] in now else [])   # the sky: whoever he answers
        kind, last = l.get("shot"), shots[-1] if shots else None
        lands = [n for n in sky if enter[n] is l]               # he flies in on this line: everyone, from before he lands
        if lands or (l["sees"] and not kind): kind = "all"
        if not kind:
            if i == 0 or i == len(lines) - 1 or not who: kind = "all"
            elif len(who) > 1: kind = "group"
            elif last and last[2] == who: kind = "two"
            else: kind = "close" if l.get("eyes") == "wide" or l["b"] - l["a"] < 1.6 else "single"
            if l["fast"] and kind in ("single", "close"): kind = "two"
        def picture(kind):
            if kind == "two" and not (l["to"] in now and l["to"] != who[0]): kind = "single"
            ns = now if kind == "all" else who
            if kind == "two": i0, i1 = sorted((now.index(who[0]), now.index(l["to"]))); ns = now[i0:i1 + 1]   # and whoever stands between
            ns = [n for n in ns if n in now] or now
            if len(ns) == len(now): kind = "all"
            round_ = 0.0 if kind == "all" or not who else max(-0.35, min(0.35, 0.45 * heading[who[0]]))   # a little round to the speaker's face
            return kind, ns, (single(ns[0], kind == "close", l["reach"]) if kind in ("single", "close") else group(ns, l["reach"], 0.05 if kind == "all" else 0.0, round_)), round_
        tries = [picture(k) for k in {"single": ("single", "close", "two", "all"), "close": ("close", "single", "two", "all"),
                                      "two": ("two", "all"), "group": ("group", "all"), "all": ("all",)}[kind]]
        kind, ns, f, round_ = min(tries, key=lambda c: loose(c[2], c[1], l["a"], l["b"]))   # the first with nobody's loose hand in it
        t0 = 0.0 if not shots else ep.on_frame(l["a"] - 0.1)    # just before her first sound; heads turn to her after it
        if lands and shots: t0 = max(ep.on_frame(land(lands[0]) - 1.3), shots[-1][0] + 1.0)   # in time to see him come down
                                                              # (LAG: a head still turning across a cut looks like a jump)
        if last and last[2] == ns and last[4] == l["sees"] and (len(ns) > 1 or not l["reach"]):   # the same picture: no cut,
            if len(ns) > 1 and l["reach"]:                    # but it takes in this line's gesture too (a later line's
                last[5] += l["reach"]; last[3] = group(ns, last[5], 0.05 if len(ns) == len(now) else 0.0, last[6])   # hands went out of it)
            continue
        if last and t0 - last[0] < 1.0:                       # too soon to cut again: the shot before takes these people in
            both = sorted(set(last[2]) | set(ns), key=row.index)
            shots[-1] = [last[0], last[1], both, group(both, last[5] + l["reach"]), last[4] | l["sees"], last[5] + l["reach"], 0.0]; continue
        shots.append([t0, f"{len(shots) + 1:02d}_{'_'.join(ns) if len(ns) < 3 else 'all'}_{kind}", ns, f, l["sees"], list(l["reach"]), round_])
    ends = [s[0] for s in shots[1:]] + [1e9]
    print("STAGED shots:", ", ".join(f"{s[0]:.1f} {s[1]}" for s in shots))
    def shot_name(t): return next(s[1] for s, e in zip(shots, ends) if t < e - 1e-6)
    def shot(t):
        s, e = next((s, e) for s, e in zip(shots, ends) if t < e - 1e-6); e = min(e, ep.seconds)
        return s[3](S(t, s[0], e))
    cuts = [s[0] for s in shots[1:]]
    for l in lines:                                           # a gesture starts after the cut to its line, and is down again
        nxt = min([c for c in cuts if c > l["b"] - 0.2] or [1e9])   # before the next cut: a move a cut interrupts looks like a jump
        for ls in l["layers"].values():
            if ls: ls[0][1] += 0.4; ls[-1][2] = min(ls[-1][2] + 0.25, nxt - 0.32)
            for g in ls:
                if g[0] in COVERS: g[1], g[2] = l["b"] + 0.2, min(l["b"] + 1.3, nxt - 0.32)
    us = {l["id"]: next(s for s, e in zip(shots, ends) if l["a"] < e)[3](1.0)[0] for l in lines if l["to"] == "camera"}

    # ---- every frame ----
    def pose(t):
        heads, feet, run = {n: head(n) for n in cast}, {}, {}
        for n in cast:
            if n in sky:                                      # flies down in a long curve, levels out and lands on his spot
                t1 = land(n); t0 = t1 - 2.6; u = K.travel(t, t0, t1 - 0.45, 0.3, 0.6)   # over his spot, then straight down:
                p = sky[n].lerp(Vector((spot[n][0], spot[n][1], 0.0)), u)               # skimming in, his hands went through
                p.z = sky[n].z * (1 - K.travel(t, t0, t1, 0.3, 0.8)) ** 1.6             # the legs of whoever stood next to it
                run[n] = 1 - S(t, t1 - 1.1, t1 - 0.4)           # how much he is flying: arms ahead, body leaning into it
                h = K.turn_between(K.turn_to(sky[n], spot[n]), heading[n], S(t, t1 - 1.0, t1 - 0.1))
                R[n].location = p; R[n].rotation_euler = (1.1 * run[n], 0.0, h)
                for sx in (-1, 1): P[n][f"leg{sx}"].rotation_euler = (0.25 * run[n], 0.0, 0.0)
            elif n in enter:                                  # waits at the back, walks in, turns to the others: every turn
                t1 = enter[n]["a"] - 0.65; t0 = t1 - 1.9      # with both feet down, so a planted foot never slides
                feet[n], run[n] = K.walk_between(P[n], back[n], spot[n], t, t0, t1)
                h = K.turn_between(K.cheat(back[n], spot[n], 0.3), K.turn_to(back[n], spot[n]), S(t, t0 - 0.4, t0))
                R[n].rotation_euler.z = K.turn_between(h, heading[n], S(t, t1, t1 + 0.5))
            else: R[n].location.x, R[n].location.y = spot[n]; R[n].rotation_euler.z = heading[n]
        heads = {n: head(n) for n in cast}
        mid = [heads[n] for n in cast if here(n, t)]; mid = sum(mid, Vector()) / len(mid)
        seen = {**heads, **{x: thing_at(x, t, exact=False) for x in things}}     # whom or what a line may be said to
        shock = max([on(t, l["a"], l["b"] + 0.4) for l in lines if l.get("shock")] or [0.0])
        for n in cast:
            if n not in people_: K.dog_pose(P[n], t, bark=VO(t, n)[0]); continue
            o, w = VO(t, n); mine = [l for l in lines if n in l["who_"]]
            K.arms(P[n], t, *([("fly", run[n])] if n in sky else []),
                   *[(g, w) + ((sx,) if sx else ()) for l in mine for g, a, b, sx in l["layers"][n]
                     for w in [(0.7 if g in FAST else 1.0) * on(t, a, b, 0.6, 0.6)]],
                   *[(K.point_at(P[n], b["sx"], aim_of(b, t)), on(t, b["a"] - 0.25, b["e"], 0.5, 0.5), b["sx"])   # the hand
                     for b in beams if b["from"] == n],                                                       # that sends light
                   *[("hold_up", 0.8 * on(t, b["t0"], b["t1"] + 0.6, 0.6, 0.6), b["rsx"]) for b in beams if b["rec"] == n])   # and the one it comes to
            if n in feet: K.swing_arms(P[n], feet[n], 1.0)
            to = [Vector((mid.x, mid.y - 3.0, mid.z))]        # whom she talks to: each one in turn, after the cut to her line
            for l in mine:                                    # (looks blend as angles in gaze(): a point slid from the one
                p = us.get(l["id"]) if l["to"] == "camera" else seen.get(l["to"])      # on her left to the one on her right
                if p is not None: to.append((p, S(t, l["a"] + 0.08, l["a"] + 0.65)))   # went through her own head)
            wide = max([shock] + [on(t, l["a"], l["b"]) for l in mine if l.get("eyes") == "wide"])
            to += VO.listen(t, n, heads, mid, lag=0.35)[1:]
            to += [(thing_at(b["to"], t, exact=False), on(t, b["a"], b["t1"] + 0.3, 0.4, 0.5)) for b in beams if b["to"] in things]   # all eyes on what the light does
            K.gaze(P[n], to, t, nod=VO.nod(t, n), wide=wide)
            K.mouth(P[n], o, w); K.smile(P[n], shock < 0.5 and not any(l.get("mood") and l["a"] - 0.1 < t < l["b"] + 0.3 for l in mine))
            K.idle(P[n], t, amount=1 - run.get(n, 0.0))
        K.clear_all([P[n] for n in cast])
        for b in beams:                                       # each beam grows from its hand, holds, and draws back;
            a = K.where(P[b["from"]][f"hand{b['sx']}"])       # a thing it brings rides down on its end
            end = thing_at(b["to"], t) if b["to"] in things else aim_of(b, t)
            if b["rec"]: things[b["to"]].location = end
            g = S(t, b["a"], b["a"] + 0.5) * (1 - S(t, (b["t1"] if b["rec"] else b["e"] - 0.4), (b["t1"] + 0.4 if b["rec"] else b["e"])))
            K.place_rod(b["rod"], a, a.lerp(end, g), on=g > 0.02)

    def set_frame(f):
        t = (f - 1) / ep.fps; pose(t); loc, target, lens = shot(t); K.look(cam, loc, target, lens)
        return shot_name(t)
    ep.run(set_frame, shot_name, events={"whoosh": [round(land(n) - 0.9, 3) for n in sky],     # sounds a mix may lay in
                                         "sparkle": [round(b["a"], 3) for b in beams]})
    return ep.fps, ep.nf, set_frame, pose
