"""Grey-box blockout of the key scene: the bus brakes but cannot stop, reaches the broken edge, time slows,
the hero flies in and a deck grows across the gap, time resumes and the bus drives over. Run headless:

    /Applications/Blender.app/Contents/MacOS/Blender -b -P tools/blender/blockout_brake_weave_cross.py -- OUTPUT.mp4

World (metres): the road runs along +X. The river crosses it between x=-30 and x=+30. A stone bridge spans
the river with its middle missing from x=-6 to x=+6. City on the left bank, park on the right bank. The bus is
10 m long and always travels toward +X (screen left to right; every camera is on the -Y side).

Screen timeline, 24 fps, 14 seconds:
  0.0-2.6   camera A travels beside the bus: 1 s at 14 m/s, then brakes on (2.5 m/s2), still fast
  2.6-9.8   camera B, fixed wide side view: the bus slides in toward the broken edge;
            at 3.8 s time slows to 3% (bus 2 m short of the edge, still doing 7 m/s in real time);
            the hero arrives at 5.6 s; the deck grows from both edges 6.2-9.0 s; time resumes 9.4-9.8 s
  9.8-14.0  camera C, fixed high view: the bus rolls over the deck at 7 m/s and onto the far half
"""
import bpy, math, os, subprocess, sys, tempfile
from mathutils import Vector

out = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "/tmp/blockout.mp4"
FPS, SECONDS = 24, 14
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = FPS * SECONDS
sc.render.resolution_x, sc.render.resolution_y = 1280, 720


def mat(name, rgb):
    m = bpy.data.materials.new(name); m.diffuse_color = (*rgb, 1); return m


M = {k: mat(k, v) for k, v in {
    "road": (0.30, 0.30, 0.33), "stone": (0.72, 0.62, 0.52), "water": (0.20, 0.45, 0.80),
    "grass": (0.40, 0.70, 0.35), "pave": (0.78, 0.74, 0.70), "bus": (1.00, 0.72, 0.00),
    "dark": (0.08, 0.08, 0.08), "glass": (0.35, 0.50, 0.60), "tree": (0.20, 0.55, 0.25),
    "trunk": (0.45, 0.30, 0.20), "hero": (0.45, 0.20, 0.70), "line": (0.95, 0.95, 0.90),
    "deck": (0.10, 0.90, 0.80),
    "h1": (0.75, 0.65, 0.90), "h2": (0.55, 0.85, 0.78), "h3": (0.95, 0.70, 0.75), "h4": (0.98, 0.80, 0.65),
}.items()}


def box(name, size, loc, m, parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object; o.name = name; o.scale = size; o.data.materials.append(M[m])
    if parent: o.parent = parent
    return o


def cyl(name, r, depth, loc, m, rot=(0, 0, 0), parent=None):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=depth, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; o.data.materials.append(M[m])
    if parent: o.parent = parent
    return o


# ---- the place -------------------------------------------------------------------------------
box("water", (400, 400, 0.2), (0, 0, -5), "water")
box("left_bank", (170, 400, 6), (-115, 0, -3.1), "pave")          # city bank, top at z = -0.1
box("right_bank", (170, 400, 6), (115, 0, -3.1), "grass")         # park bank
box("road_left", (170, 9, 0.2), (-115, 0, 0.0), "road")
box("road_right", (170, 9, 0.2), (115, 0, 0.0), "road")
for a, b in ((-30, -6), (6, 30)):                                  # the two halves of the bridge
    box(f"deck_{a}", (b - a, 9, 1.0), ((a + b) / 2, 0, -0.4), "stone")
    box(f"deck_road_{a}", (b - a, 7, 0.1), ((a + b) / 2, 0, 0.11), "road")
    for y in (-4.6, 4.6):
        box(f"wall_{a}_{y}", (b - a, 0.4, 0.9), ((a + b) / 2, y, 0.55), "stone")
    box(f"pier_{a}", (4, 9, 5), ((a + b) / 2, 0, -3.2), "stone")
for i in range(-190, 190, 8):                                      # centre line dashes, none over the gap
    if not (-6 < i < 6) and not (-6 < i + 3 < 6):
        box(f"dash_{i}", (3, 0.25, 0.02), (i + 1.5, 0, 0.17), "line")
cols = ["h1", "h2", "h3", "h4"]
for k, x in enumerate(range(-190, -36, 14)):                       # houses on the far side of the street
    h = 9 + (k * 37 % 5)
    box(f"house_{k}", (12, 10, h), (x, 13, h / 2), cols[k % 4])
for k, x in enumerate(range(40, 190, 13)):                         # park trees on the far side
    y = 12 + (k * 53 % 9)
    cyl(f"trunk_{k}", 0.5, 4, (x, y, 2), "trunk")
    bpy.ops.mesh.primitive_uv_sphere_add(radius=3.2, location=(x, y, 6)); bpy.context.object.data.materials.append(M["tree"])

# ---- the bus (origin at its centre on the road; front toward +X) -------------------------------
bus = bpy.data.objects.new("bus", None); sc.collection.objects.link(bus)
box("bus_body", (10, 2.5, 2.4), (0, 0, 1.9), "bus", bus)
box("bus_hood", (1.6, 2.3, 1.2), (5.6, 0, 1.3), "bus", bus)
box("bus_windows", (7.5, 2.55, 0.8), (-0.6, 0, 2.5), "glass", bus)
box("bus_stripe", (10.02, 2.56, 0.12), (0, 0, 1.6), "dark", bus)
for x in (-3.2, 4.2):
    for y in (-1.25, 1.25):
        cyl(f"wheel_{x}_{y}", 0.55, 0.4, (x, y, 0.65), "dark", (math.pi / 2, 0, 0), bus)

# ---- motion: real physics in real time, then a screen-time slow-down ----------------------------
V0, A_BRAKE, T_BRAKE_ON = 14.0, 2.5, 1.0
T_SLOW, T_SLOW_FULL, T_FAST, T_FAST_FULL, SLOW = 3.8, 4.2, 9.4, 9.8, 0.03
FRONT = 6.4                                           # centre to front bumper
X_AT_SLOW = -6.0 - 2.0 - FRONT                        # bumper 2 m short of the edge when time slows
d_brake = V0 * (T_SLOW - T_BRAKE_ON) - 0.5 * A_BRAKE * (T_SLOW - T_BRAKE_ON) ** 2
X0 = X_AT_SLOW - d_brake - V0 * T_BRAKE_ON


def time_scale(t):
    if t < T_SLOW: return 1.0
    if t < T_SLOW_FULL: return 1.0 + (SLOW - 1.0) * (t - T_SLOW) / (T_SLOW_FULL - T_SLOW)
    if t < T_FAST: return SLOW
    if t < T_FAST_FULL: return SLOW + (1.0 - SLOW) * (t - T_FAST) / (T_FAST_FULL - T_FAST)
    return 1.0


xs, x, v, dt = [], X0, V0, 1.0 / FPS / 20
for f in range(sc.frame_start, sc.frame_end + 1):
    xs.append(x)
    for k in range(20):                               # 20 small steps per frame
        t = (f - 1) / FPS + k * dt * 20 / 20
        s = time_scale(t)
        braking = T_BRAKE_ON <= t < T_FAST_FULL       # the brakes are on until time resumes, then the bus rolls free
        if braking: v = max(v - A_BRAKE * s * dt, 0.0)
        x += v * s * dt
for f, bx in zip(range(sc.frame_start, sc.frame_end + 1), xs):
    bus.location = (bx, -1.8, 0.1); bus.keyframe_insert("location", frame=f)


def bus_x(t): return xs[min(int(round(t * FPS)), len(xs) - 1)]


# ---- the hero and the deck ----------------------------------------------------------------------
hero = box("hero", (0.6, 0.6, 1.5), (-40, -1.8, 60), "hero")
for t, p in ((0.0, (-40, -1.8, 60)), (4.5, (-34, -1.8, 24)), (5.3, (-8, -1.8, 12)), (5.6, (0, -1.8, 9)), (14.0, (0, -1.8, 9))):
    hero.location = p; hero.keyframe_insert("location", frame=int(t * FPS) + 1)
for side, edge in (("L", -6.0), ("R", 6.0)):          # two halves of the deck grow from the edges to the middle
    d = box(f"deck_light_{side}", (0.01, 8.6, 0.5), (edge, 0, -0.15), "deck")
    d.keyframe_insert("scale", frame=int(6.2 * FPS)); d.keyframe_insert("location", frame=int(6.2 * FPS))
    d.scale = (6.0, 8.6, 0.5); d.location = (edge / 2, 0, -0.15)
    d.keyframe_insert("scale", frame=int(9.0 * FPS)); d.keyframe_insert("location", frame=int(9.0 * FPS))

# ---- cameras ------------------------------------------------------------------------------------
def camera(name, loc, look_at, lens):
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.clip_end = 2000
    c = bpy.data.objects.new(name, cd); sc.collection.objects.link(c); c.location = loc
    d = Vector(look_at) - Vector(loc); c.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    return c


T_B, T_C = 2.6, 9.8
camA = camera("A_tracking", (0, -22, 2.6), (0, 0, 2.2), 35)
for f in range(1, int(T_B * FPS) + 2):
    camA.location = (xs[f - 1] + 0.8, -22, 2.6); camA.keyframe_insert("location", frame=f)
camB = camera("B_wide_side", (-2, -50, 6), (-2, 0, 3.5), 40)
camC = camera("C_high", (-8, -52, 34), (3, 0, 0), 34)
for cam, t in ((camA, 0.0), (camB, T_B), (camC, T_C)):
    m = sc.timeline_markers.new(cam.name, frame=int(t * FPS) + 1); m.camera = cam
sc.camera = camA

# ---- light and render ---------------------------------------------------------------------------
sc.render.engine = "BLENDER_WORKBENCH"
sh = sc.display.shading; sh.light = "STUDIO"; sh.color_type = "MATERIAL"; sh.show_shadows = True; sh.show_cavity = True
sc.view_settings.view_transform = "Standard"
w = bpy.data.worlds.new("w"); sc.world = w; w.color = (0.70, 0.82, 0.95)
frames = tempfile.mkdtemp(prefix="blockout_frames_")
sc.render.image_settings.file_format = "PNG"
sc.render.filepath = os.path.join(frames, "f_")
bpy.ops.render.render(animation=True)
subprocess.run(["/opt/homebrew/bin/ffmpeg", "-loglevel", "error", "-y", "-framerate", str(FPS), "-start_number", "1",
                "-i", os.path.join(frames, "f_%04d.png"), "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", out], check=True)
print("blockout written:", out)
for t in (0, 1, 2.6, 3.8, 6.2, 9.0, 9.8, 12, 13.9):
    print("  t=%4.1fs  bus centre x=%7.2f  bumper x=%7.2f" % (t, bus_x(t), bus_x(t) + FRONT))
