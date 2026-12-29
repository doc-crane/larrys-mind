"""Textures for MAP27, the dating show that taped over Larry's movie.

Three studio sets: a candlelight dinner, the parking lot at Busse Woods, and
a six bucket game like the ones Chicago kids skipped lunch for. The lettering,
clown-free tent and backdrops are drawn from scratch.

Run it with: python -I dateart.py   (needs NumPy and Pillow)
"""
from pathlib import Path
import sys
import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from surfaceart import noise, rgb
from bowlart import K, img, save, raised, glow
from santaart import text
from stratart import grime, neonword, bulbrow
from dinerart import steel
from airart import flat

INK, CREAM, RED, GOLD, CYAN, PINK, GREEN = '#12100f', '#f2ead6', '#d0281e', '#f0b030', '#58e6ff', '#ff4fae', '#3ad86a'


def heart(d, x, y, s, fill):
    t = np.linspace(0, 2 * np.pi, 80)
    d.polygon([(x + s * 16 * np.sin(q) ** 3 / 16, y - s * (13 * np.cos(q) - 5 * np.cos(2 * q) - 2 * np.cos(3 * q) - np.cos(4 * q)) / 16) for q in t], fill=fill)


def backdrops():
    w, h = 512 * K // 2, 256 * K // 2
    # Date 1: a painted restaurant. Arches, a bay at night, wine racks.
    n = noise(w, h, (6, 4), 3, 4)[..., None]; im = img(rgb('#7a3a1c') * (.75 + .5 * n)); d = ImageDraw.Draw(im)
    for i in range(4):
        x = 40 + i * 256; raised(im, (x - 14, 90, x + 190, h - 80), '#c8945a', 9); d.pieslice((x - 14, 20, x + 190, 220), 180, 360, fill='#c8945a')
        d.pieslice((x + 8, 44, x + 168, 204), 180, 360, fill='#1c2a5a'); d.rectangle((x + 8, 122, x + 168, h - 96), fill='#1c2a5a')
        d.ellipse((x + 96, 74, x + 136, 114), fill='#fff0c0'); d.rectangle((x + 8, 250, x + 168, h - 96), fill='#0e3a5a')
        for k in range(9): d.line((x + 84 + k * 3, 262 + k * 16, x + 146 - k * 3, 262 + k * 16), fill='#ffe6a0', width=3)
        d.polygon([(x + 8, 250), (x + 60, 206), (x + 100, 250)], fill='#0c1430')
        d.line((x + 88, 122, x + 88, h - 96), fill='#6a3a1c', width=7); raised(im, (x - 22, h - 96, x + 198, h - 78), '#8a4a20', 6)
        for k, c in enumerate(('#2a5a2a', '#7a1c1c', '#2a5a2a')): raised(im, (x + 200, 150 + k * 80, x + 230, 212 + k * 80), c, 7, 8)
    raised(im, (0, h - 60, w, h), '#4a2412', 7); save('GSDINR', grime(im, 4, .35).resize((w * 2, h * 2), Image.BICUBIC), .1)
    # Date 2: night woods over the lake, painted moon and all.
    yy = np.mgrid[:h, :w][0] / h; n = noise(w, h, (8, 5), 9, 5)[..., None]; a = rgb('#0c1238') * (1 - yy[..., None]) + rgb('#4a3a7a') * yy[..., None] * 1.1 + 16 * n; im = img(a); r = np.random.default_rng(4); d = ImageDraw.Draw(im)
    for _ in range(150): x, y = int(r.integers(w)), int(r.integers(h // 2)); d.ellipse((x, y, x + 3, y + 3), fill=CREAM)
    d.ellipse((700, 40, 830, 170), fill='#fff2c8'); d.ellipse((730, 70, 756, 96), fill='#e6d4a0'); d.ellipse((770, 110, 806, 146), fill='#e6d4a0')
    d.rectangle((0, 300, w, h - 60), fill='#24386a')
    for k in range(12): q = 70 - k * 4; d.line((765 - q, 306 + k * 8, 765 + q, 306 + k * 8), fill='#e8d8b0', width=3)
    for layer, base, c in ((0, 306, '#141c34'), (1, h - 60, '#0a1410')):
        for x in range(-20, w + 20, 34 + layer * 22):
            t = int(r.integers(50, 100)) * (1 + layer) ; t = t if not layer or not 600 < x < 900 else 50; d.polygon([(x - 26 - 12 * layer, base), (x, base - t), (x + 26 + 12 * layer, base)], fill=c)
    d.rectangle((0, h - 62, w, h), fill='#0a1410'); d.rectangle((0, h - 16, w, h), fill='#3a2c1c'); save('GSWOOD', im.resize((w * 2, h * 2), Image.BICUBIC), .1)
    # The studio audience, 256 x 128: rows of heads, a few of them you know.
    w, h = 256 * K, 128 * K; im = img(np.zeros((h, w, 3)) + rgb('#160c1c')); d = ImageDraw.Draw(im); r = np.random.default_rng(8)
    for j in range(4):
        y = 90 + j * 120
        for i in range(9):
            x = 20 + i * 122 + (j % 2) * 50; s = 34 + j * 3; c = ('#8a5a44', '#c89070', '#6a4030', '#dca888')[r.integers(4)]; t = ('#5a2a6a', '#2a4a7a', '#7a2a2a', '#3a5a3a', '#8a6a2a')[r.integers(5)]; q = .16 + j * .07
            f = lambda c: tuple(int(v * q) for v in rgb(c)); d.rounded_rectangle((x - s * 1.5, y + s * .9, x + s * 1.5, y + 160), 26, fill=f(t)); d.ellipse((x - s * .8, y - s, x + s * .8, y + s), fill=f(c)); d.ellipse((x - s * .86, y - s * 1.1, x + s * .86, y + s * .75), fill=f(('#1a120c', '#5a3a1a', '#a08040', '#707070')[r.integers(4)]))
            d.arc((x - s * .86, y - s * 1.1, x + s * .86, y + s * .75), 200, 320, fill=('#a04a80', '#4a7aa0')[i % 2], width=5); d.arc((x - s * 1.5, y + s * .9, x + s * 1.5, y + 160), 190, 250, fill='#7a3a68', width=5)
    save('GSAUDI', im, .15)


def sets():
    w = h = 128 * K
    # Six buckets, 256 x 128.
    W = 256 * K; im = flat(W, h, '#1c4a9a', 11, .3)
    for x in range(0, W, 128): raised(im, (x, 0, x + 62, h), '#d0281e', 5)
    raised(im, (30, 24, W - 30, 170), '#ffe08a', 10, 30); text(im, 'GRAND PRIZE BUCKETS', W // 2, 98, 110, RED, 900)
    d = ImageDraw.Draw(im)
    for i in range(6):
        x = 92 + i * 168; d.polygon([(x - 66, 260), (x + 66, 260), (x + 46, 450), (x - 46, 450)], fill='#d8dce0'); d.polygon([(x + 20, 260), (x + 66, 260), (x + 46, 450), (x + 14, 450)], fill='#a0a6ae'); d.ellipse((x - 68, 236, x + 68, 284), fill='#eef0f2'); d.ellipse((x - 58, 243, x + 58, 277), fill='#3a3e46'); text(im, str(i + 1), x, 366, 116, ('#d0281e', '#2050b0')[i % 2])
    raised(im, (0, 470, W, h), GOLD, 6); save('GSBKTS', im, .12)
    # Tent stripes, and the odd panel.
    for name in ('GSTENT', 'GSHNTC'):
        im = flat(w, h, '#e8dcc0', 12, .3)
        for x in range(0, w, 128): raised(im, (x, 0, x + 62, h), RED, 6)
        d = ImageDraw.Draw(im)
        for x in range(0, w, 64): d.pieslice((x, -34, x + 64, 60), 0, 180, fill=(GOLD, '#2050b0')[(x // 64) % 2])
        if name == 'GSHNTC': d.ellipse((186, 200, 326, 340), fill='#d8dce0', outline=INK, width=8); text(im, '7', 256, 270, 110, INK)
        save(name, im, .15)
    # The back of a set: bare plywood, two by fours, a stencil.
    for name in ('GSFLAT', 'GSHNTA'):
        im = flat(w, h, '#a8804c', 13, .8); [raised(im, b, '#c8a068', 6) for b in ((0, 0, 40, h), (236, 0, 276, h), (0, 230, w, 270), (0, 0, w, 34), (0, h - 34, w, h))]
        text(im, 'STAGE' if name == 'GSFLAT' else 'GOLD', 140, 130, 66, '#5a2a1a', 170); text(im, 'PROPERTY' if name == 'GSFLAT' else 'DO NOT TOUCH', 394, 390, 60, '#5a2a1a', 180); save(name, grime(im, 5, .5), .3)
    im = flat(w, h, '#5a2412', 14, .5); raised(im, (56, 40, 456, 472), GOLD, 12); raised(im, (86, 70, 426, 442), '#2a3a2a', 8); d = ImageDraw.Draw(im); d.rectangle((86, 330, 426, 442), fill='#8a2a22'); [d.rectangle((86 + x * 40, 330 + y * 38, 125 + x * 40, 367 + y * 38), fill='#e0d4bc') for x in range(9) for y in range(3) if (x + y) % 2 and x < 8]; heart(d, 256, 230, 132, '#8a4a18'); heart(d, 256, 228, 116, '#d8901c'); [d.ellipse((x - 20, y - 18, x + 20, y + 18), fill='#a02818') for x, y in ((196, 180), (316, 176), (256, 222), (210, 250), (300, 262), (256, 306), (256, 160))]; save('GSHNTB', im, .2)
    # Heart buttons, before and after.
    for k, name in enumerate(('GSBTNA', 'GSBTNB')):
        im = steel(w, h, 15, .4); raised(im, (24, 20, w - 24, h - 20), '#3a1438', 12); text(im, ('PICK ME', 'NEXT!')[k], 256, 76, 84, (GOLD, '#8a7a8a')[k], 400); d = ImageDraw.Draw(im); heart(d, 256, 250, 120, '#4a0a2a'); heart(d, 256, 246, 106, (PINK, '#5a4a5a')[k]); heart(d, 232, 226, 44, ('#ffb0dc', '#7a6a7a')[k]); text(im, ('E  PRESS', 'TAKEN')[k], 256, 440, 60, CREAM, 380); save(name, im, .15)
    im = flat(w, 64 * K, '#16101a', 16); raised(im, (8, 8, w - 8, 248), '#f6e8b0', 10); text(im, 'APPLAUSE', 256, 132, 130, RED, 460); save('GSAPPL', im, .08)


if __name__ == '__main__':
    backdrops(); sets()
