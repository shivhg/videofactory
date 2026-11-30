"""Music and sound effects for the code-made bus-and-bridge scene, made entirely from maths (no samples, no
downloads). Matches the screen timeline of tools/blender/toon_bus_bridge.py:

  0.0-3.8   chase: tense A-minor beat, engine rumble, tyre screech from 1.0 s (brakes on)
  3.8-5.5   time slows: falling sweep, low held chord, two heartbeats
  5.5-9.8   Loop arrives and weaves: C-major, rising bells from 6.3 to 9.0 s, a bright chord when the deck closes
  9.8-15.0  the bus crosses: triumphant beat and melody, long final chord

  tools/.venv/bin/python tools/toon_sound_bus_bridge.py OUT.wav
"""
import sys, wave
import numpy as np

SR, DUR = 48000, 15.0
N = int(SR * DUR)
L, R = np.zeros(N), np.zeros(N)
rng = np.random.default_rng(7)
hz = lambda midi: 440.0 * 2 ** ((midi - 69) / 12)
tt = lambda dur: np.arange(int(dur * SR)) / SR

def add(sig, start, gain=1.0, pan=0.0):
    i = int(start * SR)
    if i >= N: return
    n = min(len(sig), N - i); a = (pan + 1) * np.pi / 4
    L[i:i + n] += sig[:n] * gain * np.cos(a); R[i:i + n] += sig[:n] * gain * np.sin(a)

def edges(sig, attack=0.005, release=0.02):
    a, r = max(int(attack * SR), 1), max(int(release * SR), 1)
    sig = sig.copy(); sig[:a] *= np.linspace(0, 1, a); sig[-r:] *= np.linspace(1, 0, r); return sig

def pluck(m, dur=0.5):
    t = tt(dur); f = hz(m)
    return edges(sum(np.sin(2 * np.pi * k * f * t) / k ** 1.2 * np.exp(-t * (3 + 1.5 * k)) for k in range(1, 7)) * 0.5)

def lead(m, dur=0.5):
    t = tt(dur); f = hz(m); vib = 1 + 0.004 * np.sin(2 * np.pi * 5.5 * t)
    return edges(sum(np.sin(2 * np.pi * k * f * vib * t) / k ** 1.5 for k in range(1, 6)) * np.exp(-t * 1.6) * 0.45, 0.01, 0.06)

def bass(m, dur=0.22):
    t = tt(dur); f = hz(m)
    return edges((np.sin(2 * np.pi * f * t) + 0.4 * np.sin(4 * np.pi * f * t) + 0.2 * np.sin(6 * np.pi * f * t)) * np.exp(-t * 6) * 0.6)

def pad(m, dur, attack=0.3, release=0.4):
    t = tt(dur); f = hz(m)
    s = np.sin(2 * np.pi * f * t) + 0.5 * np.sin(4 * np.pi * f * t) + np.sin(2 * np.pi * f * 1.005 * t) + np.sin(2 * np.pi * f * 0.995 * t)
    return edges(s / 3.5, attack, release)

def bell(m, dur=1.2):
    t = tt(dur); f = hz(m)
    return edges(sum(g * np.sin(2 * np.pi * p * f * t) * np.exp(-t * (3.5 + 2 * i))
                     for i, (p, g) in enumerate(((1, 1), (2.0, 0.6), (3.01, 0.35), (4.2, 0.25), (5.4, 0.15)))) * 0.4, 0.002, 0.05)

def kick(dur=0.3):
    t = tt(dur); ph = 2 * np.pi * np.cumsum(45 + 90 * np.exp(-t * 30)) / SR
    return edges(np.sin(ph) * np.exp(-t * 9))

def hat(dur=0.08):
    n = rng.standard_normal(int(dur * SR)); return edges(np.diff(n, prepend=0) * np.exp(-tt(dur) * 60) * 0.35, 0.001, 0.01)

def snare(dur=0.2):
    t = tt(dur); return edges((rng.standard_normal(len(t)) * np.exp(-t * 22) * 0.5 + np.sin(2 * np.pi * 190 * t) * np.exp(-t * 30) * 0.5))

def band_noise(dur, lo, hi):
    n = int(dur * SR); spec = np.fft.rfft(rng.standard_normal(n)); f = np.fft.rfftfreq(n, 1 / SR)
    spec[(f < lo) | (f > hi)] = 0; s = np.fft.irfft(spec, n); return s / (np.abs(s).max() + 1e-9)

def sweep(f0, f1, dur):
    t = tt(dur); f = f0 * (f1 / f0) ** (t / dur); return np.sin(2 * np.pi * np.cumsum(f) / SR)

E8 = 0.2                                                    # an eighth note at 150 beats a minute

# ---- 0.0 to 3.8  the chase ------------------------------------------------------------------------------------
chase = [(0.0, 45, (57, 60, 64)), (1.6, 41, (53, 57, 60)), (3.2, 40, (52, 56, 59))]      # A minor, F, E
for k in range(19):
    t0 = k * E8
    root, arp = next((r, a) for s, r, a in reversed(chase) if t0 >= s - 1e-9)
    add(bass(root + (12 if k % 2 else 0)), t0, 0.55)
    add(pluck(arp[k % 3] + (12 if k % 6 >= 3 else 0), 0.35), t0, 0.30, pan=(-0.4, 0.4)[k % 2])
    if k % 2 == 0: add(kick(), t0, 0.60)
    else: add(hat(), t0, 0.5, pan=0.3)
    if k % 4 == 2: add(snare(), t0, 0.35)
for s, root, arp in chase:
    for m in arp: add(pad(m, 1.7 if s < 3 else 0.7, 0.1, 0.2), s, 0.07)

# ---- 3.8 to 5.5  time slows -----------------------------------------------------------------------------------
add(edges(sweep(900, 70, 0.9) * np.exp(-tt(0.9) * 1.2), 0.01, 0.2), 3.8, 0.22)
for m in (45, 52, 59): add(pad(m, 2.0, 0.4, 0.6), 3.8, 0.11)
for t0 in (4.35, 4.62, 5.05, 5.32): add(kick(0.35), t0, 0.33)

# ---- 5.5 to 9.8  Loop arrives and weaves ----------------------------------------------------------------------
w = band_noise(0.8, 300, 6000) * np.sin(np.pi * tt(0.8) / 0.8) ** 2
add(w, 5.1, 0.16)                                           # the whoosh of his arrival
for i, m in enumerate((67, 72, 76)): add(lead(m, 0.5), 5.5 + i * 0.16, 0.30)             # three-note hero call
for s, d, chord in ((5.5, 2.2, (48, 55, 60, 64)), (7.6, 1.3, (41, 53, 57, 60)), (8.8, 1.1, (43, 55, 59, 62))):   # C, F, G
    for m in chord: add(pad(m, d + 0.2, 0.25, 0.35), s, 0.085)
pent = [0, 2, 4, 7, 9]
ladder = [72 + 12 * (i // 5) + pent[i % 5] for i in range(15)]                           # C pentatonic, three octaves up
steps = np.arange(6.3, 9.0, 0.1)
for i, t0 in enumerate(steps):                                                           # rising bells: the weaving
    pos = i * (len(ladder) - 3) / len(steps)
    m = ladder[int(pos) + (0, 2, 1)[i % 3]]
    add(bell(m, 0.9), t0, 0.10 + 0.10 * i / len(steps), pan=(-0.6, 0.6, 0.0)[i % 3])
for m in (84, 88, 91, 96): add(bell(m, 2.0), 9.0, 0.20)                                  # the deck closes
riser = band_noise(0.8, 2000, 12000) * np.linspace(0, 1, int(0.8 * SR)) ** 2
add(riser, 9.0, 0.10)
add(edges(sweep(120, 1200, 0.4), 0.02, 0.05), 9.4, 0.10)                                 # time resumes

# ---- 9.8 to 15.0  the crossing --------------------------------------------------------------------------------
win = [(9.8, 48, (60, 64, 67)), (11.4, 53, (60, 65, 69)), (12.2, 55, (62, 67, 71))]      # C, F, G
for k in range(16):
    t0 = 9.8 + k * E8
    root, arp = next((r, a) for s, r, a in reversed(win) if t0 >= s - 1e-9)
    add(bass(root - 12 + (12 if k % 2 else 0)), t0, 0.55)
    add(pluck(arp[k % 3] + 12, 0.35), t0, 0.26, pan=(-0.4, 0.4)[k % 2])
    if k % 2 == 0: add(kick(), t0, 0.60)
    else: add(hat(), t0, 0.5, pan=0.3)
    if k % 4 == 2: add(snare(), t0, 0.38)
for s, root, arp in win:
    for m in arp: add(pad(m, (1.7, 0.9, 0.9)[win.index((s, root, arp))], 0.08, 0.2), s, 0.07)
for t0, m, d in ((9.8, 76, 0.4), (10.2, 79, 0.4), (10.6, 84, 0.4), (11.0, 79, 0.4), (11.4, 81, 0.4), (11.8, 84, 0.4),
                 (12.2, 83, 0.4), (12.6, 86, 0.4)):
    add(lead(m, d + 0.15), t0, 0.30)
add(kick(0.4), 13.0, 0.7); add(snare(0.3), 13.0, 0.3)
for m in (36, 48, 60, 64, 67, 72): add(pad(m, 2.0, 0.02, 1.2), 13.0, 0.13)               # the long last chord
add(lead(84, 1.9), 13.0, 0.32)
for i, m in enumerate((84, 88, 91, 96)): add(bell(m, 1.8), 13.0 + i * 0.07, 0.16, pan=(-0.5, 0.5)[i % 2])

# ---- sound effects --------------------------------------------------------------------------------------------
t = tt(4.3)                                                                             # engine, falling as the bus slows
f_eng = np.interp(t, [0, 1.0, 3.8, 4.3], [72, 72, 50, 22])
ph = 2 * np.pi * np.cumsum(f_eng) / SR
eng = sum(np.sin(k * ph) / k for k in range(1, 6)) * (0.8 + 0.2 * np.sin(2 * np.pi * 23 * t))
add(eng * np.interp(t, [0, 0.05, 3.8, 4.3], [0, 1, 0.8, 0]), 0.0, 0.085)
t = tt(3.1)                                                                             # tyre screech while the wheels are locked
scr = band_noise(3.1, 1600, 3600) * (0.6 + 0.4 * np.sin(2 * np.pi * 9 * t)) + 0.35 * np.sin(2 * np.pi * (2150 - 120 * t) * t)
add(scr * np.interp(t, [0, 0.06, 2.6, 3.1], [0, 1, 0.7, 0]), 1.0, 0.055, pan=-0.2)
t = tt(4.4)                                                                             # the bus rolling across
roll = sum(np.sin(2 * np.pi * 58 * k * t) / k for k in range(1, 5)) * (0.8 + 0.2 * np.sin(2 * np.pi * 19 * t))
add(roll * np.interp(t, [0, 0.4, 3.0, 4.4], [0, 1, 0.8, 0]), 9.8, 0.06)

# ---- master ---------------------------------------------------------------------------------------------------
mix = np.stack([L, R], axis=1)
# the two quiet middle sections are lifted so the whole track sits at one level under the narrator
lift = np.interp(np.arange(N) / SR, [0, 3.7, 3.9, 5.4, 5.6, 9.7, 9.9, DUR], [1, 1, 1.8, 1.8, 2.1, 2.1, 1, 1])
mix *= lift[:, None]
fade = int(0.5 * SR); mix[-fade:] *= np.linspace(1, 0, fade)[:, None]
mix = np.tanh(mix * 1.1)
mix *= 0.89 / np.abs(mix).max()
out = sys.argv[1]
with wave.open(out, "wb") as wf:
    wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(SR)
    wf.writeframes((mix * 32767).astype("<i2").tobytes())
for name, a, b in (("chase", 0.0, 3.8), ("time slow", 3.8, 5.5), ("weave", 5.5, 9.8), ("crossing", 9.8, 15.0)):
    seg = mix[int(a * SR):int(b * SR)]
    print("  %-9s %4.1f-%4.1fs  loudness (RMS) %5.1f dB  peak %5.1f dB" % (
        name, a, b, 20 * np.log10(np.sqrt((seg ** 2).mean()) + 1e-9), 20 * np.log10(np.abs(seg).max() + 1e-9)))
print("written:", out)
