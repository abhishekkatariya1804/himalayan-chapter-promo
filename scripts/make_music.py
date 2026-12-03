"""Original background music for reels: gentle acoustic fingerpicking (Karplus-Strong guitar),
warm pad, soft kick/shaker and a sparse bell melody, in D major at 80 bpm. Everything is synthesised
here, so it is copyright-free.

Usage: python3 scripts/make_music.py <seconds> <out.wav> [--drums-from S] [--drums-to S]
"""
import sys, wave, numpy as np

SR = 44100
args = sys.argv[1:]
DUR = float(args[0]) if args else 44.0
OUT = args[1] if len(args) > 1 else 'out/music.wav'
def opt(name, default):
    return float(args[args.index(name) + 1]) if name in args else default
DR_FROM, DR_TO = opt('--drums-from', 9.0), opt('--drums-to', 39.0)

rng = np.random.default_rng(7)
BPM = 80; BEAT = 60 / BPM; BAR = 4 * BEAT; EIGHTH = BEAT / 2
N = int(SR * (DUR + 3))
L = np.zeros(N); R = np.zeros(N)

def midi(m): return 440 * 2 ** ((m - 69) / 12)

def add(sig, t, gain=1.0, pan=0.0):
    i = int(t * SR)
    if i >= N: return
    sig = sig[:N - i] * gain
    L[i:i + len(sig)] += sig * np.sqrt((1 - pan) / 2) * 1.414
    R[i:i + len(sig)] += sig * np.sqrt((1 + pan) / 2) * 1.414

def pluck(freq, dur=2.2, bright=0.5):
    n = int(SR * dur); p = max(2, int(SR / freq))
    buf = rng.uniform(-1, 1, p)
    # soften the attack (a thumb, not a pick)
    for _ in range(int(3 - 2 * bright)):
        buf = 0.5 * (buf + np.roll(buf, 1))
    out = np.zeros(n); decay = 0.996
    for k in range(0, n, p):
        seg = buf[:min(p, n - k)]
        out[k:k + len(seg)] = seg
        buf = decay * 0.5 * (buf + np.roll(buf, 1))
    env = np.minimum(1, np.arange(n) / (0.004 * SR))
    return out * env

def pad(freqs, dur):
    n = int(SR * dur); t = np.arange(n) / SR
    s = sum(np.sin(2*np.pi*f*t) + 0.35*np.sin(2*np.pi*2*f*t + 0.3) + 0.12*np.sin(2*np.pi*3*f*t) for f in freqs)
    s *= 1 + 0.15 * np.sin(2*np.pi*0.25*t)
    a = int(0.9 * SR); r = int(1.2 * SR)
    env = np.ones(n); env[:a] = np.linspace(0, 1, a); env[-r:] = np.linspace(1, 0, r)
    return s * env / len(freqs)

def bell(freq, dur=2.5):
    n = int(SR * dur); t = np.arange(n) / SR
    s = np.sin(2*np.pi*freq*t) + 0.4*np.sin(2*np.pi*2*freq*t)*np.exp(-t*6) + 0.15*np.sin(2*np.pi*3.01*freq*t)*np.exp(-t*9)
    return s * np.exp(-t * 2.2) * np.minimum(1, t / 0.003)

def kick():
    n = int(SR * 0.35); t = np.arange(n) / SR
    f = 50 + 70 * np.exp(-t * 30)
    return np.sin(2*np.pi*np.cumsum(f)/SR) * np.exp(-t * 11)

def shaker():
    n = int(SR * 0.09); t = np.arange(n) / SR
    x = rng.uniform(-1, 1, n); x = x - np.concatenate([[0], x[:-1]])  # crude high-pass
    return x * np.exp(-t * 55) * np.minimum(1, t / 0.01)

# D - A/C# - Bm - G   (bass, chord tones for the picking pattern)
CHORDS = [
    (50, [57, 62, 66, 69]),   # D
    (49, [57, 61, 64, 69]),   # A/C#
    (47, [54, 59, 62, 66]),   # Bm
    (43, [55, 59, 62, 67]),   # G
]
PATTERN = [0, 2, 1, 3, 2, 1, 3, 2]   # indices into chord tones (Travis-style, bass on 1 & 3)
MELODY = [  # (bar offset in eighths, midi) per 4-bar cycle, sparse
    (0, 78), (3, 76), (6, 74), (8, 73), (11, 76), (16, 74), (19, 71), (22, 73), (24, 74), (27, 71), (30, 69)]

LASTBAR = int((DUR - 2.5) // BAR)    # final D-major strum lands here and rings out
for b in range(LASTBAR + 1):
    t0 = b * BAR
    last = b == LASTBAR
    bass, tones = CHORDS[0] if last else CHORDS[b % 4]
    # guitar
    add(pluck(midi(bass), 2.8, 0.2), t0, 0.55, -0.1)
    add(pluck(midi(bass), 2.2, 0.2), t0 + 2 * BEAT, 0.4, -0.1)
    if not last:
        for k, idx in enumerate(PATTERN):
            sw = 0.012 if k % 2 else 0   # tiny human swing
            add(pluck(midi(tones[idx]), 1.8, 0.5), t0 + k * EIGHTH + sw, 0.32 + 0.06 * (k % 2 == 0), 0.15)
    else:
        for k, m in enumerate(tones):   # final strum
            add(pluck(midi(m), 4.0, 0.4), t0 + k * 0.035, 0.35, 0.1)
    # pad
    add(pad([midi(m - 12) for m in tones[:3]], (DUR - t0) if last else BAR + 1.2), t0, 0.10)
    # drums
    if DR_FROM <= t0 + 0.01 and t0 < DR_TO:
        for beat in range(4):
            if beat in (0, 2): add(kick(), t0 + beat * BEAT, 0.55)
        for k in range(8):
            add(shaker(), t0 + k * EIGHTH + (0.015 if k % 2 else 0), 0.10 + 0.05 * (k % 2), 0.3)
    # melody from bar 4 up to the end card
    if 4 <= b and t0 < DR_TO and b % 4 == 0:
        for off, m in MELODY:
            add(bell(midi(m)), t0 + off * EIGHTH, 0.10, -0.25)

# simple reverb: convolve with a decaying-noise impulse response (FFT)
def reverb(x, secs=1.8, mix=0.22):
    n = int(SR * secs); t = np.arange(n) / SR
    ir = rng.uniform(-1, 1, n) * np.exp(-t * 3.2); ir[0] = 0
    m = 1 << int(np.ceil(np.log2(len(x) + n)))
    wet = np.fft.irfft(np.fft.rfft(x, m) * np.fft.rfft(ir, m), m)[:len(x)]
    wet /= np.max(np.abs(wet)) + 1e-9
    return x / (np.max(np.abs(x)) + 1e-9) * (1 - mix) + wet * mix
L, R = reverb(L), reverb(R)

n = int(DUR * SR); L, R = L[:n], R[:n]
fi, fo = int(0.8 * SR), int(3.0 * SR)
for ch in (L, R):
    ch[:fi] *= np.linspace(0, 1, fi); ch[-fo:] *= np.linspace(1, 0, fo) ** 1.5
peak = max(np.abs(L).max(), np.abs(R).max())
st = (np.stack([L, R], 1) / peak * 0.89 * 32767).astype(np.int16)
with wave.open(OUT, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes())
print('wrote', OUT, DUR, 's')
