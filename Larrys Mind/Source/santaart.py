"""Textures and sprites for MAP13, Santa's Village in Dundee after closing.

The real park opened in 1959 with little log buildings in bright colors, steep
painted roofs with icing along the edges, concrete toadstools, a frozen North
Pole in the middle and an ice arena called the Polar Dome. The buildings here
follow that style from memory of its published history. No photo, logo or
costume is copied. Facades are drawn on a black field: santa.py cuts the wall
to the outline of the roof. Uses bowlart.py's toolkit at 4x.

Run it with: python -I santaart.py   (needs NumPy and Pillow)
"""
from pathlib import Path
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from surfaceart import noise, ramp, font, fit, rgb
from bowlart import HIRES, K, MAPLE, WALNUT, img, arr, save, wood, steel, raised, neon, letters, glow
from houseart import bricks, grad

RED, GREEN, BLUE, YEL, PINK, SNOW, INK = '#c4231c', '#1f7a3c', '#1f5fb0', '#f4c02c', '#ec6ea4', '#eef4fb', '#17131c'
BULBS = ('#ff4a3a', '#ffd23c', '#4ade6a', '#4aa8ff', '#ff7ad0')


def text(im, words, x, y, size, color, width=9999):
    ImageDraw.Draw(im).text((x, y), words, font=fit(words, size, width), fill=color, anchor='mm')


def logs(w, h, seed, color, step=44):
    """Painted round logs, lit from above, with chinking between."""
    y, x = np.mgrid[:h, :w]
    t = (y % step) / step
    f = .5 + .75 * np.sin(np.pi * np.clip(t * 1.06, 0, 1)) ** .8 - .35 * t
    f = np.where(t > .94, .3, f) * (.84 + .3 * noise(w, h, (40, 3), seed, 4))
    f = f * (.92 + .14 * noise(w, h, (3, 60), seed + 3, 3))
    return rgb(color)[None, None] * f[..., None]


def shingles(w, h, seed, color, bw=44, bh=30):
    y, x = np.mgrid[:h, :w]
    row = y // bh
    xx = x + (row % 2) * bw // 2
    r = np.random.default_rng(seed).random(4001)
    t = (y % bh) / bh
    f = .62 + .5 * t - .4 * (t < .14) - .3 * ((xx % bw) < 3) + .3 * (r[(row * 131 + xx // bw * 17) % 4001] - .5)
    return rgb(color)[None, None] * (f * (.85 + .3 * noise(w, h, 9, seed, 4)))[..., None]


def bulbs(im, pts, r=9):
    m = [Image.new('L', im.size) for _ in BULBS]
    for i, (x, y) in enumerate(pts):
        ImageDraw.Draw(m[i % 5]).ellipse((x - r, y - r, x + r, y + r), fill=255)
    for k, c in zip(m, BULBS):
        im = glow(im, k, c, 16, 1.2)
        im.paste(c, mask=k)
    d = ImageDraw.Draw(im)
    for x, y in pts:
        d.ellipse((x - r * .5, y - r * .6, x, y - r * .1), fill='#fff')
    return im


def along(points, step):
    out = []
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        n = max(1, int(np.hypot(x1 - x0, y1 - y0) / step))
        out += [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n) for i in range(n)]
    return out


def pane(im, box, seed, shutter=None):
    """A little lit window with a cross bar, a snowy sill and shutters."""
    x0, y0, x1, y1 = map(int, box)
    if shutter:
        s = (x1 - x0) // 2
        for a, b in ((x0 - s - 12, x0 - 12), (x1 + 12, x1 + s + 12)):
            raised(im, (a, y0 - 6, b, y1 + 6), shutter, 6)
            c, q = (a + b) // 2, (y0 + y1) // 2
            d = ImageDraw.Draw(im); d.polygon([(c, q + 20), (c - 17, q - 2), (c - 9, q - 14), (c, q - 5), (c + 9, q - 14), (c + 17, q - 2)], fill=SNOW)
    raised(im, (x0 - 12, y0 - 12, x1 + 12, y1 + 12), SNOW, 6)
    im.paste(grad(x1 - x0, y1 - y0, .95, .5, ['3a1c08', 'a8641c', 'ffb83c', 'fff0b0'], seed, .3), (x0, y0))
    raised(im, ((x0 + x1) // 2 - 5, y0, (x0 + x1) // 2 + 5, y1), SNOW, 2); raised(im, (x0, (y0 + y1) // 2 - 5, x1, (y0 + y1) // 2 + 5), SNOW, 2)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((x0 - 22, y1 + 2, x1 + 22, y1 + 24), 11, fill=SNOW)


def gable(w, h, eave, body, roof, trim, seed, door=None):
    """The end of a steep roof. eave is the height of the wall in pixels."""
    im = img(body)
    r = img(shingles(w, h, seed, roof))
    m = Image.new('L', (w, h)); d = ImageDraw.Draw(m)
    apex, foot, t = (w / 2, -14), h - eave, 104
    outer = [(-30, foot + 6), apex, (w + 30, foot + 6)]
    d.line(outer, fill=255, width=t, joint='curve')
    im.paste('black', mask=m.filter(ImageFilter.GaussianBlur(16)).point(lambda v: v // 2))
    im.paste(r, mask=m)
    # Icing: a wavy white lip hanging from the inside edge of the roof.
    d = ImageDraw.Draw(im)
    for s in (-1, 1):
        for i in range(0, 60):
            f = i / 59
            x = w / 2 + s * f * (w / 2 + 10); y = -14 + f * (foot + 20) + 66 + 10 * np.sin(i * 1.7)
            q = 15 + 7 * np.sin(i * 2.4)
            d.ellipse((x - q, y - q, x + q, y + q + 12), fill=trim)
        d.line([(w / 2, 4), (w / 2 + s * (w / 2 + 20), foot + 14)], fill=SNOW, width=26)
    im = bulbs(im, along([(16, foot + 92), (w / 2, 92), (w - 16, foot + 92)], 52), 8)
    d = ImageDraw.Draw(im)
    for x in range(-20, w + 40, 46):                    # drift along the foot
        q = 20 + 14 * np.sin(x * .021 + seed); d.ellipse((x - 44, h - q, x + 44, h + 60), fill=SNOW)
    return im


def cottages():
    # Santa's House. Its doorway is a hole in the map, right in the middle.
    w, h = 256 * K, 160 * K
    im = gable(w, h, 330, logs(w, h, 3, '#8a3a1c'), RED, SNOW, 5)
    for x in (130, 790): pane(im, (x, 360, x + 100, 480), x, GREEN)
    pane(im, (w // 2 - 42, 176, w // 2 + 42, 262), 4)
    raised(im, (w / 2 - 180, 292, w / 2 + 180, 372), GREEN, 8, 14); text(im, "SANTA'S HOUSE", w / 2, 334, 58, YEL, 330)
    save('SVHOUS', im, .14)
    # Gingerbread House: brown sugar walls, gumdrops, peppermints.
    a = ramp(.5 + (noise(w, h, 9, 8, 5) - .5) * .5, ['3c1a08', '7a3c14', 'a85c22', 'cc8038'])
    im = gable(w, h, 330, a, '#7a3414', PINK, 9)
    d = ImageDraw.Draw(im); r = np.random.default_rng(3)
    for i in range(30):
        x, y = int(r.integers(60, w - 60)), int(r.integers(400, h - 40))
        if abs(x - w / 2) < 200: continue
        c = BULBS[i % 5]; d.pieslice((x - 18, y - 22, x + 18, y + 22), 180, 360, fill=c); d.ellipse((x - 9, y - 16, x - 2, y - 8), fill='#fff')
    for x, y in ((190, 400), (834, 400), (w // 2, 206)):
        d.ellipse((x - 52, y - 52, x + 52, y + 52), fill=SNOW)
        for k in range(6): d.pieslice((x - 46, y - 46, x + 46, y + 46), k * 60, k * 60 + 30, fill=RED)
        d.ellipse((x - 13, y - 13, x + 13, y + 13), fill=SNOW)
    raised(im, (w / 2 - 200, 292, w / 2 + 200, 372), PINK, 8, 30); text(im, 'GINGERBREAD HOUSE', w / 2, 334, 54, '#5a2408', 370)
    save('SVGING', im, .12)
    # Candy Kitchen: pink and white stripes.
    x = np.arange(w)[None, :] * np.ones((h, 1)); a = np.where((((x // 64) % 2) > 0)[..., None], rgb('#f6e6ea'), rgb('#e86a9c')) * (.86 + .2 * noise(w, h, 8, 4, 4))[..., None]
    im = gable(w, h, 330, a, BLUE, SNOW, 12)
    for q in (130, 790): pane(im, (q, 370, q + 100, 480), q, YEL)
    raised(im, (w / 2 - 190, 292, w / 2 + 190, 372), YEL, 8, 30); text(im, 'CANDY KITCHEN', w / 2, 334, 58, RED, 340)
    d = ImageDraw.Draw(im)
    for q, c in ((-90, RED), (0, GREEN), (90, '#ff9a2a')):
        d.line((w / 2 + q, 216, w / 2 + q, 284), fill=SNOW, width=9); d.ellipse((w / 2 + q - 34, 150, w / 2 + q + 34, 218), fill=c); d.arc((w / 2 + q - 20, 164, w / 2 + q + 20, 204), 0, 300, fill=SNOW, width=8)
    save('SVCNDY', im, .14)
    # Reindeer Barn.
    im = gable(w, h, 330, wood(w, h, 7, ['2a0806', '5c1410', '8c2018', 'b43824', 'd46a48'], 64), '#3a4c60', SNOW, 15)
    for q in (120, 780):
        raised(im, (q, 350, q + 130, 480), SNOW, 7); raised(im, (q + 12, 362, q + 118, 468), '#6a1812', 5); ImageDraw.Draw(im).line((q + 12, 362, q + 118, 468), fill=SNOW, width=12); ImageDraw.Draw(im).line((q + 118, 362, q + 12, 468), fill=SNOW, width=12)
    raised(im, (w / 2 - 190, 292, w / 2 + 190, 372), SNOW, 8, 8); text(im, 'REINDEER BARN', w / 2, 334, 58, RED, 340)
    d = ImageDraw.Draw(im); d.ellipse((w / 2 - 46, 168, w / 2 + 46, 268), fill='#241008')
    for s in (-1, 1): d.line([(w / 2, 236), (w / 2 + s * 24, 196), (w / 2 + s * 34, 176)], fill='#e8c890', width=9); d.line([(w / 2 + s * 18, 206), (w / 2 + s * 6, 180)], fill='#e8c890', width=7)
    save('SVBARN', im, .24)
    # Wee Puppet Theatre: the stage is a shutter, so leave the middle plain.
    im = gable(w, h, 330, logs(w, h, 6, '#5a3a9c'), YEL, SNOW, 18)
    raised(im, (w / 2 - 230, 270, w / 2 + 230, 350), RED, 8, 30); text(im, 'WEE PUPPET THEATRE', w / 2, 312, 56, YEL, 420)
    d = ImageDraw.Draw(im)
    for q, c in ((-70, RED), (70, GREEN)):
        d.pieslice((w / 2 + q - 44, 160, w / 2 + q + 44, 280), 180, 360, fill=c); d.ellipse((w / 2 + q - 26, 170, w / 2 + q + 26, 224), fill='#e8b48a')
        for s in (-10, 10): d.ellipse((w / 2 + q + s - 4, 190, w / 2 + q + s + 4, 198), fill=INK)
    save('SVPUPT', im, .14)


def big_fronts():
    # Toy Factory: a tall gable with a clock and works in the attic.
    w, h = 320 * K, 160 * K
    im = gable(w, h, 330, bricks(w, h, 8, 72, 26, ('2a100a', '5b2415', '8a3c22', 'b4603a', 'd89464')), GREEN, SNOW, 21)
    raised(im, (w / 2 - 300, 270, w / 2 + 300, 366), '#17131c', 10, 10); im = letters(im, 'TOY FACTORY', w / 2, 320, 88, 540, YEL, 6)
    d = ImageDraw.Draw(im); d.ellipse((w / 2 - 66, 118, w / 2 + 66, 250), fill=SNOW); d.ellipse((w / 2 - 54, 130, w / 2 + 54, 238), fill='#fff0b0')
    for k in range(12): t = k * np.pi / 6; d.ellipse((w / 2 + 44 * np.cos(t) - 4, 184 + 44 * np.sin(t) - 4, w / 2 + 44 * np.cos(t) + 4, 184 + 44 * np.sin(t) + 4), fill=INK)
    d.line((w / 2, 184, w / 2, 146), fill=INK, width=8); d.line((w / 2, 184, w / 2 - 22, 170), fill=INK, width=8)
    for q in (120, 300, 880, 1060):
        pane(im, (q, 410, q + 100, 530), q)
    save('SVTOYF', im, .22)
    # Polar Dome: a long low arch, ice blue, 1963.
    w, h = 512 * K, 128 * K
    y, x = np.mgrid[:h, :w]
    a = ramp(.62 - .3 * y / h + .08 * (((x // 64) % 2) > 0) + (noise(w, h, 7, 2, 4) - .5) * .2, ['0c2a4a', '1f5f94', '5aa4d0', 'a8d8f0', 'f0fbff'])
    im = img(a)
    d = ImageDraw.Draw(im); d.arc((-160, 4, w + 160, 2 * h + 330), 180, 360, fill=SNOW, width=44); d.arc((-110, 50, w + 110, 2 * h + 330), 180, 360, fill=BLUE, width=14)
    im = letters(im, 'POLAR DOME', w / 2, 200, 190, 1200, '#dff4ff', 12)
    text(im, 'ICE SKATING', 330, 330, 74, '#0c2a4a', 420); text(im, 'HOCKEY  TONIGHT', w - 330, 330, 74, '#0c2a4a', 440)
    for q in (150, 330, w - 510, w - 330):
        raised(im, (q, 380, q + 150, h - 16), '#c8d8e4', 7); im.paste(grad(126, 108, .9, .4, ['102030', '3a708c', 'b8e4f0', 'ffffff'], q, .3), (q + 12, 392))
    save('SVDOME', im, .16)
    # Entrance: three peaks over the ticket arch.
    w, h = 512 * K, 128 * K
    im = img(logs(w, h, 11, '#a83a20'))
    raised(im, (w / 2 - 640, 90, w / 2 + 640, 300), '#f4ecd8', 14, 40); im = letters(im, "SANTA'S VILLAGE", w / 2, 196, 190, 1180, RED, 10, False)
    for q in (120, w - 330):
        pane(im, (q, 300, q + 110, 410), q, GREEN)
        raised(im, (q + 4, 440, q + 106, 470), YEL, 4); text(im, 'TICKETS', q + 55, 456, 30, INK, 92)
    d = ImageDraw.Draw(im)
    for x in range(-20, w + 40, 60): d.ellipse((x - 50, h - 34 - 10 * np.sin(x), x + 50, h + 60), fill=SNOW)
    for y0 in (24, 66): im = bulbs(im, [(x, y0) for x in range(24 + y0 // 2, w, 84)], 11)
    save('SVGATE', im, .16)
    # Little depot at the end of the line.
    w, h = 256 * K, 128 * K
    im = gable(w, h, 300, logs(w, h, 13, '#2c6a54'), RED, SNOW, 24)
    raised(im, (w / 2 - 250, 196, w / 2 + 250, 290), '#17131c', 8, 12); text(im, 'MAGIC TRAIN', w / 2, 244, 84, YEL, 460)
    for q in (120, 460, 800): pane(im, (q, 340, q + 100, 440), q)
    save('SVDEPO', im, .16)


def walls():
    # Side of a cottage: a snowy band of roof over painted logs.
    for name, roof, body in (('SVSIDR', RED, '#8a3a1c'), ('SVSIDG', GREEN, '#a83a20'), ('SVSIDB', BLUE, '#d86a94'), ('SVSIDK', '#3a4c60', '#8c2018')):
        im = img(logs(512, 512, 31, body)); im.paste(img(shingles(512, 250, 32, roof)), (0, 0)); d = ImageDraw.Draw(im); d.rectangle((0, 0, 512, 40), fill=SNOW)
        for x in range(0, 513, 32): q = 13 + 9 * np.sin(x * .7); d.ellipse((x - 19, 30, x + 19, 40 + q), fill=SNOW); d.ellipse((x - 17, 238, x + 17, 262 + q), fill=SNOW)
        save(name, im, .2)
    # Upright log stockade with snow on the points.
    im = img(logs(512, 512, 41, '#7a4a26', 64)).rotate(90); d = ImageDraw.Draw(im)
    for x in range(0, 512, 64): d.ellipse((x + 2, -40, x + 62, 34), fill=SNOW)
    for y in (150, 380): raised(im, (0, y, 512, y + 34), '#5a3418', 7)
    save('SVSTOK', im, .3)
    # Pines, a hill and the coaster over the fence.
    w, h = 768 * K, 128 * K
    im = grad(w, h, .1, .95, ['0a1230', '1a2450', '3c3c74', '8a5a8c'], 3, .12); d = ImageDraw.Draw(im); r = np.random.default_rng(5)
    for _ in range(120): x, y = int(r.integers(w)), int(r.integers(h // 2)); d.rectangle((x, y, x + 3, y + 3), fill='#c8d0f0')
    px = [(x, 250 + 120 * np.sin(x / 170.) * np.cos(x / 410.)) for x in range(900, 2100, 16)]
    for x, y in px[::2]: d.line((x, y, x, h - 80), fill='#141a34', width=5)
    for i in range(0, len(px) - 4, 4): d.line((px[i], (px[i + 4][0], h - 90)), fill='#141a34', width=3)
    d.line(px, fill='#d8424a', width=9)
    d.polygon([(0, h)] + [(x, h - 130 - 40 * np.sin(x / 300.) - 20 * np.sin(x / 90.)) for x in range(0, w + 40, 20)] + [(w, h)], fill='#8a98c0')
    for _ in range(150):
        x = int(r.integers(w)); q = int(r.integers(90, 240)); b = h - 20 - int(r.integers(0, 90)); c = ('#0c1c24', '#12282c', '#183434')[int(r.integers(3))]
        for k in range(4): y = b - q + k * q // 4; s = (k + 1) * q // 9; d.polygon([(x, y - q // 8), (x - s, y + q // 4), (x + s, y + q // 4)], fill=c); d.line([(x, y - q // 8), (x - s, y + q // 4)], fill='#b8c8e4', width=4)
    d.rectangle((0, h - 24, w, h), fill='#c8d4ec')
    save('SVPINE', im, .08)
    # Christmas tree needles with garland and lamps, for the tiers of the ride.
    r = np.random.default_rng(9); im = img(ramp(.4 + (noise(512, 512, 40, 6, 3) - .5) * .9, ['04140a', '0c3018', '1a5a2c', '34883e'])); d = ImageDraw.Draw(im)
    for _ in range(2600): x, y = r.integers(0, 512, 2); q = int(r.integers(8, 22)); s = int(r.integers(-9, 9)); d.line((x, y, x + s, y + q), fill=('#0a2814', '#1c6430', '#4aa04c')[int(r.integers(3))], width=2)
    d.rectangle((0, 0, 512, 26), fill=SNOW)
    for x in range(0, 513, 32): d.ellipse((x - 20, 8, x + 20, 46 + 10 * np.sin(x)), fill=SNOW)
    gar = [(x, 210 + 34 * np.sin(x * np.pi / 128)) for x in range(0, 513, 8)]; d.line(gar, fill=YEL, width=16)
    im = bulbs(im, [(32 + i * 64, 130 + (i % 2) * 40) for i in range(8)] + [(i * 64, 330 + (i % 3) * 44) for i in range(9)], 18); save('SVTREE', im, .1)
    # Candy cane stripes, for posts and the frozen pole.
    y, x = np.mgrid[:512, :512]; a = np.where(((((x + y) // 64) % 4 < 2))[..., None], rgb('#c4231c'), rgb('#f4f4f0')) * (1.08 - .4 * np.abs((x % 128) / 128. - .4))[..., None]; save('SVCANE', img(a), .12)
    # Snow, a trodden path and rink ice.
    n = noise(512, 512, 5, 12, 6); save('SVSNOW', img(ramp(.62 + (n - .5) * .5, ['5c6c94', '94a4c8', 'c8d4ec', 'f4f8ff'])), .05)
    n = noise(512, 512, 9, 14, 6); a = ramp(.45 + (n - .5) * .7, ['2a2a34', '545462', '8a8c9c', 'b8c0d4']); im = img(a); d = ImageDraw.Draw(im); r = np.random.default_rng(2)
    for _ in range(26): x, y = r.integers(0, 480, 2); d.ellipse((x, y, x + 15, y + 26), fill='#5c6070'); d.ellipse((x + 3, y + 28, x + 13, y + 38), fill='#5c6070')
    save('SVPATH', im, .06)
    n = noise(512, 512, 4, 15, 6); im = img(ramp(.6 + (n - .5) * .4, ['3c78a8', '7cb8dc', 'b8e0f4', 'f0fcff'])); d = ImageDraw.Draw(im)
    for _ in range(46): x, y = r.integers(0, 512, 2); q = int(r.integers(60, 260)); t = r.random() * 360; d.arc((x - q, y - q, x + q, y + q), t, t + 30, fill='#eefaff', width=2)
    save('SVICE', im, .03)


def sky():
    # Clear winter night over the Fox River, with a little northern light.
    w, h = 1024, 256
    y, x = np.mgrid[:h, :w]
    t = x / w * 2 * np.pi
    a = ramp(.05 + .8 * (y / h) ** 1.6 + (noise(w, h, 5, 3, 5) - .5) * .1, ['050818', '0c1434', '1c2450', '3c3c74', '7a5488'])
    band = np.exp(-((y - 120 - 22 * np.sin(t * 2) - 9 * np.sin(t * 5)) / 34.) ** 2) * (.6 + .4 * np.sin(t * 16 + 2 * np.sin(t * 3)))
    a = a + band[..., None] * np.array([18, 92, 66]) * .8
    im = img(a); d = ImageDraw.Draw(im); r = np.random.default_rng(1)
    for _ in range(420):
        q, v = int(r.integers(w)), int(r.integers(int(h * .8))); c = int(r.integers(90, 255)); d.point((q, v), fill=(c, c, min(255, c + 20)))
        if c > 235: d.line((q - 1, v, q + 1, v), fill=(c, c, 255)); d.line((q, v - 1, q, v + 1), fill=(c, c, 255))
    im.quantize(255, dither=Image.Dither.NONE).save(HERE / 'indexed' / 'textures' / 'SVSKY.png')


def inside():
    save('SVRBRD', img(wood(512, 512, 7, ['2a0806', '5c1410', '8c2018', 'b43824', 'd46a48'], 64)), .24)
    save('SVBRIK', img(bricks(512, 512, 8, 72, 26, ('2a100a', '5b2415', '8a3c22', 'b4603a', 'd89464'))), .3)
    x = np.arange(512)[None, :] * np.ones((512, 1)); im = img(np.where((((x // 64) % 2) > 0)[..., None], rgb('#f6e6ea'), rgb('#e86a9c')) * (.86 + .2 * noise(512, 512, 8, 4, 4))[..., None])
    raised(im, (0, 340, 512, 512), SNOW, 6); raised(im, (0, 326, 512, 350), BLUE, 4); save('SVPINK', im, .16)
    # Log lodge with wainscot and a garland.
    im = img(logs(512, 512, 51, '#a8683a', 40)); raised(im, (0, 330, 512, 512), '#6a2c16', 6); d = ImageDraw.Draw(im)
    for x in range(0, 512, 64): raised(im, (x + 6, 350, x + 58, 494), '#83391d', 6)
    raised(im, (0, 318, 512, 340), RED, 5); d = ImageDraw.Draw(im)
    gar = [(x, 66 + 40 * np.sin(x * np.pi / 256) ** 2) for x in range(0, 513, 6)]
    for x, y in gar:
        for k in range(3): d.ellipse((x - 14 + k * 5, y - 14 + k * 6, x + 4 + k * 5, y + 4 + k * 6), fill=('#0c3018', '#1f6a34', '#2f8a44')[k])
    im = bulbs(im, gar[::7], 9); save('SVLODG', im, .18)
    # Fireplace, big enough to come down.
    w, h = 256 * K, 128 * K
    im = img(bricks(w, h, 19, 84, 40, ('2a2422', '5a4e48', '8a7a70', 'b4a296', 'd8c8ba'))); raised(im, (60, 100, w - 60, 160), '#7a3c1a', 12); d = ImageDraw.Draw(im)
    d.pieslice((250, 190, w - 250, 720), 180, 360, fill='#0c0604'); d.rectangle((250, 450, w - 250, h), fill='#0c0604')
    m = Image.new('L', im.size); dm = ImageDraw.Draw(m); r = np.random.default_rng(4)
    for _ in range(26): x = int(r.integers(330, w - 330)); q = int(r.integers(60, 190)); dm.polygon([(x - 34, h - 40), (x + int(r.integers(-20, 20)), h - 40 - q), (x + 34, h - 40)], fill=255)
    im = glow(im, m, '#ff7a1c', 60, 1.4); im.paste('#ff9a2c', mask=m.filter(ImageFilter.GaussianBlur(4))); im.paste('#ffe88a', mask=m.filter(ImageFilter.MinFilter(25)).filter(ImageFilter.GaussianBlur(5)))
    for i in range(3): raised(im, (310 + i * 130, h - 60, 440 + i * 130, h - 24), '#3a1c0c', 7, 14)
    d = ImageDraw.Draw(im)
    for i in range(5):
        x = 130 + i * 178; c = (RED, GREEN, RED, BLUE, RED)[i]; d.polygon([(x, 160), (x + 52, 160), (x + 52, 246), (x + 96, 268), (x + 88, 300), (x, 286)], fill=c); d.rounded_rectangle((x - 7, 152, x + 59, 184), 9, fill=SNOW)
    text(im, 'NORTH POLE', w / 2, 62, 66, YEL, 500); save('SVFIRE', im, .18)
    # Toys nobody picked up.
    im = img(wood(w, h, 23, WALNUT, vertical=False)); d = ImageDraw.Draw(im)
    for j in range(3):
        raised(im, (10, j * 168 + 8, w - 10, j * 168 + 154), '#2a140a', 5)
        x = 40
        while x < w - 130:
            k = int(r.integers(6)); b = j * 168 + 150; c = (RED, GREEN, BLUE, YEL, PINK)[int(r.integers(5))]; d = ImageDraw.Draw(im)
            if k == 0: d.ellipse((x + 10, b - 80, x + 80, b), fill='#a8683a'); d.ellipse((x + 16, b - 128, x + 74, b - 68), fill='#bc7a46'); d.ellipse((x + 12, b - 134, x + 34, b - 112), fill='#a8683a'); d.ellipse((x + 56, b - 134, x + 78, b - 112), fill='#a8683a'); d.ellipse((x + 34, b - 98, x + 56, b - 80), fill='#ecd0a0'); d.ellipse((x + 28, b - 110, x + 35, b - 103), fill=INK); d.ellipse((x + 55, b - 110, x + 62, b - 103), fill=INK)
            elif k == 1: raised(im, (x, b - 84, x + 96, b), c, 7); d = ImageDraw.Draw(im); d.rectangle((x + 40, b - 84, x + 56, b), fill=SNOW); d.ellipse((x + 18, b - 110, x + 50, b - 80), outline=SNOW, width=9); d.ellipse((x + 46, b - 110, x + 78, b - 80), outline=SNOW, width=9)
            elif k == 2: d.ellipse((x, b - 96, x + 96, b), fill=c); d.pieslice((x, b - 96, x + 96, b), 60, 120, fill=SNOW); d.pieslice((x, b - 96, x + 96, b), 240, 300, fill=SNOW); d.ellipse((x + 20, b - 82, x + 38, b - 64), fill='#fff')
            elif k == 3: raised(im, (x, b - 70, x + 76, b - 18), c, 7); raised(im, (x + 70, b - 48, x + 112, b - 18), RED, 6); d = ImageDraw.Draw(im); [d.ellipse((q - 17, b - 34, q + 17, b), fill=INK) for q in (x + 24, x + 88)]
            elif k == 4: raised(im, (x + 14, b - 86, x + 70, b), c, 5); d = ImageDraw.Draw(im); d.rectangle((x + 18, b - 130, x + 66, b - 84), fill='#e8b48a'); d.rectangle((x + 14, b - 146, x + 70, b - 116), fill=INK); d.rectangle((x + 26, b - 98, x + 58, b - 90), fill=SNOW)
            else: d.polygon([(x + 48, b), (x + 6, b - 62), (x + 90, b - 62)], fill=c); d.ellipse((x + 6, b - 80, x + 90, b - 44), fill=YEL); d.line((x + 48, b - 60, x + 48, b - 106), fill='#d8dde4', width=8)
            x += 122
    save('SVTOYS', im, .2)
    # Factory works: gears, belts and pipes in toy box colors.
    im = img(bricks(w, h, 8, 72, 26, ('2a100a', '5b2415', '8a3c22', 'b4603a', 'd89464'))); d = ImageDraw.Draw(im)
    for x, y, q, c, n in ((170, 300, 140, RED, 14), (400, 190, 96, YEL, 10), (590, 350, 124, GREEN, 12), (850, 220, 150, BLUE, 16)):
        for k in range(n): t = k * 2 * np.pi / n; d.regular_polygon((x + q * np.cos(t), y + q * np.sin(t), 26), 4, rotation=-np.degrees(t), fill=c)
        d.ellipse((x - q, y - q, x + q, y + q), fill=c); d.ellipse((x - q + 22, y - q + 22, x + q - 22, y + q - 22), fill=tuple(int(v * .6) for v in rgb(c)))
        for k in range(5): t = k * 2 * np.pi / 5 + x; d.line((x, y, x + (q - 20) * np.cos(t), y + (q - 20) * np.sin(t)), fill=c, width=22)
        d.ellipse((x - 26, y - 26, x + 26, y + 26), fill='#d8dde4'); d.ellipse((x - 12, y - 12, x + 12, y + 12), fill=INK)
    raised(im, (0, h - 56, w, h), '#3a404a', 7); save('SVGEAR', im, .22)
    # Wrapping paper on the stockroom walls, and stacks of presents.
    im = Image.new('RGB', (512, 512), '#a81c1c'); d = ImageDraw.Draw(im)
    for j in range(4):
        for i in range(4):
            x, y = i * 128 + 64 * (j % 2) + 32, j * 128 + 60
            for k in range(3): d.polygon([(x, y - 46 + k * 22), (x - 18 - k * 9, y - 10 + k * 22), (x + 18 + k * 9, y - 10 + k * 22)], fill='#2f8a44')
            d.rectangle((x - 6, y + 34, x + 6, y + 50), fill='#e8c890'); d.ellipse((x + 50, y - 8, x + 66, y + 8), fill=YEL)
    save('SVWRAP', im, .2)
    im = Image.new('RGB', (256, 256)); raised(im, (0, 0, 256, 256), GREEN, 8); d = ImageDraw.Draw(im)
    for x in range(20, 256, 54):
        for y in range(20, 256, 54): d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=SNOW)
    d.rectangle((104, 0, 152, 256), fill=RED); d.rectangle((0, 104, 256, 152), fill=RED); d.ellipse((60, 70, 126, 128), outline=YEL, width=16); d.ellipse((130, 70, 196, 128), outline=YEL, width=16); d.ellipse((112, 88, 146, 122), fill=YEL); save('SVGIFT', im, .16)
    # Rink boards, with the scuffs.
    w, h = 256 * K, 48 * K
    im = Image.new('RGB', (w, h)); raised(im, (0, 0, w, h), '#e8eef2', 7); d = ImageDraw.Draw(im); d.rectangle((0, 0, w, 20), fill=RED); d.rectangle((0, h - 34, w, h), fill=YEL)
    for x, t, c in ((170, 'DUNDEE', BLUE), (512, 'NO SLAPSHOTS', RED), (860, 'HOT COCOA 75c', '#5a2c10')): text(im, t, x, 92, 74, c, 300)
    for _ in range(40): x, y = int(r.integers(w)), int(r.integers(30, 150)); d.line((x, y, x + int(r.integers(10, 60)), y + int(r.integers(-12, 12))), fill='#60686e', width=4)
    save('SVRINK', im, .24)
    # The button by the catwalk, dead and lit come from the same picture.
    im = img(steel(512, 512, 3, .3)); raised(im, (40, 40, 472, 472), YEL, 12, 20); raised(im, (70, 60, 442, 170), INK, 7, 8); text(im, 'LIGHT THE TREE', 256, 116, 66, '#ffe88a', 340); d = ImageDraw.Draw(im); d.ellipse((130, 190, 382, 442), fill='#3a0c0a'); d.ellipse((146, 196, 366, 416), fill='#ff3424'); d.ellipse((180, 214, 270, 280), fill='#ff9a8a'); save('SVBTTN', im, .14)
    # Doors.
    im = img(wood(512, 512, 13, WALNUT, 128)); raised(im, (0, 0, 512, 34), YEL, 6); d = ImageDraw.Draw(im); [raised(im, (0, y, 512, y + 40), '#3a404a', 6) for y in (90, 380)]; raised(im, (230, 180, 282, 330), '#e8c040', 7, 8); save('SVDOOR', im, .22)
    im = Image.new('RGB', (512, 512)); raised(im, (0, 0, 512, 512), BLUE, 12); raised(im, (244, 0, 268, 512), INK, 4); d = ImageDraw.Draw(im)
    for q in (58, 296): raised(im, (q, 60, q + 158, 200), SNOW, 6); im.paste(grad(134, 116, .9, .5, ['3a1c08', 'a8641c', 'ffb83c', 'fff0b0'], q, .3), (q + 12, 72))
    raised(im, (60, 240, 452, 310), SNOW, 6, 12); text(im, 'ELVES ONLY', 256, 277, 60, RED, 350); raised(im, (290, 350, 346, 430), YEL, 6, 6); d = ImageDraw.Draw(im); d.ellipse((306, 368, 330, 392), fill=INK); d.rectangle((313, 384, 323, 412), fill=INK); save('SVBLUE', im, .16)
    im = Image.new('RGB', (512, 512), '#4a0c10'); a = arr(im) * (1.1 + .7 * np.sin(np.arange(512) / 13.)[None, :, None]); im = img(a); raised(im, (0, 0, 512, 60), YEL, 8); d = ImageDraw.Draw(im); [d.polygon([(x, 60), (x + 32, 104), (x + 64, 60)], fill=YEL) for x in range(0, 512, 64)]; save('SVCURT', im, .16)
    im = Image.new('RGB', (512, 512)); raised(im, (0, 0, 512, 512), '#8d9aa8', 12); d = ImageDraw.Draw(im); [raised(im, (12, y, 500, y + 60), '#c8d4e0', 6) for y in range(14, 480, 64)]; text(im, 'RINK CLOSED', 256, 240, 90, BLUE, 430); save('SVRNKD', im, .2)
    # Hints: a list with one name rubbed out, a stall with the hay kicked aside, a cracked peppermint.
    im = Image.open(HIRES / 'SVLODG.png').convert('RGB'); raised(im, (110, 110, 402, 440), '#f4e8c8', 6); text(im, 'NAUGHTY', 256, 150, 60, RED, 260); d = ImageDraw.Draw(im); [d.line((140, 196 + i * 34, 372 - (i * 47) % 90, 196 + i * 34), fill='#5a4a3a', width=7) for i in range(7)]; d.line((134, 294, 340, 300), fill=RED, width=12); d.rectangle((0, 0, 7, 512), fill=INK); d.rectangle((505, 0, 512, 512), fill=INK); save('SVHNTA', im, .18)
    im = img(wood(512, 512, 7, ['2a0806', '5c1410', '8c2018', 'b43824', 'd46a48'], 64)); d = ImageDraw.Draw(im); d.rectangle((0, 0, 9, 512), fill=INK); d.rectangle((503, 0, 512, 512), fill=INK); text(im, 'RUDY', 256, 150, 120, SNOW, 400); [d.line((int(x), 512, int(x) + int(r.integers(-30, 30)), 420 - int(r.integers(0, 60))), fill=('#c8a040', '#e8c860')[int(x) % 2], width=5) for x in r.integers(0, 512, 160)]; save('SVHNTB', im, .24)
    im = img(ramp(.5 + (noise(512, 512, 9, 8, 5) - .5) * .5, ['3c1a08', '7a3c14', 'a85c22', 'cc8038'])); save('SVGWAL', im, .14); d = ImageDraw.Draw(im); d.ellipse((90, 90, 422, 422), fill=SNOW); [d.pieslice((104, 104, 408, 408), k * 60, k * 60 + 30, fill=RED) for k in range(6)]; d.line([(256, 96), (240, 200), (280, 270), (250, 420)], fill=INK, width=9); d.rectangle((0, 0, 7, 512), fill=INK); d.rectangle((505, 0, 512, 512), fill=INK); save('SVHNTC', im, .14)
    # Side of the train: engine first, then a coach.
    w, h = 256 * K, 80 * K
    im = Image.new('RGB', (w, h), '#0c0e14'); raised(im, (0, 230, 1024, 270), INK, 5); d = ImageDraw.Draw(im)
    raised(im, (40, 90, 330, 210), '#1c5a34', 12, 40); raised(im, (60, 10, 116, 96), INK, 7); raised(im, (170, 40, 230, 96), YEL, 7, 20); raised(im, (330, 12, 500, 230), RED, 9); im.paste(grad(110, 80, .9, .5, ['3a1c08', 'a8641c', 'ffb83c', 'fff0b0'], 3, .3), (360, 44)); text(im, '13', 414, 178, 64, YEL)
    for q in (550, 790): raised(im, (q, 110, q + 210, 230), (GREEN, RED)[q > 600], 9); raised(im, (q - 6, 10, q + 216, 34), YEL, 6); [raised(im, (z, 34, z + 12, 112), YEL, 3) for z in (q, q + 99, q + 198)]
    d = ImageDraw.Draw(im)
    for x, q in ((100, 34), (190, 50), (300, 50), (400, 34), (600, 32), (712, 32), (840, 32), (952, 32)): d.ellipse((x - q, 300 - 2 * q + 6, x + q, 306), fill=INK); d.ellipse((x - q + 9, 300 - 2 * q + 15, x + q - 9, 297), fill=RED); d.ellipse((x - 8, 298 - q, x + 8, 314 - q), fill=YEL)
    save('SVTRAN', im, .16)
    im = Image.new('RGB', (512, 512)); raised(im, (0, 0, 512, 512), GREEN, 14); raised(im, (40, 40, 472, 220), INK, 8, 10); im = neon(im, lambda d, f, t: d.text((256, 132), 'ALL ABOARD', font=font(104), fill=f, anchor='mm', stroke_width=max(0, t // 4), stroke_fill=f), '#ffd23c', 6); raised(im, (150, 260, 362, 480), YEL, 9, 10); d = ImageDraw.Draw(im); d.ellipse((200, 310, 312, 422), fill=RED); d.polygon([(236, 336), (236, 396), (290, 366)], fill=SNOW); save('SVBORD', im, .14)


def sprites():
    out = HERE / 'indexed' / 'sprites'
    def put(name, im, size):
        im = im.resize(size, Image.LANCZOS); a = np.array(im); a[..., 3] = np.where(a[..., 3] > 110, 255, 0); a[a[..., 3] == 0] = 0
        Image.fromarray(a, 'RGBA').save(out / (name + 'A0.png'))
    def ball(d, box, c, n=9):
        x0, y0, x1, y1 = box; base = rgb(c)
        for k in range(n):
            f = k / n; g = .62 + .58 * f; q = tuple(int(min(255, v * g)) for v in base); d.ellipse((x0 + (x1 - x0) * f * .3, y0 + (y1 - y0) * f * .22, x1 - (x1 - x0) * f * .55, y1 - (y1 - y0) * f * .6), fill=q)
    # Concrete toadstools, two sizes on one lump of snow.
    im = Image.new('RGBA', (560, 560)); d = ImageDraw.Draw(im); d.ellipse((30, 480, 530, 558), fill='#c8d4ec')
    for x, y, s in ((200, 520, 1.), (420, 530, .56)):
        d.polygon([(x - 46 * s, y), (x - 34 * s, y - 230 * s), (x + 34 * s, y - 230 * s), (x + 46 * s, y)], fill='#d8ccb4'); d.polygon([(x + 6 * s, y), (x + 8 * s, y - 230 * s), (x + 34 * s, y - 230 * s), (x + 46 * s, y)], fill='#a89c88')
        d.pieslice((x - 190 * s, y - 420 * s, x + 190 * s, y - 40 * s), 180, 360, fill='#8a1610'); d.pieslice((x - 176 * s, y - 414 * s, x + 150 * s, y - 60 * s), 180, 360, fill='#c4231c'); d.ellipse((x - 190 * s, y - 256 * s, x + 190 * s, y - 206 * s), fill='#e8dcc4')
        for u, v, q in ((-90, -310, 30), (10, -350, 36), (100, -290, 26), (-20, -276, 22)): d.ellipse((x + (u - q) * s, y + (v - q * .8) * s, x + (u + q) * s, y + (v + q * .8) * s), fill='#f4ecd8')
        d.pieslice((x - 120 * s, y - 432 * s, x + 110 * s, y - 330 * s), 180, 360, fill=SNOW)
    put('SVTD', im, (140, 140))
    im = Image.new('RGBA', (320, 760)); d = ImageDraw.Draw(im); d.ellipse((30, 690, 250, 758), fill='#c8d4ec')
    path = [(130, 730 - k * 8) for k in range(68)] + [(130 + 75 - 75 * np.cos(t), 190 - 110 * np.sin(t)) for t in np.linspace(0, np.pi * 1.1, 40)]
    for k, (x, y) in enumerate(path): d.ellipse((x - 34, y - 34, x + 34, y + 34), fill='#7a1410' if (k // 9) % 2 else '#a8a8b0')
    for k, (x, y) in enumerate(path): d.ellipse((x - 29, y - 30, x + 25, y + 28), fill='#d8281e' if (k // 9) % 2 else '#f8f8f4')
    d.polygon([(130, 420), (40, 370), (46, 470)], fill=GREEN); d.polygon([(130, 420), (220, 370), (214, 470)], fill=GREEN); d.ellipse((106, 396, 154, 444), fill='#2f9a50'); put('SVCC', im, (74, 176))
    im = Image.new('RGBA', (400, 640)); d = ImageDraw.Draw(im); [ball(d, b, '#e6eefa') for b in ((50, 360, 350, 634), (90, 200, 310, 400), (122, 90, 278, 236))]
    d.rectangle((110, 92, 290, 110), fill=INK); d.rectangle((140, 6, 260, 100), fill='#241c2c'); d.rectangle((140, 74, 260, 92), fill=RED); [d.ellipse((x - 9, 136, x + 9, 154), fill=INK) for x in (172, 226)]; d.polygon([(196, 158), (204, 178), (290, 178)], fill='#f08a24'); [d.ellipse((192, y, 212, y + 20), fill=INK) for y in (270, 320, 430, 500)]; d.rectangle((110, 220, 290, 248), fill=GREEN); d.polygon([(240, 240), (282, 240), (292, 340), (252, 340)], fill=GREEN); d.line((90, 300, 10, 220), fill='#4a2c14', width=11); d.line((310, 300, 392, 240), fill='#4a2c14', width=11); put('SVSN', im, (88, 140))
    # Wooden soldier.
    im = Image.new('RGBA', (320, 860)); d = ImageDraw.Draw(im); raised(im, (50, 800, 270, 858), GREEN, 8); d = ImageDraw.Draw(im); [d.rectangle((x, 560, x + 66, 804), fill='#1c3f9c') for x in (86, 168)]; d.rectangle((152, 560, 168, 804), fill='#0c1c4c'); d.rounded_rectangle((70, 300, 250, 580), 22, fill=RED); d.rectangle((190, 310, 250, 570), fill='#8a1610'); d.rectangle((70, 510, 250, 540), fill=INK); [d.line((92, y, 226, y), fill=YEL, width=11) for y in (350, 400, 450)]
    for x in (28, 250): d.rounded_rectangle((x, 306, x + 44, 540), 16, fill='#a81c16'); d.ellipse((x - 2, 520, x + 46, 566), fill=SNOW); d.rectangle((x - 6, 296, x + 50, 322), fill=YEL)
    d.rectangle((96, 170, 224, 304), fill='#ecbc90'); d.rectangle((180, 170, 224, 304), fill='#c89468'); d.rounded_rectangle((90, 6, 230, 196), 26, fill=INK); d.rectangle((90, 164, 230, 190), fill=YEL); [d.ellipse((x - 9, 208, x + 9, 226), fill=INK) for x in (132, 188)]; d.rectangle((110, 246, 210, 262), fill='#3a1c10'); d.rectangle((124, 264, 196, 290), fill=SNOW); [d.line((x, 264, x, 290), fill=INK, width=4) for x in (142, 160, 178)]; put('SVNC', im, (76, 204))
    # Jack-in-the-Box, sprung.
    im = Image.new('RGBA', (400, 760)); raised(im, (50, 460, 350, 750), YEL, 14); d = ImageDraw.Draw(im); d.regular_polygon((200, 610, 90), 5, fill=RED); raised(im, (40, 440, 360, 476), BLUE, 8); d = ImageDraw.Draw(im)
    for k in range(7): d.ellipse((130 + k % 2 * 14, 300 + k * 22, 256 + k % 2 * 14, 336 + k * 22), outline='#aeb6bf', width=12)
    d.polygon([(90, 330), (200, 230), (310, 330), (260, 350), (200, 330), (140, 350)], fill=GREEN); d.ellipse((126, 110, 274, 270), fill='#f0c8a0'); d.polygon([(120, 160), (90, 20), (200, 104)], fill=RED); d.polygon([(280, 160), (310, 20), (200, 104)], fill=BLUE); [d.ellipse((x - 18, 8, x + 18, 44), fill=YEL) for x in (90, 310)]; [d.ellipse((x - 14, 160, x + 14, 192), fill=INK) for x in (168, 232)]; d.ellipse((180, 186, 220, 222), fill=RED); d.chord((150, 200, 250, 256), 0, 180, fill='#7a1410'); put('SVJB', im, (90, 170))
    # Star for the top of the tree.
    im = Image.new('RGBA', (400, 400)); d = ImageDraw.Draw(im); d.regular_polygon((200, 210, 190), 5, fill='#d89a14')
    pts = [(200 + q * np.sin(k * np.pi / 5), 210 - q * np.cos(k * np.pi / 5)) for k in range(10) for q in [190 if k % 2 == 0 else 80]]; im = Image.new('RGBA', (400, 400)); d = ImageDraw.Draw(im); d.polygon(pts, fill='#ffd23c'); [d.polygon([(200, 210), pts[k], pts[(k + 1) % 10]], fill='#fff2a8') for k in range(0, 10, 2)]; put('SVST', im, (100, 100))


if __name__ == '__main__':
    cottages(); big_fronts(); walls(); sky(); inside(); sprites()
