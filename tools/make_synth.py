#!/usr/bin/env python3
"""Generates the synth voices into ../assets: synth_0_<n>.wav (saw), synth_1_<n>.wav (square), synth_2_<n>.wav (triangle) for the eight notes of C major.
Additive synthesis with a soft attack and release. Standard library only."""
import math, os, struct, wave
RATE = 22050
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets')
SCALE = [0, 2, 4, 5, 7, 9, 11, 12]
def tone(freq, kind, seconds=1.1):
    n = int(seconds * RATE)
    harmonics = []
    k = 1
    while freq * k < 6000:
        if kind == 0: harmonics.append((k, 1.0 / k))
        elif kind == 1 and k % 2 == 1: harmonics.append((k, 1.0 / k))
        elif kind == 2 and k % 2 == 1: harmonics.append((k, (1.0 if (k // 2) % 2 == 0 else -1.0) / (k * k)))
        k += 1
    out = []
    for i in range(n):
        t = i / RATE
        s = sum(a * math.sin(2 * math.pi * freq * h * t) for h, a in harmonics)
        env = min(1.0, t / 0.015) * math.exp(-t * 2.2) * min(1.0, (seconds - t) / 0.08)
        out.append(s * env)
    peak = max(1e-9, max(abs(v) for v in out))
    return [v * 0.7 / peak for v in out]
for w in range(3):
    for i, semi in enumerate(SCALE):
        samples = tone(261.63 * 2 ** (semi / 12), w)
        with wave.open(os.path.join(OUT, f'synth_{w}_{i}.wav'), 'wb') as f:
            f.setnchannels(1); f.setsampwidth(2); f.setframerate(RATE)
            f.writeframes(b''.join(struct.pack('<h', int(max(-1, min(1, v)) * 32767)) for v in samples))
