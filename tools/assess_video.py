#!/usr/bin/env python3
"""Measure what the bus is actually doing in a film, shot by shot.

Looking at a handful of still frames cannot show speed, direction or what
happens at a cut. This script measures them:

  * finds the bus in every frame (largest strongly-yellow blob)
  * measures how the bus moves on screen and how the background moves
  * bus speed relative to the world = bus motion minus background motion,
    expressed in BUS LENGTHS PER SECOND so shots at different zoom compare
  * growth = how fast the bus gets bigger or smaller on screen (it is driving
    toward or away from the camera)
  * flags a bus that is visible but not moving ("FROZEN")
  * compares speed and direction on both sides of every cut
  * writes dense picture strips (6 frames per second) for every shot and a
    before/after strip for every cut, to be looked at by eye

usage: assess_video.py FILM.mp4 OUT_DIR --cuts 4,8,15,20,25 [--names A,B,C,D,E,F]
"""
import argparse, json, math, os, sys
import cv2
import numpy as np

W = 480  # analysis width


def bus_mask(bgr):
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    # the bus is a deep, strongly saturated yellow; pale yellow buildings are weaker (saturation below about 165)
    m = cv2.inRange(hsv, (14, 172, 130), (28, 255, 255))
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    n, lab, stats, cent = cv2.connectedComponentsWithStats(m)
    if n < 2:
        return None
    i = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
    area = stats[i, cv2.CC_STAT_AREA]
    if area < 0.001 * m.size:
        return None
    x, y, w, h = stats[i, :4]
    return {"mask": lab == i, "area": float(area), "box": (int(x), int(y), int(w), int(h)),
            "cx": float(cent[i][0]), "cy": float(cent[i][1])}


def arrow(dx, dy, eps):
    if math.hypot(dx, dy) < eps:
        return "still"
    a = math.degrees(math.atan2(-dy, dx)) % 360
    names = ["right", "up-right", "up", "up-left", "left", "down-left", "down", "down-right"]
    return names[int((a + 22.5) // 45) % 8]


def analyse(path, cuts, names, out):
    cap = cv2.VideoCapture(path)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    nfr = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    dur = nfr / fps
    bounds = [0.0] + cuts + [dur]
    shots = [{"name": names[i] if i < len(names) else f"shot{i+1}", "t0": bounds[i], "t1": bounds[i + 1],
              "rows": [], "strip": []} for i in range(len(bounds) - 1)]
    prev_gray, prev_bus, prev_shot = None, None, -1
    cut_frames = {i: {"before": [], "after": []} for i in range(len(cuts))}
    recent = []
    for f in range(nfr):
        ok, frame = cap.read()
        if not ok:
            break
        t = f / fps
        si = max(i for i in range(len(shots)) if t >= shots[i]["t0"] - 1e-6)
        small = cv2.resize(frame, (W, int(frame.shape[0] * W / frame.shape[1])))
        gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
        bus = bus_mask(small)
        sh = shots[si]
        # picture strips: 6 fps per shot
        if int(t * 6) != int((t - 1 / fps) * 6) or f == 0:
            sh["strip"].append((t, small.copy()))
        # frames around cuts
        recent.append((t, small.copy()))
        recent = recent[-10:]
        if si != prev_shot and prev_shot >= 0:
            cut_frames[si - 1]["before"] = [recent[-10], recent[-6], recent[-2]] if len(recent) >= 10 else recent[:-1][-3:]
        if si > 0 and len(cut_frames[si - 1]["after"]) < 3 and (f - int(round(shots[si]["t0"] * fps))) in (0, 4, 8):
            cut_frames[si - 1]["after"].append((t, small.copy()))
        if prev_gray is not None and si == prev_shot:
            flow = cv2.calcOpticalFlowFarneback(prev_gray, gray, None, 0.5, 3, 21, 3, 5, 1.1, 0)
            diff = float(np.mean(cv2.absdiff(prev_gray, gray)))
            row = {"t": t, "diff": diff, "bus": False}
            if bus is not None and prev_bus is not None:
                m = bus["mask"] & prev_bus["mask"]
                bg = ~cv2.dilate((bus["mask"] | prev_bus["mask"]).astype(np.uint8), np.ones((25, 25), np.uint8)).astype(bool)
                if m.sum() > 50 and bg.sum() > 500:
                    bfx, bfy = np.median(flow[..., 0][m]), np.median(flow[..., 1][m])
                    # background motion measured in the band of rows around the bus (same depth as the road it is on)
                    y0, y1 = bus["box"][1], bus["box"][1] + bus["box"][3]
                    band = bg.copy(); band[:max(0, y0 - 10)] = False; band[min(gray.shape[0], y1 + 20):] = False
                    if band.sum() < 500:
                        band = bg
                    gfx, gfy = np.median(flow[..., 0][band]), np.median(flow[..., 1][band])
                    L = float(max(bus["box"][2], bus["box"][3]))
                    row.update({"bus": True, "L": L, "len_pct": 100 * L / W,
                                "bus_dx": float(bfx), "bus_dy": float(bfy), "bg_dx": float(gfx), "bg_dy": float(gfy),
                                "rel_dx": float(bfx - gfx), "rel_dy": float(bfy - gfy),
                                "grow": float(math.log(bus["area"] / prev_bus["area"])) * fps * 50,  # % length per second
                                "cx_pct": 100 * bus["cx"] / W, "cy_pct": 100 * bus["cy"] / gray.shape[0]})
            sh["rows"].append(row)
        prev_gray, prev_bus, prev_shot = gray, bus, si
    cap.release()

    os.makedirs(out, exist_ok=True)
    report, summary = [], []
    for sh in shots:
        rows = [r for r in sh["rows"] if r["bus"]]
        vis = len(rows) / max(1, len(sh["rows"]))
        line = {"shot": sh["name"], "from": round(sh["t0"], 2), "to": round(sh["t1"], 2), "bus_visible_pct": round(100 * vis)}
        report.append(f"\n=== Shot {sh['name']}  {sh['t0']:.1f}s to {sh['t1']:.1f}s   bus visible in {100*vis:.0f}% of frames")
        if rows:
            report.append("  time   bus size  bus speed vs world      camera/background    growth   position")
            report.append("         (%width)  (bus lengths/sec, dir)  (%width/sec, dir)    (%/sec)  (x%, y%)")
            segs = []
            t = sh["t0"]
            while t < sh["t1"] - 1e-6:
                seg = [r for r in rows if t <= r["t"] < t + 0.5]
                if len(seg) >= 3:
                    L = np.median([r["L"] for r in seg])
                    rdx = np.median([r["rel_dx"] for r in seg]) * fps / L
                    rdy = np.median([r["rel_dy"] for r in seg]) * fps / L
                    gdx = np.median([r["bg_dx"] for r in seg]) * fps / W * 100
                    gdy = np.median([r["bg_dy"] for r in seg]) * fps / W * 100
                    grow = float(np.median([r["grow"] for r in seg]))
                    sp = math.hypot(rdx, rdy)
                    frozen = sp < 0.08 and abs(grow) < 4
                    segs.append({"t": t, "speed": sp, "dir": arrow(rdx, rdy, 0.08), "grow": grow, "frozen": frozen,
                                 "len_pct": float(np.median([r["len_pct"] for r in seg]))})
                    report.append(f"  {t:4.1f}s  {segs[-1]['len_pct']:5.1f}     {sp:5.2f}  {segs[-1]['dir']:<10}        "
                                  f"{math.hypot(gdx, gdy):5.1f}  {arrow(gdx, gdy, 1.0):<10}  {grow:+6.1f}   "
                                  f"({np.median([r['cx_pct'] for r in seg]):.0f}, {np.median([r['cy_pct'] for r in seg]):.0f})"
                                  + ("   <-- FROZEN: bus visible but not moving" if frozen else ""))
                t += 0.5
            if segs:
                line.update({"median_speed_bus_lengths_per_sec": round(float(np.median([s["speed"] for s in segs])), 2),
                             "main_direction": max(set(s["dir"] for s in segs), key=[s["dir"] for s in segs].count),
                             "median_growth_pct_per_sec": round(float(np.median([s["grow"] for s in segs])), 1),
                             "frozen_seconds": 0.5 * sum(s["frozen"] for s in segs),
                             "bus_size_pct_width_start_end": [round(segs[0]["len_pct"], 1), round(segs[-1]["len_pct"], 1)],
                             "first": segs[0], "last": segs[-1]})
        summary.append(line)
        # dense strip
        if sh["strip"]:
            tiles = []
            for t, im in sh["strip"]:
                im = cv2.resize(im, (320, 180))
                cv2.putText(im, f"{t:.2f}s", (6, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 0, 0), 3)
                cv2.putText(im, f"{t:.2f}s", (6, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1)
                tiles.append(im)
            cols = 6
            while len(tiles) % cols:
                tiles.append(np.zeros_like(tiles[0]))
            sheet = np.vstack([np.hstack(tiles[i:i + cols]) for i in range(0, len(tiles), cols)])
            cv2.imwrite(os.path.join(out, f"shot_{sh['name']}_strip.jpg"), sheet, [cv2.IMWRITE_JPEG_QUALITY, 82])

    report.append("\n=== Cuts (what changes between the last frames of one shot and the first frames of the next)")
    for i in range(len(cuts)):
        a, b = summary[i], summary[i + 1]
        fa, fb = a.get("last"), b.get("first")
        msg = f"  cut at {cuts[i]:.1f}s  {a['shot']} -> {b['shot']}: "
        if fa and fb:
            msg += (f"speed {fa['speed']:.2f} {fa['dir']} -> {fb['speed']:.2f} {fb['dir']} bus lengths/sec; "
                    f"bus size {fa['len_pct']:.0f}% -> {fb['len_pct']:.0f}% of frame width")
            flags = []
            if fb["frozen"] and not fa["frozen"]:
                flags.append("BUS STOPS AT THE CUT")
            if fa["speed"] > 0.15 and fb["speed"] < 0.4 * fa["speed"] and abs(fb["grow"]) < 10:
                flags.append("BUS MUCH SLOWER AFTER THE CUT")
            if fa["speed"] > 0.15 and fb["speed"] > 0.15 and {fa["dir"], fb["dir"]} in ({"left", "right"},):
                flags.append("BUS REVERSES SCREEN DIRECTION")
            msg += ("   <-- " + "; ".join(flags)) if flags else ""
        else:
            msg += "bus not measurable on one side (not visible)"
        report.append(msg)
        fr = cut_frames[i]["before"] + cut_frames[i]["after"]
        if fr:
            tiles = []
            for t, im in fr:
                im = cv2.resize(im, (320, 180))
                cv2.putText(im, f"{t:.2f}s", (6, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 0, 0), 3)
                cv2.putText(im, f"{t:.2f}s", (6, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1)
                tiles.append(im)
            cv2.imwrite(os.path.join(out, f"cut_{i+1}_{a['shot']}_to_{b['shot']}.jpg"), np.hstack(tiles), [cv2.IMWRITE_JPEG_QUALITY, 85])
    for s in summary:
        s.pop("first", None); s.pop("last", None)
    text = "\n".join(report)
    with open(os.path.join(out, "report.txt"), "w") as f:
        f.write(text + "\n\nSUMMARY\n" + json.dumps(summary, indent=1) + "\n")
    print(text)
    print("\nSUMMARY")
    for s in summary:
        print(" ", json.dumps(s))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("film"); ap.add_argument("out")
    ap.add_argument("--cuts", default=""); ap.add_argument("--names", default="")
    a = ap.parse_args()
    analyse(a.film, [float(x) for x in a.cuts.split(",") if x], [x for x in a.names.split(",") if x], a.out)
