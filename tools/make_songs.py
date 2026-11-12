#!/usr/bin/env python3
"""MIDI for the MIDI player machine. Writes two example songs into ../assets/midi, then reads EVERY .mid file in that folder and writes ../assets/songs.json,
the list of songs the game offers (drop your own .mid files in assets/midi and run this again):

    python tools/make_songs.py

Each song becomes steps of one eighth note; a step holds the notes sounding at its start, folded onto the eight notes of the game's C major scale (the
nearest scale note of the pitch class; a high C stays high). Standard library only."""
import json, os, struct

HERE = os.path.dirname(os.path.abspath(__file__))
MIDI = os.path.join(HERE, '..', 'assets', 'midi')
MAJOR = [0, 2, 4, 5, 7, 9, 11]


def vlq(n):
    out = [n & 0x7f]
    n >>= 7
    while n:
        out.append((n & 0x7f) | 0x80)
        n >>= 7
    return bytes(reversed(out))


def write_mid(path, notes, division=480):
    """notes: (start in quarters, length in quarters, pitch)"""
    events = []
    for start, length, pitch in notes:
        events.append((int(start * division), 1, pitch))
        events.append((int((start + length) * division), 0, pitch))
    events.sort()
    data = b''
    now = 0
    for t, on, pitch in events:
        data += vlq(t - now) + bytes([0x90 if on else 0x80, pitch, 80 if on else 0])
        now = t
    data += b'\x00\xff\x2f\x00'
    with open(path, 'wb') as f:
        f.write(b'MThd' + struct.pack('>IHHH', 6, 0, 1, division) + b'MTrk' + struct.pack('>I', len(data)) + data)


def read_mid(path):
    b = open(path, 'rb').read()
    division = struct.unpack('>H', b[12:14])[0]
    ntrks = struct.unpack('>H', b[10:12])[0]
    pos = 14
    notes = []
    for _ in range(ntrks):
        if b[pos:pos + 4] != b'MTrk':
            break
        size = struct.unpack('>I', b[pos + 4:pos + 8])[0]
        p, end, t, status = pos + 8, pos + 8 + size, 0, 0
        while p < end:
            d = 0
            while True:
                c = b[p]; p += 1
                d = (d << 7) | (c & 0x7f)
                if not c & 0x80:
                    break
            t += d
            if b[p] & 0x80:
                status = b[p]; p += 1
            kind = status & 0xf0
            if status == 0xff:
                p += 1
                ln = 0
                while True:
                    c = b[p]; p += 1
                    ln = (ln << 7) | (c & 0x7f)
                    if not c & 0x80:
                        break
                p += ln
            elif status in (0xf0, 0xf7):
                ln = 0
                while True:
                    c = b[p]; p += 1
                    ln = (ln << 7) | (c & 0x7f)
                    if not c & 0x80:
                        break
                p += ln
            elif kind in (0xc0, 0xd0):
                p += 1
            else:
                a, v = b[p], b[p + 1]; p += 2
                if kind == 0x90 and v > 0:
                    notes.append((t, a))
        pos = end
    return division, notes


def degree(pitch):
    pc = pitch % 12
    best = min(range(7), key=lambda i: min(abs(MAJOR[i] - pc), 12 - abs(MAJOR[i] - pc)))
    if best == 0 and pitch >= 72:
        return 7
    return best


def convert(path):
    division, notes = read_mid(path)
    step = division / 2
    steps = {}
    for t, pitch in notes:
        k = int(round(t / step))
        steps[k] = steps.get(k, 0) | (1 << degree(pitch))
    n = min(256, (max(steps) + 1) if steps else 0)
    return [steps.get(i, 0) for i in range(n)]


if __name__ == '__main__':
    os.makedirs(MIDI, exist_ok=True)
    ode = [64, 64, 65, 67, 67, 65, 64, 62, 60, 60, 62, 64]
    notes, t = [], 0.0
    for rep in range(2):
        for p in ode:
            notes.append((t, 1, p)); t += 1
        notes += [(t, 1.5, 64), (t + 1.5, 0.5, 62), (t + 2, 2, 62)] if rep == 0 else [(t, 1.5, 62), (t + 1.5, 0.5, 60), (t + 2, 2, 60)]
        t += 4
    write_mid(os.path.join(MIDI, 'Ode.mid'), notes)
    notes = []
    for bar, (chord, arp) in enumerate([((60, 64, 67), (60, 64, 67, 72)), ((65, 69, 72), (65, 69, 72, 69)), ((67, 71, 62), (67, 71, 74, 71)), ((60, 64, 67), (72, 67, 64, 60))]):
        for p in chord:
            notes.append((bar * 4, 3.5, p))
        for i in range(8):
            notes.append((bar * 4 + i * 0.5, 0.5, arp[i % 4] + 12 if i % 2 else arp[i % 4]))
    write_mid(os.path.join(MIDI, 'Pulse.mid'), notes)
    songs = []
    for name in sorted(os.listdir(MIDI)):
        if name.lower().endswith('.mid'):
            songs.append({'name': os.path.splitext(name)[0], 'steps': convert(os.path.join(MIDI, name))})
    with open(os.path.join(HERE, '..', 'assets', 'songs.json'), 'w') as f:
        json.dump({'songs': songs}, f)
    for s in songs:
        print(s['name'], len(s['steps']), 'steps')
