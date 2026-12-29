"""Textures for MAP18, Poplar Creek Bowl on Higgins Road in Hoffman Estates.

Every surface is painted at four times its map size, saved to indexed/hires,
then reduced to the map size in indexed/textures (the same pair the other late
levels use). The materials come from surfaceart.py's toolkit, so wood, steel and
signs share the light direction and grime of the Chapter 1 art. The lettering
and colors are invented for the game. They are not copied from a photo or logo.

Run it from anywhere with: python -I bowlart.py   (needs NumPy and Pillow)
"""
from pathlib import Path
import sys
import zlib
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from surfaceart import noise, grain, ramp, light, blur, grime, font, fit, rgb

BASE, HIRES = HERE / 'indexed' / 'textures', HERE / 'indexed' / 'hires'
K = 4
WALNUT = ['120704', '2a120a', '4a2413', '6d3a1e', '8f5630', 'b98050']
MAPLE = ['3a2008', '6b4016', '9c6828', 'c8954a', 'e6bd78', 'fbe3ac']
STEEL = ['0b0c10', '22252d', '454a55', '727985', 'a5adb8', 'e6ecf2']
CREAM, ORANGE, RUST, BROWN, TEAL, GOLD = '#f3e3bd', '#ee8a2a', '#c4481f', '#54260f', '#2c8f8a', '#ffc648'


def seed_of(name):
    return zlib.crc32(name.encode()) % 100000


def img(a):
    return Image.fromarray(np.uint8(np.clip(a, 0, 255)), 'RGB')


def arr(im):
    return np.asarray(im.convert('RGB'), float)


def save(name, picture, dirt=.2):
    """Grit, dirt, a 255 color palette, and both sizes."""
    w, h = picture.size
    s = seed_of(name)
    a = arr(picture)
    a = a * grime(w, h, s, dirt, bottom=.15)[..., None]
    coarse = np.repeat(np.repeat(grain(w // 2, h // 2, s + 1), 2, 0), 2, 1)
    a = a * (1 + (coarse - .5) * .09)[..., None]
    full = img(a)
    full.quantize(255, dither=Image.Dither.NONE).save(HIRES / (name + '.png'))
    small = full.resize((w // K, h // K), Image.Resampling.LANCZOS)
    small.quantize(255, dither=Image.Dither.NONE).save(BASE / (name + '.png'))


def wood(w, h, seed, stops, board=0, vertical=True, seam=.25):
    """Long streaky grain with board seams."""
    n = noise(w, h, (24, 2) if vertical else (2, 24), seed, 5)
    ring = .5 + .5 * np.sin(n * 34 + noise(w, h, 3, seed + 4, 2) * 9)
    t = .34 + n * .35 + ring * .13
    axis = np.arange(w)[None, :] if vertical else np.arange(h)[:, None]
    edge = np.ones((h, w))
    if board:
        r = np.random.default_rng(seed).random(200)
        t = t + (r[(axis // board) % 200] - .5) * .16
        d = np.minimum(axis % board, board - 1 - axis % board)
        edge = np.broadcast_to(np.clip(d / 5., seam, 1), (h, w))
    return ramp(t, stops) * edge[..., None]


def steel(w, h, seed, tone=.5):
    n = noise(w, h, (3, 60), seed, 3)
    return ramp(tone + (n - .5) * .22 + .12 * np.cos(np.arange(w)[None, :] / w * 9), STEEL)


def raised(im, box, color, depth=10, radius=0, sheen=.35):
    """A solid with a bright top-left edge, a dark lower-right edge and shade."""
    x0, y0, x1, y1 = map(int, box)
    w, h = x1 - x0, y1 - y0
    yy, xx = np.mgrid[:h, :w]
    f = 1.12 - .42 * yy / max(1, h) - .1 * xx / max(1, w)
    e = np.minimum(np.minimum(xx, w - 1 - xx), np.minimum(yy, h - 1 - yy))
    lit = (np.minimum(xx, yy) < depth) & (e < depth)
    dark = (np.minimum(w - 1 - xx, h - 1 - yy) < depth) & (e < depth)
    f = f + sheen * lit - .38 * (dark & ~lit)
    a = rgb(color)[None, None] * f[..., None]
    mask = Image.new('L', (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w - 1, h - 1), radius, fill=255)
    im.paste(img(a), (x0, y0), mask)


def shadow(im, box, radius=0, blur_by=14, amount=150, shift=(8, 14)):
    m = Image.new('L', im.size, 0)
    x0, y0, x1, y1 = box
    ImageDraw.Draw(m).rounded_rectangle((x0 + shift[0], y0 + shift[1], x1 + shift[0], y1 + shift[1]), radius, fill=amount)
    im.paste('black', mask=m.filter(ImageFilter.GaussianBlur(blur_by)))


def glow(im, mask, color, radius, gain=1.):
    m = mask.filter(ImageFilter.GaussianBlur(radius)).point(lambda v: min(255, int(v * gain)))
    tint = Image.composite(Image.new('RGB', im.size, color), Image.new('RGB', im.size), m)
    return ImageChops.screen(im, tint)


def neon(im, draw_fn, color, width=9):
    """draw_fn(draw, fill, width) draws the tube."""
    m = Image.new('L', im.size, 0)
    draw_fn(ImageDraw.Draw(m), 255, width)
    im = glow(im, m, color, 34, 1.5)
    im = glow(im, m, color, 10, 1.4)
    im.paste(color, mask=m)
    core = Image.new('L', im.size, 0)
    draw_fn(ImageDraw.Draw(core), 255, max(2, width // 3))
    im.paste('#fff6e4', mask=core.filter(ImageFilter.GaussianBlur(1)))
    return im


def letters(im, text, cx, cy, size, width, color, deep=10, lit=True):
    """Channel letters: a dark extruded side, a face and an inner glow."""
    f = fit(text, size, width)
    m = Image.new('L', im.size, 0)
    ImageDraw.Draw(m).text((cx, cy), text, font=f, fill=255, anchor='mm')
    side = Image.new('L', im.size, 0)
    for i in range(deep):
        side = ImageChops.lighter(side, ImageChops.offset(m, i, i))
    if lit:
        im = glow(im, m, color, 40, .8)
    im.paste('#160a07', mask=side)
    y = np.arange(im.height)[:, None] * np.ones((1, im.width))
    face = rgb(color)[None, None] * np.clip(1.14 - .5 * (y - cy + size / 2) / size, .6, 1.2)[..., None]
    im.paste(img(face), mask=m)
    inner = m.filter(ImageFilter.MinFilter(13)).filter(ImageFilter.GaussianBlur(5))
    im.paste('#fffbe8', mask=inner.point(lambda v: int(v * .55)))
    return im


def poplar(d, x, y, s, fill):
    """A Lombardy poplar: a tall flame of leaves on a short trunk, foot at y."""
    d.rectangle((x - 3 * s, y - 22 * s, x + 3 * s, y), fill=fill)
    r = np.random.default_rng(int(x * 3 + y))
    left, right = [], []
    for k in range(25):
        t = k / 24
        half = 19 * s * np.sin(np.pi * t ** .62) ** .8 + r.uniform(-1.6, 1.6) * s
        yy = y - (14 + 118 * (1 - t)) * s
        left.append((x - max(0, half), yy)); right.append((x + max(0, half), yy))
    d.polygon(left + right[::-1], fill=fill)


def creek(d, x, top, bottom, half):
    """Water catching the sun, winding toward the viewer."""
    n = 12
    mid = [(x + 26 * np.sin(k * .8), top + (bottom - top) * k / n, 5 + half * k / n) for k in range(n + 1)]
    d.polygon([(a - w, b) for a, b, w in mid] + [(a + w, b) for a, b, w in mid[::-1]], fill='#f6b65a')
    for a, b, w in mid[2::2]:
        d.line((a - w * .5, b, a + w * .3, b), fill='#fff0c2', width=3)


def pin(d, x, y, s, fill, band=None):
    pts = [(-4, -50), (-7, -46), (-8, -39), (-5, -30), (-5, -24), (-9, -13), (-13, 0), (-13, 13), (-8, 28),
           (8, 28), (13, 13), (13, 0), (9, -13), (5, -24), (5, -30), (8, -39), (7, -46), (4, -50)]
    d.polygon([(x + a * s, y + b * s) for a, b in pts], fill=fill)
    if band:
        for yy in (-29, -25):
            d.line((x - 5 * s, y + yy * s, x + 5 * s, y + yy * s), fill=band, width=max(2, round(2 * s)))


# --------------------------------------------------------------- outside
def marquee():
    w, h = 768 * K, 128 * K
    im = img(wood(w, h, 63, WALNUT, 132))
    raised(im, (0, 0, w, 40), '#c9a45a', 9)
    raised(im, (0, h - 46, w, h), '#8b6b38', 9)
    shadow(im, (150, 78, w - 150, h - 84), 90)
    raised(im, (150, 72, w - 150, h - 84), '#78200f', 14, 90)
    raised(im, (184, 100, w - 184, h - 112), '#3a0d0a', 8, 66)
    im = letters(im, 'POPLAR CREEK BOWL', w / 2 + 20, h / 2 - 6, 250, 1720, '#ffd27a', 12)
    d = ImageDraw.Draw(im)
    poplar(d, 420, 366, 1.9, '#ffd27a'); poplar(d, 520, 366, 1.5, '#e8a94a')
    pin(d, w - 420, 270, 2.6, '#fff4da', '#cf2f24'); pin(d, w - 335, 285, 2.2, '#ead9b6', '#cf2f24')
    for x in range(60, w - 30, 96):
        for y in (20, h - 23):
            m = Image.new('L', im.size, 0)
            ImageDraw.Draw(m).ellipse((x - 11, y - 11, x + 11, y + 11), fill=255)
            im.paste('#fff0b8', mask=m)
    bulbs = Image.new('L', im.size, 0)
    d = ImageDraw.Draw(bulbs)
    for x in range(60, w - 30, 96):
        for y in (20, h - 23):
            d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=255)
    im = glow(im, bulbs, '#ff9d3c', 20, 1.6)
    save('PKSIGN', im, .16)


def pylon():
    """The road sign: stacked boxes and poplars along the creek at dusk."""
    w, h = 256 * K, 224 * K
    im = Image.new('RGB', (w, h), '#0c0a10')
    raised(im, (40, 380, 150, h), '#5a5f68', 12); raised(im, (w - 150, 380, w - 40, h), '#5a5f68', 12)
    raised(im, (0, 0, w, 470), '#7d2412', 18, 40)
    sky = ramp(np.linspace(0, 1, 400)[:, None] * np.ones((1, w - 80)), ['1c1b46', '5b2a5c', 'c8502f', 'ffb04a'])
    im.paste(img(sky), (40, 34))
    d = ImageDraw.Draw(im)
    d.ellipse((w / 2 - 150, 160, w / 2 + 150, 460), fill='#ffd877')
    d.polygon([(40, 434), (40, 360), (260, 378), (520, 352), (w - 40, 382), (w - 40, 434)], fill='#1d1410')
    for x, t in ((120, 1.5), (215, 1.8), (w - 230, 1.7), (w - 130, 1.35)):
        poplar(d, x, 384, t, '#150c0a')
    creek(d, w / 2, 372, 434, 40)
    raised(im, (18, 440, w - 18, 660), '#efe0ba', 12, 16)
    im = letters(im, 'POPLAR CREEK', w / 2, 505, 120, w - 120, '#a12a16', 5, False)
    im = letters(im, 'BOWL', w / 2, 602, 100, w - 200, '#a12a16', 5, False)
    raised(im, (60, 676, w - 60, 850), '#1b1d25', 10, 10)
    d = ImageDraw.Draw(im)
    for i, t in enumerate(('LEAGUE NIGHT  COCKTAILS', 'PIZZA & PITCHERS')):
        d.text((w / 2, 724 + i * 76), t, font=fit(t, 62, w - 190), fill='#fff3cf', anchor='mm')
    save('PKPYLON', im, .18)


def glass_doors():
    """Two pairs of aluminium doors with the lit lobby behind them."""
    w, h = 256 * K, 128 * K
    glow_in = ramp(.45 + .5 * np.linspace(0, 1, h)[:, None] * np.ones((1, w)) + (noise(w, h, 4, 9, 3) - .5) * .25,
                   ['1a0f12', '4d2413', '96521f', 'e2a24a'])
    im = img(glow_in).filter(ImageFilter.GaussianBlur(5))
    d = ImageDraw.Draw(im)
    for x in range(60, w, 210):
        d.ellipse((x, 70, x + 90, 104), fill='#fff0bd')
    im = im.filter(ImageFilter.GaussianBlur(9))
    streak = Image.new('L', (w, h), 0)
    d = ImageDraw.Draw(streak)
    for x in range(-200, w, 256):
        d.polygon([(x + 190, 0), (x + 250, 0), (x + 90, h), (x + 30, h)], fill=60)
    im.paste('#bcd8ff', mask=streak.filter(ImageFilter.GaussianBlur(4)))
    for i in range(4):
        x = i * w // 4
        for b in ((x, 0, x + 26, h), (x + w // 4 - 26, 0, x + w // 4, h), (x, 0, x + w // 4, 30), (x, h - 60, x + w // 4, h)):
            raised(im, b, '#8d949f', 5)
        px = x + (w // 4 - 74 if i % 2 == 0 else 46)
        raised(im, (px, 230, px + 26, 390), '#e3c06a', 6, 12)
    d = ImageDraw.Draw(im)
    for i, t in enumerate(('OPEN', 'BOWLING', 'COCKTAILS', 'PULL')):
        d.text((i * w // 4 + w // 8, 170), t, font=fit(t, 44, 150), fill='#fff6dc', anchor='mm')
    save('PKDOOR', im, .1)


def brick():
    """Long roman brick, the way a 1963 plaza was faced."""
    w, h = 128 * K, 128 * K
    y, x = np.mgrid[:h, :w]
    bh, bw = 32, 128
    row = y // bh
    xx = (x + (row % 2) * (bw // 2)) % w
    d = np.minimum(np.minimum(xx % bw, bw - 1 - xx % bw), np.minimum(y % bh, bh - 1 - y % bh))
    r = np.random.default_rng(5).random(999)
    n = noise(w, h, 8, 3, 5)
    face = ramp(.42 + (r[(row * 37 + (xx // bw) * 11) % 999] - .5) * .45 + (n - .5) * .5,
                ['2a100a', '5b2415', '8a3c22', 'b4603a', 'd89464'])
    hgt = np.clip(d / 5., 0, 1) * .8 + n * .5
    face = face * light(hgt, 1.1)[..., None]
    mortar = ramp(.4 + n * .3, ['14100e', '37302a', '6a6054'])
    save('PKBRICK', img(np.where((d < 3)[..., None], mortar, face)), .3)


# ---------------------------------------------------------------- inside
def masking():
    """The mural over the pins: orange sunburst rays and a row of poplars."""
    w, h = 768 * K, 64 * K
    yy, xx = np.mgrid[:h, :w].astype(float)
    ang = np.degrees(np.arctan2(h * 1.35 - yy, xx - w / 2))
    bands = [rgb(c) for c in (BROWN, RUST, ORANGE, GOLD, CREAM, GOLD, ORANGE, RUST)]
    a = np.array(bands)[(np.floor(ang / 4.5).astype(int)) % 8]
    a = a * (.98 - .3 * np.abs(xx - w / 2)[..., None] / w)
    im = img(a)
    d = ImageDraw.Draw(im)
    d.ellipse((w / 2 - 190, 40, w / 2 + 190, 420), fill='#fff0c2')
    d.polygon([(0, h)] + [(x, h - 34 - 16 * np.sin(x / 190.) - 9 * np.sin(x / 71.)) for x in range(0, w + 8, 8)] + [(w, h)], fill='#2b1409')
    r = np.random.default_rng(4)
    for x in range(60, w, 150):
        if abs(x - w / 2) > 120:
            poplar(d, x + r.integers(-34, 34), 236, .85 + .35 * r.random(), '#2b1409')
    creek(d, w / 2, 214, h - 14, 70)
    raised(im, (0, 0, w, 14), '#c9a45a', 4); raised(im, (0, h - 14, w, h), '#6d532b', 4)
    save('PKMASK', im, .2)


def paneling():
    """Walnut paneling, a brass rail and a tufted orange kick band."""
    w, h = 128 * K, 128 * K
    im = img(wood(w, h, 21, WALNUT, 64))
    yy, xx = np.mgrid[:200, :w].astype(float)
    cell = 64
    u, v = (xx + yy) % cell / cell, (xx - yy) % cell / cell
    puff = np.sin(u * np.pi) * np.sin(v * np.pi)
    vinyl = rgb('#c2521d')[None, None] * (.42 + .85 * puff ** .6)[..., None]
    vinyl += 90 * (np.clip(puff - .86, 0, 1) * 4)[..., None]
    im.paste(img(vinyl), (0, h - 236))
    raised(im, (0, h - 250, w, h - 226), '#d8ac4e', 6)
    raised(im, (0, h - 40, w, h), '#16100e', 6)
    save('PKPANEL', im, .24)


def shoes():
    """Rental shoes, red and tan, one size to a slot."""
    w, h = 128 * K, 128 * K
    im = img(wood(w, h, 33, WALNUT))
    d = ImageDraw.Draw(im)
    r = np.random.default_rng(8)
    for j in range(4):
        for i in range(4):
            x, y = i * 128, j * 128
            d.rectangle((x + 10, y + 10, x + 118, y + 116), fill='#0c0604')
            if r.random() < .12:
                continue
            c = ('#a82a1f', '#d9b27c', '#23406f')[r.integers(3)]
            for k, col in ((0, c), (52, c)):
                px = x + 16 + k
                d.rounded_rectangle((px, y + 46, px + 42, y + 108), 18, fill='#120b08')
                d.rounded_rectangle((px + 3, y + 44, px + 39, y + 102), 16, fill=col)
                d.ellipse((px + 11, y + 48, px + 31, y + 76), fill='#1a0f0b')
                d.arc((px + 6, y + 46, px + 36, y + 98), 180, 300, fill='#fff0d8', width=3)
                d.text((px + 21, y + 90), str(r.integers(6, 14)), font=font(20), fill='#fff4dc', anchor='mm')
        raised(im, (0, j * 128 + 114, w, j * 128 + 128), '#a5713e', 4)
    for i in range(5):
        raised(im, (i * 128 - 6, 0, i * 128 + 6, h), '#8a5a2e', 4)
    save('PKSHOES', im)


def ball(im, x, y, r, color):
    yy, xx = np.mgrid[-r:r, -r:r].astype(float)
    q = (xx * xx + yy * yy) / r / r
    nz = np.sqrt(np.clip(1 - q, 0, 1))
    f = .16 + .95 * np.clip((-xx * .5 - yy * .6) / r + nz * .55, 0, 1.2)
    sw = noise(2 * r, 2 * r, 3, int(x * 7 + y), 3)
    a = rgb(color)[None, None] * (f * (.72 + .6 * sw))[..., None]
    spec = np.clip(1 - np.hypot(xx + r * .38, yy + r * .42) / (r * .3), 0, 1) ** 1.5
    a = a + 235 * spec[..., None]
    im.paste(img(a), (int(x - r), int(y - r)), Image.fromarray(np.uint8((q < 1) * 255)))
    d = ImageDraw.Draw(im)
    for dx, dy in ((.12, -.18), (.34, -.12), (.2, .16)):
        d.ellipse((x + dx * r - r * .09, y + dy * r - r * .09, x + dx * r + r * .09, y + dy * r + r * .09), fill='#050406')


def balls():
    w, h = 128 * K, 96 * K
    im = img(wood(w, h, 44, WALNUT))
    ImageDraw.Draw(im).rectangle((0, 0, w, h), fill='#120a08')
    r = np.random.default_rng(12)
    cols = ['#b0251e', '#1c4fa8', '#16171c', '#7a2590', '#1d8065', '#d86a19', '#2a2b33']
    for j in range(3):
        for i in range(4):
            ball(im, 64 + i * 128, 62 + j * 128, 52, cols[r.integers(len(cols))])
        raised(im, (0, 108 + j * 128, w, 128 + j * 128), '#c79a55', 5)
    save('PKBALLS', im)


def pinsetter():
    """The back of the machine: elevator wheel, belts, and pins in the pit."""
    w, h = 128 * K, 128 * K
    im = img(steel(w, h, 3, .36))
    raised(im, (0, 0, w, 70), '#2c6a58', 9); raised(im, (0, h - 60, w, h), '#2c6a58', 9)
    d = ImageDraw.Draw(im)
    d.text((w / 2, 34), 'KEEP HANDS CLEAR', font=font(38), fill='#ffe9a8', anchor='mm')
    d.ellipse((60, 86, 452, 478), fill='#07080b')
    for r, c in ((190, '#6b7280'), (178, '#1b1e25'), (128, '#4d545f'), (116, '#121419'), (44, '#aeb6c0'), (30, '#2a2e36')):
        d.ellipse((256 - r, 282 - r, 256 + r, 282 + r), fill=c)
    for k in range(10):
        a = k * np.pi / 5
        px, py = 256 + 152 * np.cos(a), 282 + 152 * np.sin(a)
        t = Image.new('RGBA', (120, 120), (0, 0, 0, 0))
        pin(ImageDraw.Draw(t), 60, 68, .92, '#f3ead2' if k % 3 else '#cfc3a6', '#b8261c')
        t = t.rotate(-np.degrees(a) - 90)
        im.paste(t.convert('RGB'), (int(px - 60), int(py - 60)), t.getchannel('A'))
    d.line((256, 282, 372, 160), fill='#22252c', width=20)
    raised(im, (14, 96, 52, h - 70), '#c23a22', 7); raised(im, (w - 52, 96, w - 14, h - 70), '#c23a22', 7)
    for x in (33, w - 33):
        for y in range(120, h - 80, 66):
            d.ellipse((x - 8, y - 8, x + 8, y + 8), fill='#f2c7a0'); d.ellipse((x - 5, y - 4, x + 9, y + 9), fill='#5a1a10')
    save('PKPINS', im, .4)


def gate():
    """The powered-down rack that hangs in front of the lane 13 pins."""
    w, h = 384 * K, 192 * K
    im = img(steel(w, h, 6, .3))
    for y in range(0, h, 64):
        raised(im, (0, y, w, y + 58), '#3a3f49', 8)
    for y0 in (0, h - 88):
        for x in range(-100, w, 150):
            ImageDraw.Draw(im).polygon([(x, y0 + 88), (x + 75, y0 + 88), (x + 145, y0), (x + 70, y0)], fill='#e8a91f')
    shadow(im, (330, 190, w - 330, 590), 20)
    raised(im, (330, 184, w - 330, 590), '#161821', 12, 20)
    im = letters(im, 'LANE 13', w / 2, 290, 160, 700, '#ff5b38', 6)
    im = letters(im, 'NO POWER', w / 2, 430, 90, 700, '#ffe9a8', 5, False)
    ImageDraw.Draw(im).text((w / 2, 526), 'BREAKER IS BEHIND THE PINS', font=fit('BREAKER IS BEHIND THE PINS', 54, 740), fill='#a8c7d8', anchor='mm')
    save('PKGATE', im, .35)


def wall_sign(name, w, h, text, color, tube, art=None):
    im = img(wood(w * K, h * K, seed_of(name), WALNUT))
    W, H = im.size
    raised(im, (0, 0, W, H), '#24110c', 10)
    raised(im, (18, 18, W - 18, H - 18), '#0f0a0d', 6)
    im = neon(im, lambda d, f, t: d.rounded_rectangle((38, 36, W - 38, H - 36), 34, outline=f, width=t), tube)
    im = letters(im, text, W / 2 + (60 if art else 0), H / 2 + 2, H * .5, W - (330 if art else 170), color, 6)
    if art:
        im = neon(im, art, '#ff8a3c', 9)
    save(name, im, .08)


def key_door():
    """Employees only: the blue door to the pin deck."""
    w, h = 256 * K, 128 * K
    im = img(steel(w, h, 9, .42))
    for x in (0, w // 2):
        raised(im, (x + 6, 6, x + w // 2 - 6, h), '#56606f', 12)
        raised(im, (x + 46, 300, x + w // 2 - 46, h - 40), '#465060', 8)
    raised(im, (90, 80, w - 90, 268), '#123a86', 12, 14)
    im = letters(im, 'PIN DECK', w / 2, 146, 110, w - 260, '#bfe0ff', 5)
    d = ImageDraw.Draw(im)
    d.text((w / 2, 230), 'STAFF KEY REQUIRED', font=font(44), fill='#ffffff', anchor='mm')
    for x in (w // 2 - 80, w // 2 + 44):
        raised(im, (x, 330, x + 36, 420), '#2d7df0', 7, 8)
        ImageDraw.Draw(im).ellipse((x + 11, 352, x + 25, 366), fill='#02060d')
        ImageDraw.Draw(im).rectangle((x + 15, 362, x + 21, 388), fill='#02060d')
    save('PKBLUE', im, .3)


def breaker():
    w, h = 128 * K, 96 * K
    im = img(steel(w, h, 12, .34))
    raised(im, (30, 16, w - 30, h - 16), '#5c6672', 12, 8)
    raised(im, (62, 48, w - 62, 118), '#101218', 5)
    im = letters(im, 'LANE 13', w / 2, 82, 56, 320, '#ffb52e', 3)
    raised(im, (176, 138, 336, 346), '#1b1d23', 9)
    raised(im, (222, 150, 290, 262), '#e23a24', 12, 10)
    d = ImageDraw.Draw(im)
    d.text((256, 316), 'OFF', font=font(40), fill='#ff6a4c', anchor='mm')
    for x in (108, 402):
        for y in (160, 220, 280, 330):
            d.ellipse((x - 14, y - 14, x + 14, y + 14), fill='#0b1a10'); d.ellipse((x - 9, y - 10, x + 6, y + 5), fill='#ff4a2c' if y < 200 else '#3b1510')
    save('PKBRKR', im, .3)


def washers():
    """Coin laundry front loaders; the last one is still going."""
    w, h = 192 * K, 96 * K
    im = Image.new('RGB', (w, h), '#1a1c22')
    for i in range(3):
        x = i * 256
        raised(im, (x + 4, 4, x + 252, h), '#dcd9c8', 9, 10)
        raised(im, (x + 20, 20, x + 236, 92), '#3b6f78', 6, 6)
        d = ImageDraw.Draw(im)
        d.text((x + 100, 56), '75c', font=font(40), fill='#fff2c4', anchor='mm')
        d.ellipse((x + 182, 34, x + 222, 74), fill='#e9e4d2'); d.line((x + 202, 54, x + 214, 40), fill='#26282c', width=5)
        for r, c in ((112, '#6f747c'), (102, '#d7dce2'), (86, '#0a0f16')):
            d.ellipse((x + 128 - r, 228 - r, x + 128 + r, 228 + r), fill=c)
        g = noise(172, 172, 4, i + 2, 4)
        wash = ramp(g, [['0b1826', '34506e', 'a83a30', 'e6d9c2'], ['0b1826', '1f4a5a', '88b4c0', 'f0f4f4'], ['0c0f1a', '3a2a5e', 'c0702c', 'f3e2b4']][i])
        m = Image.new('L', (172, 172), 0); ImageDraw.Draw(m).ellipse((4, 4, 167, 167), fill=255)
        im.paste(img(wash), (x + 42, 142), m)
        d.arc((x + 54, 154, x + 202, 302), 190, 260, fill='#e8f6ff', width=10)
    save('PKWASH', im, .22)


def shopfront():
    """The pro shop's case: shirts, bags, balls and a trophy on lit shelves."""
    w, h = 192 * K, 128 * K
    im = img(ramp(np.linspace(.9, .3, h)[:, None] * np.ones((1, w)), ['241109', '5a2f14', 'a86a2c', 'f0c274']))
    r = np.random.default_rng(31)
    for i, c in enumerate(('#b3271d', '#1f6c78', '#e39a24', '#3b2a78')):
        x = 96 + i * 192
        d = ImageDraw.Draw(im)
        d.polygon([(x - 34, 40), (x + 34, 40), (x + 78, 74), (x + 58, 110), (x + 42, 98), (x + 42, 214), (x - 42, 214), (x - 42, 98), (x - 58, 110), (x - 78, 74)], fill=c)
        d.rectangle((x + 6, 44, x + 24, 212), fill=CREAM); d.polygon([(x - 18, 40), (x + 18, 40), (x, 70)], fill='#1b0e09')
        d.text((x - 20, 120), ('PC', 'BO', 'WL', '13')[i], font=font(30), fill=CREAM, anchor='mm')
    for y in (228, 372):
        raised(im, (0, y, w, y + 16), '#d9b36a', 5)
    for i in range(6):
        ball(im, 64 + i * 128, 320, 50, ('#b0251e', '#1c4fa8', '#16171c', '#7a2590', '#1d8065', '#d86a19')[i])
    for i in range(4):
        x = 24 + i * 190
        raised(im, (x, 404, x + 140, h - 14), ('#20232c', '#7a1f16', '#1d4a68', '#54301a')[i], 9, 18)
        ImageDraw.Draw(im).arc((x + 40, 380, x + 100, 430), 180, 360, fill='#0d0b0b', width=9)
    for i in range(5):
        raised(im, (i * 192 - 6, 0, i * 192 + 6, h), '#9aa1ab', 4)
    raised(im, (0, 0, w, 16), '#9aa1ab', 4)
    save('PKSHOP', im, .1)


def carpet():
    """The loud one: orange orbs and teal hoops on brown."""
    w = h = 128 * K
    im = img(ramp(.35 + noise(w, h, 8, 2, 4) * .4, ['140907', '2a120d', '451f16', '633324']))
    r = np.random.default_rng(77)
    placed = []
    for _ in range(4000):
        x, y, q = r.integers(0, w), r.integers(0, h), r.choice([15, 21, 29, 38])
        if all(min(abs(x - a), w - abs(x - a)) ** 2 + min(abs(y - b), h - abs(y - b)) ** 2 > (q + c + 12) ** 2 for a, b, c in placed):
            placed.append((x, y, q))
    for k, (x, y, q) in enumerate(placed):
        color = ('#a85e22', '#1f625f', '#8a3216', '#a57f2e')[k % 4]
        for ox in (-w, 0, w):
            for oy in (-h, 0, h):
                d = ImageDraw.Draw(im)
                for f, c in ((1, color), (.66, '#2a120d'), (.32, '#b3a27e')):
                    d.ellipse((x - q * f + ox, y - q * f + oy, x + q * f + ox, y + q * f + oy), fill=c)
    a = arr(im)
    pile = np.repeat(np.repeat(r.random((h // 4, w // 4)), 4, 0), 4, 1)
    save('PKCARP', img(a * (.58 + .5 * pile)[..., None]), .3)


def lane_floor():
    w = h = 128 * K
    a = wood(w, h, 61, MAPLE, 32, seam=.72)
    gloss = 1 + .14 * np.sin(np.arange(w)[None, :] / w * np.pi * 2)
    save('PKLANE', img(a * gloss[..., None]), .12)


def racks():
    """Pins at rest for the lanes that are not lane 13, and unlucky lane 40."""
    src = Image.open(HIRES / 'LM18B.png').convert('RGB')
    w, h = 384 * K, 192 * K
    src = src.resize((w, h), Image.Resampling.LANCZOS)
    for name, text, face in (('PKRACK', 'BRUNSWICK', '#5a1f12'), ('PKRACKX', '40', '#1d4a52')):
        im = src.copy()
        raised(im, (int(w * .34), 14, int(w * .66), int(h * .27)), face, 10, 14)
        im = letters(im, text, w / 2, h * .145, 110 if text == '40' else 76, 420, '#ffdf9a', 5, False)
        if text == '40':
            im = img(arr(im) * .62)
        save(name, im, .1)


def poster():
    """League poster for the long brick wall outside."""
    w, h = 128 * K, 96 * K
    im = img(ramp(np.linspace(0, 1, h)[:, None] * np.ones((1, w)), ['3b1030', '9c2f24', 'ee8a2a', 'ffd27a']))
    d = ImageDraw.Draw(im)
    pin(d, 120, 214, 3.2, '#fff4da', '#cf2f24'); pin(d, 392, 214, 3.2, '#fff4da', '#cf2f24')
    ball(im, 256, 206, 92, '#1c4fa8')
    im = letters(im, 'LEAGUE NIGHT', w / 2, 60, 78, 440, '#fff0c2', 5, False)
    im = letters(im, 'EVERY TUESDAY', w / 2, 336, 50, 440, '#fff0c2', 4, False)
    for b in ((0, 0, w, 16), (0, h - 16, w, h), (0, 0, 16, h), (w - 16, 0, w, h)):
        raised(im, b, '#8d949f', 5)
    save('PKPOST', im, .12)


def pool():
    """The side of a coin-op pool table: walnut, brass corners, a ball return."""
    w, h = 128 * K, 40 * K
    im = img(wood(w, h, 71, WALNUT, vertical=False))
    raised(im, (0, 0, w, 34), '#6d3a1e', 8)
    raised(im, (0, 34, 40, h), '#c9a45a', 7); raised(im, (w - 40, 34, w, h), '#c9a45a', 7)
    raised(im, (170, 62, 342, 134), '#0c0706', 6, 10)
    for i, c in enumerate(('#e39a24', '#1c4fa8', '#b0251e')):
        ball(im, 206 + i * 50, 104, 22, c)
    save('PKPOOL', im)


def hint():
    """The lounge panel that is one shade off, with its brass rail rubbed bright."""
    im = Image.open(HIRES / 'PKPANEL.png').convert('RGB')
    a = arr(im) * np.array([.8, .92, 1.12])
    a[:, :6] *= .35; a[:, -6:] *= .35
    im = img(a)
    raised(im, (206, 262, 306, 286), '#ffe7a0', 5, 4)
    save('PKHINT', im, .1)


def pizza():
    """Deck ovens and a menu board behind the snack counter."""
    w, h = 256 * K, 128 * K
    im = img(steel(w, h, 17, .5))
    raised(im, (20, 14, w - 20, 190), '#2a1009', 10, 8)
    d = ImageDraw.Draw(im)
    im = letters(im, 'PIZZA & PITCHERS', w / 2, 62, 74, w - 120, '#ffb52e', 4)
    d = ImageDraw.Draw(im)
    for i, t in enumerate(('THIN CRUST 5.75   SAUSAGE 6.50', 'OLD STYLE PITCHER 4.00   POP .75')):
        d.text((w / 2, 122 + i * 40), t, font=fit(t, 34, w - 100), fill='#fbeccb', anchor='mm')
    for i in range(2):
        x = i * w // 2
        for y in (206, 356):
            raised(im, (x + 16, y, x + w // 2 - 16, y + 140), '#8d949e', 10, 6)
            fire = ramp(noise(400, 62, (9, 2), y + i, 4), ['1a0603', '7a1d08', 'ee7a1c', 'ffe08a'])
            im.paste(img(fire), (x + 56, y + 36))
            raised(im, (x + 60, y + 108, x + w // 2 - 60, y + 122), '#dfe4ea', 5, 6)
            ball(im, x + w // 2 - 34, y + 30, 11, '#c23a22')
    save('PKPIZZA', im, .28)


def main():
    marquee(); pylon(); glass_doors(); brick(); masking(); paneling(); shoes(); balls(); pinsetter(); gate()
    key_door(); breaker(); washers(); shopfront(); carpet(); lane_floor(); pizza(); racks(); hint(); poster(); pool()
    wall_sign('PKLOUNG', 256, 64, 'COCKTAILS', '#ffd27a', '#ff3f6e',
              lambda d, f, t: (d.line([(80, 74), (190, 74), (135, 142), (80, 74)], fill=f, width=t),
                               d.line([(135, 142), (135, 196)], fill=f, width=t), d.line([(98, 198), (172, 198)], fill=f, width=t)))
    wall_sign('PKPRO', 256, 64, 'PRO SHOP', '#ffe9c0', '#30c4d8')
    wall_sign('PKWASHS', 256, 64, 'COIN LAUNDRY', '#d8f4ff', '#4a8cff')
    wall_sign('PKTOKEN', 128, 48, 'ARCADE', '#ffd0f4', '#d24bff')


if __name__ == '__main__':
    main()
