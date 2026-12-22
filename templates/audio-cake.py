# Premium sound design + original music for the "even WhatsApp can't read it" sketch-to-website bakery montage (clean/light style).
# Everything is synthesized here: no samples, no licensing. Usage: python3 audio-web-premium.py out.wav
import sys, wave, numpy as np

SR = 44100
S = [0, 5.0, 10.9, 13.9, 16.0]   # sketch (intro), drop on paper->screen, menu, end card, total (must match video.html)
PRESS = 0.15
R = 99
DUR = S[-1]
N = int(SR * DUR)
t = np.arange(N) / SR
rng = np.random.default_rng(11)

def tt(d): return np.arange(int(d * SR)) / SR
def env(x, a, d): return np.where(x < a, x / max(a, 1e-6), np.exp(-(x - a) / d))
def band(sig, lo, hi):
    F = np.fft.rfft(sig); f = np.fft.rfftfreq(len(sig), 1 / SR)
    m = np.clip((f - lo * .7) / (lo * .3 + 1), 0, 1) * np.clip((hi * 1.3 - f) / (hi * .3), 0, 1)
    return np.fft.irfft(F * m, len(sig))
def reverb(x, secs=1.8, damp=3.2, mix=.22, seed=0):
    r = np.random.default_rng(seed); n = int(secs * SR)
    ir = r.standard_normal(n) * np.exp(-np.arange(n) / SR * damp)
    ir = band(ir, 200, 7000); ir /= np.sqrt((ir ** 2).sum())
    L = len(x) + n; nf = 1 << (L - 1).bit_length()
    wet = np.fft.irfft(np.fft.rfft(x, nf) * np.fft.rfft(ir, nf), nf)[:len(x)]
    return x * (1 - mix) + wet * mix * 3

class Bus:
    def __init__(s): s.L = np.zeros(N); s.R = np.zeros(N)
    def put(s, t0, sig, v=1.0, pan=0.0):
        i0 = int(t0 * SR); n = min(len(sig), N - i0)
        if n <= 0 or i0 < 0: return
        s.L[i0:i0 + n] += sig[:n] * v * np.sqrt(.5 * (1 - pan))
        s.R[i0:i0 + n] += sig[:n] * v * np.sqrt(.5 * (1 + pan))

# ======================= SFX =======================
fx = Bus()
def key_click(t0, v=.5):
    x = tt(.08); n = band(rng.standard_normal(len(x)), 1500, 7000) * env(x, .0008, .012)
    th = np.sin(2 * np.pi * (180 + 120 * np.exp(-x * 60)) * x) * env(x, .001, .02) * .6
    fx.put(t0, n * 2.2 + th, v, rng.uniform(-.25, .25))
def thock(t0, v=1.0):
    x = tt(.9)
    body = np.sin(2 * np.pi * (60 + 140 * np.exp(-x * 35)) * x) * env(x, .002, .18)
    top = band(rng.standard_normal(len(x)), 800, 5000) * env(x, .0005, .015) * 1.5
    fx.put(t0, body + top, v)
def reverse_swell(t_end, d=.9, v=.35):
    x = tt(d); n = band(rng.standard_normal(len(x)), 2500, 12000) * (x / d) ** 3
    fx.put(t_end - d, n, v)
def whoosh(t0, d=.55, v=.3, lo=300, hi=3500, pan_from=-.5, pan_to=.5):
    x = tt(d); p = x / d
    n = band(rng.standard_normal(len(x)), lo, hi) * np.sin(np.pi * p) ** 2
    i0 = int(t0 * SR); m = min(len(n), N - i0)
    if m <= 0: return
    pans = np.linspace(pan_from, pan_to, len(n))[:m]
    fx.L[i0:i0 + m] += n[:m] * v * np.sqrt(.5 * (1 - pans)); fx.R[i0:i0 + m] += n[:m] * v * np.sqrt(.5 * (1 + pans))
def pop(t0, f=900, v=.4, pan=0):
    x = tt(.16); sw = f * (1 + 1.2 * np.exp(-x * 50))
    fx.put(t0, np.sin(2 * np.pi * np.cumsum(sw) / SR) * env(x, .002, .045), v, pan)
def tick(t0, f=2400, v=.25, pan=0):
    x = tt(.06); fx.put(t0, np.sin(2 * np.pi * f * x) * env(x, .0005, .012), v, pan)
def bell(t0, f=1568, v=.3, pan=0, d=1.4):
    x = tt(d); s = sum(a * np.sin(2 * np.pi * f * m * x) * np.exp(-x * k) for m, a, k in ((1, 1, 3), (2.01, .35, 5), (3.02, .18, 7), (4.1, .08, 9)))
    fx.put(t0, s * np.clip(x / .002, 0, 1), v, pan)
def lock_snap(t0, v=.6):
    x = tt(.05)
    for dt, f in ((0, 3200), (.045, 4200)):
        fx.put(t0 + dt, (band(rng.standard_normal(len(x)), 2000, 9000) * 1.6 + np.sin(2 * np.pi * f * x) * .5) * env(x, .0003, .008), v)
    x2 = tt(.2); fx.put(t0, np.sin(2 * np.pi * (220 * np.exp(-x2 * 20) + 80) * x2) * env(x2, .001, .04), v * .5)
def soft_impact(t0, v=.6):
    x = tt(1.6); fx.put(t0, np.sin(2 * np.pi * (42 + 50 * np.exp(-x * 7)) * x) * env(x, .004, .45) + band(rng.standard_normal(len(x)), 200, 1800) * env(x, .002, .08) * .4, v)
def swish(t0, d=.25, v=.22):
    x = tt(d); fx.put(t0, band(rng.standard_normal(len(x)), 3000, 11000) * np.sin(np.pi * x / d) ** 2, v, .2)

# ---- hook + pencil on paper
pop(.15, 560, .3); pop(1.9, 760, .3, .2)
for k in range(26):                                   # pencil scratches, timelapse rhythm
    t0 = .3 + k * .14 + rng.uniform(-.03, .03); x = tt(.12)
    fx.put(t0, band(rng.standard_normal(len(x)), 2500, 9000) * env(x, .01, .05) * (0.6 + 0.4 * rng.random()), .10, rng.uniform(-.3, .3))
# ---- dive into the drawn phone
whoosh(4.1, .95, .30, 200, 5000, -.4, .4)
soft_impact(5.0, .6); bell(5.05, 2093, .14)
# ---- scan: paper turns into screen
x = tt(1.4); fx.put(5.1, np.sin(2*np.pi*np.cumsum(600 + 1800*(x/1.4)**1.5)/SR) * np.sin(np.pi*x/1.4) * .5, .14)
for k in range(12): tick(5.15 + k * .11, 2400 + k * 120, .12, (-1) ** k * .35)
# ---- circle opens into the cake
whoosh(7.25, 1.1, .26, 200, 3000, .3, -.3); soft_impact(7.45, .45); pop(8.45, 520, .3)
# ---- menu slide, taps, order
whoosh(10.85, .9, .24, 300, 3500, 0, 0)
for i in range(3): swish(11.35 + i * .15, .25, .12)
pop(12.05, 900, .34, .4); pop(12.35, 980, .34, .4)
pop(12.62, 700, .34); bell(12.7, 1318.5, .14)
# ---- end
whoosh(13.75, .6, .24, 250, 3000, .5, -.5); bell(14.0, 2093, .16, 0, 2.0); pop(14.15, 600, .28); pop(14.4, 760, .26)
FX = np.stack([fx.L, fx.R], 1)
FX[:, 0] = reverb(FX[:, 0], 1.6, 3.5, .18, 1); FX[:, 1] = reverb(FX[:, 1], 1.6, 3.5, .18, 2)

# ======================= MUSIC =======================
BPM = 92; BEAT = 60 / BPM; BAR = BEAT * 4
def hz(n):
    names = {'C': -9, 'C#': -8, 'Db': -8, 'D': -7, 'Eb': -6, 'E': -5, 'F': -4, 'F#': -3, 'G': -2, 'G#': -1, 'Ab': -1, 'A': 0, 'Bb': 1, 'B': 2}
    return 440 * 2 ** ((names[n[:-1]] + 12 * (int(n[-1]) - 4)) / 12)
prog = [(['Eb3', 'G3', 'Bb3', 'D4'], 'Eb2'), (['C3', 'Eb3', 'G3', 'Bb3'], 'C2'), (['Ab2', 'C3', 'Eb3', 'G3'], 'Ab1'), (['Bb2', 'D3', 'F3', 'Ab3'], 'Bb1')]
mu = Bus(); keys = Bus(); drums = Bus()
GRID0 = S[1]                      # beat grid starts on scene 2 (the drop)
def chord_at(time):
    if time < GRID0: return prog[0]
    return prog[int((time - GRID0) // BAR) % 4]
# pad: whole timeline, filtered harder in intro and after the press until the drop
def pad_note(f, a, b, harm, v):
    x = t[int(a * SR):int(b * SR)] - a; d = b - a
    e = np.clip(x / .6, 0, 1) * np.clip((d - x) / .5, 0, 1)
    s = sum(np.sin(2 * np.pi * k * f * (1 + det) * x + k * ph) / k for k in range(1, harm + 1) for det, ph in ((-.004, .2), (.004, 1.3))) / 2
    return s * e * v
def put_pad(a, b, notes, harm, v):
    for n in notes:
        s = pad_note(hz(n), a, b, harm, v / len(notes)); mu.put(a, s, 1, rng.uniform(-.3, .3))
put_pad(0, PRESS + .1, prog[0][0], 3, .16)
put_pad(PRESS, GRID0 + .1, ['A2', 'E3', 'B3'], 2, .10)                 # suspended, held breath
bars = int((DUR - GRID0) / BAR) + 1
for b in range(bars):
    a = GRID0 + b * BAR; e = min(a + BAR + .2, DUR)
    notes, _ = prog[b % 4]
    put_pad(a, e, notes, 4 if a < S[3] else 3, .15)
# electric piano: chord stabs on beats 1 and 2.5, bell-like
def ep(f, v):
    x = tt(1.6)
    s = (np.sin(2 * np.pi * f * x) + .45 * np.sin(2 * np.pi * 2 * f * x) * np.exp(-x * 6) + .15 * np.sin(2 * np.pi * 7 * f * x) * np.exp(-x * 20))
    return s * env(x, .003, .55) * (1 + .15 * np.sin(2 * np.pi * 5 * x)) * v
for b in range(bars):
    a = GRID0 + b * BAR
    if a >= DUR - .5: break
    notes, _ = prog[b % 4]
    for off in (0, BEAT * 1.5, BEAT * 3):
        for j, n in enumerate(notes): keys.put(a + off + j * .008, ep(hz(n) * 2, .06), 1, -.3 + j * .2)
# intro keys (before press): sparse arpeggio
for i, n in enumerate(['D5', 'F5', 'A5', 'C6']): keys.put(.1 + i * .28, ep(hz(n), .07), 1, -.3 + i * .2)
# melody motif over steps (pluck), simple and singable
motif = ['G5', None, 'Bb5', 'C6', 'Bb5', None, 'G5', 'F5']
def pluck(f, v):
    x = tt(.7); return (np.sin(2 * np.pi * f * x) + .3 * np.sin(2 * np.pi * 2 * f * x)) * env(x, .002, .18) * v
for b in range(1, bars):
    a = GRID0 + b * BAR
    if a > S[3] - .3: break
    for i, n in enumerate(motif):
        if n: keys.put(a + i * BEAT / 2, pluck(hz(n), .05), 1, .35)
# bass
for b in range(bars):
    a = GRID0 + b * BAR; _, bn = prog[b % 4]; f = hz(bn)
    for i in range(8):
        s0 = a + i * BEAT / 2
        if s0 >= DUR - .3: break
        x = tt(BEAT / 2)
        mu.put(s0, (np.sin(2 * np.pi * f * x) + .25 * np.sin(2 * np.pi * 2 * f * x)) * env(x, .004, .18) * (1 if i % 2 == 0 else .7), .32)
# drums (from the drop to the end card)
kick_times = []
for b in range(bars):
    a = GRID0 + b * BAR
    for i in range(4):
        k0 = a + i * BEAT
        if k0 >= S[3] + BAR: break
        if R - .55 <= k0 < R: continue
        x = tt(.35); drums.put(k0, np.sin(2 * np.pi * (48 + 110 * np.exp(-x * 32)) * x) * env(x, .002, .13), .55); kick_times.append(k0)
        if i in (1, 3):   # snap
            xs = tt(.18); sn = band(rng.standard_normal(len(xs)), 1200, 6000) * env(xs, .0008, .035)
            drums.put(k0 + .004, sn, .28, .15)
        for j in range(4):  # shaker 16ths
            xh = tt(.05); sh = band(rng.standard_normal(len(xh)), 6000, 14000) * env(xh, .004, .015)
            drums.put(k0 + j * BEAT / 4, sh, .05 if j % 2 else .03, -.3)
# sidechain pump on pad/bass/keys from kicks
pump = np.ones(N)
for k0 in kick_times:
    i0 = int(k0 * SR); n = min(int(BEAT * SR), N - i0)
    if n > 0: pump[i0:i0 + n] = np.minimum(pump[i0:i0 + n], 1 - .45 * np.exp(-np.arange(n) / SR * 9))
for bus in (mu, keys):
    bus.L *= pump; bus.R *= pump
KL = reverb(keys.L, 2.2, 2.6, .3, 3); KR = reverb(keys.R, 2.2, 2.6, .3, 4)
DL = reverb(drums.L, 1.0, 5, .12, 5); DR = reverb(drums.R, 1.0, 5, .12, 6)
M = np.stack([mu.L + KL + DL, mu.R + KR + DR], 1)
# riser into the press, then a gap until the drop
x = tt(1.1); riser = np.sin(2 * np.pi * np.cumsum(220 + 900 * (x / 1.1) ** 2) / SR) * (x / 1.1) ** 2 * .05
i0 = int((S[1] - 1.1) * SR); M[i0:i0 + len(x), 0] += riser; M[i0:i0 + len(x), 1] += riser
fade = np.clip(t / .25, 0, 1) * np.clip((DUR - t) / 2.0, 0, 1)
M *= fade[:, None]
M /= np.abs(M).max() + 1e-9
FX /= np.abs(FX).max() + 1e-9

mix = FX * .80 + M * .55
mix *= .89 / (np.abs(mix).max() + 1e-9)
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(mix, -1, 1) * 32767).astype('<i2').tobytes())
print('ok', DUR)
