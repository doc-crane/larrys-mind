"""Paints the MAP07 Medieval Times art into indexed, in the Chapter 1 style.

Same toolkit and look as surfaceart.py: every material is shaded from a lit
height map with the sun at the upper left, worn with grime and pixel grit and
quantized to about 255 colours. Signs use the Art.ps1 layout (black band,
dashed rails, Impact) and key doors sit on the RMPIPE steel like every
Chapter 1 key door. Props are painted four times over size and shrunk like
propart.py, so they sit next to the digitized enemies.

References for the shapes and colours:
  * Medieval Times Schaumburg (2001 N Roselle Rd): tan cut-stone castle,
    square towers with crenellations, red and gold pennants, a portcullis
    over the main doors and a backlit marquee.
  * The arena: raked tan sand, a painted wooden barrier with heraldic
    shields, bench seating in six colour sections (red, blue, yellow, green,
    black and white, red and yellow), timber trusses overhead.
  * Castle stone: coursed ashlar, sandstone colours, lime mortar.
  * Stables: board-and-batten stalls, straw over packed dirt.
  * Iron maiden: the Nuremberg replica type, painted wooden case, spikes
    inside the doors.

Run it from anywhere with: python -I castleart.py   (needs NumPy and Pillow)
"""
from pathlib import Path
import sys
import zlib
import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import surfaceart as sa
from surfaceart import (noise, grain, ramp, light, edge_distance, bevel, tid_jitter, grime, dither_tex,
                        rgb, save, planks, metal_panels, detailed_sign, key_sign, dirt, floor_tiles, blur)
import propart as pa

SAND_STONE = ['20160f', '4a3826', '7a6246', 'a68c68', 'cdb48c', 'efdcb8']
GREY_STONE = ['0d0c0e', '26232a', '45404a', '6a6470', '958e96', 'c4bec2']
DUNGEON = ['050506', '141316', '25222a', '3b3640', '5a5462', '857f8a']
TIMBER = ['140906', '311a10', '57301c', '7e4a2a', 'a86c3e', 'd29a62']
IRON = ['060608', '15161a', '2a2c32', '474a52', '737880', 'b0b4ba']
SANDS = ['3a2a16', '6e5232', '9c7c50', 'c2a272', 'dcc296', 'f4e2bc']


def ashlar(name, stops, seed, w=128, h=128, course=24, length=(28, 56), mortar='2a241c', rough=.5, out=True):
    """Coursed cut stone: courses of equal height, stones of random length,
    each block bevelled and lit from the upper left."""
    r = np.random.default_rng(seed)
    sid = np.zeros((h, w), int)
    dist = np.zeros((h, w))
    rows = h // course
    k = 0
    for row in range(rows):
        y0 = row * course
        x = -int(r.integers(0, length[1]))
        cuts = []
        while x < w:
            if x >= 0:
                cuts.append(x)
            x += int(r.integers(length[0], length[1] + 1))
        if not cuts or cuts[0] != 0 and x - w < length[0]:
            pass
        cuts = sorted(set(cuts)) or [0]
        cuts.append(cuts[0] + w)
        for a, b in zip(cuts, cuts[1:]):
            k += 1
            xs = np.arange(a, b) % w
            for yy in range(y0, y0 + course):
                fy = min(yy - y0, y0 + course - 1 - yy)
                fx = np.minimum(np.arange(a, b) - a, b - 1 - np.arange(a, b))
                sid[yy, xs] = k
                dist[yy, xs] = np.minimum(fx, fy)
    n = noise(w, h, 4, seed, 5)
    pits = noise(w, h, 16, seed + 3, 3)
    jit = np.random.default_rng(seed + 1).random(k + 2)[sid] - .5
    hgt = bevel(dist, 3) * .9 + n * rough * .6 + (pits - .5) * rough * .5
    t = .5 + jit * .3 + (n - .5) * .45
    col = ramp(t, stops) * light(hgt * 1.4, 1.0)[..., None]
    joint = dist < 1
    col = np.where(joint[..., None], rgb(mortar) * (.8 + .4 * n[..., None]), col)
    col = col * (1 - .3 * np.exp(-dist / 1.4))[..., None]
    col = col * grime(w, h, seed + 2, .3, bottom=.3)[..., None]
    if out:
        save(name, dither_tex(col, seed, 7))
    return col


def stone_with(name, base, draw, seed):
    """An ashlar wall with something drawn over it at four times the size."""
    h, w = base.shape[:2]
    c = pa.Canvas(w, h)
    draw(c)
    over = c.im.resize((w, h), Image.LANCZOS)
    a = np.asarray(over).astype(float)
    al = a[..., 3:] / 255
    col = base * (1 - al) + a[..., :3] * al
    save(name, dither_tex(col, seed, 5))


def castle_front():
    """MTCASTL: the castle front over the lot, 384 tall so the crenellations
    meet the night sky at the top of the wall."""
    w, h = 128, 384
    body = ashlar(None, SAND_STONE, 701, w, h, 24, (24, 60), out=False)
    def draw(c):
        # crenellations against the night sky
        sky = (10, 14, 34)
        c.rect(0, 0, w, 22, sky)
        for x in range(0, w, 32):
            c.rect(x + 16, 0, 16, 22, (0, 0, 0, 0))
        c.rect(0, 0, w, 22, (0, 0, 0, 0))
        for x in range(0, w, 32):
            c.rect(x, 0, 16, 22, sky)
        c.line([(0, 22), (w, 22)], (40, 30, 20), 2)
        c.line([(0, 23.5), (w, 23.5)], (236, 214, 170), .8)
        # an arrow slit with a warm light behind it
        c.poly([(60, 120), (68, 120), (68, 190), (60, 190)], (24, 14, 8))
        c.poly([(62, 124), (66, 124), (66, 186), (62, 186)], (230, 150, 60))
        c.line([(59, 119), (69, 119)], (220, 200, 160), 1)
        # string course and plinth
        c.rect(0, 250, w, 6, (120, 96, 66))
        c.line([(0, 250), (w, 250)], (240, 220, 180), .8)
        c.rect(0, 352, w, 32, (88, 72, 54))
        c.line([(0, 352), (w, 352)], (220, 200, 160), .8)
    stone_with('MTCASTL', body, draw, 702)


def portcullis():
    """MTPORT: iron grid in front of dark oak doors."""
    w = h = 128
    base = planks(None, TIMBER, 711, width=16, w=w, h=h) if False else None
    n = noise(w, h, 4, 711, 4)
    col = ramp(.18 + (n - .5) * .2, TIMBER) * .55
    c = pa.Canvas(w, h)
    for x in range(8, w, 20):
        c.tube(x, 0, x, h, 4, '#4a4c54')
    for y in range(10, h, 22):
        c.tube(0, y, w, y, 3.5, '#5a5c64')
    for x in range(8, w, 20):
        c.poly([(x - 3, h - 2), (x + 3, h - 2), (x, h + 6)], '#303238')
    over = np.asarray(c.im.resize((w, h), Image.LANCZOS)).astype(float)
    al = over[..., 3:] / 255
    col = col * (1 - al) + over[..., :3] * al
    col = col * grime(w, h, 712, .3, bottom=.4)[..., None]
    save('MTPORT', dither_tex(col, 711, 6))


def oak_door(name='MTDOOR', seed=721):
    w = h = 128
    planks('_tmp', TIMBER, seed, width=16, w=w, h=h)
    col, _ = sa.load('_tmp')
    (sa.OUT / '_tmp.png').unlink()
    c = pa.Canvas(w, h)
    for y in (18, 60, 102):
        c.rect(4, y, w - 8, 8, (34, 34, 40))
        c.line([(4, y), (w - 4, y)], (120, 120, 130), .8)
        for x in range(10, w - 6, 16):
            c.ball(x, y + 4, 1.6, '#8a8a92')
    c.ball(w // 2 + 18, 74, 4, '#b08a3a')
    c.ellipse(w // 2 + 18, 82, 5, 6, None, outline=(140, 110, 50), width=1.4)
    over = np.asarray(c.im.resize((w, h), Image.LANCZOS)).astype(float)
    al = over[..., 3:] / 255
    col = col * (1 - al) + over[..., :3] * al
    save(name, dither_tex(col, seed, 5))


BANNERS = {1: ('#b8202a', '#f2c040', 'RED'), 2: ('#1f4ea8', '#e8e0c8', 'BLUE'),
           3: ('#e0b020', '#6a1a10', 'YELLOW'), 4: ('#1e7a3a', '#f0d070', 'GREEN'),
           5: ('#141414', '#f2f2f2', 'BLACK & WHITE'), 6: ('#c02020', '#f2c020', 'RED & YELLOW')}


def banner(n):
    """MTBAN1-6: a section banner hanging on the castle wall, one per knight's
    colour, with the shield, the knight's name and his section letter."""
    w, h = 128, 256
    base = ashlar(None, GREY_STONE, 730 + n, w, h, 24, (28, 56), out=False) if n else None
    if n == 0:
        ashlar('MTBAN0', GREY_STONE, 730, w, h, 24, (28, 56))
        return
    field, charge, word = BANNERS[n]
    def draw(c):
        c.tube(18, 30, 110, 30, 4, '#6a4a28')
        for x in (18, 110):
            c.ball(x, 30, 4, '#c09040')
        # cloth with folds, swallowtail bottom
        pts = [(24, 32), (104, 32), (104, 196), (64, 176), (24, 196)]
        c.poly(pts, pa.shade(pa.rgb(field) if isinstance(field, str) else field, .6), outline=pa.INK, width=1.2)
        for i, x in enumerate(range(26, 104, 13)):
            c.poly([(x, 34), (x + 6, 34), (x + 6, 186 - abs(64 - x) * .45), (x, 188 - abs(64 - x) * .45)],
                   pa.shade(field, 1.1 if i % 2 else .85))
        if n == 5:
            for y in range(34, 180, 24):
                c.poly([(64, y), (102, y), (102, y + 12), (64, y + 12)], pa.shade('#e8e8e8', .95))
        if n == 6:
            c.poly([(64, 34), (102, 34), (102, 190), (64, 174)], pa.shade('#f2c020', .95))
        # shield
        c.poly([(44, 62), (84, 62), (84, 100), (64, 122), (44, 100)], pa.INK)
        c.poly([(46, 64), (82, 64), (82, 99), (64, 119), (46, 99)], pa.shade(charge, 1.0))
        c.poly([(48, 66), (64, 66), (64, 116), (48, 98)], pa.shade(charge, 1.2))
        c.line([(64, 66), (64, 116)], pa.INK, .8)
        c.line([(48, 88), (80, 88)], pa.INK, .8)
        c.text(64, 148, word, 15 if len(word) < 7 else 10, pa.shade(charge, 1.1), width=74)
        # gold fringe
        c.line([(24, 196), (64, 176), (104, 196)], '#d8b050', 1.6)
    stone_with('MTBAN%d' % n, base, draw, 740 + n)


def seats():
    # Bench tops and risers. The risers carry the section's painted number plates.
    planks('MTSEATF', TIMBER, 751, width=12, horizontal=True)
    w = h = 64
    col = sa.load('MTSEATF')[0].copy()
    col = col * .82
    col[:3] = ramp(np.array([[.9], [.6], [.2]]) + 0 * col[:3, :, 0], TIMBER)
    for x in range(4, w, 32):
        col[10:18, x:x + 12] = rgb('e8dcc0') * .85
    save('MTSEAT', dither_tex(col, 752, 5))
    # The arena wall: painted boards with a shield every 64.
    planks('_tmp', ['1a0a08', '3a1210', '62201a', '8a2e22', 'b04232', 'd06a50'], 753, width=16, w=64, h=128)
    col, _ = sa.load('_tmp')
    (sa.OUT / '_tmp.png').unlink()
    c = pa.Canvas(64, 128)
    c.rect(0, 0, 64, 6, (226, 182, 80))
    c.line([(0, 6), (64, 6)], pa.INK, 1)
    c.poly([(20, 16), (44, 16), (44, 36), (32, 46), (20, 36)], pa.INK)
    c.poly([(22, 18), (42, 18), (42, 35), (32, 43), (22, 35)], '#e0b830')
    c.poly([(22, 18), (32, 18), (32, 43), (22, 35)], '#f4d660')
    over = np.asarray(c.im.resize((64, 128), Image.LANCZOS)).astype(float)
    al = over[..., 3:] / 255
    col = col * (1 - al) + over[..., :3] * al
    save('MTRAIL', dither_tex(col, 754, 5))


def sands():
    """Raked arena sand, and the darker churned lanes the horses run in."""
    for name, seed, stops, rake in [('MTSAND', 761, SANDS, 1), ('MTLANE', 762, ['2a1c10', '54401f', '7e6438', 'a4865a', 'c4a478', 'e0c8a0'], 0)]:
        w = h = 64
        n = noise(w, h, 4, seed, 6, .7)
        fine = grain(w, h, seed + 2)
        y = np.arange(h)[:, None] + 0 * n
        furrow = (np.sin(y * np.pi / 4 + n * 3) * .5 + .5) if rake else noise(w, h, 8, seed + 4, 4)
        hgt = furrow * .5 + n * .4 + fine * .3
        col = ramp(.42 + (n - .5) * .4 + (fine - .5) * .2 + (furrow - .5) * .12, stops) * light(hgt, .9)[..., None]
        r = np.random.default_rng(seed)
        if not rake:
            for _ in range(10):  # hoof prints
                cx, cy = r.integers(4, 60), r.integers(4, 60)
                yy, xx = np.mgrid[0:h, 0:w]
                m = ((xx - cx) / 3) ** 2 + ((yy - cy) / 2.4) ** 2 < 1
                col = np.where(m[..., None], col * .62, col)
        save(name, dither_tex(col, seed, 6))


def floors():
    floor_tiles('MTFLAG', GREY_STONE, '17141a', size=32, seed=771, marble=.35, gloss=.03, ao=.25, bev=2.5)
    floor_tiles('MTDFLR', DUNGEON, '050506', size=32, seed=772, marble=.45, gloss=0, ao=.35, bev=2.5)
    planks('MTBEAM', TIMBER, 773, width=16)
    col = sa.load('MTBEAM')[0]
    col[:, 28:36] = ramp(np.array([.2, .45, .7, .85, .8, .6, .35, .15])[None, :] + 0 * col[:, :8, 0], TIMBER)
    save('MTBEAM', col)
    ashlar('MTSTONE', GREY_STONE, 774)
    ashlar('MTDUNG', DUNGEON, 775, course=32, length=(24, 48), mortar='060507', rough=.9)
    ashlar('MTSTEP', GREY_STONE, 776, 64, 64, 16, (20, 40))
    ashlar('MTSPIT', ['100604', '2e140a', '5a2a12', '8a4a20', 'b46a30', 'e09a50'], 777, 64, 64, 16, (16, 28), '0a0604')
    # red runner in the throne room
    sa.carpet('MTRUG', ['1a0406', '420a10', '701420', '9a2030', 'c04050', 'e8b060'], 778,
              pattern=0.25 * ((np.abs((np.arange(64)[None, :] % 64) - 32) < 2) | (np.abs((np.arange(64)[:, None] % 64) - 32) < 2)))
    dirt('MTSTRAW', 779, ['2a1c0c', '5a4420', '8e7434', 'c0a450', 'e4cc78', 'fff0b0'], pebbles=0)
    col = sa.load('MTSTRAW')[0]
    im = Image.fromarray(np.uint8(col)); d = ImageDraw.Draw(im)
    r = np.random.default_rng(780)
    for _ in range(420):
        x, y = r.random() * 64, r.random() * 64
        a = r.random() * np.pi
        L = 3 + r.random() * 6
        c = tuple(int(v) for v in ramp(np.array(.55 + r.random() * .45), ['5a4420', '8e7434', 'c0a450', 'e4cc78', 'fff0b0']))
        d.line((x, y, x + np.cos(a) * L, y + np.sin(a) * L), fill=c)
    save('MTSTRAW', dither_tex(np.asarray(im, float), 780, 5))
    dirt('MTMANU', 781, ['0e0804', '24160a', '3e2814', '5a3c1e', '7a5428', '9c7038'], pebbles=40)
    planks('MTSTALL', ['160c06', '34200e', '553618', '7a5226', 'a07038', 'c8945a'], 782, width=10, w=64, h=128)
    planks('MTTRAP', TIMBER, 783, width=16, horizontal=True)
    col = sa.load('MTTRAP')[0]
    col[:3] = col[-3:] = rgb('202024')
    col[:, :3] = col[:, -3:] = rgb('202024')
    save('MTTRAP', col)


def hay():
    w = h = 64
    col = np.zeros((h, w, 3))
    r = np.random.default_rng(790)
    for by in range(0, h, 32):
        n = noise(w, 32, (4, 2), 790 + by, 5)
        fine = grain(w, 32, 791 + by)
        stripe = (np.sin(np.arange(32)[:, None] * 1.3 + fine * 4) * .5 + .5)
        t = .45 + (n - .5) * .4 + (stripe - .5) * .25
        part = ramp(t, ['2a1c08', '6a5020', 'a88a3c', 'd2b85c', 'f2dc8a', 'fff6c8'])
        part = part * light(stripe * .6 + n * .3, .8)[..., None]
        yy = np.arange(32)[:, None]
        part = part * (1 - .5 * ((yy < 2) | (yy > 29)))[..., None]
        for twine in (12, 44):
            part[:, twine:twine + 2] = part[:, twine:twine + 2] * .5 + rgb('3a8a3a') * .4
        col[by:by + 32] = part
    save('MTHAYB', dither_tex(col, 792, 6))


def hazards():
    w = h = 64
    n = noise(w, h, 4, 800, 5)
    fine = grain(w, h, 801)
    glow = np.clip(n * 1.4 - .3 + (fine - .5) * .4, 0, 1)
    col = ramp(glow, ['080202', '2a0804', '6a1806', 'c43a08', 'ff8a1a', 'ffe27a'])
    grate = (np.arange(w)[None, :] % 16 < 3) + 0 * n
    col = np.where((grate > 0)[..., None], ramp(.25 + 0 * n, IRON), col)
    save('MTCOALS', dither_tex(col, 802, 6))
    # spike pit: dark stone studded with iron spikes
    base = ashlar(None, DUNGEON, 803, 64, 64, 16, (16, 32), '060507', 1.0, out=False)
    c = pa.Canvas(64, 64)
    for y in range(4, 64, 16):
        for x in range(4 + (y // 16 % 2) * 8, 64, 16):
            c.poly([(x - 3, y + 8), (x + 3, y + 8), (x, y - 4)], '#8a8e96', outline=pa.INK, width=.6)
            c.line([(x, y - 3), (x - 1.5, y + 7)], '#d8dce2', .5)
            c.ellipse(x, y + 8, 3, 1, '#5a0a0a')
    stone_with('MTSPIK', base, lambda cc: cc.im.paste(c.im), 804)
    # cage bars
    metal_panels('MTBARS', IRON, 805, pw=8, ph=64, w=8, h=64, rivets=False)


def iron_maiden():
    """MTMAIDN: the inside of the open iron maiden, painted lid and spikes."""
    w, h = 64, 128
    base = planks(None, TIMBER, 810, width=8, w=w, h=h) if False else ramp(.3 + noise(w, h, 4, 810, 4) * .3, TIMBER)
    c = pa.Canvas(w, h)
    c.rect(4, 4, 56, 120, (40, 22, 14))
    c.ellipse(32, 22, 16, 18, pa.shade('#c8a070', .9), outline=pa.INK, width=1)
    c.ellipse(26, 19, 2, 1.4, pa.INK); c.ellipse(38, 19, 2, 1.4, pa.INK)
    c.line([(27, 30), (37, 30)], pa.INK, 1)
    for y in range(46, 120, 12):
        for x in range(10, 60, 10):
            c.poly([(x - 2.4, y), (x + 2.4, y), (x, y - 7)], '#9a9ea6', outline=pa.INK, width=.5)
    c.rect(0, 0, 4, h, (20, 20, 24)); c.rect(60, 0, 4, h, (20, 20, 24))
    over = np.asarray(c.im.resize((w, h), Image.LANCZOS)).astype(float)
    al = over[..., 3:] / 255
    col = base * (1 - al) + over[..., :3] * al
    save('MTMAIDN', dither_tex(col * grime(w, h, 811, .3)[..., None], 811, 6))


def racks():
    """MTRACK: weapon rack of swords, axes and shields on the armory wall."""
    w = h = 128
    base = ashlar(None, GREY_STONE, 820, w, h, 24, (28, 56), out=False)
    def draw(c):
        c.rect(0, 92, w, 10, (70, 42, 22)); c.line([(0, 92), (w, 92)], (180, 130, 80), .8)
        c.rect(0, 30, w, 8, (70, 42, 22)); c.line([(0, 30), (w, 30)], (180, 130, 80), .8)
        for i, x in enumerate(range(10, w, 20)):
            if i % 3 == 2:
                c.tube(x, 26, x, 100, 2.4, '#6a4428')
                c.poly([(x, 30), (x + 12, 22), (x + 13, 40), (x, 36)], '#b8bcc4', outline=pa.INK, width=.6)
            else:
                c.tube(x, 18, x, 92, 2.2, '#c8ccd4')
                c.rect(x - 6, 86, 12, 3, (150, 110, 40))
                c.tube(x, 90, x, 104, 2.4, '#4a2a18')
                c.ball(x, 106, 2.4, '#c09040')
        for x, col in [(30, '#b8202a'), (96, '#1f4ea8')]:
            c.poly([(x - 14, 44), (x + 14, 44), (x + 14, 68), (x, 82), (x - 14, 68)], pa.INK)
            c.poly([(x - 12, 46), (x + 12, 46), (x + 12, 67), (x, 79), (x - 12, 67)], col)
            c.line([(x - 12, 60), (x + 12, 60)], '#f2c040', 2)
    stone_with('MTRACK', base, draw, 821)


def throne():
    w, h = 192, 256
    base = ashlar(None, GREY_STONE, 830, w, h, 24, (28, 56), out=False)
    def draw(c):
        c.poly([(40, 40), (152, 40), (152, 256), (40, 256)], pa.INK)
        c.poly([(44, 44), (148, 44), (148, 256), (44, 256)], '#6a1018')
        c.poly([(48, 48), (96, 48), (96, 256), (48, 256)], '#8a1a24')
        for x, y in [(96, 30), (60, 36), (132, 36)]:
            c.poly([(x - 8, y + 12), (x, y - 6), (x + 8, y + 12)], '#e0b030', outline=pa.INK, width=.8)
        c.rect(36, 170, 120, 16, (190, 150, 50)); c.line([(36, 170), (156, 170)], (255, 230, 150), 1)
        for x in (36, 150):
            c.rect(x, 170, 8, 86, (170, 130, 40))
        c.text(96, 110, 'REX', 26, '#e8c860', width=80)
    stone_with('MTTHRON', base, draw, 831)


def gold_seams():
    """MTHNT: castle stone with gold showing in the joints, like LMHNT1-4."""
    col = ashlar(None, GREY_STONE, 774, out=False)
    w = h = 128
    r = np.random.default_rng(840)
    im = Image.fromarray(np.uint8(col)); d = ImageDraw.Draw(im)
    for _ in range(5):
        x, y = r.integers(10, 118), r.integers(10, 60)
        pts = [(x, y)]
        for _ in range(6):
            x += r.integers(-10, 11); y += r.integers(6, 14)
            pts.append((x, y))
        d.line(pts, fill=(90, 60, 10), width=3)
        d.line(pts, fill=(255, 206, 80), width=1)
    save('MTHNT', dither_tex(np.asarray(im, float), 841, 4))
    # MTHS2: kitchen tile one shade off, the freezer door.
    col = np.asarray(Image.open(sa.OUT / 'WFTILE.png').convert('RGB'), float)
    big = np.tile(col, (2, 2, 1))
    save('MTHS2', dither_tex(big * np.array([.93, .95, 1.0]), 842, 3))


def display_case():
    w, h = 96, 128
    c = pa.Canvas(w, h)
    c.rect(0, 0, w, h, (60, 36, 20))
    c.rect(6, 6, w - 12, h - 12, (30, 40, 52))
    for i, y in enumerate((30, 62, 94)):
        c.rect(8, y, w - 16, 3, (200, 200, 210))
        for x in range(16, w - 12, 18):
            c.rect(x, y - 16, 10, 16, ('#c82020', '#2050c0', '#e0b020')[(x // 18 + i) % 3])
            c.line([(x + 5, y - 16), (x + 5, y - 22)], '#d8d8d8', .6)
    c.line([(8, 8), (40, 120)], (220, 240, 255, 90), 3)
    c.text(w / 2, 116, 'SOUVENIR FIREWORKS', 9, '#f2c040', width=84)
    col, alpha = c.finish(outline=False)
    save('MTCASE', dither_tex(col, 850, 4))


def signs():
    # The marquee hangs on the castle front over the lot, so it is drawn onto
    # the 384-tall facade (MTCASTL) rather than tiled up the wall.
    detailed_sign('MTSIGN', 240, 64, [('MEDIEVAL TIMES', '#f2c040', 30, 24, 220),
                                     ('DINNER & TOURNAMENT', '#f4e8d0', 14, 48, 190)], '#2a1018', '#c09040')
    sign_px = sa.load('MTSIGN')[0]
    wall = sa.load('MTCASTL')[0]
    col = np.concatenate([wall, wall], 1)
    col[176:240, 8:248] = sign_px
    col[240:244, 8:248] *= .45
    for x in (30, 220):
        col[240:250, x:x + 4] = rgb('2a2a30')
    save('MTSIGN', col)
    key_sign('MTKEYY', 'CROWN', '#ffd23a', 34)
    key_sign('MTKEYB', 'ARMORY', '#58b4ff', 34)
    key_sign('MTKEYR', "KING'S BOX", '#ff4a3a', 30)


# ------------------------------------------------------------------ sprites
def torch(frame):
    c = pa.Canvas(24, 56)
    c.tube(12, 26, 12, 54, 3, '#4a2a18')
    c.poly([(5, 26), (19, 26), (16, 32), (8, 32)], '#3a3a40', outline=pa.INK, width=.6)
    flick = [0, 2, -1, 1][frame]
    c.ellipse(12, 16 + flick * .3, 8, 12, (255, 120, 20, 200))
    c.ellipse(12 + flick * .4, 18, 5, 8, (255, 200, 60))
    c.ellipse(12, 21, 2.6, 4, (255, 250, 200))
    col, alpha = c.finish(outline=False, threshold=60)
    pa.save('MTTRA%d' % 0 if False else 'MTTR' + 'ABCD'[frame] + '0', col, alpha)


def sword_stone():
    c = pa.Canvas(56, 72)
    c.poly([(4, 70), (8, 46), (20, 38), (40, 38), (50, 48), (52, 70)], pa.INK)
    c.poly([(6, 69), (10, 47), (21, 40), (39, 40), (48, 49), (50, 69)], '#7a7680')
    c.poly([(8, 66), (12, 48), (22, 42), (30, 42), (24, 66)], '#a8a4ae')
    c.tube(28, 8, 28, 44, 3, '#d8dce4')
    c.rect(18, 14, 20, 4, (190, 150, 50)); c.line([(18, 14), (38, 14)], (255, 230, 150), .8)
    c.tube(28, 2, 28, 14, 3, '#5a3018')
    c.ball(28, 2, 2.6, '#e0b040')
    c.grit(860, 10)
    col, alpha = c.finish()
    pa.save('MTSSA0', col, alpha)


def main():
    castle_front(); portcullis(); oak_door()
    for n in range(7):
        banner(n)
    seats(); sands(); floors(); hay(); hazards(); iron_maiden(); racks(); throne()
    gold_seams(); display_case(); signs()
    if not (Path(__file__).parent / 'ch2art/castle.png').exists():
        for f in range(4):
            torch(f)
        sword_stone()
    print('MAP07 castle art painted')


if __name__ == '__main__':
    main()
