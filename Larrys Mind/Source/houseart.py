"""Textures for MAP21, the party house on Tonne Road in Elk Grove Village.

A single-story 1950s builder ranch, the kind the village was founded with:
brick below, siding above, a picture window, an attached garage and a paneled
basement. No particular address. Painted with bowlart.py's toolkit at 4x.

Run it with: python -I houseart.py   (needs NumPy and Pillow)
"""
from pathlib import Path
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from surfaceart import noise, ramp, font, fit, rgb, light as shade
from bowlart import (HIRES, K, WALNUT, CREAM, img, arr, save, wood, steel, raised, shadow, neon, letters, seed_of, glow)

OAK = ['1a0c05', '3a1e0c', '6a3c18', '9a6228', 'c48d48', 'e8bf80']
AVOC, HARV, INK = '#5d6b2c', '#c98a24', '#17151a'


def grad(w, h, a, b, stops, seed=1, rough=.15):
    y = np.linspace(a, b, h)[:, None] * np.ones((1, w))
    return img(ramp(y + (noise(w, h, 5, seed, 4) - .5) * rough, stops))


def bricks(w, h, seed, bw=64, bh=24, stops=('2a100a', '5b2415', '8a3c22', 'b4603a', 'd89464')):
    y, x = np.mgrid[:h, :w]
    row = y // bh
    xx = (x + (row % 2) * (bw // 2)) % w
    d = np.minimum(np.minimum(xx % bw, bw - 1 - xx % bw), np.minimum(y % bh, bh - 1 - y % bh))
    r = np.random.default_rng(seed).random(999)
    n = noise(w, h, 8, seed, 5)
    face = ramp(.42 + (r[(row * 37 + (xx // bw) * 11) % 999] - .5) * .45 + (n - .5) * .5, list(stops))
    face = face * shade(np.clip(d / 4., 0, 1) * .8 + n * .5, 1.1)[..., None]
    return np.where((d < 2)[..., None], ramp(.4 + n * .3, ['1c1a18', '4a4540', '857d70']), face)


def siding(w, h, seed, color):
    y = np.arange(h)[:, None] * np.ones((1, w))
    f = .74 + .3 * (y % 40) / 40 - .5 * ((y % 40) < 4)
    return rgb(color)[None, None] * (f * (.86 + .28 * noise(w, h, (30, 4), seed, 4)))[..., None]


def curtains(w, h, seed, stops=('2a1206', '7a4216', 'd89a44', 'ffe6a6')):
    """A lit room behind drawn drapes."""
    x = np.arange(w)[None, :] * np.ones((h, 1))
    f = .62 + .2 * np.sin(x / 15. + 3 * noise(w, h, 3, seed, 2)) - .25 * np.linspace(0, 1, h)[:, None]
    gap = np.exp(-((x - w / 2) / (w * .09)) ** 2)
    return img(ramp(f + gap * .5, list(stops)))


def window(im, box, seed, panes=3):
    x0, y0, x1, y1 = map(int, box)
    raised(im, (x0 - 14, y0 - 14, x1 + 14, y1 + 18), '#e9e2cf', 8)
    im.paste(curtains(x1 - x0, y1 - y0, seed), (x0, y0))
    for i in range(1, panes):
        x = x0 + (x1 - x0) * i // panes
        raised(im, (x - 6, y0, x + 6, y1), '#e9e2cf', 3)
    raised(im, (x0, (y0 + y1) // 2 - 4, x1, (y0 + y1) // 2 + 4), '#e9e2cf', 2)


# --------------------------------------------------------------- outside
def ranch():
    """The house's own wall: brick below, siding above, plain and windowed."""
    for name, w in (('HMWALL', 128 * K), ('HMWIN', 256 * K)):
        h = 128 * K
        im = img(siding(w, h, seed_of(name), '#c8b98e'))
        im.paste(img(bricks(w, 210, 5)), (0, h - 210))
        raised(im, (0, h - 222, w, h - 204), '#d9d0b8', 5)
        raised(im, (0, 0, w, 34), '#6b4a2c', 8)
        if name == 'HMWIN':
            window(im, (150, 88, w - 150, 316), 3, 4)
            for x in (40, w - 116):
                raised(im, (x, 74, x + 76, 330), '#2f4a34', 6)
                for y in range(90, 316, 18):
                    ImageDraw.Draw(im).line((x + 12, y, x + 64, y), fill='#16261a', width=5)
        save(name, im, .22)


def front_door():
    w, h = 128 * K, 128 * K
    im = grad(w, h, .75, .4, ['2b0f0a', '5e1d12', '9b3420', 'd06a40'], 8)
    raised(im, (0, 0, w, h), '#8f2f1c', 18)
    for i in range(3):
        x = 86 + i * 120
        raised(im, (x, 56, x + 98, 170), '#e9c98a', 7)
        im.paste(curtains(74, 90, i), (x + 12, 68))
    for y in (208, 356):
        raised(im, (70, y, w - 70, y + 122), '#7a2616', 12)
    raised(im, (w - 58, 260, w - 26, 300), '#e6b84a', 6, 14)
    d = ImageDraw.Draw(im)
    raised(im, (196, 184, 320, 222), '#d8b46a', 4, 6); d.text((258, 203), '1957', font=font(30), fill=INK, anchor='mm')
    save('HMDOOR', im, .2)


def neighbors():
    """The other side of the street: ranch houses under street lights."""
    w, h = 768 * K, 128 * K
    im = grad(w, h, .1, .55, ['07080f', '12142a', '2a2444', '4a3256'], 4, .1)
    r = np.random.default_rng(57)
    d = ImageDraw.Draw(im)
    for _ in range(170):                                  # trees behind
        x, y, q = r.integers(0, w), 210 + r.integers(-70, 60), r.integers(40, 96)
        t = int(r.integers(12, 34)); d.ellipse((x - q, y - q, x + q, y + q), fill=(t // 2, t, t // 2 + 4))
    for i, c in enumerate(('#8a9a86', '#b9a478', '#9a7a6a', '#7f93a6')):
        x = i * 768 + 40
        wall = img(siding(690, 200, i, c) * .62)
        im.paste(wall, (x, 250))
        im.paste(img(bricks(690, 84, i + 3) * .6), (x, 366))
        d = ImageDraw.Draw(im)
        d.polygon([(x - 40, 256), (x + 90, 150), (x + 600, 150), (x + 730, 256)], fill='#241d1c')
        for k in range(6):
            d.line((x - 40 + k * 22, 256 - k * 18, x + 730 - k * 22, 256 - k * 18), fill='#120e0e', width=4)
        lit = i != 2
        window(im, (x + 60, 286, x + 250, 372), i + 7, 3)
        if not lit:
            d = ImageDraw.Draw(im); d.rectangle((x + 60, 286, x + 250, 372), fill='#0b0e18')
        raised(im, (x + 300, 278, x + 366, 450), ('#7a2418', '#214a52', '#3a4a26', '#5a3a1c')[i], 6)
        raised(im, (x + 420, 280, x + 660, 450), '#b9b3a2', 7)
        for y in range(316, 450, 36):
            ImageDraw.Draw(im).line((x + 428, y, x + 652, y), fill='#6f6a5e', width=4)
    lawn = ramp(noise(w, h - 448, (40, 6), 8, 4), ['0b1408', '1a2c10', '33481c'])
    im.paste(img(lawn), (0, 448))
    m = Image.new('L', im.size, 0)
    for x in range(380, w, 768):
        ImageDraw.Draw(im).line((x + 330, 450, x + 330, 90), fill='#0c0d10', width=10)
        ImageDraw.Draw(m).ellipse((x + 306, 74, x + 354, 112), fill=255)
    im = glow(im, m, '#ffb458', 60, 1.6); im.paste('#ffe9b0', mask=m)
    save('HMSTRT', im, .14)


def cinder():
    w = h = 128 * K
    save('HMCIND', img(bricks(w, h, 9, 128, 64, ('26282c', '4a4d52', '74777a', '9a9c9a', 'bfc0ba'))), .3)


def pool():
    w = h = 128 * K
    y, x = np.mgrid[:h, :w] / w * 2 * np.pi
    a = sum(np.sin(k * x + 1.7 * np.sin(j * y + k) + j) * np.sin(j * y + 1.4 * np.sin(k * x - j)) for k, j in ((2, 3), (3, 2), (4, 5), (5, 3)))
    c = np.exp(-(a / .32) ** 2)
    save('HMPOOL', img(ramp(.3 + .42 * c + (noise(w, h, 4, 6, 4) - .5) * .25, ['02283c', '06607c', '18a4b8', '7ce4e4', 'f0ffff'])), .1)


def roof():
    w, h = 128 * K, 112 * K
    y, x = np.mgrid[:h, :w]
    row = y // 32
    xx = (x + (row % 2) * 24) % w
    r = np.random.default_rng(3).random(999)
    f = .3 + (r[(row * 29 + xx // 48) % 999] - .5) * .3 + .3 * (y % 32) / 32 + (noise(w, h, 9, 8, 5) - .5) * .4
    f = np.where((xx % 48 < 3) | (y % 32 < 4), f * .35, f) * (.7 + .5 * y / h)
    im = img(ramp(f, ['0c0a0a', '2c2320', '5a463a', '8a6e58', 'b89a80']))
    raised(im, (0, h - 34, w, h), '#d9d0b8', 7)
    raised(im, (0, 0, w, 14), '#2c2320', 5)
    save('HMROOF', im, .22)


def hearth():
    w, h = 128 * K, 128 * K
    im = img(bricks(w, h, 31))
    raised(im, (0, 190, w, 222), '#9a6228', 8)
    raised(im, (96, 282, w - 96, h - 20), '#171210', 10)
    y, x = np.mgrid[:190, :300]
    n = noise(300, 190, (7, 3), 5, 5)
    f = np.clip(1.5 * y / 190 - 1.1 * np.abs(x / 150 - 1) ** 1.6 + (n - .5) * 1.5 - .15, 0, 1)
    im.paste(img(ramp(f, ['0c0605', '5a1004', 'd83c08', 'ffa020', 'fff0a8'])), (106, 292))
    for i in range(3):
        raised(im, (130 + i * 60, 450 - 12 * (i % 2), 250 + i * 60, 478 - 12 * (i % 2)), '#4a2a14', 6, 12)
    d = ImageDraw.Draw(im)
    for i, c in enumerate(('#ffd25e', '#1f7ac0', '#f4efe0', '#c5281c')):
        raised(im, (70 + i * 102, 126, 130 + i * 102, 190), '#c98a24', 5)
        d.rectangle((80 + i * 102, 136, 120 + i * 102, 180), fill=c); d.ellipse((90 + i * 102, 142, 110 + i * 102, 162), fill='#3a2210')
    save('HMHRTH', im, .25)


def shed_door():
    w, h = 128 * K, 128 * K
    im = img(wood(w, h, 78, ['8a8474', 'b8b09a', 'd8d0ba', 'ece6d4', 'fffaf0'], 64))
    for x0 in (0, w // 2):
        x1 = x0 + w // 2
        for b in ((x0, 0, x1, 34), (x0, h - 34, x1, h), (x0, 0, x0 + 30, h), (x1 - 30, 0, x1, h), (x0, h // 2 - 16, x1, h // 2 + 16)):
            raised(im, b, '#a93c26', 7)
    raised(im, (w // 2 - 34, 230, w // 2 - 12, 316), '#22252c', 5, 5); raised(im, (w // 2 + 12, 230, w // 2 + 34, 316), '#22252c', 5, 5)
    im = letters(im, 'POOL STUFF', w / 2, 104, 72, 420, '#3a1008', 0, False)
    save('HMSHDR', im, .3)


def street_sign():
    w, h = 128 * K, 40 * K
    im = grad(w, h, .7, .5, ['05210f', '0f4a24', '1c7a3c', '4ab06a'], 3)
    raised(im, (0, 0, w, h), '#176b36', 8, 10)
    im = letters(im, 'TONNE RD', w / 2, h / 2 + 2, 100, w - 70, '#f4f6ee', 3, False)
    save('HMSIGN', im, .2)


def shed():
    w, h = 128 * K, 128 * K
    im = img(wood(w, h, 77, ['1a0705', '4a140c', '7d2416', 'a93c26', 'cf6a48'], 64))
    for b in ((0, 0, w, 40), (0, h - 40, w, h), (0, 0, 40, h), (w - 40, 0, w, h)):
        raised(im, b, '#e4dcc6', 7)
    d = ImageDraw.Draw(im)
    d.line((40, h - 40, w - 40, 40), fill='#6a6352', width=44); d.line((40, h - 40, w - 40, 40), fill='#e4dcc6', width=34)
    save('HMSHED', im, .35)


# ---------------------------------------------------------------- inside
def wallpaper():
    """Living room: gold damask over an oak chair rail and shag-high base."""
    w = h = 128 * K
    y, x = np.mgrid[:h, :w]
    t = np.sin(x / w * 8 * np.pi) * np.sin(y / h * 8 * np.pi) + .5 * np.cos(x / w * 16 * np.pi) * np.cos(y / h * 8 * np.pi)
    im = img(ramp(.62 + .12 * np.tanh(t * 4) + (noise(w, h, 6, 3, 4) - .5) * .14, ['3a2a0e', '7a5a1e', 'b08c3c', 'dcc078', 'f4e4b4']))
    im.paste(img(wood(w, 190, 41, OAK, 64)), (0, h - 190))
    raised(im, (0, h - 200, w, h - 176), '#9a6228', 6)
    raised(im, (0, h - 36, w, h), '#6a3c18', 6)
    save('HMPAPR', im, .22)


def kitchen():
    """Oak cabinets, a harvest gold range, an avocado fridge and a sink."""
    w, h = 384 * K, 136 * K
    im = grad(w, h, .8, .6, ['4a3a20', '8a7442', 'd6c488', 'f6ecc4'], 9)
    y, x = np.mgrid[:h, :w]
    tile = np.minimum(np.minimum(x % 48, 47 - x % 48), np.minimum(y % 48, 47 - y % 48)) < 2
    im = img(np.where(tile[..., None], arr(im) * .7, arr(im)))
    grain = img(wood(w, h, 52, OAK))

    def cabinet(b):
        im.paste(grain.crop(b), b[:2])
        x0, y0, x1, y1 = b
        for a in ((x0, y0, x1, y0 + 14), (x0, y1 - 14, x1, y1), (x0, y0, x0 + 14, y1), (x1 - 14, y0, x1, y1)):
            raised(im, a, '#8a5626', 4)
        raised(im, (x1 - 34, (y0 + y1) // 2 - 16, x1 - 24, (y0 + y1) // 2 + 16), '#d8b46a', 3, 4)
    for k in range(9):
        if k not in (2, 5):
            cabinet((330 + k * 134, 14, 330 + k * 134 + 126, 178))
    for k in range(9):
        cabinet((330 + k * 134, 356, 330 + k * 134 + 126, h - 24))
    raised(im, (320, 318, w, 354), '#e8dcc0', 8)
    # fridge
    raised(im, (20, 20, 306, h - 10), AVOC, 18, 22)
    ImageDraw.Draw(im).line((26, 190, 300, 190), fill='#22280e', width=8)
    for q in (120, 212):
        raised(im, (264, q, 284, q + 60 + (q > 200) * 90), '#d8dde4', 5, 6)
    r = np.random.default_rng(4)
    for k in range(7):                                    # magnets and a list
        a, b = 60 + r.integers(0, 150), 220 + r.integers(0, 130)
        raised(im, (a, b, a + 34, b + 30), ('#f4efe0', '#c5281c', '#ffd25e', '#1f7ac0')[k % 4], 3)
    # range and hood
    x = 330 + 2 * 134
    raised(im, (x - 4, 110, x + 130, 178), HARV, 9)
    raised(im, (x - 6, 262, x + 130, h - 20), HARV, 10)
    d = ImageDraw.Draw(im)
    raised(im, (x + 14, 384, x + 112, 470), '#1a1512', 7)
    for k in range(4):
        d.ellipse((x + 10 + k * 28, 280, x + 28 + k * 28, 298), fill='#1a1512')
    d.ellipse((x + 20, 308, x + 60, 322), fill='#ff5a24'); d.ellipse((x + 72, 308, x + 112, 322), fill='#241c18')
    # window over the sink
    x = 330 + 5 * 134
    window(im, (x + 10, 60, x + 118, 226), 6, 2)
    raised(im, (x - 30, 306, x + 150, 330), '#c9d0d8', 6)
    d = ImageDraw.Draw(im); d.arc((x + 40, 244, x + 90, 330), 180, 350, fill='#dfe4ea', width=10)
    raised(im, (0, h - 24, w, h), '#241408', 5)
    save('HMKITC', im, .2)


def lino():
    w = h = 128 * K
    y, x = np.mgrid[:h, :w]
    u = ((x // 64) + (y // 64)) % 2
    a = np.where(u[..., None], rgb('#b9a060'), rgb('#7a4a24')) * (.82 + .3 * noise(w, h, 9, 3, 5))[..., None]
    e = np.minimum(np.minimum(x % 64, 63 - x % 64), np.minimum(y % 64, 63 - y % 64)) < 2
    save('HMLINO', img(np.where(e[..., None], a * .6, a)), .3)


def shag():
    w = h = 128 * K
    r = np.random.default_rng(12)
    n = r.random((h // 2, w // 2)); n = np.repeat(np.repeat(n, 2, 0), 2, 1)
    f = np.asarray(img(np.repeat((n * 255)[..., None], 3, 2)).filter(ImageFilter.GaussianBlur(1.6)).convert('L'), float) / 255
    save('HMSHAG', img(ramp(.1 + f * .9 + (noise(w, h, 5, 5, 4) - .5) * .25, ['2a1204', '6a3208', 'b05c14', 'dc8a30', 'f4b868'])), .25)


def garage():
    """Pegboard, tools, paint cans and hockey sticks over a workbench."""
    w, h = 256 * K, 128 * K
    im = grad(w, h, .62, .45, ['2a261e', '5c5442', '948a70', 'c4baa0'], 11)
    raised(im, (30, 24, w - 30, 280), '#a9743c', 8)
    d = ImageDraw.Draw(im)
    for y in range(44, 272, 20):
        for x in range(46, w - 40, 20):
            d.ellipse((x - 2, y - 2, x + 2, y + 2), fill='#3a2210')
    for i in range(5):                                    # wrenches
        x = 90 + i * 44
        raised(im, (x, 70, x + 12, 170 + i * 14), '#c9ced6', 3, 5); d.ellipse((x - 9, 52, x + 21, 82), fill='#c9ced6'); d.ellipse((x - 1, 50, x + 13, 68), fill='#7a5228')
    d.polygon([(350, 90), (560, 120), (560, 170), (350, 200)], fill='#c9ced6'); raised(im, (550, 100, 620, 196), '#8a3a1c', 8, 12)
    raised(im, (670, 74, 690, 240), '#b07a3c', 4); raised(im, (636, 60, 736, 100), '#5a5f68', 7)
    for i in range(3):
        d.line((800 + i * 40, 262, 850 + i * 40, 44), fill=('#d8b46a', '#b3271d', '#d8b46a')[i], width=12)
        d.line((800 + i * 40, 262, 760 + i * 40, 270), fill='#1a1512', width=14)
    im.paste(img(wood(w, 60, 61, OAK, vertical=False)), (0, 330)); raised(im, (0, 326, w, 340), '#c48d48', 4)
    for i in range(9):
        x = 40 + i * 108
        raised(im, (x, 268, x + 62, 328), ('#e8e2d0', '#8d949e', '#c5281c', '#1f7a8d')[i % 4], 7, 6)
    im.paste(img(np.zeros((h - 390, w, 3)) + rgb('#17130f')), (0, 390))
    for i in range(4):
        raised(im, (20 + i * 254, 400, 250 + i * 254, h - 8), ('#6a3c18', '#b3271d', '#8a6a3c', '#3a4a5a')[i], 9)
    save('HMGARG', im, .4)


def laundry():
    """Washer, dryer, water heater, furnace and a slop sink."""
    w, h = 256 * K, 128 * K
    y, x = np.mgrid[:h, :w]
    im = img(bricks(w, h, 9, 128, 64, ('26282c', '4a4d52', '74777a', '9a9c9a', 'bfc0ba')))
    for i, c in enumerate(('#e9e6da', '#e9e6da')):
        x0 = 24 + i * 190
        raised(im, (x0, 250, x0 + 180, h - 8), c, 9, 8); raised(im, (x0, 206, x0 + 180, 256), '#d2cdbc', 7, 6)
        d = ImageDraw.Draw(im); d.ellipse((x0 + 20, 216, x0 + 48, 244), fill='#2a2a2e'); d.ellipse((x0 + 126, 216, x0 + 154, 244), fill='#2a2a2e')
    raised(im, (240, 310, 360, 430), '#c9c4b2', 7, 40)
    raised(im, (440, 120, 590, h - 10), '#d8d2bf', 14, 60); raised(im, (478, 380, 552, 440), '#3a3c42', 5)
    raised(im, (640, 70, 850, h - 6), '#6b7a72', 12, 6)
    for k in range(6):
        ImageDraw.Draw(im).line((670, 330 + k * 18, 820, 330 + k * 18), fill='#1c2420', width=7)
    d = ImageDraw.Draw(im); d.rectangle((690, 200, 800, 280), fill='#160a06')
    im.paste(img(ramp(noise(106, 76, (9, 2), 3, 4), ['0a1430', '1a4ac0', '58a8ff', 'e8f6ff'])), (692, 202))
    for a in ((515, 0, 535, 124), (730, 0, 790, 74), (0, 20, w, 40)):
        raised(im, a, '#a8aeb4', 6)
    raised(im, (880, 270, 1010, 380), '#dcd8c8', 9, 6)
    for xx in (892, 984):
        raised(im, (xx, 380, xx + 14, h), '#8d949e', 3)
    save('HMWASH', im, .42)


def bedroom():
    """A bedroom nobody has touched since he moved out: posters and trophies."""
    w, h = 256 * K, 128 * K
    y, x = np.mgrid[:h, :w]
    a = np.where(((x // 32) % 4 == 0)[..., None], rgb('#25466a'), rgb('#6f93b0')) * (.76 + .3 * noise(w, h, 6, 21, 4))[..., None]
    im = img(a)
    raised(im, (0, h - 40, w, h), '#e6e0cf', 6)
    for i, (t, s, c, q) in enumerate((('SKID ROAD', 'LIVE AT THE HORIZON', '#141018', '#ff4b34'), ('TURBO', '0-60 EVENTUALLY', '#7a1f16', '#ffd25e'), ('SOX', 'SOUTH SIDE', '#101318', '#e8ecf0'))):
        x0 = 50 + i * 230
        raised(im, (x0, 60 + 14 * (i % 2), x0 + 190, 316 + 14 * (i % 2)), c, 5)
        im = letters(im, t, x0 + 95, 116 + 14 * (i % 2), 60, 160, q, 3, False)
        d = ImageDraw.Draw(im)
        d.polygon([(x0 + 30, 250), (x0 + 95, 160 + 10 * i), (x0 + 160, 250)], fill=q); d.ellipse((x0 + 64, 196, x0 + 126, 258), fill=c)
        d.text((x0 + 95, 288), s, font=fit(s, 28, 160), fill='#f2ead4', anchor='mm')
    raised(im, (752, 230, 1004, 256), '#9a6228', 5)
    d = ImageDraw.Draw(im)
    for k in range(4):
        xx = 784 + k * 58; q = 56 + 16 * (k % 2)
        d.polygon([(xx - 20, 226 - q), (xx + 20, 226 - q), (xx + 8, 196), (xx - 8, 196)], fill='#ffc648'); d.rectangle((xx - 5, 194, xx + 5, 214), fill='#c98a14'); d.rectangle((xx - 18, 212, xx + 18, 230), fill='#3a1e0c')
    raised(im, (770, 300, 990, 470), '#2a1a10', 8)
    for k in range(3):
        raised(im, (782, 314 + k * 50, 978, 356 + k * 50), '#6a3c18', 6)
    save('HMROOM', im, .24)


def console_tv():
    w, h = 96 * K, 64 * K
    im = img(wood(w, h, 63, OAK, vertical=False))
    raised(im, (0, 0, w, 14), '#c48d48', 5)
    raised(im, (24, 24, 276, 212), '#1a1512', 9, 26)
    st = np.random.default_rng(3).random((84, 116)); st = np.repeat(np.repeat(st, 2, 0), 2, 1)
    m = Image.new('L', (232, 168), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, 231, 167), 34, fill=255)
    im.paste(img(ramp(st * .8 + .1, ['0c1420', '30485a', '8aa8b0', 'eef6f4'])), (34, 34), m)
    d = ImageDraw.Draw(im)
    for y in (50, 104):
        d.ellipse((300, y, 344, y + 44), fill='#d8b46a'); d.ellipse((308, y + 8, 336, y + 36), fill='#3a2210')
    for y in range(160, 210, 10):
        d.line((296, y, 350, y), fill='#1a1009', width=4)
    save('HMTV', im, .2)


def bar():
    """The basement bar: knotty pine, bottles, a mirror and a beer light."""
    w, h = 256 * K, 128 * K
    im = img(wood(w, h, 71, OAK, 64))
    raised(im, (90, 40, w - 90, 300), '#3a1e0c', 12)
    im.paste(img(ramp(.35 + noise(w - 220, 220, 3, 9, 3) * .4, ['0a0d14', '24303c', '5a7484', 'b0c8cc'])), (110, 60))
    im = letters(im, 'OLD STYLISH', w / 2, 120, 76, 620, '#ffce54', 5)
    im = neon(im, lambda d, f, t: d.rounded_rectangle((170, 74, w - 170, 168), 30, outline=f, width=t), '#ff4030', 9)
    r = np.random.default_rng(22)
    d = ImageDraw.Draw(im)
    for y in (288, 420):
        x = 100
        while x < w - 130:
            c = ('#2c5a2a', '#7a3a12', '#c98a24', '#a8b8bc', '#7a1a18')[r.integers(5)]
            q = int(r.integers(70, 104)); t = int(r.integers(24, 36))
            raised(im, (x, y - q + 30, x + t, y), c, 5, 5); raised(im, (x + t // 2 - 5, y - q, x + t // 2 + 5, y - q + 34), c, 3)
            raised(im, (x + 3, y - 38, x + t - 3, y - 14), '#efe4c4', 2); x += t + int(r.integers(6, 16))
        raised(im, (60, y, w - 60, y + 16), '#c48d48', 5)
    save('HMBAR', im, .24)


def doors():
    w, h = 128 * K, 128 * K
    im = img(wood(w, h, 81, OAK))
    raised(im, (0, 0, w, 16), '#c48d48', 5)
    for b in ((50, 210, 230, h - 40), (282, 210, w - 50, h - 40)):
        raised(im, b, '#7d4c22', 11)
    raised(im, (56, 44, w - 56, 176), '#123a86', 10, 10)
    im = letters(im, 'BASEMENT', w / 2, 92, 74, 360, '#bfe0ff', 4)
    ImageDraw.Draw(im).text((w / 2, 146), 'KEEP OUT   PARTY', font=font(34), fill='white', anchor='mm')
    raised(im, (w - 60, 250, w - 22, 330), '#2d7df0', 7, 8)
    d = ImageDraw.Draw(im); d.ellipse((w - 49, 268, w - 33, 284), fill='#02060d'); d.rectangle((w - 45, 280, w - 37, 306), fill='#02060d')
    save('HMBLUE', im, .22)
    # Hollow bedroom door with his old sign still on it.
    im = img(wood(w, h, 83, OAK))
    for b in ((60, 40, 236, 200), (276, 40, w - 60, 200), (60, 236, 236, h - 36), (276, 236, w - 60, h - 36)):
        raised(im, b, '#8a5626', 11)
    raised(im, (w - 54, 250, w - 22, 286), '#e6b84a', 6, 14)
    raised(im, (150, 110, w - 150, 190), '#ffd25e', 5); d = ImageDraw.Draw(im)
    d.text((w / 2, 150), 'KNOCK FIRST', font=fit('KNOCK FIRST', 50, 190), fill=INK, anchor='mm')
    save('HMIDR', im, .22)
    # Patio slider: dark yard in the glass, aluminium frame.
    im = grad(w, h, .5, .2, ['07090f', '101a24', '20343c', '3a5a58'], 7)
    d = ImageDraw.Draw(im)
    for x in (60, 320):
        d.polygon([(x + 60, 0), (x + 120, 0), (x + 10, h), (x - 50, h)], fill='#2e4650')
    im = im.filter(ImageFilter.GaussianBlur(4))
    for b in ((0, 0, w, 24), (0, h - 28, w, h), (0, 0, 24, h), (w - 24, 0, w, h), (w // 2 - 18, 0, w // 2 + 18, h)):
        raised(im, b, '#aeb6bf', 6)
    raised(im, (w // 2 + 26, 230, w // 2 + 40, 300), '#22252c', 3, 5)
    save('HMPATI', im, .14)
    # One sheet of basement paneling with the nails backed out.
    im = Image.open(HIRES / 'LOWOOD.png').convert('RGB').resize((w, h), Image.Resampling.LANCZOS)
    a = arr(im) * np.array([.82, .92, 1.1]); a[:, :7] *= .3; a[:, -7:] *= .3
    im = img(a); d = ImageDraw.Draw(im)
    for x in (26, w - 26):
        for y in range(40, h, 90):
            d.ellipse((x - 6, y - 6, x + 6, y + 6), fill='#ffe7a0')
    save('HMHINT', im, .1)


def bed():
    w, h = 128 * K, 40 * K
    im = img(np.where((((np.mgrid[:h, :w][1] // 40) + (np.mgrid[:h, :w][0] // 40)) % 2)[..., None], rgb('#8f2f24'), rgb('#22324c')) * (.7 + .4 * noise(w, h, (4, 9), 6, 4))[..., None])
    raised(im, (0, h - 52, w, h), '#6a3c18', 7)
    raised(im, (0, 0, w, 22), '#e9e2cf', 6)
    save('HMBED', im, .2)


if __name__ == '__main__':
    ranch(); front_door(); neighbors(); street_sign(); shed(); cinder(); pool(); roof(); hearth(); shed_door(); wallpaper(); kitchen(); lino(); shag(); garage()
    laundry(); bedroom(); console_tv(); bar(); doors(); bed()
