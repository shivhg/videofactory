#!/usr/bin/env python3
"""Render, stitch and check one attempt at an episode.

An attempt folder holds:
    shots.json   the shot list (see templates/shots.json)
    stills/      start and end pictures, as NAME.png and/or NAME.url
    shots/       rendered clips, one per shot (written by `render`)
    assessment/  motion report, picture strips and dialogue (written by `build`)

  film.py render ATTEMPT [--only S3,S5] [--res 480p]   render shots (all, or only the named ones)
  film.py build  ATTEMPT [--out NAME.mp4]              stitch the shots, then run every check

Run with the project environment:  tools/.venv/bin/python tools/film.py ...
"""
import argparse, concurrent.futures as cf, json, os, shutil, subprocess, sys, time, urllib.request, uuid

HERE = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault("HF_KEY_FILE", os.path.join(os.path.dirname(HERE), "key.txt"))
sys.path.insert(0, HERE)
import hf  # noqa: E402

PRICE = {  # USD per second, listed rates on 28 Nov 2026
    ("alibaba/wan-3.0/image-to-video", "480p"): 0.0375, ("alibaba/wan-3.0/image-to-video", "720p"): 0.075,
    ("alibaba/wan-3.0/image-to-video", "1080p"): 0.15, ("kling-video/v4.0/image-to-video", "720p"): 0.1257,
    ("kling-video/v4.0/image-to-video", "1080p"): 0.1879,
}


def still_url(attempt, name):
    """Public URL for a still: reuse NAME.url, or upload NAME.png once and remember the URL."""
    base = os.path.join(attempt, "stills", name)
    if os.path.exists(base + ".url"):
        return open(base + ".url").read().strip()
    url = hf.upload(base + ".png")
    open(base + ".url", "w").write(url + "\n")
    return url


def render_one(attempt, cfg, shot, res):
    model = shot.get("model", cfg["model"])
    p = {"prompt": shot["prompt"], "image_url": still_url(attempt, shot["start"]),
         "duration": shot["seconds"] + shot.get("extra_seconds", 0), "resolution": res}
    if shot.get("end"):
        p["end_image_url"] = still_url(attempt, shot["end"])
    if shot.get("middle"):
        p["image_urls"] = [still_url(attempt, n) for n in shot["middle"]]
    if model.startswith("alibaba/wan"):
        p.update({"aspect_ratio": "16:9", "generate_audio": True})
    st, b = hf.call("POST", f"{hf.API}/{model}", p, headers={"Idempotency-Key": str(uuid.uuid4())})
    if st not in (200, 201, 202):
        return shot["name"], f"submit failed {st}: {b[:300].decode(errors='replace')}"
    r = json.loads(b)
    cost = PRICE.get((model, res), 0) * p["duration"]
    with open(hf.LOG, "a") as f:
        f.write(json.dumps({"t": time.strftime("%Y-%m-%d %H:%M:%S"), "model": model, "request_id": r["request_id"],
                            "attempt": attempt, "shot": shot["name"], "duration": p["duration"],
                            "resolution": res, "est_usd": round(cost, 3)}) + "\n")
    t0 = time.time()
    while time.time() - t0 < 45 * 60:
        time.sleep(8)
        st, b = hf.call("GET", r["status_url"])
        if st != 200:
            continue
        s = json.loads(b)
        if s["status"] in ("completed", "failed", "nsfw", "canceled"):
            break
    else:
        return shot["name"], "timed out"
    if s["status"] != "completed":
        return shot["name"], f"{s['status']}: {s.get('error')}"
    out = os.path.join(attempt, "shots", shot["name"] + ".mp4")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    if os.path.exists(out):  # keep earlier takes
        old = os.path.join(attempt, "shots", "earlier_takes")
        os.makedirs(old, exist_ok=True)
        shutil.move(out, os.path.join(old, f"{shot['name']}_{time.strftime('%H%M%S')}.mp4"))
    req = urllib.request.Request(s["video"]["url"], headers={"User-Agent": "hf-helper/1.0"})
    with urllib.request.urlopen(req, timeout=600) as resp, open(out, "wb") as f:
        f.write(resp.read())
    return shot["name"], f"ok in {int(time.time() - t0)}s, about ${cost:.2f}"


def render(attempt, only, res):
    cfg = json.load(open(os.path.join(attempt, "shots.json")))
    res = res or cfg.get("resolution", "480p")
    shots = [s for s in cfg["shots"] if not only or s["name"] in only]
    for s in shots:  # upload stills one at a time before the parallel part
        for n in [s["start"], s.get("end")] + s.get("middle", []):
            if n:
                still_url(attempt, n)
    with cf.ThreadPoolExecutor(max_workers=8) as ex:
        for name, msg in ex.map(lambda s: render_one(attempt, cfg, s, res), shots):
            print(f"{name}: {msg}", flush=True)


def build(attempt, out_name):
    cfg = json.load(open(os.path.join(attempt, "shots.json")))
    shots = cfg["shots"]
    out = os.path.join(attempt, out_name or cfg.get("film_name", "film.mp4"))
    size = {"480p": "854:480", "720p": "1280:720", "1080p": "1920:1080"}[cfg.get("output_size", "720p")]
    args, fc, cat = [], "", ""
    for i, s in enumerate(shots):
        args += ["-i", os.path.join(attempt, "shots", s["name"] + ".mp4")]
        a = s.get("skip_start", 0.0)  # seconds to drop from the start of the clip (e.g. a slow start)
        d = s["seconds"]
        fc += (f"[{i}:v]fps=30,scale={size}:flags=lanczos,setsar=1,format=yuv420p,trim={a}:{a + d},setpts=PTS-STARTPTS[v{i}];"
               f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,apad,atrim={a}:{a + d},asetpts=PTS-STARTPTS,"
               f"afade=t=in:d=0.04,afade=t=out:st={d - 0.04}:d=0.04[a{i}];")
        cat += f"[v{i}][a{i}]"
    fc += f"{cat}concat=n={len(shots)}:v=1:a=1[v][araw];[araw]loudnorm=I=-16:TP=-1.5:LRA=11[a]"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *args, "-filter_complex", fc, "-map", "[v]", "-map", "[a]",
                    "-c:v", "libx264", "-crf", "17", "-preset", "slow", "-pix_fmt", "yuv420p", "-c:a", "aac",
                    "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", out], check=True)
    print(f"film written: {out}")
    cuts, t = [], 0.0
    for s in shots[:-1]:
        t += s["seconds"]
        cuts.append(t)
    adir = os.path.join(attempt, "assessment")
    os.makedirs(adir, exist_ok=True)
    subprocess.run([sys.executable, os.path.join(HERE, "assess_video.py"), out, adir, "--cuts",
                    ",".join(str(c) for c in cuts), "--names", ",".join(s["name"] for s in shots)], check=True)
    said = subprocess.run([sys.executable, os.path.join(HERE, "transcribe.py"),
                           *[os.path.join(attempt, "shots", s["name"] + ".mp4") for s in shots]],
                          capture_output=True, text=True).stdout
    lines = ["\n=== Dialogue heard (speech-to-text; ignore shots where nobody is meant to speak)"]
    heard = dict(l.split(": ", 1) for l in said.strip().splitlines() if ": " in l)
    for s in shots:
        lines.append(f"  {s['name']}: expected {s.get('lines', '(no speech)')!r}\n      heard    {heard.get(s['name'] + '.mp4', '?')}")
    print("\n".join(lines))
    open(os.path.join(adir, "dialogue.txt"), "w").write("\n".join(lines) + "\n")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["render", "build"]); ap.add_argument("attempt")
    ap.add_argument("--only", default=""); ap.add_argument("--res", default=""); ap.add_argument("--out", default="")
    a = ap.parse_args()
    if a.cmd == "render":
        render(a.attempt, [x for x in a.only.split(",") if x], a.res)
    else:
        build(a.attempt, a.out)
