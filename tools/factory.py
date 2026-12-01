"""The video factory: one command per step of making an episode. See FACTORY.md for the whole line.

  tools/.venv/bin/python tools/factory.py status                                        how far every episode has got, and the open corrections
  tools/.venv/bin/python tools/factory.py doctor                                        is everything the factory needs installed and in place?
  tools/.venv/bin/python tools/factory.py new    series/minchu e02_ball_on_road         start an episode folder from the templates
  tools/.venv/bin/python tools/factory.py review series/minchu/e01_bus_and_bridge --script     print the brief for the cold script read
  tools/.venv/bin/python tools/factory.py cast   series/sukha_samsara                  every character of a series, full length and face, on one sheet
                                       (an episode folder instead: dressed as that episode's script.json "dress" says)
  tools/.venv/bin/python tools/factory.py voices series/minchu/e01_bus_and_bridge      speak the lines, set the timeline
  tools/.venv/bin/python tools/factory.py look   series/minchu/e01_bus_and_bridge      one picture per shot, as a sheet
  tools/.venv/bin/python tools/factory.py film   series/minchu/e01_bus_and_bridge      the silent picture   [--tall] [--scale 67] [--samples 16] [--jobs 3] [--join]
  tools/.venv/bin/python tools/factory.py mix    series/minchu/e01_bus_and_bridge      voices + real sounds + music onto the picture  [--tall] [sound_b.json]
  tools/.venv/bin/python tools/factory.py check  series/minchu/e01_bus_and_bridge      motion report, shot strips, cut strips, the episode's measurements  [--tall]
  tools/.venv/bin/python tools/factory.py thumb  series/minchu/e01_bus_and_bridge      the thumbnail: a sharp frame with the Kannada title
  tools/.venv/bin/python tools/factory.py all    series/minchu/e01_bus_and_bridge      film, mix, check, the tall Short and the thumbnail in one go  [--scale 67] [--samples 16]
  tools/.venv/bin/python tools/factory.py review series/minchu/e01_bus_and_bridge      print the brief for the cold picture review  [--scratch DIR]
  (a series whose series.json makes only the tall shape, like series/sukha_samsara, is always made tall: no --tall needed)
  tools/.venv/bin/python tools/factory.py kit                                           the kit's own test: every gesture on every character (after any change to the kit)

An episode folder holds: script.json (the lines), scene.py (the picture), sound.json (which music and sounds),
and what the steps make: voice/, timeline.json, events.json, look/, build/ (films), assessment/.
"""
import glob, json, os, re, shutil, subprocess, sys, tempfile, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BLENDER, FF = "/Applications/Blender.app/Contents/MacOS/Blender", "/opt/homebrew/bin/ffmpeg"
PY, PY_VOICE = os.path.join(ROOT, "tools/.venv/bin/python"), os.path.join(ROOT, "tools/.venv-indicf5/bin/python")
args = sys.argv[1:]
step = args[0] if args else "status"
flag = lambda name: name in args
opt = lambda name, default: args[args.index(name) + 1] if name in args else default

def episode():
    ep = os.path.abspath(args[1]); assert os.path.exists(os.path.join(ep, "script.json")), f"no script.json in {ep}"
    final = os.path.join(ep, "FINAL.md")                    # the owner called it final: its voices and picture stay as they are
    if step in ("voices", "look", "film", "mix", "thumb", "all") and os.path.exists(final):
        sys.exit(f"{os.path.relpath(ep, ROOT)} is final, so it is not made again:\n" + open(final, encoding="utf-8").read().strip()
                 + "\nA change goes into the next episode, through the kit and series/CORRECTIONS.md (LEARNINGS.md rule 31).")
    return ep

def run(cmd, **kw):
    print("  $", " ".join(os.path.relpath(c, ROOT) if isinstance(c, str) and c.startswith(ROOT) else str(c) for c in cmd)[:230], flush=True)
    return subprocess.run(cmd, check=True, **kw)

def shape():
    return "tall" if flag("--tall") else "wide"

def settings_of(series_dir):
    """A series' own settings (series/<name>/series.json). A series without the file is made the Minchu way: a wide
    film and a tall Short that points to it, for children."""
    d = {"shapes": ["wide", "tall"], "captions": False, "script_checklist": "The script checklist",
         "template": "templates/code_episode/script.json",
         "audience": "a one-minute Kannada cartoon for children of four to eight, in everyday spoken Kannada mixed with common English words",
         "viewer": "a six-year-old",                        # whom the cold picture review asks about
         # learned on the comedy and true of every series (the owner, 30 Nov 2026: the learning stays for all series): the cold
         # reader hears the lines without the picture notes; no long pause inside a line; an exact pause at every written
         # "...", even after one word; a beat before a new voice's first line
         "read_by_ear": True, "max_pause": 0.35, "dots_pause": 0.45, "first_gap": 0.8,
         "steps": 16}                                       # the voice model's refinement steps: half its default 32, half the time
    f = os.path.join(series_dir, "series.json")
    return {**d, **(json.load(open(f, encoding="utf-8")) if os.path.exists(f) else {})}

if len(args) > 1 and "--tall" not in args:                 # a series made only in the tall shape (series.json) is always tall
    _ep = os.path.abspath(args[1])
    if os.path.exists(os.path.join(_ep, "script.json")) and settings_of(os.path.dirname(_ep))["shapes"] == ["tall"]: args.append("--tall")

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
FONT = "'Noto Sans Kannada','Kannada Sangam MN','Kannada MN',sans-serif"   # single quotes: it sits inside style="..."
LETTERS = ("font-family:%s;font-weight:900;color:#ffd21f;-webkit-text-stroke:7px #1b0b3a;paint-order:stroke fill;"
           "text-shadow:0 8px 0 #1b0b3a,0 14px 24px rgba(0,0,0,.5)" % FONT)

FFPROBE = "/opt/homebrew/bin/ffprobe"

def captions(ep, tl, frame):
    """Kannada captions, for a series whose series.json asks for them: one see-through picture per spoken line, the size
    of a frame, drawn by Chrome and shown while the line is spoken. They sit between the top 14 percent and the bottom
    41 percent of the frame, clear of what Instagram draws over a Reel (the buttons, the name and the caption below)."""
    import html as H
    w, h = (int(v) for v in subprocess.run([FFPROBE, "-v", "error", "-show_entries", "stream=width,height", "-of", "csv=p=0", frame],
                                          capture_output=True, text=True, check=True).stdout.strip().split(","))
    cdir = os.path.join(ep, "build", f"captions_{w}"); os.makedirs(cdir, exist_ok=True)
    sc = json.load(open(os.path.join(ep, "script.json"), encoding="utf-8"))
    said = sorted(((tl["lines"][l["id"]]["start"], tl["lines"][l["id"]]["end"], l) for b in sc["beats"] for l in b["lines"]), key=lambda x: x[0])
    out, pages = [], []
    for i, (a, b, line) in enumerate(said):
        png = os.path.join(cdir, line["id"] + ".png"); nxt = said[i + 1][0] if i + 1 < len(said) else b + 1.0
        pages.append((f'<!doctype html><html lang="kn"><meta charset="utf-8"><body style="margin:0;width:{w}px;height:{h}px;position:relative">'
                    f'<div style="position:absolute;left:8%;right:18%;bottom:41%;text-align:center;font-family:{FONT};font-weight:800;'
                    f'font-size:{round(w * 0.068)}px;line-height:1.25;color:#fff;-webkit-text-stroke:{max(2, round(w * 0.009))}px #1b0b3a;'
                    f'paint-order:stroke fill;text-shadow:0 {round(w * 0.006)}px {round(w * 0.012)}px rgba(0,0,0,.55)">{H.escape(line["text"])}</div>'
                    f'</body></html>', png, w, h))
        out.append((png, a, min(b + 0.12, nxt)))
    from concurrent.futures import ThreadPoolExecutor         # all the captions at once: one Chrome each took a second a line
    with ThreadPoolExecutor(8) as pool: list(pool.map(lambda p: page_to_png(*p), pages))
    return out

def page_to_png(html, out, w, h):
    """Kannada lettering is drawn by Chrome (ffmpeg here cannot draw text). The page background stays see-through."""
    page = out[:-4] + ".html"; open(page, "w", encoding="utf-8").write(html)
    with tempfile.TemporaryDirectory() as profile:         # its own profile, so several can draw at once
        run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--default-background-color=00000000", f"--user-data-dir={profile}",
             f"--window-size={w},{h}", f"--screenshot={out}", "file://" + page], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

if step == "status":
    for series in sorted(glob.glob(os.path.join(ROOT, "series", "*", ""))):
        print(os.path.basename(series.rstrip("/")))
        ledger = os.path.join(series, "EPISODES.md"); ledger = open(ledger, encoding="utf-8").read() if os.path.exists(ledger) else ""
        for ep in sorted(glob.glob(os.path.join(series, "e[0-9]*", ""))):
            has = lambda p: bool(glob.glob(os.path.join(ep, p)))
            done = [name for name, p in (("script", "script.json"), ("voices", "timeline.json"), ("scene", "scene.py"), ("look sheet", "look/*"),
                                         ("wide picture", "build/*wide*silent.mp4"), ("wide film", "build/*wide*sound*.mp4"),
                                         ("tall Short", "build/*tall*sound*.mp4"), ("checks", "assessment/*/report.txt"),
                                         ("thumbnail", "thumbnail/*.png"), ("posted", "POSTED.md")) if has(p)]
            name = os.path.basename(ep.rstrip('/'))
            print(f"  {name:28s} made: " + ", ".join(done))
            row = next((l for l in ledger.splitlines() if l.startswith("|") and f"`{name}`" in l), None)
            if row: print("  " + " " * 28 + " ledger: " + row.split("|")[4].strip())
    rows = [l for l in open(os.path.join(ROOT, "series", "CORRECTIONS.md"), encoding="utf-8") if re.match(r"\| \d+ \|", l)]
    still = [l for l in rows if "open" in l.rsplit("|", 2)[1] or "came back" in l.rsplit("|", 2)[1]]
    print(f"corrections: {len(rows)} logged in series/CORRECTIONS.md, {len(still)} not yet closed")
    for l in still: print("  #" + l.split("|")[1].strip() + ": " + l.split("|")[4].strip())
elif step == "voices":
    ep = episode()
    cfg = settings_of(os.path.dirname(ep))                  # how the series speaks: the longest pause in a line, a "..." pause
    run([PY_VOICE, os.path.join(ROOT, "tools/voices.py"), os.path.join(os.path.dirname(ep), "cast.json"), os.path.join(ep, "script.json")]
        + [a for a in args[2:] if a != "--tall"] + [x for k in ("max_pause", "dots_pause", "first_gap", "steps") if cfg.get(k) for x in ("--" + k.replace("_", "-"), str(cfg[k]))], cwd=ROOT)
    tl = json.load(open(os.path.join(ep, "timeline.json"), encoding="utf-8"))
    if cfg.get("max_line_seconds"):                         # a caption has to be read while its line is spoken
        long = [f"{k} {v['end'] - v['start']:.2f} s" for k, v in tl["lines"].items() if v["end"] - v["start"] > cfg["max_line_seconds"]]
        print(f"lines longer than {cfg['max_line_seconds']} s, too long to read as a caption: " + (", ".join(long) if long else "none"))
    if cfg.get("seconds"):
        lo, hi = cfg["seconds"]; print(f"length {tl['seconds']:.1f} s: " + ("within" if lo <= tl["seconds"] <= hi else "OUTSIDE") + f" the series' {lo} to {hi} s")
    # a listening copy for the owner's ears before any picture: every line at its time, all at the same loudness
    import numpy as np, wave
    gains, ids = [], sorted(tl["lines"], key=lambda k: tl["lines"][k]["start"])
    for k in ids:
        with wave.open(os.path.join(ep, "voice", k + ".wav")) as w: sr = w.getframerate(); a = np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768.0
        p = (a[:len(a) // (sr // 50) * (sr // 50)].reshape(-1, sr // 50) ** 2).mean(1)    # 20 ms at a time; only where the voice
        talk = p[p > p.max() * 10 ** -3.5] if len(p) else np.ones(1)                     # speaks counts, so a pause in a line
        gains.append(10 ** ((-20.0 - 10 * np.log10(talk.mean() + 1e-12)) / 20))         # never makes it louder (row 93)
    os.makedirs(os.path.join(ep, "build"), exist_ok=True); listen = os.path.join(ep, "build", os.path.basename(ep) + "_voices_only.m4a")
    fade = lambda k: f"afade=t=in:d=0.01,afade=t=out:st={max(0.0, tl['lines'][k]['end'] - tl['lines'][k]['start'] - 0.05):.3f}:d=0.05"   # no dead stops (row 94)
    fc = "".join(f"[{i}:a]{fade(k)},volume={g:.3f},adelay={int(tl['lines'][k]['start'] * 1000)}:all=1[a{i}];" for i, (k, g) in enumerate(zip(ids, gains)))
    fc += "".join(f"[a{i}]" for i in range(len(ids))) + f"amix=inputs={len(ids)}:normalize=0,alimiter=limit=0.9,apad=whole_dur={tl['seconds']}[out]"
    subprocess.run([FF, "-loglevel", "error", "-y"] + [x for k in ids for x in ("-i", os.path.join(ep, "voice", k + ".wav"))]
                   + ["-filter_complex", fc, "-map", "[out]", "-ar", "48000", "-ac", "1", "-c:a", "aac", "-b:a", "128k", listen], check=True)
    print("to listen to, before any picture: " + os.path.relpath(listen, ROOT))
elif step == "look":
    ep = episode(); n = len(glob.glob(os.path.join(ep, "look", "v*"))) + 1; out = os.path.join(ep, "look", f"v{n}")
    extra = (["--tall"] if flag("--tall") else []) + (["--at", opt("--at", "")] if flag("--at") else [])
    run([BLENDER, "-b", "-P", os.path.join(ep, "scene.py"), "--", "--stills", out, "--scale", "50", "--samples", "8"] + extra, stdout=subprocess.DEVNULL)
    n = len(glob.glob(os.path.join(out, "t*.png")))
    tile = f"scale=270:480,tile=6x{-(-n // 6)}" if flag("--tall") else f"scale=640:360,tile=2x{-(-n // 2)}"
    run([FF, "-loglevel", "error", "-y", "-pattern_type", "glob", "-i", os.path.join(out, "t*.png"), "-vf", tile + ":padding=6:color=white",
         "-frames:v", "1", os.path.join(out, "sheet.png")])
    print("look sheet:", os.path.join(out, "sheet.png"))
elif step == "film":
    ep = episode(); tl = json.load(open(os.path.join(ep, "timeline.json"))); nf = int(tl["fps"] * tl["seconds"])
    short = tl.get("short") if flag("--tall") else None
    if short: nf = int(round(tl["fps"] * short["cut"]))     # the Short stops at its cliffhanger; a card follows
    jobs, scale, samples = int(opt("--jobs", "6")), opt("--scale", "67"), opt("--samples", "4")   # measured 30 Nov 2026: a minute
                                                            # of film in 50 s (3 jobs and 16 samples took 160 s)
    frames = os.path.join(ep, "build", f"frames_{shape()}_{scale}"); os.makedirs(frames, exist_ok=True)
    t0 = time.time(); procs = []
    if not flag("--join"):                                  # --join: the frames are already there, only make the film
        for old in glob.glob(os.path.join(frames, "*.png")): os.remove(old)
    def part(j, n=""):
        a, b = 1 + j * nf // jobs, (j + 1) * nf // jobs
        cmd = [BLENDER, "-b", "-P", os.path.join(ep, "scene.py"), "--", "--frames", frames, "--from", str(a), "--to", str(b),
               "--scale", scale, "--samples", samples] + (["--tall"] if flag("--tall") else [])
        return subprocess.Popen(cmd, stdout=open(os.path.join(frames, f"log{j}{n}.txt"), "w"), stderr=subprocess.STDOUT)
    procs = [part(j) for j in range(0 if flag("--join") else jobs)]     # several Blenders at once, each making its own run of frames
    bad = [p.wait() for p in procs]
    again = [j for j, code in enumerate(bad) if code]         # a Blender now and then dies as it starts beside five others
    for j, p in [(j, part(j, "_again")) for j in again]: bad[j] = p.wait()   # (exit -10, an empty log): its run is made once more
    if again: print(f"  made again after a crash: part(s) {again}")
    made = len(glob.glob(os.path.join(frames, "f_*.png")))
    assert not any(bad) and made == nf, f"render failed: {made} of {nf} frames, exit codes {bad}; see {frames}/log*.txt"
    out = os.path.join(ep, "build", f"{os.path.basename(ep)}_{shape()}_{scale}_silent.mp4")
    src = ["-framerate", str(tl["fps"]), "-start_number", "1", "-i", os.path.join(frames, "f_%04d.png")]
    enc = ["-c:v", "libx264", "-crf", "15", "-pix_fmt", "yuv420p", out]
    if short:                                               # the card: the last picture, dimmed and blurred, with the words on it
        words = json.load(open(os.path.join(ep, "script.json"), encoding="utf-8"))["short"]["card"]
        card = os.path.join(ep, "build", "short_card.png")
        page_to_png(f'<!doctype html><html lang="kn"><meta charset="utf-8"><body style="margin:0;width:720px;height:1280px;display:flex;'
                    f'flex-direction:column;align-items:center;justify-content:center;text-align:center;{LETTERS}">'
                    f'<div style="font-size:96px;line-height:1.25">{words[0]}</div>'
                    f'<div style="font-size:84px;line-height:1.25;color:#fff;margin-top:28px">{words[1]}</div>'
                    f'<div style="font-size:150px;margin-top:36px">&#9654;</div></body></html>', card, 720, 1280)
        secs = short["seconds"] - short["cut"]
        run([FF, "-loglevel", "error", "-y"] + src + ["-loop", "1", "-framerate", str(tl["fps"]), "-t", f"{secs:.3f}", "-i",
             os.path.join(frames, "f_%04d.png" % nf), "-loop", "1", "-framerate", str(tl["fps"]), "-t", f"{secs:.3f}", "-i", card, "-filter_complex",
             "[0:v]crop=trunc(iw/2)*2:trunc(ih/2)*2,setsar=1[a];[1:v]crop=trunc(iw/2)*2:trunc(ih/2)*2,boxblur=8,eq=brightness=-0.22,setsar=1[bg];"
             "[2:v][bg]scale2ref[txt][bg2];[bg2][txt]overlay[b];[a][b]concat=n=2:v=1[v]", "-map", "[v]"] + enc)
    else:                                                   # the whole film; captions on it when the series asks for them
        caps = captions(ep, tl, os.path.join(frames, "f_0001.png")) if settings_of(os.path.dirname(ep))["captions"] else []
        lay = "".join(f"[v{i}][{i + 1}:v]overlay=0:0:enable='between(t,{a:.3f},{b:.3f})'[v{i + 1}];" for i, (_, a, b) in enumerate(caps))
        run([FF, "-loglevel", "error", "-y"] + src + [x for c, _, _ in caps for x in ("-i", c)]
            + ["-filter_complex", f"[0:v]null[v0];{lay}[v{len(caps)}]crop=trunc(iw/2)*2:trunc(ih/2)*2[v]", "-map", "[v]"] + enc)
    print(f"picture: {out}  ({nf} frames in {time.time() - t0:.0f} s)")
elif step == "mix":
    ep = episode()
    run([PY, os.path.join(ROOT, "tools/mix_episode.py"), ep, shape()] + [a for a in args[2:] if a != "--tall"], cwd=ROOT)
elif step == "check":
    ep = episode(); ev = json.load(open(os.path.join(ep, "events.json"))); cuts, names = ev["cuts"], ev["shots"]
    tl0 = json.load(open(os.path.join(ep, "timeline.json"))); main = shape() == settings_of(os.path.dirname(ep))["shapes"][0]
    if shape() == "tall" and "short" in tl0:                # the Short has its own end: the shots up to its cut, then the card
        end = tl0["short"]["cut"]
        keep = [c for c in cuts if c < end - 0.05]; cuts, names = keep + [end], names[:len(keep) + 1] + ["card"]
    films = sorted(glob.glob(os.path.join(ep, "build", f"*_{shape()}_*_sound.mp4")) or glob.glob(os.path.join(ep, "build", f"*_{shape()}_*_sound*.mp4"))
                   or glob.glob(os.path.join(ep, "build", f"*_{shape()}_*_silent.mp4")), key=os.path.getmtime)
    out = os.path.join(ep, "assessment", shape())
    for old in glob.glob(os.path.join(out, "*.jpg")) + glob.glob(os.path.join(out, "report.txt")): os.remove(old)   # no stale strips
    run([PY, os.path.join(ROOT, "tools/assess_video.py"), films[-1], out, "--cuts", ",".join(f"{c:.3f}" for c in cuts),
         "--names", ",".join(names)], cwd=ROOT)
    print("checked:", films[-1], "->", out)
    if shape() == "tall":                                   # the whole Short on one page, two pictures a second
        n = int(tl0.get("short", tl0)["seconds"] * 2) + 1
        sheet = os.path.join(out, "sheet_2fps.jpg")
        run([FF, "-loglevel", "error", "-y", "-i", films[-1], "-vf", f"fps=2,scale=144:256,tile=14x{-(-n // 14)}:padding=2:color=white",
             "-frames:v", "1", sheet]); print("sheet:", sheet)
    shared = [os.path.join(ROOT, "tools/blender/check_scene.py")]                               # pass-through, touches, turns, heads, statues, cuts
    tall = (["--tall"] + (["--until", str(tl0["short"]["cut"])] if "short" in tl0 else [])) if shape() == "tall" else []
    for m in shared + (sorted(glob.glob(os.path.join(ep, "check_*.py"))) if main else []):   # measurements made inside the scene
        got = subprocess.run([BLENDER, "-b", "-P", m, "--", os.path.join(ep, "scene.py")] + (tall if m in shared else []), capture_output=True, text=True).stdout
        keep = [l for l in got.splitlines() if not re.match(r"\d\d:\d\d\.\d+ |Blender |Read |Fra:|$", l)]
        name = os.path.join(ep, "assessment", os.path.basename(m)[:-3] + ("_tall" if tall else "") + ".txt"); open(name, "w").write("\n".join(keep) + "\n")
        print("measured:", name); print("\n".join("  " + l for l in keep if "WORST" in l or "top speed" in l or l.startswith("ON SCREEN")))
    if main:                                                # arms are posed with the kit's named gestures, not by hand (FACTORY.md, "The framework")
        hand = [f"scene.py:{i}: {l.strip()[:110]}" for i, l in enumerate(open(os.path.join(ep, "scene.py"), encoding="utf-8"), 1)
                if re.search(r"\[(f?\"[^\"]*arm[^\"]*\"|arm)\]\.rotation_euler(\.[xyz])?\s*[-+*/]?=", l) and not l.lstrip().startswith("#")]
        print(f"  arms set by hand in scene.py: {len(hand)}" + "".join("\n    " + h for h in hand)
              + ("\n    a pose that is missing goes into GESTURES in tools/blender/minchu_kit.py; the scene uses K.arms" if hand else ""))
elif step == "thumb":
    ep = episode(); sc = json.load(open(os.path.join(ep, "script.json"), encoding="utf-8")); tl = json.load(open(os.path.join(ep, "timeline.json")))
    a, b = next((x["start"], x["end"]) for x in tl["beats"] if x["id"] == sc["thumb_beat"]); t = a + (b - a) * sc.get("thumb_part", 0.5)
    tdir = os.path.join(ep, "thumbnail"); os.makedirs(tdir, exist_ok=True)
    tall = flag("--tall") and settings_of(os.path.dirname(ep))["shapes"] == ["tall"]   # a Reel's cover is tall, 1080 by 1920
    run([BLENDER, "-b", "-P", os.path.join(ep, "scene.py"), "--", "--stills", tdir, "--scale", "150" if tall else "100", "--samples", "32", "--at", f"{t:.2f}"]
        + (["--tall"] if tall else []), stdout=subprocess.DEVNULL)
    os.replace(os.path.join(tdir, "t%06.2f.png" % t), os.path.join(tdir, "frame.png"))
    out = os.path.join(tdir, os.path.basename(ep) + "_thumbnail.png")
    if tall:                                                # the title and the badge inside the middle 3:4, which the profile grid shows
        page_to_png(f'<!doctype html><html lang="kn"><meta charset="utf-8"><body style="margin:0;width:1080px;height:1920px;overflow:hidden;'
                    f'background:url(frame.png) center/cover"><div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(10,10,40,.35),'
                    f'rgba(10,10,40,0) 30%,rgba(10,10,40,0) 65%,rgba(10,10,40,.45))"></div>'
                    f'<div style="position:absolute;left:60px;right:60px;top:290px;text-align:center;font-size:{sc.get("title_size", 96)}px;line-height:1.16;{LETTERS}">'
                    f'{sc["title_lines"][0]}<br><span style="color:#fff">{sc["title_lines"][1]}</span></div>'
                    f'<div style="position:absolute;left:0;right:0;bottom:330px;text-align:center"><span style="display:inline-block;font-family:{FONT};'
                    f'font-weight:900;font-size:72px;color:#fff;background:#5a1fb0;border:6px solid #ffd21f;border-radius:22px;padding:4px 34px 12px;'
                    f'transform:rotate(-3deg);box-shadow:0 8px 0 #1b0b3a">{sc["badge"]}</span></div></body></html>', out, 1080, 1920)
        print("cover:", out); sys.exit(0)
    page_to_png(f'<!doctype html><html lang="kn"><meta charset="utf-8"><body style="margin:0;width:1280px;height:720px;overflow:hidden;'
                f'background:url(frame.png) center/cover"><div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(10,10,40,.30),'
                f'rgba(10,10,40,0) 30%,rgba(10,10,40,0) 70%,rgba(10,10,40,.45))"></div>'
                f'<div style="position:absolute;left:40px;top:18px;font-size:{sc.get("title_size", 104)}px;line-height:1.16;{LETTERS}">{sc["title_lines"][0]}<br>'
                f'<span style="color:#fff">{sc["title_lines"][1]}</span></div>'
                f'<div style="position:absolute;left:40px;bottom:34px;font-family:{FONT};font-weight:900;font-size:58px;color:#fff;background:#5a1fb0;'
                f'border:6px solid #ffd21f;border-radius:22px;padding:4px 30px 10px;transform:rotate(-3deg);box-shadow:0 8px 0 #1b0b3a">{sc["badge"]}</div>'
                f'</body></html>', out, 1280, 720)
    print("thumbnail:", out)
elif step == "all":
    ep = episode(); me = [PY, os.path.abspath(__file__)]; size = [a for n in ("--scale", "--samples", "--jobs") if flag(n) for a in (n, opt(n, ""))]
    plans = sorted(os.path.basename(p) for p in glob.glob(os.path.join(ep, "sound_*.json"))) + ["sound.json"]
    if settings_of(os.path.dirname(ep))["shapes"] == ["tall"]:     # a series made only as tall Reels: one film, its whole length
        run(me + ["film", ep, "--tall"] + size)
        for plan in plans: run(me + ["mix", ep, "--tall", plan])
        run(me + ["check", ep, "--tall"]); run(me + ["thumb", ep, "--tall"])
        print("\nBuilt. Now: read build/*_report_*.txt and assessment/*.txt, look at every strip in assessment/, then `factory.py review`."); sys.exit(0)
    run(me + ["film", ep] + size)
    for plan in plans: run(me + ["mix", ep, plan])
    run(me + ["check", ep])
    if "short" in json.load(open(os.path.join(ep, "timeline.json"))):
        run(me + ["film", ep, "--tall"] + size); run(me + ["mix", ep, "--tall"]); run(me + ["check", ep, "--tall"])
    run(me + ["thumb", ep])
    print("\nBuilt. Now: read build/*_report_*.txt and assessment/*.txt, look at every strip in assessment/, then `factory.py review`.")
elif step == "cast":                                        # how the series' characters look, for the owner, before any scene
    import html as H
    target = os.path.abspath(args[1]); script = os.path.join(target, "script.json")
    dress = json.load(open(script, encoding="utf-8")).get("dress", {}) if os.path.exists(script) else {}   # an episode: as it dresses them
    series = os.path.dirname(target) if os.path.exists(script) else target
    assert os.path.exists(os.path.join(series, "cast.json")), f"no cast.json in {series}"
    n = len(glob.glob(os.path.join(target, "look", "cast_v*"))) + 1; out = os.path.join(target, "look", f"cast_v{n}")
    cmd = [BLENDER, "-b", "--python-exit-code", "1", "-P", os.path.join(ROOT, "tools/blender/cast_sheet.py"), "--", series, out,
           "--scale", opt("--scale", "50"), "--samples", opt("--samples", "16"), "--dress", json.dumps(dress)]
    print("  $", " ".join(os.path.relpath(c, ROOT) if c.startswith(ROOT) else c for c in cmd), flush=True)
    got = subprocess.run(cmd, capture_output=True, text=True, cwd=ROOT)
    cast = [json.loads(l[5:]) for l in got.stdout.splitlines() if l.startswith("CAST ")]
    if got.returncode or not cast: sys.exit("cast sheet failed:\n" + (got.stdout + got.stderr)[-3000:])
    cells = "".join(f'<div class="c"><img src="{c["name"]}_body.png"><img src="{c["name"]}_face.png"><b>{c["name"].title()}</b>'
                    f'<span>{H.escape(c["who"])}' + (f'<br><i>Here: {H.escape(dress[c["name"]]["_why"])}</i>' if dress.get(c["name"], {}).get("_why") else "")
                    + '</span></div>' for c in cast)
    page_to_png('<!doctype html><meta charset="utf-8"><style>body{margin:0;background:#fff;font:16px/1.3 -apple-system,Helvetica,sans-serif;'
                'color:#222}.g{display:flex;gap:12px;padding:12px}.c{width:360px;display:flex;flex-direction:column;gap:6px}'
                'img{width:360px;height:640px;display:block}b{font-size:24px}</style><div class="g">' + cells + '</div>',
                os.path.join(out, "sheet.png"), 12 + len(cast) * 372, 1450)
    print("cast sheet:", os.path.join(out, "sheet.png"))
elif step == "kit":                                         # the framework's own test (tools/blender/test_kit.py); about five seconds
    got = subprocess.run([BLENDER, "-b", "--python-exit-code", "1", "-P", os.path.join(ROOT, "tools/blender/test_kit.py")], capture_output=True, text=True, cwd=ROOT)
    out = got.stdout + got.stderr; start = out.find("\nkit test:")
    print("\n".join(l for l in (out[start + 1:] if start >= 0 else out[-3000:]).splitlines() if l and not l.startswith("Blender ")))
    sys.exit(got.returncode)
elif step == "doctor":
    need = [("Blender, draws the picture", BLENDER, "install Blender from blender.org into /Applications"),
            ("ffmpeg, joins frames and sound", FF, "brew install ffmpeg"),
            ("Chrome, draws the Kannada lettering", CHROME, "install Google Chrome"),
            ("the tools' Python", PY, "FACTORY.md, 'Setting up a Mac', step 2 (tools/requirements/tools.txt)"),
            ("the IndicF5 voice Python (narrator, Chukki)", PY_VOICE, "FACTORY.md, 'Setting up a Mac', step 3; the owner logs in to Hugging Face in their own Terminal"),
            ("uvx, runs edge-tts (Minchu, Kitti, driver)", shutil.which("uvx") or "uvx", "brew install uv"),
            ("the music model ACE-Step 1.5", os.path.join(ROOT, "tools/ext/ACE-Step-1.5/checkpoints"), "FACTORY.md, 'Setting up a Mac', step 4 (about 10 GB; ask the owner first)"),
            ("the kit of parts", os.path.join(ROOT, "tools/blender/minchu_kit.py"), "it is part of this project; restore it from a backup"),
            ("the corrections list", os.path.join(ROOT, "series/CORRECTIONS.md"), "it is part of this project; restore it from a backup")]
    for cast in glob.glob(os.path.join(ROOT, "series", "*", "cast.json")):           # every voice sample a cast points to
        specs = [x for v in json.load(open(cast, encoding="utf-8")).values() for x in (v if isinstance(v, list) else [v]) if isinstance(x, dict)]
        need += [("voice sample " + p, os.path.join(ROOT, p), "assets/voices/SOURCES.md says where it came from")
                 for p in sorted({x[k] for x in specs for k in ("ref", "ref_text") if k in x})]
    for plan in glob.glob(os.path.join(ROOT, "series", "*", "e[0-9]*", "sound*.json")):   # every sound and music file a sound plan points to
        d = json.load(open(plan, encoding="utf-8")); files = {x["file"] for x in d.get("music", []) + d.get("hits", []) + ([d["bus"]] if d.get("bus") else [])}
        need += [("sound " + f + " for " + os.path.relpath(plan, ROOT), p if os.path.exists(p) else os.path.join(ROOT, f),
                  "Mixkit sounds: download them again from assets/sounds/mixkit/SOURCES.md (ask the owner first); music: tools/make_music.py")
                 for f in sorted(files) for p in [os.path.join(os.path.dirname(plan), f)]]
    missing = 0
    for what, path, fix in need:
        ok = os.path.exists(path); missing += not ok
        print(("  ok       " if ok else "  MISSING  ") + what + ("" if ok else f"\n           {path}\n           fix: {fix}"))
    print("everything is in place" if not missing else f"{missing} thing(s) missing")
    sys.exit(1 if missing else 0)
elif step == "new":
    series, name = os.path.abspath(args[1]), args[2]
    assert os.path.exists(os.path.join(series, "cast.json")), f"{series} is not a series folder (no cast.json)"
    assert re.fullmatch(r"e\d\d_[a-z0-9_]+", name), "name it like e02_ball_on_road"
    ep = os.path.join(series, name); assert not os.path.exists(ep), f"{ep} already exists"
    before = sorted(glob.glob(os.path.join(series, "e[0-9]*", "")))
    os.makedirs(ep); shutil.copy(os.path.join(ROOT, settings_of(series)["template"]), os.path.join(ep, "script.json"))
    shutil.copy(os.path.join(ROOT, "templates", "staged_scene.py"), os.path.join(ep, "scene.py"))   # the kit stages it from the script
    if before and os.path.exists(os.path.join(before[-1], "sound.json")):   # the sound choices the owner approved carry over
        shutil.copy(os.path.join(before[-1], "sound.json"), ep)
    rel = lambda p: os.path.relpath(p, ROOT) if p.startswith(ROOT + os.sep) else p
    print(f"made {rel(ep)} with a starter script.json" + (" and the last episode's sound.json" if before else ""))
    print("next: read series/CORRECTIONS.md, the series' WORLD.md, EPISODES.md and BACKLOG.md; write script.json; then\n"
          f"  factory.py review {rel(ep)} --script   (cold script read, before any voice is recorded)\n"
          "scene.py is the kit's own staging (tools/blender/auto_stage.py): give script.json a \"stage\" and its lines a \"do\"")
elif step == "review":
    ep = episode(); sc = json.load(open(os.path.join(ep, "script.json"), encoding="utf-8")); cfg = settings_of(os.path.dirname(ep))
    notes = open(os.path.join(ROOT, "series", "CORRECTIONS.md"), encoding="utf-8").read()
    def checklist(title):                                   # the bullets under one heading of CORRECTIONS.md
        body = notes.split("## " + title, 1)[1].split("\n## ", 1)[0]
        return "\n".join("   " + l for l in body.splitlines() if l.startswith("- ") or l.startswith("  "))
    if flag("--script"):                                    # before any voice exists: the lines alone
        brief = open(os.path.join(ROOT, "templates", "script_review_brief.md"), encoding="utf-8").read().split("\n---\n", 1)[1]
        cast = json.load(open(os.path.join(os.path.dirname(ep), "cast.json"), encoding="utf-8")).get("_about", {})
        ear = cfg.get("read_by_ear")                         # the words alone: the owner first hears the voices with no picture
        lines = [f"{n}. [{b['id']}{': ' + b['shows'] if b.get('shows') and not ear else ''}] {l['who']}: {l['text']} ({l['meaning']})"
                 for n, (b, l) in enumerate(((b, l) for b in sc["beats"] for l in b["lines"]), 1)]
        heading = ("(the moment, the speaker, the Kannada, the English meaning). You are not told what the picture shows: the owner "
                   "first hears these lines as voices alone, so the words must tell the whole story" if ear else
                   "(the moment and what the picture shows, the speaker, the Kannada, the English meaning)")
        brief = (brief.replace("AUDIENCE", cfg["audience"]).replace("LINES HEADING", heading).replace("CAST IN ONE LINE EACH.", "\n" + "\n".join(f"- {k}: {v}" for k, v in cast.items()))
                 .replace("LINES\n", "\n".join(lines) + "\n").replace("   PASTE THE SCRIPT CHECKLIST FROM series/CORRECTIONS.md", checklist("The checklist for every script") + "\n" + checklist(cfg["script_checklist"])))
    else:
        tl = json.load(open(os.path.join(ep, "timeline.json"), encoding="utf-8")); ev = json.load(open(os.path.join(ep, "events.json")))
        mean = {l["id"]: l["meaning"] for b in sc["beats"] for l in b["lines"]}
        lines = [f"- {v['start']:.1f} to {v['end']:.1f} s, {v['who']}: \"{mean[k]}\"" for k, v in sorted(tl["lines"].items(), key=lambda kv: kv[1]["start"])]
        brief = open(os.path.join(ROOT, "templates", "review_brief.md"), encoding="utf-8").read().split("\n---\n", 1)[1]
        two = len(cfg["shapes"]) > 1                         # a wide film and its tall Short, or a Reel made only tall
        shape_q = ("The tall version: anything cropped badly, unreadable or inconsistent." if two else
                   "The tall frame as a phone shows it: is any face, the phone, or anything else the joke needs hidden behind the "
                   "captions, under Instagram's top bar (the top 14%) or its bottom bar and buttons (the bottom 35%, and a column "
                   "on the right)? Can every caption be read, and is it on screen while its line is said?")
        brief = (brief.replace("SECONDS-second", f"{tl['seconds']:.0f}-second").replace("EPISODE FOLDER", ep)
                 .replace("AUDIENCE", cfg["audience"]).replace("WHO_WATCHES", cfg["viewer"]).replace("assessment/MAIN/", f"assessment/{cfg['shapes'][0]}/")
                 .replace("TALL SHEET", "the tall phone version (a shorter cut that ends on a card)" if two else "the whole film on one page")
                 .replace("SHAPE QUESTION", shape_q)
                 .replace("SCRATCH FOLDER", opt("--scratch", "a new empty folder of your own under /tmp"))
                 .replace("SHOT NAMES IN ORDER", ", ".join(ev["shots"]))
                 .replace("LINES WITH TIMES.", "\n" + "\n".join(lines))
                 .replace("   PASTE THE REVIEWER'S CHECKLIST FROM series/CORRECTIONS.md", checklist("The reviewer's checklist")))
    print(brief)
    if flag("--script") and sc.get("catch"):              # for the writer, not the reader: the reader must find the joke alone
        print("\n(not for the reader) Compare the reader's one sentence with the script's catch:\n  " + sc["catch"], file=sys.stderr)
else:
    sys.exit(__doc__)
