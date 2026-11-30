"""Speak every line of an episode with the right character voice, then work out the episode's timeline.

  tools/.venv-indicf5/bin/python tools/voices.py series/minchu/cast.json series/minchu/eNN_name/script.json [--only L3,L7]

Reads:  cast.json (who speaks with which voice) and script.json (beats, each with its lines).
Writes: eNN_name/voice/<line id>.wav (48 kHz mono, silence trimmed), and eNN_name/timeline.json with the start
        and end of every beat and line. The film is built to that timeline, so the voice sets the pace.

A beat lasts as long as its lines need (plus "pad" after and "lead" before), but never less than "min".
A line with "with": "L5a" starts together with that line (plus "offset" seconds) for people speaking at once.
A line with "gap": 0.5 waits that much longer after the line before it.
Lines whose wav already exists are kept; delete a wav or use --only to make it again.
If script.json has a "short" part, its closing line is spoken to voice/SHORT.wav and the Short's length is added.
"""
import json, os, subprocess, sys, tempfile, wave

cast_path, script_path = sys.argv[1:3]
only = set(sys.argv[sys.argv.index("--only") + 1].split(",")) if "--only" in sys.argv else None
ep = os.path.dirname(os.path.abspath(script_path)); vdir = os.path.join(ep, "voice"); os.makedirs(vdir, exist_ok=True)
cast = json.load(open(cast_path, encoding="utf-8")); script = json.load(open(script_path, encoding="utf-8"))
FF = "/opt/homebrew/bin/ffmpeg"
TRIM = ("silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.03,areverse,"
        "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.08,areverse")

def finish(src, dst, extra=""):
    subprocess.run([FF, "-loglevel", "error", "-y", "-i", src, "-af", TRIM + extra, "-ar", "48000", "-ac", "1", dst], check=True)

def seconds(path):
    with wave.open(path) as w: return w.getnframes() / w.getframerate()

jobs = []                                                    # (line id, text, voice spec, output wav)
for beat in script["beats"]:
    for line in beat["lines"]:
        spec = cast[line["who"]]; out = os.path.join(vdir, line["id"] + ".wav")
        wanted = (line["id"] in only) if only else not os.path.exists(out)
        if not wanted: continue
        if isinstance(spec, list):                           # several voices layered: make each, then mix
            parts = [os.path.join(vdir, f"{line['id']}_part{i + 1}.wav") for i in range(len(spec))]
            jobs += [(line["id"], line["text"], s, p) for s, p in zip(spec, parts)]
            jobs.append((line["id"], None, parts, out))
        else:
            jobs.append((line["id"], line["text"], spec, out))

short = script.get("short")
if short and (("SHORT" in only) if only else not os.path.exists(os.path.join(vdir, "SHORT.wav"))):   # the line that ends the Short
    jobs.append(("SHORT", short["outro"]["text"], cast[short["outro"]["who"]], os.path.join(vdir, "SHORT.wav")))
edge = [j for j in jobs if j[1] and j[2]["engine"] == "edge"]
f5 = [j for j in jobs if j[1] and j[2]["engine"] == "indicf5"]
for lid, text, spec, out in edge:
    with tempfile.TemporaryDirectory() as td:
        mp3 = os.path.join(td, "a.mp3")
        subprocess.run(["uvx", "--quiet", "edge-tts", "--voice", spec["voice"], f"--pitch={spec.get('pitch', '+0Hz')}",
                        f"--rate={spec.get('rate', '+0%')}", "--text", text, "--write-media", mp3],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        finish(mp3, out)
    print(f"  {lid:5s} {spec['voice']} {spec.get('pitch', '')}: {seconds(out):.2f} s")
if f5:
    import numpy as np, soundfile as sf
    from transformers import AutoModel
    model = AutoModel.from_pretrained("ai4bharat/IndicF5", trust_remote_code=True)
    for lid, text, spec, out in f5:
        audio = np.asarray(model(text, ref_audio_path=spec["ref"], ref_text=open(spec["ref_text"], encoding="utf-8").read().strip()))
        if audio.dtype == np.int16: audio = audio.astype(np.float32) / 32768.0
        with tempfile.TemporaryDirectory() as td:
            raw = os.path.join(td, "a.wav"); sf.write(raw, audio.astype(np.float32), 24000); finish(raw, out)
        print(f"  {lid:5s} IndicF5 {os.path.basename(spec['ref'])}: {seconds(out):.2f} s")
for lid, text, parts, out in [j for j in jobs if j[1] is None]:      # layer the group voices, each a touch late
    cmd = [FF, "-loglevel", "error", "-y"]
    for p in parts: cmd += ["-i", p]
    fc = "".join(f"[{i}:a]adelay={int(i * 70)}:all=1,volume={0.9 if i == 0 else 0.7}[p{i}];" for i in range(len(parts)))
    fc += "".join(f"[p{i}]" for i in range(len(parts))) + f"amix=inputs={len(parts)}:normalize=0,alimiter=limit=0.9[a]"
    subprocess.run(cmd + ["-filter_complex", fc, "-map", "[a]", "-ar", "48000", "-ac", "1", out], check=True)
    print(f"  {lid:5s} group of {len(parts)}: {seconds(out):.2f} s")

# ---- timeline -------------------------------------------------------------------------------------------------
t, beats, lines = 0.0, [], {}
for beat in script["beats"]:
    start = t; cursor = start + beat.get("lead", 0.2 if beat["lines"] else 0.0)
    for line in beat["lines"]:
        d = seconds(os.path.join(vdir, line["id"] + ".wav"))
        s = lines[line["with"]]["start"] + line.get("offset", 0.0) if "with" in line else cursor + line.get("gap", 0.0)
        lines[line["id"]] = {"who": line["who"], "start": round(s, 3), "end": round(s + d, 3), "beat": beat["id"]}
        cursor = max(cursor, s + d + 0.15)
    end = max(start + beat["min"], cursor - 0.15 + beat.get("pad", 0.3) if beat["lines"] else start + beat["min"])
    end = round(end * 24) / 24                               # beats start on whole frames
    beats.append({"id": beat["id"], "start": round(start, 4), "end": round(end, 4)}); t = end
timeline = {"fps": 24, "seconds": round(t, 4), "beats": beats, "lines": lines}
if short:                                                    # the Short: the film up to a cliffhanger, then a card with one spoken line
    cut = next(b["end"] for b in beats if b["id"] == short["cut_after"]) + short.get("extra", 0.0); d = seconds(os.path.join(vdir, "SHORT.wav"))
    timeline["short"] = {"cut": cut, "outro_start": round(cut + 0.3, 3), "outro_end": round(cut + 0.3 + d, 3),
                         "seconds": round((cut + 0.3 + d + 0.9) * 24) / 24}
json.dump(timeline, open(os.path.join(ep, "timeline.json"), "w"), indent=1, ensure_ascii=False)
print(f"timeline: {t:.2f} s in {len(beats)} beats" + (f"; the Short is {timeline['short']['seconds']:.2f} s" if short else ""))
for b in beats:
    said = ", ".join(f"{k} {v['start']:.2f}-{v['end']:.2f}" for k, v in lines.items() if v["beat"] == b["id"])
    print(f"  {b['start']:6.2f} to {b['end']:6.2f}  {b['id']:12s} {said}")
