#!/usr/bin/env python3
"""Print what is said in each video, with times, so dialogue can be checked without ears.
usage: transcribe.py FILE [FILE ...]"""
import subprocess, sys
import numpy as np
from faster_whisper import WhisperModel

model = WhisperModel("small.en", device="cpu", compute_type="int8")
for path in sys.argv[1:]:
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    audio = np.frombuffer(raw, np.float32)
    segments, _ = model.transcribe(audio, vad_filter=False, beam_size=5)
    said = [f"[{s.start:.1f}-{s.end:.1f}s] {s.text.strip()}" for s in segments]
    print(f"{path.split('/')[-1]}: " + (" | ".join(said) if said else "(no speech heard)"))
