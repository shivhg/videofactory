"""Grey-box blockout of the bus reaching the broken bridge. Run headless:

    /Applications/Blender.app/Contents/MacOS/Blender -b -P tools/blender/blockout_bus_bridge.py -- OUTPUT.mp4

World (metres): the road runs along +X. The river crosses it between x=-30 and x=+30. A stone bridge
spans the river with its middle missing from x=-6 to x=+6. City on the left bank (x < -30), park on
the right bank (x > +30). The bus is 10 m long and always travels toward +X (screen left to right for
cameras on the -Y side).

Timeline, 24 fps, 10 seconds:
  0-4 s   bus cruises at 12 m/s (1.2 bus lengths a second)        camera A: travels beside the bus
  4-7 s   bus brakes at a constant rate and stops at the edge      camera B: high and wide, fixed
  7-10 s  bus stands at the edge; a small figure flies in above    camera C: wide side view, fixed
"""
import bpy, math, sys
from mathutils import Vector

out = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "/tmp/blockout.mp4"
FPS, SECONDS = 24, 10
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = FPS * SECONDS
sc.render.resolution_x, sc.render.resolution_y = 1280, 720


def mat(name, rgb):
    m = bpy.data.materials.new(name); m.diffuse_color = (*rgb, 1); return m


M = {k: mat(k, v) for k, v in {
    "road": (0.30, 0.30, 0.33), "stone": (0.72, 0.62, 0.52), "water": (0.20, 0.45, 0.80),
    "grass": (0.40, 0.70, 0.35), "pave": (0.78, 0.74, 0.70), "bus": (0.98, 0.78, 0.05),
    "dark": (0.08, 0.08, 0.08), "glass": (0.35, 0.50, 0.60), "tree": (0.20, 0.55, 0.25),
    "trunk": (0.45, 0.30, 0.20), "hero": (0.45, 0.20, 0.70), "line": (0.95, 0.95, 0.90),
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

V, T_CRUISE, T_BRAKE = 12.0, 4.0, 3.0
X_STOP = -11.0                                   # bus centre when stopped: bumper 0.4 m over the edge at x=-6
X_BRAKE = X_STOP - V * T_BRAKE / 2               # where braking starts
X_START = X_BRAKE - V * T_CRUISE


def bus_x(t):
    if t <= T_CRUISE:
        return X_START + V * t
    if t <= T_CRUISE + T_BRAKE:
        u = t - T_CRUISE
        return X_BRAKE + V * u - 0.5 * (V / T_BRAKE) * u * u
    return X_STOP


for f in range(sc.frame_start, sc.frame_end + 1):
    bus.location = (bus_x((f - 1) / FPS), -1.8, 0.1); bus.keyframe_insert("location", frame=f)

# ---- the hero: a small figure that flies in during the last three seconds ----------------------
hero = box("hero", (0.6, 0.6, 1.5), (-40, -1.8, 30), "hero")
for t, p in ((7.0, (-40, -1.8, 26)), (8.2, (-6, -1.8, 13)), (8.8, (0, -1.8, 9)), (10.0, (0, -1.8, 9))):
    hero.location = p; hero.keyframe_insert("location", frame=int(t * FPS) + 1)
hero.location = (-40, -1.8, 60); hero.keyframe_insert("location", frame=1)
hero.keyframe_insert("location", frame=int(7.0 * FPS))

# ---- cameras -----------------------------------------------------------------------------------
def camera(name, loc, look_at, lens):
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.clip_end = 2000
    c = bpy.data.objects.new(name, cd); sc.collection.objects.link(c); c.location = loc
    d = Vector(look_at) - Vector(loc); c.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    return c


camA = camera("A_tracking", (0, -24, 2.6), (0, 0, 2.0), 35)
for f in range(1, int(T_CRUISE * FPS) + 2):                      # camera A travels with the bus
    camA.location = (bus_x((f - 1) / FPS), -24, 2.6); camA.keyframe_insert("location", frame=f)
camB = camera("B_high_wide", (-14, -62, 42), (-6, 0, 0), 32)
camC = camera("C_wide_side", (0, -58, 7), (0, 0, 3), 30)
for cam, t in ((camA, 0.0), (camB, T_CRUISE), (camC, T_CRUISE + T_BRAKE)):
    m = sc.timeline_markers.new(cam.name, frame=int(t * FPS) + 1); m.camera = cam
sc.camera = camA

# ---- light and render --------------------------------------------------------------------------
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); sc.collection.objects.link(sun)
sun.rotation_euler = (math.radians(50), 0, math.radians(-30))
sc.render.engine = "BLENDER_WORKBENCH"
sh = sc.display.shading; sh.light = "STUDIO"; sh.color_type = "MATERIAL"; sh.show_shadows = True; sh.show_cavity = True
w = bpy.data.worlds.new("w"); sc.world = w; w.color = (0.70, 0.82, 0.95)
sc.render.film_transparent = False
# Blender 5 writes video through a different setting, so render numbered PNG frames and let ffmpeg join them.
import os, subprocess, tempfile
frames = tempfile.mkdtemp(prefix="blockout_frames_")
sc.render.image_settings.file_format = "PNG"
sc.render.filepath = os.path.join(frames, "f_")
bpy.ops.render.render(animation=True)
subprocess.run(["/opt/homebrew/bin/ffmpeg", "-loglevel", "error", "-y", "-framerate", str(FPS), "-start_number", "1",
                "-i", os.path.join(frames, "f_%04d.png"), "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", out], check=True)
print("blockout written:", out, "bus start/brake/stop x:", X_START, X_BRAKE, X_STOP)
