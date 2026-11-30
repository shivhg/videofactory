"""Code-made cartoon of the key scene: the bus brakes but cannot stop, time slows, Loop weaves a bridge of
light, the bus crosses. No AI video model: every shape and movement is defined here. Run headless:

  Blender -b -P tools/blender/toon_bus_bridge.py -- --out FILM.mp4            # whole film
  Blender -b -P tools/blender/toon_bus_bridge.py -- --stills DIR              # look sheet: a few frames only
  options: --scale 50 (percent of 1280x720)   --samples 16

World (metres): the road runs along +X. The river crosses it between x=-30 and x=+30. A stone bridge spans the
river with its middle missing from x=-6 to x=+6. City on the left bank, park on the right bank. The bus is 10 m
long and always travels toward +X, which is screen left to right (every camera is on the -Y side).

Two clocks: SCREEN time t (what the viewer sees) and WORLD time tau (what the bus, smoke and falling stones
obey). From 3.8 s to 9.4 s of screen time the world runs at 3% speed. Loop is the only thing on screen time.

Screen timeline, 24 fps, 15 seconds:
  0.0-2.6   A  camera travels beside the bus: 1 s at 14 m/s, then brakes on (2.5 m/s2)
  2.6-5.2   B  low camera at the broken edge: the bus slides toward it; time slows at 3.8 s, 2 m short
  5.2-9.8   C  medium view: Loop arrives 5.6 s, weaves the deck from both edges 6.2-9.0 s
  9.8-15.0  D  high view: time resumes, the bus rolls over the deck onto the far half, Loop cheers
"""
import bpy, bmesh, math, os, random, subprocess, sys, tempfile
from mathutils import Matrix, Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def opt(name, default=None):
    return argv[argv.index(name) + 1] if name in argv else default
OUT, STILLS = opt("--out"), opt("--stills")
SCALE, SAMPLES = int(opt("--scale", "100")), int(opt("--samples", "16"))
FPS, SECONDS = 24, 15
random.seed(7)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = FPS * SECONDS
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1280, 720, SCALE
F = lambda t: int(round(t * FPS)) + 1                       # screen seconds -> frame number

# ---- materials ---------------------------------------------------------------------------------------------
def mat(name, rgb, rough=0.6, emit=0.0, metal=0.0):
    m = bpy.data.materials.new(name)
    try: m.use_nodes = True
    except Exception: pass
    b = next(n for n in m.node_tree.nodes if n.bl_idname == "ShaderNodeBsdfPrincipled")
    b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = (*rgb, 1); b.inputs["Emission Strength"].default_value = emit
    m.diffuse_color = (*rgb, 1)
    return m

M = {k: mat(k, *v) if isinstance(v, tuple) and isinstance(v[0], tuple) else mat(k, v) for k, v in {
    "road": (0.075, 0.075, 0.09), "line": (0.95, 0.93, 0.80), "stone": (0.52, 0.42, 0.32), "stone2": (0.40, 0.32, 0.26),
    "water": ((0.08, 0.38, 0.75), 0.15), "grass": (0.30, 0.62, 0.22), "pave": (0.50, 0.47, 0.43),
    "bus": (1.00, 0.62, 0.00), "busroof": (0.96, 0.94, 0.88), "dark": (0.03, 0.03, 0.035), "inside": (0.10, 0.11, 0.14),
    "chrome": ((0.75, 0.76, 0.78), 0.25, 0.0, 0.9), "red": (0.85, 0.07, 0.06), "lamp": ((1.0, 0.90, 0.55), 0.3, 1.2),
    "tree": (0.13, 0.48, 0.16), "tree2": (0.22, 0.58, 0.20), "trunk": (0.33, 0.20, 0.12),
    "h1": (0.62, 0.48, 0.85), "h2": (0.35, 0.78, 0.70), "h3": (0.95, 0.52, 0.60), "h4": (0.98, 0.72, 0.42),
    "h5": (0.45, 0.65, 0.95), "roof": (0.55, 0.20, 0.16), "window": ((0.55, 0.80, 0.95), 0.1), "door": (0.30, 0.18, 0.12),
    "skin1": (0.93, 0.70, 0.55), "skin2": (0.62, 0.42, 0.30), "skin3": (0.98, 0.82, 0.68), "skin4": (0.45, 0.30, 0.22),
    "hair1": (0.10, 0.06, 0.04), "hair2": (0.45, 0.25, 0.08), "hair3": (0.85, 0.65, 0.20), "hair4": (0.55, 0.12, 0.08),
    "suit": (0.26, 0.08, 0.52), "gold": ((0.95, 0.68, 0.12), 0.3, 0.0, 0.8), "amber": ((1.0, 0.70, 0.10), 0.2, 0.6),
    "teal": ((0.02, 0.80, 0.70), 0.3, 0.9), "deck": ((0.02, 0.72, 0.66), 0.3, 0.9), "deckgold": ((1.0, 0.62, 0.05), 0.3, 1.4),
    "beam": ((0.10, 0.95, 0.85), 0.3, 2.2), "smoke": (0.92, 0.92, 0.95), "white": (0.95, 0.95, 0.95),
    "c1": (0.90, 0.25, 0.25), "c2": (0.20, 0.55, 0.90), "c3": (0.95, 0.80, 0.20), "c4": (0.30, 0.75, 0.40), "c5": (0.95, 0.50, 0.75),
    "jeans": (0.18, 0.25, 0.50), "cloud": ((1.0, 1.0, 1.0), 0.9, 0.15),
}.items()}

# ---- shape helpers: real dimensions in the mesh, so bevels stay even -----------------------------------------
def finish(bm, name, m, loc, parent, bevel, smooth=False):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    if smooth:
        for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    o.location = loc; me.materials.append(M[m])
    if parent: o.parent = parent
    if bevel:
        b = o.modifiers.new("bevel", "BEVEL"); b.width = bevel; b.segments = 3
    return o

def box(name, size, loc, m, parent=None, bevel=0.0, origin=(0, 0, 0)):
    """origin shifts the mesh inside the object, e.g. (0,0,-0.5) hangs the box below its origin."""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector(((v.co.x + origin[0]) * size[0], (v.co.y + origin[1]) * size[1], (v.co.z + origin[2]) * size[2]))
    return finish(bm, name, m, loc, parent, bevel)

def ball(name, r, loc, m, parent=None, squash=(1, 1, 1)):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=r)
    for v in bm.verts: v.co = Vector((v.co.x * squash[0], v.co.y * squash[1], v.co.z * squash[2]))
    return finish(bm, name, m, loc, parent, 0, smooth=True)

def tube(name, r, depth, loc, m, parent=None, axis="Z", seg=24):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=depth)
    if axis == "Y": bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi / 2, 3, "X"))
    if axis == "X": bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi / 2, 3, "Y"))
    return finish(bm, name, m, loc, parent, 0, smooth=True)

def empty(name, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None); sc.collection.objects.link(o); o.location = loc
    if parent: o.parent = parent
    return o

def key(o, t, **kw):
    for k, v in kw.items():
        setattr(o, k, v); o.keyframe_insert(k, frame=F(t))

# ---- the place ---------------------------------------------------------------------------------------------
GAP = 6.0
box("water", (500, 500, 0.2), (0, 0, -5.5), "water")
box("left_bank", (220, 500, 7), (-140, 0, -3.6), "pave")
box("right_bank", (220, 500, 7), (140, 0, -3.6), "grass")
box("road_left", (220, 9, 0.2), (-140, 0, 0.0), "road")
box("road_right", (220, 9, 0.2), (140, 0, 0.0), "road")
for sx in (-1, 1):
    a, b = (-30, -GAP) if sx < 0 else (GAP, 30)
    cx, L = (a + b) / 2, b - a
    box(f"deck{sx}", (L, 9, 1.0), (cx, 0, -0.4), "stone", bevel=0.08)
    box(f"deckroad{sx}", (L, 7, 0.1), (cx, 0, 0.11), "road")
    for y in (-4.6, 4.6):
        box(f"wall{sx}{y}", (L, 0.45, 0.9), (cx, y, 0.55), "stone2", bevel=0.06)
        for k in range(int(L // 6)):                                   # lamp posts on the far wall only
            if y > 0:
                px = a + 3 + k * 6
                tube(f"post{sx}{k}", 0.09, 3.2, (px, y, 2.6), "dark"); ball(f"bulb{sx}{k}", 0.28, (px, y, 4.3), "lamp")
    for px in (a + 6, b - 7) if sx < 0 else (a + 7, b - 6):            # piers
        box(f"pier{sx}{px}", (3.5, 9.4, 5.6), (px, 0, -3.6), "stone2", bevel=0.15)
    edge = -GAP if sx < 0 else GAP                                    # broken edge: jagged stones
    for k in range(14):
        s = random.uniform(0.35, 0.95)
        box(f"jag{sx}{k}", (s, s * 1.1, s * 0.8), (edge - sx * random.uniform(-0.25, 0.5), random.uniform(-4.2, 4.2),
            random.uniform(-0.7, 0.05)), random.choice(("stone", "stone2")), bevel=0.05).rotation_euler = (
            random.uniform(-0.5, 0.5), random.uniform(-0.5, 0.5), random.uniform(0, 3))
for i in range(-248, 250, 8):                                          # centre line dashes, none over the gap
    if not (-GAP - 0.5 < i < GAP + 0.5) and not (-GAP - 0.5 < i + 3 < GAP + 0.5):
        box(f"dash{i}", (3, 0.25, 0.03), (i + 1.5, 0, 0.17), "line")
for side, y0, back in ((1, 13.5, 1), (-1, -30.0, 0)):                  # houses: far side of the street, and far behind camera
    if not back: continue
    for k, x in enumerate(range(-240, -40, 13)):
        h, w = 8 + (k * 37 % 6), 11
        col = ("h1", "h2", "h3", "h4", "h5")[k % 5]
        box(f"house{k}", (w, 10, h), (x, y0, h / 2), col, bevel=0.15)
        box(f"roof{k}", (w + 0.8, 10.8, 0.7), (x, y0, h + 0.35), "roof", bevel=0.1)
        box(f"hdoor{k}", (1.6, 0.2, 2.6), (x - 2.5, y0 - 5.05, 1.3), "door")
        for wy in range(1, int(h // 3)):
            for wx in (-3, 0.5, 3.6):
                box(f"win{k}{wy}{wx}", (1.7, 0.15, 1.5), (x + wx, y0 - 5.05, 1.2 + wy * 2.9), "window", bevel=0.04)
for k in range(26):                                                    # park trees, far side of the right bank
    x, y = 36 + k * 8 + random.uniform(-2, 2), random.uniform(10, 34)
    hgt = random.uniform(3.2, 5.0)
    tube(f"trunk{k}", 0.45, hgt, (x, y, hgt / 2), "trunk")
    for j in range(3):
        ball(f"leaf{k}{j}", random.uniform(2.2, 3.2), (x + random.uniform(-1.2, 1.2), y + random.uniform(-1.2, 1.2),
             hgt + 1.2 + j * 0.9), ("tree", "tree2")[(k + j) % 2])
for k in range(9):                                                     # clouds
    cx, cz = -160 + k * 45 + random.uniform(-8, 8), random.uniform(38, 55)
    for j in range(4):
        ball(f"cloud{k}{j}", random.uniform(5, 8), (cx + j * 6, 150, cz + random.uniform(-1.5, 1.5)), "cloud", squash=(1.3, 1, 0.6))

# ---- people: one simple blocky figure builder ----------------------------------------------------------------
def person(name, loc, shirt, skin, hair, scale=1.0, parent=None, hero=False):
    """A blocky figure about 1.75*scale m tall, feet at the origin, facing -Y. Returns (root, parts)."""
    root = empty(name, loc, parent); root.scale = (scale,) * 3
    legs = "suit" if hero else "jeans"
    P = {}
    for sx in (-1, 1):
        P[f"leg{sx}"] = box(f"{name}_leg{sx}", (0.26, 0.28, 0.80), (sx * 0.16, 0, 0.82), legs, root, 0.05, origin=(0, 0, -0.5))
        box(f"{name}_boot{sx}", (0.28, 0.36, 0.20), (0, -0.04, -0.72), "gold" if hero else "dark", P[f"leg{sx}"], 0.05)
        arm = box(f"{name}_arm{sx}", (0.20, 0.22, 0.66), (sx * 0.42, 0, 1.44), shirt, root, 0.05, origin=(0, 0, -0.5))
        box(f"{name}_hand{sx}", (0.19, 0.20, 0.16), (0, 0, -0.72), skin, arm, 0.05)
        if hero: box(f"{name}_guard{sx}", (0.24, 0.26, 0.24), (0, 0, -0.50), "gold", arm, 0.04)
        P[f"arm{sx}"] = arm
    box(f"{name}_torso", (0.60, 0.34, 0.68), (0, 0, 1.14), shirt, root, 0.07)
    head = box(f"{name}_head", (0.50, 0.46, 0.46), (0, 0, 1.74), skin, root, 0.12)
    box(f"{name}_hair", (0.54, 0.50, 0.20), (0, 0.02, 0.20), hair, head, 0.08)
    box(f"{name}_hairback", (0.54, 0.14, 0.34), (0, 0.20, 0.04), hair, head, 0.05)
    for sx in (-1, 1): box(f"{name}_eye{sx}", (0.07, 0.03, 0.09), (sx * 0.11, -0.235, 0.02), "dark", head)
    box(f"{name}_mouth", (0.16, 0.03, 0.04), (0, -0.235, -0.12), "dark", head)
    P["head"] = head
    if hero:
        box(f"{name}_belt", (0.62, 0.36, 0.10), (0, 0, 0.84), "gold", root, 0.03)
        for sx in (-1, 1): box(f"{name}_pad{sx}", (0.26, 0.38, 0.14), (sx * 0.40, 0, 1.50), "gold", root, 0.05)
        e = box(f"{name}_emblem", (0.22, 0.03, 0.22), (0, -0.18, 1.18), "teal", root); e.rotation_euler = (0, math.pi / 4, 0)
        box(f"{name}_emblem2", (0.10, 0.04, 0.10), (0, -0.185, 1.18), "suit", root).rotation_euler = (0, math.pi / 4, 0)
        box(f"{name}_goggle_band", (0.54, 0.50, 0.11), (0, 0.0, 0.05), "gold", head, 0.03)
        for sx in (-1, 1): box(f"{name}_lens{sx}", (0.19, 0.06, 0.14), (sx * 0.12, -0.24, 0.05), "amber", head, 0.03)
    return root, P

# ---- the bus (origin at its centre on the road; front toward +X) ---------------------------------------------
bus = empty("bus")
body = empty("bus_body", (0, 0, 0), bus)                              # the body rocks; the wheels do not
box("b_lower", (10.0, 2.5, 1.35), (0, 0, 1.33), "bus", body, 0.12)
box("b_roof", (10.0, 2.5, 0.30), (0, 0, 3.15), "bus", body, 0.10)
box("b_rooftop", (9.4, 2.1, 0.12), (0, 0, 3.33), "busroof", body, 0.05)
box("b_inside_wall", (9.7, 0.3, 1.1), (0, 0.95, 2.45), "inside", body)
box("b_inside_floor", (9.7, 2.2, 0.1), (0, 0, 2.02), "inside", body)
for k, x in enumerate((-4.92, -3.3, -1.65, 0.0, 1.65, 3.3, 4.92)):     # window pillars, both sides
    box(f"b_pillar{k}", (0.22 if abs(x) < 4.9 else 0.16, 2.5, 1.0), (x, 0, 2.5), "bus", body, 0.03)
box("b_hood", (1.7, 2.3, 1.15), (5.75, 0, 1.25), "bus", body, 0.15)
box("b_grille", (0.1, 1.5, 0.6), (6.62, 0, 1.25), "dark", body)
box("b_bumper", (0.25, 2.5, 0.28), (6.62, 0, 0.72), "chrome", body, 0.05)
box("b_rear_bumper", (0.25, 2.5, 0.28), (-5.05, 0, 0.72), "chrome", body, 0.05)
for sy in (-1, 1):
    ball(f"b_light{sy}", 0.2, (6.6, sy * 0.85, 1.55), "lamp", body)
    box(f"b_stripe{sy}", (10.04, 0.04, 0.12), (0, sy * 1.26, 1.72), "dark", body)
    box(f"b_stripe2{sy}", (10.04, 0.04, 0.08), (0, sy * 1.26, 1.05), "dark", body)
box("b_door", (1.0, 0.05, 2.0), (3.95, -1.27, 1.75), "dark", body)
box("b_stop", (0.06, 0.5, 0.5), (2.9, -1.45, 2.0), "red", body, 0.1)
kids = []
skins, hairs, shirts = ("skin1", "skin2", "skin3", "skin4"), ("hair1", "hair2", "hair3", "hair4"), ("c1", "c2", "c3", "c4", "c5")
for k, x in enumerate((-4.1, -2.5, -0.8, 0.85, 2.5)):                 # children at the windows, camera side
    kid, parts = person(f"kid{k}", (x, -0.80, 1.05), shirts[k % 5], skins[k % 4], hairs[(k + 1) % 4], 0.78, body)
    kids.append((kid, parts))
drv, _ = person("driver", (4.3, 0.55, 1.05), "c2", "skin1", "hair2", 0.85, body); drv.rotation_euler = (0, 0, -math.pi / 2)
wheels = []
for x in (-3.3, 4.4):
    for y in (-1.22, 1.22):
        w = tube(f"wheel{x}{y}", 0.62, 0.45, (x, y, 0.62), "dark", bus, axis="Y")
        tube(f"hub{x}{y}", 0.30, 0.50, (0, 0, 0), "chrome", w, axis="Y", seg=12)
        for a in range(4):                                             # bolts, so the spin can be seen
            box(f"bolt{x}{y}{a}", (0.12, 0.52, 0.12), (0.40 * math.cos(a * math.pi / 2), 0, 0.40 * math.sin(a * math.pi / 2)), "busroof", w)
        wheels.append(w)

# ---- motion: real physics on the world clock, then mapped to the screen clock --------------------------------
V0, A_BRAKE, T_BRAKE_ON = 14.0, 2.5, 1.0
T_SLOW, T_SLOW_FULL, T_FAST, T_FAST_FULL, SLOW = 3.8, 4.2, 9.4, 9.8, 0.03
FRONT = 6.75                                                           # centre to front bumper
X_AT_SLOW = -GAP - 2.0 - FRONT
d_brake = V0 * (T_SLOW - T_BRAKE_ON) - 0.5 * A_BRAKE * (T_SLOW - T_BRAKE_ON) ** 2
X0 = X_AT_SLOW - d_brake - V0 * T_BRAKE_ON

def time_scale(t):
    if t < T_SLOW: return 1.0
    if t < T_SLOW_FULL: return 1.0 + (SLOW - 1.0) * (t - T_SLOW) / (T_SLOW_FULL - T_SLOW)
    if t < T_FAST: return SLOW
    if t < T_FAST_FULL: return SLOW + (1.0 - SLOW) * (t - T_FAST) / (T_FAST_FULL - T_FAST)
    return 1.0

NF, SUB = sc.frame_end, 20
xs, vs, taus, locked = [], [], [], []
x, v, tau, dt = X0, V0, 0.0, 1.0 / FPS / SUB
for f in range(1, NF + 1):
    xs.append(x); vs.append(v); taus.append(tau)
    t0 = (f - 1) / FPS
    braking = T_BRAKE_ON <= t0 < T_FAST_FULL                           # brakes on until time resumes, then the driver lets it roll
    locked.append(braking)
    for k in range(SUB):
        s = time_scale(t0 + k * dt)
        if braking: v = max(v - A_BRAKE * s * dt, 0.0)
        elif t0 >= T_FAST_FULL: v = min(v + 1.5 * s * dt, 9.0)         # gentle acceleration across the deck
        x += v * s * dt; tau += s * dt
spin = 0.0
for i, f in enumerate(range(1, NF + 1)):
    bus.location = (xs[i], -1.8, 0.1); bus.keyframe_insert("location", frame=f)
    if i and not locked[i]: spin += (xs[i] - xs[i - 1]) / 0.62         # locked wheels slide, free wheels roll
    for w in wheels:
        w.rotation_euler = (0, spin, 0); w.keyframe_insert("rotation_euler", frame=f)
    pitch = 0.035 if locked[i] and vs[i] > 0.3 else 0.0                # nose dips under braking
    bob = 0.025 * math.sin(taus[i] * 11.0) * min(vs[i] / 8.0, 1.0)
    body.rotation_euler = (0, pitch, 0); body.location = (0, 0, bob)
    body.keyframe_insert("rotation_euler", frame=f); body.keyframe_insert("location", frame=f)
    for k, (kid, parts) in enumerate(kids):                           # children: arms up in panic, then waving
        scared = taus[i] > 0.6 and (f - 1) / FPS < T_FAST_FULL
        ph = taus[i] * 9.0 + k * 1.7 if scared else ((f - 1) / FPS) * 7.0 + k * 1.3
        for sx in (-1, 1):
            a = parts[f"arm{sx}"]
            a.rotation_euler = (0, sx * (2.6 + 0.35 * math.sin(ph + sx)), 0) if (scared or (f - 1) / FPS > T_FAST_FULL + 0.6) else (0, 0, 0)
            a.keyframe_insert("rotation_euler", frame=f)
        kid.location.z = 1.05 + (0.05 * abs(math.sin(ph)) if scared else 0.0); kid.keyframe_insert("location", frame=f)
bus_x = lambda t: xs[min(F(t) - 1, NF - 1)]
tau_at = lambda t: taus[min(F(t) - 1, NF - 1)]

# smoke from the locked rear tyres and stones falling off the broken edge: both obey the world clock
def keyed_by_world_clock(obj, state):
    for i, f in enumerate(range(1, NF + 1)):
        loc, scl = state(taus[i])
        obj.location = loc; obj.scale = (scl,) * 3
        obj.keyframe_insert("location", frame=f); obj.keyframe_insert("scale", frame=f)

tau_brake, tau_end_brake = T_BRAKE_ON, tau_at(T_FAST_FULL)
n_puff = 34
for k in range(n_puff):
    born = tau_brake + k * (tau_at(T_SLOW_FULL) + 0.12 - tau_brake) / n_puff
    i0 = min(range(NF), key=lambda i: abs(taus[i] - born))
    px, py, drift = xs[i0] - 3.3 + random.uniform(-0.3, 0.3), -1.8 + random.choice((-1.22, 1.22)), random.uniform(0.3, 0.9)
    size = random.uniform(0.9, 1.5)
    def state(tw, born=born, px=px, py=py, drift=drift, size=size):
        age = tw - born
        if age < 0: return (px, py, 0.3), 0.0
        grow = min(age / 0.5, 1.0)
        fade = max(1.0 - max(age - 1.6, 0) / 1.2, 0.0)
        return (px - 0.6 * age, py + 0.2 * age, 0.5 + drift * age), size * grow * fade
    keyed_by_world_clock(ball(f"puff{k}", 0.6, (0, 0, 0), "smoke", squash=(1.1, 1, 0.85)), state)
for k in range(9):
    born = tau_at(3.0) + k * 0.06
    sx, sy, s = -GAP + random.uniform(0.1, 0.6), random.uniform(-3.8, 0.5), random.uniform(0.3, 0.6)
    def state(tw, born=born, sx=sx, sy=sy, s=s):
        age = max(tw - born, 0.0)
        z = -0.2 - 0.5 * 9.81 * age * age
        return (sx + 0.8 * age, sy, max(z, -5.2)), 1.0 if z > -5.2 else 0.0
    st = box(f"stone_fall{k}", (s, s, s * 0.8), (0, 0, 0), "stone2", bevel=0.05)
    keyed_by_world_clock(st, state)
    for i, f in enumerate(range(1, NF + 1)):
        st.rotation_euler = (taus[i] * 3 + k, taus[i] * 2, k); st.keyframe_insert("rotation_euler", frame=f)

# ---- Loop: the only thing that moves at normal speed while time is slow --------------------------------------
HOVER = (0.0, -1.8, 4.6)
loop, LP = person("loop", (-40, -1.8, 30), "suit", "skin1", "hair1", 1.25, hero=True)
key(loop, 0.0, location=(-46, -1.8, 34), rotation_euler=(0, 1.15, 0))
key(loop, 4.3, location=(-46, -1.8, 34), rotation_euler=(0, 1.15, 0))
key(loop, 5.2, location=(-12, -1.8, 9.5), rotation_euler=(0, 1.15, 0))
key(loop, 5.7, location=(-1.5, -1.8, 5.2), rotation_euler=(0, 0.5, 0))
key(loop, 6.0, location=HOVER, rotation_euler=(0, 0, 0))
for t in [6.0 + 0.25 * k for k in range(37)]:                          # gentle hover bob until the end
    key(loop, t, location=(HOVER[0], HOVER[1], HOVER[2] + 0.12 * math.sin((t - 6.0) * 2.6)))
for sx in (-1, 1):
    a = LP[f"arm{sx}"]
    key(a, 4.3, rotation_euler=(-2.9, 0, 0)); key(a, 5.4, rotation_euler=(-2.9, 0, 0))     # arms forward while flying
    key(a, 6.0, rotation_euler=(0, sx * 0.25, 0))
    key(a, 6.25, rotation_euler=(0.35, sx * 0.75, 0)); key(a, 9.0, rotation_euler=(0.35, sx * 0.75, 0))   # palms out and down to weave
    key(a, 9.5, rotation_euler=(0, sx * 0.2, 0)); key(a, 10.6, rotation_euler=(0, sx * 0.2, 0))
    if sx > 0:                                                         # one fist in the air when the bus is across
        key(a, 11.2, rotation_euler=(0, 2.9, 0)); key(a, 15.0, rotation_euler=(0, 2.9, 0))
for sx in (-1, 1):                                                     # legs trail behind while flying
    l = LP[f"leg{sx}"]
    key(l, 4.3, rotation_euler=(0.25, 0, 0)); key(l, 5.6, rotation_euler=(0.25, 0, 0)); key(l, 6.1, rotation_euler=(0, 0, sx * -0.06))

# ---- the bridge of light: two halves grow from the broken edges and meet in the middle -----------------------
T_W0, T_W1 = 6.3, 9.0
for sx in (-1, 1):
    g = empty(f"light{sx}", (sx * GAP, 0, 0.0))
    box(f"light_slab{sx}", (GAP + 0.02, 8.6, 0.42), (0, 0, -0.10), "deck", g, 0.04, origin=(-sx * 0.5, 0, 0))
    for j, y in enumerate((-3.6, -2.4, -1.2, 0, 1.2, 2.4, 3.6)):
        box(f"light_line{sx}{j}", (GAP + 0.02, 0.16, 0.06), (0, y, 0.13), "deckgold", g, origin=(-sx * 0.5, 0, 0))
    for j in range(6):                                                 # cross strands: the weave
        box(f"light_cross{sx}{j}", (0.16, 8.6, 0.06), (-sx * (0.5 + j), 0, 0.14), "deckgold", g)
    key(g, 0.0, scale=(0.0001,) * 3); key(g, T_W0 - 0.05, scale=(0.0001,) * 3); key(g, T_W0, scale=(0.0001, 1, 1)); key(g, T_W1, scale=(1, 1, 1))
    hand = Vector(HOVER) + Vector((sx * 0.95, -0.15, 0.95))            # beam from each palm to the growing tip
    bm_len = (hand - Vector((sx * 2.5, -1.8, 0.1))).length
    beam = box(f"beam{sx}", (0.30, 0.30, bm_len), tuple(hand), "beam", origin=(0, 0, -0.5))
    for t in [T_W0 - 0.3, T_W0] + [T_W0 + (T_W1 - T_W0) * k / 12 for k in range(1, 13)] + [T_W1 + 0.3]:
        u = min(max((t - T_W0) / (T_W1 - T_W0), 0.0), 1.0)
        tip = Vector((sx * GAP * (1 - u) + sx * 0.2, -1.8, 0.15))
        d = tip - hand
        beam.rotation_euler = Vector((0, 0, -1)).rotation_difference(d.normalized()).to_euler()
        on = T_W0 - 0.05 <= t <= T_W1 + 0.05
        beam.scale = (1 if on else 0.0001, 1 if on else 0.0001, d.length / bm_len if on else 0.0001)
        beam.keyframe_insert("rotation_euler", frame=F(t)); beam.keyframe_insert("scale", frame=F(t))
bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.035, major_segments=64, minor_segments=8,
                                 location=(bus_x(T_SLOW) + FRONT, -1.8, 1.6), rotation=(0, math.pi / 2, 0))   # a ripple when time slows
ring = bpy.context.object; ring.name = "time_ring"; ring.data.materials.append(M["beam"])
key(ring, 0.0, scale=(0.0001,) * 3); key(ring, T_SLOW, scale=(0.0001,) * 3)
key(ring, T_SLOW + 0.5, scale=(7, 7, 7)); key(ring, T_SLOW + 1.1, scale=(22, 22, 22)); key(ring, T_SLOW + 1.2, scale=(0.0001,) * 3)

# ---- bystanders on the park bank (they stand still; on the world clock they would barely move anyway) ---------
for k in range(7):
    p, parts = person(f"by{k}", (33 + k * 2.2, -7.5 - (k % 3) * 1.6, 0.1), shirts[k % 5], skins[(k + 2) % 4], hairs[k % 4], 1.0)
    p.rotation_euler = (0, 0, math.pi / 2 + 0.4)
    for sx in (-1, 1):
        a = parts[f"arm{sx}"]
        key(a, 0.0, rotation_euler=(0, 0, 0)); key(a, 10.4, rotation_euler=(0, 0, 0))
        for j in range(12): key(a, 10.8 + j * 0.35, rotation_euler=(0, sx * (2.5 + 0.4 * (j % 2)), 0))

# ---- cameras -------------------------------------------------------------------------------------------------
def camera(name, lens):
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.clip_end = 3000
    c = bpy.data.objects.new(name, cd); sc.collection.objects.link(c); return c

def aim(c, loc, look_at, t):
    c.location = loc; c.rotation_euler = (Vector(look_at) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    c.keyframe_insert("location", frame=F(t)); c.keyframe_insert("rotation_euler", frame=F(t))

T_B, T_C, T_D = 2.6, 5.2, 9.8
camA = camera("A_beside_bus", 32)
for f in range(1, F(T_B) + 2):
    t = (f - 1) / FPS; bx = xs[f - 1]
    aim(camA, (bx + 3.0 - 1.2 * t, -15 + 0.8 * t, 2.2), (bx + 1.0, -1.8, 1.9), t)
camB = camera("B_low_at_edge", 30)
for f in range(F(T_B), F(T_C) + 2):
    t = (f - 1) / FPS; u = (t - T_B) / (T_C - T_B)
    aim(camB, (-GAP + 7.5 - 2.0 * u, -7.5 + 1.0 * u, 1.1 + 0.6 * u), (xs[f - 1] + FRONT * 0.5, -1.6, 1.9), t)
camC = camera("C_weave", 30)
for f in range(F(T_C), F(T_D) + 2):
    t = (f - 1) / FPS; u = (t - T_C) / (T_D - T_C)
    aim(camC, (2.5 - 4.0 * u, -21 + 2.0 * u, 2.6 + 1.0 * u), (-3.2 + 2.2 * u, -1.8, 3.5), t)
camD = camera("D_high", 34)
for f in range(F(T_D), NF + 1):
    t = (f - 1) / FPS; u = (t - T_D) / (SECONDS - T_D)
    aim(camD, (-6 + 9 * u, -34 + 4 * u, 17 - 5 * u), (xs[f - 1] * 0.55 + 2, -1.0, 1.5), t)
for cam, t in ((camA, 0.0), (camB, T_B), (camC, T_C), (camD, T_D)):
    m = sc.timeline_markers.new(cam.name, frame=F(t)); m.camera = cam
sc.camera = camA
for o in bpy.data.objects:                                             # per-frame keys must not ease between frames
    if o.animation_data and o.animation_data.action:
        try:
            for fc in o.animation_data.action.fcurves:
                for kp in fc.keyframe_points: kp.interpolation = "LINEAR" if o.name.startswith(("bus", "wheel", "puff", "stone_fall", "A_", "B_", "C_", "D_", "kid")) else kp.interpolation
        except Exception:
            pass

# ---- light and render ----------------------------------------------------------------------------------------
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); sc.collection.objects.link(sun)
sun.data.energy = 3.4; sun.data.angle = math.radians(3); sun.rotation_euler = (math.radians(52), math.radians(8), math.radians(-38))
w = bpy.data.worlds.new("sky"); sc.world = w
try: w.use_nodes = True
except Exception: pass
nt = w.node_tree
bg = next(n for n in nt.nodes if n.bl_idname == "ShaderNodeBackground")
bg.inputs[0].default_value = (0.36, 0.62, 1.0, 1); bg.inputs[1].default_value = 0.42          # what lights the scene
seen = nt.nodes.new("ShaderNodeBackground"); seen.inputs[0].default_value = (0.20, 0.52, 1.0, 1); seen.inputs[1].default_value = 1.0   # what the camera sees
path = nt.nodes.new("ShaderNodeLightPath"); mix = nt.nodes.new("ShaderNodeMixShader")
outn = next(n for n in nt.nodes if n.bl_idname == "ShaderNodeOutputWorld")
nt.links.new(path.outputs["Is Camera Ray"], mix.inputs[0]); nt.links.new(bg.outputs[0], mix.inputs[1])
nt.links.new(seen.outputs[0], mix.inputs[2]); nt.links.new(mix.outputs[0], outn.inputs["Surface"])
sc.render.engine = "BLENDER_EEVEE"
sc.eevee.taa_render_samples = SAMPLES
for name, val in (("use_shadows", True), ("use_raytracing", False)):
    try: setattr(sc.eevee, name, val)
    except Exception: pass
try:
    sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"
except Exception as e: print("view transform not set:", e)
print("colour view:", sc.view_settings.view_transform, "| look:", sc.view_settings.look)
sc.render.image_settings.file_format = "PNG"

def print_plan():
    for t in (0, 1, 2.6, 3.8, 5.2, 6.3, 9.0, 9.8, 12, 14.9):
        print("  t=%4.1fs  world clock %5.2fs  bus bumper x=%7.2f  speed %5.2f m/s" % (t, tau_at(t), bus_x(t) + FRONT, vs[F(t) - 1]))

if STILLS:
    os.makedirs(STILLS, exist_ok=True)
    for t in (0.6, 2.0, 3.3, 4.6, 5.8, 7.4, 9.2, 10.6, 12.4, 14.4):
        sc.frame_set(F(t)); sc.render.filepath = os.path.join(STILLS, "t%05.1f.png" % t)
        for mk in sorted(sc.timeline_markers, key=lambda m: m.frame):
            if mk.frame <= F(t): sc.camera = mk.camera
        bpy.ops.render.render(write_still=True)
    print("stills written:", STILLS); print_plan()
elif OUT:
    frames = tempfile.mkdtemp(prefix="toon_frames_")
    sc.render.filepath = os.path.join(frames, "f_")
    bpy.ops.render.render(animation=True)
    subprocess.run(["/opt/homebrew/bin/ffmpeg", "-loglevel", "error", "-y", "-framerate", str(FPS), "-start_number", "1",
                    "-i", os.path.join(frames, "f_%04d.png"), "-c:v", "libx264", "-crf", "15", "-pix_fmt", "yuv420p", OUT], check=True)
    print("film written:", OUT); print_plan()
