"""Put the sound on an episode: character voices, real recorded sounds, the bus engine and the music.

  tools/.venv/bin/python tools/mix_episode.py EPISODE_DIR wide|tall [sound_b.json]

A second sound plan (for example other music takes) writes a film ending _sound_b.mp4, so the owner can compare by ear.

Reads timeline.json (when each line is spoken), events.json (when each sound happens, written by scene.py),
sound.json (which file plays for which moment) and voice/*.wav. Takes the newest silent picture of that shape in
build/ and writes the same name ending _sound.mp4, plus build/sound_report.txt with measured levels.

The bus engine gets quieter the farther the bus is from the camera, and stops after the bus stops.
Music and sounds dip while somebody speaks. Nobody here can hear the result: the report only measures it.
"""
import glob, json, os, re, subprocess, sys
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FF, SR = "/opt/homebrew/bin/ffmpeg", 48000
ep, shape = os.path.abspath(sys.argv[1]), (sys.argv[2] if len(sys.argv) > 2 else "wide")
TL = json.load(open(os.path.join(ep, "timeline.json"), encoding="utf-8")); EV = json.load(open(os.path.join(ep, "events.json")))
PLAN_FILE = sys.argv[3] if len(sys.argv) > 3 else "sound.json"; TAG = os.path.splitext(PLAN_FILE)[0]
PLAN = json.load(open(os.path.join(ep, PLAN_FILE), encoding="utf-8")) if os.path.exists(os.path.join(ep, PLAN_FILE)) else {}
SERIES_DIR = os.path.dirname(ep); SERIES = os.path.join(SERIES_DIR, "series.json")
SERIES = json.load(open(SERIES, encoding="utf-8")) if os.path.exists(SERIES) else {}
if "music" not in PLAN: PLAN["music"] = SERIES.get("music", [])   # a series' music is made once (series.json "music", files in
                                                            # series/<name>/music/); an episode names music only to differ
SHORT = TL.get("short") if shape == "tall" else None        # the tall Short stops at a cliffhanger, then a card with one line
END = SHORT["seconds"] if SHORT else TL["seconds"]; CUT = SHORT["cut"] if SHORT else END; N = int(END * SR)
beat_start = {b["id"]: b["start"] for b in TL["beats"]}

def load(path, skip=0.0, length=None):
    p = path if os.path.isabs(path) else next((q for q in (os.path.join(ep, path), os.path.join(SERIES_DIR, path)) if os.path.exists(q)), os.path.join(ROOT, path))
    assert os.path.exists(p), f"missing sound file: {path}"
    cmd = [FF, "-loglevel", "error", "-ss", str(skip)] + (["-t", str(length)] if length else []) + ["-i", p, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()

def when(x):
    """A number, 'end', 'cut:beat', an events.json name, 'name[i]', each with an optional +offset. A list name gives a list."""
    if isinstance(x, (int, float)): return float(x)
    m = re.fullmatch(r"([a-z_:0-9]+?)(\[(\d+)\])?([+-][0-9.]+)?", x); assert m, f"cannot read time {x!r}"
    name, idx, off = m.group(1), m.group(3), float(m.group(4) or 0)
    v = END if name == "end" else min(beat_start[name[4:]], CUT) if name.startswith("cut:") and SHORT else beat_start[name[4:]] if name.startswith("cut:") else EV[name]
    if idx is not None: v = v[int(idx)]
    return [u + off for u in v] if isinstance(v, list) else v + off

def fade(a, fin=0.0, fout=0.0):
    n = len(a)
    if fin: k = min(int(fin * SR), n); a[:k] *= np.linspace(0, 1, k)[:, None]
    if fout: k = min(int(fout * SR), n); a[n - k:] *= np.linspace(1, 0, k)[:, None]
    return a

def put(track, a, t):
    i = int(round(t * SR))
    if i < 0: a, i = a[-i:], 0
    a = a[:max(N - i, 0)]; track[i:i + len(a)] += a

def level(a):
    return 20 * np.log10(np.sqrt((a ** 2).mean()) + 1e-9)

def speech_level(a):
    """A spoken line's loudness where the voice speaks (20 ms at a time, within 35 dB of its loudest), so that a pause
    inside the line never makes it louder than the others (row 93)."""
    n = SR // 50; p = (a[:len(a) // n * n].reshape(-1, n, *a.shape[1:]) ** 2).mean(axis=tuple(range(1, a.ndim + 1)))
    talk = p[p > p.max() * 10 ** -3.5] if len(p) else np.ones(1)
    return 10 * np.log10(talk.mean() + 1e-12)

voice, music, bus, hits = (np.zeros((N, 2), np.float32) for _ in range(4))
report = []
# voices: narrator in the middle, characters a little to the side they stand on
LINES = {k: v for k, v in TL["lines"].items() if v["end"] <= CUT}       # a line the Short would cut in half is left out
if SHORT: LINES["SHORT"] = {"who": "narrator", "start": SHORT["outro_start"], "end": SHORT["outro_end"]}
for lid, ln in LINES.items():
    a = load(os.path.join("voice", lid + ".wav")); a *= 10 ** ((-20.0 - speech_level(a)) / 20)      # every line at the same loudness
    n_in, n_out = min(len(a), SR // 100), min(len(a), SR // 20); a[:n_in] *= np.linspace(0, 1, n_in)[:, None]; a[len(a) - n_out:] *= np.linspace(1, 0, n_out)[:, None]   # no dead stops (row 94)
    put(voice, fade(a, 0.005, 0.02), ln["start"])
# music
tracks = [m for m in PLAN.get("music", []) if when(m["at"]) < CUT]
if SHORT: tracks.append({**PLAN["music"][-1], "at": CUT, "until": END, "fade_in": 0.1, "fade_out": 0.9})
for m in tracks:
    t0, t1 = when(m["at"]), min(when(m.get("until", "end")), END if m["at"] == CUT else CUT)
    a = load(m["file"], 0.0, t1 - t0); want, x = int((t1 - t0) * SR), SR // 20
    while x < len(a) < want:                                 # a piece shorter than its stretch plays round again, the join
        b = a[:want - len(a) + x].copy(); k = np.linspace(0, 1, x)[:, None]   # cross-faded over 50 ms
        a = np.concatenate([a[:-x], a[-x:] * (1 - k) + b[:x] * k, b[x:]])
    a *= 10 ** ((-20.0 - level(a)) / 20) * m.get("gain", 0.5)
    put(music, fade(a, m.get("fade_in", 0.02), m.get("fade_out", 0.3)), t0)
    report.append(f"music  {t0:6.2f} to {t1:6.2f}  {m['file']}")
# the bus engine: a steady stretch of the recording, looped, as loud as the bus is near and fast
b = PLAN.get("bus")
if b:
    piece = load(b["file"], b["from"], b["to"] - b["from"]); x = int(0.5 * SR)
    body = piece[x:].copy(); body[-x:] = body[-x:] * np.linspace(1, 0, x)[:, None] + piece[:x] * np.linspace(0, 1, x)[:, None]   # seamless loop
    loop = np.tile(body, (N // len(body) + 2, 1))[:N]; loop *= 10 ** ((-20.0 - level(loop)) / 20)
    fps = TL["fps"]; d = np.array(EV["bus_distance"]); v = np.array(EV["bus_speed"]); tf = np.arange(len(d)) / fps
    g = np.minimum((b["near"] / np.maximum(d, 1.0)) ** b["falloff"], 1.0) * (0.45 + 0.55 * np.minimum(v / 8.0, 1.0))
    g *= np.clip(1 - (tf - EV["stop"]) / b.get("engine_off", 2.5), 0, 1) * (tf < CUT - 0.1)
    gs = np.interp(np.arange(N) / SR, tf, g); k = int(0.12 * SR); gs = np.convolve(gs, np.ones(k) / k, mode="same")   # no click at a cut
    bus += loop * (gs * b.get("gain", 0.5))[:, None]
    report.append("bus engine by shot: " + ", ".join(f"{name} {20 * np.log10(max(np.interp(t0 + 0.5, tf, g), 1e-4)):.0f} dB" for name, t0 in zip(EV["shots"], [0.0] + EV["cuts"])))
# one-off sounds
for h in PLAN.get("hits", []):
    ts = when(h["at"]); ts = ts if isinstance(ts, list) else [ts]
    pieces = h.get("pieces") or [[h.get("skip", 0.0), h.get("skip", 0.0) + h["length"]] if "length" in h else [0.0, None]]
    for i, t in enumerate(ts):
        if t >= CUT - 0.05: continue
        s0, s1 = pieces[i % len(pieces)]
        a = load(h["file"], s0, (s1 - s0) if s1 else None)
        a *= min(10 ** ((-18.0 - level(a)) / 20), 0.9 / (np.abs(a).max() + 1e-9)) * h.get("gain", 0.6)
        put(hits, fade(a, 0.004, h.get("fade_out", 0.05)), t - h.get("lead", 0.0))
        report.append(f"sound  {t:6.2f}  {os.path.basename(h['file'])}")
# music, engine and sounds dip while somebody speaks
k = int(0.05 * SR); env = np.sqrt(np.convolve((voice ** 2).mean(1), np.ones(k) / k, mode="same"))
speaking = (env > 0.01).astype(np.float32); k2 = int(0.25 * SR); speaking = np.convolve(speaking, np.ones(k2) / k2, mode="same")
dip = lambda depth: (1 - depth * np.clip(speaking * 1.6, 0, 1))[:, None]
back = music * dip(0.62) + bus * dip(0.55) + hits * dip(0.55)
mix = voice * 1.35 + back
mix = np.tanh(mix * 1.1) / 1.1                                 # soft ceiling
tmp = os.path.join(ep, "build", "_mix.wav"); os.makedirs(os.path.dirname(tmp), exist_ok=True)
subprocess.run([FF, "-loglevel", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", tmp], input=mix.astype(np.float32).tobytes(), check=True)
films = sorted(glob.glob(os.path.join(ep, "build", f"*_{shape}_*_silent.mp4")), key=os.path.getmtime); assert films, "no silent picture in build/"
out = films[-1].replace("_silent.mp4", f"_{TAG}.mp4")
subprocess.run([FF, "-loglevel", "error", "-y", "-i", films[-1], "-i", tmp, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                "-af", "loudnorm=I=-15:TP=-1.5:LRA=9", "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-shortest", out], check=True)
os.remove(tmp)
# measured, not heard
report.append("")
report.append("voice against everything else, line by line (above about 8 dB the words should be clear):")
worst = 99.0
for lid, ln in LINES.items():
    i0, i1 = int(ln["start"] * SR), int(ln["end"] * SR); gap = level(voice[i0:i1] * 1.35) - level(back[i0:i1]); worst = min(worst, gap)
    report.append(f"  {lid:4s} {ln['who']:9s} {ln['start']:6.2f}-{ln['end']:6.2f}  voice is {gap:5.1f} dB above the rest" + ("   <-- LOW" if gap < 8 else ""))
quiet = [(t, level(mix[int(t * SR):int((t + 1) * SR)])) for t in range(int(END))]
report.append("loudness second by second (dB): " + " ".join(f"{q:.0f}" for _, q in quiet))
silent = [t for t, q in quiet if q < -45]
report.append(f"silent seconds: {silent if silent else 'none'}")
report.append(f"layers overall: voice {level(voice):.1f} dB, music {level(music):.1f} dB, bus {level(bus):.1f} dB, sounds {level(hits):.1f} dB")
open(os.path.join(ep, "build", f"{TAG}_report_{shape}.txt"), "w").write("\n".join(report) + "\n")
print("\n".join(report)); print("film with sound:", out)
