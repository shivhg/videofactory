"""The cast sheet: every character of a series, full length and face, on a plain floor and wall in the kit's own light,
for the owner to approve how they look before any scene uses them. Run it through `factory.py cast SERIES_DIR`.

  Blender -b -P tools/blender/cast_sheet.py -- SERIES_DIR OUT_DIR [--scale 50] [--samples 16] [--dress JSON]

Who is drawn: the characters named in the series' cast.json that have a builder in the kit (CHARACTERS), each in the
pose CHARACTERS gives them, and in their own clothes, or as an episode dresses them (--dress: its script.json "dress",
{name: {prop: value}}; keys starting with "_" are notes). Each stands alone on the same spot and is seen by the same full-length camera, so heights
and sizes compare across the sheet; the face camera is set by the size of each one's head. Writes OUT_DIR/<name>_body.png
and OUT_DIR/<name>_face.png, and prints one line per character: CAST {"name", "height" (kit units), "who"} (JSON).
"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
import minchu_kit as K

argv = sys.argv[sys.argv.index("--") + 1:]
SERIES, OUT = argv[0], argv[1]
opt = lambda n, d: argv[argv.index(n) + 1] if n in argv else d
SCALE, SAMPLES = int(opt("--scale", "50")), int(opt("--samples", "16"))
DRESS = K.dress_from(json.loads(opt("--dress", "{}")))
TURN, LENS, T = 0.3, 50.0, 0.4          # the body turned a little, to show its depth; the lens; the moment of the pose
K.PALETTE.update({"sheet_floor": ((0.80, 0.78, 0.74),), "sheet_wall": ((0.91, 0.89, 0.85),)})

cast = json.load(open(os.path.join(SERIES, "cast.json"), encoding="utf-8"))
names = [n for n in cast if n in K.CHARACTERS]
assert names, f"no character in {SERIES}/cast.json has a builder in the kit"
os.makedirs(OUT, exist_ok=True)

def top(objs):
    bpy.context.view_layer.update()
    return max((o.matrix_world @ Vector(c)).z for o in objs for c in o.bound_box)

def bottom(objs):
    return min((o.matrix_world @ Vector(c)).z for o in objs for c in o.bound_box)

def build(name):
    """A fresh scene with only this character, standing at the middle of the floor."""
    sc = K.new_scene(seconds=1, width=1080, height=1920, scale=SCALE)
    root, P = getattr(K, name)((0.0, 0.0, 0.0), **DRESS.get(name, {}))
    return sc, root, P

heights = {}                                   # first, how tall each one stands, before any arm goes up
for name in names:
    sc, root, P = build(name)
    heights[name] = top([o for o in bpy.data.objects if o.type == "MESH"])
H = max(heights.values())
cam_loc = Vector((0.0, -0.72 * H * LENS / 18.0, 0.55 * H))    # one full-length camera for everyone, from the tallest

for name in names:
    sc, root, P = build(name)
    info = K.CHARACTERS[name]; person = K.KINDS[info["kind"]]["body"] == "person"
    root.rotation_euler.z = TURN
    if person:
        K.arms(P, T, *info.get("pose", []))
        n, tz = K.head_toward(P, cam_loc)
        P["head"].rotation_euler = (n * 0.5, 0.0, tz * 0.8)
        K.clear_all([P])
    else:
        K.dog_pose(P, T, wag=0.3, look=(0.15, 0.3))
    K.box("sheet_floor", (40.0, 40.0, 0.1), (0.0, 0.0, -0.05), "sheet_floor")
    K.box("sheet_wall", (40.0, 0.2, 20.0), (0.0, 4.0, 10.0), "sheet_wall")
    K.sky_and_sun(samples=SAMPLES)
    cam = K.camera("cam", LENS, cam_loc, (0.0, 0.0, 0.47 * H)); sc.camera = cam
    sc.render.filepath = os.path.join(OUT, f"{name}_body.png"); bpy.ops.render.render(write_still=True)
    head = P["head"]; size = top([head]) - bottom([head])
    K.aim_face(cam, K.where(head), 3.8 * size, LENS, rise=0.4 * size, at=0.46)
    sc.render.filepath = os.path.join(OUT, f"{name}_face.png"); bpy.ops.render.render(write_still=True)
    print("CAST " + json.dumps({"name": name, "height": round(heights[name], 2), "who": info["who"]}), flush=True)
