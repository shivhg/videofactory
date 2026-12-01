"""Speak every line of an episode with the right character voice, then work out the episode's timeline.

  tools/.venv-indicf5/bin/python tools/voices.py series/minchu/cast.json series/minchu/eNN_name/script.json [--only L3,L7]
        [--max-pause 0.35] [--dots-pause 0.45] [--steps 16]   (factory.py passes these from the series' series.json)

Reads:  cast.json (who speaks with which voice) and script.json (beats, each with its lines).
Writes: eNN_name/voice/<line id>.wav (48 kHz mono, silence trimmed), and eNN_name/timeline.json with the start
        and end of every beat and line. The film is built to that timeline, so the voice sets the pace.

A beat lasts as long as its lines need (plus "pad" after and "lead" before), but never less than "min" (if it has one).
A line with "with": "L5a" starts together with that line (plus "offset" seconds) for people speaking at once.
A line with "gap": 0.5 waits that much longer after the line before it.
Lines whose wav already exists are kept; delete a wav or use --only to make it again.
If script.json has a "short" part, its closing line is spoken to voice/SHORT.wav and the Short's length is added.
--max-pause S: no pause inside a line lasts longer than S seconds (the Microsoft voice pauses a whole second at every
full stop, which drags a quick exchange). --dots-pause S: a pause written "..." inside a line lasts exactly S seconds:
the parts on each side of it are spoken one by one and joined (IndicF5 often leaves such a pause out).
"""
import glob, json, os, re, subprocess, sys, tempfile, wave

cast_path, script_path = sys.argv[1:3]
only = set(sys.argv[sys.argv.index("--only") + 1].split(",")) if "--only" in sys.argv else None
arg = lambda name: float(sys.argv[sys.argv.index(name) + 1]) if name in sys.argv else None
MAX_PAUSE, DOTS_PAUSE, FIRST_GAP = arg("--max-pause"), arg("--dots-pause"), arg("--first-gap")
STEPS = int(arg("--steps") or 32)                            # IndicF5's refinement steps: 32 is its own default; 16 takes half
                                                             # the time (measured 30 Nov 2026: 6 s a line against 12)
ep = os.path.dirname(os.path.abspath(script_path)); vdir = os.path.join(ep, "voice"); os.makedirs(vdir, exist_ok=True)
cast = json.load(open(cast_path, encoding="utf-8")); script = json.load(open(script_path, encoding="utf-8"))
FF = "/opt/homebrew/bin/ffmpeg"
TRIM = ("silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.03,areverse,"
        "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.08,areverse")

def finish(src, dst, extra=""):
    subprocess.run([FF, "-loglevel", "error", "-y", "-i", src, "-af", TRIM + extra, "-ar", "48000", "-ac", "1", dst], check=True)
    if MAX_PAUSE: cap_pauses(dst, MAX_PAUSE)

def cap_pauses(path, most):
    """Shorten every pause inside a line to `most` seconds, cutting out the middle of the quiet. Quiet is 40 dB under
    the line's loud parts, judged every 20 ms."""
    import numpy as np
    with wave.open(path) as w: sr, a = w.getframerate(), np.frombuffer(w.readframes(w.getnframes()), np.int16)
    hop = sr // 50; k = len(a) // hop
    if k < 3: return
    db = 20 * np.log10(np.sqrt((a[:k * hop].astype(np.float64).reshape(k, hop) ** 2).mean(1)) + 1e-9)
    quiet = db < np.percentile(db, 95) - 40; keep = np.ones(len(a), bool); i = 0
    while i < k:
        j = i
        while j < k and quiet[j]: j += 1
        if j > i and i > 0 and j < k and (j - i) * hop > most * sr:             # a pause inside the line, not at its ends
            extra = (j - i) * hop - int(most * sr); s0 = i * hop + int(most * sr) // 2; keep[s0:s0 + extra] = False
        i = max(j, i + 1)
    if not keep.all():
        with wave.open(path, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(a[keep].tobytes())

DRAWN = re.compile(r"([\u0C85-\u0C94])\1")                  # a vowel written twice or more, ಹೌದಾಆಆ: a word drawn out
SLOW = 0.6                                                   # the speed such a piece is said at, so the voice drags it (row 87)
# IndicF5 talks right up to the end of the time it gives itself, often stopping while the voice is still loud. More time
# (a lower speed) did not change that (row 94), so the ends are softened instead (soft_ends, and where lines are placed).

def speed_for(text, engine):
    return SLOW if DRAWN.search(text) else 1.0

def soft_ends(a, sr):
    """Fade a recording in over 10 ms and out over 50 ms: the voice program often stops while the voice is still loud,
    and a dead stop before a pause sounds like a jerk (row 94)."""
    import numpy as np
    a = np.asarray(a, np.float64).copy(); i, o = min(len(a), int(0.01 * sr)), min(len(a), int(0.05 * sr))
    if i: a[:i] *= np.linspace(0.0, 1.0, i)
    if o: a[len(a) - o:] *= np.linspace(1.0, 0.0, o)
    return a

def join(paths, out, pause):
    """The parts of one line, one after another, with `pause` seconds of quiet between them; each part's ends are
    softened (soft_ends), so the pause never starts with a dead stop."""
    import numpy as np
    parts, sr = [], 48000
    for i, p in enumerate(paths):
        with wave.open(p) as w: sr = w.getframerate(); a = np.frombuffer(w.readframes(w.getnframes()), np.int16)
        parts += ([np.zeros(int(pause * sr))] if i else []) + [soft_ends(a, sr)]
    with wave.open(out, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(np.concatenate(parts).round().astype(np.int16).tobytes())

def seconds(path):
    with wave.open(path) as w: return w.getnframes() / w.getframerate()

# voice/made_from.json remembers the text and voice each recording was made from, so a line whose text or voice
# changed is recorded again; without it a changed line kept its old sound.
MADE = os.path.join(vdir, "made_from.json")
made = json.load(open(MADE, encoding="utf-8")) if os.path.exists(MADE) else {}
recipe = lambda text, spec: {"text": text, "spec": spec, "max_pause": MAX_PAUSE, "dots_pause": DOTS_PAUSE}
done, unknown = {}, []
def want(lid, out, text, spec):
    if only: return lid in only
    if not os.path.exists(out): return True
    if lid not in made: unknown.append(lid); return False
    return made[lid] != recipe(text, spec)

jobs = []                                                    # (line id, text, voice spec, output wav)
for beat in script["beats"]:
    for line in beat["lines"]:
        spec = cast[line["who"]]; out = os.path.join(vdir, line["id"] + ".wav")
        if not want(line["id"], out, line["text"], spec): continue
        done[line["id"]] = recipe(line["text"], spec)
        for old in glob.glob(os.path.join(vdir, f"{line['id']}_piece*.wav")): os.remove(old)    # parts of an earlier take
        pieces = [x for x in re.split(r"(?<=\.\.\.)\s*", line["text"].strip()) if x] if DOTS_PAUSE else [line["text"]]
        short = [x for x in pieces if len(x.split()) < 3] if len(pieces) > 1 else []
        if short:                                            # said on its own even when short: silence cut into a line said
            print(f"  {line['id']:5s} said in {len(pieces)} pieces; listen that the short one is clear: {' / '.join(short)}")   # whole jerks (row 93)
        text = line["text"]
        if isinstance(spec, list):                           # several voices layered: make each, then mix
            parts = [os.path.join(vdir, f"{line['id']}_part{i + 1}.wav") for i in range(len(spec))]
            jobs += [(line["id"], text, s, p) for s, p in zip(spec, parts)]
            jobs.append((line["id"], None, parts, out))
        elif len(pieces) > 1:                                # a pause written "...": each part on its own, then joined
            paths = [os.path.join(vdir, f"{line['id']}_piece{i + 1}.wav") for i in range(len(pieces))]
            jobs += [(line["id"], x, spec, p) for x, p in zip(pieces, paths)]
            jobs.append((line["id"], None, {"join": paths}, out))
        else:
            jobs.append((line["id"], text, spec, out))

short = script.get("short")
if short and want("SHORT", os.path.join(vdir, "SHORT.wav"), short["outro"]["text"], cast[short["outro"]["who"]]):   # the Short's last line
    done["SHORT"] = recipe(short["outro"]["text"], cast[short["outro"]["who"]])
    jobs.append(("SHORT", short["outro"]["text"], cast[short["outro"]["who"]], os.path.join(vdir, "SHORT.wav")))
edge = [j for j in jobs if j[1] and j[2]["engine"] == "edge"]
f5 = [j for j in jobs if j[1] and j[2]["engine"] == "indicf5"]
for lid, text, spec, out in edge:
    with tempfile.TemporaryDirectory() as td:
        mp3 = os.path.join(td, "a.mp3")
        rate = f"{round((speed_for(text, 'edge') - 1) * 100):+d}%" if speed_for(text, "edge") != 1.0 else spec.get("rate", "+0%")
        subprocess.run(["uvx", "--quiet", "edge-tts", "--voice", spec["voice"], f"--pitch={spec.get('pitch', '+0Hz')}",
                        f"--rate={rate}", "--text", text, "--write-media", mp3],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        finish(mp3, out)
    print(f"  {lid:5s} {spec['voice']} {spec.get('pitch', '')}: {seconds(out):.2f} s")
if f5:
    os.environ.setdefault("PYTORCH_ENABLE_MPS_FALLBACK", "1")
    import numpy as np, soundfile as sf, torch
    from transformers import AutoModel
    model = AutoModel.from_pretrained("ai4bharat/IndicF5", trust_remote_code=True)
    if torch.backends.mps.is_available(): model.to("mps")      # the Mac's graphics chip: the model's own code looks only for
                                                                # an Nvidia card and else uses the processor (30 s a line; 12 here)
    refs = {}
    def speak(text, spec):
        """One line in one voice. With 32 steps, the model's own call; with fewer, the same things that call does
        (f5_tts infer_process; long silences taken out if the model's settings say so; made -20 dBFS loud), told how
        many steps to use."""
        ref_text = open(spec["ref_text"], encoding="utf-8").read().strip()
        if STEPS == 32: return np.asarray(model(text, ref_audio_path=spec["ref"], ref_text=ref_text))
        import io
        from pydub import AudioSegment, silence
        from f5_tts.infer.utils_infer import infer_process, preprocess_ref_audio_text
        if spec["ref"] not in refs: refs[spec["ref"]] = preprocess_ref_audio_text(spec["ref"], ref_text)
        model.ema_model.to(model.device); model.vocoder.to(model.device)
        a, _, _ = infer_process(*refs[spec["ref"]], text, model.ema_model, model.vocoder, mel_spec_type="vocos",
                                speed=model.config.speed, device=model.device, nfe_step=STEPS)
        buf = io.BytesIO(); sf.write(buf, a, samplerate=24000, format="WAV"); buf.seek(0); seg = AudioSegment.from_file(buf, format="wav")
        if model.config.remove_sil:
            seg = sum(silence.split_on_silence(seg, min_silence_len=1000, silence_thresh=-50, keep_silence=500, seek_step=10),
                      AudioSegment.silent(duration=0))
        return np.array(seg.apply_gain(-20.0 - seg.dBFS).get_array_of_samples())
    for lid, text, spec, out in f5:
        model.config.speed = speed_for(text, "indicf5")         # the official model's own speed setting
        audio = speak(text, spec)
        if audio.dtype == np.int16: audio = audio.astype(np.float32) / 32768.0
        with tempfile.TemporaryDirectory() as td:
            raw = os.path.join(td, "a.wav"); sf.write(raw, audio.astype(np.float32), 24000); finish(raw, out)
        print(f"  {lid:5s} IndicF5 {os.path.basename(spec['ref'])}: {seconds(out):.2f} s" + (f", said at speed {model.config.speed}: {text}" if model.config.speed != 1.0 else ""))
for lid, text, parts, out in [j for j in jobs if j[1] is None and isinstance(j[2], dict)]:   # parts around a "..."
    join(parts["join"], out, DOTS_PAUSE); print(f"  {lid:5s} {len(parts['join'])} parts, {DOTS_PAUSE} s between: {seconds(out):.2f} s")
for lid, text, parts, out in [j for j in jobs if j[1] is None and isinstance(j[2], list)]:   # layer the group voices, each a touch late
    cmd = [FF, "-loglevel", "error", "-y"]
    for p in parts: cmd += ["-i", p]
    fc = "".join(f"[{i}:a]adelay={int(i * 70)}:all=1,volume={0.9 if i == 0 else 0.7}[p{i}];" for i in range(len(parts)))
    fc += "".join(f"[p{i}]" for i in range(len(parts))) + f"amix=inputs={len(parts)}:normalize=0,alimiter=limit=0.9[a]"
    subprocess.run(cmd + ["-filter_complex", fc, "-map", "[a]", "-ar", "48000", "-ac", "1", out], check=True)
    print(f"  {lid:5s} group of {len(parts)}: {seconds(out):.2f} s")

if done:
    made.update(done); json.dump(made, open(MADE + ".new", "w", encoding="utf-8"), ensure_ascii=False, indent=1); os.replace(MADE + ".new", MADE)
if unknown:
    print(f"  kept, made before made_from.json, so not known to match the script: {', '.join(unknown)} (--only re-records them)")

# ---- timeline -------------------------------------------------------------------------------------------------
t, beats, lines, seen, last_end, given = 0.0, [], {}, set(), None, []
GROUPS = cast.get("_groups", {})
for beat in script["beats"]:
    start = t; cursor = start + beat.get("lead", 0.2 if beat["lines"] else 0.0)
    for line in beat["lines"]:
        d = seconds(os.path.join(vdir, line["id"] + ".wav")); who = GROUPS.get(line["who"], [line["who"]])
        s = lines[line["with"]]["start"] + line.get("offset", 0.0) if "with" in line else cursor + line.get("gap", 0.0)
        if FIRST_GAP and "with" not in line and last_end is not None and any(w not in seen for w in who) and s - last_end < FIRST_GAP:
            s = last_end + FIRST_GAP; given.append(line["id"])          # a new voice: a beat before her first words
        seen.update(who); last_end = max(last_end or 0.0, s + d)
        lines[line["id"]] = {"who": line["who"], "start": round(s, 3), "end": round(s + d, 3), "beat": beat["id"]}
        cursor = max(cursor, s + d + 0.15)
    end = max(start + beat.get("min", 0.0), cursor - 0.15 + beat.get("pad", 0.3) if beat["lines"] else start + beat.get("min", 0.0))
    end = round(end * 24) / 24                               # beats start on whole frames
    beats.append({"id": beat["id"], "start": round(start, 4), "end": round(end, 4)}); t = end
timeline = {"fps": 24, "seconds": round(t, 4), "beats": beats, "lines": lines}
if short:                                                    # the Short: the film up to a cliffhanger, then a card with one spoken line
    cut = next(b["end"] for b in beats if b["id"] == short["cut_after"]) + short.get("extra", 0.0); d = seconds(os.path.join(vdir, "SHORT.wav"))
    timeline["short"] = {"cut": cut, "outro_start": round(cut + 0.3, 3), "outro_end": round(cut + 0.3 + d, 3),
                         "seconds": round((cut + 0.3 + d + 0.9) * 24) / 24}
json.dump(timeline, open(os.path.join(ep, "timeline.json"), "w"), indent=1, ensure_ascii=False)
print(f"timeline: {t:.2f} s in {len(beats)} beats" + (f"; the Short is {timeline['short']['seconds']:.2f} s" if short else "")
      + (f"; {FIRST_GAP} s before a new voice's first line: {', '.join(given)}" if given else ""))
for b in beats:
    said = ", ".join(f"{k} {v['start']:.2f}-{v['end']:.2f}" for k, v in lines.items() if v["beat"] == b["id"])
    print(f"  {b['start']:6.2f} to {b['end']:6.2f}  {b['id']:12s} {said}")
