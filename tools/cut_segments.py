#!/usr/bin/env python3
"""Cut multi-shot segments into single shots and write shots.json, so film.py build can stitch and check them.

An attempt folder holds segments/NAME.mp4 (each one generation that may contain several shots) and
edit.json: {"film_name": ..., "shots": [{"name": "S1", "segment": "seg1", "from": 0.0, "to": 3.54, "lines": "..."}]}
Shots go into the film in the order listed, so shots can be re-ordered and trimmed freely.

  cut_segments.py ATTEMPT
"""
import json, os, subprocess, sys

a = sys.argv[1]
e = json.load(open(os.path.join(a, "edit.json")))
os.makedirs(os.path.join(a, "shots"), exist_ok=True)
shots = []
for s in e["shots"]:
    out = os.path.join(a, "shots", s["name"] + ".mp4")
    d = round(s["to"] - s["from"], 3)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", str(s["from"]), "-i",
                    os.path.join(a, "segments", s["segment"] + ".mp4"), "-t", str(d),
                    "-c:v", "libx264", "-crf", "14", "-preset", "fast", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", out], check=True)
    shots.append({"name": s["name"], "seconds": d, "lines": s.get("lines", "(no speech)"),
                  "from_segment": s["segment"], "from": s["from"], "to": s["to"]})
json.dump({"film_name": e["film_name"], "output_size": e.get("output_size", "720p"), "shots": shots},
          open(os.path.join(a, "shots.json"), "w"), indent=1)
print(len(shots), "shots,", round(sum(x["seconds"] for x in shots), 2), "seconds")
