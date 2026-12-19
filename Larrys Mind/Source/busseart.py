"""Paints the MAP08 Busse Woods art, the limo chase art and the vehicle
sprites into indexed, in the Chapter 1 style (surfaceart.py materials,
Art.ps1 signs on the RMPIPE steel for key doors, propart.py painting for
props).

References for the shapes and colours:
  * Ned Brown Forest Preserve (Busse Woods), Elk Grove Village: oak and maple
    woods, split-rail fences, the Forest Preserves of Cook County brown signs
    with routed cream lettering, the elk pasture, Busse Lake and its dam with
    the concrete spillway.
  * Rental pontoon boat: two aluminium tubes, carpeted deck, rail panels and
    a canvas bimini top.
  * 1990s Lincoln Town Car stretch limousine, black, chrome trim, tinted
    glass; late-80s/90s mid-size sedans for the parked cars; a Ford Crown
    Victoria cruiser for the police.
  * Blue Satellite-style portable toilets; plywood paintball bunkers.

The vehicles are modelled as simple solids and drawn the way the Tempo sheet
reads: lit from the upper left, chrome picked out, dark rim, then shrunk.

Run it from anywhere with: python -I busseart.py   (needs NumPy and Pillow)
"""
from pathlib import Path
import sys
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
import surfaceart as sa
from surfaceart import (blur, noise, grain, ramp, light, grime, dither_tex, rgb, save, planks, metal_panels,
                        key_sign, dirt, turf, edge_distance, bevel, tid_jitter, fit, font)
import propart as pa
from castleart import ashlar

S = 4
OAK = ['0a0806', '1e1610', '3a2a1c', '5a4430', '806448', 'a88a66']
LEAF = ['040a04', '0c1a0a', '1a3414', '2c5220', '4a7432', '7ea050', 'b8cc7a']
BROWN_SIGN = '#5a3a22'
CREAM = '#f2e6c4'


def tree_line(w=128, h=384, seed=900, net=False, offshade=False):
    """A wall of woods: undergrowth, trunks, then layered canopy to the top."""
    r = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:h, 0:w]
    n = noise(w, h, (4, 12), seed, 5)
    col = ramp(.25 + n * .35, LEAF) * .55
    im = Image.fromarray(np.uint8(col))
    d = ImageDraw.Draw(im)
    # trunks
    for _ in range(7):
        x = r.integers(0, w)
        tw = r.integers(4, 11)
        top = r.integers(60, 180)
        for ox in (-w, 0, w):
            for i in range(tw):
                t = i / max(1, tw - 1)
                c = tuple(int(v) for v in ramp(np.array(.25 + .55 * (1 - abs(t - .3) * 1.4)), OAK))
                d.line((x + ox + i, top, x + ox + i, h), fill=c)
    col = np.asarray(im, float)
    # leaf clusters, denser high up and low in the brush
    from surfaceart import leaves  # noqa
    mask_t = np.zeros((h, w))
    for _ in range(900):
        cx, cy = r.random() * w, r.random() * h
        band = 1 if cy < 210 or cy > 320 else .35
        if r.random() > band:
            continue
        rad = 3 + r.random() * 7
        dx = (xx - cx + w / 2) % w - w / 2
        dy = yy - cy
        e = (dx / rad) ** 2 + (dy / (rad * .8)) ** 2
        m = e < 1
        z = .35 + .6 * (1 - e) * (1 - cy / h * .4) + r.random() * .1 - (dx + dy) / rad * .08
        mask_t = np.where(m & (z > mask_t), z, mask_t)
    leafcol = ramp(mask_t, LEAF)
    col = np.where((mask_t > 0)[..., None], leafcol, col)
    # ground and fallen leaves at the foot
    col[h - 10:] = ramp(.3 + noise(w, 10, (8, 1), seed + 5, 3) * .4, ['0e0a06', '2a1e12', '4a3a22', '6a5232'])
    col = col * (1 - .35 * (yy / h) ** 3)[..., None]
    if net:
        g = ((xx % 12 == 0) | ((yy + xx // 40) % 12 == 0))
        col = np.where(g[..., None], col * .4 + rgb('202428') * .6, col)
        col[:6] = ramp(np.full((6, w), .5), ['101010', '303438', '606870'])
        col[:, :3] = ramp(np.full((h, 3), .5), ['101010', '303438', '606870'])
    if offshade:
        col = col * np.array([1.06, 1.0, .94])
    return dither_tex(col, seed, 6)


def preserve_sign(base, x0, y0, w, h, lines):
    """Forest Preserves of Cook County sign: brown routed board on two posts."""
    im = Image.fromarray(np.uint8(base))
    c = pa.Canvas(base.shape[1], base.shape[0])
    for px in (x0 + 8, x0 + w - 14):
        c.rect(px, y0 + h, 6, base.shape[0] - (y0 + h) - 8, (70, 50, 30))
        c.line([(px, y0 + h), (px, base.shape[0] - 8)], (150, 110, 70), .8)
    c.rect(x0, y0, w, h, pa.INK)
    c.rect(x0 + 1, y0 + 1, w - 2, h - 2, BROWN_SIGN)
    c.line([(x0 + 1, y0 + 1), (x0 + w - 1, y0 + 1)], '#8a6040', 1)
    c.line([(x0 + 3, y0 + h - 3), (x0 + w - 3, y0 + h - 3)], '#3a2414', 1)
    for text, size, cy in lines:
        c.text(x0 + w / 2, y0 + cy, text, size, CREAM, width=w - 10, shadow=(30, 18, 10))
    over = c.im.resize(im.size, Image.LANCZOS)
    im.paste(over, (0, 0), over)
    return np.asarray(im.convert('RGB'), float)


def woods():
    save('BWTREES', tree_line())
    save('BWHS1', tree_line(offshade=True))
    save('BWNET', tree_line(seed=903, net=True))
    base = tree_line(256, 384, 904)
    save('BWGROVE', preserve_sign(base, 40, 230, 176, 70, [('BUSSE WOODS', 24, 20), ('GROVE 23', 20, 46),
                                                         ('FOREST PRESERVES OF COOK COUNTY', 9, 63)]))
    base = tree_line(384, 384, 905)
    save('BWROAD', preserve_sign(base, 60, 220, 264, 80, [('NED BROWN FOREST PRESERVE', 22, 24),
                                                        ('HIGGINS RD  EXIT  >', 22, 56)]))
    # split-rail fence (the faces of the fence strips are short)
    w, h = 64, 64
    n = noise(w, h, 4, 906, 4)
    col = ramp(.2 + n * .2, LEAF) * .5
    im = Image.fromarray(np.uint8(col)); d = ImageDraw.Draw(im)
    for y in (14, 34):
        for i in range(7):
            c = tuple(int(v) for v in ramp(np.array(.2 + .7 * (1 - abs(i - 2) / 4)), OAK))
            d.line((0, y + i, w, y + i + 2), fill=c)
    for x in (6, 40):
        for i in range(8):
            c = tuple(int(v) for v in ramp(np.array(.15 + .6 * (1 - abs(i - 3) / 4)), OAK))
            d.line((x + i, 4, x + i, h), fill=c)
    save('BWFENC', dither_tex(np.asarray(im, float), 906, 5))


def barn():
    stops = ['1a0604', '3e0e0a', '661812', '8a2418', 'aa3a26', 'c86a4a']
    planks('BWBARN', stops, 910, width=8, w=64, h=128)
    col = sa.load('BWBARN')[0]
    col[:4] = rgb('e8e0d0') * .8
    col[-4:] = rgb('e8e0d0') * .7
    save('BWBARN', col)
    im = Image.fromarray(np.uint8(col)); d = ImageDraw.Draw(im)
    r = np.random.default_rng(911)
    for _ in range(4):
        x, y = r.integers(6, 58), r.integers(10, 50)
        pts = [(x, y)]
        for _ in range(6):
            x = int(np.clip(x + r.integers(-6, 7), 2, 61)); y += r.integers(8, 14)
            pts.append((x, y))
        d.line(pts, fill=(90, 60, 10), width=3)
        d.line(pts, fill=(255, 206, 80), width=1)
    save('BWHNT', dither_tex(np.asarray(im, float), 912, 4))


def bark(name, seed, offshade=False):
    w, h = 64, 64
    yy, xx = np.mgrid[0:h, 0:w]
    n = noise(w, h, (8, 2), seed, 5)
    ridges = np.sin(xx * .9 + noise(w, h, (2, 4), seed + 1, 3) * 9) * .5 + .5
    hgt = ridges * .8 + n * .4
    col = ramp(.3 + ridges * .35 + (n - .5) * .3, OAK) * light(hgt, 1.0)[..., None]
    moss = noise(w, h, 4, seed + 3, 4) > .62
    col = np.where(moss[..., None], col * .5 + ramp(n, LEAF) * .5, col)
    if offshade:
        col = col * np.array([1.08, 1.02, .95])
    save(name, dither_tex(col, seed, 6))


def shore():
    dirt('BWBANK', 920, ['0c0a06', '241c12', '3e3020', '5a4630', '7a6244', '9a8262'], pebbles=80)
    col = sa.load('BWBANK')[0]
    col[-10:] = col[-10:] * .55 + rgb('0c3040') * .35
    save('BWBANK', col)
    turf('BWIVY', 921, ['060c04', '12240c', '24441a', '3c6a26', '66962e', 'a8c04a'], clover=.4, blades=500)
    col = sa.load('BWIVY')[0]
    im = Image.fromarray(np.uint8(col)); d = ImageDraw.Draw(im)
    r = np.random.default_rng(922)
    for _ in range(26):   # leaves of three
        x, y = r.integers(2, 62), r.integers(2, 62)
        for a in (0, 2.1, 4.2):
            cx, cy = x + math.cos(a) * 3, y + math.sin(a) * 3
            d.ellipse((cx - 2.6, cy - 1.8, cx + 2.6, cy + 1.8), fill=(70, 130, 30) if a else (110, 60, 20))
        d.point((x, y), fill=(200, 60, 40))
    save('BWIVY', dither_tex(np.asarray(im, float), 923, 4))
    # wet drained spillway concrete with a silt line
    w = h = 64
    n = noise(w, h, 4, 924, 5)
    fine = grain(w, h, 925)
    col = ramp(.35 + (n - .5) * .3 + (fine - .5) * .2, ['0e1012', '22262a', '3a4044', '565c60', '7a8084', 'a0a6a8'])
    dist, _ = edge_distance(w, h, 64, 32)
    col = col * (1 - .4 * (dist < 1))[..., None]
    puddle = noise(w, h, 3, 926, 4) > .63
    col = np.where(puddle[..., None], col * .5 + rgb('1a3a48') * .4, col)
    save('BWSPILL', dither_tex(col, 924, 4))
    # the grills' coals and grate
    n = noise(w, h, 4, 927, 5)
    glow = np.clip(n * 1.3 - .35 + (fine - .5) * .5, 0, 1)
    col = ramp(glow, ['060606', '1a1412', '3a1a0e', 'a02a08', 'ff7a1a', 'ffd870'])
    yy, xx = np.mgrid[0:h, 0:w]
    grate = (xx % 8 < 2) | (yy % 32 < 2)
    col = np.where(grate[..., None], ramp(.35 + 0 * n, ['0a0a0c', '2a2c30', '50545a', '8a8e94']), col)
    save('BWGRILL', dither_tex(col, 927, 5))


def shack():
    planks('BWSHAK', ['08140c', '14281a', '1e3e28', '2c5838', '467850', '6a9c70'], 930, width=12, w=64, h=128)
    col = sa.load('BWSHAK')[0]
    col[:6] = rgb('e8e2d0') * .8
    save('BWSHAK', col)
    # hull of the wrecked ranger boat: white fibreglass with a green stripe, mud
    w = h = 64
    n = noise(w, h, 4, 931, 5)
    col = ramp(.6 + (n - .5) * .3, ['3a3a36', '7a7a74', 'b0b0a8', 'd8d8d0', 'f4f4ec'])
    col[20:28] = ramp(.5 + (n[20:28] - .5) * .3, ['0a2412', '164a24', '2a7a3a', '4aa060'])
    col[-18:] = col[-18:] * .45 + rgb('3a3020') * .4
    col = col * grime(w, h, 932, .4, bottom=.5)[..., None]
    save('BWHULL', dither_tex(col, 931, 5))
    # floodgate: riveted steel with a yellow and black edge
    metal_panels('BWGATE', ['0a0c10', '1e242c', '344050', '50606e', '7a8a96', 'b6c2c8'], 933, pw=64, ph=32, w=128, h=128)
    col = sa.load('BWGATE')[0]
    yy, xx = np.mgrid[0:12, 0:128]
    stripe = ((xx + yy) // 8) % 2 == 0
    col[-12:] = np.where(stripe[..., None], rgb('e0b020'), rgb('141414'))
    save('BWGATE', col)


def johns():
    w, h = 64, 128
    n = noise(w, h, 4, 940, 5)
    yy, xx = np.mgrid[0:h, 0:w]
    ribs = (np.sin(xx * math.pi / 8) * .5 + .5)
    col = ramp(.35 + ribs * .3 + (n - .5) * .2, ['04102a', '0a2250', '163a80', '2a5aaa', '5a88d0', 'a8c8f0'])
    col[:14] = ramp(.5 + (n[:14] - .5) * .2, ['c8c8c8', 'e8e8e8', 'ffffff'])
    col[:, :3] = col[:, :3] * .4
    col = col * grime(w, h, 941, .3, bottom=.4)[..., None]
    save('BWJOHN', dither_tex(col, 940, 5))
    door = col.copy()
    im = Image.fromarray(np.uint8(door)); d = ImageDraw.Draw(im)
    d.rectangle((8, 20, 56, 124), outline=(10, 20, 50))
    for y in range(26, 40, 3):
        d.line((18, y, 46, y), fill=(10, 20, 50))
    d.rectangle((44, 66, 54, 72), fill=(30, 160, 60))
    d.text((30, 76), 'VACANT', fill=(240, 240, 240))
    save('BWJOHND', dither_tex(np.asarray(im, float), 942, 3))
    n = noise(64, 64, 4, 943, 4)
    save('BWJOHNF', dither_tex(ramp(.4 + (n - .5) * .3, ['0a1a3a', '1a3a70', '3060a0', '6090c8']), 943, 4))


def plywood():
    stops = ['3a2a14', '6a5028', '9a7a44', 'c0a066', 'dcc088', 'f0dcb0']
    for name, seed, off in [('BWPLYW', 950, False), ('BWPLYX', 950, True)]:
        w = h = 64
        n = noise(w, h, (2, 8), seed, 5)
        grainl = noise(w, h, (1, 16), seed + 1, 4)
        col = ramp(.45 + (n - .5) * .4 + (grainl - .5) * .3, stops)
        col[:, 31:33] = col[:, 31:33] * .45
        r = np.random.default_rng(seed + 2)
        im = Image.fromarray(np.uint8(col)); d = ImageDraw.Draw(im)
        for _ in range(6):   # paintball splats
            x, y = r.integers(4, 60), r.integers(4, 60)
            c = [(240, 60, 160), (60, 220, 60), (250, 200, 30), (40, 120, 250)][r.integers(0, 4)]
            d.ellipse((x - 4, y - 3, x + 4, y + 3), fill=c)
            for _ in range(5):
                a = r.random() * 6.28
                L = 4 + r.random() * 6
                d.line((x, y, x + math.cos(a) * L, y + math.sin(a) * L), fill=c, width=1)
        col = np.asarray(im, float) * grime(w, h, seed + 3, .3, bottom=.3)[..., None]
        if off:
            col = col * np.array([1.07, 1.03, .96])
        save(name, dither_tex(col, seed, 5))


def highway_sign(line1, line2, color):
    cc = pa.Canvas(256, 256)
    cc.rect(118, 120, 8, 136, (120, 124, 130))
    cc.rect(40, 40, 176, 86, pa.INK)
    cc.rect(42, 42, 172, 82, color)
    cc.line([(46, 46), (210, 46), (210, 120), (46, 120), (46, 46)], '#f0f0f0', 1.4)
    cc.text(128, 72, line1, 30, '#ffffff', width=150, shadow=None)
    cc.text(128, 104, line2, 16, '#ffffff', width=150, shadow=None)
    return cc.im.resize((256, 256), Image.LANCZOS)


def signs():
    key_sign('BWKEYB', 'PONTOON', '#58b4ff', 30)
    key_sign('BWKEYY', 'RANGER', '#ffd23a', 34)
    key_sign('BWKEYR', 'VIP ONLY', '#ff4a3a', 32)
    # chase: suburban backdrop, street signs, the office tower and its garage
    w, h = 256, 256
    r = np.random.default_rng(960)
    sky = ramp(np.linspace(.9, .4, h)[:, None] + 0 * np.zeros((h, w)), ['6a8aa8', '9ab8d0', 'c8dce8'])
    im = Image.fromarray(np.uint8(sky)); c = pa.Canvas(w, h)
    x = 0
    k = 0
    while x < w:
        bw = int(r.integers(60, 120)); top = int(r.integers(90, 150))
        face = [(150, 130, 110), (120, 110, 100), (170, 160, 140), (110, 90, 80)][k % 4]
        c.rect(x, top, bw, h - top, face)
        c.line([(x, top), (x + bw, top)], (230, 220, 200), 1)
        for wx in range(x + 6, x + bw - 10, 16):
            c.rect(wx, top + 18, 10, 14, (40, 60, 80))
        c.rect(x + 6, h - 60, bw - 12, 22, (30, 30, 34))
        c.text(x + bw / 2, h - 49, ['DRY CLEAN', 'VIDEO', 'PIZZA', 'NAILS', 'LIQUORS', 'TANNING'][k % 6], 13,
               ['#ff5a5a', '#ffd23a', '#7ae07a', '#ff8ad8', '#58b4ff', '#ffa040'][k % 6], width=bw - 18)
        x += bw; k += 1
    c.rect(0, h - 30, w, 30, (70, 70, 72))
    c.rect(0, h - 34, w, 4, (160, 160, 150))
    over = c.im.resize((w, h), Image.LANCZOS)
    im.paste(over, (0, 0), over)
    col = np.asarray(im, float) * grime(w, h, 961, .25, bottom=.3)[..., None]
    save('BWSUBUR', dither_tex(col, 960, 6))
    for name, line1, line2, color in [('BWHIGG', 'HIGGINS RD', 'IL 72  WEST', '#1e6a3a'),
                                       ('BWGOLF', 'GOLF RD', 'IL 58  WEST', '#1e6a3a'),
                                       ('BWSCHM', 'SCHAUMBURG', 'OFFICE PARK  >', '#1e4a8a')]:
        base = np.asarray(Image.open(sa.OUT / 'BWSUBUR.png').convert('RGB'), float)
        over = highway_sign(line1, line2, color)
        im = Image.fromarray(np.uint8(base)); im.paste(over, (0, 0), over)
        save(name, np.asarray(im, float))
    # office: blue-green curtain wall with mullions
    w, h = 128, 256
    yy, xx = np.mgrid[0:h, 0:w]
    n = noise(w, h, 4, 970, 4)
    refl = np.clip(1 - np.abs(((xx * .6 + yy) % 160) - 60) / 60, 0, 1)
    col = ramp(.25 + refl * .4 + (n - .5) * .15, ['061218', '0e2a34', '1a4a58', '3a7a88', '8ac4cc', 'e8fcff'])
    mull = (xx % 32 < 2) | (yy % 48 < 3)
    col = np.where(mull[..., None], ramp(.5 + 0 * n, ['1a1c20', '4a4e54', '9aa0a6']), col)
    save('BWOFFC', dither_tex(col, 970, 4))
    w, h = 320, 128
    metal_panels('BWGARG', ['0a0a0c', '202226', '3a3e44', '5a6066', '8a9096', 'c0c6ca'], 971, pw=320, ph=16, w=w, h=h, rivets=False)
    col = sa.load('BWGARG')[0]
    im = Image.fromarray(np.uint8(col)); c = pa.Canvas(w, h)
    c.rect(90, 4, 140, 22, pa.INK)
    c.text(160, 15, 'REGIONAL', 18, '#e8c860', width=130, shadow=None)
    over = c.im.resize((w, h), Image.LANCZOS); im.paste(over, (0, 0), over)
    save('BWGARG', np.asarray(im, float))


# ---------------------------------------------------------------- vehicles
def box3(x0, x1, y0, y1, z0, z1, col, taper=0.0):
    """A box along x (front +x), y across, z up. taper narrows the top in y."""
    t = taper
    P = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
         (x0, y0 + t, z1), (x1, y0 + t, z1), (x1, y1 - t, z1), (x0, y1 - t, z1)]
    faces = [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (2, 6, 7, 3), (1, 5, 6, 2), (0, 3, 7, 4)]
    return [([P[i] for i in f], col) for f in faces]


def wedge(x0, x1, y0, y1, z0, z1, xt0, xt1, col, taper=0.0):
    """A cabin: bottom from x0..x1, top from xt0..xt1 (sloped glass ends)."""
    t = taper
    P = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
         (xt0, y0 + t, z1), (xt1, y0 + t, z1), (xt1, y1 - t, z1), (xt0, y1 - t, z1)]
    faces = [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (2, 6, 7, 3), (1, 5, 6, 2), (0, 3, 7, 4)]
    return [([P[i] for i in f], col) for f in faces]


def wheel(x, y, r, wdt, col='#141416', hub='#b8bcc4'):
    out = []
    n = 12
    ring = [(x + r * math.cos(2 * math.pi * k / n), r + r * math.sin(2 * math.pi * k / n)) for k in range(n)]
    for k in range(n):
        a, b = ring[k], ring[(k + 1) % n]
        out.append(([(a[0], y, a[1]), (b[0], y, b[1]), (b[0], y + wdt, b[1]), (a[0], y + wdt, a[1])], col))
    for yy in (y, y + wdt):
        out.append(([(p[0], yy, p[1]) for p in ring], col))
        hubr = [(x + r * .55 * math.cos(2 * math.pi * k / 8), yy + (-.5 if yy == y else .5), r + r * .55 * math.sin(2 * math.pi * k / 8)) for k in range(8)]
        out.append((hubr, hub))
    return out


def render(faces, rot, scale, w, h, elev=10.0, seed=0, ground=0):
    th = math.radians((rot - 1) * 45)
    ph = math.radians(elev)
    f = np.array([-math.cos(th) * math.cos(ph), -math.sin(th) * math.cos(ph), -math.sin(ph)])
    up = np.array([0, 0, 1.0])
    right = np.cross(f, up); right /= np.linalg.norm(right)
    upv = np.cross(right, f)
    L = -right * .55 + upv * .75 - f * .35
    L /= np.linalg.norm(L)
    c = pa.Canvas(w, h)
    items = []
    for pts, col in faces:
        P = np.array(pts, float)
        n = np.cross(P[1] - P[0], P[2] - P[0])
        nl = np.linalg.norm(n)
        if nl < 1e-9:
            continue
        n /= nl
        cen = P.mean(0)
        if np.dot(n, cen) < 0 and len(P) == 4:
            pass
        if np.dot(n, -f) <= 0:
            n = -n
            if len(P) > 4 or True:
                pass
        depth = np.dot(cen, f)
        items.append((depth, P, n, col))
    items.sort(key=lambda t: -t[0])
    for depth, P, n, col in items:
        k = .5 + .75 * max(0.0, float(np.dot(n, L))) + .1 * max(0.0, n[2])
        scr = [(w / 2 + np.dot(p, right) * scale, h - 4 - (np.dot(p, upv) - ground) * scale) for p in P]
        base = pa.rgb(col) if isinstance(col, str) else col
        c.poly(scr, pa.shade(base, k), outline=pa.shade(base, .45), width=.5)
    c.grit(seed, 10)
    col, alpha = c.finish()
    # Soft volume and wear over the flat facets, like the digitized sprites.
    yy, xx = np.mgrid[0:h, 0:w]
    lum = col.mean(2) / 255
    sh = light(blur(lum, 1.0) * 2.5, .6, wrap=False)
    col = col * sh[..., None] * (1.12 - .3 * yy / h)[..., None]
    glass = (col[..., 2] > col[..., 0] + 12) & (col[..., 1] > col[..., 0] + 4) & (col.mean(2) < 80) & (col[..., 1] < 70) & alpha
    streak = (((xx + yy * 1.6) % 46) < 5)
    col = np.where((glass & streak)[..., None], col * .5 + 150, col)
    col = col * (1 + (noise(w, h, (max(2, w // 24), max(2, h // 24)), seed, 4) - .5) * .18)[..., None]
    return np.clip(col, 0, 255), alpha


def sedan(paint, police=False):
    L, W = 140, 54
    f = []
    f += box3(-L / 2, L / 2, -W / 2, W / 2, 6, 24, paint)
    f += box3(-L / 2 + 2, L / 2 - 2, -W / 2 + 1, W / 2 - 1, 24, 30, paint, taper=2)
    f += wedge(-26, 30, -W / 2 + 4, W / 2 - 4, 30, 44, -16, 14, '#1c2c40', taper=3)
    f += box3(-15, 13, -W / 2 + 7, W / 2 - 7, 44, 46, paint)
    f += box3(L / 2 - 1, L / 2 + 1, -W / 2 + 4, -W / 2 + 14, 16, 22, '#fff4c0')
    f += box3(L / 2 - 1, L / 2 + 1, W / 2 - 14, W / 2 - 4, 16, 22, '#fff4c0')
    f += box3(-L / 2 - 1, -L / 2 + 1, -W / 2 + 3, -W / 2 + 14, 16, 22, '#c81818')
    f += box3(-L / 2 - 1, -L / 2 + 1, W / 2 - 14, W / 2 - 3, 16, 22, '#c81818')
    f += box3(L / 2 - 1, L / 2 + 2, -W / 2, W / 2, 6, 10, '#b8bcc4')
    f += box3(-L / 2 - 2, -L / 2 + 1, -W / 2, W / 2, 6, 10, '#b8bcc4')
    for x in (-8, 26):                                                      # door seams
        f += box3(x, x + 1, -W / 2 - .6, W / 2 + .6, 8, 29, '#0a0a0c')
    for x in (-2, 32):                                                      # handles
        f += box3(x, x + 6, -W / 2 - 1, W / 2 + 1, 24, 26, '#c8ccd4')
    for y0 in (-W / 2 - 5, W / 2 + 1):                                        # mirrors
        f += box3(26, 30, y0, y0 + 4, 32, 37, paint)
    if police:
        f += box3(-6, 6, -16, 16, 46, 52, '#202024')
        f += box3(-6, 6, -16, 0, 47, 53, '#e01818')
        f += box3(-6, 6, 0, 16, 47, 53, '#1838e0')
    for x in (-44, 44):
        for y in (-W / 2 - 1, W / 2 - 7):
            f += wheel(x, y, 11, 8)
    return f


def limo():
    L, W = 254, 58
    paint = '#16161a'
    f = []
    f += box3(-L / 2, L / 2, -W / 2, W / 2, 6, 24, paint)
    f += box3(-L / 2 + 2, L / 2 - 2, -W / 2 + 1, W / 2 - 1, 24, 30, paint, taper=2)
    f += wedge(-96, 74, -W / 2 + 4, W / 2 - 4, 30, 46, -86, 56, '#122030', taper=3)
    f += box3(-84, 54, -W / 2 + 7, W / 2 - 7, 46, 48, paint)
    f += box3(-L / 2, L / 2, -W / 2 - .5, W / 2 + .5, 22, 24, '#d0d4dc')     # chrome belt
    f += box3(L / 2 - 1, L / 2 + 1, -W / 2 + 4, -W / 2 + 15, 16, 22, '#fff4c0')
    f += box3(L / 2 - 1, L / 2 + 1, W / 2 - 15, W / 2 - 4, 16, 22, '#fff4c0')
    f += box3(L / 2 - 1, L / 2 + 2, -12, 12, 12, 22, '#c8ccd4')               # grille
    for x in (-60, -20, 20, 50):                                            # door seams
        f += box3(x, x + 1, -W / 2 - .6, W / 2 + .6, 8, 29, '#050506')
    for y0 in (-W / 2 - 5, W / 2 + 1):                                        # mirrors
        f += box3(50, 54, y0, y0 + 4, 32, 37, paint)
    f += box3(L / 2 - 8, L / 2 - 6, -2, 2, 30, 38, '#d0d4dc')                  # hood ornament
    f += box3(-L / 2 - 1, -L / 2 + 1, -W / 2 + 3, -W / 2 + 16, 14, 22, '#c81818')
    f += box3(-L / 2 - 1, -L / 2 + 1, W / 2 - 16, W / 2 - 3, 14, 22, '#c81818')
    f += box3(-L / 2 - 2, -L / 2 + 1, -14, 14, 14, 20, '#e8e0c0')              # plate
    f += box3(L / 2 - 1, L / 2 + 2, -W / 2, W / 2, 6, 10, '#b8bcc4')
    f += box3(-L / 2 - 2, -L / 2 + 1, -W / 2, W / 2, 6, 10, '#b8bcc4')
    for x in (-86, 86):
        for y in (-W / 2 - 1, W / 2 - 7):
            f += wheel(x, y, 12, 8)
    return f


def pontoon():
    L, W = 220, 100
    f = []
    for y in (-36, 20):
        f += box3(-L / 2 + 8, L / 2 - 4, y, y + 16, 0, 14, '#c0c4cc')
        f += box3(L / 2 - 4, L / 2 + 8, y + 3, y + 13, 2, 12, '#a8acb4')
    f += box3(-L / 2, L / 2, -W / 2, W / 2, 14, 20, '#5a5e66')
    f += box3(-L / 2 + 2, L / 2 - 2, -W / 2 + 2, W / 2 - 2, 20, 21, '#3a4a6a')   # carpet
    for y0, y1 in [(-W / 2, -W / 2 + 3), (W / 2 - 3, W / 2)]:
        f += box3(-L / 2 + 6, L / 2 - 20, y0, y1, 21, 46, '#e8e8e4')
        f += box3(-L / 2 + 6, L / 2 - 20, y0, y1, 24, 36, '#1e5a9a')
    f += box3(-L / 2 + 6, -L / 2 + 9, -W / 2, W / 2, 21, 46, '#e8e8e4')
    f += box3(10, 40, -14, 14, 21, 50, '#d8d8d0')                               # helm console
    f += box3(-60, 40, -W / 2 + 4, W / 2 - 4, 78, 82, '#2a5a8a')                # bimini top
    for x in (-58, 36):
        for y in (-W / 2 + 6, W / 2 - 8):
            f += box3(x, x + 2, y, y + 2, 46, 78, '#c8ccd4')
    f += box3(-L / 2 - 14, -L / 2, -12, 12, 4, 30, '#2a2a2e')                    # outboard
    return f


def vehicles():
    spr = pa.SPR
    names = {1: '1', 2: '2', 3: '3', 4: '4', 5: '5'}
    def write(prefix, frame, model, scale, w, h, seed):
        for rot in range(1, 6):
            col, alpha = render(model, rot, scale, w, h, seed=seed + rot)
            if rot in (1, 5):
                pa.save('%s%s%d' % (prefix, frame, rot), col, alpha)
            else:
                pa.save('%s%s%d%s%d' % (prefix, frame, rot, frame, 10 - rot), col, alpha)
    # c2art.py owns these rotations when the new atlases are installed.
    if not (Path(__file__).parent / 'ch2art/chase.png').is_file():
        write('BWLM', 'A', limo(), 2.0, 540, 140, 980)
        for k, paint in enumerate(['#8a1a1a', '#c8c8c0', '#1e3a6a', '#3a5a3a']):
            write('BWCR', 'ABCD'[k], sedan(paint), 2.0, 320, 130, 990 + 10 * k)
        write('BWCR', 'E', sedan('#101014', police=True), 2.0, 320, 140, 1040)
        write('BWPN', 'A', pontoon(), 2.0, 480, 200, 1050)


def sky():
    """BWSKY: a clear Sunday afternoon over the preserve, cumulus drifting,
    the far tree line along the bottom, same layout as ILSKY and RFSKY."""
    w, h = 1024, 256
    yy, xx = np.mgrid[0:h, 0:w]
    col = ramp(yy / h * 1.1, ['2a5c9a', '3a76b4', '5a98cc', '8cbade', 'c4dcec'])
    cl = noise(w, h, (8, 3), 1100, 6, .6)
    cl = np.clip((cl - .52) * 4.5, 0, 1) * np.clip(1.2 - yy / h * 1.3, 0, 1)
    shade = light(blur(cl, 2) * 4, .8, wrap=True)
    cloud = ramp(np.clip(.55 + cl * .4, 0, 1), ['8a9ab0', 'c8d2de', 'eef2f6', 'ffffff']) * shade[..., None]
    col = col * (1 - cl[..., None]) + cloud * cl[..., None]
    ridge = 196 + 14 * noise(w, 1, (24, 1), 1101, 5)[0] + 6 * noise(w, 1, (96, 1), 1102, 3)[0]
    trees = yy > ridge[None, :]
    col = np.where(trees[..., None], ramp(np.clip((yy - 190) / 66, 0, 1), ['2a4a2a', '1a3220', '0c1a10', '060c08']), col)
    save('BWSKY', dither_tex(col, 1100, 5))


def main():
    sky(); woods(); barn(); bark('BWBARK', 935); bark('BWLOGX', 935, True); shore(); shack(); johns(); plywood(); signs()
    vehicles()
    print('MAP08 Busse Woods art painted')


if __name__ == '__main__':
    main()
