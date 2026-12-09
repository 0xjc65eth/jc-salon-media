"""Trilha original (sem direitos de terceiros): house suave e festivo, 112 BPM.
Uso: python3 make_music.py <duracao_s> <saida.wav> [seed]"""
import sys
import wave

import numpy as np

SR = 44100
dur = float(sys.argv[1])
out = sys.argv[2]
seed = int(sys.argv[3]) if len(sys.argv) > 3 else 0
rng = np.random.default_rng(seed)

BPM = 112
beat = 60 / BPM
n = int(SR * (dur + 2))  # cauda extra para o reverb; corta no fim
mix = np.zeros((n, 2), dtype=np.float64)
t_all = np.arange(n) / SR


def add(sig, start, pan=0.0, gain=1.0):
    i = int(start * SR)
    if i >= n:
        return
    sig = sig[: n - i] * gain
    l, r = np.sqrt(0.5 * (1 - pan)), np.sqrt(0.5 * (1 + pan))
    mix[i:i + len(sig), 0] += sig * l
    mix[i:i + len(sig), 1] += sig * r


def env(length, a=0.005, d=0.2, s=0.0, rel=0.05):
    N = int(length * SR)
    e = np.ones(N) * s
    A, D = int(a * SR), int(d * SR)
    e[:A] = np.linspace(0, 1, A)
    e[A:A + D] = np.linspace(1, s, min(D, N - A))[: max(0, min(D, N - A))]
    R = int(rel * SR)
    if R and N > R:
        e[-R:] *= np.linspace(1, 0, R)
    return e


def mtof(m):
    return 440 * 2 ** ((m - 69) / 12)


# --- bateria ---
def kick():
    L = 0.35
    tt = np.arange(int(L * SR)) / SR
    f = 50 + 90 * np.exp(-tt * 35)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 9)


def hat(L=0.06):
    s = rng.standard_normal(int(L * SR))
    s = np.diff(s, prepend=0)  # passa-alta simples
    return s * np.exp(-np.arange(len(s)) / SR * 60) * 0.35


def clap():
    s = rng.standard_normal(int(0.18 * SR))
    s = np.diff(s, prepend=0)
    e = np.exp(-np.arange(len(s)) / SR * 22)
    return s * e * 0.5


def shaker():  # "sino de trenó" leve
    s = rng.standard_normal(int(0.05 * SR))
    s = np.diff(np.diff(s, prepend=0), prepend=0)
    return s * np.exp(-np.arange(len(s)) / SR * 80) * 0.12


# --- harmonia: Fmaj7 - Em7 - Dm7 - Cmaj7/G (4 tempos cada) ---
CHORDS = [[53, 57, 60, 64], [52, 55, 59, 62], [50, 53, 57, 60], [48, 52, 55, 59]]
BASS = [41, 40, 38, 43]


def pad(notes, L):
    N = int(L * SR)
    tt = np.arange(N) / SR
    s = np.zeros(N)
    for m in notes:
        for det in (-0.08, 0.08):
            f = mtof(m + 12) * (1 + det / 100)
            s += np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(4 * np.pi * f * tt)
    e = np.minimum(1, tt / 0.25) * np.minimum(1, (L - tt) / 0.2)
    return s * e * 0.035


def bass(m, L):
    N = int(L * SR)
    tt = np.arange(N) / SR
    f = mtof(m)
    s = np.sin(2 * np.pi * f * tt) + 0.25 * np.sin(4 * np.pi * f * tt)
    return s * env(L, 0.005, L * 0.8, 0.3, 0.03) * 0.35


def bell(m, L=0.9):
    N = int(L * SR)
    tt = np.arange(N) / SR
    f = mtof(m)
    s = (np.sin(2 * np.pi * f * tt) + 0.5 * np.sin(2 * np.pi * f * 2.76 * tt)
         + 0.25 * np.sin(2 * np.pi * f * 5.4 * tt))
    return s * np.exp(-tt * 5) * 0.09


bars = int(np.ceil(dur / (4 * beat)))
for b in range(bars):
    t0 = b * 4 * beat
    ci = b % 4
    add(pad(CHORDS[ci], 4 * beat), t0)
    intro = b == 0
    for k in range(4):
        tb = t0 + k * beat
        if not intro or k >= 2:
            add(kick(), tb, gain=0.9)
        add(hat(), tb + beat / 2, pan=0.3)
        if k in (1, 3) and not intro:
            add(clap(), tb, pan=-0.1, gain=0.8)
        for s16 in range(4):
            add(shaker(), tb + s16 * beat / 4, pan=-0.4)
        # baixo sincopado
        if not intro:
            add(bass(BASS[ci], beat * 0.45), tb + beat / 2)
    # arpejo de sinos (melodia), variação por seed
    pattern = rng.permutation([0, 1, 2, 3, 2, 1, 3, 0])
    for j, p in enumerate(pattern):
        add(bell(CHORDS[ci][p] + 24), t0 + j * beat / 2, pan=0.35 * (1 if j % 2 else -1))

# reverb simples (atrasos com realimentação)
wet = np.zeros_like(mix)
for d_ms, g in ((37, 0.35), (53, 0.3), (71, 0.25), (97, 0.2), (131, 0.15)):
    d = int(SR * d_ms / 1000)
    wet[d:] += mix[:-d] * g
mix = mix + wet * 0.6

mix = mix[: int(dur * SR)]
# fade de entrada curto e de saída de 1,5 s
fi, fo = int(0.05 * SR), int(1.5 * SR)
mix[:fi] *= np.linspace(0, 1, fi)[:, None]
mix[-fo:] *= np.linspace(1, 0, fo)[:, None]
mix = np.tanh(mix * 1.2)  # leve saturação
mix /= np.max(np.abs(mix)) + 1e-9
mix *= 0.89  # ~ -1 dBFS
pcm = (mix * 32767).astype(np.int16)
with wave.open(out, "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes(pcm.tobytes())
print("ok", out)
