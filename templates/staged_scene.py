"""This episode is staged by the kit (tools/blender/auto_stage.py) from script.json: its "stage" (the place, who
stands where, who walks in, who holds what) and each line's "do", "to", "eyes", "mood", "shot". Write story here only
when the kit's staging cannot tell it; then say what was missing in series/CORRECTIONS.md, so the kit learns it."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tools", "blender"))
import auto_stage
FPS, NF, set_frame, pose = auto_stage.play(__file__)
