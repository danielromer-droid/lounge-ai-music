#!/usr/bin/env python3
"""
Free AI-style lounge music generator (procedural, 100% open source).

Only needs numpy (and ffmpeg if you want MP3). Every run with a new seed
composes a different track: jazzy chord progression, Rhodes-style electric
piano, warm pad, sub bass, swung soft drums and an improvised melody.

Usage:
    python lounge_generator.py --seed 7 --bpm 86 --bars 48 --out lounge.wav
"""
import argparse
import wave

import numpy as np

SR = 44100


# ---------------------------------------------------------------- helpers
def midi_hz(n):
    return 440.0 * 2 ** ((n - 69) / 12)


def env_adsr(n, a, d, s, r, sr=SR):
    a, d, r = int(a * sr), int(d * sr), int(r * sr)
    sus = max(n - a - d - r, 0)
    e = np.concatenate([
        np.linspace(0, 1, max(a, 1)),
        np.linspace(1, s, max(d, 1)),
        np.full(sus, s),
        np.linspace(s, 0, max(r, 1)),
    ])
    return e[:n] if len(e) >= n else np.pad(e, (0, n - len(e)))


def lowpass(x, cutoff):
    """Simple one-pole low-pass (vectorised via FFT for speed)."""
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 / np.sqrt(1 + (f / cutoff) ** 4)
    return np.fft.irfft(X, len(x))


def add(buf, sig, start):
    start = int(start)
    if start >= len(buf):
        return
    end = min(start + len(sig), len(buf))
    buf[start:end] += sig[: end - start]


# ---------------------------------------------------------------- instruments
def rhodes(freq, dur, vel=0.6):
    n = int(dur * SR)
    t = np.arange(n) / SR
    mod_env = np.exp(-t * 6)
    mod = np.sin(2 * np.pi * freq * 14 * t) * 0.6 * mod_env  # bell "tine"
    car = np.sin(2 * np.pi * freq * t + 1.2 * np.sin(2 * np.pi * freq * t) * np.exp(-t * 2) + mod)
    tremolo = 1 + 0.12 * np.sin(2 * np.pi * 4.5 * t)
    return car * env_adsr(n, 0.005, 0.8, 0.35, 0.4) * vel * tremolo


def pad(freq, dur, vel=0.25):
    n = int(dur * SR)
    t = np.arange(n) / SR
    sig = sum(np.sin(2 * np.pi * freq * (1 + d) * t + p)
              for d, p in [(-0.004, 0), (0.0, 1.3), (0.005, 2.1)])
    sig += 0.3 * np.sin(2 * np.pi * freq * 2 * t)
    return sig / 3 * env_adsr(n, 1.2, 0.5, 0.8, 1.5) * vel


def bass(freq, dur, vel=0.8):
    n = int(dur * SR)
    t = np.arange(n) / SR
    sig = np.sin(2 * np.pi * freq * t) + 0.25 * np.sin(2 * np.pi * freq * 2 * t)
    return np.tanh(sig * 1.4) * env_adsr(n, 0.01, 0.3, 0.6, 0.15) * vel


def kick():
    n = int(0.5 * SR)
    t = np.arange(n) / SR
    f = 50 + 90 * np.exp(-t * 30)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7) * 0.9


def rim(rng):
    n = int(0.08 * SR)
    t = np.arange(n) / SR
    s = np.sin(2 * np.pi * 1700 * t) * 0.5 + rng.normal(0, 0.3, n)
    return s * np.exp(-t * 60) * 0.35


def hat(rng, open_=False):
    n = int((0.25 if open_ else 0.06) * SR)
    t = np.arange(n) / SR
    noise = rng.normal(0, 1, n)
    noise = noise - lowpass(noise, 6000)  # high-pass
    return noise * np.exp(-t * (15 if open_ else 70)) * 0.12


def vinyl(rng, n):
    crackle = (rng.random(n) > 0.9995) * rng.normal(0, 0.5, n)
    hiss = lowpass(rng.normal(0, 0.004, n), 4000)
    return crackle * 0.15 + hiss


def reverb(x, rng, seconds=2.4, mix=0.28):
    n = int(seconds * SR)
    t = np.arange(n) / SR
    ir = rng.normal(0, 1, n) * np.exp(-t * 3.2)
    ir = lowpass(ir, 5000)
    ir /= np.sqrt(np.sum(ir ** 2))
    size = 1 << int(np.ceil(np.log2(len(x) + n)))
    wet = np.fft.irfft(np.fft.rfft(x, size) * np.fft.rfft(ir, size), size)[: len(x)]
    return x * (1 - mix) + wet * mix * 2


# ---------------------------------------------------------------- composition
PROGRESSIONS = [
    # (root midi, chord intervals) — lush 7/9 chords, typical lounge colours
    [(50, [0, 3, 7, 10, 14]), (55, [0, 4, 10, 14, 21]), (48, [0, 4, 7, 11, 14]), (57, [0, 3, 7, 10, 14])],
    [(53, [0, 4, 7, 11, 14]), (52, [0, 3, 7, 10, 14]), (50, [0, 3, 7, 10, 14]), (55, [0, 4, 10, 14, 17])],
    [(57, [0, 3, 7, 10, 14]), (50, [0, 3, 7, 10, 14]), (55, [0, 4, 10, 14, 21]), (48, [0, 4, 7, 11, 14])],
]
SCALE = [0, 2, 3, 5, 7, 9, 10]  # dorian colour over the key centre


def compose(seed, bpm, bars):
    rng = np.random.default_rng(seed)
    beat = 60 / bpm
    bar = beat * 4
    total = int((bars * bar + 4) * SR)
    L = {k: np.zeros(total) for k in ["keys", "pad", "bass", "drums", "lead"]}
    prog = PROGRESSIONS[rng.integers(len(PROGRESSIONS))]
    key = prog[0][0]
    swing = beat * 0.08

    # Song form: intro (no drums) / groove / breakdown / groove+lead / outro
    for b in range(bars):
        section = b / bars
        drums_on = 0.08 <= section < 0.9 and not (0.5 <= section < 0.58)
        lead_on = 0.25 <= section < 0.5 or 0.58 <= section < 0.88
        root, ivs = prog[b % len(prog)]
        t0 = b * bar

        # Pad: whole chord, whole bar
        for iv in ivs[:4]:
            add(L["pad"], pad(midi_hz(root + iv + 12), bar + 1.0), t0 * SR)

        # Rhodes comping: syncopated voicings
        comps = [[0, 1.5, 2.5], [0.5, 2, 3.5], [0, 2.5], [0, 1.5, 3]]
        for pos in comps[rng.integers(len(comps))]:
            dur = beat * rng.uniform(0.8, 1.6)
            vel = rng.uniform(0.15, 0.25)
            for iv in ivs[1:]:
                add(L["keys"], rhodes(midi_hz(root + iv + 12), dur, vel),
                    (t0 + pos * beat + rng.uniform(0, 0.015)) * SR)

        # Bass: root, fifth, walking approach to next chord
        nxt = prog[(b + 1) % len(prog)][0]
        line = [(0, root), (1.5, root + 7), (2.5, root + 12 if rng.random() < .5 else root + 10), (3.5, nxt + 1 if nxt < root else nxt - 1)]
        for pos, note in line:
            add(L["bass"], bass(midi_hz(note - 24), beat * 0.9), (t0 + pos * beat) * SR)

        # Drums: laid-back swung groove
        if drums_on:
            for k in [0, 2.5]:
                add(L["drums"], kick(), (t0 + k * beat) * SR)
            for r in [1, 3]:
                add(L["drums"], rim(rng), (t0 + r * beat + 0.01) * SR)
            for i in range(8):
                off = swing if i % 2 else 0
                add(L["drums"], hat(rng, open_=(i == 7 and b % 4 == 3)) * rng.uniform(0.6, 1.0),
                    (t0 + i * beat / 2 + off) * SR)

        # Lead: a lazy improvised melody from chord tones + dorian scale
        if lead_on:
            pos = rng.uniform(0, 0.5)
            prev = key + 24 + 7
            while pos < 4:
                if rng.random() < 0.6:
                    choices = [root + iv + 24 for iv in ivs] + [key + 24 + s for s in SCALE]
                    choices = sorted(choices, key=lambda c: abs(c - prev))[:5]
                    note = int(rng.choice(choices))
                    dur = beat * rng.choice([0.5, 1, 1.5, 2])
                    add(L["lead"], rhodes(midi_hz(note), dur * 1.4, 0.32), (t0 + pos * beat) * SR)
                    prev = note
                    pos += dur / beat
                else:
                    pos += 0.5

    # ---- mix
    mix_l = np.zeros(total)
    mix_r = np.zeros(total)
    pans = {"keys": -0.3, "pad": 0.0, "bass": 0.0, "drums": 0.1, "lead": 0.35}
    gains = {"keys": 0.5, "pad": 0.35, "bass": 0.55, "drums": 0.6, "lead": 0.45}
    for name, sig in L.items():
        if name in ("keys", "pad", "lead"):
            sig = reverb(sig, rng, mix=0.35 if name != "keys" else 0.25)
        if name == "keys":
            sig = lowpass(sig, 3500)
        g, p = gains[name], pans[name]
        mix_l += sig * g * (1 - p)
        mix_r += sig * g * (1 + p)

    hiss = vinyl(rng, total)
    mix_l += hiss
    mix_r += np.roll(hiss, 37)

    stereo = np.stack([mix_l, mix_r], axis=1)
    fade = int(4 * SR)
    stereo[-fade:] *= np.linspace(1, 0, fade)[:, None]
    stereo[: int(0.5 * SR)] *= np.linspace(0, 1, int(0.5 * SR))[:, None]
    stereo = np.tanh(stereo / np.max(np.abs(stereo)) * 1.3) * 0.89  # gentle glue
    return stereo


def save_wav(path, stereo):
    data = (np.clip(stereo, -1, 1) * 32767).astype("<i2")
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(data.tobytes())


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Procedural lounge music generator")
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--bpm", type=float, default=86)
    ap.add_argument("--bars", type=int, default=48)
    ap.add_argument("--out", default="lounge.wav")
    a = ap.parse_args()
    save_wav(a.out, compose(a.seed, a.bpm, a.bars))
    print(f"Wrote {a.out}")
