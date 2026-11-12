#!/usr/bin/env python3
"""Generates the mining sounds into ../assets: chip.wav (a short tick while digging) and break.wav (a block coming apart). Standard library only."""
import math, os, random, struct, wave
RATE = 22050
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets')
def write(name, samples):
    with wave.open(os.path.join(OUT, name), 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE)
        w.writeframes(b''.join(struct.pack('<h', int(max(-1.0, min(1.0, s)) * 32767)) for s in samples))
rnd = random.Random(7)
def burst(seconds, freq, noise, decay):
    out = []
    lp = 0.0
    for i in range(int(seconds * RATE)):
        t = i / RATE
        n = rnd.uniform(-1, 1)
        lp += 0.35 * (n - lp)
        out.append((noise * lp + (1 - noise) * math.sin(2 * math.pi * freq * t)) * math.exp(-t * decay) * 0.7)
    return out
write('chip.wav', burst(0.09, 190, 0.7, 45))
write('break.wav', burst(0.3, 110, 0.6, 14))
