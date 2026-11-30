"""Look sheet: Minchu and his friends standing in a row, for the owner to approve before any episode uses them.

  Blender -b -P tools/blender/look_sheet_characters.py -- OUT.png        (also prints where each one stands on screen)
"""
import os, sys, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import minchu_kit as K

out = sys.argv[sys.argv.index("--") + 1]
random.seed(3)
sc = K.new_scene(seconds=1)
K.box("grass", (80, 80, 0.2), (0, 0, -0.1), "grass")
K.box("path", (80, 3.2, 0.02), (0, -0.4, 0.01), "path")
for k in range(7):
    x = -18 + k * 6 + random.uniform(-1, 1); y = random.uniform(9, 16); h = random.uniform(3.0, 4.5)
    K.tube(f"trunk{k}", 0.4, h, (x, y, h / 2), "trunk")
    for j in range(3): K.ball(f"leaf{k}{j}", random.uniform(2.0, 2.8), (x + random.uniform(-1, 1), y, h + 1 + j * 0.8), "tree")
for k in range(5):
    for j in range(4): K.ball(f"cloud{k}{j}", random.uniform(4, 6), (-50 + k * 26 + j * 5, 120, random.uniform(26, 34)), "cloud", squash=(1.3, 1, 0.6))

spots = {}
r, P = K.chukki((-2.25, 0, 0)); spots["chukki"] = (-2.25, 0, 2.2)
P["arm-1"].rotation_euler = (0, -3.75, 0)                      # holding her mirror up and out
r, P = K.minchu((-0.65, 0, 0)); spots["minchu"] = (-0.65, 0, 2.5)
P["arm1"].rotation_euler = (0, 2.9, 0)                          # one fist in the air
r, P = K.kitti((0.95, 0, 0)); spots["kitti"] = (0.95, 0, 2.35)
P["arm-1"].rotation_euler = (0, -0.15, 0); P["arm1"].rotation_euler = (0, 3.6, 0)   # a big wave
r, P = K.biscuit((2.35, -0.2, 0), scale=1.25); spots["biscuit"] = (2.35, -0.2, 1.1)
r.rotation_euler = (0, 0, math.radians(-38))
P["tail"].rotation_euler = (-0.9, 0.3, 0)

K.sky_and_sun(samples=32)
cam = K.camera("front", 50, (0.05, -9.6, 1.55), (0.05, 0, 1.0)); sc.camera = cam
sc.render.filepath = out
bpy.ops.render.render(write_still=True)
for name, p in spots.items():
    x, y = K.screen_x(cam, p); print("SPOT %s %.4f %.4f" % (name, x, y))
print("look sheet written:", out)
