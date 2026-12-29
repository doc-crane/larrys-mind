"""Textures for MAP24, Orbit Skate Center in Palatine.

A 1970s roller rink: a big neon ORBIT on a plain metal barn, planets on the
walls, maple floor, rental skates by the hundred. No photo was copied; the
sign and the murals are drawn from descriptions.

Run it with: python -I rinkart.py   (needs NumPy and Pillow)
"""
from pathlib import Path
import sys
import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from surfaceart import noise, rgb
from bowlart import K, img, save, raised, neon
from santaart import text
from stratart import grime, neonword
from dinerart import steel
from airart import flat

INK, CREAM, RED, GOLD, CYAN, PINK, GREEN, VIOLET = '#12100f', '#f2ead6', '#d0281e', '#f0b030', '#58e6ff', '#ff4fae', '#3ad86a', '#8a4ae0'


def ring(im, cx, cy, rx, ry, color, width=12):
    return neon(im, lambda d, c, w: d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), outline=c, width=max(w, 3)), color, width)


def outside():
    # Ribbed metal side, 512 x 256, orange stripe.
    w, h = 512 * K, 256 * K; im = flat(w, h, '#8a8c90', 3, .3)
    for x in range(0, w, 64): raised(im, (x, 0, x + 40, h), '#9a9ca2', 9)
    raised(im, (0, 0, w, 50), '#5a5c64', 10); raised(im, (0, 420, w, 520), '#d86a1c', 5); raised(im, (0, 540, w, 580), '#b0281c', 5); raised(im, (0, h - 110, w, h), '#6a5a4c', 9)
    save('ORBAY', grime(im, 4, .5), .1)
    # The way in, 512 x 416: the giant ORBIT.
    w, h = 512 * K, 416 * K; top = 176 * K; im = img(np.zeros((h, w, 3)) + rgb('#0a0a14')); im.paste(flat(w, h - top, '#4a3a5a', 5, .3), (0, top))
    for x in range(0, w, 64): raised(im, (x, top, x + 60, h), '#54446a', 5)
    raised(im, (20, 20, w - 20, top + 40), '#24242e', 16, 80); raised(im, (56, 56, w - 56, top + 4), '#080814', 8, 60)
    im = ring(im, 1024, 340, 860, 220, '#ffa030', 16); im = ring(im, 1024, 340, 790, 170, PINK, 10)
    im = neonword(im, 'ORBIT', 1024, 336, 400, CYAN); d = ImageDraw.Draw(im); d.ellipse((1700, 150, 1800, 250), fill='#ffd24a'); d.ellipse((1716, 160, 1764, 206), fill='#fff6d0')
    raised(im, (600, top + 90, 1448, top + 230), '#14101e', 9, 14); im = neonword(im, 'SKATE CENTER', 1024, top + 160, 116, '#ffa030')
    for x, a, b, c in ((90, 'ADULTS', 'THURSDAY', 'NO KIDS'), (1450, 'COUPLES', 'ONLY', 'LIGHTS LOW')): raised(im, (x, top + 150, x + 508, h - 170), CREAM, 8); text(im, a, x + 254, top + 250, 120, RED, 440); text(im, b, x + 254, top + 390, 110, INK, 440); text(im, c, x + 254, top + 520, 80, '#28486a', 440)
    save('ORENT', im, .1)


def inside():
    # Space mural, 512 x 256: planets, rings and a neon line at rail height.
    w, h = 512 * K // 2, 256 * K // 2; n = noise(w, h, (5, 4), 9, 5)[..., None]
    im = img(rgb('#0c0a24') * (1 - n) + rgb('#3a1a5a') * n * 1.1); d = ImageDraw.Draw(im); r = np.random.default_rng(6)
    for _ in range(260):
        x, y, s = int(r.integers(w)), int(r.integers(h - 60)), int(r.integers(1, 4)); d.ellipse((x, y, x + s, y + s), fill=(CREAM, CYAN, '#ffd8a0')[r.integers(3)])
    yy, xx = np.mgrid[:h, :w]; a = np.asarray(im, float).copy()
    for cx, cy, q, lo, hi in ((190, 170, 105, '#7a2a10', '#ffb050'), (560, 260, 62, '#0a4a5a', '#7af0e0'), (850, 140, 84, '#5a0a4a', '#ff9ad8')):
        m = (xx - cx) ** 2 + (yy - cy) ** 2 < q * q; v = np.clip(1.05 - np.hypot(xx - cx + q * .4, yy - cy + q * .4) / (1.7 * q) + .1 * np.sin(yy / 7 + n[..., 0] * 9), 0, 1)[..., None]; c = rgb(lo) + (rgb(hi) - rgb(lo)) * v; a[m] = c[m]
    im = img(a); im = ring(im, 190, 180, 170, 34, GOLD, 7); im = ring(im, 850, 150, 130, 24, CYAN, 6)
    im = neon(im, lambda d, c, wd: d.line((0, h - 70, w, h - 70), fill=c, width=max(3, wd)), PINK, 7); raised(im, (0, h - 50, w, h), '#3a2a4a', 6)
    save('ORMURL', im.resize((w * 2, h * 2), Image.BICUBIC), .1)
    # Rink wall, 128 x 40, carpeted with a rail.
    w, h = 128 * K, 40 * K; im = flat(w, h, '#5a2a6a', 7, .6); raised(im, (0, 0, w, 30), '#c89a5a', 9); raised(im, (0, h - 24, w, h), '#2a1a2a', 5); d = ImageDraw.Draw(im); [d.line((x, 90, x + 32, 60) if k % 2 else (x, 60, x + 32, 90), fill=(CYAN, GOLD)[k % 2], width=7) for k, x in enumerate(range(0, w, 32))]; save('ORKNEE', im, .15)
    # Rental shelves: brown skates, orange wheels, sizes on the heels.
    w = h = 128 * K
    def shelves(odd=False):
        im = flat(w, h, '#2a1c12', 8); r = np.random.default_rng(3)
        for j in range(4):
            y = 118 + j * 124
            for i in range(6):
                x = 14 + i * 84; c = ('#8a5a34', '#7a4c2a', '#946240')[r.integers(3)]; hot = odd and (i, j) == (3, 1)
                if hot: c = '#f0b030'
                d = ImageDraw.Draw(im); d.polygon([(x, y - 92), (x + 34, y - 92), (x + 36, y - 52), (x + 70, y - 42), (x + 72, y - 24), (x, y - 24)], fill=c); d.line((x + 34, y - 88, x + 38, y - 52), fill=CREAM, width=4)
                for q in (12, 56): d.ellipse((x + q - 11, y - 24, x + q + 11, y - 2), fill='#e0701c' if not hot else '#fff0a0'); d.ellipse((x + q - 4, y - 17, x + q + 4, y - 9), fill=INK)
                text(im, '69' if hot else str(int(r.integers(5, 14))), x + 16, y - 70, 24, INK if hot else CREAM)
            raised(im, (0, y, w, y + 14), '#a07448', 4)
        return im
    save('ORSKAT', shelves(), .2); save('ORHNTB', shelves(True), .2)
    # Lockers, plain and with one ajar.
    for name in ('ORLOCK', 'ORHNTA'):
        im = flat(w, h, '#14141a', 10)
        for i in range(4):
            for j in range(2):
                x, y = i * 128 + 3, j * 256 + 3; c = ('#c85a1c', '#5a3a8a')[(i + j) % 2]; raised(im, (x, y, x + 122, y + 250), c, 7); [raised(im, (x + 26, y + 26 + k * 16, x + 96, y + 34 + k * 16), INK, 1) for k in range(4)]; raised(im, (x + 92, y + 124, x + 108, y + 164), '#c8ccd0', 4); text(im, str(60 + i + j * 4), x + 60, y + 104, 34, CREAM)
        if name == 'ORHNTA': d = ImageDraw.Draw(im); d.rectangle((131, 259, 160, 506), fill='#ffd87a'); d.rectangle((136, 264, 150, 500), fill='#fff6d0'); d.polygon([(160, 259), (262, 268), (262, 498), (160, 506)], fill='#8a4a1a'); text(im, '69', 210, 380, 50, GOLD)
        save(name, grime(im, 5, .4), .2)
    # Snack bar menu 256 x 128 and rules 128 x 128.
    im = flat(256 * K, h, '#1a1420', 11); raised(im, (8, 8, 1016, 504), '#241a30', 9); im = neonword(im, 'SNACK BAR', 512, 66, 96, PINK)
    for k, (a, b) in enumerate((('NACHOS', '2.50'), ('SOFT PRETZEL', '1.75'), ('GRAVEYARD (ALL SODAS)', '1.25'), ('HOT DOG, OLDER', '.75'), ('PICKLE', '.50'), ('BAND-AID', '3.00'))): text(im, a, 330, 160 + k * 56, 46, CREAM, 520); text(im, b, 860, 160 + k * 56, 46, GOLD)
    save('ORMENU', im, .15)
    im = flat(w, h, '#e8e0c8', 12); raised(im, (6, 6, w - 6, h - 6), '#efe6cc', 8); text(im, 'HOUSE RULES', 256, 54, 70, RED, 440)
    for k, t in enumerate(('NO GUM', 'NO BACKWARDS SKATING', 'NO FIREARMS ON FLOOR', 'NO FLASK SHARING', 'NO REFUNDS, LARRY', 'HAVE FUN')): text(im, t, 256, 130 + k * 64, 46, INK, 430)
    save('ORRULE', im, .15)
    # Mirror ball face, 64 x 64.
    w = h = 64 * K; r = np.random.default_rng(2); im = img(np.zeros((h, w, 3)) + 20)
    for y in range(0, h, 32):
        for x in range(0, w, 32): v = int(r.integers(70, 255)); t = rgb((CREAM, CYAN, PINK, GOLD)[r.integers(4)]) * v / 255; raised(im, (x + 1, y + 1, x + 31, y + 31), '#%02x%02x%02x' % tuple(int(q) for q in t), 4)
    save('ORBALL', im, .1)


def controls():
    w = h = 128 * K
    im = flat(w, h, '#1a1a3a', 21); raised(im, (14, 8, w - 14, h), '#2a2a5a', 12); im = neonword(im, 'SOUND', 256, 110, 120, PINK); im = neonword(im, 'ROOM', 256, 230, 120, CYAN); text(im, 'RED KEY', 256, 420, 64, GOLD); raised(im, (40, 280, 72, 370), '#c8ccd0', 6); save('ORREDD', im, .1)
    for k, name in enumerate(('ORDJA', 'ORDJB')):
        im = steel(w, h, 22, .4); raised(im, (24, 20, w - 24, h - 20), '#26263a', 12); text(im, 'ALL SKATE', 256, 74, 84, (GOLD, '#6a6a6a')[k], 400); d = ImageDraw.Draw(im)
        for q in range(90, 0, -3): c = rgb(('#ff4fae', '#3ad86a')[k]) * (1 - q / 150) + 20; d.ellipse((256 - q, 250 - q, 256 + q, 250 + q), fill=tuple(int(min(255, v)) for v in c))
        text(im, ('E  PRESS', 'ROLLING')[k], 256, 430, 64, CREAM, 380); save(name, im, .2)
    # A dead cabinet that still has a picture (hidden tape room).
    im = flat(w, h, '#1a1218', 23); raised(im, (60, 0, 452, h), '#3a1a3a', 12); raised(im, (90, 20, 422, 100), '#0c0a18', 7); im = neonword(im, 'VHS QUEST', 256, 60, 62, '#ffa030'); raised(im, (100, 120, 412, 330), INK, 10)
    a = np.asarray(im, float).copy(); r = np.random.default_rng(5); a[134:316, 114:398] = r.integers(20, 200, (182, 284, 1)) * np.array([.8, .9, 1.1]); im = img(np.clip(a, 0, 255)); text(im, 'TRACKING', 256, 225, 60, '#ffffff', 270)
    raised(im, (80, 344, 432, 400), '#5a2a5a', 8); raised(im, (150, 420, 362, 490), '#0c0a0c', 6); text(im, 'OUT OF ORDER', 256, 455, 36, GOLD, 200); save('ORHNTC', im, .2)
    im = flat(128 * K, 40 * K, '#6a1a3a', 24); raised(im, (0, 0, w, 24), '#d8d0c0', 7); [raised(im, (x + 3, 34, x + 61, 146), ('#c83a5a', '#3a8a9a')[(x // 64) % 2], 6) for x in range(0, w, 64)]; save('ORCNTR', im, .15)


if __name__ == '__main__':
    outside(); inside(); controls()
