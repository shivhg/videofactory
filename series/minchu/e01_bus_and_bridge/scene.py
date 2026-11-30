"""Minchu episode 1: the school bus whose brakes failed and the broken bridge. Code-made: every shape and movement
is defined here, and every object is placed from the time alone (no keyframes), so any frame can be made on its own.

  Blender -b -P scene.py -- --stills DIR                       one picture per shot (the look sheet)
  Blender -b -P scene.py -- --frames DIR [--from 1 --to 300]   numbered frames for the film (tools/factory.py joins them)
  options: --scale 67 (percent of 1280x720)  --samples 16  --tall (720x1280, for the Short)  --at 12.5,30.1 (stills at these times)

Reads timeline.json (made by tools/voices.py: the voices set the length of every beat) and the recorded lines in voice/
(the mouths follow them). Writes events.json: the time of every sound the picture needs (barks, horn, whoosh, the net
catching the bus), for tools/mix_episode.py.

World (metres): the road runs along +X. The river crosses it from x=-30 to x=+30. The stone bridge has its middle
missing from x=-6 to x=+6. Town on the left bank, park on the right bank. The bus drives toward +X in the left
lane (y=+1.75), as in India. Every camera stays on the -Y side of the road, so the bus always moves left to right
(or straight at the camera, in the shots that look up the road).

Physics, one clock: the brakes have failed, so the bus only coasts (it loses 0.15 m/s every second). It reaches
the broken edge at 8 m/s a quarter second into the "cross" beat, rolls over the bridge of light, and is caught by
a net of light at x=20, which slows it at up to 3.5 m/s2 until it stands still.

People and the dog move without sliding: a planted foot stays on its spot (K.walk), the dog's legs trot by the
distance covered (K.trot) and he faces along the curve he runs (K.path). Everyone's arms are posed with the kit's
named gestures (K.arms with K.GESTURES: wave, cheer, arms_up, flap...), which have the angles right for every person;
this scene only says who does which gesture when. K.clear_all, last thing each frame, stops every hand at a body (its
own or anyone's), never in it. Everyone standing sways a little (K.idle), and the dog's head and tail are K.dog_pose.
Nothing is animated by the clock alone.
"""
import bpy, json, math, os, sys
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", "..", "tools", "blender")))
import minchu_kit as K

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
opt = lambda name, default=None: argv[argv.index(name) + 1] if name in argv else default
STILLS, FRAMES, TALL = opt("--stills"), opt("--frames"), "--tall" in argv
SCALE, SAMPLES = int(opt("--scale", "67")), int(opt("--samples", "16"))
TL = json.load(open(os.path.join(HERE, "timeline.json"), encoding="utf-8"))
B = {b["id"]: (b["start"], b["end"]) for b in TL["beats"]}
LINE = lambda lid: (TL["lines"][lid]["start"], TL["lines"][lid]["end"])
SECONDS, FPS = TL["seconds"], K.FPS
sc = K.new_scene(seconds=SECONDS, width=720 if TALL else 1280, height=1280 if TALL else 720, scale=SCALE)
NF = sc.frame_end
S, lerp = K.smooth, K.lerp
on_frame = lambda t: round(t * FPS) / FPS
VO = K.Voices(os.path.join(HERE, "voice"), TL["lines"])   # every mouth follows its recorded line

# ---- the place and the cast ------------------------------------------------------------------------------------
GAP, BUS_Y, GROUND = 6.0, 1.75, -0.1
K.honnooru_bridge_set(gap=GAP, town=620)                        # a longer story: the bus starts farther back, so the town is longer
ripples = K.water_ripples()
for n in ("trunk0", "leaf00", "leaf01", "leaf02"): bpy.data.objects.remove(bpy.data.objects[n])   # the park tree nearest the children stood behind their heads in five shots
for n in ("post13", "bulb13"): bpy.data.objects.remove(bpy.data.objects[n])                     # and the last lamp of the bridge, behind them wherever it stood
CLOUDS = [(o, o.location.x) for o in bpy.data.objects if o.name.startswith("cloud")]
bus = K.school_bus(); FRONT = bus["FRONT"]
DRV_TURN = math.radians(84)                                    # the driver faces the road; his head turns a little to us
drv, DP = bus["driver"]; drv.rotation_euler = (0, 0, DRV_TURN)
# his footwell, inside the bus body, seen only in the "pedal" shot: a floor, the brake pedal under his right shoe, a lamp
K.box("cab_floor", (1.5, 1.1, 0.04), (4.25, -0.70, 0.975), "inside", bus["body"])
_shoe = K.frame_of(drv) @ Vector((-0.16, -0.14, 0.0))         # the front of his right shoe, in the bus
PEDAL_UP, PEDAL_LOW = 1.09, 1.02                               # the pedal's top at rest, and down on the floor
pedal = K.box("brake_pedal", (0.22, 0.15, 0.025), (_shoe.x + 0.03, _shoe.y, PEDAL_UP - 0.0125), "chrome", bus["body"], 0.006)
cab_lamp = bpy.data.objects.new("cab_lamp", bpy.data.lights.new("cab_lamp", "POINT")); sc.collection.objects.link(cab_lamp)
cab_lamp.parent = bus["body"]; cab_lamp.location = (4.62, -1.0, 1.72); cab_lamp.data.shadow_soft_size = 0.25; cab_lamp.data.energy = 0
STEP, HIP = 0.75, 0.82 * 1.12                                      # Kitti's running step and the height of his hips, metres
CH, KIT0, KIT_DIR, KIT_RUN = (33.0, -8.0), (34.5, -8.2), (0.69, -0.72), 4 * STEP   # Chukki's spot; Kitti's start, the way he runs, how far
KIT1 = (KIT0[0] + KIT_DIR[0] * KIT_RUN, KIT0[1] + KIT_DIR[1] * KIT_RUN)
BIS0, BIS1 = (35.6, -7.4), (KIT1[0] + 1.4 * KIT_DIR[0] + 0.3, KIT1[1] + 1.4 * KIT_DIR[1])   # far enough that Kitti's hand never comes down on his head
BIS_LEN, BIS_AT = K.path([BIS0, (37.0, -8.7), (37.85, -9.9), (38.0, -10.7), BIS1])   # round Kitti's far side in one wide curve, and across his way
BIS_CYCLE = 2 * BIS_LEN / round(2 * BIS_LEN / 1.1)                # the legs come to rest as he arrives
LAP_LEN, LAP_AT = K.path([BIS1, (38.4, -9.4), (37.2, -7.2), (34.4, -6.4), (32.0, -7.2), (31.9, -9.6), (33.8, -11.5),
                          (36.2, -12.1), BIS1])                    # the ending: a lap round everyone, a metre clear of them
LAP_CYCLE = LAP_LEN / round(LAP_LEN / 1.1)
chukki, CP = K.chukki((CH[0], CH[1], GROUND)); kitti, KP = K.kitti((KIT0[0], KIT0[1], GROUND))
teeth = bpy.data.objects["kitti_teeth"]
pup, BP = K.biscuit((BIS0[0], BIS0[1], GROUND), scale=1.25)
minchu, MP = K.minchu((0, 0, 0))
glint = K.ball("mirror_glint", 0.13, (0, -0.2, -0.02), "sunbeam", CP["hand-1"], squash=(1, 0.3, 1))
for k in range(2): K.box(f"glint_ray{k}", (1.1, 0.02, 0.05), (0, 0, 0), "sunbeam", glint).rotation_euler = (0, 0.6 + k * math.pi / 2, 0)
sunbeam = K.rod("mirror_beam", "sunbeam", 0.13)
glow = bpy.data.objects.new("weave_glow", bpy.data.lights.new("weave_glow", "POINT")); sc.collection.objects.link(glow)   # the light he weaves with shines on him
glow.data.color = (0.8, 1.0, 1.0); glow.data.shadow_soft_size = 1.5; glow.data.use_shadow = False; glow.data.energy = 0
weave_beam = {sx: K.rod(f"weave_beam{sx}", "beam", 0.26) for sx in (-1, 1)}
light = {}
for sx in (-1, 1):                                     # the bridge of light: two halves that grow from the broken edges
    g = K.empty(f"light{sx}", (sx * GAP, 0, 0.0)); light[sx] = g
    K.box(f"light_slab{sx}", (GAP + 0.02, 8.6, 0.42), (0, 0, -0.10), "deck", g, 0.04, origin=(-sx * 0.5, 0, 0))
    for j, y in enumerate((-3.6, -2.4, -1.2, 0, 1.2, 2.4, 3.6)):
        K.box(f"light_line{sx}{j}", (GAP + 0.02, 0.16, 0.05), (0, y, 0.125), "deckgold", g, origin=(-sx * 0.5, 0, 0))
    for j in range(6):
        K.box(f"light_cross{sx}{j}", (0.16, 8.6, 0.05), (-sx * (0.5 + j), 0, 0.13), "deckgold", g)
NET_X, NET_Y, NET_Z = 20.0, 4.6, (1.0, 1.6, 2.2)
pillar = {sy: K.tube(f"net_pillar{sy}", 0.2, 1.0, (NET_X, sy * NET_Y, 1.0), "beam") for sy in (-1, 1)}    # they stand on the bridge walls
for sy, o in pillar.items():
    for v in o.data.vertices: v.co.z += 0.5            # the tube stands on its base, so it can grow upward
    K.ball(f"net_foot{sy}", 0.34, (0, 0, 0.05), "deckgold", o, squash=(1, 1, 0.2))
strand = {(z, k): K.rod(f"net_strand{z}{k}", "beam", 0.12) for z in NET_Z for k in range(3)}
NET_UP = (-3.4, -1.7, 0.0, 1.7, 3.4)
upright = {y: K.rod(f"net_up{y}", "deckgold", 0.09) for y in NET_UP}
net_beam = {sy: K.rod(f"net_beam{sy}", "beam", 0.2) for sy in (-1, 1)}

# ---- the bus: where it is at every moment ------------------------------------------------------------------------
T_EDGE, V_EDGE, DRAG, A_NET, RAMP = B["cross"][0] + 0.25, 8.0, 0.15, 3.5, 0.35
u_net = (V_EDGE - math.sqrt(V_EDGE ** 2 - 4 * (DRAG / 2) * (NET_X + GAP))) / DRAG      # seconds from the edge to the net
T_NET, V_NET = T_EDGE + u_net, V_EDGE - DRAG * u_net
_tab, _x, _v, _t, _dt = [], NET_X, V_NET, 0.0, 1.0 / 480
while _v > 0:                                          # in the net: the pull builds up over RAMP seconds, then holds
    _tab.append((_x, _v, min(_t / RAMP, 1.0) * A_NET + DRAG))
    _v -= _tab[-1][2] * _dt; _x += max(_v, 0) * _dt; _t += _dt
T_STOP, X_STOP = T_NET + _t, _x

def bus_at(t):
    """Front bumper x, speed, and how hard it is slowing (m/s2)."""
    if t <= T_NET:
        u = t - T_EDGE; return -GAP + V_EDGE * u - DRAG / 2 * u * u, V_EDGE - DRAG * u, DRAG
    if t >= T_STOP: return X_STOP, 0.0, 0.0
    return _tab[min(int((t - T_NET) / _dt), len(_tab) - 1)]
X_START = bus_at(0.0)[0]
NOSE_STOP = bus_at(T_STOP - 0.003)[2] - DRAG             # how far the nose is down at the moment the bus stops
BX_STOP = X_STOP - FRONT                                 # where the bus stands at the end

# ---- when things happen (all from the timeline) -------------------------------------------------------------------
A0, MI0, C0, TH0, TH1, KH0, LE0, END = (B["arrive"][0], B["mirror"][0], B["cross"][0], B["thanks"][0], B["thanks"][1], B["kitti_hero"][0],
                                         B["lesson"][0], B["lesson"][1])
A1 = A0 + 1.0                                          # Minchu is beside the gap
W0, W1 = B["weave"][0] + 0.45, B["weave"][1] - 0.35    # the bridge of light grows
FLY0, FLY1 = C0 + 0.35, C0 + 1.45                      # Minchu flies ahead of the bus
N0, N1 = C0 + 1.55, C0 + 2.45                          # the net goes up
VISIT0, VISIT1 = T_STOP + 0.3, T_STOP + 1.3            # then he flies down to the children's windows, for their thanks
l2, l3, l4, l9, l10, l11, l12 = (LINE(k) for k in ("L2", "L3", "L4", "L9", "L10", "L11", "L12"))
l2a, l5b, l5d, l5k, l5m, l6b, l6c, l10b = (LINE(k) for k in ("L2a", "L5b", "L5d", "L5k", "L5m", "L6b", "L6c", "L10b"))
LAND0, LAND1 = l9[1] - 0.6, TH1 - 0.05                 # ...and leaves for his friends as the thanks end
UP0, UP1 = l12[1] + 0.15, END + 0.6                    # after the chant he rises into the sky
HOVER, NETH, LAND = Vector((0.0, -6.5, 4.6)), Vector((20.0, -6.0, 6.0)), Vector((34.75, -9.1, GROUND))
BUSSIDE = Vector((BX_STOP + 2.5, -2.4, 0.9))           # beside the bus between the children and the driver, at their height
SKY = Vector((22.0, -8.0, 22.0))
shout0, shout1 = LINE("L5a")[0], LINE("L5b")[1]
TURN0, RUN0, RUN1 = l4[0] + 0.35, l4[0] + 1.1, B["kitti_runs"][1] - 0.45
BT0, BT1 = TURN0 + 0.1, RUN1 - 0.15                    # Biscuit sets off as Kitti turns, and gets there first
LAP0, LAP1 = LE0 + 0.4, l11[1] + 0.45                  # the ending: Biscuit runs a lap round everyone while the lesson is told
BARKS = [RUN1 - 0.1, RUN1 + 0.12, l5k[1] + 0.1, l5m[1] + 0.12, T_STOP + 0.5, l10b[1] + 0.1, l10b[1] + 0.5, l12[1] + 0.15]
GAP_CUT = on_frame(l2a[0] + 0.5 * (l2a[1] - l2a[0]))   # "Oh no!" on the driver's face, then what he sees
PEDAL_B = on_frame(l2[0] + 1.3)                        # "the brakes have failed": his shoe on the dead pedal, then his face
SEE_A = on_frame(l3[0] + 0.45 * (l3[1] - l3[0]))       # "look there!": what Kitti sees, the bus coming down the road at the hole
CALL_A, CALL_B = on_frame(LINE("L5a")[0] - 0.25), on_frame(LINE("L5a")[1] + 0.1)   # close on Chukki while she calls through the mirror
NEAR_B = on_frame(l5b[1] + 0.25)                       # "save them!": the bus, nearer; then everyone, for Minchu's answer
MU0, MU1 = l5k[1] - 0.55, CALL_A - 0.08                # she lifts the mirror on her own side, done before the close shot
AIM_CUT = on_frame(l6b[1] + 0.15)                      # close on Chukki while she aims the light, then the beam reaching Minchu
WON1 = on_frame(TL["short"]["cut"]) if "short" in TL else on_frame(B["weave"][0] + 3.6)
WON0 = WON1 - on_frame(1.3)                            # while the bridge grows: the bus coming at the hole (the Short ends on it)
HOP0 = l12[0] + 0.62 * (l12[1] - l12[0])               # everybody jumps on the last word of the chant
CATCH_CUT = on_frame(T_NET - 1.0)                      # far for the crossing, near for the catch
assert (W1 < T_EDGE - 0.4 and N1 < CATCH_CUT and VISIT1 < TH0 - 0.1 and LAND0 > TH0 + 1.2 and B["weave"][0] + 1.5 < WON0
        and WON1 < W1 - 0.3 and MU1 > MU0 + 0.5 and SEE_A < B["kitti_sees"][1] - 1.5 and CALL_B + 1.0 < NEAR_B < l5m[0]
        and PEDAL_B < l2[1] - 0.6 and LAP1 < l12[0]), "the story no longer fits the timeline"

def bark(t):
    """0..1 while Biscuit is in the middle of a bark."""
    return max([math.sin(math.pi * (t - b) / 0.28) for b in BARKS if b <= t <= b + 0.28] or [0.0])

def minchu_pos(t):
    bob = Vector((0, 0, 0.18 * math.sin(2.6 * (t - A1))))
    if t < A0: return SKY
    if t < A1: return SKY.lerp(HOVER, 1 - (1 - (t - A0) / (A1 - A0)) ** 2)
    if t < FLY0: return HOVER + bob
    if t < FLY1: return (HOVER + bob).lerp(NETH + bob, S(t, FLY0, FLY1))
    if t < VISIT0: return NETH + bob
    if t < VISIT1: return (NETH + bob).lerp(BUSSIDE + bob * 0.5, S(t, VISIT0, VISIT1))
    if t < LAND0: return BUSSIDE + bob * 0.5
    if t < LAND1:                                      # up and over in a high arc: above the bus, then down onto his spot, clear of Chukki
        w, wz = S(t, LAND0, LAND1 - 0.3), S(t, LAND0, LAND1); s = (BUSSIDE + bob * 0.5).lerp(LAND, w)
        return Vector((s.x, s.y, lerp(BUSSIDE.z + 0.5 * bob.z, LAND.z, wz) + 3.6 * math.sin(math.pi * wz)))
    if t < UP0: return LAND
    return LAND + Vector((0, 0, 5.0 * S(t, UP0, UP1)))

def net_x(y, xf):
    """How far along the road the net is at this y, when the bus front is at xf."""
    xc = max(xf, NET_X); lo, hi = BUS_Y - 1.25, BUS_Y + 1.25
    if y < lo: return NET_X + (xc - NET_X) * (y + NET_Y) / (lo + NET_Y)
    if y > hi: return NET_X + (xc - NET_X) * (NET_Y - y) / (NET_Y - hi)
    return xc

def facing(direction):
    """The turn about Z that makes a figure (which faces -Y at rest) face along direction."""
    return math.atan2(direction[0], -direction[1])

def turn_to(a, b, w):
    """From heading a toward heading b by the fraction w, the short way round."""
    return a + ((b - a + math.pi) % (2 * math.pi) - math.pi) * w

FACE = -0.3                                            # the friends stand half toward the bridge, half toward us

def bis_heading(ran, at=BIS_AT, length=BIS_LEN):
    """The way Biscuit faces: along the chord of the curve 0.4 m behind and ahead of him, so that he never turns in a frame."""
    a, b = at(max(ran - 0.4, 0.0)), at(min(ran + 0.4, length)); return facing((b[0] - a[0], b[1] - a[1]))
BIS_TO_KITTI = facing((KIT1[0] - BIS1[0], KIT1[1] - BIS1[1]))
GAP_MID = (0.0, 0.0, 1.0)                              # where Kitti points: the hole in the bridge
kitti.rotation_euler = (0, 0, FACE)                    # (only to aim his point here; pose() places him every frame)
POINT = K.point_at(KP, -1, GAP_MID, lift=0.85, near=(-2.0, 0.0))   # high, over Chukki's head; the arm rises in front of him, not through her
EVERYONE = [CP, KP, MP, BP, DP] + [P for _, P in bus["kids"]]       # for the hand guard, last thing each frame

def pose(t):
    """Put everything where it is at time t (seconds)."""
    xf, v, slow = bus_at(t); bx = xf - FRONT
    ripples(t)
    # the bus
    bus["root"].location = (bx, BUS_Y, 0.11 if xf > -30 else 0.1)
    for w in bus["wheels"]: w.rotation_euler = (0, (xf - X_START) / 0.62, 0)
    nose = (slow - DRAG) if t < T_STOP else NOSE_STOP * math.exp(-(t - T_STOP) / 0.22) * math.cos(2 * math.pi * (t - T_STOP) / 0.7)   # stopped, it rocks back on its springs
    bus["body"].rotation_euler = (0, 0.012 * nose, 0)
    for o, x0 in CLOUDS: o.location.x = x0 + 0.8 * t
    chant, chant_w = VO(t, "everyone")
    bus["body"].location = (0, 0, 0.02 * math.sin(11 * t) * min(v / 8.0, 1.0))
    scared = S(t, B["driver"][0] + 0.2, B["driver"][0] + 0.8) * (1 - S(t, T_STOP, T_STOP + 0.6))
    waving = S(t, TH0 + 0.15, TH0 + 0.75) * (1 - S(t, TH1 + 1.0, TH1 + 1.8))
    kids_say = VO.during(t, "kids")
    for k, (kid, P) in enumerate(bus["kids"]):
        ph = 9 * t + 1.7 * k
        K.arms(P, t, ("scared", scared), ("wave", waving, -1 if k % 2 == 0 else 1))        # hands up in fright; later one hand waves to Minchu
        kid.location.z = 1.05 + 0.05 * scared * abs(math.sin(ph))
        kid.rotation_euler = (0, 0.05 * nose, 0)
        o, w = VO(t - 0.03 * k, "kids")
        K.mouth(P, max(lerp(0.6 * scared, o, kids_say), chant), w if o >= chant else chant_w); K.smile(P, scared < 0.5)
        P["head"].rotation_euler = (0.06 * o, 0, 0.12 * math.sin(1.7 * t + k))
        K.idle(P, t, amount=1 - scared)
    # the driver: wrestles the wheel, stamps on the dead brake, turns to the children to calm them
    d_o, d_w = VO(t, "driver"); talking = VO.during(t, "driver")
    relief = S(t, T_STOP + 0.6, T_STOP + 1.1) * (1 - S(t, TH0 + 1.6, TH0 + 2.2))       # "phew": hands up, then back on the wheel
    brave = S(t, l5d[0] - 0.25, l5d[0] + 0.35) * (1 - S(t, l5d[1] + 0.1, l5d[1] + 0.7))
    stomp = S(t, B["brake"][0] - 0.3, B["brake"][0]) * (1 - S(t, l2[1], l2[1] + 0.5))
    K.mouth(DP, d_o, d_w); K.smile(DP, scared < 0.5 or brave > 0.5)
    drv.rotation_euler = (0, 0, DRV_TURN - 0.6 * brave)                              # he turns in his seat toward the children
    K.arms(DP, t, ("drive", 1.0, 0, {"wrestle": scared * (1 - brave)}),          # hands on the wheel, wrestling it
           ("calm_down", brave, -1),                                           # the near hand comes up, open: "it's all right"
           ("hands_by_face", relief))                                          # after the stop: both hands up, "phew"
    DP["head"].rotation_euler = (0.12 * scared * math.sin(8 * t) * (1 - brave) - 0.15 * relief + 0.06 * d_o, 0,
                                 -0.6 + 0.4 * scared * math.sin(7 * t) * (0.4 + 0.6 * talking) * (1 - brave) - 0.65 * brave - 0.5 * relief)
    drv.location.z = 1.02 + (0.08 * scared + 0.04 * stomp) * abs(math.sin(8 * t))  # he stamps on the dead brake
    pedal.location.z = max(PEDAL_LOW, min(PEDAL_UP, drv.location.z)) - 0.0125       # it goes down to the floor and does nothing
    K.idle(DP, t, amount=0.4 * (1 - scared))                                         # a grown-up at the wheel: hardly moves
    # shared moods
    face_cam = S(t, TH0 + 0.4, TH0 + 1.4)
    cheer = S(t, T_STOP + 0.2, T_STOP + 0.6) * (1 - S(t, TH0 + 0.3, TH0 + 0.9))
    hop = 0.16 * cheer * abs(math.sin(7 * t))
    fear = S(t, l3[0], l3[0] + 0.3) * (1 - S(t, T_STOP - 0.3, T_STOP + 0.2))        # from the moment they see the gap
    hop2 = 0.16 * max(math.sin(math.pi * (t - HOP0) / 0.4), 0.0) if HOP0 < t < HOP0 + 0.4 else 0.0
    ending = S(t, LE0 + 0.3, LE0 + 0.9)
    # Chukki
    giggle = S(t, l10[0] + 0.3, l10[0] + 0.7) * (1 - S(t, LE0 + 0.05, LE0 + 0.45))
    chukki.location = (CH[0], CH[1], GROUND + hop + hop2 + 0.06 * giggle * abs(math.sin(10 * t)))
    chukki.rotation_euler = (0, 0, lerp(FACE, -0.12, face_cam))
    point = S(t, l3[0], l3[0] + 0.3) * (1 - S(t, l3[1] + 0.5, l3[1] + 0.9))         # she turns to look where Kitti points
    mirror_up = S(t, MU0, MU1) * (1 - S(t, W1 + 0.3, W1 + 0.8)) + S(t, LE0 + 0.1, LE0 + 0.7)   # the mirror is how she calls him
    call_back = S(t, RUN0, RUN0 + 0.3) * (1 - S(t, RUN1, RUN1 + 0.4))               # she reaches after Kitti
    c_o, c_w = VO(t, "chukki")
    K.arms(CP, t, ("reach_out", call_back, 1), ("cheer", cheer, 1), ("hand_to_mouth", giggle, 1),    # her free hand: out after Kitti, up, to her mouth
           ("cheer", cheer * (1 - mirror_up), -1), ("hold_high", mirror_up, -1, {"shake": ending}))  # the mirror, held up on her own side
    CP["head"].rotation_euler = (0.1 * giggle * math.sin(10 * t) + 0.07 * c_o, 0.12 * giggle * math.sin(5 * t),
                                 -0.45 * point * (1 - call_back) + 0.75 * call_back + 0.5 * giggle + 0.05 * math.sin(1.3 * t))
    K.mouth(CP, max(c_o, 0.5 * cheer, 0.45 * giggle * abs(math.sin(11 * t)), chant), c_w if c_o >= chant else chant_w); K.smile(CP, fear < 0.5)
    K.idle(CP, t, amount=1 - 0.6 * mirror_up)
    lit = S(t, shout0 + 0.2, shout0 + 0.35) * (1 - S(t, W1 + 0.2, W1 + 0.5)) + S(t, LE0 + 0.6, LE0 + 0.8)
    K.hide(glint, lit < 0.01, (lit * (1.0 + 0.3 * math.sin(11 * t) + 0.9 * VO.line(t, "L5m")[0]),) * 3)   # it pulses with his voice when he answers
    # Kitti: he turns, runs four steps (each planted foot stays on its spot), is stopped by Biscuit, and turns back
    turn_away = S(t, TURN0, RUN0 - 0.1) * (1 - S(t, B["call"][0] + 0.25, B["call"][0] + 0.75))   # turns back after the cut, not on it
    went = lambda tt: KIT_RUN * K.travel(tt, RUN0, RUN1, 0.3, 0.35)
    gone = went(t); speed = (went(t + 0.02) - went(t - 0.02)) / 0.04
    drop, feet = K.walk(KP, gone, KIT_RUN, STEP)
    tilt = 0.07 * speed; back = HIP * math.sin(tilt)                 # he leans into the run, about his hips, so the feet stay where they are
    for sx in (-1, 1): KP[f"leg{sx}"].rotation_euler.x -= tilt
    kitti.location = (KIT0[0] + KIT_DIR[0] * (gone - back), KIT0[1] + KIT_DIR[1] * (gone - back), GROUND - drop + HIP * (1 - math.cos(tilt)) + hop * 1.2 + hop2)
    kitti.rotation_euler = (tilt, 0, lerp(lerp(FACE, facing(KIT_DIR), turn_away), 0.12, face_cam))
    shout = S(t, shout0 - 0.15, shout0 + 0.25) * (1 - S(t, shout1 + 1.0, shout1 + 1.2))
    worry = S(t, shout1 + 0.3, shout1 + 1.0) * (1 - S(t, T_STOP, T_STOP + 0.4))         # straight from "Minchu!" to hands by his face, not down past the puppy
    boast = S(t, l10[0], l10[0] + 0.6) * (1 - S(t, l10[1] + 0.1, l10[1] + 0.6))
    wave = S(t, LE0 + 0.85, LE0 + 1.45)
    urge = S(t, l5k[0] - 0.1, l5k[0] + 0.3) * (1 - S(t, l5k[1], l5k[1] + 0.4))           # "call Minchu!": he flaps a hand at her
    caught = S(t, l10b[0] + 0.2, l10b[0] + 0.6) * (1 - S(t, LE0 - 0.1, LE0 + 0.3))         # found out: his head sinks
    running = S(t, RUN0 - 0.25, RUN0) * (1 - S(t, RUN1, RUN1 + 0.3))
    k_o, k_w = VO(t, "kitti")
    aim = S(t, l3[0] - 0.2, l3[0] + 0.45) * (1 - S(t, l3[1] + 0.45, l3[1] + 1.05))      # "look there!": he points at the hole
    K.arms(KP, t, ("arms_up", shout), ("hands_by_face", worry), ("cheer", cheer),     # "Minchu!"; worried; hooray
           ("wave", wave, 1), ("fist_pump", boast, 1),                                 # bye; his boast
           (POINT, aim * (1 - turn_away), -1), ("flap", urge * (1 - turn_away), -1))   # "look there!"; "call him!"
    K.swing_arms(KP, feet, 1.5)                                                        # running, each arm swings against its own leg
    startle = max([math.sin(math.pi * (t - b) / 0.3) for b in (BARKS[5], BARKS[6]) if b <= t <= b + 0.3] or [0.0])
    kitti.location.z += 0.12 * startle + 0.05 * boast * abs(math.sin(9 * t))
    KP["head"].rotation_euler = (0.3 * caught + 0.07 * k_o, 0, (-0.35 * point - 0.5 * urge) * (1 - turn_away) + 0.05 * math.sin(1.1 * t + 2))
    K.mouth(KP, max(k_o, 0.5 * cheer, 0.25 * worry, chant), k_w if k_o >= chant else chant_w); K.smile(KP, fear < 0.5); K.hide(teeth, fear > 0.5)
    K.idle(KP, t, amount=1 - running)
    # Biscuit: races round Kitti along a curve (he faces the way he runs, his legs trot by the distance), barks him
    # to a stop, and stays in front of him. In the ending he runs a lap round everyone, then turns to face us.
    ran = BIS_LEN * K.travel(t, BT0, BT1, 0.25, 0.3); lap = LAP_LEN * K.travel(t, LAP0, LAP1, 0.45, 0.5)
    racing = 1.0 if (0 < ran < BIS_LEN or 0 < lap < LAP_LEN) else 0.0; bk = bark(t)
    to_kitti = S(t, BT1 + 0.05, BT1 + 0.5)                # his turn to Kitti ends before the cut
    to_cam = S(t, LAP1 - 0.1, LAP1 + 0.8)
    if t < LAP0 - 0.3:
        px, py, _ = BIS_AT(ran); heading = turn_to(turn_to(FACE, bis_heading(ran), S(ran, 0.0, 1.5)), BIS_TO_KITTI, 0.8 * to_kitti)
    else:
        rest = turn_to(bis_heading(BIS_LEN), BIS_TO_KITTI, 0.8)
        px, py, _ = LAP_AT(lap); heading = turn_to(turn_to(rest, bis_heading(lap, LAP_AT, LAP_LEN), S(t, LAP0 - 0.3, LAP0 + 0.2)), 0.35, to_cam)
    K.trot(BP, ran + lap + BIS_CYCLE * (to_kitti + 1.5 * to_cam), BIS_CYCLE, 0.8 if racing else 0.4)
    stepping = 0.05 * abs(math.sin(2 * math.pi * to_kitti)) + 0.05 * abs(math.sin(3 * math.pi * to_cam))
    pup.location = (px, py, GROUND + 0.16 * bk + 0.05 * racing * abs(math.sin(2 * math.pi * (ran + lap) / BIS_CYCLE)) + stepping + 0.6 * hop2)
    pup.rotation_euler = (0, 0, heading)
    K.dog_pose(BP, t, bark=bk, wag=0.3 + 0.7 * max(cheer, face_cam, racing),             # he barks; his tail goes when he runs or is happy
               look=(0.25 * boast * (0.5 + 0.5 * math.sin(4 * t)), 0.3 * boast * math.sin(2.1 * t)))   # and he joins in Kitti's boast
    # Minchu
    grow = min(max((t - W0) / (W1 - W0), 0.0), 1.0)                  # how much of the bridge of light is made
    pull = min(max(xf - NET_X, 0.0) / 9.0, 1.0) * (1 - S(t, T_STOP + 0.3, T_STOP + 0.9))   # how hard the net drags on him
    p = minchu_pos(t) + Vector((0, 0, hop2))
    flying = ((1 - S(t, A0 + 0.3, A1)) + S(t, FLY0, FLY0 + 0.5) * (1 - S(t, FLY1 - 0.5, FLY1))
              + S(t, VISIT0, VISIT0 + 0.4) * (1 - S(t, VISIT1 - 0.45, VISIT1)) + S(t, LAND0, LAND0 + 0.45) * (1 - S(t, LAND1 - 0.45, LAND1)))
    lean = -1.15 if t < A1 else (0.5 if VISIT0 - 0.1 < t < VISIT1 + 0.1 else 1.0)
    K.hide(minchu, t < A0 - 0.02, (1.2, 1.2, 1.2))
    sway = math.sin(5 * math.pi * grow) * (1 - grow * 0.6)          # his hands follow the ends of the growing bridge
    visiting = S(t, VISIT0 + 0.3, VISIT1) * (1 - S(t, LAND0, LAND0 + 0.4))
    minchu.location = p + Vector((-0.5 * pull, 0, 0.02 * pull * math.sin(40 * t) * (v > 0.05)))
    minchu.rotation_euler = (0, lean * flying - 0.3 * pull, -0.5 * visiting)        # at the bus he turns a little to the children
    weaving = S(t, W0 - 0.3, W0) * (1 - S(t, W1 - 0.1, W1 + 0.25)); netting = S(t, N0 - 0.2, N0) * (1 - S(t, T_STOP, T_STOP + 0.4))
    fist = (S(t, LE0 + 0.5, LE0 + 1.1) + S(t, A1, A1 + 0.5) * (1 - S(t, MI0 - 0.6, MI0 - 0.1))
            + S(t, l6c[0], l6c[0] + 0.45) * (1 - S(t, l6c[0] + 1.1, l6c[0] + 1.6)))
    amused = S(t, l10[0] + 0.4, l10[0] + 0.9) * (1 - S(t, LE0 + 0.15, LE0 + 0.5))          # he looks at Kitti and shrugs
    hello = max(S(t, VISIT1 - 0.2, VISIT1 + 0.4) * (1 - S(t, LAND0 - 0.4, LAND0)), S(t, UP0 - 0.1, UP0 + 0.5))   # waving to the children, and goodbye
    K.arms(MP, t, ("fly", flying), ("arms_out", weaving, 0, {"swing": sway}),   # weaving: hands out, following the ends of the bridge
           ("arms_out", netting), ("shrug", amused), ("fist_up", fist, 1, {"shake": ending}),
           ("wave", hello, 1 if t < UP0 - 0.2 else 0))                          # hello to the children; both hands for goodbye
    for sx in (-1, 1):
        MP[f"arm{sx}"].rotation_euler.x -= 0.5 * pull                             # the net drags his arms back
        MP[f"leg{sx}"].rotation_euler = (0.25 * flying, 0, -sx * 0.06 * (1 - flying))
    m_o, m_w = VO(t, "minchu")
    MP["head"].rotation_euler = (0.3 * weaving + 0.07 * m_o, 0, 0.55 * amused + 0.35 * weaving * sway - 0.5 * visiting + 0.05 * math.sin(1.5 * t + 1))
    K.mouth(MP, max(m_o, chant), m_w if m_o >= chant else chant_w)
    K.idle(MP, t, amount=(1 - flying) * (1 - max(weaving, netting)) * 0.8)
    glow.location = p + Vector((3.0, 2.0, 1.5)); glow.data.energy = 600 * weaving
    # no hand in a body, its own or anyone's
    K.clear_all(EVERYONE)
    # the bridge of light and the beams that make it
    for sx in (-1, 1):
        light[sx].scale = (1e-4, 1e-4, 1e-4) if t < W0 else (max(grow, 1e-4), 1, 1)
    hand = {sx: K.where(MP[f"hand{sx}"]) for sx in (-1, 1)}
    for sx in (-1, 1):
        tip = (sx * GAP * (1 - grow) + sx * 0.15, 3.6 * math.sin(5 * math.pi * grow) * (1 - grow * 0.6), 0.16)
        K.place_rod(weave_beam[sx], hand[sx], tip, W0 - 0.05 <= t <= W1 + 0.05)
    mirror = K.where(glint); chest = p + Vector((0, 0, 1.45))
    reach = S(t, AIM_CUT - 0.75, AIM_CUT - 0.1); gone_b = S(t, W1 - 0.15, W1 + 0.25)   # it leaves her mirror and reaches him inside the close shot; gone before the next cut
    K.place_rod(sunbeam, mirror.lerp(chest, gone_b), mirror.lerp(chest, reach), 0.01 < reach and gone_b < 0.99)
    # the net of light: two posts on the bridge walls, strands between them; it lets go once the bus stands still
    up = S(t, N0, N0 + 0.4) * (1 - S(t, T_STOP + 0.8, T_STOP + 1.2))
    spread = min(max((t - N0 - 0.35) / (N1 - N0 - 0.35), 0.0), 1.0) * (1 - S(t, T_STOP + 0.3, T_STOP + 0.9))
    for sy in (-1, 1):
        K.hide(pillar[sy], up < 0.01, (1, 1, 2.4 * up))
        K.place_rod(net_beam[sy], hand[sy], (NET_X, sy * NET_Y, 1.0 + 2.4 * up), N0 - 0.05 <= t <= N1 + 0.1)
    ylim = -NET_Y + 2 * NET_Y * spread
    ys = (-NET_Y, BUS_Y - 1.25, BUS_Y + 1.25, NET_Y)
    for z in NET_Z:
        for k in range(3):
            ya, yb = ys[k], min(ys[k + 1], ylim)
            K.place_rod(strand[(z, k)], (net_x(ya, xf), ya, z), (net_x(yb, xf), yb, z), spread > 0 and yb > ya + 0.01)
    for y in NET_UP:
        K.place_rod(upright[y], (net_x(y, xf), y, NET_Z[-1] + 0.05), (net_x(y, xf), y, NET_Z[0] - 0.05), spread > 0 and y < ylim)
    return xf, bx

# ---- cameras: each returns (position, look-at point, lens). Some beats are told in two or three shots -------------
def shot_name(t):
    name = next((b["id"] for b in TL["beats"] if b["start"] - 1e-6 <= t < b["end"] - 1e-6), TL["beats"][-1]["id"])
    if name == "driver" and t >= GAP_CUT - 1e-6: return "the_gap"
    if name == "brake" and t < PEDAL_B - 1e-6: return "pedal"
    if name == "kitti_sees" and t >= SEE_A - 1e-6: return "bus_coming"
    if name == "call" and t >= CALL_A - 1e-6:
        if t < CALL_B - 1e-6: return "chukki_calls"
        return "bus_nearer" if t < NEAR_B - 1e-6 else "call_back"
    if name == "mirror" and t < AIM_CUT - 1e-6: return "chukki_aims"
    if name == "weave" and t >= WON0 - 1e-6: return "oncoming" if t < WON1 - 1e-6 else "weave_done"
    if name == "lesson": return "kitti_hero"               # the ending is one shot that slowly moves round them
    if name == "cross" and t >= CATCH_CUT - 1e-6: return "catch"
    return name

BEAT_OF = {"weave_done": "weave", "call_back": "call", "bus_nearer": "call", "bus_coming": "kitti_sees", "pedal": "brake"}
in_bus = lambda bx, x, y, z: (bx + x, BUS_Y + y, 0.11 + z)     # a point given in the bus's own frame
UP_ROAD = lambda xf: (xf - 4.0, BUS_Y, 1.7)                     # the bus, seen from far ahead of it

def shot(name, t, xf, bx):
    a, b = B.get(BEAT_OF.get(name, name), (0, 1)); u = (t - a) / (b - a)
    if name == "bus_races":                                    # from ahead of the bus, round to its side
        w = S(t, a, b); return (bx + 13.0 - 10.5 * w, -7.0 - 5.5 * w, 2.4), (bx + 2.5 - 2.0 * w, BUS_Y, 1.9), 30
    if name == "driver":      return (bx + 8.6, -4.6, 2.75), (bx + 4.2, BUS_Y - 0.72, 2.5), 45
    if name == "pedal":       return in_bus(bx, 4.80, -1.10, 1.58), in_bus(bx, 4.08, -0.84, 1.05), 22   # inside the cab: his shoe on the dead pedal
    if name == "brake":       return (bx + 4.5, -3.3, 2.85), (bx + 4.15, BUS_Y - 0.75, 2.6), 50        # close on his face, from his side: his arms reach away to the wheel
    if name == "driver_brave": return (bx + 2.3, -4.2, 2.85), (bx + 3.2, BUS_Y - 0.75, 2.6), 34        # he turns to the children: his face, and theirs
    if name in ("bus_coming", "bus_nearer"):                   # what Kitti sees, through a long lens: the hole, the road, the bus coming
        x, y, z = UP_ROAD(xf); return (44.0, -1.5, 2.6), (x, y, 1.0), 150
    if name == "kitti_sees":  return (37.0, -14.5, 1.5), (33.7, -8.2, 1.25), 40
    if name == "chukki_calls": return (34.9, -11.3, 1.35), (33.0, -8.0, 1.45), 42
    if name == "chukki_aims":  return (34.7, -11.0, 1.5), (32.7, -8.0, 1.5), 40
    if name == "the_gap":
        w = S(t, GAP_CUT, B["driver"][1] + 0.4); return lerp((24.0, -33.0, 12.0), (20.5, -27.5, 10.0), w), (0.0, 0.0, -0.5), 35
    if name == "kitti_runs":  return (39.1, -17.0, 1.4), (35.6, -9.4, 1.1), 30
    if name in ("call", "call_back"): return (36.9, -16.2 + 0.4 * u, 2.5), (35.8, -9.4, 1.35), 31     # a little above their heads: the park behind them; Biscuit in the frame too
    if name == "bus_kids":    return (bx - 1.0 + 1.5 * u, -5.8, 2.7), (bx - 1.7, BUS_Y, 2.45), 40
    if name == "arrive":                                       # wide while he flies in, then close for his line
        w = S(t, A0 + 0.6, A0 + 1.6)
        return lerp((2.0, -21.0, 2.4), (2.2, -13.0, 4.8), w), lerp((0.0, -4.5, 4.0), (0.0, -6.5, 5.5), w), 30
    if name == "mirror":      return (-7.8, -12.8, 3.0), (10.0, -5.0, 6.0), 28     # from below him: he is against the sky, the beam comes up to him
    if name == "oncoming":    return (16.0, -4.0, 6.0), (-18.0, -0.5, 1.5), 36                  # from over the far stub: the hole, and the bus coming at it
    if name in ("weave", "weave_done"): return (3.0 - 2.5 * u, -18.5, 2.6 + 0.6 * u), (-0.5 + 0.5 * u, -2.5, 3.7), 30
    if name == "cross":
        w = (t - C0) / (CATCH_CUT - C0); return (4 + 5 * w, -34 + 1.5 * w, 16 - 2 * w), (max(xf, -8) * 0.65 + 5, 0, 1.5), 32
    if name == "catch":       return (19.0, -19.5, 5.0), (21.5, 0.0, 3.5), 26          # straight in front of the net: the river behind Minchu, not the park's trees
    if name == "thanks":      return (BX_STOP + 2.4 - 0.6 * u, -11.0 + 0.6 * u, 2.5), (BX_STOP - 0.2, BUS_Y - 0.9, 2.45), 40
    if name == "kitti_hero":                                   # a slow turn round them through the ending; at the very end, up after Minchu
        w = S(t, LE0, LE0 + 3.0); spin = 0.12 * S(t, LE0 + 0.5, END); rise = S(t, UP0, UP0 + 1.2)
        ox, oy = lerp((0.1, -8.2), (0.0, -10.2), w); ox, oy = ox * math.cos(spin) - oy * math.sin(spin), ox * math.sin(spin) + oy * math.cos(spin)
        return (35.2 + ox, -9.4 + oy, lerp(3.6, 4.0, w) + 0.6 * rise), (lerp(35.2, 35.0, w), -9.4, lerp(1.15, 1.35, w) + 2.4 * rise), 34   # high enough that the grass, not the trees, is behind their heads
_hole = lambda t, xf, bx: ((11.0, -9.0, 5.4), (-6.0, -2.0, 2.6), 30)
def _park(t, xf, bx):                                     # tall: one unbroken shot from above eye height, so the far girl sits above the near boy
    w = S(t, B["kitti_runs"][0], B["call"][1])            # and the bridge and river fill the top of the phone instead of empty sky
    return lerp((38.2, -13.6, 3.0), (38.2, -13.6, 2.5), w), lerp((35.9, -9.4, 0.85), (35.8, -9.8, 0.95), w), 32
_cab = lambda t, xf, bx: ((bx + 8.2, -3.8, 2.75), (bx + 4.1, BUS_Y - 0.72, 2.55), 60)
TALL_SHOT = {                                              # the Short is tall: the same moments, framed for a phone
    "bus_races":   lambda t, xf, bx: ((bx + 16.0 - 2.0 * (t / B["bus_races"][1]), -5.5, 2.6), (bx + 3.0, BUS_Y, 2.0), 35),
    "driver": _cab, "brake": lambda t, xf, bx: ((bx + 6.2, -2.4, 2.3), (bx + 4.05, BUS_Y - 0.75, 2.55), 62),
    "pedal":       lambda t, xf, bx: (in_bus(bx, 4.78, -1.12, 1.62), in_bus(bx, 4.08, -0.84, 1.05), 20),
    "driver_brave": lambda t, xf, bx: ((bx + 2.4, -3.9, 2.8), (bx + 3.0, BUS_Y - 0.7, 2.55), 34),
    "bus_coming":  lambda t, xf, bx: ((44.0, -1.5, 2.6), UP_ROAD(xf)[:2] + (1.0,), 105), "bus_nearer": lambda t, xf, bx: ((44.0, -1.5, 2.6), UP_ROAD(xf)[:2] + (1.0,), 105),
    "kitti_sees":  lambda t, xf, bx: ((35.1, -13.2, 1.5), (34.0, -8.1, 1.3), 38),
    "chukki_calls": lambda t, xf, bx: ((34.2, -11.6, 1.3), (33.0, -8.0, 1.35), 55),
    "chukki_aims": lambda t, xf, bx: ((34.5, -11.4, 1.4), (32.85, -8.0, 1.4), 52),
    "the_gap":     lambda t, xf, bx: ((22.0, -30.0, 13.0), (1.0, 0.0, -2.5), 34),
    "kitti_runs": _park, "call": _park, "call_back": _park,
    "arrive":      lambda t, xf, bx: (lerp((2.0, -21.0, 2.4), (2.0, -12.5, 4.6), S(t, A0 + 0.45, A0 + 1.5)),
                                      lerp((0.0, -4.5, 4.0), (0.0, -6.5, 5.6), S(t, A0 + 0.45, A0 + 1.5)), 30),
    "bus_kids":    lambda t, xf, bx: ((bx + 3.2, -5.0, 2.75), (bx - 1.4, BUS_Y - 0.8, 2.45), 42),
    "weave": _hole, "oncoming": _hole,
    "mirror":      lambda t, xf, bx: ((-4.6, -10.6, 3.2), (2.0, -6.2, 6.6), 30),
}
cam = K.new_camera("cam", 35); sc.camera = cam

def set_frame(f):
    t = (f - 1) / FPS
    xf, bx = pose(t)
    name = shot_name(t)
    loc, target, lens = (TALL_SHOT[name] if TALL and name in TALL_SHOT else lambda *a: shot(name, *a))(t, xf, bx)
    K.look(cam, loc, target, lens)
    cab_lamp.data.energy = 60.0 if name == "pedal" else 0.0     # the footwell is dark inside the bus: a lamp for its one shot
    return name

K.sky_and_sun(samples=SAMPLES)

# ---- the sounds the picture needs, with their times ---------------------------------------------------------------
names = [shot_name((f - 1) / FPS) for f in range(1, NF + 1)]
starts = [f for f in range(NF) if f == 0 or names[f] != names[f - 1]]
events = {
    "seconds": SECONDS, "bus_until": round(T_STOP, 3), "edge": round(T_EDGE, 3), "net_hit": round(T_NET, 3), "stop": round(T_STOP, 3),
    "barks": [round(b, 3) for b in BARKS], "horn": [round(l2[1] + 0.05, 3), round(B["bus_kids"][0] + 0.05, 3), round(l5d[1] + 0.1, 3)],
    "whoosh": [round(A0, 3), round(FLY0, 3), round(VISIT0, 3), round(LAND0, 3), round(UP0, 3)],
    "sparkle": [round(shout0 + 0.2, 3), round(l5m[0], 3), round(AIM_CUT - 0.75, 3), round(N0, 3)],
    "weave": [round(W0, 3), round(W1, 3)], "cheer": round(T_STOP + 0.3, 3), "laugh": round(l10b[1] + 0.1, 3),
    "cuts": [round(f / FPS, 4) for f in starts[1:]], "shots": [names[f] for f in starts],
}
def _bus_heard(f):                                      # how far the bus is from the camera, and how fast it goes, per frame
    t = (f - 1) / FPS; xf, v, _ = bus_at(t)
    loc = shot(names[f - 1], t, xf, xf - FRONT)[0]
    return round((Vector(loc) - Vector((xf - FRONT, BUS_Y, 1.5))).length, 2), round(v, 2)
events["bus_distance"], events["bus_speed"] = [list(x) for x in zip(*[_bus_heard(f) for f in range(1, NF + 1)])]
if not TALL: json.dump(events, open(os.path.join(HERE, "events.json"), "w"), indent=1)
print("PLAN bus starts %.0f m from the edge at %.1f m/s; edge %.2f s; net %.2f s at %.1f m/s; stopped %.2f s with the front at x=%.1f"
      % (-GAP - X_START, bus_at(0)[1], T_EDGE, T_NET, V_NET, T_STOP, X_STOP))

def render(f, path):
    sc.frame_set(f); set_frame(f); sc.render.filepath = path; bpy.ops.render.render(write_still=True)

if STILLS:
    os.makedirs(STILLS, exist_ok=True)
    times = [float(x) for x in opt("--at").split(",")] if opt("--at") else [(starts[i] + 0.6 * ((starts + [NF])[i + 1] - starts[i])) / FPS for i in range(len(starts))]
    for t in times:
        f = min(int(round(t * FPS)) + 1, NF)
        render(f, os.path.join(STILLS, "t%06.2f.png" % t)); print("STILL %.2f %s" % (t, set_frame(f)))
elif FRAMES:
    os.makedirs(FRAMES, exist_ok=True)
    for f in range(int(opt("--from", "1")), int(opt("--to", str(NF))) + 1):
        render(f, os.path.join(FRAMES, "f_%04d.png" % f))
    print("frames written:", FRAMES)
