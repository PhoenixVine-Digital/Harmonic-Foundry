"""Makes packaging/icon.ico, the icon of the Windows program: a purple sheet with an eighth note in paper and ink colours (the look of the game's panels).

    python tools/make_icon.py
"""
import os
from PIL import Image, ImageDraw

PAPER = (246, 241, 227, 255)
INK = (39, 29, 52, 255)
PURPLE = (124, 86, 192, 255)
LAVENDER = (213, 197, 242, 255)


def draw(size):
    s = size * 4
    img = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    pad = s * 0.06
    d.rounded_rectangle((pad + s * 0.02, pad + s * 0.02, s - pad + s * 0.02, s - pad + s * 0.02), radius=s * 0.2, fill=(39, 29, 52, 90))
    d.rounded_rectangle((pad, pad, s - pad, s - pad), radius=s * 0.2, fill=PURPLE, outline=INK, width=int(s * 0.035))
    # a paper circle with the note on it
    cx, cy, r = s * 0.5, s * 0.5, s * 0.30
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=PAPER, outline=INK, width=int(s * 0.03))
    head_w, head_h = s * 0.15, s * 0.11
    hx, hy = s * 0.43, s * 0.62
    d.ellipse((hx - head_w / 2, hy - head_h / 2, hx + head_w / 2, hy + head_h / 2), fill=INK)
    stem_x = hx + head_w / 2 - s * 0.015
    d.rectangle((stem_x - s * 0.018, s * 0.30, stem_x + s * 0.018, hy), fill=INK)
    d.polygon([(stem_x + s * 0.018, s * 0.30), (stem_x + s * 0.17, s * 0.42), (stem_x + s * 0.14, s * 0.52), (stem_x + s * 0.018, s * 0.43)], fill=INK)
    return img.resize((size, size), Image.LANCZOS)


here = os.path.dirname(os.path.abspath(__file__))
out_dir = os.path.join(here, '..', 'packaging')
os.makedirs(out_dir, exist_ok=True)
sizes = [16, 24, 32, 48, 64, 128, 256]
images = [draw(n) for n in sizes]
images[-1].save(os.path.join(out_dir, 'icon.ico'), format='ICO', sizes=[(n, n) for n in sizes], append_images=images[:-1])
images[-1].save(os.path.join(out_dir, 'icon.png'))
print('wrote', os.path.normpath(os.path.join(out_dir, 'icon.ico')))
