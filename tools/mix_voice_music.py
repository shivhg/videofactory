"""Lay narration lines and a music track onto a silent film. The music is lowered while the narrator speaks.

  tools/.venv/bin/python tools/mix_voice_music.py FILM.mp4 NARRATION.txt VOICE_DIR MUSIC.wav OUT.mp4

NARRATION.txt has lines of "start_seconds | text | meaning"; VOICE_DIR holds line1.wav, line2.wav, ...
Prints where each line starts and ends, and warns when a line runs into the next one or past the end.
"""
import subprocess, sys
film, narration, vdir, music, out = sys.argv[1:6]
FF = "/opt/homebrew/bin/"
dur = lambda p: float(subprocess.run([FF + "ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                     capture_output=True, text=True).stdout.strip())
starts = [float(r.split("|")[0]) for r in open(narration, encoding="utf-8") if "|" in r and not r.startswith("#")]
total = dur(film); ok = True
for i, s in enumerate(starts):
    d = dur(f"{vdir}/line{i + 1}.wav"); limit = starts[i + 1] if i + 1 < len(starts) else total
    late = s + d > limit - 0.05; ok &= not late
    print(f"  line {i + 1}: {s:5.2f} to {s + d:5.2f} s" + (f"   <-- OVERLAPS (next starts {limit:.2f})" if late else ""))
n = len(starts)
cmd = [FF + "ffmpeg", "-loglevel", "error", "-y", "-i", film]
for i in range(n): cmd += ["-i", f"{vdir}/line{i + 1}.wav"]
cmd += ["-i", music]
fc = "".join(f"[{i + 1}:a]adelay={int(s * 1000)}:all=1[a{i}];" for i, s in enumerate(starts))
fc += "".join(f"[a{i}]" for i in range(n)) + f"amix=inputs={n}:normalize=0,apad=whole_dur={total},loudnorm=I=-16:TP=-1.5:LRA=11," \
      "aresample=48000,pan=stereo|c0=c0|c1=c0,asplit=2[vo][key];" \
      f"[{n + 1}:a]volume=0.5[mu];[mu][key]sidechaincompress=threshold=0.05:ratio=3:attack=15:release=300[duck];" \
      "[vo][duck]amix=inputs=2:normalize=0,alimiter=limit=0.89[a]"
cmd += ["-filter_complex", fc, "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-t", str(total), out]
subprocess.run(cmd, check=True)
print(("made " if ok else "made WITH OVERLAPS ") + out)
