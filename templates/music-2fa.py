# Original background music for the 2FA video, synthesized from scratch (no samples, no licensing).
# 120 BPM, A minor. Follows the video's scenes: dark tension -> bright lift at "the solution" -> steps -> tension -> resolve.
# Usage: python3 music-2fa.py <sfx.wav> <out_mix.wav> [music_only.wav]
import sys, wave, numpy as np

SR = 44100
DUR = 23.0
N = int(SR * DUR)
t = np.arange(N) / SR
BEAT = 0.5

def hz(note):
    names = {'C': -9, 'C#': -8, 'D': -7, 'D#': -6, 'E': -5, 'F': -4, 'F#': -3, 'G': -2, 'G#': -1, 'A': 0, 'A#': 1, 'B': 2}
    n, o = note[:-1], int(note[-1])
    return 440.0 * 2 ** ((names[n] + 12 * (o - 4)) / 12)

def win(a, b, att=0.35, rel=0.45):
    """Smooth gate from a to b with attack/release (seconds)."""
    up = np.clip((t - a) / att, 0, 1)
    down = np.clip((b + rel - t) / rel, 0, 1)
    g = np.minimum(up, down)
    return g * g * (3 - 2 * g)

def saw(f, harm, detune=0.0, phase=0.0):
    out = np.zeros(N)
    for k in range(1, harm + 1):
        out += np.sin(2 * np.pi * k * f * (1 + detune) * t + phase * k) / k
    return out

# ---- chord timeline: (start, end, pad notes, bass note, arp notes, brightness)
chords = [
    (0.0, 2.0,  ['A3', 'C4', 'E4'], 'A1', ['A4', 'C5', 'E5', 'C5'], 3),
    (2.0, 4.0,  ['F3', 'A3', 'C4'], 'F1', ['F4', 'A4', 'C5', 'A4'], 3),
    (4.0, 6.1,  ['A3', 'C4', 'E4'], 'A1', ['A4', 'C5', 'E5', 'C5'], 3),
    (6.1, 7.6,  ['C4', 'E4', 'G4', 'B4', 'D5'], None, [], 6),          # lift
    (7.6, 9.6,  ['F3', 'A3', 'C4', 'E4'], 'F1', ['F4', 'A4', 'C5', 'E5'], 5),
    (9.6, 11.6, ['C4', 'E4', 'G4'], 'C2', ['C5', 'E5', 'G5', 'E5'], 5),
    (11.6, 13.6, ['G3', 'B3', 'D4'], 'G1', ['G4', 'B4', 'D5', 'B4'], 5),
    (13.6, 15.6, ['A3', 'C4', 'E4'], 'A1', ['A4', 'C5', 'E5', 'C5'], 5),
    (15.6, 16.4, ['F3', 'A3', 'C4', 'E4'], 'F1', ['F4', 'A4', 'C5', 'E5'], 5),
    (16.4, 18.4, ['A3', 'C4', 'E4'], 'A1', ['A4', 'C5', 'E5', 'C5'], 3),
    (18.4, 19.3, ['F3', 'A3', 'C4'], 'F1', ['F4', 'A4', 'C5', 'A4'], 3),
    (19.3, 21.3, ['C4', 'E4', 'G4'], 'C2', ['C5', 'G5', 'E5', 'G5'], 5),
    (21.3, 23.0, ['F3', 'A3', 'C4', 'E4'], 'F1', [], 4),
]

L = np.zeros(N)
R = np.zeros(N)

# pad: detuned stereo saws with few harmonics (soft), brightness = harmonic count
for a, b, notes, _, _, br in chords:
    g = win(a, b) * (0.11 if br >= 5 else 0.09)
    for nt in notes:
        f = hz(nt)
        L += g * saw(f, br, -0.0035, 0.3) / len(notes) * 2.2
        R += g * saw(f, br, +0.0035, 1.1) / len(notes) * 2.2
# slow swell on the lift
lift = win(6.1, 7.6, 0.6, 0.5)
L *= 1 + 0.6 * lift
R *= 1 + 0.6 * lift

# bass: eighth-note pulse on the root, plucky
bass = np.zeros(N)
for a, b, _, bn, _, _ in chords:
    if not bn:
        continue
    f = hz(bn)
    s = a
    while s < b - 0.01:
        i0, i1 = int(s * SR), min(N, int((s + 0.25) * SR))
        tt = t[i0:i1] - s
        env = np.exp(-tt * 9) * np.clip(tt / 0.004, 0, 1)
        bass[i0:i1] += env * (np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(2 * np.pi * 2 * f * tt) + 0.12 * np.sin(2 * np.pi * 3 * f * tt))
        s += 0.25
bass *= 0.30
L += bass
R += bass

# arp: 16th-note pluck melody with a ping-pong echo
arp_l = np.zeros(N)
arp_r = np.zeros(N)
for a, b, _, _, arp, br in chords:
    if not arp:
        continue
    s, i = a, 0
    step = 0.125
    while s < b - 0.01:
        f = hz(arp[i % len(arp)])
        i0, i1 = int(s * SR), min(N, int((s + 0.4) * SR))
        tt = t[i0:i1] - s
        env = np.exp(-tt * 14) * np.clip(tt / 0.002, 0, 1)
        v = env * (np.sin(2 * np.pi * f * tt) + 0.25 * np.sin(2 * np.pi * 3 * f * tt)) * (0.075 if br >= 5 else 0.05)
        arp_l[i0:i1] += v * (1.0 if i % 2 == 0 else 0.6)
        arp_r[i0:i1] += v * (0.6 if i % 2 == 0 else 1.0)
        s += step
        i += 1
d = int(0.375 * SR)
echo_l = np.zeros(N); echo_r = np.zeros(N)
echo_l[d:] = arp_r[:-d] * 0.35
echo_r[d:] = arp_l[:-d] * 0.35
echo_l[2 * d:] += arp_l[:-2 * d] * 0.15
echo_r[2 * d:] += arp_r[:-2 * d] * 0.15
L += arp_l + echo_l
R += arp_r + echo_r

# sidechain pump on every beat (modern feel), off during the lift
phase = (t % BEAT) / BEAT
pump = 1 - 0.45 * np.exp(-phase * 7)
pump = np.where((t > 6.1) & (t < 7.6), 1.0, pump)
L *= pump
R *= pump

# master fade in/out
fade = np.clip(t / 0.15, 0, 1) * np.clip((DUR - t) / 1.6, 0, 1)
L *= fade
R *= fade

music = np.stack([L, R], 1)
music /= np.max(np.abs(music)) + 1e-9

# ---- mix with the sound effects
with wave.open(sys.argv[1], 'rb') as w:
    raw = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float64) / 32767
sfx = raw.reshape(-1, 2)[:N]
if len(sfx) < N:
    sfx = np.vstack([sfx, np.zeros((N - len(sfx), 2))])

MUSIC_GAIN = 0.42   # music sits under the SFX
mix = sfx * 0.85 + music * MUSIC_GAIN
mix *= 0.89 / (np.max(np.abs(mix)) + 1e-9)

def write(path, x):
    with wave.open(path, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype('<i2').tobytes())

write(sys.argv[2], mix)
if len(sys.argv) > 3:
    write(sys.argv[3], music * 0.89)
print('ok')
