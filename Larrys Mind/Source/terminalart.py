"""Chapter 2 art for MAP05 (O'Hare) and MAP06 (Rosemont), painted in the
Chapter 1 way: surfaceart.py's lit, gritty height-map materials (about 255
colours a texture), goldart.py's wayfinding bands and Doom-style hint panels.
Pictures (the 737, the departures board, shelves, the keynote screen) are
drawn big, lit from the upper left, then shrunk like propart.py's props.

Run it from Source with: python -I ohareart.py and python -I rosemontart.py
(after goldart.py and surfaceart.py, which it borrows from).
"""
import zlib
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import surfaceart as S
from surfaceart import noise, grain, ramp, light, grime, dither_tex, edge_distance, bevel, tid_jitter, rgb, save, STEEL
import goldart as G

TEX = S.OUT


def seed_of(name):
    return zlib.crc32(name.encode()) % 100000


def finish(im, name, grit=.22, dither=6, edge_light=True):
    """Turn a flat PIL drawing into a Chapter 1 material: per-pixel grit,
    mottled grime and the upper-left light on its own luminance."""
    a = np.asarray(im.convert('RGB'), float)
    h, w = a.shape[:2]
    sd = seed_of(name)
    if edge_light:
        lum = a.mean(2) / 255
        a = a * np.clip(light(S.blur(lum, .8) * 1.4, .9), .55, 1.45)[..., None]
    a = a * grime(w, h, sd, grit, bottom=.15)[..., None]
    save(name, dither_tex(a, sd, dither))


def big(w, h, k=4, fill=(0, 0, 0)):
    im = Image.new('RGB', (w * k, h * k), fill)
    return im, ImageDraw.Draw(im), k


def shrink(im, w, h):
    return im.resize((w, h), Image.LANCZOS)


def band(name, text, accent, width):
    im = Image.new('RGBA', (width, 48))
    G.header(name, text, accent, im)
    a = np.asarray(im.convert('RGB'), float)
    save(name, dither_tex(a, seed_of(name), 4))


def flat_black(name, w=64, h=64):
    n = noise(w, h, 4, seed_of(name), 4)
    save(name, ramp(.2 + (n - .5) * .2, ['050507', '101014', '1c1c22', '2a2a30']))


# ------------------------------------------------------------- materials
def terrazzo(name, base, chips, seed):
    w = h = 128
    n = noise(w, h, 4, seed, 5)
    col = ramp(.5 + (n - .5) * .4, base)
    r = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:h, 0:w]
    for _ in range(520):
        cx, cy = r.random() * w, r.random() * h
        rr = .6 + r.random() * 1.6
        c = rgb(chips[r.integers(len(chips))])
        d = ((xx - cx + w / 2) % w - w / 2) ** 2 + ((yy - cy + h / 2) % h - h / 2) ** 2
        col = np.where((d < rr * rr)[..., None], c * (.85 + .3 * r.random()), col)
    # brass divider strips every 64 and a polished sheen
    strip = (xx % 64 < 1) | (yy % 64 < 1)
    col = np.where(strip[..., None], ramp(.6 + 0 * n, S.BRASS), col)
    sheen = 1 + .08 * np.clip(1 - np.abs(((xx + yy) % 128) / 128 - .4) * 5, 0, 1)
    col = col * sheen[..., None] * grime(w, h, seed + 3, .18)[..., None]
    save(name, dither_tex(col, seed, 5))


def ohare_carpet(name, seed):
    """O'Hare's busy concourse carpet: deep teal with a scatter of coloured
    geometric confetti."""
    w = h = 64
    r = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:h, 0:w]
    pat = np.zeros((h, w))
    col_idx = np.full((h, w), -1)
    shapes = ['d45a3c', 'e8b440', '6fb0d8', 'c8ccd0', '9a4fa0']
    for i in range(34):
        cx, cy = r.random() * w, r.random() * h
        kind = r.integers(3)
        dx = (xx - cx + w / 2) % w - w / 2
        dy = (yy - cy + h / 2) % h - h / 2
        if kind == 0:
            m = (np.abs(dx) + np.abs(dy)) < 2.5
        elif kind == 1:
            m = (np.abs(dx) < 3.5) & (np.abs(dy) < .8)
        else:
            m = (dx * dx + dy * dy) < 3.2
        col_idx = np.where(m, r.integers(len(shapes)), col_idx)
    fine = grain(w, h, seed)
    weave = ((xx + yy) % 2) * .07
    n = noise(w, h, 4, seed, 5)
    col = ramp(.42 + (n - .5) * .35 + (fine - .5) * .3 + weave, ['041416', '0a2a30', '134048', '1d5a62', '3c7a7c'])
    for i, s in enumerate(shapes):
        col = np.where((col_idx == i)[..., None], rgb(s) * (.8 + .3 * fine[..., None]), col)
    col = col * light(S.blur(fine, .6) + n, .6)[..., None] * grime(w, h, seed + 3, .3)[..., None]
    save(name, col)


def wall_panels(name, stops, seed, w=64, h=128, pw=64, ph=64, base=None, rail=None, kick=None):
    """Enamelled steel panels on a reveal grid, as in the 1987 terminal."""
    dist, tid = edge_distance(w, h, pw, ph)
    n = noise(w, h, 4, seed, 5)
    vg = np.arange(h)[:, None] / h
    t = .62 + (n - .5) * .18 + tid_jitter(tid, seed, .06) + (.1 - vg * .2)
    col = ramp(t, stops) * light(bevel(dist, 3) * 1.2, .9)[..., None]
    col = col * (1 - .6 * (dist < 1))[..., None]
    if rail:
        y0 = int(h * .55)
        col[y0:y0 + 5] = ramp(np.array([.9, .7, .5, .3, .15])[:, None] + 0 * n[:5], rail)
    if kick:
        col[h - 10:h] = ramp(np.full((10, w), .3) + noise(w, 10, (4, 1), seed, 3) * .3, kick)
    col = col * grime(w, h, seed + 4, .2, bottom=.35)[..., None]
    save(name, dither_tex(col, seed, 5))


def belt(name, seed):
    """Black rubber conveyor slats with steel hinge lines."""
    w = h = 64
    yy, xx = np.mgrid[0:h, 0:w]
    n = noise(w, h, 4, seed, 4)
    slat = (yy % 16)
    prof = np.clip(np.sin(slat / 16 * np.pi) * 1.2, 0, 1)
    col = ramp(.18 + prof * .25 + (n - .5) * .12, ['050506', '121215', '1f2024', '34363c', '5a5e66'])
    col = np.where((slat == 0)[..., None], ramp(.55 + 0 * n, STEEL), col)
    scuff = noise(w, h, 8, seed + 1, 3)
    col = col * (1 + .25 * np.clip((scuff - .6) * 5, 0, 1))[..., None]
    save(name, dither_tex(col, seed, 4))


def stainless(name, seed, w=64, h=64, ribs=False):
    n = noise(w, h, (1, 32), seed, 3)
    yy, xx = np.mgrid[0:h, 0:w]
    t = .55 + (n - .5) * .4 + .1 * np.sin(yy / h * np.pi)
    col = ramp(t, ['1a1e24', '444c56', '7d8790', 'b8c0c6', 'eef2f4'])
    if ribs:
        r = yy % 16
        col = col * (1 - .35 * (r == 0) + .2 * (r == 1))[..., None]
    col = col * grime(w, h, seed + 2, .22, bottom=.4)[..., None]
    save(name, dither_tex(col, seed, 4))


# ---------------------------------------------------------------- O'Hare
def boeing(name, h=136, w=256):
    """737 fuselage side: white crown, cabin windows, blue cheatline,
    polished grey belly. Painted at 4x and shrunk."""
    im, d, k = big(w, h, fill=(232, 234, 236))
    W, H = w * k, h * k
    for y in range(H):
        t = y / H
        if t < .55:
            v = int(240 - 30 * abs(t - .25) * 2)
            d.line((0, y, W, y), fill=(v, v + 1, v + 3))
        else:
            v = int(170 - (t - .55) * 160)
            d.line((0, y, W, y), fill=(v, v + 4, v + 10))
    d.rectangle((0, int(H * .52), W, int(H * .58)), fill=(28, 62, 140))
    d.rectangle((0, int(H * .585), W, int(H * .6)), fill=(200, 40, 40))
    for x in range(10 * k, W, 20 * k):
        d.rounded_rectangle((x, int(H * .3), x + 9 * k, int(H * .41)), radius=3 * k, fill=(28, 34, 44))
        d.rounded_rectangle((x + k, int(H * .31), x + 4 * k, int(H * .35)), radius=k, fill=(90, 110, 130))
    for x in range(0, W, 64 * k):
        d.line((x, 0, x, H), fill=(170, 172, 176), width=k // 2)
    for x in range(0, W, 8 * k):
        d.point((x, int(H * .7)), fill=(110, 112, 118))
    finish(shrink(im, w, h), name, .12, 4)


def boeing_nose(name, h=112, w=64):
    im, d, k = big(w, h, fill=(236, 238, 240))
    W, H = w * k, h * k
    d.rectangle((0, int(H * .62), W, int(H * .7)), fill=(28, 62, 140))
    d.rectangle((0, int(H * .7), W, H), fill=(150, 154, 162))
    d.polygon([(4 * k, int(H * .28)), (60 * k, int(H * .24)), (60 * k, int(H * .4)), (8 * k, int(H * .42))], fill=(24, 30, 40))
    for x in (20, 40):
        d.line((x * k, int(H * .25), x * k, int(H * .41)), fill=(220, 222, 226), width=2 * k)
    d.ellipse((20 * k, int(H * .44), 26 * k, int(H * .48)), fill=(220, 40, 40))
    finish(shrink(im, w, h), name, .12, 4)


def boeing_tail(name, h=120, w=64):
    im, d, k = big(w, h, fill=(232, 234, 236))
    W, H = w * k, h * k
    d.rectangle((0, int(H * .5), W, int(H * .56)), fill=(28, 62, 140))
    d.rectangle((0, int(H * .7), W, H), fill=(150, 154, 162))
    d.rectangle((24 * k, int(H * .2), 40 * k, int(H * .45)), fill=(60, 64, 72))
    d.rectangle((26 * k, int(H * .22), 38 * k, int(H * .43)), fill=(30, 32, 36))
    finish(shrink(im, w, h), name, .12, 4)


def engine(name, w=64, h=56):
    im, d, k = big(w, h, fill=(120, 124, 132))
    W, H = w * k, h * k
    for y in range(H):
        v = int(200 - 120 * abs(y / H - .35))
        d.line((0, y, W, y), fill=(v, v + 2, v + 6))
    d.ellipse((6 * k, 6 * k, 58 * k, 50 * k), outline=(60, 62, 68), width=3 * k)
    d.ellipse((16 * k, 14 * k, 48 * k, 42 * k), fill=(18, 18, 22))
    for i in range(12):
        import math
        a = i * math.tau / 12
        d.line((32 * k, 28 * k, 32 * k + math.cos(a) * 15 * k, 28 * k + math.sin(a) * 13 * k), fill=(70, 72, 80), width=k)
    d.ellipse((28 * k, 24 * k, 36 * k, 32 * k), fill=(200, 200, 204))
    finish(shrink(im, w, h), name, .15, 4)


def apron(name, seed):
    w = h = 128
    dist, tid = edge_distance(w, h, 64, 64)
    n = noise(w, h, 4, seed, 5)
    fine = grain(w, h, seed)
    col = ramp(.5 + (n - .5) * .35 + tid_jitter(tid, seed, .08) + (fine - .5) * .15,
               ['2c2b29', '4c4a46', '6c6964', '8c8882', 'aaa59d'])
    col = col * light(bevel(dist, 2) * .6 + n * .3, .8)[..., None] * (1 - .5 * (dist < 1))[..., None]
    oil = noise(w, h, 3, seed + 5, 4)
    col = col * (1 - .35 * np.clip((oil - .62) * 5, 0, 1))[..., None]
    save(name, dither_tex(col, seed, 6))


def blast(name, seed):
    """Apron concrete inside the blast fence: scorched, with the red and
    white hatch that marks a jet blast zone."""
    w = h = 128
    yy, xx = np.mgrid[0:h, 0:w]
    apron(name, seed)
    a = np.asarray(Image.open(TEX / (name + '.png')).convert('RGB'), float)
    stripe = ((xx + yy) % 64) < 20
    hatch = np.where(stripe[..., None], rgb('b83224'), rgb('d8d4c8'))
    wear = noise(w, h, 6, seed + 2, 4)
    m = (((xx % 128) < 10) | ((xx % 128) > 117))
    a = np.where(m[..., None] & (wear[..., None] > .35), hatch * (.7 + .3 * wear[..., None]), a)
    soot = noise(w, h, 3, seed + 9, 5)
    a = a * (1 - .45 * np.clip(soot - .3, 0, 1))[..., None]
    save(name, dither_tex(a, seed, 6))


def fids(name, w=320, h=168):
    """Split-flap departures board: yellow flaps on black, a header bar and
    real Chicago destinations, the way Terminal 1's boards looked."""
    im, d, k = big(w, h, fill=(14, 14, 16))
    W, H = w * k, h * k
    d.rectangle((0, 0, W, 24 * k), fill=(30, 34, 40))
    f = S.fit('DEPARTURES', 15 * k, W)
    d.text((8 * k, 4 * k), 'DEPARTURES', font=f, fill=(240, 240, 240))
    rows = [('UA 1131', 'DENVER', '9:40', 'C17', 'BOARDING'), ('UA  622', 'NEWARK', '9:55', 'B12', 'ON TIME'),
            ('UA  457', 'PHOENIX', '10:05', 'C9', 'DELAYED'), ('UA  918', 'LAS VEGAS', '10:20', 'B6', 'ON TIME'),
            ('UA 1544', 'SAN FRANCISCO', '10:35', 'C22', 'ON TIME'), ('UA  284', 'LAGUARDIA', '10:50', 'B19', 'CANCELLED'),
            ('UA  733', 'MINNEAPOLIS', '11:05', 'C4', 'ON TIME')]
    fr = S.fit('SAN FRANCISCO ', 13 * k, 100 * k)
    for i, row in enumerate(rows):
        y = (30 + i * 19) * k
        d.rectangle((0, y - k, W, y + 17 * k), fill=(8, 8, 9))
        for x0, txt, wid in zip((4, 62, 168, 212, 244), row, (56, 104, 40, 30, 72)):
            for j, ch in enumerate(txt[:int(wid / 7.6)]):
                cx = (x0 + j * 7.6) * k
                d.rectangle((cx, y, cx + 7 * k, y + 15 * k), fill=(26, 26, 28))
                d.line((cx, y + 7.5 * k, cx + 7 * k, y + 7.5 * k), fill=(6, 6, 6), width=k // 2)
                col = (250, 210, 60) if row[4] != 'CANCELLED' or x0 != 244 else (240, 80, 60)
                if x0 == 244 and row[4] == 'BOARDING':
                    col = (120, 240, 120)
                d.text((cx + 3.5 * k, y + 8 * k), ch, font=fr, fill=col, anchor='mm')
    finish(shrink(im, w, h), name, .1, 3, edge_light=False)


def shelves(name, kind, w=128, h=128):
    """Store shelving packed with stock, drawn at 4x."""
    import random
    rr = random.Random(seed_of(name))
    im, d, k = big(w, h, fill=(40, 34, 30))
    W, H = w * k, h * k
    for y in range(4 * k, H, 32 * k):
        d.rectangle((0, y + 26 * k, W, y + 30 * k), fill=(160, 150, 140))
        d.line((0, y + 26 * k, W, y + 26 * k), fill=(230, 224, 214), width=k)
        x = 2 * k
        while x < W - 8 * k:
            if kind == 'duty':
                pick = rr.random()
                if pick < .4:   # liquor bottles
                    bw = rr.randint(7, 10) * k
                    c = rr.choice([(120, 60, 20), (40, 90, 40), (200, 190, 160), (30, 30, 40), (150, 30, 30)])
                    d.rectangle((x, y + 8 * k, x + bw, y + 26 * k), fill=c)
                    d.rectangle((x + bw // 3, y + 2 * k, x + 2 * bw // 3, y + 8 * k), fill=c)
                    d.rectangle((x + k, y + 14 * k, x + bw - k, y + 20 * k), fill=(230, 220, 190))
                    d.line((x + k, y + 9 * k, x + k, y + 25 * k), fill=(255, 255, 255), width=k)
                elif pick < .7:  # cigarette cartons
                    bw = 14 * k
                    c = rr.choice([(200, 30, 30), (230, 230, 230), (30, 80, 160), (220, 190, 40)])
                    for j in range(3):
                        d.rectangle((x, y + 18 * k - j * 6 * k, x + bw, y + 24 * k - j * 6 * k), fill=c, outline=(20, 20, 20))
                    d.rectangle((x + 2 * k, y + 8 * k, x + bw - 2 * k, y + 10 * k), fill=(250, 250, 250))
                else:            # perfume boxes
                    bw = rr.randint(8, 12) * k
                    c = rr.choice([(240, 200, 220), (40, 40, 40), (200, 170, 90), (90, 60, 140)])
                    d.rectangle((x, y + 12 * k, x + bw, y + 26 * k), fill=c, outline=(250, 240, 220))
            elif kind == 'bar':
                bw = rr.randint(6, 9) * k
                c = rr.choice([(150, 80, 20), (60, 110, 50), (190, 170, 120), (110, 20, 20), (220, 220, 210)])
                d.rectangle((x, y + 10 * k, x + bw, y + 26 * k), fill=c)
                d.rectangle((x + bw // 3, y + 3 * k, x + 2 * bw // 3, y + 10 * k), fill=c)
                d.rectangle((x + k, y + 15 * k, x + bw - k, y + 20 * k), fill=(240, 230, 200))
                d.line((x + k, y + 11 * k, x + k, y + 25 * k), fill=(255, 250, 230), width=k)
            else:  # stock boxes
                bw = rr.randint(14, 24) * k
                bh = rr.randint(12, 22) * k
                c = rr.choice([(150, 116, 74), (168, 132, 86), (130, 100, 64)])
                d.rectangle((x, y + 26 * k - bh, x + bw, y + 26 * k), fill=c, outline=(80, 60, 40))
                d.line((x, y + 26 * k - bh + 3 * k, x + bw, y + 26 * k - bh + 3 * k), fill=(200, 180, 120), width=k)
            x += bw + rr.randint(1, 3) * k
    for x in (0, W - 3 * k):
        d.rectangle((x, 0, x + 3 * k, H), fill=(120, 120, 126))
    finish(shrink(im, w, h), name, .2, 5)


def xray(name, w=128, h=40):
    im, d, k = big(w, h, fill=(206, 204, 196))
    W, H = w * k, h * k
    d.rectangle((0, 0, W, 6 * k), fill=(60, 62, 66))
    d.rectangle((0, H - 6 * k, W, H), fill=(40, 40, 44))
    d.rectangle((30 * k, 10 * k, 98 * k, 30 * k), fill=(30, 30, 34))
    for i in range(6):
        d.rectangle(((32 + i * 11) * k, 12 * k, (40 + i * 11) * k, 28 * k), fill=(20, 20, 22), outline=(60, 60, 64))
    d.text((6 * k, 12 * k), 'X-RAY', font=S.fit('X-RAY', 10 * k, 22 * k), fill=(200, 40, 40))
    d.ellipse((108 * k, 14 * k, 116 * k, 22 * k), fill=(220, 200, 40))
    finish(shrink(im, w, h), name, .18, 4)


def arch(name, w=64, h=128):
    im, d, k = big(w, h, fill=(190, 192, 196))
    W, H = w * k, h * k
    for x in range(0, W, 4 * k):
        d.line((x, 0, x, H), fill=(170, 172, 178), width=k)
    d.rectangle((0, H - 20 * k, W, H), fill=(60, 60, 66))
    for i in range(8):
        c = (60, 220, 60) if i < 3 else (40, 50, 40)
        d.rectangle((6 * k + i * 6 * k, H - 14 * k, 10 * k + i * 6 * k, H - 6 * k), fill=c)
    finish(shrink(im, w, h), name, .15, 4)


def counter_front(name, accent, w=64, h=44, logo=None):
    im, d, k = big(w, h, fill=(210, 208, 202))
    W, H = w * k, h * k
    d.rectangle((0, 0, W, 4 * k), fill=(90, 92, 96))
    d.rectangle((0, 14 * k, W, 18 * k), fill=accent)
    d.rectangle((0, H - 5 * k, W, H), fill=(40, 40, 44))
    for x in (0, 32 * k):
        d.line((x, 4 * k, x, H - 5 * k), fill=(150, 150, 150), width=k)
    if logo:
        d.text((W / 2, 29 * k), logo, font=S.fit(logo, 9 * k, W - 8 * k), fill=(40, 40, 50), anchor='mm')
    finish(shrink(im, w, h), name, .2, 4)


def seats(name, top, w=64, h=32):
    if top:
        im, d, k = big(w, w, fill=(40, 44, 52))
        W = w * k
        for x in range(0, W, 16 * k):
            d.rounded_rectangle((x + k, 2 * k, x + 15 * k, W - 2 * k), radius=3 * k, fill=(54, 62, 80))
            d.line((x + 3 * k, 6 * k, x + 3 * k, W - 6 * k), fill=(84, 96, 120), width=k)
        finish(shrink(im, w, w), name, .25, 5)
        return
    im, d, k = big(w, h, fill=(30, 30, 34))
    W, H = w * k, h * k
    for x in range(0, W, 16 * k):
        d.rounded_rectangle((x + k, 2 * k, x + 15 * k, 18 * k), radius=3 * k, fill=(54, 62, 80))
        d.rectangle((x + 7 * k, 18 * k, x + 9 * k, H), fill=(140, 142, 148))
    d.rectangle((0, 18 * k, W, 21 * k), fill=(160, 162, 168))
    finish(shrink(im, w, h), name, .22, 4)


def glass_door(name, w=128, h=128, tint=(40, 70, 90)):
    im, d, k = big(w, h, fill=tint)
    W, H = w * k, h * k
    for x0 in (0, W // 2):
        d.rectangle((x0, 0, x0 + W // 2, H), fill=(150, 152, 156))
        d.rectangle((x0 + 4 * k, 4 * k, x0 + W // 2 - 4 * k, H - 10 * k), fill=tint)
        for i in range(0, H, 14 * k):
            d.line((x0 + 6 * k, i, x0 + 30 * k, i - 26 * k), fill=(110, 150, 170), width=k)
        d.rectangle((x0 + 4 * k, int(H * .55), x0 + W // 2 - 4 * k, int(H * .55) + 3 * k), fill=(200, 200, 204))
    d.text((W / 2, int(H * .45)), 'AUTOMATIC DOOR', font=S.fit('AUTOMATIC DOOR', 7 * k, W - 20 * k), fill=(230, 230, 230), anchor='mm')
    finish(shrink(im, w, h), name, .15, 4)


def plain_door(name, text, body, w=64, h=128, stripe=None):
    im, d, k = big(w, h, fill=body)
    W, H = w * k, h * k
    d.rectangle((2 * k, 2 * k, W - 2 * k, H - 2 * k), outline=tuple(int(c * .6) for c in body), width=2 * k)
    d.rectangle((W // 2 - 10 * k, 18 * k, W // 2 + 10 * k, 40 * k), fill=(30, 40, 50))
    d.rectangle((W - 12 * k, int(H * .5), W - 6 * k, int(H * .5) + 4 * k), fill=(200, 200, 200))
    if stripe:
        for x in range(-H, W, 12 * k):
            d.line((x, H - 8 * k, x + 8 * k, H), fill=stripe, width=4 * k)
    if text:
        d.rectangle((6 * k, 50 * k, W - 6 * k, 62 * k), fill=(240, 240, 230))
        d.text((W / 2, 56 * k), text, font=S.fit(text, 8 * k, W - 16 * k), fill=(160, 20, 20), anchor='mm')
    finish(shrink(im, w, h), name, .25, 5)


def gate_window(name, w=128, h=192):
    """Curtain wall glass at Gate C17: night ramp, a tail fin under the
    floodlights, taxiway lights in the distance."""
    import random
    rr = random.Random(17)
    im, d, k = big(w, h, fill=(10, 14, 24))
    W, H = w * k, h * k
    for y in range(H):
        t = y / H
        c = (int(12 + 30 * t), int(18 + 34 * t), int(34 + 40 * t))
        d.line((0, y, W, y), fill=c)
    hz = int(H * .62)
    d.rectangle((0, hz, W, H), fill=(28, 28, 30))
    for i in range(20):
        x = rr.randrange(W)
        d.ellipse((x, hz - 2 * k, x + 2 * k, hz), fill=rr.choice([(60, 120, 255), (60, 230, 120), (255, 210, 120)]))
    d.polygon([(70 * k, hz), (84 * k, int(H * .3)), (96 * k, int(H * .3)), (92 * k, hz)], fill=(220, 222, 226))
    d.polygon([(84 * k, int(H * .3)), (96 * k, int(H * .3)), (95 * k, int(H * .38)), (83 * k, int(H * .4))], fill=(28, 62, 140))
    for x in range(0, W, 64 * k):
        d.rectangle((x, 0, x + 4 * k, H), fill=(90, 94, 100))
    d.rectangle((0, H - 16 * k, W, H), fill=(80, 84, 90))
    d.rectangle((0, 0, W, 6 * k), fill=(80, 84, 90))
    for x in range(0, W, 9 * k):
        d.line((x, 0, x + 60 * k, H), fill=(40, 50, 64), width=k // 2)
    finish(shrink(im, w, h), name, .1, 4, edge_light=False)


def neon_wall(name, w=128, h=160):
    """The United tunnel: back-lit coloured glass panels in waves, with neon
    tubes running along the ceiling line."""
    import math
    im, d, k = big(w, h, fill=(8, 8, 12))
    W, H = w * k, h * k
    cols = [(255, 70, 180), (255, 150, 50), (250, 230, 70), (70, 230, 120), (60, 190, 255), (150, 90, 255)]
    for i in range(16):
        x0 = i * 8 * k
        c = cols[i % len(cols)]
        top = int(H * (.18 + .1 * math.sin(i / 16 * math.tau)))
        bot = int(H * (.82 - .1 * math.sin(i / 16 * math.tau)))
        for y in range(top, bot):
            t = (y - top) / max(1, bot - top)
            g = .55 + .45 * math.sin(t * math.pi)
            d.line((x0 + k, y, x0 + 7 * k, y), fill=tuple(int(v * g) for v in c))
        d.line((x0, top, x0, bot), fill=(20, 20, 26), width=k)
    d.rectangle((0, 0, W, 6 * k), fill=(255, 90, 200))
    d.rectangle((0, 2 * k, W, 4 * k), fill=(255, 220, 245))
    d.rectangle((0, H - 6 * k, W, H), fill=(40, 40, 48))
    im = im.filter(ImageFilter.GaussianBlur(k * .6))
    finish(shrink(im, w, h), name, .06, 3, edge_light=False)


def neon_ceiling(name):
    im, d, k = big(64, 64, fill=(10, 10, 14))
    W = 64 * k
    for y, c in [(14, (255, 80, 200)), (34, (80, 210, 255)), (54, (250, 220, 80))]:
        d.line((0, y * k, W, (y - 6) * k), fill=c, width=2 * k)
        d.line((0, y * k, W, (y - 6) * k), fill=(255, 255, 255), width=k // 2)
    im = im.filter(ImageFilter.GaussianBlur(k))
    finish(shrink(im, 64, 64), name, .08, 3, edge_light=False)


def walkway(name, seed):
    w = h = 64
    yy, xx = np.mgrid[0:h, 0:w]
    groove = xx % 4
    prof = np.array([.2, .6, .85, .5])[groove]
    n = noise(w, h, 4, seed, 4)
    col = ramp(prof * .7 + n * .2, ['0e1014', '2a2e36', '4e5460', '7c8490', 'c0c6cc'])
    col[:, :3] = rgb('d8c040')
    col[:, -3:] = rgb('d8c040')
    save(name, dither_tex(col, seed, 4))


def cockpit(name, w=128, h=64):
    import random
    rr = random.Random(737)
    im, d, k = big(w, h, fill=(46, 48, 52))
    W, H = w * k, h * k
    d.polygon([(0, 0), (W, 0), (W, 22 * k), (0, 22 * k)], fill=(16, 22, 36))
    for x in (40, 88):
        d.rectangle((x * k, 0, (x + 3) * k, 22 * k), fill=(60, 62, 66))
    d.rectangle((0, 22 * k, W, 26 * k), fill=(30, 30, 32))
    for i in range(6):
        x = (6 + i * 20) * k
        d.rectangle((x, 30 * k, x + 16 * k, 44 * k), fill=(10, 10, 12), outline=(90, 90, 96))
        d.rectangle((x + 2 * k, 32 * k, x + 14 * k, 42 * k), fill=rr.choice([(30, 80, 160), (20, 120, 60), (120, 80, 20)]))
    for _ in range(60):
        x, y = rr.randrange(W), rr.randrange(46 * k, H - 4 * k)
        d.ellipse((x, y, x + 3 * k, y + 3 * k), fill=rr.choice([(220, 220, 220), (240, 180, 40), (220, 40, 40), (40, 200, 60)]))
    finish(shrink(im, w, h), name, .2, 4)


def tug(name, w=64, h=40):
    im, d, k = big(w, h, fill=(220, 180, 30))
    W, H = w * k, h * k
    d.rectangle((0, H - 12 * k, W, H), fill=(30, 30, 30))
    for x in (8, 46):
        d.ellipse((x * k, H - 16 * k, (x + 12) * k, H), fill=(14, 14, 14))
        d.ellipse(((x + 3) * k, H - 13 * k, (x + 9) * k, H - 3 * k), fill=(120, 120, 120))
    d.rectangle((20 * k, 4 * k, 40 * k, 16 * k), fill=(30, 40, 50))
    d.ellipse((2 * k, 6 * k, 8 * k, 12 * k), fill=(255, 140, 20))
    finish(shrink(im, w, h), name, .3, 5)


def cart(name, w=64, h=44):
    import random
    rr = random.Random(4)
    im, d, k = big(w, h, fill=(60, 64, 70))
    W, H = w * k, h * k
    d.rectangle((0, H - 10 * k, W, H - 6 * k), fill=(90, 94, 100))
    for x in (6, 48):
        d.ellipse((x * k, H - 10 * k, (x + 10) * k, H), fill=(14, 14, 14))
    x = 2 * k
    while x < W - 10 * k:
        bw = rr.randint(10, 18) * k
        bh = rr.randint(10, 24) * k
        d.rounded_rectangle((x, H - 10 * k - bh, x + bw, H - 10 * k), radius=2 * k,
                            fill=rr.choice([(20, 20, 24), (120, 20, 30), (30, 60, 120), (90, 70, 50), (60, 90, 60)]))
        x += bw + k
    d.line((0, 2 * k, W, 2 * k), fill=(200, 200, 200), width=2 * k)
    finish(shrink(im, w, h), name, .25, 5)


def bags(name):
    import random
    rr = random.Random(9)
    im, d, k = big(64, 64, fill=(50, 54, 60))
    for _ in range(14):
        x, y = rr.randrange(-8, 60) * k, rr.randrange(-8, 60) * k
        d.rounded_rectangle((x, y, x + rr.randint(14, 24) * k, y + rr.randint(10, 18) * k), radius=2 * k,
                            fill=rr.choice([(20, 20, 24), (120, 20, 30), (30, 60, 120), (90, 70, 50), (60, 90, 60)]),
                            outline=(10, 10, 10))
    finish(shrink(im, 64, 64), name, .25, 5)


def grate(name, seed):
    w = h = 64
    yy, xx = np.mgrid[0:h, 0:w]
    hole = ((xx % 8) > 1) & ((yy % 8) > 1)
    n = noise(w, h, 4, seed, 4)
    col = ramp(.55 + (n - .5) * .3, STEEL)
    col = np.where(hole[..., None], rgb('08090c') * (1 + n[..., None]), col)
    save(name, dither_tex(col, seed, 4))


def lit_pad(name, seed):
    """Counter top under a spotlight: grey laminate with a bright pool."""
    w = h = 64
    yy, xx = np.mgrid[0:h, 0:w]
    n = noise(w, h, 4, seed, 4)
    r2 = ((xx - 32) ** 2 + (yy - 32) ** 2) / 900
    col = ramp(.45 + (n - .5) * .15 + .45 * np.exp(-r2), ['3c3e42', '7a7c80', 'b8bac0', 'eef0f4', 'ffffff'])
    save(name, dither_tex(col, seed, 4))


def flaps(name, w=64, h=80):
    im, d, k = big(w, h, fill=(14, 14, 16))
    W, H = w * k, h * k
    d.rectangle((0, 0, W, 10 * k), fill=(90, 94, 100))
    for x in range(0, W, 8 * k):
        d.rectangle((x + k, 10 * k, x + 7 * k, H - 2 * k), fill=(28, 28, 30))
        d.line((x + 2 * k, 12 * k, x + 2 * k, H - 4 * k), fill=(60, 60, 64), width=k)
    finish(shrink(im, w, h), name, .25, 4)


def makeup_wall(name, seed):
    """Painted concrete block with a yellow and black safety band."""
    w, h = 128, 192
    dist, tid = edge_distance(w, h, 32, 16, stagger=16)
    n = noise(w, h, 4, seed, 5)
    col = ramp(.6 + (n - .5) * .25 + tid_jitter(tid, seed, .05), ['3a3c3e', '6c7072', '989c9c', 'c4c6c2', 'e2e2dc'])
    col = col * light(bevel(dist, 2), .9)[..., None] * (1 - .4 * (dist < 1))[..., None]
    yy, xx = np.mgrid[0:h, 0:w]
    bandm = (yy > h - 40) & (yy < h - 16)
    stripe = ((xx + yy) % 24) < 12
    col = np.where(bandm[..., None], np.where(stripe[..., None], rgb('e0b020'), rgb('18181a')) * (.8 + .2 * n[..., None]), col)
    col = col * grime(w, h, seed + 1, .3, bottom=.4)[..., None]
    save(name, dither_tex(col, seed, 5))


def podium(name):
    counter_front(name, (28, 62, 140), logo='C17')


def ohare():
    import ohareart as A
    terrazzo(A.TERRAZZO, ['5c5a56', '8a8680', 'b4aea4', 'd2ccc0', 'ebe6dc'],
             ['2c2c30', '8a3a2a', 'c8b890', '506070', 'f0f0ea', '3a6a5a'], 1987)
    S.acoustic(A.CEIL, 1987)
    wall_panels(A.WALL, ['3e4246', '8a9096', 'c2c8cc', 'e4e8ea', 'fbfdfd'], 1987, rail=STEEL, kick=STEEL)
    wall_panels(A.WALL2, ['3a3226', '7a6a52', 'a8967a', 'cab89a', 'e6d8bc'], 1988, pw=32, rail=S.BRASS)
    wall_panels(A.SMOKEWALL, ['2a2416', '5e5232', '8c7c4c', 'b0a068', 'cec08a'], 1989, pw=32, rail=S.BRASS, kick=STEEL)
    ohare_carpet(A.CARPET, 1987)
    S.carpet(A.CARPET2, ['0c1220', '1a2438', '2a3a56', '40547a', '6a7ea0'], 1990)
    apron(A.APRON, 737)
    blast(A.BLAST, 738)
    boeing(A.JET)
    boeing_nose(A.JETNOSE)
    boeing_tail(A.JETTAIL)
    engine(A.ENGINE)
    stainless(A.JETTOP, 7371)
    stainless(A.CAROUSEL, 1991, ribs=True)
    stainless(A.HUB, 1992)
    S.steps(A.STEP, 1993)
    belt(A.BELT, 1994)
    flaps(A.FLAPS)
    cockpit(A.COCKPIT)
    tug(A.TUG)
    cart(A.CART)
    bags(A.CARTTOP)
    glass_door(A.GLASS)
    plain_door(A.OFFICEDOOR, 'EMPLOYEES', (150, 140, 120))
    plain_door(A.JETDOOR, 'AUTHORIZED', (120, 124, 130), w=128, stripe=(220, 180, 30))
    lit_pad(A.LITPAD, 1995)
    S.speckle_floor(A.COUNTERTOP, ['3a3c40', '5c5e62', '7e8084', 'a0a2a6'], ['202024', 'c8c8cc'], 1996)
    counter_front(A.COUNTER, (28, 62, 140), logo='UNITED')
    grate(A.GRATE, 1997)
    fids(A.BOARD)
    xray(A.XRAY)
    arch(A.ARCH)
    seats(A.SEAT, True)
    seats(A.SEATS, False)
    shelves(A.SHELF, 'duty')
    G.doom_hint(A.SHELF, A.SHELFHINT)
    shelves(A.BARWALL, 'bar')
    counter_front(A.BARFRONT, (120, 30, 30), logo='COCKTAILS')
    S.carpet(A.TUNNELF, ['050508', '0c0c14', '161624', '22223a', '30305a'], 1998)
    neon_ceiling(A.NEONCEIL)
    neon_wall(A.NEON)
    walkway(A.WALKWAY, 1999)
    gate_window(A.WINDOW)
    podium(A.PODIUM)
    makeup_wall(A.MAKEUP, 2000)
    flat_black('OHSIGNE')
    for name, text, accent, width in A.SIGNS:
        band(name, text, accent, width)
    G.doom_hint(A.WALL, A.HINT)
    G.hint(A.WALL, A.GOLDHINT, 5)
    print("O'Hare art written")
