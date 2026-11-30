# Measure, frame by frame, where Kitti's feet are in the world while he runs. A planted foot must not move.
import sys, runpy, math, bpy
from mathutils import Vector
scene = sys.argv[sys.argv.index("--") + 1]
sys.argv = sys.argv[:sys.argv.index("--") + 1]
g = runpy.run_path(scene)
pose, K, KP, FPS = g["pose"], g["K"], g["KP"], g["FPS"]
RUN0, RUN1, KIT_DIR, KIT_RUN, STEP = g["RUN0"], g["RUN1"], g["KIT_DIR"], g["KIT_RUN"], g["STEP"]
print("run %.2f to %.2f s, %.2f m; dog path %.2f m from %.2f to %.2f s" % (RUN0, RUN1, KIT_RUN, g["BIS_LEN"], g["BT0"], g["BT1"]))
last, worst_slide, worst_height = {}, 0.0, 0.0
f0, f1 = int(RUN0 * FPS) - 1, int(RUN1 * FPS) + 3
for f in range(f0, f1 + 1):
    t = (f - 1) / FPS; pose(t); bpy.context.view_layer.update()
    feet = K.steps(g["KIT_RUN"] * K.travel(t, RUN0, RUN1, 0.3, 0.35), KIT_RUN, STEP)
    row = "%6.2fs" % t
    for i, sx in enumerate((-1, 1)):
        p = KP[f"leg{sx}"].matrix_world @ Vector((0, 0, -0.82))
        along = p.x * KIT_DIR[0] + p.y * KIT_DIR[1]; planted = feet[i][1] == 0.0
        if planted and last.get(sx) and last[sx][1]:
            worst_slide = max(worst_slide, abs(along - last[sx][0])); 
        if planted: worst_height = max(worst_height, abs(p.z - g["GROUND"]))
        last[sx] = (along, planted)
        row += "   foot%+d %s along %.3f  height %+.3f" % (sx, "DOWN" if planted else "up  ", along, p.z - g["GROUND"])
    print(row)
print("WORST planted-foot slide between frames: %.4f m; worst planted-foot height off the ground: %.4f m" % (worst_slide, worst_height))
pup = g["pup"]; prev = None; vmax = 0
for f in range(int(g["BT0"] * FPS), int(g["BT1"] * FPS) + 3):
    t = (f - 1) / FPS; pose(t); p = pup.location.copy()
    if prev: vmax = max(vmax, (p - prev).length * FPS)
    prev = p
print("dog top speed %.2f m/s; trot cycle %.2f m (%.1f frames a cycle at top speed)" % (vmax, g["BIS_CYCLE"], g["BIS_CYCLE"] / vmax * FPS))
# nothing may turn in a frame: the fastest turn of each figure, over the whole film
import math as _m
for who, o in (("dog", pup), ("Kitti", g["kitti"]), ("Chukki", g["chukki"]), ("Minchu", g["minchu"])):
    prev, worst, when = None, 0.0, 0.0
    for f in range(1, g["NF"] + 1):
        t = (f - 1) / FPS; pose(t); a = o.rotation_euler.z
        d = abs((a - prev + _m.pi) % (2 * _m.pi) - _m.pi) if prev is not None else 0.0   # a heading that wraps round (73 to -283 degrees) is a 3-degree turn
        if d > worst: worst, when = d, t
        prev = a
    print("WORST turn in one frame, %s: %.1f degrees at %.2f s%s" % (who, _m.degrees(worst), when, "   <-- SNAP" if _m.degrees(worst) > 20 else ""))
