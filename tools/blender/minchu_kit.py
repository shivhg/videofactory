"""Building blocks for the Minchu world: materials, simple shapes, the characters and the sky. Import it from a
scene script that Blender runs:

    import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import minchu_kit as K
    sc = K.new_scene(seconds=15)            # empty scene, 24 fps, 1280x720
    minchu, parts = K.minchu((0, 0, 0))     # every character stands on its origin and faces -Y (toward the camera)

All sizes are in metres. Characters are blocky on purpose (see RESEARCH_TIPS.md, code-made animation).

The parts (series/minchu/e01_bus_and_bridge/scene.py uses nearly all of them):
  scene and look    new_scene, sky_and_sun, mat and PALETTE, box, ball, tube, empty, hide, where
  characters        minchu, chukki, kitti, biscuit (the puppy), person (anyone else); each returns (root, parts)
  faces             mouth, smile, speaking (how open the mouth is while a line is spoken), talk
  movement          smooth, lerp, travel (set off, cruise, slow down), steps and walk (a planted foot stays put),
                    trot (the puppy's legs by distance run), path (a curve to run along, and the way it faces)
  places, vehicles  honnooru_bridge_set (river, broken stone bridge, town, park), school_bus (with driver and children)
  light             rod, stretch, place_rod (beams, ribbons and the bars of a net or a bridge of light)
  cameras           camera, new_camera, look, aim, screen_x
Arm angles: a Y rotation of sx*angle lifts an arm inward and up across the front; -sx*angle stretches it outward;
a negative X rotation swings it forward.
"""
import bpy, bmesh, math, bisect
from mathutils import Matrix, Vector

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

def empty(name, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(o); o.location = loc
    if parent: o.parent = parent
    return o

def key(o, t, **kw):
    """Set properties at screen time t (seconds) and keyframe them."""
    for k, v in kw.items():
        setattr(o, k, v); o.keyframe_insert(k, frame=int(round(t * FPS)) + 1)

# ---- people ------------------------------------------------------------------------------------------------
def _face(name, head, skin, eyes=True, smile=True):
    if eyes:
        for sx in (-1, 1):
            box(f"{name}_eyewhite{sx}", (0.13, 0.03, 0.14), (sx * 0.115, -0.232, 0.03), "eye_white", head, 0.02)
            box(f"{name}_pupil{sx}", (0.07, 0.03, 0.09), (sx * 0.105, -0.245, 0.02), "dark", head)
            box(f"{name}_brow{sx}", (0.14, 0.03, 0.03), (sx * 0.115, -0.235, 0.13), "hair_black", head)
    if smile:
        box(f"{name}_mouth", (0.20, 0.03, 0.045), (0, -0.235, -0.125), "dark", head)
        for sx in (-1, 1): box(f"{name}_mouthcorner{sx}", (0.045, 0.03, 0.045), (sx * 0.115, -0.235, -0.095), "dark", head)

def person(name, loc, top, skin, hair, scale=1.0, bottom="jeans", shoes="dark", parent=None, skirt=None, eyes=True):
    """A blocky figure 1.97*scale m tall. Returns (root, parts); parts has head, arm-1, arm1, leg-1, leg1 for animation."""
    root = empty(name, loc, parent); root.scale = (scale,) * 3
    P = {}
    for sx in (-1, 1):
        leg = box(f"{name}_leg{sx}", (0.26, 0.28, 0.80), (sx * 0.16, 0, 0.82), skin if skirt else bottom, root, 0.05, origin=(0, 0, -0.5))
        box(f"{name}_shoe{sx}", (0.28, 0.36, 0.20), (0, -0.04, -0.72), shoes, leg, 0.05)
        arm = box(f"{name}_arm{sx}", (0.20, 0.22, 0.66), (sx * 0.42, 0, 1.44), top, root, 0.05, origin=(0, 0, -0.5))
        P[f"hand{sx}"] = box(f"{name}_hand{sx}", (0.19, 0.20, 0.16), (0, 0, -0.72), skin, arm, 0.05)
        P[f"leg{sx}"], P[f"arm{sx}"] = leg, arm
    box(f"{name}_torso", (0.60, 0.34, 0.68), (0, 0, 1.14), top, root, 0.07)
    if skirt: box(f"{name}_skirt", (0.74, 0.46, 0.40), (0, 0, 0.74), skirt, root, 0.08)
    head = box(f"{name}_head", (0.50, 0.46, 0.46), (0, 0, 1.74), skin, root, 0.12)
    box(f"{name}_hair", (0.54, 0.50, 0.20), (0, 0.02, 0.20), hair, head, 0.08)
    box(f"{name}_hairback", (0.54, 0.14, 0.34), (0, 0.20, 0.04), hair, head, 0.05)
    _face(name, head, skin, eyes=eyes)
    P["head"], P["root"], P["mouth"] = head, root, bpy.data.objects.get(f"{name}_mouth")
    P["corners"] = [bpy.data.objects.get(f"{name}_mouthcorner{sx}") for sx in (-1, 1)]
    return root, P

def minchu(loc, scale=1.2, parent=None):
    """The hero: purple suit, golden goggles, boots, belt and shoulder pads, a turquoise knot on his chest."""
    name = "minchu"
    root, P = person(name, loc, "suit", "skin_a", "hair_black", scale, bottom="suit", shoes="gold", parent=parent, eyes=False)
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
    root, P = person(name, loc, "pink", "skin_b", "hair_black", scale, shoes="white", parent=parent, skirt="pink")
    for sx in (-1, 1):
        plait = box(f"{name}_plait{sx}", (0.11, 0.11, 0.50), (sx * 0.31, 0.06, 0.02), "hair_black", P["head"], 0.04, origin=(0, 0, -0.5))
        box(f"{name}_ribbon{sx}", (0.17, 0.14, 0.09), (0, 0, -0.44), "ribbon", plait, 0.03)
    box(f"{name}_bindi", (0.04, 0.03, 0.04), (0, -0.235, 0.17), "ribbon", P["head"])
    tube(f"{name}_mirror", 0.16, 0.03, (0, -0.13, -0.02), "mirror", P["hand-1"], axis="Y")
    tube(f"{name}_mirror_rim", 0.185, 0.025, (0, -0.115, -0.02), "gold", P["hand-1"], axis="Y")
    return root, P

def kitti(loc, scale=1.12, parent=None):
    """Minchu's friend, 10: red T-shirt with a white stripe, blue shorts, green cap worn backwards, a big grin."""
    name = "kitti"
    root, P = person(name, loc, "tee_red", "skin_c", "hair_brown", scale, bottom="shorts", shoes="white", parent=parent)
    box(f"{name}_stripe", (0.61, 0.35, 0.10), (0, 0, 1.22), "white", root, 0.02)
    for sx in (-1, 1): box(f"{name}_knee{sx}", (0.265, 0.285, 0.36), (0, 0, -0.50), "skin_c", P[f"leg{sx}"], 0.04)
    box(f"{name}_cap", (0.56, 0.52, 0.14), (0, 0.02, 0.30), "cap_green", P["head"], 0.06)
    box(f"{name}_cap_brim", (0.40, 0.24, 0.04), (0, 0.34, 0.25), "cap_green", P["head"], 0.02)
    box(f"{name}_teeth", (0.16, 0.035, 0.03), (0, -0.237, -0.115), "white", P["head"])
    return root, P

def biscuit(loc, scale=1.0, parent=None):
    """The puppy: light brown, floppy dark ears, white muzzle, red collar. Returns (root, parts) with head and tail."""
    name = "biscuit"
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
    return root, {"head": head, "tail": tail, "root": root, "legs": legs}

# ---- sky, sun, camera ----------------------------------------------------------------------------------------
def sky_and_sun(samples=16):
    """A weak blue sky as fill light, a bright sky colour for the camera, a strong sun, and the Eevee settings."""
    sc = bpy.context.scene
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); sc.collection.objects.link(sun)
    sun.data.energy = 3.4; sun.data.angle = math.radians(3); sun.rotation_euler = (math.radians(52), math.radians(8), math.radians(-38))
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
        kids.append(person(f"kid{k}", (x, -0.80, 1.05), top, skin, hair, 0.78, parent=body))
    drv = person("driver", (4.05, -0.72, 1.02), "khaki", "skin_b", "hair_black", 0.86, bottom="khaki", parent=body)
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


# ---- pose-style helpers: for scene scripts that set every object from the time, frame by frame (no keyframes) ----
def smooth(t, t0, t1):
    """0 before t0, 1 after t1, an eased ramp between."""
    if t1 <= t0: return 1.0 if t >= t1 else 0.0
    u = min(max((t - t0) / (t1 - t0), 0.0), 1.0); return u * u * (3 - 2 * u)

def lerp(a, b, u):
    return tuple(x + (y - x) * u for x, y in zip(a, b)) if isinstance(a, (tuple, list, Vector)) else a + (b - a) * u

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
    high in its swing). A planted foot stays on its spot on the ground, so nothing slides. Starts and ends feet together."""
    h = step / 2; edges = [0.0, h]
    while edges[-1] + 2 * h < D - 1e-9: edges.append(edges[-1] + 2 * h)
    edges.append(D)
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

def mouth(parts, amount):
    """Open the mouth: 0 closed, 1 wide."""
    m = parts.get("mouth")
    if m: m.scale = (1 - 0.2 * amount, 1, 1 + 2.6 * amount)

def smile(parts, on=True):
    """The upturned corners of the mouth. Turn them off when someone is scared or worried."""
    for c in parts.get("corners") or []:
        if c: c.scale = (1, 1, 1) if on else (1e-4, 1e-4, 1e-4)

def speaking(t, spans, rate=3.6):
    """How open the mouth is at time t for someone who speaks during spans [(start, end), ...]."""
    for a, b in spans:
        if a <= t <= b: return 0.15 + 0.85 * (1 - math.cos(2 * math.pi * rate * (t - a))) / 2
    return 0.0

def place_rod(o, a, b, on=True):
    """Run a rod (see rod()) from point a to point b right now; on=False hides it."""
    d = Vector(b) - Vector(a)
    if not on or d.length < 1e-4:
        o.scale = (1e-4, 1e-4, 1e-4); return
    o.location = a; o.rotation_euler = Vector((0, 0, -1)).rotation_difference(d.normalized()).to_euler(); o.scale = (1, 1, d.length)

def look(cam, loc, target, lens=None):
    cam.location = loc; cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    if lens: cam.data.lens = lens

def hide(o, hidden=True, scale=(1, 1, 1)):
    o.scale = (1e-4, 1e-4, 1e-4) if hidden else scale

def where(o):
    """World position of an object after the latest changes."""
    bpy.context.view_layer.update(); return o.matrix_world.translation.copy()
