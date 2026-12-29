"""Textures for MAP26, WSEX 92.7 FM in Arlington Heights.

A small suburban station in an office park: brown brick, bronze glass, foam
walls, record shelves and a lattice tower out back. LM26B, TXLIVE, TXMUTE
and TXEXIT are still used inside.

Run it with: python -I airart.py   (needs NumPy and Pillow)
"""
from pathlib import Path
import sys
import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from surfaceart import noise, ramp, rgb
from bowlart import K, HIRES, BASE, img, save, raised, neon, wood
from santaart import text
from stratart import grime, neonword
from dinerart import steel

INK, CREAM, RED, GOLD, CYAN, PINK = '#12100f', '#f2ead6', '#d0281e', '#e8b040', '#58e6ff', '#ff4fae'


def flat(w, h, color, seed, amount=.3):
    n = noise(w, h, (w // 60, h // 60), seed, 5)[..., None] - .5
    return img(np.clip(rgb(color) * (1 + n * amount), 0, 255))


def brick(w, h, seed, tones=('#4a2e22', '#5a382a', '#6a4432', '#3e2820')):
    im = flat(w, h, '#241a16', seed); r = np.random.default_rng(seed)
    for j, y in enumerate(range(0, h, 32)):
        for x in range(-64 if j % 2 else 0, w, 128):
            raised(im, (x + 3, y + 3, x + 125, y + 29), tones[r.integers(4)], 4)
    return grime(im, seed, .5)


def glass(im, box, seed, lit=False):
    """Bronze office glass: dusk in the top half, blinds and lamps when lit."""
    x0, y0, x1, y1 = box; w, h = x1 - x0, y1 - y0
    y = np.linspace(0, 1, h)[:, None] * np.ones((1, w)); n = noise(w, h, (5, 4), seed, 4) - .5
    v = np.clip(.75 - y * .7 + n * .5, 0, 1); pane = img(ramp(v, ['0c0a0e', '2a1c20', '6a3a2a', 'c8743a']))
    d = ImageDraw.Draw(pane)
    if lit:
        pane = img(np.clip(np.asarray(pane, float) * .3 + rgb('#d8a860') * (.55 + .3 * np.sin(np.arange(h) / 3.2)[:, None, None]), 0, 255))
    im.paste(pane, (x0, y0)); d = ImageDraw.Draw(im); d.rectangle((x0, y0, x1, y1), outline='#0a0808', width=6)


def outside():
    # One bay of the office front, 512 x 224.
    w, h = 512 * K, 224 * K; im = brick(w, h, 3)
    raised(im, (0, 0, w, 70), '#3a2c26', 12); raised(im, (0, h - 60, w, h), '#8a8074', 10)
    for i in range(3):
        x = 100 + i * 640; raised(im, (x - 20, 190, x + 580, 700), '#4c4038', 12)
        for q in range(2): glass(im, (x + q * 282, 212, x + 274 + q * 282, 678), 5 + i * 2 + q, (i, q) in ((0, 1), (2, 0)))
    save('WXBAY', im, .1)
    # The way in, 512 x 336, call letters over the roof.
    w, h = 512 * K, 336 * K; im = img(np.zeros((h, w, 3)) + rgb('#0a0a12')); top = 112 * K
    im.paste(brick(w, h - top, 4), (0, top)); raised(im, (0, top, w, top + 60), '#3a2c26', 12); raised(im, (0, h - 60, w, h), '#8a8074', 10)
    raised(im, (20, 24, w - 20, top + 24), '#30343c', 18, 40); raised(im, (50, 54, w - 50, top - 4), '#0c0a14', 10, 26)
    im = neonword(im, 'WSEX', 700, 236, 350, '#ff3a30'); im = neonword(im, '92.7 FM', 1500, 190, 190, CYAN); text(im, 'ARLINGTON HEIGHTS', 1500, 350, 80, CREAM, 640)
    for x in (110, 1420): raised(im, (x - 14, top + 150, x + 534, h - 160), '#4c4038', 12); glass(im, (x, top + 164, x + 520, h - 174), x, True)
    raised(im, (664, top + 100, 1384, top + 300), '#22201e', 10, 12); text(im, 'NO SOLICITORS. NO REQUESTS.', 1024, top + 200, 80, GOLD, 650)
    save('WXENT', im, .1)


def walls():
    w = h = 128 * K
    # Pyramid foam.
    y, x = np.mgrid[:h, :w]; u, v = x % 64 / 32 - 1, y % 64 / 32 - 1
    s = np.where(np.abs(u) > np.abs(v), np.where(u > 0, .22, .55), np.where(v > 0, .1, .85)) + (noise(w, h, (80, 80), 5, 2) - .5) * .2
    im = img(ramp(np.clip(s, 0, 1), ['0c0a0c', '1e181c', '3a3036', '5a4c52'])); raised(im, (0, h - 56, w, h), '#4a3222', 8); save('WXFOAM', im, .2)
    # Office wall: grasscloth over a dark chair rail.
    im = img(np.asarray(flat(w, h, '#a08a62', 7)) * (.9 + .1 * np.sin(y / 2.4 + np.sin(x / 40)))[..., None])
    raised(im, (0, h - 190, w, h), '#4e3524', 6); raised(im, (0, h - 206, w, h - 180), '#6e4c32', 7); raised(im, (0, h - 40, w, h), '#2a1c14', 5); raised(im, (0, 0, w, 26), '#5e4430', 6)
    save('WXWALL', grime(im, 8, .4), .15)
    # Record shelves: hundreds of thin spines.
    im = img(np.zeros((h, w, 3)) + rgb('#0c0806')); r = np.random.default_rng(12); d = ImageDraw.Draw(im)
    cols = ['#c8b898', '#8a2a24', '#28486a', '#d8d2c0', '#3a5a34', '#c88a2a', '#5a2a5a', '#e8e4da', '#1c1c20', '#a85a3a']
    for j in range(3):
        base = 40 + (j + 1) * 154; q = 14
        while q < w - 18:
            t = int(r.integers(5, 11)); a = int(r.integers(0, 12)); c = rgb(cols[r.integers(10)])
            d.rectangle((q, base - 136 + a, q + t - 1, base), fill=tuple(int(k) for k in c * r.uniform(.55, 1))); d.line((q, base - 136 + a, q, base), fill=tuple(int(k * .35) for k in c))
            if t > 7: d.rectangle((q + 2, base - 100, q + t - 3, base - 60), fill='#e8e0cc')
            q += t
        raised(im, (0, base, w, base + 18), '#7a5434', 5)
    raised(im, (0, 0, w, 40), '#7a5434', 7)
    for q in (0, w - 14): raised(im, (q, 0, q + 14, h), '#8a6040', 5)
    shelf = im.copy(); save('WXRECS', im, .15)
    # The one shelf that isn't filed right: a gap and a light behind it.
    d = ImageDraw.Draw(shelf); d.rectangle((210, 214, 300, 348), fill='#ffd87a'); d.rectangle((222, 226, 288, 348), fill='#fff3c8'); d.polygon([(300, 214), (344, 226), (318, 350), (276, 342)], fill='#e02a2a'); text(shelf, 'B SIDES', 256, 20, 34, CREAM); save('WXHNTB', shelf, .15)
    # Transmitter cabinets, 128 x 128.
    im = steel(w, h, 21, .5)
    for q in (0, 256):
        raised(im, (q + 6, 6, q + 250, h - 6), '#5c6a5e', 9); raised(im, (q + 24, 30, q + 232, 150), '#1a1c1a', 6)
        d = ImageDraw.Draw(im)
        for k in range(2):
            cx = q + 78 + k * 100; d.pieslice((cx - 44, 46, cx + 44, 134), 180, 360, fill='#f0dca0'); d.line((cx, 90, cx + 26 - k * 40, 54), fill=RED, width=5)
        for k in range(4): d.ellipse((q + 30 + k * 52, 170, q + 58 + k * 52, 198), fill=(RED, GOLD, '#3ad86a', RED)[k])
        for k in range(8): raised(im, (q + 30, 226 + k * 18, q + 226, 236 + k * 18), '#2a322c', 3)
    raised(im, (60, 400, 452, 480), '#f0c020', 5); text(im, 'DANGER  50,000 WATTS', 256, 440, 56, INK, 360); save('WXXMTR', grime(im, 14, .5), .3)


def record(d, x, y, r, disc=('#8a5a10', '#f8d060'), label=RED):
    for q in range(r, 0, -3):
        t = .5 + .5 * np.sin(q * 1.7); a, b = rgb(disc[0]), rgb(disc[1]); d.ellipse((x - q, y - q, x + q, y + q), fill=tuple(int(v) for v in a + (b - a) * t))
    d.ellipse((x - r // 3, y - r // 3, x + r // 3, y + r // 3), fill=label); d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=INK)


def frames(n, w, h, odd=False):
    im = wood(w, h, 31, [58, 36, 24]) if False else flat(w, h, '#5a3a26', 31)
    for x in range(0, w, 128): raised(im, (x, 0, x + 126, h), '#5e3e28', 4)
    for k in range(n):
        cx = w * (2 * k + 1) // (2 * n); raised(im, (cx - 150, 60, cx + 150, h - 60), '#2a1a10', 14); raised(im, (cx - 126, 84, cx + 126, h - 84), '#e6dcc4', 6)
        d = ImageDraw.Draw(im); record(d, cx, 200, 96, ('#8a8a92', '#ffffff') if k % 2 else ('#8a5a10', '#f8d060'), (RED, '#28486a', '#3a5a34')[k % 3])
        text(im, ('CERTIFIED GOLD', 'CERTIFIED LOUD', 'CERTIFIED LARRY')[k % 3], cx, h - 146, 34, INK, 230); raised(im, (cx - 70, h - 118, cx + 70, h - 96), GOLD, 3)
    return im


def pictures():
    save('WXGOLD', frames(3, 256 * K, 112 * K), .2)
    w = h = 128 * K; im = frames(1, w, h); d = ImageDraw.Draw(im)
    d.polygon([(30, 30), (110, 34), (96, 60), (34, 58)], fill='#0a0604'); raised(im, (420, 220, 470, 320), GOLD, 8, 10); text(im, 'PULL', 445, 350, 34, GOLD); save('WXHNTA', im, .2)
    # The hit board, 128 x 128.
    im = flat(w, h, '#181420', 44); raised(im, (10, 10, w - 10, h - 10), '#201a2a', 8); text(im, 'HEAVY ROTATION', 256, 54, 62, PINK, 450)
    for k, line in enumerate(('PONTOON DREAMS', 'BUSSE WOODS AT NIGHT', 'MY OTHER CAR (TEMPO)', 'HIGGINS ROAD', 'MANAGER ON DUTY', 'LEFT ON DEVON', 'LARRY (EXTENDED MIX)')):
        text(im, str(k + 1), 52, 120 + k * 54, 44, GOLD); text(im, line, 280, 120 + k * 54, 38, CREAM, 380)
    save('WXCHRT', im, .15)
    # Two station posters, 128 x 128.
    im = flat(w, h, '#7a6a4a', 45); raised(im, (16, 14, 246, h - 20), '#e8402a', 4); raised(im, (266, 24, 496, h - 10), '#1c1a4a', 4)
    text(im, 'ALL', 131, 100, 110, CREAM, 200); text(im, 'NIGHT', 131, 200, 96, CREAM, 200); text(im, 'LONG', 131, 300, 110, CREAM, 200); text(im, '92.7', 131, 420, 84, GOLD, 190)
    d = ImageDraw.Draw(im); [d.arc((381 - r, 190 - r, 381 + r, 190 + r), 200, 340, fill=CYAN, width=9) for r in (40, 70, 100)]; d.polygon([(381, 180), (340, 340), (422, 340)], fill=PINK); text(im, 'YOUR TOWN', 381, 390, 54, CREAM, 200); text(im, 'TOO LOUD', 381, 440, 54, GOLD, 200); save('WXPOST', im, .15)
    # Red door with the light on, 128 x 128.
    im = flat(w, h, '#5a1a16', 46); raised(im, (14, 8, w - 14, h), '#8a2420', 12); raised(im, (90, 40, 422, 140), '#1a0806', 9, 12); im = neonword(im, 'ON AIR', 256, 90, 84, '#ff3a30')
    raised(im, (170, 170, 342, 330), '#2a1a18', 10); glass(im, (184, 184, 328, 316), 9, True); raised(im, (60, 290, 90, 380), '#c8ccd0', 7); text(im, 'RED KEY', 256, 410, 60, GOLD); save('WXREDD', im, .1)
    # Main breaker, up and down, 128 x 128.
    for k, name in enumerate(('WXMAIA', 'WXMAIB')):
        im = steel(w, h, 47, .5); raised(im, (40, 20, w - 40, h - 20), '#3e4a42', 14); raised(im, (180, 120, 332, 420), '#141614', 8)
        y = (150, 330)[k]; raised(im, (196, y, 316, y + 60), (RED, '#4a4a4a')[k], 12); raised(im, (236, min(y + 30, 270), 276, max(y + 30, 270)), '#b8bcc0', 6)
        text(im, ('MAIN  50 KW', 'OFF THE AIR')[k], 256, 74, 64, (GOLD, '#8a8a8a')[k], 380); text(im, 'E  PULL' if not k else 'GOOD NIGHT', 256, 456, 50, CREAM, 380); save(name, im, .2)
    # Fence slats with one that swings, 128 x 128.
    for name in ('WXFENC', 'WXHNTC'):
        im = flat(w, h, '#1a1410', 48); r = np.random.default_rng(3)
        for k in range(8):
            x = k * 64; raised(im, (x + 2, 0, x + 60, h), ('#6a5238', '#5e4830', '#745a3e')[r.integers(3)], 6)
            d = ImageDraw.Draw(im); [d.ellipse((x + 27, y, x + 35, y + 8), fill='#1a1410') for y in (70, 430)]
        if name == 'WXHNTC':
            d.polygon([(258, 0), (318, 0), (344, h), (284, h)], fill='#8a6c4a'); d.line((258, 0, 284, h), fill=INK, width=8); text(im, 'KEEP OUT', 140, 250, 60, '#d8d0b8', 200)
        save(name, grime(im, 15, .5), .3)
    # Console and desk fronts, 128 x 40.
    w, h = 128 * K, 40 * K; im = steel(w, h, 49, .4); raised(im, (0, 0, w, h), '#2a2a30', 6); r = np.random.default_rng(5)
    for x in range(12, w - 20, 26):
        raised(im, (x, 14, x + 18, 34), (RED, '#3ad86a', GOLD, '#4a4a52')[r.integers(4)], 3); raised(im, (x + 7, 46, x + 11, 118), '#08080a', 1); y = int(r.integers(50, 104)); raised(im, (x, y, x + 18, y + 12), '#d8d8dc', 3)
    save('WXCONS', im, .2)


def tower():
    # Lattice, 192 x 512, see-through. Red and white bands with lamps.
    w, h = 192 * K, 512 * K; big = Image.new('RGBA', (w, h)); d = ImageDraw.Draw(big)
    step = 256
    for y in range(0, h, step):
        c = ('#c83a28', '#e0dcd4')[(y // 512) % 2]; s = '#5a1a14' if (y // 512) % 2 == 0 else '#8a8680'
        for a, b in (((30, y), (w - 30, y + step)), ((w - 30, y), (30, y + step))): d.line((*a, *b), fill=s, width=26); d.line((*a, *b), fill=c, width=16)
        d.rectangle((0, y - 14, w, y + 14), fill=s); d.rectangle((0, y - 9, w, y + 5), fill=c)
        for x in (0, w - 56): d.rectangle((x, y, x + 56, y + step), fill=s); d.rectangle((x + 8, y, x + 40, y + step), fill=c)
    for y in (512, 1280):
        for r, a in ((60, 120), (44, 255), (24, 255)): d.ellipse((w // 2 - r, y - r, w // 2 + r, y + r), fill=(255, 40 + (r < 30) * 160, 30 + (r < 30) * 150, 255))
    big.putalpha(big.getchannel('A').point(lambda v: 255 if v > 127 else 0)); big.resize((w // 2, h // 2), Image.NEAREST).save(HIRES / 'WXTOWR.png')
    small = big.resize((w // K, h // K), Image.BOX); small.putalpha(small.getchannel('A').point(lambda v: 255 if v > 127 else 0)); small.save(BASE / 'WXTOWR.png')


if __name__ == '__main__':
    outside(); walls(); pictures(); tower()
