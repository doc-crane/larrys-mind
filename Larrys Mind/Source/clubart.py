"""Textures for MAP25, B'Ginnings, the Schaumburg rock club of the 1970s.

The club sat in a shopping center and was fitted out like a Chicago street,
with stoplights, street signs and el tracks over the floor. No photo of it was
used: these are invented fronts in that spirit. LM25B, LM25C, TXMIX, TXSTAGE
and RFAMP are still used inside.

Run it with: python -I clubart.py   (needs NumPy and Pillow)
"""
from pathlib import Path
import sys
import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from surfaceart import rgb
from bowlart import K, img, save, raised, neon
from santaart import text
from stratart import grime, neonword
from dinerart import steel
from airart import flat, brick, glass, frames

INK, CREAM, RED, GOLD, CYAN, GREEN, BROWN = '#12100f', '#f2ead6', '#d0281e', '#f0b030', '#58e6ff', '#3ad86a', '#6a3a1c'


def bulbs(im, x0, y0, x1, y1, step=44):
    d = ImageDraw.Draw(im)
    pts = [(x, y) for x in range(x0, x1 + 1, step) for y in (y0, y1)] + [(x, y) for y in range(y0, y1 + 1, step) for x in (x0, x1)]
    for x, y in pts: d.ellipse((x - 11, y - 11, x + 11, y + 11), fill='#a86a14'); d.ellipse((x - 7, y - 7, x + 7, y + 7), fill='#fff0b0')


def outside():
    # Shopping center bay, 512 x 224: tan block, a mansard of brown shakes.
    w, h = 512 * K, 224 * K; im = flat(w, h, '#8a7050', 3, .4); r = np.random.default_rng(4)
    for j in range(6):
        for x in range(-40 * (j % 2), w, 80): raised(im, (x, j * 52, x + 78, j * 52 + 56), ('#5a3a24', '#6a4630', '#4e3220')[r.integers(3)], 5)
    raised(im, (0, 306, w, 340), '#3a2818', 7); raised(im, (0, h - 50, w, h), '#6a5a48', 7)
    for i in range(3):
        x = 60 + i * 660; raised(im, (x, 390, x + 600, 830), '#4a3a2c', 11); glass(im, (x + 16, 406, x + 584, 814), 21 + i, i == 1)
    text(im, 'SHOES', 360, 600, 130, CREAM, 460); text(im, 'WATERBEDS', 1020, 600, 120, INK, 520); text(im, 'FOR LEASE', 1680, 600, 120, RED, 460)
    save('BGBAY', im, .1)
    # The way in, 512 x 336.
    w, h = 512 * K, 336 * K; top = 112 * K; im = img(np.zeros((h, w, 3)) + rgb('#0a0a12')); im.paste(flat(w, h - top, '#4a3020', 5, .4), (0, top))
    for x in range(0, w, 128): raised(im, (x, top, x + 124, h), '#5a3a26', 5)
    raised(im, (20, 24, w - 20, top + 60), '#8a2418', 18, 60); raised(im, (76, 80, w - 76, top + 4), '#12080a', 10, 40); bulbs(im, 48, 52, w - 48, top + 32, 61)
    im = neonword(im, "B'GINNINGS", 1024, 260, 320, '#ffa030')
    raised(im, (700, top + 110, 1348, top + 280), CREAM, 9); text(im, 'TONITE  THE PONTOONS', 1024, top + 164, 70, INK, 600); text(im, 'NO SHOES NO PROBLEM', 1024, top + 232, 56, RED, 600)
    for x in (90, 1450): raised(im, (x, top + 170, x + 508, h - 150), '#2a1a10', 14); raised(im, (x + 26, top + 196, x + 482, h - 176), ('#1c2a4a', '#6a1c14')[x > 800], 5); text(im, ('LIVE', 'ROCK')[x > 800], x + 254, top + 330, 200, GOLD, 420); text(im, ('SEVEN NITES', 'AND ROLL')[x > 800], x + 254, top + 500, 90, CREAM, 420)
    save('BGENT', im, .1)


def street():
    # Two fronts for the indoor street, 512 x 256: tavern and arcade.
    w, h = 512 * K, 256 * K
    for name, seed, word, color, a, b in (('BGTAVN', 11, 'TAVERN', '#ff4030', 'COLD BEER', 'WARM BAND'), ('BGARCD', 12, 'ARCADE', CYAN, 'PINBALL', '25 CENTS')):
        im = brick(w, h, seed, ('#7a3a28', '#8a4430', '#6a3022', '#94523a') if seed == 11 else ('#a08a62', '#b09a70', '#8e7a56', '#a89068'))
        raised(im, (0, 0, w, 64), '#c8b48a', 14); raised(im, (0, 64, w, 90), '#8a7650', 8)
        for x in range(40, w, 330): raised(im, (x, 130, x + 230, 400), '#d0bc92', 10); glass(im, (x + 20, 150, x + 210, 380), x + seed, x % 3 == 0)
        raised(im, (0, 450, w, 600), '#2a1c14', 12); im = neonword(im, word, w / 2, 526, 150, color)
        for x, t in ((60, a), (1360, b)): raised(im, (x, 640, x + 628, 960), '#3a2a1c', 12); glass(im, (x + 18, 658, x + 610, 942), x + 3, True); text(im, t, x + 314, 800, 140, INK, 540)
        raised(im, (0, h - 40, w, h), '#6a6458', 6); save(name, im, .15)
    # El car, 256 x 112.
    w, h = 256 * K, 112 * K; im = steel(w, h, 31, .8); raised(im, (0, 0, w, 70), '#c8ccd0', 9); raised(im, (0, h - 60, w, h), '#22262c', 9)
    raised(im, (0, 280, w, 330), '#1f4a9a', 5); raised(im, (0, 336, w, 350), RED, 3)
    for x in (40, 230, 600, 790): raised(im, (x, 100, x + 168, 262), '#5a646e', 9, 16); glass(im, (x + 14, 114, x + 154, 248), x, True)
    raised(im, (424, 84, 588, h - 60), '#8a949e', 9); glass(im, (444, 110, 500, 290), 2, True); glass(im, (512, 110, 568, 290), 3, True); text(im, 'B TRAIN', 512, 38, 50, INK, 300); text(im, 'SCHAUMBURG LOCAL', 200, 305, 34, CREAM, 330); save('BGTRAN', grime(im, 6, .4), .2)


def bits():
    w = h = 128 * K
    # Stoplight on a box, 32 x 96, and the street sign blades, 128 x 32.
    im = flat(32 * K, 96 * K, '#d8a020', 41); raised(im, (0, 0, 128, 384), '#c89018', 8); d = ImageDraw.Draw(im)
    for k, c in enumerate(('#ff2a1c', '#6a4a10', '#1a4a24')):
        d.ellipse((18, 22 + k * 118, 110, 114 + k * 118), fill=INK); d.ellipse((28, 32 + k * 118, 100, 104 + k * 118), fill=c)
    d.ellipse((44, 44, 70, 66), fill='#ffc0a8'); save('BGSTOP', im, .1)
    for name, word in (('BGBLD1', 'N. RUSH ST'), ('BGBLD2', 'W. DIVISION')):
        im = flat(128 * K, 32 * K, '#1a5a34', 42); raised(im, (0, 0, 512, 128), '#1f6a3c', 6); raised(im, (10, 10, 502, 20), CREAM, 1); raised(im, (10, 108, 502, 118), CREAM, 1); text(im, word, 256, 64, 84, CREAM, 450); save(name, im, .1)
    # Ticket window.
    im = flat(w, h, '#4a2a1a', 43); raised(im, (0, 0, w, 100), '#8a2418', 9); text(im, 'TICKETS', 256, 52, 84, GOLD, 440); raised(im, (50, 120, 462, 380), '#2a1810', 12); glass(im, (66, 136, 446, 364), 8, True); raised(im, (180, 320, 332, 364), INK, 4); raised(im, (0, 380, w, 410), '#8a6040', 7); text(im, 'TWO DRINK MINIMUM', 256, 456, 48, CREAM, 440); save('BGTICK', im, .15)
    # Artists only.
    im = flat(w, h, '#4a1410', 44); raised(im, (14, 8, w - 14, h), '#7a1c18', 12); d = ImageDraw.Draw(im)
    pts = [(256 + (130 if k % 2 == 0 else 54) * np.sin(k * np.pi / 5), 160 - (130 if k % 2 == 0 else 54) * np.cos(k * np.pi / 5)) for k in range(10)]; d.polygon(pts, fill=GOLD)
    text(im, 'ARTISTS ONLY', 256, 330, 84, CREAM, 430); text(im, 'RED KEY', 256, 410, 60, GOLD); raised(im, (36, 210, 66, 296), '#c8ccd0', 6); save('BGREDD', im, .1)
    # Dressing room mirror with a seam (gold room), keg cooler, el map.
    im = flat(w, h, '#5a3a26', 45); raised(im, (40, 30, w - 40, 400), '#2a1a10', 10); g = np.linspace(.35, .8, w)[None, :, None] * np.ones((h, 1, 1)); im.paste(img(g * rgb('#c8d4dc')).crop((74, 64, 438, 366)), (74, 64)); bulbs(im, 56, 46, 456, 383, 40); text(im, 'FEBRUARY 6 SOLD OUT', 256, 250, 44, '#8a1a2a', 330); raised(im, (0, 420, w, 450), '#8a6040', 6); ImageDraw.Draw(im).line((476, 0, 470, h), fill=GOLD, width=7); save('BGHNTA', im, .2)
    im = steel(w, h, 46, .7); raised(im, (10, 8, w - 10, h - 8), '#a8b0b6', 14); raised(im, (410, 200, 450, 340), '#3a3e42', 8); text(im, 'KEGS', 220, 150, 130, '#28486a', 320); text(im, 'STAFF ONLY', 220, 240, 54, RED, 320); d = ImageDraw.Draw(im); [d.line((60 + k * 50, 470, 80 + k * 50, 505), fill='#e8f4fa', width=9) for k in range(8)]; save('BGHNTB', im, .2)
    im = flat(w, h, '#e0d8c0', 47); raised(im, (0, 0, w, 70), '#1f4a9a', 6); text(im, 'B TRAIN  SYSTEM MAP', 256, 36, 46, CREAM, 460); d = ImageDraw.Draw(im)
    for c, pts in ((RED, ((60, 120), (200, 200), (200, 460))), ('#1f4a9a', ((40, 330), (300, 330), (470, 180))), (GREEN, ((120, 480), (330, 260), (330, 100))), (GOLD, ((470, 420), (200, 420), (90, 250)))):
        d.line(pts, fill=c, width=14, joint='curve'); [d.ellipse((x - 13, y - 13, x + 13, y + 13), fill=INK) or d.ellipse((x - 7, y - 7, x + 7, y + 7), fill=CREAM) for x, y in pts]
    text(im, 'YOU ARE HERE', 370, 380, 34, RED, 180); save('BGMAP', im, .15); ImageDraw.Draw(im).line((492, 70, 484, h), fill=INK, width=8); text(im, 'EXPRESS', 390, 110, 40, INK, 180); save('BGHNTC', im, .15)


if __name__ == '__main__':
    outside(); street(); bits()
