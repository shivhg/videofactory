"""Speak Kannada lines in the voice of a short reference recording, with AI4Bharat's IndicF5 model.
Works since 29 Nov 2026 (the owner logged in to Hugging Face in their own Terminal). tools/voices.py is the newer tool: it speaks a whole episode.

  tools/.venv-indicf5/bin/python tools/clone_voice.py REF_AUDIO REF_TEXT_FILE NARRATION_FILE OUT_DIR

REF_AUDIO      5 to 10 seconds of one person speaking, clean, no music (the person must have agreed)
REF_TEXT_FILE  the exact words spoken in REF_AUDIO
NARRATION_FILE lines of "start_seconds | Kannada line | meaning"; lines starting with # are skipped
"""
import sys, os
import numpy as np, soundfile as sf
from transformers import AutoModel

ref_audio, ref_text_file, narration, out_dir = sys.argv[1:5]
ref_text = open(ref_text_file, encoding="utf-8").read().strip()
os.makedirs(out_dir, exist_ok=True)
model = AutoModel.from_pretrained("ai4bharat/IndicF5", trust_remote_code=True)
n = 0
for row in open(narration, encoding="utf-8"):
    if row.startswith("#") or "|" not in row: continue
    n += 1
    line = row.split("|")[1].strip()
    audio = model(line, ref_audio_path=ref_audio, ref_text=ref_text)
    audio = np.asarray(audio)
    if audio.dtype == np.int16: audio = audio.astype(np.float32) / 32768.0
    path = os.path.join(out_dir, f"line{n}.wav")
    sf.write(path, audio.astype(np.float32), 24000)
    print(f"line {n}: {len(audio) / 24000:.2f} s -> {path}")
