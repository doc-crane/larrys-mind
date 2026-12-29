"""Textures and sprites for MAP11, the Northwest Tollway past Elk Grove.

Overpasses, sign gantries, billboards for the levels to come, business park
buildings and the Des Plaines Oasis: a glass restaurant on a bridge across all
the lanes, open from 1959 to 2014. Drawn from its published history, no photo
is used or copied. TWG* and TWB* are see-through. Uses bowlart.py's toolkit.

Run it with: python -I tollart.py   (needs NumPy and Pillow)
"""
from pathlib import Path
import sys
import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from surfaceart import noise, ramp, rgb
from bowlart import BASE, HIRES, K, img, arr, save, raised, glow, steel as plate
from houseart import grad
from santaart import text
from stratart import grime
from osart import put

SIGN, INK, CREAM, RED = '#0f5a3c', '#14120f', '#f4efe0', '#c4231c'


def steel(*a):
    return img(plate(*a))


def concrete(w, h, seed, tone=.5, pour=0):
    a = np.clip(tone + (noise(w, h, (8, 3), seed, 5) - .5) * .4 + (noise(w, h, (60, 40), seed + 1, 2) - .5) * .16, 0, 1)
    im = img(ramp(a, ['2f2c2a', '5e5953', '8c857b', 'b5ada0', 'd6cebf']))
    d = ImageDraw.Draw(im)
    for x in range(0, w * bool(pour), pour or 1): d.line((x, 0, x, h), fill='#3c3834', width=4); d.line((x + 4, 0, x + 4, h), fill='#c4bcae', width=2)
    return im


def shrink(name, times=2.5):
    im = Image.open(HIRES / (name + '.png')).convert('RGB'); w, h = Image.open(BASE / (name + '.png')).size
    im.resize((int(w * times), int(h * times)), Image.LANCZOS).quantize(255, dither=Image.Dither.NONE).save(HIRES / (name + '.png'))


def clear(name, im):
    a = im.getchannel('A').point(lambda v: 255 if v > 127 else 0); im.putalpha(a); w, h = im.size
    im.save(HIRES / (name + '.png')); s = im.resize((w // K, h // K), Image.LANCZOS); s.putalpha(s.getchannel('A').point(lambda v: 255 if v > 110 else 0)); s.save(BASE / (name + '.png'))


def bridges():
    # Steel plate girders on a concrete parapet. 1400 x 92.
    for name, words in (('TWOVRA', 'ARLINGTON  HEIGHTS  RD'), ('TWOVRB', 'ELMHURST  RD'), ('TWOVRC', '')):
        w, h = 1400 * K, 92 * K; im = concrete(w, h, len(words) + 3, .62, 100 * K); d = ImageDraw.Draw(im)
        for y in (8, 46): raised(im, (0, y, w, y + 14), '#8d979c', 4)
        for x in range(0, w, 50 * K): raised(im, (x, 8, x + 16, 74), '#8d979c', 4)
        raised(im, (0, 70, w, 190), '#b3aa9a', 7); girder = img(arr(steel(w, 170, 6, .42)) * np.array([.62, .86, .8])); im.paste(girder, (0, 196))
        raised(im, (0, 190, w, 208), '#4c7a6c', 5); raised(im, (0, h - 22, w, h), '#3c6256', 5)
        for x in range(0, w, 25 * K): raised(im, (x, 208, x + 12, h - 22), '#4c7a6c', 4)
        if words:
            for cx in (330 * K, 1050 * K): raised(im, (cx - 560, 84, cx + 560, 186), SIGN, 6, 14); text(im, words, cx, 136, 84, '#ffffff', 1040)
        save(name, grime(im, 5, .3), .2); shrink(name)
    # A freight train standing on a riveted viaduct.
    w, h = 1400 * K, 140 * K; im = img(np.zeros((h, w, 3)) + rgb('#171017')); r = np.random.default_rng(4)
    cars = ('#7a2f1c', '#3a5a72', '#8a6a24', '#5c5c60', '#6a2438'); x = -60; k = 0
    while x < w:
        c = cars[k % 5]; q = int(r.integers(620, 900)); body = img(arr(steel(q, 330, 9 + k, .5)) * .55 + rgb(c) * .6); im.paste(body, (x, 14)); raised(im, (x, 8, x + q, 24), c, 5)
        for z in range(x + 30, x + q - 10, 60): raised(im, (z, 26, z + 12, 336), c, 4)
        raised(im, (x + q // 2 - 90, 40, x + q // 2 + 90, 336), c, 8)
        for z in (x + 70, x + 130, x + q - 180, x + q - 120): ImageDraw.Draw(im).ellipse((z, 330, z + 56, 386), fill='#0c0a0c')
        x += q + 34; k += 1
    im.paste(img(arr(steel(w, 180, 6, .4)) * np.array([.9, .62, .5])), (0, h - 180))
    for z in range(0, w, 40 * K): raised(im, (z, h - 180, z + 18, h), '#7a4a36', 5)
    raised(im, (0, h - 184, w, h - 162), '#8a5440', 5); raised(im, (0, h - 26, w, h), '#6a3e2e', 5)
    save('TWTRAN', grime(im, 6, .35), .25); shrink('TWTRAN')


def oasis():
    """The glass pavilion over the road, 1400 x 184: black steel frame, warm light."""
    w, h = 1400 * K, 184 * K; im = img(np.zeros((h, w, 3)) + rgb('#1b1a1c'))
    im.paste(grad(w, 440, .95, .5, ['3a1c08', 'a05c1c', 'f0b45a', 'ffeec0'], 3, .22), (0, 120)); d = ImageDraw.Draw(im); r = np.random.default_rng(8)
    for x in range(120, w, 260): d.ellipse((x - 40, 170, x + 40, 204), fill='#fff6d8'); d.line((x, 120, x, 172), fill='#3a2414', width=4)
    for i in range(70):
        x = int(r.integers(0, w)); t = int(r.integers(130, 170)); c = ('#3a2014', '#54281a', '#2a2a3a', '#4a3a1c')[i % 4]
        d.ellipse((x - 17, 560 - t, x + 17, 594 - t), fill=c); d.rounded_rectangle((x - 30, 594 - t, x + 30, 562), 16, fill=c)
    for x in range(60, w, 330): d.rectangle((x, 500, x + 130, 512), fill='#6a3a1c'); d.rectangle((x + 58, 512, x + 70, 560), fill='#3a2214')
    for x in range(0, w + 1, 25 * K): raised(im, (x - 7, 112, x + 7, 566), '#2c2c30', 4)
    for x in range(0, w + 1, 100 * K): raised(im, (x - 20, 100, x + 20, 580), '#3a3a40', 7)
    raised(im, (0, 0, w, 116), '#e2dcca', 8); raised(im, (0, 106, w, 126), '#2c2c30', 5); raised(im, (0, 552, w, 592), '#3a3a40', 7)
    im.paste(concrete(w, h - 592, 5, .56, 100 * K), (0, 592)); raised(im, (0, h - 24, w, h), '#8a8274', 6)
    for cx in (300 * K, 1000 * K): text(im, 'DES PLAINES OASIS', cx + 5, 64, 104, '#8d8674', 1500); text(im, 'DES PLAINES OASIS', cx, 58, 104, RED, 1500)
    save('TWOASI', grime(im, 4, .14), .12); shrink('TWOASI')
    # The stair towers at each end, 256 x 340.
    w, h = 256 * K, 340 * K; im = concrete(w, h, 21, .6, 64 * K)
    im.paste(grad(w - 200, 1010, .9, .4, ['3a1c08', 'a05c1c', 'f0b45a', 'ffeec0'], 5, .25), (100, 160))
    d = ImageDraw.Draw(im)
    for k in range(4): d.line((100, 1150 - k * 250, w - 100, 1020 - k * 250) if k % 2 == 0 else (w - 100, 1150 - k * 250, 100, 1020 - k * 250), fill='#4a3020', width=26)
    for x in range(100, w - 60, 206): raised(im, (x - 10, 150, x + 10, 1180), '#2c2c30', 5)
    for y in range(160, 1190, 250): raised(im, (90, y - 9, w - 90, y + 9), '#2c2c30', 5)
    raised(im, (0, 0, w, 116), '#e2dcca', 8); raised(im, (0, 1180, w, h), '#6d675c', 8)
    save('TWOASE', grime(im, 4, .2), .15); shrink('TWOASE', 3)


def buildings():
    """Business park blocks, windows only so they can wrap round corners."""
    r = np.random.default_rng(3)
    w, h = 256 * K, 200 * K; im = concrete(w, h, 31, .3); d = ImageDraw.Draw(im)     # office slab
    for j in range(6):
        y = 40 + j * 124; im.paste(grad(w, 84, .4, .2, ['0a1420', '1c3448', '3a5e78', '7a9ab0'], j, .3), (0, y)); d = ImageDraw.Draw(im)
        for i in range(8):
            if r.random() < .45: d.rectangle((i * 128 + 8, y + 6, i * 128 + 120, y + 78), fill=('#ffe6a0', '#ffd07a', '#cfe8e0')[int(r.integers(3))])
            raised(im, (i * 128 - 5, y, i * 128 + 5, y + 84), '#1c2026', 3)
        raised(im, (0, y + 84, w, y + 120), '#8a8478', 6)
    save('TWOFFC', grime(im, 3, .2), .15)
    w, h = 256 * K, 112 * K; im = concrete(w, h, 32, .5, 256); raised(im, (0, 0, w, 34), '#8a3a24', 7)   # warehouse with docks
    for i in range(4):
        x = 34 + i * 256; raised(im, (x, 210, x + 188, 400), ('#d8d2c2', '#c9c3b4')[i % 2], 6); [ImageDraw.Draw(im).line((x + 6, y, x + 182, y), fill='#8d8778', width=4) for y in range(236, 398, 26)]
        for z in (x - 8, x + 184): raised(im, (z, 300, z + 14, 410), '#1c1a18', 4)
        raised(im, (x + 70, 150, x + 118, 172), '#ffe9a8', 3); im = glow(im, _mask(im.size, (x + 74, 154, x + 114, 170)), '#ffb860', 40, .8)
    save('TWWARE', grime(im, 7, .3), .22)
    w, h = 192 * K, 180 * K; im = concrete(w, h, 33, .56); raised(im, (0, 0, w, 30), '#3a3632', 6)           # motel
    for j in range(5):
        for i in range(6):
            x, y = 14 + i * 128, 52 + j * 134; lit = r.random() < .5
            raised(im, (x, y, x + 100, y + 92), '#3a3632', 6); ImageDraw.Draw(im).rectangle((x + 8, y + 8, x + 92, y + 84), fill=('#ffdc92' if lit else '#22303e'))
            ImageDraw.Draw(im).rectangle((x + 8, y + 8, x + 26, y + 84), fill=('#c88a4a' if lit else '#3a4654')); raised(im, (x + 6, y + 96, x + 94, y + 112), '#7a7468', 3)
    save('TWMOTL', grime(im, 9, .25), .18)
    im = concrete(512, 512, 34, .5); raised(im, (0, 0, 512, 40), '#b8ae9c', 8); d = ImageDraw.Draw(im)      # abutment
    for y in range(110, 512, 80): d.line((0, y, 512, y), fill='#4a4640', width=5); d.line((0, y + 5, 512, y + 5), fill='#c4bcae', width=2)
    save('TWABUT', grime(im, 5, .4), .3)
    im = img(np.zeros((128, 512, 3)) + rgb('#20241f')); raised(im, (0, 14, 512, 84), '#aeb6b8', 16); raised(im, (0, 40, 512, 58), '#7d878a', 8)
    for x in (100, 356): raised(im, (x, 6, x + 38, 128), '#8a7a5e', 6); ImageDraw.Draw(im).rectangle((x + 10, 28, x + 28, 46), fill='#ffb020')
    save('TWRAIL', im, .2)
    w, h = 640 * K, 268 * K; im = concrete(w, h, 41, .56, 80 * K)                        # the overpass behind the start
    raised(im, (0, 0, w, 60), '#b3aa9a', 7); raised(im, (0, 200, w, 360), '#3c6256', 9)
    for x in range(0, w, 100): raised(im, (x, 200, x + 12, 360), '#4c7a6c', 4)
    raised(im, (w / 2 - 420, 66, w / 2 + 420, 190), SIGN, 7, 14); text(im, 'ROUTE  53', w / 2, 130, 104, '#ffffff', 760)
    im.paste(grad(w - 240, h - 360, .1, .3, ['050406', '14101a', '2c2430', '4a3e48'], 3, .2), (120, 360)); d = ImageDraw.Draw(im)
    for x in (w // 3, 2 * w // 3): raised(im, (x - 40, 360, x + 40, h - 60), '#8c857b', 10)
    d.polygon([(120, h), (w - 120, h), (w - 420, h - 130), (420, h - 130)], fill='#2b2a2c')
    for i in range(9):
        x = 190 + i * 268; raised(im, (x, h - 210, x + 96, h - 6), '#ef6a1c', 12, 12)
        for y in (h - 170, h - 104): raised(im, (x + 2, y, x + 94, y + 32), '#f4efe0', 4)
        d.ellipse((x + 30, h - 252, x + 66, h - 212), fill='#ffc02a')
    raised(im, (w / 2 - 330, 640, w / 2 + 330, 800), '#ef8a1c', 8, 12); text(im, 'NO WAY BACK', w / 2, 722, 110, INK, 600)
    save('TWBACK', grime(im, 4, .25), .2); shrink('TWBACK', 3)
    w, h = 640 * K, 60 * K; im = img(arr(steel(w, h, 3, .6)) * .4 + rgb('#d8d0bc') * .6); raised(im, (0, 0, w, 24), '#2f6a50', 6); raised(im, (0, h - 20, w, h), '#2f6a50', 6)
    text(im, 'NORTHWEST TOLLWAY', w * .28, h / 2 + 4, 120, SIGN, 1000); text(im, 'CARS  40¢', w * .78, h / 2 + 4, 130, RED, 700); save('TWCANP', grime(im, 4, .25), .15)
    # Where the ramp comes down: 1280 x 192.
    w, h = 1280 * 3, 192 * 3; im = grad(w, h, .15, .9, ['1a0c2c', '5a1c4a', 'c0443c', 'f8a040'], 4, .1); d = ImageDraw.Draw(im); x = 0; k = 0
    while x < w:
        q = int(r.integers(260, 520)); t = int(r.integers(130, 300)); c = ('#221a2a', '#2c2230', '#1c1826')[k % 3]; d.rectangle((x, 400 - t, x + q, 420), fill=c); d.rectangle((x, 400 - t, x + q, 408 - t), fill='#6a4a58')
        for a in range(x + 16, x + q - 20, 34):
            for b in range(424 - t, 392, 36):
                if r.random() < .33: d.rectangle((a, b, a + 16, b + 14), fill='#ffd27a')
        x += q + int(r.integers(10, 90)); k += 1
    d.rectangle((0, 400, w, h), fill='#1d2a18'); d.polygon([(w * .3, h), (w * .7, h), (w * .53, 404), (w * .47, 404)], fill='#26242a'); [d.polygon([(w / 2 - 4 - k * 2, 420 + k * 34), (w / 2 + 4 + k * 2, 420 + k * 34), (w / 2 + 6 + k * 3, 438 + k * 34), (w / 2 - 6 - k * 3, 438 + k * 34)], fill='#e8b83a') for k in range(5)]
    for cx in (w * .17, w * .83):
        raised(im, (cx - 470, 330, cx + 470, 540), '#8a4a34', 10); raised(im, (cx - 430, 350, cx + 430, 510), '#e8e0cc', 7)
        text(im, 'WELCOME TO', cx, 386, 40, '#4a4436', 700); text(im, 'ELK GROVE VILLAGE', cx, 436, 78, SIGN, 800); text(im, 'INDUSTRIAL PARK', cx, 488, 36, '#4a4436', 700)
    im.quantize(255, dither=Image.Dither.NONE).save(HIRES / 'TWWELC.png'); im.resize((1280, 192), Image.LANCZOS).quantize(255, dither=Image.Dither.NONE).save(BASE / 'TWWELC.png')


def _mask(size, box):
    m = Image.new('L', size); ImageDraw.Draw(m).rectangle(box, fill=255); return m


def solid(im, box, draw):
    """Paint an opaque piece into a see-through picture."""
    x0, y0, x1, y1 = map(int, box); p = Image.new('RGB', (x1 - x0, y1 - y0)); p = draw(p) or p; im.paste(p.convert('RGBA'), (x0, y0))


def shield(im, x, y, s, n):
    d = ImageDraw.Draw(im); pts = [(0, .1), (.25, 0), (.5, .1), (.75, 0), (1, .1), (.98, .55), (.5, 1), (.02, .55)]
    d.polygon([(x + (a - .5) * s * 1.1, y + (b - .5) * s * 1.1) for a, b in pts], fill='#ffffff'); d.polygon([(x + (a - .5) * s, y + (b - .5) * s) for a, b in pts], fill='#1f4a9a')
    d.rectangle((x - s * .42, y - s * .36, x + s * .42, y - s * .2), fill='#c4231c'); text(im, n, x, y + s * .1, int(s * .52), '#ffffff', int(s * .8))


def overhead():
    """Sign gantries 600 x 400 and billboards 384 x 400, mostly air."""
    def board(im, box, lines, icon=None):
        def f(p):
            w, h = p.size; p.paste(SIGN, (0, 0, w, h)); raised(p, (0, 0, w, h), SIGN, 5, 26); ImageDraw.Draw(p).rounded_rectangle((14, 14, w - 14, h - 14), 22, outline='#ffffff', width=7)
            left = 0
            if icon: shield(p, 120, h * .36, 150, icon); left = 150
            for s, y, z in lines: text(p, s, (w + left) / 2, h * y, z, '#ffffff', w - left - 90)
        solid(im, box, f)
    for name, a, b in (('TWGAN1', ([('EAST', .2, 70), ("O'HARE", .46, 104), ('CHICAGO', .76, 104)], '90'), ([('ARLINGTON HTS RD', .3, 90), ('ELK GROVE VILLAGE', .6, 90), ('EXIT  ½ MILE', .85, 56)], None)),
                       ('TWGAN2', ([('EAST', .2, 70), ('NORTHWEST TOLLWAY', .5, 80), ('PAY TOLL 2 MILES', .8, 66)], '90'), ([('DES PLAINES OASIS', .26, 92), ('FOOD    GAS', .54, 84), ('OVER YOUR HEAD', .82, 62)], None)),
                       ('TWGAN3', ([('TOUHY AVE', .3, 100), ('INDUSTRIAL PARK', .64, 84)], None), ([('PAY TOLL', .26, 110), ('40¢', .56, 120), ('OR DON\'T', .84, 62)], None))):
        w, h = 600 * K, 400 * K; im = Image.new('RGBA', (w, h))
        def truss(p):
            q, z = p.size; p.paste('#1a1c1e', (0, 0, q, z)); [ImageDraw.Draw(p).line((x, 0, x + 100, z) if x % 200 == 0 else (x + 100, 0, x, z), fill='#8d979c', width=12) for x in range(0, q, 100)]
            raised(p, (0, 0, q, 16), '#aab4b8', 5); raised(p, (0, z - 16, q, z), '#aab4b8', 5)
        solid(im, (40, 540, w - 40, 640), truss)
        for x in (40, w - 90): solid(im, (x, 520, x + 50, h), lambda p: raised(p, (0, 0, *p.size), '#9aa4a8', 12))
        board(im, (130, 430, 1150, 830), *a); board(im, (1240, 430, 2270, 830), *b)
        clear(name, im)
    def bill(name, paint):
        w, h = 384 * K, 400 * K; im = Image.new('RGBA', (w, h))
        for x in (300, 740, 1180): solid(im, (x, 1080, x + 56, h), lambda p: raised(p, (0, 0, *p.size), '#6a5a48', 12))
        solid(im, (30, 1140, w - 30, 1180), lambda p: raised(p, (0, 0, *p.size), '#7d878a', 8)); solid(im, (20, 480, w - 20, 1140), lambda p: raised(p, (0, 0, *p.size), '#2c2a28', 14))
        def f(p):
            q = paint(p); p = q or p; return img(arr(p) * (.82 + .3 * (1 - np.linspace(0, 1, p.size[1]))[:, None, None]))
        solid(im, (50, 510, w - 50, 1110), f); clear(name, im)
    def santa(p):
        w, h = p.size; p = grad(w, h, .3, .7, ['0c1838', '1f3f7a', '4a7ab8', 'd8e8f4'], 3, .2); d = ImageDraw.Draw(p); r = np.random.default_rng(2)
        for _ in range(140): x, y = r.integers(0, w), r.integers(0, h); d.ellipse((x, y, x + 8, y + 8), fill='#fff')
        d.polygon([(0, h), (0, h - 90), (w * .4, h - 130), (w, h - 70), (w, h)], fill='#eef4fa'); text(p, "SANTA'S VILLAGE", w / 2 + 6, 156, 230, '#5a0c10', w - 120); text(p, "SANTA'S VILLAGE", w / 2, 148, 230, '#e8323a', w - 120)
        text(p, 'ROUTE 25, DUNDEE', w / 2, 320, 110, '#ffffff', w - 300); raised(p, (w * .28, 400, w * .72, 510), '#f6e04a', 7); text(p, 'CLOSED FOR THE SEASON', w / 2, 458, 70, INK, w * .4); return p
    def strat(p):
        w, h = p.size; p.paste('#7a4428', (0, 0, w, h)); raised(p, (0, 0, w, h), '#8a5434', 10); d = ImageDraw.Draw(p); d.polygon([(w / 2 - 380, 230), (w / 2, 40), (w / 2 + 380, 230)], fill='#1f7a68')
        for i in range(-6, 7): d.line((w / 2, 44, w / 2 + i * 62, 230), fill='#5fb8a0', width=5)
        raised(p, (120, 230, w - 120, 390), '#efe6d2', 9); text(p, 'STRATFORD SQUARE', w / 2, 314, 150, '#1f6a5a', w - 300); text(p, 'ARMY TRAIL & GARY, BLOOMINGDALE', w / 2, 450, 72, '#ffe9c0', w - 160); text(p, 'EVERYTHING MUST GO', w / 2, 530, 66, '#ffc83a', w - 300)
    def osp(p):
        w, h = p.size; p.paste('#14382f', (0, 0, w, h)); raised(p, (0, 0, w, h), '#1b4a3e', 10); d = ImageDraw.Draw(p)
        for i in range(9):
            x = 90 + i * 146; d.line((x, 24, x, 190), fill='#e6e8e2', width=8); d.polygon([(x + 4, 30), (x + 104, 62), (x + 4, 96)], fill=('#ef7b23', '#3f74c4')[i % 2])
        d.rectangle((0, 180, w, 200), fill='#6fa896'); text(p, 'ONE SCHAUMBURG PLACE', w / 2, 300, 150, CREAM, w - 120); text(p, 'WOODFIELD IS THE OTHER ONE', w / 2, 420, 78, '#ffc83a', w - 200); text(p, 'PLENTY OF PARKING', w / 2, 516, 68, CREAM, w - 300)
    bill('TWBIL1', santa); bill('TWBIL2', strat); bill('TWBIL3', osp)


def sprites():
    out = HERE / 'indexed' / 'sprites'
    im = Image.new('RGBA', (560, 960)); raised(im, (268, 30, 292, 960), '#8d979c', 8); d = ImageDraw.Draw(im)          # twin arm light mast
    for s in (-1, 1):
        d.line([(280, 60), (280 + s * 120, 24), (280 + s * 210, 30)], fill='#9aa4a8', width=14); x = 280 + s * 220
        d.rounded_rectangle((x - 46, 16, x + 46, 44), 10, fill='#5a6266'); d.rounded_rectangle((x - 38, 40, x + 38, 56), 7, fill='#ffd890'); d.rounded_rectangle((x - 24, 42, x + 24, 52), 5, fill='#fffbe8')
    full = im.resize((140, 240), Image.LANCZOS); full.putalpha(full.getchannel('A').point(lambda v: 255 if v > 110 else 0)); full.save(out / 'TWMSA0.png')
    # A twin jet on short final, gear down, nose to the right. Two frames for the beacon.
    for f in range(2):
        im = Image.new('RGBA', (1200, 400)); d = ImageDraw.Draw(im)
        d.polygon([(120, 170), (40, 30), (110, 30), (250, 160)], fill='#24407a'); d.polygon([(60, 70), (50, 46), (118, 46), (150, 76)], fill='#c4231c')
        d.rounded_rectangle((110, 140, 1090, 228), 44, fill='#c9ced6'); d.polygon([(1040, 144), (1160, 192), (1150, 206), (1040, 226)], fill='#c9ced6'); d.polygon([(110, 160), (60, 166), (150, 226), (260, 226)], fill='#c9ced6')
        d.rectangle((150, 196, 1100, 204), fill='#24407a'); d.rounded_rectangle((130, 208, 1080, 228), 10, fill='#7a808c'); d.rectangle((160, 146, 1040, 152), fill='#f4f6f8')
        for x in range(240, 1030, 24): d.rectangle((x, 168, x + 12, 184), fill=('#ffe6a0' if (x // 24) % 4 else '#4a5468'))
        d.polygon([(1080, 160), (1118, 172), (1118, 180), (1076, 178)], fill='#1a2230')
        d.polygon([(480, 206), (700, 206), (560, 262), (440, 262)], fill='#8d949f'); d.rounded_rectangle((560, 232, 690, 284), 22, fill='#9aa2ae'); d.ellipse((672, 236, 694, 280), fill='#22242c'); d.polygon([(90, 150), (200, 150), (140, 176), (70, 176)], fill='#8d949f')
        for x in (540, 970): d.line((x, 226, x, 306), fill='#6a7078', width=9); d.ellipse((x - 24, 290, x + 6, 320), fill='#17181c'); d.ellipse((x - 2, 290, x + 28, 320), fill='#17181c')
        d.ellipse((1012, 236, 1052, 270), fill='#fffdf0'); d.ellipse((700, 214, 736, 246), fill='#fffdf0'); d.ellipse((600, 124, 624, 146), fill='#ff3a2a' if f else '#6a1a14')
        im.resize((480, 160), Image.LANCZOS).convert('RGBA').save(out / f'TWJT{"AB"[f]}0.png'); q = Image.open(out / f'TWJT{"AB"[f]}0.png'); q.putalpha(q.getchannel('A').point(lambda v: 255 if v > 110 else 0)); q.save(out / f'TWJT{"AB"[f]}0.png')


if __name__ == '__main__':
    bridges(); oasis(); buildings(); overhead(); sprites()
