"""Building blocks for the Minchu world: materials, simple shapes, the characters and the sky. Import it from a
scene script that Blender runs:

    import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import minchu_kit as K
    sc = K.new_scene(seconds=15)            # empty scene, 24 fps, 1280x720
    minchu, parts = K.minchu((0, 0, 0))     # every character stands on its origin and faces -Y (toward the camera)

All sizes are in metres. Characters are blocky on purpose (see RESEARCH_TIPS.md, code-made animation).

The parts (series/minchu/e01_bus_and_bridge/scene.py uses nearly all of them):
  episode           Episode (the frame of every new scene: command line, timeline, shape, voices, events.json,
                    rendering; FACTORY.md "Writing scene.py")
  scene and look    new_scene, sky_and_sun, stage_light (a room's two keys, from the cameras' side), mat and PALETTE, box,
                    ball, tube, frustum (a box wider at the bottom), blocks (several boxes as one object), pennant,
                    empty, hide, where
  characters        CHARACTERS (everyone in every series, their kind and seed): minchu, chukki, kitti, biscuit (the
                    puppy); the kitty-party aunties of Sukha Samsara, padma, saroja, vimala and shanta, each made by
                    aunty (a grown-up woman in a saree); person (anyone else, with a kind). Each returns (root, parts)
  props             hold (put something in a hand: it moves with the hand, the hand guard keeps it out of bodies, and
                    level=True keeps a cup or a plate upright), cup, plate_of_bondas, phone, flask
  kinds, gestures   KINDS (child, adult, dog: how each kind of body moves), GESTURES (every person's named arm poses:
                    wave, cheer, arms_up, flap, fist_pump...), arms (blend gestures for one frame), point_at,
                    swing_arms (arms swing as the legs walk), idle (a small sway, so nobody is a statue), clear_all
                    (the hand guard for everyone, last thing each frame), dog_pose (bark, wag, look), head_toward
                    (the nod and turn that look at something, as far as a neck goes), gaze (the head half way, the
                    eyes the rest, blinking; a chain of looks blended as angles), turn_to (face a point), cheat (face
                    someone while staying open to the cameras), on (the weight of a gesture or a look that comes and
                    goes).
                    tools/blender/test_kit.py tests every gesture on every character: `factory.py kit`
  faces             mouth (open, and wide or round), smile, Voices (mouths that follow the recorded lines),
                    speaking (a steady rhythm, when there is no recording), talk
  arms and bodies   what the gestures stand on: euler_for (the arm angles that point along a direction), toward (the
                    direction to a point), keep_clear (stops a hand at a body, its own or someone else's), frame_of
  water             water_ripples (the river moves)
  movement          smooth, lerp, travel (set off, cruise, slow down), steps and walk (a planted foot stays put),
                    walk_between (turn, walk from spot to spot, turn),
                    trot (the puppy's legs by distance run), path (a curve to run along, and the way it faces)
  places, vehicles  honnooru_bridge_set (river, broken stone bridge, town, park), school_bus (with driver and children),
                    clubhouse_set (Sukha Samsara's kitty-party room: a window or none, bunting, a table with tea and
                    bondas, its light from the cameras' side)
  light             rod, stretch, place_rod (beams, ribbons and the bars of a net or a bridge of light)
  cameras           camera, new_camera, look, aim, screen_x, aim_face (a face at a set height in a tall 9:16 frame),
                    aim_group (several heads, or a head and what she holds, across the frame)
Arm angles: a Y rotation of sx*angle lifts an arm inward and up across the front; -sx*angle stretches it outward;
a negative X rotation swings it forward. Scenes should not need them: they use the named GESTURES, which have the
angles right once for everyone.
"""
import bpy, bmesh, math, bisect
from mathutils import Euler, Matrix, Vector

FPS = 24
PALETTE = {  # name: (rgb, roughness, emission strength, metallic)
    "skin_a": ((0.93, 0.70, 0.55),), "skin_b": ((0.62, 0.42, 0.30),), "skin_c": ((0.80, 0.57, 0.42),), "skin_d": ((0.45, 0.30, 0.22),),
    "hair_black": ((0.03, 0.02, 0.02),), "hair_brown": ((0.30, 0.16, 0.06),),
    "dark": ((0.03, 0.03, 0.035),), "white": ((0.95, 0.95, 0.95),), "eye_white": ((1.0, 1.0, 1.0), 0.5, 0.25),
    "suit": ((0.26, 0.08, 0.52),), "gold": ((0.95, 0.68, 0.12), 0.3, 0.0, 0.8), "amber": ((1.0, 0.70, 0.10), 0.2, 0.6),
    "teal": ((0.02, 0.80, 0.70), 0.3, 0.9),
    "pink": ((0.92, 0.22, 0.52),), "ribbon": ((0.85, 0.07, 0.06),), "mirror": ((0.80, 0.90, 0.95), 0.05, 0.5, 1.0),
    "tee_red": ((0.85, 0.16, 0.12),), "shorts": ((0.14, 0.22, 0.55),), "cap_green": ((0.10, 0.55, 0.25),), "jeans": ((0.18, 0.25, 0.50),),
    "pup": ((0.80, 0.55, 0.28),), "pup_dark": ((0.42, 0.24, 0.10),), "collar": ((0.85, 0.07, 0.06),),
    "grass": ((0.30, 0.62, 0.22),), "path": ((0.62, 0.52, 0.40),), "cloud": ((1.0, 1.0, 1.0), 0.9, 0.15),
    "tree": ((0.13, 0.48, 0.16),), "trunk": ((0.33, 0.20, 0.12),),
    # Sukha Samsara: the aunties' sarees, blouses and hair, and the clubhouse
    "saree_magenta": ((0.70, 0.05, 0.36), 0.45), "saree_blue": ((0.14, 0.33, 0.60),), "saree_white_border": ((0.93, 0.91, 0.84),),
    "blouse_pink": ((0.98, 0.52, 0.68),), "blouse_yellow": ((0.98, 0.76, 0.18),), "blouse_green": ((0.16, 0.58, 0.28),),
    "blouse_cream": ((0.93, 0.88, 0.76),), "hair_grey": ((0.62, 0.62, 0.62),), "jasmine": ((1.0, 1.0, 0.94), 0.6, 0.15),
    "bindi": ((0.80, 0.03, 0.06),),
    # the aunties' faces and clothes (rows 96 to 99). zari: the gold they wear, woven, not metal, so it stays gold under a
    # blue sky (the kit's metal "gold" stays as it is, for Minchu's approved look)
    "zari": ((0.93, 0.70, 0.20), 0.4), "lips": ((0.62, 0.32, 0.30),), "lipstick_red": ((0.80, 0.06, 0.12), 0.4),
    "lipstick_plum": ((0.52, 0.08, 0.24), 0.4), "blush": ((0.96, 0.56, 0.56),), "brow_grey": ((0.38, 0.36, 0.35),),
    "saree_orange": ((0.93, 0.42, 0.08), 0.45), "border_green": ((0.05, 0.42, 0.22), 0.4),
    "peacock_teal": ((0.0, 0.55, 0.58), 0.4), "peacock_blue": ((0.04, 0.18, 0.62), 0.4),
    "kurta_green": ((0.16, 0.58, 0.28),), "churidar_cream": ((0.96, 0.92, 0.82),), "dupatta_orange": ((0.99, 0.55, 0.10),),
    "sandal": ((0.40, 0.22, 0.10),),
    "tile": ((0.88, 0.85, 0.78), 0.3), "rug": ((0.55, 0.10, 0.14),), "rug_inner": ((0.88, 0.74, 0.50),),
    "wall_peach": ((0.97, 0.82, 0.66),), "skirting": ((0.50, 0.36, 0.26),), "curtain": ((0.08, 0.45, 0.50),),
    "wood": ((0.42, 0.24, 0.11),), "cloth": ((0.98, 0.97, 0.94),), "cloth_border": ((0.80, 0.12, 0.22),),
    "chair": ((0.94, 0.94, 0.94),), "frame_white": ((0.97, 0.97, 0.97),),
    "garden": ((0.38, 0.72, 0.36), 0.9, 0.9), "sky_window": ((0.70, 0.86, 1.0), 0.9, 1.1),
    "tea": ((0.58, 0.34, 0.16),), "bonda": ((0.80, 0.52, 0.16),), "steel": ((0.80, 0.82, 0.84), 0.25, 0.0, 0.9),
    "phone": ((0.04, 0.04, 0.05), 0.3), "screen": ((0.45, 0.85, 0.60), 0.3, 1.0),
    "cake": ((0.98, 0.66, 0.76),), "icing": ((1.0, 0.98, 0.96),), "ceiling": ((0.96, 0.95, 0.92), 0.9, 0.35),
    "flag_red": ((0.92, 0.14, 0.16), 0.4), "flag_yellow": ((0.98, 0.80, 0.12), 0.4), "flag_blue": ((0.16, 0.45, 0.92), 0.4),
    "flag_green": ((0.16, 0.72, 0.34), 0.4),
}
_mats = {}

def mat(name):
    if name in _mats: return _mats[name]
    rgb, rough, emit, metal = (PALETTE[name] + (0.6, 0.0, 0.0))[:4] if len(PALETTE[name]) == 1 else (PALETTE[name] + (0.0, 0.0))[:4]
    m = bpy.data.materials.new(name)
    try: m.use_nodes = True
    except Exception: pass
    b = next(n for n in m.node_tree.nodes if n.bl_idname == "ShaderNodeBsdfPrincipled")
    b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = (*rgb, 1); b.inputs["Emission Strength"].default_value = emit
    m.diffuse_color = (*rgb, 1); _mats[name] = m
    return m

def new_scene(seconds=15, width=1280, height=720, scale=100):
    _mats.clear()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = int(FPS * seconds)
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = width, height, scale
    return sc

def _finish(bm, name, m, loc, parent, bevel, smooth=False):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    if smooth:
        for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    o.location = loc; me.materials.append(mat(m))
    if parent: o.parent = parent
    if bevel:
        b = o.modifiers.new("bevel", "BEVEL"); b.width = bevel; b.segments = 3
    return o

def box(name, size, loc, m, parent=None, bevel=0.0, origin=(0, 0, 0)):
    """origin shifts the mesh inside the object: (0, 0, -0.5) hangs the box below its origin, so it swings like a limb."""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector(((v.co.x + origin[0]) * size[0], (v.co.y + origin[1]) * size[1], (v.co.z + origin[2]) * size[2]))
    return _finish(bm, name, m, loc, parent, bevel)

def ball(name, r, loc, m, parent=None, squash=(1, 1, 1)):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=r)
    for v in bm.verts: v.co = Vector((v.co.x * squash[0], v.co.y * squash[1], v.co.z * squash[2]))
    return _finish(bm, name, m, loc, parent, 0, smooth=True)

def tube(name, r, depth, loc, m, parent=None, axis="Z", seg=24):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=depth)
    if axis == "Y": bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi / 2, 3, "X"))
    if axis == "X": bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi / 2, 3, "Y"))
    return _finish(bm, name, m, loc, parent, 0, smooth=True)

def frustum(name, top, bottom, height, loc, m, parent=None, bevel=0.0):
    """A box whose bottom is a different size from its top, both (width, depth). The top's middle is at loc and the rest
    hangs below it, height deep (a saree, a skirt, a lampshade)."""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        w, d = top if v.co.z > 0 else bottom
        v.co = Vector((v.co.x * w, v.co.y * d, (v.co.z - 0.5) * height))
    return _finish(bm, name, m, loc, parent, bevel)

def blocks(name, items, m, parent=None, loc=(0, 0, 0), bevel=0.0):
    """One object made of several boxes, items = [(size, middle), ...] in its own frame: a chair, a window frame, glasses.
    One object instead of many keeps a big set quick to build and to render."""
    bm = bmesh.new()
    for size, mid in items:
        for v in bmesh.ops.create_cube(bm, size=1.0)["verts"]:
            v.co = Vector((v.co.x * size[0] + mid[0], v.co.y * size[1] + mid[1], v.co.z * size[2] + mid[2]))
    return _finish(bm, name, m, loc, parent, bevel)

def plate(name, pts, y, depth, m, parent=None):
    """A flat piece, depth thick about the plane at y, whose outline is pts [(x, z), ...] in order round its edge: a
    pallu across the chest, a dupatta, a neckline (sloping edges, which a box cannot make)."""
    bm = bmesh.new()
    front = [bm.verts.new((x, y - depth / 2, z)) for x, z in pts]; back = [bm.verts.new((x, y + depth / 2, z)) for x, z in pts]
    bm.faces.new(front); bm.faces.new(back[::-1])
    for i in range(len(pts)):
        j = (i + 1) % len(pts); bm.faces.new((front[i], back[i], back[j], front[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _finish(bm, name, m, (0, 0, 0), parent, 0)

def shade(name, f):
    """A darker (f < 1) or lighter (f > 1) palette colour made from another, once: the folds of a saree in its own
    colour. Returns its name, for mat()."""
    k = f"{name}*{f:g}"
    if k not in PALETTE:
        e = PALETTE[name]; PALETTE[k] = (tuple(min(1.0, c * f) for c in e[0]),) + tuple(e[1:])
    return k

def pennant(name, w, h, loc, m, parent=None):
    """A flat triangle hanging point down from the middle of its top edge, at loc: one flag of the bunting."""
    bm = bmesh.new(); bm.faces.new([bm.verts.new(q) for q in ((-w / 2, 0, 0), (w / 2, 0, 0), (0, 0, -h))])
    return _finish(bm, name, m, loc, parent, 0)

def empty(name, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(o); o.location = loc
    if parent: o.parent = parent
    return o

def key(o, t, **kw):
    """Set properties at screen time t (seconds) and keyframe them."""
    for k, v in kw.items():
        setattr(o, k, v); o.keyframe_insert(k, frame=int(round(t * FPS)) + 1)

# ---- people ------------------------------------------------------------------------------------------------
# Everyone in the series, once: their kind (KINDS, further down: how that kind of body moves), a seed, so two people
# doing the same gesture never move as one, and what only they can do ("can": gestures in ONLY_IF, such as fly). Each one's builder is the function of the same name below. Extras (the bus
# children, the driver) are person() figures given a kind and a seed where they are made (school_bus). "pose": how they
# stand on the cast sheet (tools/blender/cast_sheet.py, `factory.py cast`), as layers for arms(): what shows who they are.
CHARACTERS = {
    "minchu":  {"kind": "child", "seed": 3, "can": ("fly",), "who": "the hero, 11: flies, and weaves things out of light",
                "pose": [((0.0, 2.9), 1.0, 1)]},                                   # one fist in the air,
    "chukki":  {"kind": "child", "seed": 1, "who": "9: calls Minchu with her magic mirror",
                "pose": [((0.0, -3.75), 1.0, -1)]},                                # her mirror held up and out,
    "kitti":   {"kind": "child", "seed": 2, "who": "10: shouts, boasts with a fist pump, gets found out",
                "pose": [((0.0, -0.15), 1.0, -1), ((0.0, 3.6), 1.0, 1)]},          # a big wave,
    "biscuit": {"kind": "dog",   "seed": 4, "who": "the puppy: runs rings round everyone and barks"},
    # Sukha Samsara Apartments, the comedy Reels: the kitty-party aunties (aunty(), further down)
    "padma":   {"kind": "adult", "seed": 5, "who": "shows off everything she buys: magenta silk saree with a peacock border, pink blouse, red lipstick, bun, big bindi, gold necklace",
                "pose": [("present", 1.0, 1)]},                                     # showing off her saree,
    "saroja":  {"kind": "adult", "seed": 6, "who": "always has something better than Padma: yellow blouse, plum lipstick, short hair, one brow up",
                "pose": [("flap", 1.0, -1)]},                                       # waving something away,
    "vimala":  {"kind": "adult", "seed": 7, "who": "'on diet', always eating: green churidar, orange dupatta, pink cheeks, a knot of hair on top, a bonda in hand",
                "pose": [("hand_to_mouth", 0.6, -1)]},                              # the bonda on its way,
    "shanta":  {"kind": "adult", "seed": 8, "who": "sells sarees on WhatsApp, gets the last word: blue cotton saree, grey bun, glasses, phone",
                "pose": [("hold_up", 1.0, 1)]},                                     # her phone held up to show,
}
_who = lambda name: {"kind": CHARACTERS[name]["kind"], "seed": CHARACTERS[name]["seed"]}

def _face(name, head, skin, eyes=True, smile=True):
    if eyes:
        for sx in (-1, 1):
            box(f"{name}_eyewhite{sx}", (0.13, 0.03, 0.14), (sx * 0.115, -0.232, 0.03), "eye_white", head, 0.02)
            box(f"{name}_pupil{sx}", (0.07, 0.03, 0.09), (sx * 0.105, -0.245, 0.02), "dark", head)
            box(f"{name}_brow{sx}", (0.14, 0.03, 0.03), (sx * 0.115, -0.235, 0.13), "hair_black", head)
    if smile:
        box(f"{name}_mouth", (0.20, 0.03, 0.045), (0, -0.235, -0.125), "dark", head)
        for sx in (-1, 1): box(f"{name}_mouthcorner{sx}", (0.045, 0.03, 0.045), (sx * 0.115, -0.235, -0.095), "dark", head)

def _grown_face(name, head, skin, brow="hair_black", lips="lips", smug=False, blush=None):
    """A grown-up's face (row 96): smaller eyes than a child's, lined with kajal, thin arched brows (smug: her left one
    raised), a small nose, and the mouth on lips (blush: round coloured cheeks). The mouth and its corners are the parts
    talk(), mouth() and smile() move, as on a child's face. Returns {"eyes": {sx: parts}}, which eyes() moves."""
    eyes = {}
    for sx in (-1, 1):
        up = 0.014 if smug and sx == 1 else 0.0
        e = eyes[sx] = {"white": box(f"{name}_eyewhite{sx}", (0.11, 0.03, 0.085), (sx * 0.11, -0.232, 0.01), "eye_white", head, 0.015),
                        "pupil": box(f"{name}_pupil{sx}", (0.055, 0.03, 0.07), (sx * 0.10, -0.245, 0.004), "dark", head),
                        "kajal": box(f"{name}_kajal{sx}", (0.125, 0.03, 0.02), (sx * 0.11, -0.238, 0.056), "dark", head)}
        e["brows"] = [box(f"{name}_brow{sx}", (0.065, 0.025, 0.02), (sx * 0.088, -0.236, 0.096 + up), brow, head),
                      box(f"{name}_brow_end{sx}", (0.06, 0.025, 0.02), (sx * 0.142, -0.236, 0.089 + up), brow, head)]
        e["brows"][1].rotation_euler = (0, sx * 0.25, 0)
        e["rest"] = {o.name: o.location.copy() for o in [e["white"], e["pupil"], e["kajal"]] + e["brows"]}
        if blush: box(f"{name}_cheek{sx}", (0.075, 0.02, 0.045), (sx * 0.16, -0.232, -0.065), blush, head, 0.01)
    box(f"{name}_nose", (0.05, 0.03, 0.065), (0, -0.242, -0.045), skin, head, 0.012)
    box(f"{name}_lips", (0.15, 0.02, 0.06), (0, -0.236, -0.12), lips, head, 0.012)
    box(f"{name}_mouth", (0.12, 0.03, 0.016), (0, -0.242, -0.12), "dark", head)      # closed, a line between the lips; talking
    for sx in (-1, 1):                                                                    # opens it to about the lips' height
        box(f"{name}_mouthcorner{sx}", (0.022, 0.03, 0.016), (sx * 0.068, -0.243, -0.113), "dark", head)
    return {"eyes": eyes}

def _fingers(name, P, skin):
    """Three fingers and a thumb on each hand (row 100; the owner: "at least 2-3 fingers make it better"), still and a
    little curled, the palm to the front (where a hand holds things) and the thumb out to the side. A hand that holds
    something closes round it (hand_shape(), which hold() calls), so no finger goes through what it holds. The hand
    guard knows the fingertips (parts["arm_pts"]); the kit test and check_scene.py see the fingers as part of the hand."""
    P["fingers"] = {}
    for sx in (-1, 1):
        hand = P[f"hand{sx}"]; fs = []
        for i, x in enumerate((-0.062, 0.0, 0.062)):                          # hanging from the bottom of the palm, a little apart
            f = box(f"{name}_finger{sx}_{i}", (0.052, 0.10, 0.09), (x, 0.0, -0.08), skin, hand, 0.015, origin=(0, 0, -0.5))
            f.rotation_euler = (-0.15, (1 - i) * 0.08, 0.0); fs.append(f)
        t = box(f"{name}_thumb{sx}", (0.045, 0.055, 0.085), (0.0, 0.0, 0.0), skin, hand, 0.015, origin=(0, 0, -0.5))
        P["fingers"][sx] = fs + [t]; hand_shape(P, sx, "open")
    P["arm_pts"] = ARM_PTS + FINGER_PTS

def hand_shape(parts, sx, shape="open"):
    """The shape of hand sx of a figure with fingers: "open" (still, a little curled) or "grip" (closed round what it
    holds: the fingers fold away into the hand and the thumb stays at its side). hold() grips; a scene opens the hand
    again when it lets go. A mitten hand has no shapes."""
    digits = parts.get("fingers", {}).get(sx, [])
    if not digits: return
    for f in digits[:3]: hide(f, shape == "grip")
    t = digits[3]
    if shape == "grip": t.location, t.rotation_euler = (sx * 0.10, -0.045, -0.02), (-1.2, -sx * 0.10, 0.0)   # along what it holds
    else: t.location, t.rotation_euler = (sx * 0.112, -0.045, -0.02), (-0.35, -sx * 0.30, 0.0)            # out to the side, a little forward

def person(name, loc, top, skin, hair, scale=1.0, bottom="jeans", shoes="dark", parent=None, skirt=None, eyes=True,
           kind="child", seed=0, face=None, fingers=False):
    """A blocky figure 1.97*scale m tall, of a kind in KINDS ("child" or "adult"). Returns (root, parts); parts has head,
    arm-1, arm1, leg-1, leg1 for animation, and the kind and seed that arms() and idle() go by. face: None gives a
    child's face (big eyes, a grin: Minchu's friends and the bus driver keep it, as approved), or the props of a
    grown-up's face for _grown_face(), with the hairline higher, over a forehead. fingers: three fingers and a thumb on
    each hand (_fingers()) instead of a mitten (Minchu's friends and the driver keep their approved mittens)."""
    root = empty(name, loc, parent); root.scale = (scale,) * 3
    P = {}
    for sx in (-1, 1):
        leg = box(f"{name}_leg{sx}", (0.26, 0.28, 0.80), (sx * 0.16, 0, 0.82), skin if skirt else bottom, root, 0.05, origin=(0, 0, -0.5))
        box(f"{name}_shoe{sx}", (0.28, 0.36, 0.20), (0, -0.04, -0.72), shoes, leg, 0.05)
        arm = box(f"{name}_arm{sx}", (0.20, 0.22, 0.66), (sx * 0.42, 0, 1.44), top, root, 0.05, origin=(0, 0, -0.5))
        P[f"hand{sx}"] = box(f"{name}_hand{sx}", (0.19, 0.20, 0.16), (0, 0, -0.72), skin, arm, 0.05)
        P[f"leg{sx}"], P[f"arm{sx}"] = leg, arm
    if fingers: _fingers(name, P, skin)
    box(f"{name}_torso", (0.60, 0.34, 0.68), (0, 0, 1.14), top, root, 0.07)
    if skirt: box(f"{name}_skirt", (0.74, 0.46, 0.40), (0, 0, 0.74), skirt, root, 0.08)
    head = box(f"{name}_head", (0.50, 0.46, 0.46), (0, 0, 1.74), skin, root, 0.12)
    hs = KINDS[kind].get("head", 1.0)                   # the kind sets how big the head is for the body (a grown-up's is smaller),
    if hs != 1.0: head.scale = (hs,) * 3; head.location.z -= 0.23 * (1.0 - hs)    # and it still sits on the shoulders
    if face is None:
        box(f"{name}_hair", (0.54, 0.50, 0.20), (0, 0.02, 0.20), hair, head, 0.08)
    else:                                               # a grown-up's hairline, higher, and hair at the temples
        box(f"{name}_hair", (0.54, 0.50, 0.15), (0, 0.02, 0.225), hair, head, 0.06)
        for sx in (-1, 1): box(f"{name}_hairtemple{sx}", (0.035, 0.38, 0.13), (sx * 0.262, 0.05, 0.10), hair, head, 0.01)
    box(f"{name}_hairback", (0.54, 0.14, 0.34), (0, 0.20, 0.04), hair, head, 0.05)
    if face is None: _face(name, head, skin, eyes=eyes)
    else: P["face"] = _grown_face(name, head, skin, **face)
    P["head"], P["root"], P["mouth"] = head, root, bpy.data.objects.get(f"{name}_mouth")
    P["corners"] = [bpy.data.objects.get(f"{name}_mouthcorner{sx}") for sx in (-1, 1)]
    P["body_boxes"] = BODY + ([SKIRT] if skirt else [])
    P["held"] = {}                                      # per arm: points of what the hand holds, for keep_clear()
    P["kind"], P["seed"] = kind, seed
    return root, P

def minchu(loc, scale=1.2, parent=None):
    """The hero: purple suit, golden goggles, boots, belt and shoulder pads, a turquoise knot on his chest."""
    name = "minchu"
    root, P = person(name, loc, "suit", "skin_a", "hair_black", scale, bottom="suit", shoes="gold", parent=parent, eyes=False, **_who(name))
    head = P["head"]
    box(f"{name}_belt", (0.62, 0.36, 0.10), (0, 0, 0.84), "gold", root, 0.03)
    for sx in (-1, 1):
        box(f"{name}_pad{sx}", (0.26, 0.38, 0.14), (sx * 0.40, 0, 1.50), "gold", root, 0.05)
        box(f"{name}_guard{sx}", (0.24, 0.26, 0.24), (0, 0, -0.50), "gold", P[f"arm{sx}"], 0.04)
        box(f"{name}_lens{sx}", (0.20, 0.06, 0.15), (sx * 0.12, -0.24, 0.05), "amber", head, 0.03)
    box(f"{name}_emblem", (0.22, 0.03, 0.22), (0, -0.18, 1.18), "teal", root).rotation_euler = (0, math.pi / 4, 0)
    box(f"{name}_emblem2", (0.10, 0.04, 0.10), (0, -0.185, 1.18), "suit", root).rotation_euler = (0, math.pi / 4, 0)
    box(f"{name}_goggle_band", (0.54, 0.50, 0.11), (0, 0.0, 0.05), "gold", head, 0.03)
    return root, P

def chukki(loc, scale=1.05, parent=None):
    """Minchu's friend, 9: pink frock, two plaits with red ribbons, a little round mirror in her right hand."""
    name = "chukki"
    root, P = person(name, loc, "pink", "skin_b", "hair_black", scale, shoes="white", parent=parent, skirt="pink", **_who(name))
    for sx in (-1, 1):
        plait = box(f"{name}_plait{sx}", (0.11, 0.11, 0.50), (sx * 0.25, 0.10, 0.02), "hair_black", P["head"], 0.04, origin=(0, 0, -0.5))   # beside the head, clear of the arms
        guard(P, plait, box(f"{name}_ribbon{sx}", (0.17, 0.14, 0.09), (0, 0, -0.44), "ribbon", plait, 0.03))
    box(f"{name}_bindi", (0.04, 0.03, 0.04), (0, -0.235, 0.17), "ribbon", P["head"])
    tube(f"{name}_mirror", 0.16, 0.03, (0, -0.13, -0.02), "mirror", P["hand-1"], axis="Y")
    tube(f"{name}_mirror_rim", 0.185, 0.025, (0, -0.115, -0.02), "gold", P["hand-1"], axis="Y")
    rim = [((0.185 * math.cos(k * math.pi / 4), -0.13, -0.74 + 0.185 * math.sin(k * math.pi / 4)), 0.025) for k in range(8)]
    P["held"][-1] = rim + [((0.0, -0.13, -0.74), 0.03)]        # the mirror, in the arm's own frame
    return root, P

def kitti(loc, scale=1.12, parent=None):
    """Minchu's friend, 10: red T-shirt with a white stripe, blue shorts, green cap worn backwards, a big grin."""
    name = "kitti"
    root, P = person(name, loc, "tee_red", "skin_c", "hair_brown", scale, bottom="shorts", shoes="white", parent=parent, **_who(name))
    box(f"{name}_stripe", (0.61, 0.35, 0.10), (0, 0, 1.22), "white", root, 0.02)
    for sx in (-1, 1): box(f"{name}_knee{sx}", (0.265, 0.285, 0.36), (0, 0, -0.50), "skin_c", P[f"leg{sx}"], 0.04)
    guard(P, box(f"{name}_cap", (0.56, 0.52, 0.14), (0, 0.02, 0.30), "cap_green", P["head"], 0.06),
          box(f"{name}_cap_brim", (0.40, 0.24, 0.04), (0, 0.34, 0.25), "cap_green", P["head"], 0.02))
    box(f"{name}_teeth", (0.16, 0.035, 0.03), (0, -0.237, -0.115), "white", P["head"])
    return root, P

def biscuit(loc, scale=1.0, parent=None, name="biscuit"):
    """The puppy: light brown, floppy dark ears, white muzzle, red collar. Returns (root, parts) with head and tail.
    (name: only for a second dog, such as the kit test's.)"""
    root = empty(name, loc, parent); root.scale = (scale,) * 3
    box(f"{name}_body", (0.30, 0.56, 0.28), (0, 0.05, 0.36), "pup", root, 0.07)
    for sx in (-1, 1):
        for sy in (-1, 1): box(f"{name}_leg{sx}{sy}", (0.10, 0.11, 0.24), (sx * 0.10, 0.05 + sy * 0.20, 0.24), "pup", root, 0.03, origin=(0, 0, -0.5))
    head = box(f"{name}_head", (0.32, 0.28, 0.27), (0, -0.30, 0.60), "pup", root, 0.07)
    box(f"{name}_muzzle", (0.18, 0.12, 0.13), (0, -0.19, -0.05), "white", head, 0.04)
    box(f"{name}_nose", (0.07, 0.04, 0.05), (0, -0.26, -0.01), "dark", head, 0.015)
    for sx in (-1, 1):
        box(f"{name}_ear{sx}", (0.07, 0.16, 0.22), (sx * 0.18, 0.02, 0.10), "pup_dark", head, 0.03, origin=(0, 0, -0.5)).rotation_euler = (0, sx * -0.25, 0)
        box(f"{name}_eye{sx}", (0.055, 0.03, 0.065), (sx * 0.085, -0.142, 0.05), "dark", head)
    box(f"{name}_collar", (0.33, 0.07, 0.30), (0, -0.17, 0.40), "collar", root, 0.02)
    tail = box(f"{name}_tail", (0.07, 0.07, 0.24), (0, 0.33, 0.45), "pup_dark", root, 0.03, origin=(0, 0, 0.5)); tail.rotation_euler = (-0.6, 0, 0)
    legs = {(sx, sy): bpy.data.objects[f"{name}_leg{sx}{sy}"] for sx in (-1, 1) for sy in (-1, 1)}
    return root, {"head": head, "tail": tail, "root": root, "legs": legs, **_who("biscuit"),
                  "balls": [((0.0, -0.30, 0.60), 0.28), ((0.0, 0.05, 0.36), 0.30)]}   # his head and body, for people's keep_clear()

# ---- the aunties of Sukha Samsara Apartments: grown-up women in sarees and churidars --------------------------------
# What each one wears is a prop of her builder, with her own as the default; an episode dresses her differently by
# passing clothes (its script.json "dress", read by its scene and by the cast sheet), so nothing is copied (row 99).
SAREE = [((0.0, 0.0, 0.655), (0.34, 0.215, 0.205)),      # a saree's upper half, waist to knee: (middle, half-size)
         ((0.0, 0.0, 0.245), (0.37, 0.235, 0.205))]       # and its lower half, wider to the hem
PLEATS = ((0.0, -0.20, 0.45), (0.12, 0.05, 0.42))        # the pleats down the front, which stand out of the saree
DRAPE = ((0.0, 0.0, 1.14), (0.305, 0.20, 0.36))          # a pallu or a dupatta over the chest, the shoulder and the back
KURTA = ((0.0, 0.0, 0.63), (0.35, 0.21, 0.23))           # a kurta from the waist to below the knee

def _peacocks(name, spots, parent):
    """Little peacocks woven into a border: a teal body and tail, a blue neck and head, at each spot (x, y, z, along):
    along "y" for a face across the figure (front or back), "x" for a side."""
    teal, blue = [], []
    for x, y, z, along in spots:
        if along == "y": at = lambda du, dz, sz: ((sz[0], 0.008, sz[1]), (x + du, y, z + dz))
        else: at = lambda du, dz, sz: ((0.008, sz[0], sz[1]), (x, y + du, z + dz))
        teal += [at(0.0, -0.006, (0.03, 0.03)), at(0.03, 0.0, (0.03, 0.05))]
        blue += [at(-0.014, 0.022, (0.012, 0.03)), at(-0.018, 0.04, (0.022, 0.014))]
    return [blocks(f"{name}_peacocks", teal, "peacock_teal", parent), blocks(f"{name}_peacock_heads", blue, "peacock_blue", parent)]

def _saree(name, root, P, saree, border, blouse, **_):
    """A saree worn the everyday way (row 97): a long skirt to the floor with a woven border at the hem, five pleats
    tucked in at the front, the cloth round the waist, and the loose end (the pallu) from the right of the waist across
    the chest, over the left shoulder and down the back to the knee, with the border along both its edges and across
    its end; a blouse with short sleeves. border: a colour, or "peacock": gold with little peacocks woven in. Returns
    (the cloth's parts, the boxes the hand guard keeps hands out of)."""
    bc, fold, w = ("zari" if border == "peacock" else border), shade(saree, 0.8), 0.04
    cloth = [frustum(f"{name}_skirt", (0.64, 0.40), (0.72, 0.46), 0.82, (0, 0, 0.86), saree, root, 0.03),
             box(f"{name}_waist", (0.61, 0.355, 0.20), (0, 0, 0.95), saree, root, 0.02)]      # round the waist, under the blouse
    frustum(f"{name}_hem", (0.716, 0.459), (0.728, 0.468), 0.10, (0, 0, 0.14), bc, root, 0.01)
    for i in range(5):                                       # the pleats, in two shades so the folds show
        p = box(f"{name}_pleat{i}", (0.046, 0.016, 0.82), (-0.092 + 0.046 * i, -0.224 - 0.006 * (i % 2), 0.45),
                saree if i % 2 else fold, root, 0.004)
        p.rotation_euler = (-0.0366, 0.0, 0.0)               # down the slope of the skirt's front
        box(f"{name}_pleat_border{i}", (0.046, 0.018, 0.10), (0.0, -0.001, -0.36), bc, p)
        cloth.append(p)
    cloth.append(plate(f"{name}_pallu", [(-0.30, 0.86), (-0.04, 0.86), (0.30, 1.48), (0.06, 1.48)], -0.183, 0.024, saree, root))
    plate(f"{name}_pallu_edge0", [(-0.30, 0.86), (-0.30 + w, 0.86), (0.06 + w, 1.48), (0.06, 1.48)], -0.197, 0.004, bc, root)
    plate(f"{name}_pallu_edge1", [(-0.04 - w, 0.86), (-0.04, 0.86), (0.30, 1.48), (0.30 - w, 1.48)], -0.197, 0.004, bc, root)
    for k, f in enumerate((0.38, 0.62)):                     # the folds of the pallu, pleated on the shoulder
        lo, hi = -0.30 + f * 0.26, 0.06 + f * 0.24
        plate(f"{name}_pallu_fold{k}", [(lo, 0.86), (lo + 0.012, 0.86), (hi + 0.012, 1.48), (hi, 1.48)], -0.197, 0.004, fold, root)
    cloth += [box(f"{name}_pallu_shoulder", (0.24, 0.37, 0.03), (0.18, 0.0, 1.49), saree, root, 0.01),
              plate(f"{name}_pallu_back", [(0.06, 1.48), (0.30, 1.48), (0.30, 0.62), (0.06, 0.62)], 0.183, 0.024, saree, root)]
    plate(f"{name}_pallu_end", [(0.06, 0.62), (0.30, 0.62), (0.30, 0.72), (0.06, 0.72)], 0.197, 0.004, bc, root)
    if border == "peacock":
        _peacocks(name, [(x, -0.237, 0.09, "y") for x in (-0.30, -0.20, 0.20, 0.30)]
                        + [(x, 0.237, 0.09, "y") for x in (-0.27, -0.15, -0.03, 0.09, 0.21)]
                        + [(sx * 0.366, y, 0.09, "x") for sx in (-1, 1) for y in (-0.15, -0.05, 0.05, 0.15)]
                        + [(x, 0.203, 0.67, "y") for x in (0.10, 0.18, 0.26)], root)
    for sx in (-1, 1): box(f"{name}_sleeve{sx}", (0.22, 0.24, 0.20), (0, 0, -0.10), blouse, P[f"arm{sx}"], 0.04)
    P["stride"] = 0.30                                        # short steps under a long skirt: at 0.55 m a leg and a bare
                                                              # foot came out through the front of it at every step (row 124)
    return cloth, SAREE + [PLEATS, DRAPE]

def _churidar(name, root, P, kurta, trim, pants, dupatta, **_):
    """A churidar (row 99): a kurta to below the knee with a trimmed hem and neck and sleeves to the elbow, fitted
    trousers (the legs, in pants) and sandals, and a dupatta round the back of the neck, over both shoulders, its two
    ends hanging down the front to the knee. Returns (the cloth's parts, the boxes the hand guard keeps hands out of)."""
    cloth = [frustum(f"{name}_skirt", (0.63, 0.38), (0.70, 0.42), 0.46, (0, 0, 0.86), kurta, root, 0.02)]   # the kurta below the waist
    frustum(f"{name}_kurta_hem", (0.698, 0.418), (0.704, 0.424), 0.05, (0, 0, 0.45), trim, root, 0.005)
    plate(f"{name}_neckline", [(-0.08, 1.48), (0.08, 1.48), (0.0, 1.37)], -0.173, 0.006, trim, root)
    for sx in (-1, 1):
        box(f"{name}_sleeve{sx}", (0.22, 0.24, 0.40), (0, 0, -0.20), kurta, P[f"arm{sx}"], 0.04)
        cloth += [plate(f"{name}_dupatta{sx}", [(sx * 0.12, 1.48), (sx * 0.27, 1.48), (sx * 0.27, 0.50), (sx * 0.12, 0.50)],
                        -0.188, 0.014, dupatta, root),
                  box(f"{name}_dupatta_shoulder{sx}", (0.15, 0.37, 0.024), (sx * 0.195, 0.0, 1.49), dupatta, root, 0.008)]
        plate(f"{name}_dupatta_end{sx}", [(sx * 0.12, 0.50), (sx * 0.27, 0.50), (sx * 0.27, 0.56), (sx * 0.12, 0.56)], -0.197, 0.004, trim, root)
    cloth.append(plate(f"{name}_dupatta_back", [(-0.27, 1.48), (0.27, 1.48), (0.27, 1.36), (-0.27, 1.36)], 0.188, 0.014, dupatta, root))
    return cloth, [KURTA, DRAPE, ((0.0, -0.19, 0.67), (0.28, 0.03, 0.19))]   # and the two ends, below the waist

DRESSES = {"saree": _saree, "churidar": _churidar}
WEAR = {"saree": ("blouse", "saree", None), "churidar": ("kurta", "pants", "sandal")}   # the top, the legs, the shoes (None: bare feet)

def dress_from(dress):
    """An episode's script.json "dress" ({name: {prop: value}}) as the props for each builder: keys starting with "_" are
    notes for people, not props. Used by every scene and by cast_sheet.py, so both dress the cast the same way."""
    return {n: {k: v for k, v in d.items() if not k.startswith("_")} for n, d in (dress or {}).items() if not n.startswith("_")}

def aunty(name, loc, skin, hair="hair_black", hairdo="bun", glasses=None, bindi=0.04, lips="lips", brow=None, smug=False,
          blush=None, scale=1.0, parent=None, dress="saree", **clothes):
    """A grown-up woman of the comedy, of the adult kind, with a grown-up's face (_grown_face(): a forehead, kajal,
    arched brows, lips; smug raises her left brow, blush colours her cheeks), a bindi between the brows, gold jhumkas, a
    hairdo ("bun" at the back, "topknot" on top, "bob" short) and glasses (None, or the frame's colour). dress and
    clothes are what she wears: "saree" (saree, border, blouse) or "churidar" (kurta, trim, pants, dupatta). Her name
    must be in CHARACTERS. Returns (root, parts) like person(), with parts["clothes"]; the hand guard knows her clothes,
    hair, earrings and glasses."""
    top, legs, shoes = WEAR[dress]
    face = {"brow": brow or ("brow_grey" if hair == "hair_grey" else hair), "lips": lips, "smug": smug, "blush": blush}
    root, P = person(name, loc, clothes[top], skin, hair, scale, bottom=clothes[legs], shoes=shoes or skin, parent=parent,
                     face=face, fingers=True, **_who(name))
    head = P["head"]
    for sx in (-1, 1): P[f"arm{sx}"].data.materials[0] = mat(skin)               # bare arms below the sleeves
    P["clothes"], boxes = DRESSES[dress](name, root, P, **clothes)
    for o in P["clothes"]: o["cloth"] = True                                      # solid, for check_scene.py
    box(f"{name}_bindi", (bindi, 0.03, bindi), (0, -0.237, 0.10), "bindi", head)      # between the brows
    low, ex = (0.07, 0.285) if hairdo == "bob" else (0.0, 0.268)                     # under a bob the jhumkas hang below the hair
    sticks_out = [blocks(f"{name}_earrings", [it for sx in (-1, 1) for it in (((0.03, 0.03, 0.035), (sx * ex, -0.02, -0.09 - low)),
                                                                              ((0.055, 0.055, 0.05), (sx * ex, -0.02, -0.135 - low)))],
                         "zari", head)]
    if hairdo == "bun":
        sticks_out.append(ball(f"{name}_hairbun", 0.12, (0, 0.33, 0.0), hair, head))
    elif hairdo == "topknot":
        sticks_out.append(ball(f"{name}_hairbun", 0.13, (0, 0.06, 0.33), hair, head, squash=(1, 1, 0.85)))
    elif hairdo == "bob":
        sticks_out += [box(f"{name}_hairside{sx}", (0.07, 0.40, 0.30), (sx * 0.275, 0.03, -0.02), hair, head, 0.03) for sx in (-1, 1)]
    if glasses:
        rims = [((0.05, 0.02, 0.02), (0, 0, 0.035))]                                     # the bridge, then each lens's rim and arm
        for sx in (-1, 1):
            c = sx * 0.11
            rims += [((0.19, 0.02, 0.02), (c, 0, 0.075)), ((0.19, 0.02, 0.02), (c, 0, -0.05)),
                     ((0.02, 0.02, 0.145), (c - 0.085, 0, 0.0125)), ((0.02, 0.02, 0.145), (c + 0.085, 0, 0.0125)),
                     ((0.07, 0.02, 0.02), (sx * 0.225, 0, 0.06)), ((0.02, 0.24, 0.02), (sx * 0.262, 0.12, 0.06))]
        sticks_out.append(blocks(f"{name}_glasses", rims, glasses, head, loc=(0, -0.262, 0)))
    guard(P, *sticks_out)
    P["body_boxes"] = BODY + boxes
    return root, P

def padma(loc, scale=1.0, parent=None, **clothes):
    """Shows off everything she buys: a magenta silk saree with a peacock border, a pink blouse, red lipstick, a big
    bindi, a gold necklace, her hair in a bun with jasmine. clothes: what an episode dresses her in instead."""
    root, P = aunty("padma", loc, "skin_c", hairdo="bun", bindi=0.055, lips="lipstick_red", scale=scale, parent=parent,
                    **{"saree": "saree_magenta", "border": "peacock", "blouse": "blouse_pink", **clothes})
    guard(P, blocks("padma_jasmine", [((0.05, 0.05, 0.05), (0.14 * math.cos(math.radians(a)), 0.40, 0.14 * math.sin(math.radians(a))))
                                      for a in range(-160, -10, 25)], "jasmine", P["head"]))
    for sx in (-1, 1):                                                                 # a gold necklace in a V, over the pallu
        box(f"padma_necklace{sx}", (0.025, 0.012, 0.18), (sx * 0.062, -0.205, 1.40), "zari", P["root"]).rotation_euler = (0, sx * 0.75, 0)
    box("padma_pendant", (0.06, 0.014, 0.07), (0.0, -0.206, 1.31), "zari", P["root"])
    box("padma_pendant_stone", (0.026, 0.008, 0.03), (0.0, -0.215, 1.31), "bindi", P["root"])
    return root, P

def saroja(loc, scale=1.02, parent=None, **clothes):
    """Always has something better than Padma: her own orange saree with a green border, a yellow blouse, plum
    lipstick, her left brow up, short hair. (In e01 she wears the same saree as Padma: that episode's "dress".)"""
    return aunty("saroja", loc, "skin_b", hairdo="bob", lips="lipstick_plum", smug=True, scale=scale, parent=parent,
                 **{"saree": "saree_orange", "border": "border_green", "blouse": "blouse_yellow", **clothes})

def vimala(loc, scale=0.98, parent=None, **clothes):
    """Cheerful, "on diet", always eating: a green churidar with an orange dupatta (the owner: not everyone in a saree,
    row 99), round pink cheeks, a knot of hair on top, a bonda in her right hand (parts["bonda"])."""
    root, P = aunty("vimala", loc, "skin_d", hairdo="topknot", blush="blush", scale=scale, parent=parent,
                    **{"dress": "churidar", "kurta": "kurta_green", "trim": "zari", "pants": "churidar_cream",
                       "dupatta": "dupatta_orange", **clothes})
    P["bonda"] = hold(P, -1, ball("vimala_bonda", 0.075, (0, -0.12, 0.0), "bonda", P["hand-1"], squash=(1, 1, 0.85)))
    return root, P

def shanta(loc, scale=0.96, parent=None, **clothes):
    """Quiet and calm; sells sarees and everything else on WhatsApp: a plain blue cotton saree with a white border, a
    cream blouse, grey hair in a bun, gold-rimmed glasses, a small bindi, her phone always in her left hand
    (parts["phone"])."""
    root, P = aunty("shanta", loc, "skin_a", hair="hair_grey", hairdo="bun", glasses="zari", bindi=0.035, scale=scale, parent=parent,
                    **{"saree": "saree_blue", "border": "saree_white_border", "blouse": "blouse_cream", **clothes})
    P["phone"] = hold(P, 1, phone("shanta_phone", P["hand1"]))
    return root, P

def hold(parts, sx, obj, level=False, carry=None):
    """Give obj to the hand on side sx of a person(); make obj with that hand as its parent, at its place in the hand.
    It moves with the hand, and the hand guard keeps it out of bodies as it does the hand. level=True: the wrist keeps
    it upright wherever the arm goes (a cup of tea, a plate), so nothing spills. The arm then carries it the thing's own
    way (its "carry": a cup or a phone a little out in front of the waist), under whatever gestures a scene
    adds (arms()); carry=(gesture, weight) gives another way, carry=False none. Returns obj."""
    vs = []
    def collect(o, M):
        vs.extend(M @ v.co for v in o.data.vertices)
        for c in o.children: collect(c, M @ c.matrix_parent_inverse @ c.matrix_basis)
    collect(obj, Matrix.Identity(4))
    lo = [min(v[i] for v in vs) for i in range(3)]; hi = [max(v[i] for v in vs) for i in range(3)]
    corners = [Vector((x, y, z)) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]
    parts.setdefault("holding", {}).setdefault(sx, []).append((obj, corners)); obj["held"] = 1   # check_scene.py: whose it reads as
    if carry is None and "carry" in obj: carry = (obj["carry"], obj.get("carry_w", 1.0))
    if carry: parts.setdefault("carry", {})[sx] = (carry[0], float(carry[1]))
    if level: parts.setdefault("level", {})[sx] = True; _level(parts, sx)
    hand_shape(parts, sx, "grip")                         # fingers close round it, never through it
    return obj

def _level(parts, sx):
    """Turn the wrist so the hand is upright again, however the arm is turned (for what hold() keeps level)."""
    parts[f"hand{sx}"].rotation_euler = parts[f"arm{sx}"].rotation_euler.to_matrix().inverted().to_euler("XYZ")

def _held(parts, sx):
    """The points of what hand sx holds, in the arm's frame, for keep_clear(): a builder's own fixed points ("held") and
    the corners of everything given to hold(), wherever the wrist has turned it."""
    hand = parts[f"hand{sx}"]; pts = list(parts.get("held", {}).get(sx, []))
    for o, corners in parts.get("holding", {}).get(sx, []):
        M = hand.matrix_parent_inverse @ hand.matrix_basis @ o.matrix_parent_inverse @ o.matrix_basis
        pts += [(tuple(M @ c), 0.012) for c in corners]
    return pts

def cup(name, parent=None, loc=(0, 0, 0)):
    """A cup of tea standing on its base at loc (in the parent's frame, if it has one)."""
    c = tube(name, 0.045, 0.085, (loc[0], loc[1], loc[2] + 0.0425), "white", parent)
    tube(f"{name}_tea", 0.039, 0.006, (0, 0, 0.040), "tea", c)
    box(f"{name}_handle", (0.02, 0.016, 0.05), (0.056, 0, 0.003), "white", c)
    c["carry"], c["carry_w"] = "hold_up", 0.45            # held: a little out in front of the waist
    return c

def plate_of_bondas(name, loc, parent=None, n=5):
    """A steel plate with n bondas on it, its base at loc."""
    p = tube(name, 0.16, 0.02, (loc[0], loc[1], loc[2] + 0.01), "steel", parent)
    for i in range(n):
        a = 2 * math.pi * (i - 1) / max(1, n - 1); r = 0.0 if i == 0 else 0.09
        ball(f"{name}_bonda{i}", 0.048, (r * math.cos(a), r * math.sin(a), 0.05), "bonda", p, squash=(1, 1, 0.85))
    return p

def phone(name, parent=None, loc=(0, -0.12, -0.07)):
    """A phone in a hand (its parent): it stands up out of the grip with its screen to the front when the arm is held
    out (gesture "hold_up"), so the others can see the screen."""
    p = box(name, (0.10, 0.18, 0.02), loc, "phone", parent, 0.008)
    box(f"{name}_screen", (0.085, 0.155, 0.004), (0, 0, -0.011), "screen", p)
    p["carry"], p["carry_w"] = "hold_up", 0.45            # held: a little out in front, ready to show
    return p

def flask(name, loc, parent=None):
    """A steel tea flask standing on its base at loc."""
    f = tube(name, 0.075, 0.30, (loc[0], loc[1], loc[2] + 0.15), "steel", parent)
    tube(f"{name}_cap", 0.055, 0.06, (0, 0, 0.18), "dark", f)
    return f

def tree(name, loc, height=2.3, parent=None):
    """A small park tree standing at loc: a trunk and three balls of leaves, low enough to share a picture with
    children. Returns its root."""
    root = empty(name, loc, parent)
    tube(f"{name}_trunk", 0.2, height, (0, 0, height / 2), "trunk", root)
    for j, (dx, dy, dz, r) in enumerate(((0.0, 0.0, 0.75, 1.0), (-0.55, 0.1, 0.35, 0.8), (0.55, -0.05, 0.4, 0.85))):
        ball(f"{name}_leaf{j}", r, (dx, dy, height + dz), ("tree", "tree2")[j % 2], root)
    return root

def kite(name, loc, parent=None, size=0.5):
    """A paper kite, its middle at loc: a red diamond standing up, flat toward the cameras (-Y), a gold cross of sticks
    and a short tail. Returns its root."""
    root = empty(name, loc, parent)
    box(f"{name}_paper", (size, 0.02, size), (0, 0, 0), "red", root).rotation_euler = (0, math.pi / 4, 0)
    d = size * 2 ** 0.5
    box(f"{name}_stick", (0.03, 0.03, d), (0, -0.015, 0), "gold", root)
    box(f"{name}_bow", (d, 0.03, 0.03), (0, -0.015, 0), "gold", root)
    for k in range(3): box(f"{name}_tail{k}", (0.07, 0.02, 0.07), (0, 0, -d / 2 - 0.09 - 0.13 * k), ("gold", "red")[k % 2], root)
    return root

# ---- sky, sun, camera ----------------------------------------------------------------------------------------
def sky_and_sun(samples=16):
    """A weak blue sky as fill light, a bright sky colour for the camera, a strong sun, and the Eevee settings. The sun
    stands high on the left, behind the cameras, unless the set has said where its light comes from (stage_light())."""
    sc = bpy.context.scene
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); sc.collection.objects.link(sun)
    sun.data.energy = 3.4; sun.data.angle = math.radians(3); sun.rotation_euler = (math.radians(52), math.radians(8), math.radians(-38))
    if "stage" in sc:                                       # a room lit like a stage (stage_light()): a key from each side
        spread, up, energy = sc["stage"]
        aim_sun(sun, -spread, up); sun.data.energy = energy
        other = bpy.data.objects.new("sun_right", bpy.data.lights.new("sun_right", "SUN")); sc.collection.objects.link(other)
        other.data.energy = energy; other.data.angle = sun.data.angle; aim_sun(other, spread, up)
        floor = bpy.data.objects.new("floor_bounce", bpy.data.lights.new("floor_bounce", "SUN")); sc.collection.objects.link(floor)
        floor.data.energy = 0.3 * energy; aim_sun(floor, 0.0, -25.0)    # a room's floor throws light back up: without it the
        for lamp in (other, floor):                         # underside of a raised arm, which neither key reaches, was flat
            try: lamp.data.use_shadow = False               # charcoal grey from the blue sky alone (rows 120, 125)
            except Exception: pass                          # (and one shadow under each figure, not two)
    w = bpy.data.worlds.new("sky"); sc.world = w
    try: w.use_nodes = True
    except Exception: pass
    nt = w.node_tree
    bg = next(n for n in nt.nodes if n.bl_idname == "ShaderNodeBackground")
    bg.inputs[0].default_value = (0.36, 0.62, 1.0, 1); bg.inputs[1].default_value = 0.42
    seen = nt.nodes.new("ShaderNodeBackground"); seen.inputs[0].default_value = (0.20, 0.52, 1.0, 1); seen.inputs[1].default_value = 1.0
    path = nt.nodes.new("ShaderNodeLightPath"); mix = nt.nodes.new("ShaderNodeMixShader")
    outn = next(n for n in nt.nodes if n.bl_idname == "ShaderNodeOutputWorld")
    nt.links.new(path.outputs["Is Camera Ray"], mix.inputs[0]); nt.links.new(bg.outputs[0], mix.inputs[1])
    nt.links.new(seen.outputs[0], mix.inputs[2]); nt.links.new(mix.outputs[0], outn.inputs["Surface"])
    sc.render.engine = "BLENDER_EEVEE"; sc.eevee.taa_render_samples = samples
    for name, val in (("use_shadows", True), ("use_raytracing", False)):
        try: setattr(sc.eevee, name, val)
        except Exception: pass
    try:
        sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"
    except Exception as e: print("view transform not set:", e)
    sc.render.image_settings.file_format = "PNG"

def stage_light(spread=50.0, up=32.0, energy=2.0):
    """For a room whose cameras all stay on its front side (-Y), as on a stage or in a sitcom: two key lights from the
    cameras' side, `spread` degrees either side of straight in front and `up` degrees above the floor, the left one
    casting the shadows. People who talk face each other, sideways to the cameras; each face turned to one side gets
    the key on that side, so every face is lit, whoever she talks to. One light from one side leaves in shade the face of
    whoever faces away from it, and one from the front lights neither face well (series/CORRECTIONS.md row 109). Call
    it before sky_and_sun(), which reads it; a set that is a room calls it itself (clubhouse_set())."""
    bpy.context.scene["stage"] = (float(spread), float(up), float(energy))

def aim_sun(sun, az, up):
    """Turn a sun lamp so its light comes from `az` degrees round from straight in front (+ toward +X), `up` degrees high."""
    a, e = math.radians(az), math.radians(up)
    to_light = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    sun.rotation_euler = (-to_light).to_track_quat("-Z", "Y").to_euler()

def camera(name, lens, loc, look_at):
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.clip_end = 3000
    c = bpy.data.objects.new(name, cd); bpy.context.scene.collection.objects.link(c)
    c.location = loc; c.rotation_euler = (Vector(look_at) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return c

def screen_x(cam, point):
    """Where a world point lands across the picture, 0 (left edge) to 1 (right edge). For placing labels."""
    from bpy_extras.object_utils import world_to_camera_view
    bpy.context.view_layer.update()
    v = world_to_camera_view(bpy.context.scene, cam, Vector(point)); return v.x, 1 - v.y


# ---- small animation helpers ---------------------------------------------------------------------------------
def talk(parts, t0, t1, rate=7.0):
    """Open and close the mouth between t0 and t1 (screen seconds), for a spoken line."""
    m = parts.get("mouth")
    if not m: return
    key(m, t0 - 0.05, scale=(1, 1, 1))
    n = max(int((t1 - t0) * rate), 1)
    for i in range(n):
        key(m, t0 + (i + 0.5) * (t1 - t0) / n, scale=(0.8, 1, 3.4) if i % 2 == 0 else (1, 1, 1.2))
    key(m, t1 + 0.06, scale=(1, 1, 1))

def aim(cam, loc, look_at, t):
    """Put a camera at loc looking at look_at, keyed at screen time t."""
    cam.location = loc; cam.rotation_euler = (Vector(look_at) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    f = int(round(t * FPS)) + 1
    cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_euler", frame=f)

def new_camera(name, lens):
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.clip_end = 3000
    c = bpy.data.objects.new(name, cd); bpy.context.scene.collection.objects.link(c); return c

def rod(name, m, thick=0.2):
    """A 1 m rod hanging below its origin. Use stretch() to run it between two points (beams, ribbons)."""
    return box(name, (thick, thick, 1.0), (0, 0, 0), m, origin=(0, 0, -0.5))

def stretch(o, a, b, t, on=True):
    """Run a rod from point a to point b at screen time t; on=False hides it."""
    d = Vector(b) - Vector(a); f = int(round(t * FPS)) + 1
    o.location = a
    if d.length > 1e-6: o.rotation_euler = Vector((0, 0, -1)).rotation_difference(d.normalized()).to_euler()
    o.scale = (1, 1, max(d.length, 1e-4)) if on else (1e-4, 1e-4, 1e-4)
    for k in ("location", "rotation_euler", "scale"): o.keyframe_insert(k, frame=f)

def linear_keys(objects):
    """Per-frame keys must not ease between frames."""
    for o in objects:
        if o.animation_data and o.animation_data.action:
            try:
                for fc in o.animation_data.action.fcurves:
                    for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
            except Exception:
                pass

# ---- Honnooru: the river, the old stone bridge with its middle missing, the street and the park -----------------
PALETTE.update({
    "road": ((0.075, 0.075, 0.09),), "line": ((0.95, 0.93, 0.80),), "stone": ((0.52, 0.42, 0.32),), "stone2": ((0.40, 0.32, 0.26),),
    "water": ((0.08, 0.38, 0.75), 0.15), "pave": ((0.50, 0.47, 0.43),), "lamp": ((1.0, 0.90, 0.55), 0.3, 1.2),
    "tree2": ((0.22, 0.58, 0.20),), "h1": ((0.62, 0.48, 0.85),), "h2": ((0.35, 0.78, 0.70),), "h3": ((0.95, 0.52, 0.60),),
    "h4": ((0.98, 0.72, 0.42),), "h5": ((0.45, 0.65, 0.95),), "roof": ((0.55, 0.20, 0.16),), "window": ((0.55, 0.80, 0.95), 0.1),
    "door": ((0.30, 0.18, 0.12),), "bus": ((1.00, 0.62, 0.00),), "busroof": ((0.96, 0.94, 0.88),), "inside": ((0.10, 0.11, 0.14),),
    "chrome": ((0.75, 0.76, 0.78), 0.25, 0.0, 0.9), "red": ((0.85, 0.07, 0.06),), "glass": ((0.60, 0.82, 0.95), 0.1),
    "deck": ((0.02, 0.72, 0.66), 0.3, 0.9), "deckgold": ((1.0, 0.62, 0.05), 0.3, 1.4), "beam": ((0.10, 0.95, 0.85), 0.3, 2.2),
    "sunbeam": ((1.0, 0.86, 0.35), 0.3, 3.0),
    "c1": ((0.90, 0.25, 0.25),), "c2": ((0.20, 0.55, 0.90),), "c3": ((0.55, 0.30, 0.75),), "c4": ((0.30, 0.75, 0.40),), "c5": ((0.95, 0.50, 0.75),),
    "khaki": ((0.62, 0.52, 0.32),),
})

def honnooru_bridge_set(gap=6.0, seed=7, town=220):
    """The road runs along +X. The river crosses it from x=-30 to x=+30. The bridge is whole except between
    x=-gap and x=+gap. Town on the left bank (x<-30) for `town` metres, park on the right bank.
    The road surface is at z=0.1 on land and z=0.11 on the bridge."""
    import random
    rnd = random.Random(seed)
    box("water", (500, 500, 0.2), (0, 0, -5.5), "water")
    box("left_bank", (town, 500, 7), (-30 - town / 2, 0, -3.6), "pave")
    box("right_bank", (220, 500, 7), (140, 0, -3.6), "grass")
    box("road_left", (town, 9, 0.2), (-30 - town / 2, 0, 0.0), "road")
    box("road_right", (220, 9, 0.2), (140, 0, 0.0), "road")
    for sx in (-1, 1):
        a, b = (-30, -gap) if sx < 0 else (gap, 30)
        cx, L = (a + b) / 2, b - a
        box(f"deck{sx}", (L, 9, 1.0), (cx, 0, -0.4), "stone", bevel=0.08)
        box(f"deckroad{sx}", (L, 7, 0.1), (cx, 0, 0.06), "road")
        for y in (-4.6, 4.6):
            box(f"wall{sx}{y}", (L, 0.45, 0.9), (cx, y, 0.55), "stone2", bevel=0.06)
            for k in range(int(L // 6)):
                if y > 0:
                    px = a + 3 + k * 6
                    tube(f"post{sx}{k}", 0.09, 3.2, (px, y, 2.6), "dark"); ball(f"bulb{sx}{k}", 0.28, (px, y, 4.3), "lamp")
        for px in ((a + 6, b - 7) if sx < 0 else (a + 7, b - 6)):
            box(f"pier{sx}{px}", (3.5, 9.4, 5.6), (px, 0, -3.6), "stone2", bevel=0.15)
        edge = -gap if sx < 0 else gap
        for k in range(14):
            q = rnd.uniform(0.35, 0.95)
            box(f"jag{sx}{k}", (q, q * 1.1, q * 0.8), (edge - sx * rnd.uniform(-0.25, 0.5), rnd.uniform(-4.2, 4.2), rnd.uniform(-0.7, 0.05)),
                rnd.choice(("stone", "stone2")), bevel=0.05).rotation_euler = (rnd.uniform(-0.5, 0.5), rnd.uniform(-0.5, 0.5), rnd.uniform(0, 3))
    for i in range(-(int(town + 28) // 8) * 8, 250, 8):
        if not (-gap - 0.5 < i < gap + 0.5) and not (-gap - 0.5 < i + 3 < gap + 0.5):
            box(f"dash{i}", (3, 0.25, 0.03), (i + 1.5, 0, 0.125), "line")
    last_colour = None
    for k, x in enumerate(range(-20 - int(town), -40, 13)):                        # houses on the far side of the street
        h, w = 8 + (k * 37 % 6), 11
        colour = rnd.choice([c for c in ("h1", "h2", "h3", "h4", "h5") if c != last_colour]); last_colour = colour   # no fixed order, never two alike in a row
        box(f"house{k}", (w, 10, h), (x, 13.5, h / 2), colour, bevel=0.15)
        box(f"roof{k}", (w + 0.8, 10.8, 0.7), (x, 13.5, h + 0.35), "roof", bevel=0.1)
        box(f"hdoor{k}", (1.6, 0.2, 2.6), (x - 2.5, 8.45, 1.3), "door")
        for wy in range(1, int(h // 3)):
            for wx in (-3, 0.5, 3.6):
                box(f"win{k}{wy}{wx}", (1.7, 0.15, 1.5), (x + wx, 8.45, 1.2 + wy * 2.9), "window", bevel=0.04)
    for k in range(26):                                                 # park trees on the far side of the right bank
        x, y = 36 + k * 8 + rnd.uniform(-2, 2), rnd.uniform(10, 34); hgt = rnd.uniform(3.2, 5.0)
        tube(f"trunk{k}", 0.45, hgt, (x, y, hgt / 2), "trunk")
        for j in range(3):
            ball(f"leaf{k}{j}", rnd.uniform(2.2, 3.2), (x + rnd.uniform(-1.2, 1.2), y + rnd.uniform(-1.2, 1.2), hgt + 1.2 + j * 0.9),
                 ("tree", "tree2")[(k + j) % 2])
    for k in range(9):
        cx, cz = -160 + k * 45 + rnd.uniform(-8, 8), rnd.uniform(38, 55)
        for j in range(4):
            ball(f"cloud{k}{j}", rnd.uniform(5, 8), (cx + j * 6, 150, cz + rnd.uniform(-1.5, 1.5)), "cloud", squash=(1.3, 1, 0.6))

def school_bus():
    """The yellow school bus, 10 m long, front toward +X. The driver sits on the right (the -Y side, toward the camera),
    as in India; the door is on the left. Returns a dict: root, body, wheels, kids [(root, parts)], driver (root, parts).
    FRONT (centre to front bumper) is 6.75 m. Move 'root'; rock 'body'; spin 'wheels'."""
    bus = empty("bus"); body = empty("bus_body", (0, 0, 0), bus)
    box("b_lower", (10.0, 2.5, 1.35), (0, 0, 1.33), "bus", body, 0.12)
    box("b_roof", (10.0, 2.5, 0.30), (0, 0, 3.15), "bus", body, 0.10)
    box("b_rooftop", (9.4, 2.1, 0.12), (0, 0, 3.33), "busroof", body, 0.05)
    box("b_inside_wall", (9.7, 0.3, 1.1), (0, 0.95, 2.45), "inside", body)
    box("b_inside_floor", (9.7, 2.2, 0.1), (0, 0, 2.02), "inside", body)
    for k, x in enumerate((-4.92, -3.3, -1.65, 0.0, 1.65, 3.3, 4.92)):
        box(f"b_pillar{k}", (0.22 if abs(x) < 4.9 else 0.16, 2.5, 1.0), (x, 0, 2.5), "bus", body, 0.03)
    box("b_windshield", (0.05, 2.1, 0.8), (5.02, 0, 2.5), "glass", body)
    box("b_hood", (1.7, 2.3, 1.15), (5.75, 0, 1.25), "bus", body, 0.15)
    box("b_grille", (0.1, 1.5, 0.6), (6.62, 0, 1.25), "dark", body)
    box("b_bumper", (0.25, 2.5, 0.28), (6.62, 0, 0.72), "chrome", body, 0.05)
    box("b_rear_bumper", (0.25, 2.5, 0.28), (-5.05, 0, 0.72), "chrome", body, 0.05)
    for sy in (-1, 1):
        ball(f"b_light{sy}", 0.2, (6.6, sy * 0.85, 1.55), "lamp", body)
        box(f"b_stripe{sy}", (10.04, 0.04, 0.12), (0, sy * 1.26, 1.72), "dark", body)
        box(f"b_stripe2{sy}", (10.04, 0.04, 0.08), (0, sy * 1.26, 1.05), "dark", body)
    box("b_door", (1.0, 0.05, 2.0), (3.95, 1.27, 1.75), "dark", body)
    kids = []
    looks = (("c1", "skin_a", "hair_black"), ("c2", "skin_b", "hair_brown"), ("c5", "skin_c", "hair_black"), ("c4", "skin_d", "hair_black"))
    for k, x in enumerate((-4.1, -2.5, -0.8, 0.85)):
        top, skin, hair = looks[k]
        kids.append(person(f"kid{k}", (x, -0.80, 1.05), top, skin, hair, 0.78, parent=body, kind="child", seed=5 + k))
    drv = person("driver", (4.05, -0.72, 1.02), "khaki", "skin_b", "hair_black", 0.86, bottom="khaki", parent=body, kind="adult", seed=9)
    drv[0].rotation_euler = (0, 0, math.radians(62))                    # facing the road ahead, turned a little to the camera
    box("driver_moustache", (0.26, 0.035, 0.05), (0, -0.24, -0.06), "hair_black", drv[1]["head"])
    tube("b_steering", 0.28, 0.05, (4.62, -0.72, 2.25), "dark", body, axis="X")
    for sx in (-1, 1): drv[1][f"arm{sx}"].rotation_euler = (-1.25, 0, 0)  # hands on the wheel
    wheels = []
    for x in (-3.3, 4.4):
        for y in (-1.22, 1.22):
            w = tube(f"wheel{x}{y}", 0.62, 0.45, (x, y, 0.62), "dark", bus, axis="Y")
            tube(f"hub{x}{y}", 0.30, 0.50, (0, 0, 0), "chrome", w, axis="Y", seg=12)
            box(f"bar{x}{y}", (0.95, 0.52, 0.13), (0, 0, 0), "busroof", w)   # one bar, so the spin reads true up to 80 km/h at 24 fps
            wheels.append(w)
    return {"root": bus, "body": body, "wheels": wheels, "kids": kids, "driver": drv, "FRONT": 6.75}


# ---- Sukha Samsara: the clubhouse, where the kitty parties are -------------------------------------------------
def _window(wall_y, wx, wz, ww, wh, t):
    """clubhouse_set()'s window onto the garden, with its frame and curtains. Returns (x, z, width, height)."""
    box("window_sky", (ww, 0.02, wh * 0.45), (wx, wall_y - 0.01, wz + wh * 0.275), "sky_window")
    box("window_garden", (ww, 0.02, wh * 0.55), (wx, wall_y - 0.01, wz - wh * 0.225), "garden")
    blocks("window_frame", [((ww + 2 * t, 0.08, t), (0, 0, wh / 2 + t / 2)), ((ww + 2 * t, 0.08, t), (0, 0, -wh / 2 - t / 2)),
                            ((t, 0.08, wh), (-ww / 2 - t / 2, 0, 0)), ((t, 0.08, wh), (ww / 2 + t / 2, 0, 0)),
                            ((0.05, 0.06, wh), (0, 0, 0)), ((ww, 0.06, 0.05), (0, 0, wh * 0.18))], "frame_white", loc=(wx, wall_y - 0.04, wz))
    bpy.data.objects["window_frame"]["against_heads"] = "window frame"
    for sx in (-1, 1): box(f"curtain{sx}", (0.42, 0.07, wh + 0.55), (wx + sx * (ww / 2 + 0.30), wall_y - 0.09, wz + 0.12), "curtain", bevel=0.03)
    return (wx, wz, ww, wh)

def clubhouse_set(wall_y=4.0, table=(0.6, 2.7), window_x=-2.8, balloons=((-5.4, 2.9), (5.0, 2.8)), light=(50.0, 32.0, 2.0), clock_x=3.4):
    """The clubhouse of Sukha Samsara Apartments: a tiled floor with a rug, a peach back wall with a window onto the
    garden, bunting, balloons and a clock, side walls, white plastic chairs, and a long table in a white cloth with a
    tea flask, cups, a cake and plates of bondas. The walls and the ceiling cast no shadow, so the sun (sky_and_sun())
    lights the room, with a key from each side of the cameras (stage_light(*light)), so every face is lit. The
    clock, the balloons and the window frame are marked "against_heads": check_scene.py reports any shot where one is
    seen right against a head. Cameras look toward +Y, at the back wall (the front wall, with the door, is for reverse
    shots). Returns a dict: wall_y (the back wall's face), window (x, z, width, height, or None), table (the middle of
    the table), table_top (the height things stand on), table_size. table, window_x and balloons ((x, z) of each bunch
    of three) move the table, the window and the balloons, so a scene can keep them out from behind its people's heads;
    window_x=None leaves the window out (in some shot its frame came behind a head wherever it was: row 105)."""
    W = 14.0; out = {"wall_y": wall_y}; stage_light(*light)
    box("floor", (W, 12.0, 0.1), (0, 0, -0.05), "tile")
    walls = [box("back_wall", (W, 0.2, 7.0), (0, wall_y + 0.1, 3.5), "wall_peach")]
    walls += [box(f"side_wall{sx}", (0.2, 12.0, 7.0), (sx * 7.0, -2.0, 3.5), "wall_peach") for sx in (-1, 1)]
    walls += [box("front_wall", (W, 0.2, 7.0), (0, -8.1, 3.5), "wall_peach"),        # behind the cameras, for the reverse shots
              box("ceiling", (W, 12.0, 0.1), (0, -2.0, 4.65), "ceiling")]                 # so no camera sees the sky
    box("door", (1.1, 0.06, 2.3), (-3.0, -7.98, 1.15), "wood", bevel=0.02)
    for o in walls:                                                       # walls and ceiling: seen, but the sun shines through them
        try: o.visible_shadow = False
        except Exception: pass
    box("skirting", (W, 0.04, 0.14), (0, wall_y - 0.02, 0.07), "skirting")
    box("rug", (4.6, 3.4, 0.012), (0.4, 0.6, 0.006), "rug"); box("rug_inner", (4.2, 3.0, 0.014), (0.4, 0.6, 0.007), "rug_inner")
    wx, wz, ww, wh, t = window_x, 1.95, 2.2, 1.7, 0.08                  # the window, left of the middle (None: no window)
    out["window"] = None if wx is None else _window(wall_y, wx, wz, ww, wh, t)
    cols = ("flag_red", "flag_yellow", "flag_blue", "flag_green")         # bunting: two strings, each sagging a little
    for j, (x0, x1) in enumerate(((-4.6, 0.4), (0.4, 5.4))):
        tops = [(x0 + (x1 - x0) * i / 9, wall_y - 0.06, 3.45 - 0.30 * math.sin(math.pi * i / 9)) for i in range(10)]
        for i in range(9):
            place_rod(rod(f"bunting{j}_{i}", "dark", 0.012), tops[i], tops[i + 1])
            mid = [(a + b) / 2 for a, b in zip(tops[i], tops[i + 1])]
            pennant(f"pennant{j}_{i}", 0.32, 0.38, mid, cols[(i + j) % 4])
    for j, (bx, bz) in enumerate(balloons):                                # balloons, in threes
        for i, (dx, dz, c) in enumerate(((-0.22, 0.0, "flag_red"), (0.22, 0.05, "flag_blue"), (0.0, 0.36, "flag_yellow"))):
            ball(f"balloon{j}_{i}", 0.22, (bx + dx, wall_y - 0.30, bz + dz), c, squash=(1, 0.9, 1.18))["against_heads"] = "balloon"
            box(f"balloon_string{j}_{i}", (0.01, 0.01, 0.75), (bx + dx * 0.5, wall_y - 0.30, bz + dz - 0.62), "dark")
    cx, cz = clock_x, 3.05                                                 # the clock, high up: ten past two
    for o in (tube("clock", 0.26, 0.05, (cx, wall_y - 0.03, cz), "white", axis="Y"), tube("clock_rim", 0.29, 0.04, (cx, wall_y - 0.015, cz), "dark", axis="Y")):
        o["against_heads"] = "clock"
    box("clock_minute", (0.02, 0.02, 0.20), (cx + 0.10 * math.sin(1.05), wall_y - 0.07, cz + 0.10 * math.cos(1.05)), "dark").rotation_euler = (0, 1.05, 0)
    box("clock_hour", (0.028, 0.02, 0.13), (cx + 0.065 * math.sin(1.13), wall_y - 0.065, cz + 0.065 * math.cos(1.13)), "dark").rotation_euler = (0, 1.13, 0)
    tx, ty = table; TW, TD, TH = 3.0, 0.9, 0.86                           # the long table in its cloth
    blocks("table_legs", [((0.07, 0.07, TH - 0.02), (sx * (TW / 2 - 0.12), sy * (TD / 2 - 0.12), (TH - 0.02) / 2)) for sx in (-1, 1) for sy in (-1, 1)],
           "wood", loc=(tx, ty, 0))
    box("tablecloth", (TW + 0.06, TD + 0.06, 0.28), (tx, ty, TH + 0.02 - 0.14), "cloth", bevel=0.01)
    box("tablecloth_border", (TW + 0.075, TD + 0.075, 0.05), (tx, ty, TH + 0.02 - 0.255), "cloth_border")
    top = TH + 0.02; out.update(table=(tx, ty), table_top=top, table_size=(TW, TD))
    flask("flask", (tx - 1.15, ty + 0.12, top))
    for i in range(5): cup(f"table_cup{i}", loc=(tx - 0.85 + 0.14 * i, ty - 0.22, top))
    plate_of_bondas("plate0", (tx + 0.05, ty + 0.06, top)); plate_of_bondas("plate1", (tx + 0.72, ty - 0.12, top))
    cake = tube("cake", 0.17, 0.12, (tx + 1.18, ty + 0.05, top + 0.06), "cake"); tube("cake_icing", 0.172, 0.025, (0, 0, 0.06), "icing", cake)
    for i, (x, y, turn) in enumerate(((-4.6, 3.3, 0.0), (-3.9, 3.35, 0.15), (4.6, 3.1, -0.2))):    # chairs along the wall
        c = blocks(f"chair{i}", [((0.48, 0.46, 0.05), (0, 0, 0.47)), ((0.48, 0.05, 0.50), (0, 0.22, 0.74))]
                   + [((0.045, 0.045, 0.47), (sx * 0.2, sy * 0.19, 0.235)) for sx in (-1, 1) for sy in (-1, 1)], "chair", loc=(x, y, 0), bevel=0.01)
        c.rotation_euler = (0, 0, turn)
    return out

# ---- pose-style helpers: for scene scripts that set every object from the time, frame by frame (no keyframes) ----
def smooth(t, t0, t1):
    """0 before t0, 1 after t1, an eased ramp between."""
    if t1 <= t0: return 1.0 if t >= t1 else 0.0
    u = min(max((t - t0) / (t1 - t0), 0.0), 1.0); return u * u * (3 - 2 * u)

def lerp(a, b, u):
    return tuple(x + (y - x) * u for x, y in zip(a, b)) if isinstance(a, (tuple, list, Vector)) else a + (b - a) * u

def on(t, a, b, up=0.4, down=0.4):
    """0..1 at time t: on from a until b, eased in over `up` seconds (centred on a) and out over `down` (centred on b):
    the weight of a gesture or a look that comes and goes. A big move, such as an arm from its side to high up, needs
    0.6 s or more; check_scene.py reports any part that turns more than 30 degrees in one frame."""
    return smooth(t, a - up / 2, a + up / 2) * (1 - smooth(t, b - down / 2, b + down / 2))

def travel(t, t0, t1, ta=0.3, tb=0.3):
    """0..1 for something that sets off at t0 and arrives at t1, speeding up for ta seconds and slowing down for tb."""
    T, x = t1 - t0, t - t0; vmax = 1.0 / (T - ta / 2 - tb / 2)
    if x <= 0: return 0.0
    if x >= T: return 1.0
    if x < ta: return vmax * x * x / (2 * ta)
    if x < T - tb: return vmax * (x - ta / 2)
    return 1.0 - vmax * (T - x) ** 2 / (2 * tb)

def steps(d, D, step):
    """Feet for someone who has gone d of D metres in a straight line: for each foot, (metres ahead of the hip, 0..1 how
    high in its swing). A planted foot stays on its spot on the ground, so nothing slides. Starts and ends feet together:
    the strides are stretched a little to fit D, and the last step brings the trailing foot up beside the other (row
    116: a walk that ended with one foot a step behind snapped that leg forward when the next walk began)."""
    if D < 1e-9: return [(0.0, 0.0), (0.0, 0.0)]
    m = max(1, round(D / step)); h = D / (2 * m)              # m strides; the m-th puts a foot down at D, then the other comes
    edges = [0.0] + [(2 * k - 1) * h for k in range(1, m + 1)] + [D]
    pos, swing, d = [0.0, 0.0], 1, min(max(d, 0.0), D)
    for a, b in zip(edges, edges[1:]):
        target = min(b + h, D)
        if d >= b - 1e-12:
            pos[swing] = target; swing = 1 - swing; continue
        u = (d - a) / (b - a)
        out = [(pos[0] - d, 0.0), (pos[1] - d, 0.0)]
        out[swing] = (pos[swing] + (target - pos[swing]) * u * u * (3 - 2 * u) - d, math.sin(math.pi * u))
        return out
    return [(pos[0] - d, 0.0), (pos[1] - d, 0.0)]

def walk(parts, d, D, step, leg=0.82, lift=0.12):
    """Pose the legs of a person() who has gone d of D metres. Returns (how far to lower the root so the planted foot
    stays on the ground, the feet from steps()). Arms are left to the scene."""
    scale = parts["root"].scale[0]; L = leg * scale; feet = steps(d, D, step); drop = 0.0
    for sx, (off, up) in zip((-1, 1), feet):
        a = math.asin(max(-1.0, min(1.0, off / L)))
        parts[f"leg{sx}"].rotation_euler = (-a, 0, 0)
        parts[f"leg{sx}"].location.z = leg + up * lift / scale            # a swinging leg tucks up into the body
        parts[f"leg{sx}"]["planted"], parts[f"leg{sx}"]["walking"] = int(up == 0.0), int(0.0 < d < D)   # for check_scene.py
        if up == 0.0: drop = max(drop, L * (1 - math.cos(a)))
    return drop, feet

def trot(parts, d, cycle=0.85, swing=0.75):
    """Swing a biscuit()'s legs for d metres run: diagonal pairs together, one full swing every cycle metres."""
    for (sx, sy), leg in parts["legs"].items():
        leg.rotation_euler = (swing * math.sin(2 * math.pi * d / cycle) * (1 if sx * sy > 0 else -1), 0, 0)

def path(points, n=40):
    """A smooth curve through 2D points. Returns (length, f); f(s) gives (x, y, heading) s metres along it."""
    P = [Vector(p) for p in points]; P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]
    pts = []
    for i in range(1, len(P) - 2):
        for k in range(n):
            u = k / n
            pts.append(0.5 * (2 * P[i] + (P[i + 1] - P[i - 1]) * u + (2 * P[i - 1] - 5 * P[i] + 4 * P[i + 1] - P[i + 2]) * u * u
                              + (3 * P[i] - P[i - 1] - 3 * P[i + 1] + P[i + 2]) * u ** 3))
    pts.append(P[-2]); acc = [0.0]
    for a, b in zip(pts, pts[1:]): acc.append(acc[-1] + (b - a).length)
    def f(s):
        s = min(max(s, 0.0), acc[-1]); i = min(max(bisect.bisect_right(acc, s) - 1, 0), len(pts) - 2)
        p = pts[i].lerp(pts[i + 1], (s - acc[i]) / max(acc[i + 1] - acc[i], 1e-9)); a = pts[max(i - 2, 0)]; b = pts[min(i + 3, len(pts) - 1)]
        return p.x, p.y, math.atan2(b.x - a.x, -(b.y - a.y))
    return acc[-1], f

def mouth(parts, amount, wide=0.0):
    """Open the mouth: 0 closed, 1 wide open. wide > 0 stretches it (i, e), wide < 0 rounds it (u, o)."""
    m = parts.get("mouth")
    if m: m.scale = ((1 - 0.2 * amount) * (1 + 0.3 * wide * amount), 1, 1 + 2.6 * amount * (1 - 0.3 * wide))

def smile(parts, on=True):
    """The upturned corners of the mouth. Turn them off when someone is scared or worried."""
    for c in parts.get("corners") or []:
        if c: c.scale = (1, 1, 1) if on else (1e-4, 1e-4, 1e-4)

def eyes(parts, t, look=(0.0, 0.0), wide=0.0, blink=True):
    """A grown-up's eyes (person(face={...})): look = (side, up), each -1..1, moves the pupils inside the eye whites
    (side plus: toward her own left, which is the picture's right when she faces us); wide 0..1 opens the eyes and lifts
    the brows (surprise, shock); and she blinks every 3.2 to 4.6 seconds at her own times (her seed), so nobody stares
    like a doll. Call it every frame for every grown-up. A child's face has no such parts and is left as approved."""
    face = parts.get("face")
    if not face: return
    k = 1.7 * parts.get("seed", 0); shut = 0.0
    if blink:
        period = 3.2 + 1.4 * (0.5 + 0.5 * math.sin(3.1 * k)); u = (t + 0.61 * k) % period
        if u < 0.16: shut = math.sin(math.pi * u / 0.16)              # four frames: down and up again
    lx, lz = max(-1.0, min(1.0, look[0])), max(-1.0, min(1.0, look[1]))
    for sx, e in face["eyes"].items():
        r = e["rest"]; w, p, kaj = e["white"], e["pupil"], e["kajal"]
        open_ = max(0.06, (1.0 + 0.3 * wide) * (1.0 - shut))
        w.scale = (1.0 + 0.06 * wide, 1.0, open_)
        p.location = r[p.name] + Vector((0.018 * lx, 0.0, (0.010 if lz > 0 else 0.002) * lz))   # always inside the white
        p.scale = (1.0, 1.0, max(1e-4, (1.0 + 0.15 * wide) * (1.0 - shut)))
        kaj.location = r[kaj.name] + Vector((0.0, 0.0, 0.012 * wide - 0.046 * shut))            # the lid line comes down to blink
        for b in e["brows"]: b.location = r[b.name] + Vector((0.0, 0.0, 0.025 * wide))

def shake_head(t, a, b, amount=0.16, rate=1.6):
    """A shake of the head from a to b seconds ("no", "what a cheat"), for gaze()'s turn: whole swings that grow from
    still and die away to still. Slow enough for 24 pictures a second: at 2.2 swings a second, cut off by a fade, the
    head moved in one frame three times as far as in the frames round it (check_scene.py's jerks, row 123)."""
    if not a < t < b: return 0.0
    u = (t - a) / (b - a)
    return amount * math.sin(2 * math.pi * max(1, round((b - a) * rate)) * u) * math.sin(math.pi * u) ** 2

def gaze(parts, p, t, nod=0.0, turn=0.0, wide=0.0, w=1.0, blink=True, head=0.55):
    """Look at point p (in the root's parent frame: the world for anyone standing on the floor), or along a chain of
    looks [p0, (p1, w1), (p2, w2), ...]: each later look takes over by its weight 0..1, and the change from one look to
    the next is blended as angles, never as points (a point slid from someone on her right to someone on her left passes
    through her own head, and the head spins round in a frame). The head turns `head` of the way, as far as a neck goes
    (head_toward()), and a grown-up's eyes take the rest and blink (eyes()). Half way, as actors do, so a face stays
    three-quarter to the camera while she looks at someone beside her (two heads turned fully to each other are two
    profiles). nod and turn add to the head (a nod down at a phone, a shake of the head); wide opens the eyes; w blends
    from looking straight ahead (0) to the look (1). Call it after the root is placed and before idle()."""
    def angles(q): return head_toward(parts, q) + head_toward(parts, q, nod=(-1.5, 1.5), turn=3.1)   # the head's, the eyes'
    chain = p if isinstance(p, list) else [p]
    a = angles(chain[0])
    for q, k in chain[1:]:
        if k > 0.0: a = tuple(x + (y - x) * min(k, 1.0) for x, y in zip(a, angles(q)))
    n, tz, nf, tf = a
    parts["head"].rotation_euler = (w * n + nod, 0.0, w * head * tz + turn)
    eyes(parts, t, look=(w * (tf - head * tz) / 0.35, w * (n - nf) / 0.3), wide=wide, blink=blink)

def eating(t, k=0.0, every=4.6, bite=1.1):
    """Someone who keeps eating (Vimala, in every episode): (hand, chew) at time t. hand 0..1 brings the hand with the
    food to the mouth (the weight of gesture "hand_to_mouth") for a bite every `every` seconds, at her own times (k: her
    seed); chew 0..1 is how far the mouth moves (mouth()) for a while after each bite."""
    u = (t + 1.3 * k) % every
    hand = smooth(u, 0.0, 0.35) * (1 - smooth(u, 0.65, bite))
    chew = smooth(u, 0.6, 0.8) * (1 - smooth(u, 2.4, 2.8)) * abs(math.sin(2 * math.pi * 2.2 * u))
    return hand, chew

def speaking(t, spans, rate=3.6):
    """How open the mouth is at time t for someone who speaks during spans [(start, end), ...]: a steady rhythm. Use
    Voices (below) instead when the recorded lines exist, so the mouth follows the real sound."""
    for a, b in spans:
        if a <= t <= b: return 0.15 + 0.85 * (1 - math.cos(2 * math.pi * rate * (t - a))) / 2
    return 0.0

def voice_curve(path, fps=100, lead=0.04):
    """How open a mouth is, and how wide, every 1/fps second of one recorded line (a 16-bit wav), from the sound itself:
    loudness opens it; a brighter sound than the speaker's usual (i, e, s) widens it, a darker one (u, o) rounds it.
    Works for any language and needs nothing installed (Rhubarb, the usual tool, has no Mac build for Apple chips).
    The mouth moves `lead` seconds before the sound, as animators do. Returns (fps, opens, wides)."""
    import wave
    import numpy as np
    with wave.open(path) as w:
        sr, ch, sw, n = w.getframerate(), w.getnchannels(), w.getsampwidth(), w.getnframes()
        a = np.frombuffer(w.readframes(n), {2: np.int16, 4: np.int32}[sw]).astype(np.float32).reshape(-1, ch).mean(1)
    a = a / float(2 ** (8 * sw - 1)); hop = sr // fps; win = 2 * hop
    if len(a) < win: return fps, [0.0], [0.0]
    nfr = (len(a) - win) // hop + 1
    frames = np.stack([a[i * hop:i * hop + win] for i in range(nfr)]) * np.hanning(win)
    db = 20 * np.log10(np.sqrt((frames ** 2).mean(1)) + 1e-9); top = np.percentile(db, 95)
    opens = np.clip((db - (top - 28.0)) / 22.0, 0.0, 1.0) ** 1.3                  # 28 dB under the loud parts is shut
    spec = np.abs(np.fft.rfft(frames, axis=1)); freq = np.fft.rfftfreq(win, 1.0 / sr); band = (freq > 150) & (freq < 5000)
    bright = (spec[:, band] * freq[band]).sum(1) / (spec[:, band].sum(1) + 1e-9)
    voiced = opens > 0.2
    usual = float(np.median(bright[voiced])) if voiced.any() else 1500.0
    wides = np.clip((bright - usual) / 500.0, -1.0, 1.0) * (opens > 0.05)
    o_out, w_out, o, wv = [], [], 0.0, 0.0
    for x, y in zip(opens, wides):                     # a jaw opens fast and closes a little slower
        o += (x - o) * (0.65 if x > o else 0.35); wv += (y - wv) * 0.3; o_out.append(float(o)); w_out.append(float(wv))
    k = int(round(lead * fps))                         # (each value sits half a window late, and the smoothing lags as much again)
    return fps, o_out[k:] + [0.0] * k, w_out[k:] + [0.0] * k

class Voices:
    """Mouths that follow the recorded lines. lines is timeline.json's "lines": {id: {"who", "start", "end"}}; the
    sound of each is folder/<id>.wav, which the mix places at its start and never stretches. groups (the series'
    cast.json "_groups") names who says a line spoken together, such as {"padma_saroja": ["padma", "saroja"]}; left out, it is read
    from the series' cast.json, so every scene's chorus moves every mouth in it.
    voices(t, who) gives (open, wide) for whoever is speaking at t; voices.line(t, id) for one line;
    voices.during(t, who) is 1 while that person has a line and eases to 0 between lines (for gestures);
    voices.pieces(id) gives when each part of a line spoken in parts (a written "..." pause) starts and ends."""
    def __init__(self, folder, lines, groups=None):
        import os, json
        if groups is None:                                   # the series' cast.json, two folders up from <episode>/voice
            cast = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(folder))), "cast.json")
            groups = json.load(open(cast, encoding="utf-8")).get("_groups", {}) if os.path.exists(cast) else {}
        self.lines, self.curves, self.groups, self.folder = lines, {}, groups, folder
        for lid in lines:
            p = os.path.join(folder, lid + ".wav")
            if os.path.exists(p): self.curves[lid] = voice_curve(p)
    def line(self, t, lid):
        v, c = self.lines[lid], self.curves.get(lid)
        if not c or not (v["start"] <= t <= v["end"] + 0.1): return 0.0, 0.0
        fps, op, wd = c; i = int(round((t - v["start"]) * fps))
        return (op[i], wd[i]) if 0 <= i < len(op) else (0.0, 0.0)
    def says(self, line_who, who):
        return line_who == who or who in self.groups.get(line_who, ())
    def __call__(self, t, who):
        got = [self.line(t, lid) for lid, v in self.lines.items() if self.says(v["who"], who) and v["start"] <= t <= v["end"] + 0.1]
        return max(got) if got else (0.0, 0.0)
    def nod(self, t, who, amount=0.06, span=0.3):
        """How far the head of someone speaking dips with her voice, in radians, for gaze(nod=...): her loudness smoothed
        over `span` seconds, so the head moves with the phrase and never with each syllable (row 116: a head that nodded
        with the mouth's own opening jumped in one frame at every loud syllable)."""
        k = 9; ws = [1 - abs(2 * i / (k - 1) - 1) for i in range(k)]
        return amount * sum(w * self(t + span * (i / (k - 1) - 0.5), who)[0] for i, w in enumerate(ws)) / sum(ws)
    def during(self, t, who, ease=0.15):
        return max([smooth(t, v["start"] - ease, v["start"] + ease) * (1 - smooth(t, v["end"] - ease, v["end"] + ease))
                    for v in self.lines.values() if self.says(v["who"], who)] or [0.0])
    def _floor(self, t, ease=0.3, lag=0.0):
        order = sorted(self.lines.values(), key=lambda v: v["start"]); w = {}
        for i, v in enumerate(order):
            nxt = order[i + 1]["start"] if i + 1 < len(order) else 1e9
            on = smooth(t, v["start"] - ease + lag, v["start"] + lag) * (1 - smooth(t, nxt - ease + lag, nxt + lag))
            for n in (self.groups.get(v["who"]) or [v["who"]]) if on > 0 else ():
                if on > w.get(n, (0.0, 0.0))[0]: w[n] = (on, v["start"])
        return w
    def speakers(self, t, ease=0.3):
        """Who holds the floor at time t: {name: 0..1}, whoever is speaking or spoke last, until the next line starts (so
        nobody looks away in a pause), each change eased over `ease` seconds; a line said together counts for each."""
        return {n: x for n, (x, _) in self._floor(t, ease).items()}
    def listen(self, t, me, heads, default, lag=0.0):
        """Where `me` looks while others talk, as a chain of looks for gaze(): at whoever holds the floor (speakers()),
        never at herself, and at `default` (a point: whom she is talking to) while she speaks or nobody else does. Whoever
        took the floor last comes last, so the look passes from one to the next. Add later looks to the chain:
        listen(...) + [(point, weight), ...]. heads: {name: head point}. lag: seconds after a line starts that heads
        turn to it (0: they have turned as it starts; 0.35 with a cut just before each line, so no head is turning
        across the cut)."""
        w = sorted(((s, n, x) for n, (x, s) in self._floor(t, lag=lag).items() if n != me and n in heads))
        return [Vector(default)] + [(Vector(heads[n]), x) for s, n, x in w]
    def pieces(self, lid):
        import os, wave
        v, ps = self.lines[lid], []
        while os.path.exists(p := os.path.join(self.folder, f"{lid}_piece{len(ps) + 1}.wav")):
            with wave.open(p) as w: ps.append(w.getnframes() / w.getframerate())
        if len(ps) < 2: return [(v["start"], v["end"])]
        gap, out, t = max(0.0, (v["end"] - v["start"] - sum(ps)) / (len(ps) - 1)), [], v["start"]
        for d in ps: out.append((t, t + d)); t += d + gap
        return out

# ---- arms: aimed by direction, and never into a body --------------------------------------------------------------
# A person()'s arm turns about its shoulder at (sx*0.42, 0, 1.44) in the figure's own frame, where -Y is the way it
# faces, +X is its left and +Z is up; the hand's middle is 0.72 down the arm. Euler (a, b, 0) on an arm points it along
# (-cos a sin b, sin a, -cos a cos b): b = -sx*angle raises it out to the side and up (the way to lift an arm: never
# b = +sx*angle, which sweeps the hand across the chest and through the head), and a = -angle swings it forward and up.
SHOULDER_X, SHOULDER_Z = 0.42, 1.44
BODY = [((0.0, 0.0, 1.80), (0.27, 0.25, 0.30)),       # head with its hair, cap or goggles: (middle, half-size)
        ((0.0, 0.0, 1.14), (0.30, 0.17, 0.34)),       # torso
        ((0.0, 0.0, 0.42), (0.29, 0.15, 0.40))]       # legs
SKIRT = ((0.0, 0.0, 0.74), (0.37, 0.23, 0.20))
ARM_PTS = ([((x, y, -k), 0.012) for k in (0.25, 0.42, 0.58) for x in (-0.10, 0.10) for y in (-0.11, 0.11)]     # the corners of the arm
           + [((x, y, -k), 0.012) for k in (0.66, 0.80) for x in (-0.095, 0.095) for y in (-0.10, 0.10)])    # and of the hand
FINGER_PTS = ([((x, y, -0.89), 0.012) for x in (-0.088, 0.088) for y in (-0.065, 0.05)]     # fingertips (_fingers()), in the arm's frame
              + [((x, -0.081, -0.823), 0.012) for x in (-0.137, 0.137)]                   # the thumb's tip, open, on either side
              + [((x, -0.13, -0.77), 0.012) for x in (-0.12, 0.12)])                      # and gripping
CLEAR = 0.015                                          # metres (in the figure's own size) kept between a hand and a body
SOFT = 0.25                                            # a hand this near someone else starts to ease round them, so it never snaps away
PERSON_BALLS = [((0.0, 0.0, 1.80), 0.36), ((0.0, 0.0, 1.14), 0.38)]   # a person's head and body as balls, for others' keep_clear()

def euler_for(d, near=(0.0, 0.0)):
    """Euler angles (a, b) that point an arm along direction d. Of the ways to do it (out to the side and up, or forward
    and over), the one nearest `near` comes back, so going from `near` to it is a short, smooth swing."""
    d = Vector(d).normalized(); a = math.asin(max(-1.0, min(1.0, d.y))); b = math.atan2(-d.x, -d.z)
    wrap = lambda x: near[1] + (x - near[1] + math.pi) % (2 * math.pi) - math.pi
    return min(((a, wrap(b)), (math.pi - a, wrap(b + math.pi)), (-math.pi - a, wrap(b + math.pi))),
               key=lambda c: abs(c[0] - near[0]) + abs(c[1] - near[1]))

def frame_of(root):
    """The matrix of a figure's root from the values set this frame (no scene update needed), in its parent's frame."""
    return Matrix.Translation(root.location) @ root.rotation_euler.to_matrix().to_4x4() @ Matrix.Diagonal((*root.scale, 1.0))

def toward(root, sx, p, lift=0.0):
    """The direction, in the figure's own frame, from its shoulder sx to point p (in root's parent frame: the world for
    anyone standing on the ground), tilted up by `lift` radians. Use it to point at something or reach for it."""
    d = frame_of(root).inverted() @ Vector(p) - Vector((sx * SHOULDER_X, 0.0, SHOULDER_Z)); flat = math.hypot(d.x, d.y)
    up = math.atan2(d.z, flat) + lift
    return Vector((d.x / max(flat, 1e-6) * math.cos(up), d.y / max(flat, 1e-6) * math.cos(up), math.sin(up)))

def _out_of(d, h, r):
    """For a point d from a box's middle (half-size h): None if it is clear by r + CLEAR, else the box's nearest face's
    outward direction, the shortest way out (beside a body: outward; in front: forward)."""
    o = [abs(d[i]) - h[i] for i in range(3)]
    if max(o) >= r + CLEAR: return None
    i = max(range(3), key=lambda j: o[j]); n = Vector((0.0, 0.0, 0.0)); n[i] = 1.0 if d[i] >= 0 else -1.0
    return n

def _blocked(sx, R, boxes, balls, pts, parts_=()):
    """None when the arm turned by R, and what its hand holds, keep clear of the body boxes, the balls and the guarded
    parts (each a box in its own frame: (to that frame, back to the figure's frame, middle, half-size)); otherwise the
    way to move the hand: straight away from a ball, or out through a box's nearest face."""
    s = Vector((sx * SHOULDER_X, 0.0, SHOULDER_Z))
    for q, r in pts:
        p = s + R @ Vector(q)
        for c, rad in balls:
            if (p - c).length < rad + r + CLEAR: return (p - c).normalized()
        for c, h in boxes:
            n = _out_of(p - Vector(c), h, r)
            if n is not None: return n
        for M, B, c, h in parts_:
            n = _out_of(M @ p - c, h, r)
            if n is not None: return (B @ n).normalized()
    return None

def guard(parts, *objs):
    """Tell the hand guard about parts that stick out of a figure's head or body, such as a cap and its brim, plaits or
    goggles: keep_clear() keeps hands out of them too, wherever the head turns. Builders call it for what they add."""
    for o in objs:
        vs = [v.co for v in o.data.vertices]
        lo = Vector([min(v[i] for v in vs) for i in range(3)]); hi = Vector([max(v[i] for v in vs) for i in range(3)])
        parts.setdefault("guard", []).append((o, (lo + hi) / 2, (hi - lo) / 2))

def _in_root(o, root):
    """The matrix of a part in its figure's root frame, from the values set this frame."""
    M = o.matrix_parent_inverse @ o.matrix_basis; p = o.parent
    while p is not None and p is not root: M = p.matrix_parent_inverse @ p.matrix_basis @ M; p = p.parent
    return M

def _free(sx, R, boxes, balls, pts, parts_=()):
    """The least turn of the arm from R, along the first way that works (straight away from what it hits, then out to
    the side, then up), that keeps it clear (a matrix): R itself if it is clear already, None if no way frees it."""
    push = _blocked(sx, R, boxes, balls, pts, parts_)
    if push is None: return R
    d0 = R @ Vector((0.0, 0.0, -1.0))
    for way in (push, Vector((sx * 0.55, -0.8, 0.2)).normalized(), Vector((0.0, -0.6, 0.8))):   # away, outward, upward
        turned = lambda k, way=way: d0.rotation_difference((d0 + way * k).normalized()).to_matrix() @ R
        free = lambda k: _blocked(sx, turned(k), boxes, balls, pts, parts_) is None
        lo, hi = 0.0, 3.0
        if not free(3.0):                # only someone else stands at the far end of this way: a small turn along it may
            if _blocked(sx, turned(3.0), boxes, [], pts, parts_) is not None: continue   # still free the arm, and beats the
            hi = next((k for k in (0.125 * i for i in range(1, 9)) if free(k)), None)   # next way's big swing (a resting arm
            if hi is None: continue                                                     # swung right forward for two frames,
            lo = hi - 0.125                                                             # row 118)
        for _ in range(12):
            mid = (lo + hi) / 2
            if free(mid): hi = mid
            else: lo = mid
        return turned(hi)              # the first way that works, in a fixed order, so the arm does not hop between ways
    return None

def _ease(sx, R, balls, pts):
    """Turn the arm smoothly away from anyone it comes within SOFT of: the nearer, the more. Every point of the arm that
    is near pushes, so the way it turns changes smoothly as they move."""
    s0 = Vector((sx * SHOULDER_X, 0.0, SHOULDER_Z)); push = Vector((0.0, 0.0, 0.0)); worst = 0.0
    for q, r in pts:
        p = s0 + R @ Vector(q)
        for c, rad in balls:
            v = p - c; into = rad + r + CLEAR + SOFT - v.length
            if into > 0: push += v.normalized() * into; worst = max(worst, into)
    if worst <= 0.0: return R
    d0 = R @ Vector((0.0, 0.0, -1.0)); across = push - d0 * push.dot(d0)      # only the part of the push across the arm turns it
    if across.x * sx < 0: across.x = 0.0                                      # never toward its own body: round the other way
    out = Vector((sx * 0.55, -0.8, 0.2)); out -= d0 * out.dot(d0)             # head-on, the arm goes out and forward instead,
    if out.length < 0.2: out = Vector((0.0, -0.6, 0.8)); out -= d0 * out.dot(d0)   # (or up, if it points that way already)
    w = min(max(1.0 - across.length / (0.5 * push.length), 0.0), 1.0)         # blending in smoothly as the push comes head-on
    way = (across.normalized() if across.length > 1e-9 else out.normalized()) * (1 - w) + out.normalized() * w
    u = min(worst / SOFT, 1.0); angle = u * u * (3 - 2 * u) * min(1.2, (worst + 0.05) / 0.72)
    return Matrix.Rotation(angle, 3, d0.cross(way).normalized()) @ R

def keep_clear(parts, others=()):
    """Turn each arm of a person() the least it takes to keep its hand, its arm and what the hand holds out of its own
    head, body, legs and skirt, and out of the heads and bodies of `others` (the parts of people, or the puppy, near). The
    turn starts from where the scene put the arm and keeps the arm's twist, so a hand comes to rest at a body, never
    in it. A hand coming within SOFT of someone else starts to turn away from them, the more the nearer, so it does
    not snap away in one frame. Parts that stick out (a cap, plaits) are kept clear too: see guard().
    It is a safety net: a gesture that would drive a hand deep into someone is a staging fault (stand them further
    apart, or pick another gesture; test_kit.py prints the room each gesture needs). The arm and hand are tested by their corners. Scenes call
    clear_all(), which calls this for everyone, last thing each frame."""
    root = parts["root"]; boxes = parts.get("body_boxes", BODY); balls = []
    guarded = [(m.inverted(), m.to_3x3(), c, h) for o, c, h in parts.get("guard", []) for m in [_in_root(o, root)]]
    if others and root.parent is None:
        inv, k = frame_of(root).inverted(), 1.0 / root.scale[0]
        for o in others:
            r = o["root"]
            if r.parent is not None: continue
            m = frame_of(r)
            for q, rad in o.get("balls", PERSON_BALLS):          # their head and their body, as balls
                balls.append((inv @ (m @ Vector(q)), rad * r.scale[0] * k))
    for sx in (-1, 1):
        if parts.get("level", {}).get(sx): _level(parts, sx)      # (after idle()'s sway, so the held cup is tested where it is)
        o = parts[f"arm{sx}"]; R = o.rotation_euler.to_matrix(); pts = parts.get("arm_pts", ARM_PTS) + _held(parts, sx)
        M = _ease(sx, R, balls, pts) if balls else R            # near someone: ease away, more the nearer they come
        H = _free(sx, M, boxes, balls, pts, guarded)            # and never in a body, its own or anyone's
        if H is not None: M = H
        if M is not R: o.rotation_euler = M.to_euler("XYZ", o.rotation_euler)
        if parts.get("level", {}).get(sx): _level(parts, sx)

def idle(parts, t, amount=1.0, seed=None):
    """The small movement of someone standing: the arms sway a little and the head turns now and then, by the figure's
    kind (adults less) and its own seed. It adds to the pose already set, so call it after arms() and before
    clear_all(). Nobody on screen is a statue. If a part was not set again since the last call, the old sway is taken
    off first, so it never adds up. (A dog's idle is part of dog_pose().)"""
    kind = KINDS[parts.get("kind", "child")]
    if kind["body"] != "person": return
    ph = 1.7 * (parts.get("seed", 0) if seed is None else seed); amount *= kind["idle"]
    sway = {f"arm{sx}": (amount * (0.06 * math.sin(2.7 * t + ph + sx) + 0.035 * math.sin(4.4 * t + 2 * ph)), amount * -sx * 0.045 * (1 + math.sin(2.1 * t + ph + 1.3 * sx)), 0.0)
            for sx in (-1, 1)}
    sway["head"] = (amount * 0.03 * math.sin(1.9 * t + 2 * ph), 0.0, amount * 0.07 * math.sin(1.3 * t + ph))
    last = parts.setdefault("_idle", {})                   # what idle() added last time, and what it left
    for part, d in sway.items():
        r = parts[part].rotation_euler
        if part in last and tuple(r) == last[part][0]:      # the scene did not set this part again since: take the old sway off first,
            r.x, r.y, r.z = (r[i] - last[part][1][i] for i in range(3))   # so the sway never adds up
        r.x, r.y, r.z = (r[i] + d[i] for i in range(3))
        last[part] = (tuple(r), d)

# ---- kinds and gestures: a movement is written once, here, and every figure of that kind gets it -----------------
# Three layers. KINDS says how a kind of body moves. CHARACTERS (with the builders) says who is which kind. A scene
# only says who does which gesture when, and where they stand. A fix goes in the lowest layer where it is true: how an
# arm waves is fixed in GESTURES, for everyone, never in one scene. After changing anything here run `factory.py kit`:
# tools/blender/test_kit.py plays every gesture on every character, and on an adult, and measures it.
KINDS = {
    "child": {"body": "person", "idle": 1.0, "pace": 1.0, "head": 1.0},     # children fidget, and wave and shake fast
    "adult": {"body": "person", "idle": 0.6, "pace": 0.8, "head": 0.86},    # grown-ups move less, and slower; a smaller head for the body
    "dog":   {"body": "dog",    "idle": 1.0, "pace": 1.0},
}

_s = math.sin
# name: f(sx, t, k, ...) -> (a, b), the angles of the arm on side sx at time t (seconds, already scaled by the kind's
# pace); k is the figure's own phase. a < 0 swings the arm forward and up; b = -sx*angle lifts it out to the side and up.
# Never write b = +sx*angle for an arm below shoulder height: that sweeps the hand across the chest and through the head.
# (Past straight forward-and-up, a < -pi/2, the sign turns over, so a blend into such a pose passes in front of the face:
# keep those for hands that belong there, like hands_by_face. To raise a hand high and out, use a large -sx*b instead.)
GESTURES = {
    "rest":          lambda sx, t, k: (0.0, -sx * 0.10),                                         # standing, arms a little out
    "fly":           lambda sx, t, k: (-2.9, sx * 0.10),                                         # flying: arms stretched ahead, a little apart
    "drive":         lambda sx, t, k, wrestle=0.0: (-1.25 + sx * 0.5 * wrestle * _s(9 * t + k), 0.0),   # hands on a wheel; wrestle 0..1 fights it
    "scared":        lambda sx, t, k: (-0.5 + 0.15 * _s(9 * t + k + 2 * sx), -sx * (2.75 + 0.12 * _s(9 * t + k + sx))),   # hands up and forward, shaking
    "arms_up":       lambda sx, t, k: (-0.35 + 0.15 * _s(12 * t + k + sx), -sx * (2.6 + 0.2 * _s(12 * t + k + sx))),    # both up in a V, shaking: "help!", "Minchu!"
    "hands_by_face": lambda sx, t, k: (-2.5 + 0.06 * _s(5 * t + k + sx), -sx * 0.15),          # worry, or "phew": hands up in front of the face
    "cheer":         lambda sx, t, k: (-0.3, -sx * 2.7),                                         # arms straight up
    "shrug":         lambda sx, t, k: (-0.2, -sx * (0.45 + 0.25 * _s(3 * t + k))),
    "hand_to_mouth": lambda sx, t, k: (-2.2, -sx * 0.05),                                        # a giggle behind a hand
    "wave":          lambda sx, t, k: (-0.35, -sx * (2.6 + 0.3 * _s(7 * t + k + sx))),          # one hand high, side to side
    "calm_down":     lambda sx, t, k: (-0.6, -sx * 2.55),                                        # one open hand up, forward and out: "it's all right"
    "stop":          lambda sx, t, k: (-1.45, -sx * 0.3),                                        # an open hand pushed forward at chest height: "wait!"
                                                                                                 # (it stays in a two-shot; calm_down goes out of it)
    "flap":          lambda sx, t, k: (-0.9 - 0.25 * _s(10 * t + k), -sx * 0.55),                # "go on!": a hand flaps forward
    "reach_out":     lambda sx, t, k: (0.0, -sx * 1.3),                                          # an arm out to the side, after someone
    "fist_pump":     lambda sx, t, k: (-0.65 - 0.3 * _s(11 * t + k), -sx * 2.45),                # a boast: a fist punches the air
    "fist_up":       lambda sx, t, k, shake=0.0: (-0.25, -sx * (2.75 + 0.15 * shake * _s(6 * t + k))),   # one fist held high
    "hold_high":     lambda sx, t, k, shake=0.0: (0.0, -sx * (2.53 + 0.15 * shake * _s(5 * t + k))),    # something held straight up at the side
    "arms_out":      lambda sx, t, k, swing=0.0: (0.3 - sx * 0.75 * swing, -sx * 1.25),          # out to the sides: casting light, holding a net
    "present":       lambda sx, t, k: (-0.55 + 0.05 * _s(4 * t + k), -sx * (0.8 + 0.06 * _s(4 * t + k + sx))),   # "look at this!": an open hand out to the side, showing off
    "explain":       lambda sx, t, k: (-0.75 + 0.12 * _s(5 * t + k), -sx * (0.32 + 0.08 * _s(3.5 * t + k + sx))),   # talking with a hand, in front
    "hold_up":       lambda sx, t, k: (-1.45, -sx * 0.12),                                       # something held out in front at chest height, to show it
}

ONLY_IF = {"fly": "fly"}           # gestures only some characters do: the ability a character's "can" must list

def gesture(g, sx, t=0.0, k=0.0, **kw):
    """The angles (a, b) of gesture g for the arm on side sx: a name in GESTURES, a pair (a, b), or f(sx) -> (a, b) for
    what only this moment needs (pointing at one spot: point_at())."""
    if isinstance(g, str): return GESTURES[g](sx, t, k, **kw)
    return g(sx) if callable(g) else (g[0], g[1])

def arms(parts, t, *layers, base="rest"):
    """Pose both arms of a person() for time t from gestures, blended in order, each on top of the last, from the arm at
    rest or, for a hand that holds something, from the way that thing is carried (hold()). A layer is
    (gesture, weight 0..1) for both arms, (gesture, weight, sx) for one arm (sx 0: both), or (gesture, weight, sx,
    {options}). The figure's kind sets the pace and its seed the phase: a child waves faster than an adult, and two
    children never wave as one. Then swing_arms() if walking, idle(), and clear_all() last thing in the frame.
    (A change between an arm-up gesture and fly sweeps the arm forward and up again: give it 0.8 s or more.)"""
    kind = KINDS[parts.get("kind", "child")]; tt = t * kind["pace"]; k = 1.7 * parts.get("seed", 0)
    for sx in (-1, 1):
        e = gesture(base, sx, tt, k)
        c = parts.get("carry", {}).get(sx)                  # a hand that holds something carries it its own way (hold())
        if c and base == "rest":
            f = gesture(c[0], sx, tt, k); e = (e[0] + (f[0] - e[0]) * c[1], e[1] + (f[1] - e[1]) * c[1])
        top = ("", 0.0)                                     # the arm's strongest gesture now, for check_scene.py
        for layer in layers:
            g, w = layer[0], min(layer[1], 1.0); side = layer[2] if len(layer) > 2 else 0; kw = layer[3] if len(layer) > 3 else {}
            if w <= 0.0 or (side and side != sx): continue
            f = gesture(g, sx, tt, k, **kw)
            e = (e[0] + (f[0] - e[0]) * w, e[1] + (f[1] - e[1]) * w)
            if w > top[1]: top = (g if isinstance(g, str) else "point", w)
        arm = parts[f"arm{sx}"]; arm.rotation_euler = (e[0], e[1], 0.0)
        arm["gesture"], arm["gesture_w"] = top                  # ("gestures out of the picture": a gesture must be seen)
        if parts.get("level", {}).get(sx): _level(parts, sx)       # a wrist that keeps a cup or a plate upright

def point_at(parts, sx, p, lift=0.0, near=None):
    """The angles that point arm sx of a person() at point p (world), tilted up by lift radians: a layer for arms().
    Of the ways to point there, the one nearest `near` comes back (see euler_for). By default `near` follows only how
    high the thing is above the shoulder: forward for something low, out at the side and up for something high (the
    safe way up, see GESTURES). Turning on the spot never changes that height, so the arm never flips in one frame
    between two equally near ways while its owner turns or the thing moves round her (a fixed near does, for
    anything high up)."""
    d = toward(parts["root"], sx, p, lift)
    if near is None:
        u = smooth(d.z, -0.1, 0.5); near = (-1.2 * (1 - u), -sx * (0.3 + 1.7 * u))
    return euler_for(d, near)

def reach_for(parts, sx, p, t, short=0.25, tug=0.08, rate=2.2):
    """Arm sx of a person() reaching for point p (world) that she cannot get, such as a phone held up out of reach: aimed
    at a spot `short` metres below it, so her hand stays clear of the thing and of whoever holds it, and jabbing up
    toward it and back `rate` times a second (at her own times: her seed), so a long reach is never still. A layer for
    arms() (row 117: aimed at the phone itself, Padma's fist covered it and the two held one pose for 3.5 s)."""
    jab = tug * max(0.0, math.sin(2 * math.pi * rate * t + 1.7 * parts.get("seed", 0))) ** 2
    return point_at(parts, sx, Vector(p) - Vector((0.0, 0.0, short - jab)))

def head_toward(parts, p, nod=(-0.25, 0.35), turn=1.0):
    """The (nod, turn) of a person()'s head, in radians, that looks at point p (in the root's parent frame: the world for
    anyone standing on the floor), no further than a neck goes: a nod between nod[0] (up) and nod[1] (down), a turn of
    up to `turn` either way; past that, turn the body (turn_to). The scene sets the head's rotation_euler to
    (nod, 0, turn), blended as the moment needs, before idle()."""
    d = frame_of(parts["root"]).inverted() @ Vector(p) - parts["head"].location
    return (max(nod[0], min(nod[1], -math.atan2(d.z, math.hypot(d.x, d.y)))), max(-turn, min(turn, math.atan2(d.x, -d.y))))

def turn_to(frm, p):
    """The turn about Z (a root's rotation_euler.z) that faces a figure standing at frm toward point p. Figures face -Y."""
    return math.atan2(p[0] - frm[0], -(p[1] - frm[1]))

def turn_between(a, b, w):
    """A heading (radians) the fraction w of the way from heading a to heading b, the short way round."""
    return a + ((b - a + math.pi) % (2 * math.pi) - math.pi) * w

def cheat(frm, to, w, front=0.0):
    """The heading of someone standing at frm who turns to someone at `to` but stays open the fraction w of the way to
    `front`, the cameras' side (0.0 faces -Y), as actors "cheat out" on a stage: two who talk show both their faces,
    never two profiles. w=0 faces `to` squarely; w=1 faces the front. gaze() then turns the head half the rest."""
    return turn_between(turn_to(frm, to), front, w)

def walk_between(parts, a, b, t, t0, t1, step=0.55, ground=0.0, ease=(0.35, 0.4)):
    """Someone who walks in a straight line from spot a to spot b (x, y) between t0 and t1: the root goes along the line
    with travel() (it sets off and slows down, never stops dead), the legs step with walk() so each planted foot stays
    on its spot, and the root is lowered as walk() says. Before t0 she stands at a, after t1 at b. The scene turns her
    (rotation_euler.z, usually turn_to(a, b) on the way). Returns (feet, speed 0..1 of her top speed) for swing_arms()."""
    D = math.dist(a, b); u = travel(t, t0, t1, *ease); step = min(step, parts.get("stride", step))   # (a saree's is short)
    drop, feet = walk(parts, D * u, D, step)
    parts["root"].location = (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, ground - drop)
    du = (travel(t + 0.02, t0, t1, *ease) - travel(t - 0.02, t0, t1, *ease)) / 0.04
    return feet, min(1.0, du * (t1 - t0 - ease[0] / 2 - ease[1] / 2))

def swing_arms(parts, feet, amount=1.5, leg=0.82):
    """Walking or running: each arm swings against its own leg. Call after arms(), with the feet walk() returned."""
    L = leg * parts["root"].scale[0]
    for sx, (off, _) in zip((-1, 1), feet):
        parts[f"arm{sx}"].rotation_euler.x += amount * math.asin(max(-1.0, min(1.0, off / L)))

def clear_all(figures):
    """Last thing each frame: keep_clear() for every person in `figures` against all the others, people and dogs, so no
    hand goes into a body, its own or anyone's. A scene passes everyone it has; nobody is left out by mistake."""
    for P in figures:
        if KINDS[P.get("kind", "child")]["body"] == "person": keep_clear(P, [o for o in figures if o is not P])

def dog_pose(parts, t, bark=0.0, wag=0.3, look=(0.0, 0.0)):
    """A dog's head and tail for time t, with his idle: bark 0..1 throws the head up, wag 0..1 is how hard the tail goes,
    look = (up, round) in radians turns his head toward something. His legs: trot()."""
    k = 1.7 * parts.get("seed", 0); still = KINDS[parts.get("kind", "dog")]["idle"]
    up = max(-0.3, min(0.6, 0.45 * bark + look[0])); turn = max(-0.4, min(0.4, still * 0.08 * math.sin(2.3 * t + k) + look[1]))
    parts["head"].rotation_euler = (up, 0.0, turn)                     # as far as his neck goes: no further, or the head dips into his body
    parts["tail"].rotation_euler = (-0.6, 0.55 * wag * math.sin(13 * t + k), 0.0)

def water_ripples(name="water", size=6.0, depth=0.35):
    """Give the river a moving ripple (a bump that drifts), so the water is never frozen. Returns set_time(t)."""
    m = mat(name); nt = m.node_tree; bsdf = next(n for n in nt.nodes if n.bl_idname == "ShaderNodeBsdfPrincipled")
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); nz = nt.nodes.new("ShaderNodeTexNoise")
    bump = nt.nodes.new("ShaderNodeBump")
    nz.inputs["Scale"].default_value = size; nz.inputs["Detail"].default_value = 3.0; bump.inputs["Strength"].default_value = depth
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
    nt.links.new(nz.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    def set_time(t):
        mp.inputs["Location"].default_value = (0.004 * t, 0.012 * t, 0.0)
        if "W" in nz.inputs: nz.inputs["W"].default_value = 0.15 * t
    try: nz.noise_dimensions = "4D"
    except Exception: pass
    return set_time

def place_rod(o, a, b, on=True):
    """Run a rod (see rod()) from point a to point b right now; on=False hides it."""
    d = Vector(b) - Vector(a)
    if not on or d.length < 1e-4:
        o.scale = (1e-4, 1e-4, 1e-4); return
    o.location = a; o.rotation_euler = Vector((0, 0, -1)).rotation_difference(d.normalized()).to_euler(); o.scale = (1, 1, d.length)

def aim_face(cam, head, dist, lens, turn=0.0, rise=0.0, at=0.30, tall=True):
    """Place a camera on a face the way a Reel needs it: dist metres from the head point, turned `turn` radians round it
    from straight in front (-Y; plus goes round to the picture's right), `rise` metres above it, and aimed so the head
    sits `at` of the way down a tall 9:16 frame: under Instagram's top bar and above the captions. Returns (loc, target)."""
    h = Vector(head); loc = h + Vector((math.sin(turn) * dist, -math.cos(turn) * dist, rise))
    half = 18.0 / lens if tall else 18.0 * 9 / 16 / lens        # the tangent of half the frame's height (36 mm on the long side)
    d = h - loc; flat = math.hypot(d.x, d.y); e = math.atan2(d.z, flat) - math.atan((0.5 - at) * 2 * half)
    target = loc + Vector((d.x, d.y, math.tan(e) * flat)); look(cam, loc, target, lens)
    return loc, target

def aim_group(cam, heads, lens, turn=0.0, rise=0.0, at=0.30, margin=0.45, tall=True, nearest=1.2, also=()):
    """Place a camera on one or more people the way a Reel needs it: seen from `turn` radians round from straight in
    front (-Y, as aim_face()), just far enough that every head point in `heads` fits across the frame with `margin`
    metres to spare either side, `rise` metres above their middle, and aimed so the heads sit `at` of the way down a
    tall frame. `also`: more points that must be in the picture, with half the margin, without moving where the heads
    sit up and down: the hands of a gesture (reach()), a phone held up. The picture is centred across on all of them.
    Returns (loc, target)."""
    hs = [Vector(h) for h in heads]; mid = sum(hs, Vector()) / len(hs); more = [Vector(p) for p in also]
    back, side = Vector((math.sin(turn), -math.cos(turn), 0.0)), Vector((math.cos(turn), math.sin(turn), 0.0))
    half = (18.0 * 9 / 16 if tall else 18.0) / lens              # the tangent of half the frame's width
    up = (18.0 if tall else 18.0 * 9 / 16) / lens                # and of half its height
    lat = [(p - mid).dot(side) for p in hs + more]; mid = mid + side * ((max(lat) + min(lat)) / 2)   # centred across
    d = max([nearest] + [(abs((h - mid).dot(side)) + margin) / half + (h - mid).dot(back) for h in hs]
            + [(abs((p - mid).dot(side)) + margin / 2) / half + (p - mid).dot(back) for p in more]
            + [(mid.z - p.z + margin / 2) / (2 * up * (1 - at)) + (p - mid).dot(back) for p in more]   # low hands: above the bottom
            + [(p.z - mid.z + margin / 2) / (2 * up * at) + (p - mid).dot(back) for p in more])         # high ones: under the top
    return aim_face(cam, mid, d, lens, turn, rise, at, tall)

def reach(parts, spot, heading, *layers):
    """Where a person()'s hands are, world points, standing at spot (x, y) turned to heading, in the gestures `layers`
    at their weights (as arms() takes them), for the hands those layers move: what a camera must show of her gesture
    (aim_group(also=...)). It poses her there; a scene's pose(t) puts everyone back each frame."""
    r = parts["root"]; r.location.x, r.location.y = spot[0], spot[1]; r.rotation_euler.z = heading
    sides = {sx for l in layers for sx in (-1, 1) if l[1] > 0 and (len(l) < 3 or l[2] in (0, sx))}; out = []
    for tt in (0.0, 0.25, 0.5, 0.75, 1.0, 1.3):                # a gesture moves (a shrug's hands go up and down): everywhere
        arms(parts, tt, *layers); out += [where(parts[f"hand{sx}"]) for sx in sorted(sides)]   # the hand goes, not only
    return out                                                  # where it starts (its top went out of a close shot)

def look(cam, loc, target, lens=None):
    cam.location = loc; cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    if lens: cam.data.lens = lens

def hide(o, hidden=True, scale=(1, 1, 1)):
    o.scale = (1e-4, 1e-4, 1e-4) if hidden else scale

def where(o):
    """World position of an object after the latest changes."""
    bpy.context.view_layer.update(); return o.matrix_world.translation.copy()

# ---- the frame every scene.py shares: the command line, the timeline, the shape, the voices, events.json, rendering --
class Episode:
    """What every scene.py needs before and after its story (FACTORY.md, "Writing scene.py"), written once, so a scene
    holds only its story:
      ep = K.Episode(__file__)            reads the command line (--stills DIR [--at 1.5,2.5] or --frames DIR [--from A
                                          --to B], --scale, --samples, --tall), timeline.json, script.json and the
                                          series' series.json; makes the Blender scene in its shape (a series made only
                                          tall, like the comedy, is always tall); loads the voices (ep.voices)
      ep.build("padma", (x, y, 0))        a character from its builder, dressed as script.json "dress" says
      ep.beat("supplier"), ep.line("L9")  (start, end) in seconds
      ep.run(set_frame, shot_name, events={...})   the scene's last line: writes events.json (the cuts, the shots and
                                          the scene's own sound times) when this shape is the series' main one, then
                                          renders what the command line asked for
    The scene keeps FPS = ep.fps and NF = ep.nf as module globals, for check_scene.py."""
    def __init__(self, scene_file):
        import json, os, sys
        self.here = os.path.dirname(os.path.abspath(scene_file))
        self.argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
        cfg = os.path.join(os.path.dirname(self.here), "series.json")
        self.shapes = (json.load(open(cfg, encoding="utf-8")).get("shapes") if os.path.exists(cfg) else None) or ["wide", "tall"]
        self.tall = "--tall" in self.argv or self.shapes == ["tall"]
        self.main = ("tall" if self.tall else "wide") == self.shapes[0]
        self.stills, self.frames, self.samples = self.opt("--stills"), self.opt("--frames"), int(self.opt("--samples", "16"))
        self.tl = json.load(open(os.path.join(self.here, "timeline.json"), encoding="utf-8"))
        sp = os.path.join(self.here, "script.json")
        self.script = json.load(open(sp, encoding="utf-8")) if os.path.exists(sp) else {}
        self.dress = dress_from(self.script.get("dress"))
        self.beats = {b["id"]: (b["start"], b["end"]) for b in self.tl["beats"]}
        self.seconds, self.fps = self.tl["seconds"], FPS
        w, h = (720, 1280) if self.tall else (1280, 720)
        self.sc = new_scene(seconds=self.seconds, width=w, height=h, scale=int(self.opt("--scale", "67")))
        self.nf = self.sc.frame_end
        self.voices = Voices(os.path.join(self.here, "voice"), self.tl["lines"])

    def opt(self, name, default=None):
        return self.argv[self.argv.index(name) + 1] if name in self.argv else default

    def beat(self, bid): return self.beats[bid]

    def line(self, lid):
        v = self.tl["lines"][lid]; return v["start"], v["end"]

    def on_frame(self, t): return round(t * self.fps) / self.fps

    def build(self, name, loc, **props):
        assert name in CHARACTERS, f"{name} has no builder in the kit"
        return globals()[name](loc, **{**self.dress.get(name, {}), **props})

    def run(self, set_frame, shot_name, events=None):
        import json, os
        names = [shot_name((f - 1) / self.fps) for f in range(1, self.nf + 1)]
        starts = [f for f in range(self.nf) if f == 0 or names[f] != names[f - 1]]
        ev = {"seconds": self.seconds, **(events or {}),
              "cuts": [round(f / self.fps, 4) for f in starts[1:]], "shots": [names[f] for f in starts]}
        if self.main: json.dump(ev, open(os.path.join(self.here, "events.json"), "w"), indent=1)
        def render(f, path):
            self.sc.frame_set(f); name = set_frame(f); self.sc.render.filepath = path; bpy.ops.render.render(write_still=True)
            return name
        if self.stills:
            os.makedirs(self.stills, exist_ok=True); at = self.opt("--at")
            times = ([float(x) for x in at.split(",")] if at else
                     [(starts[i] + 0.6 * ((starts + [self.nf])[i + 1] - starts[i])) / self.fps for i in range(len(starts))])
            for t in times:
                f = min(int(round(t * self.fps)) + 1, self.nf)
                print("STILL %.2f %s" % (t, render(f, os.path.join(self.stills, "t%06.2f.png" % t))), flush=True)
        elif self.frames:
            os.makedirs(self.frames, exist_ok=True)
            # One run of frames, each posed as Blender steps to it: the very same pictures as a render call for every
            # frame (compared pixel for pixel), in two thirds of the time (0.07 s a frame against 0.10; 30 Nov 2026).
            def pose_now(scene, *_): set_frame(scene.frame_current)
            bpy.app.handlers.frame_change_pre.append(pose_now)
            self.sc.frame_start, self.sc.frame_end = int(self.opt("--from", "1")), int(self.opt("--to", str(self.nf)))
            self.sc.render.filepath = os.path.join(self.frames, "f_"); self.sc.render.image_settings.compression = int(self.opt("--png", "15"))
            bpy.ops.render.render(animation=True)
            bpy.app.handlers.frame_change_pre.remove(pose_now)
            print("frames written:", self.frames)
        return ev
