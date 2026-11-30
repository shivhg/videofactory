"""The video factory: one command per step of making an episode. See FACTORY.md for the whole line.

  tools/.venv/bin/python tools/factory.py status                                        how far every episode has got, and the open corrections
  tools/.venv/bin/python tools/factory.py doctor                                        is everything the factory needs installed and in place?
  tools/.venv/bin/python tools/factory.py new    series/minchu e02_ball_on_road         start an episode folder from the templates
  tools/.venv/bin/python tools/factory.py review series/minchu/e01_bus_and_bridge --script     print the brief for the cold script read
  tools/.venv/bin/python tools/factory.py voices series/minchu/e01_bus_and_bridge      speak the lines, set the timeline
  tools/.venv/bin/python tools/factory.py look   series/minchu/e01_bus_and_bridge      one picture per shot, as a sheet
  tools/.venv/bin/python tools/factory.py film   series/minchu/e01_bus_and_bridge      the silent picture   [--tall] [--scale 67] [--samples 16] [--jobs 3] [--join]
  tools/.venv/bin/python tools/factory.py mix    series/minchu/e01_bus_and_bridge      voices + real sounds + music onto the picture  [--tall] [sound_b.json]
  tools/.venv/bin/python tools/factory.py check  series/minchu/e01_bus_and_bridge      motion report, shot strips, cut strips, the episode's measurements  [--tall]
  tools/.venv/bin/python tools/factory.py thumb  series/minchu/e01_bus_and_bridge      the thumbnail: a sharp frame with the Kannada title
  tools/.venv/bin/python tools/factory.py all    series/minchu/e01_bus_and_bridge      film, mix, check, the tall Short and the thumbnail in one go  [--scale 67] [--samples 16]
  tools/.venv/bin/python tools/factory.py review series/minchu/e01_bus_and_bridge      print the brief for the cold picture review  [--scratch DIR]

An episode folder holds: script.json (the lines), scene.py (the picture), sound.json (which music and sounds),
and what the steps make: voice/, timeline.json, events.json, look/, build/ (films), assessment/.
"""
import glob, json, os, re, shutil, subprocess, sys, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BLENDER, FF = "/Applications/Blender.app/Contents/MacOS/Blender", "/opt/homebrew/bin/ffmpeg"
PY, PY_VOICE = os.path.join(ROOT, "tools/.venv/bin/python"), os.path.join(ROOT, "tools/.venv-indicf5/bin/python")
args = sys.argv[1:]
step = args[0] if args else "status"
flag = lambda name: name in args
opt = lambda name, default: args[args.index(name) + 1] if name in args else default

def episode():
    ep = os.path.abspath(args[1]); assert os.path.exists(os.path.join(ep, "script.json")), f"no script.json in {ep}"
    return ep

def run(cmd, **kw):
    print("  $", " ".join(os.path.relpath(c, ROOT) if isinstance(c, str) and c.startswith(ROOT) else str(c) for c in cmd)[:230], flush=True)
    return subprocess.run(cmd, check=True, **kw)

def shape():
    return "tall" if flag("--tall") else "wide"

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
FONT = "'Noto Sans Kannada','Kannada Sangam MN','Kannada MN',sans-serif"   # single quotes: it sits inside style="..."
LETTERS = ("font-family:%s;font-weight:900;color:#ffd21f;-webkit-text-stroke:7px #1b0b3a;paint-order:stroke fill;"
           "text-shadow:0 8px 0 #1b0b3a,0 14px 24px rgba(0,0,0,.5)" % FONT)

def page_to_png(html, out, w, h):
    """Kannada lettering is drawn by Chrome (ffmpeg here cannot draw text). The page background stays see-through."""
    page = out[:-4] + ".html"; open(page, "w", encoding="utf-8").write(html)
    run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--default-background-color=00000000",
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
    run([PY_VOICE, os.path.join(ROOT, "tools/voices.py"), os.path.join(os.path.dirname(ep), "cast.json"), os.path.join(ep, "script.json")] + args[2:], cwd=ROOT)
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
    jobs, scale, samples = int(opt("--jobs", "3")), opt("--scale", "67"), opt("--samples", "16")
    frames = os.path.join(ep, "build", f"frames_{shape()}_{scale}"); os.makedirs(frames, exist_ok=True)
    t0 = time.time(); procs = []
    if not flag("--join"):                                  # --join: the frames are already there, only make the film
        for old in glob.glob(os.path.join(frames, "*.png")): os.remove(old)
    for j in range(0 if flag("--join") else jobs):                                   # several Blenders at once, each making its own run of frames
        a, b = 1 + j * nf // jobs, (j + 1) * nf // jobs
        cmd = [BLENDER, "-b", "-P", os.path.join(ep, "scene.py"), "--", "--frames", frames, "--from", str(a), "--to", str(b),
               "--scale", scale, "--samples", samples] + (["--tall"] if flag("--tall") else [])
        procs.append(subprocess.Popen(cmd, stdout=open(os.path.join(frames, f"log{j}.txt"), "w"), stderr=subprocess.STDOUT))
    bad = [p.wait() for p in procs]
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
    else:
        run([FF, "-loglevel", "error", "-y"] + src + ["-vf", "crop=trunc(iw/2)*2:trunc(ih/2)*2"] + enc)
    print(f"picture: {out}  ({nf} frames in {time.time() - t0:.0f} s)")
elif step == "mix":
    ep = episode()
    run([PY, os.path.join(ROOT, "tools/mix_episode.py"), ep, shape()] + [a for a in args[2:] if a != "--tall"], cwd=ROOT)
elif step == "check":
    ep = episode(); ev = json.load(open(os.path.join(ep, "events.json"))); cuts, names = ev["cuts"], ev["shots"]
    if shape() == "tall":                                   # the Short has its own end: the shots up to its cut, then the card
        end = json.load(open(os.path.join(ep, "timeline.json")))["short"]["cut"]
        keep = [c for c in cuts if c < end - 0.05]; cuts, names = keep + [end], names[:len(keep) + 1] + ["card"]
    films = sorted(glob.glob(os.path.join(ep, "build", f"*_{shape()}_*_sound.mp4")) or glob.glob(os.path.join(ep, "build", f"*_{shape()}_*_sound*.mp4"))
                   or glob.glob(os.path.join(ep, "build", f"*_{shape()}_*_silent.mp4")), key=os.path.getmtime)
    out = os.path.join(ep, "assessment", shape())
    for old in glob.glob(os.path.join(out, "*.jpg")) + glob.glob(os.path.join(out, "report.txt")): os.remove(old)   # no stale strips
    run([PY, os.path.join(ROOT, "tools/assess_video.py"), films[-1], out, "--cuts", ",".join(f"{c:.3f}" for c in cuts),
         "--names", ",".join(names)], cwd=ROOT)
    print("checked:", films[-1], "->", out)
    if shape() == "tall":                                   # the whole Short on one page, two pictures a second
        n = int(json.load(open(os.path.join(ep, "timeline.json")))["short"]["seconds"] * 2) + 1
        sheet = os.path.join(out, "sheet_2fps.jpg")
        run([FF, "-loglevel", "error", "-y", "-i", films[-1], "-vf", f"fps=2,scale=144:256,tile=14x{-(-n // 14)}:padding=2:color=white",
             "-frames:v", "1", sheet]); print("sheet:", sheet)
    shared = [os.path.join(ROOT, "tools/blender/check_scene.py")]                               # pass-through, touches, turns, heads, statues, cuts
    for m in shared + sorted(glob.glob(os.path.join(ep, "check_*.py"))) if shape() == "wide" else []:   # measurements made inside the scene
        got = subprocess.run([BLENDER, "-b", "-P", m, "--", os.path.join(ep, "scene.py")], capture_output=True, text=True).stdout
        keep = [l for l in got.splitlines() if not re.match(r"\d\d:\d\d\.\d+ |Blender |Read |Fra:|$", l)]
        name = os.path.join(ep, "assessment", os.path.basename(m)[:-3] + ".txt"); open(name, "w").write("\n".join(keep) + "\n")
        print("measured:", name); print("\n".join("  " + l for l in keep if "WORST" in l or "top speed" in l or l.startswith("ON SCREEN")))
elif step == "thumb":
    ep = episode(); sc = json.load(open(os.path.join(ep, "script.json"), encoding="utf-8")); tl = json.load(open(os.path.join(ep, "timeline.json")))
    a, b = next((x["start"], x["end"]) for x in tl["beats"] if x["id"] == sc["thumb_beat"]); t = a + (b - a) * sc.get("thumb_part", 0.5)
    tdir = os.path.join(ep, "thumbnail"); os.makedirs(tdir, exist_ok=True)
    run([BLENDER, "-b", "-P", os.path.join(ep, "scene.py"), "--", "--stills", tdir, "--scale", "100", "--samples", "32", "--at", f"{t:.2f}"], stdout=subprocess.DEVNULL)
    os.replace(os.path.join(tdir, "t%06.2f.png" % t), os.path.join(tdir, "frame.png"))
    out = os.path.join(tdir, os.path.basename(ep) + "_thumbnail.png")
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
    run(me + ["film", ep] + size)
    for plan in plans: run(me + ["mix", ep, plan])
    run(me + ["check", ep])
    if "short" in json.load(open(os.path.join(ep, "timeline.json"))):
        run(me + ["film", ep, "--tall"] + size); run(me + ["mix", ep, "--tall"]); run(me + ["check", ep, "--tall"])
    run(me + ["thumb", ep])
    print("\nBuilt. Now: read build/*_report_*.txt and assessment/*.txt, look at every strip in assessment/, then `factory.py review`.")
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
    os.makedirs(ep); shutil.copy(os.path.join(ROOT, "templates", "code_episode", "script.json"), ep)
    if before:                                              # the sound choices the owner approved carry over; the music is made anew
        shutil.copy(os.path.join(before[-1], "sound.json"), ep)
    rel = lambda p: os.path.relpath(p, ROOT) if p.startswith(ROOT + os.sep) else p
    print(f"made {rel(ep)} with a starter script.json" + (" and the last episode's sound.json" if before else ""))
    print("next: read series/CORRECTIONS.md, the series' WORLD.md, EPISODES.md and BACKLOG.md; write script.json; then\n"
          f"  factory.py review {rel(ep)} --script   (cold script read, before any voice is recorded)\n"
          + (f"start scene.py and check_feet.py from the ones in {rel(before[-1].rstrip(os.sep))}" if before else ""))
elif step == "review":
    ep = episode(); sc = json.load(open(os.path.join(ep, "script.json"), encoding="utf-8"))
    notes = open(os.path.join(ROOT, "series", "CORRECTIONS.md"), encoding="utf-8").read()
    def checklist(title):                                   # the bullets under one heading of CORRECTIONS.md
        body = notes.split("## " + title, 1)[1].split("\n## ", 1)[0]
        return "\n".join("   " + l for l in body.splitlines() if l.startswith("- ") or l.startswith("  "))
    if flag("--script"):                                    # before any voice exists: the lines alone
        brief = open(os.path.join(ROOT, "templates", "script_review_brief.md"), encoding="utf-8").read().split("\n---\n", 1)[1]
        cast = json.load(open(os.path.join(os.path.dirname(ep), "cast.json"), encoding="utf-8")).get("_about", {})
        lines = [f"{n}. [{b['id']}{': ' + b['shows'] if b.get('shows') else ''}] {l['who']}: {l['text']} ({l['meaning']})"
                 for n, (b, l) in enumerate(((b, l) for b in sc["beats"] for l in b["lines"]), 1)]
        brief = (brief.replace("CAST IN ONE LINE EACH.", "\n" + "\n".join(f"- {k}: {v}" for k, v in cast.items()))
                 .replace("LINES\n", "\n".join(lines) + "\n").replace("   PASTE THE SCRIPT CHECKLIST FROM series/CORRECTIONS.md", checklist("The script checklist")))
    else:
        tl = json.load(open(os.path.join(ep, "timeline.json"), encoding="utf-8")); ev = json.load(open(os.path.join(ep, "events.json")))
        mean = {l["id"]: l["meaning"] for b in sc["beats"] for l in b["lines"]}
        lines = [f"- {v['start']:.1f} to {v['end']:.1f} s, {v['who']}: \"{mean[k]}\"" for k, v in sorted(tl["lines"].items(), key=lambda kv: kv[1]["start"])]
        brief = open(os.path.join(ROOT, "templates", "review_brief.md"), encoding="utf-8").read().split("\n---\n", 1)[1]
        brief = (brief.replace("SECONDS-second", f"{tl['seconds']:.0f}-second").replace("EPISODE FOLDER", ep)
                 .replace("SCRATCH FOLDER", opt("--scratch", "a new empty folder of your own under /tmp"))
                 .replace("SHOT NAMES IN ORDER", ", ".join(ev["shots"]))
                 .replace("LINES WITH TIMES.", "\n" + "\n".join(lines))
                 .replace("   PASTE THE REVIEWER'S CHECKLIST FROM series/CORRECTIONS.md", checklist("The reviewer's checklist")))
    print(brief)
else:
    sys.exit(__doc__)
