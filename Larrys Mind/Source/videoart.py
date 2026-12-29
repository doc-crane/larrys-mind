"""Textures for MAP22, Channel 3: a video store and the tapes behind it.

The store takes its awning and cases from the LM22A picture. Behind the big
television are two soundstages, so the western street and the graveyard are
meant to look like painted flats. Painted with bowlart.py's toolkit at 4x.

Run it with: python -I videoart.py   (needs NumPy and Pillow)
"""
from pathlib import Path
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from surfaceart import noise, ramp, font, fit, rgb
from bowlart import HIRES, K, CREAM, img, arr, save, wood, raised, neon, letters, glow
from houseart import bricks, grad

DRY = ['20140c', '4a3220', '7c5a3c', 'a88460', 'cdb08a', 'eadcc0']
BLUE, GOLD = '#1c3f9c', '#ffce2e'
STREET = ['120805', '32170c', '5e3018', '8e5228', 'bb7a40', 'deb070']


def awning(w, h, words, size):
    """Blue vinyl awning with the store's three gold stripes."""
    im = grad(w, h, .8, .3, ['0a1536', '14307c', '2450c0', '4a80ec'], 3, .08)
    d = ImageDraw.Draw(im)
    for y in range(h // 2 - 34, h // 2 + 40, 26):
        d.rectangle((0, y, w, y + 12), fill=GOLD)
    f = fit(words, size, w - 160)
    t = d.textlength(words, font=f)
    im.paste(grad(int(t + 90), h, .8, .3, ['0a1536', '14307c', '2450c0', '4a80ec'], 3, .08), (int(w / 2 - t / 2 - 45), 0))
    im = letters(im, words, w / 2, h / 2, size, w - 160, GOLD, 7)
    raised(im, (0, h - 18, w, h), '#0d1c4c', 5)
    return im


def storefront():
    src = Image.open(HIRES / 'LM22A.png').convert('RGB')
    w, h = 384 * K, 160 * K
    lit = src.crop((66, 158, 300, 322)).resize((640, 420), Image.LANCZOS)
    for name, words in (('CVFRNA', 'VIDEO RENTAL'), ('CVFRNB', 'NEW RELEASES')):
        im = img(bricks(w, h, 11, 96, 40, ('2a2622', '5c5246', '8d7f6a', 'b4a68c', 'd8ccb2')))
        im.paste(awning(w, 190, words, 132), (0, 0))
        for i in range(2):
            x = 90 + i * 716
            raised(im, (x - 16, 190, x + 656, 572), '#3a4048', 9)
            im.paste(lit.resize((640, 366)), (x, 200))
            ImageDraw.Draw(im).line((x + 320, 200, x + 320, 566), fill='#8d949e', width=12)
        save(name, im, .22)
    im = Image.new('RGB', (128 * K, 128 * K), '#0b1422')
    im.paste(src.crop((318, 158, 452, 336)).resize((512, 512), Image.LANCZOS), (0, 0))
    for b in ((0, 0, 512, 22), (0, 490, 512, 512), (0, 0, 22, 512), (490, 0, 512, 512), (244, 0, 268, 512)):
        raised(im, b, '#aeb6bf', 6)
    raised(im, (92, 60, 190, 110), '#f4efe0', 3); d = ImageDraw.Draw(im); d.text((141, 86), 'PULL', font=font(38), fill='#c5281c', anchor='mm')
    save('CVDOOR', im, .16)
    save('CVAWN', awning(256 * K, 48 * K, 'OPEN TILL MIDNIGHT', 120), .16)


def wall():
    save('CVWALL', img(bricks(128 * K, 128 * K, 11, 128, 32, ('2a2622', '5c5246', '8d7f6a', 'b4a68c', 'd8ccb2'))), .3)


def neighbors():
    """The rest of the strip, closed for the night or nearly."""
    for name, words, col, seed in (('CVLAUN', 'COIN LAUNDRY', '#58e6ff', 3), ('CVDONT', 'DONUTS', '#ff6ab0', 8)):
        w, h = 256 * K, 160 * K
        im = img(bricks(w, h, 11, 96, 40, ('2a2622', '5c5246', '8d7f6a', 'b4a68c', 'd8ccb2')))
        raised(im, (0, 0, w, 180), '#1a1c22', 9)
        im = neon(im, lambda d, f, t: d.text((w / 2, 92), words, font=fit(words, 120, 880), fill=f, anchor='mm', stroke_width=max(0, t // 4), stroke_fill=f), col, 8)
        raised(im, (50, 214, w - 50, 580), '#aeb6bf', 9)
        inside = grad(w - 128, 340, .9, .5, ['20302c', '5a7a70', 'a8c8b8', 'f0ffee'], seed)
        d = ImageDraw.Draw(inside)
        if name == 'CVLAUN':
            for i in range(7):
                raised(inside, (14 + i * 126, 130, 130 + i * 126, 330), '#e9e6da', 7, 6)
                d.ellipse((34 + i * 126, 180, 110 + i * 126, 256), fill='#26343c'); d.ellipse((44 + i * 126, 190, 100 + i * 126, 246), fill='#6aa0b8')
        else:
            for y in (90, 180):
                raised(inside, (20, y + 66, w - 150, y + 80), '#9a6228', 4)
                for i in range(11):
                    c = ('#f4a0c0', '#6a3418', '#e8c070', '#f4efe0')[(i + y) % 4]
                    x = 34 + i * 76
                    d.ellipse((x, y + 14, x + 62, y + 66), fill=c); d.ellipse((x + 22, y + 32, x + 40, y + 48), fill='#a8c8b8')
            raised(inside, (10, 280, w - 138, 340), '#d8d2bf', 8)
        im.paste(inside, (64, 228))
        d = ImageDraw.Draw(im)
        for x in (w // 3, 2 * w // 3):
            raised(im, (x - 7, 220, x + 7, 574), '#aeb6bf', 4)
        save(name, im, .22)


def static():
    r = np.random.default_rng(3)
    for n in range(3):
        a = np.repeat(np.repeat(r.random((64, 64)), 8, 0), 8, 1)
        y = np.arange(512)[:, None]
        a = a * .8 + .12 + .3 * np.exp(-((y - 130 - n * 120) / 26.) ** 2)
        a = a * (.8 + .2 * ((y // 4) % 2))
        save('CVSTAT' if n == 0 else 'CVSTA' + 'AB'[n - 1], img(ramp(np.clip(a, 0, 1), ['060a14', '1c3450', '5a86a0', 'b8d8dc', 'ffffff'])), .06)


def set_frame():
    """The cabinet around the walk-in television."""
    w, h = 256 * K, 56 * K
    im = img(wood(w, h, 63, STREET, vertical=False))
    raised(im, (0, 0, w, 16), '#bb7a40', 5); raised(im, (0, h - 34, w, h), '#17151a', 8)
    raised(im, (330, 46, 694, 150), '#101216', 8, 10)
    im = letters(im, 'CHANNEL 3', w / 2, 98, 84, 330, '#7affd0', 3)
    d = ImageDraw.Draw(im)
    for x in (140, 230, w - 230, w - 140):
        d.ellipse((x - 40, 58, x + 40, 138), fill='#d8b46a'); d.ellipse((x - 28, 70, x + 28, 126), fill='#2a1a10'); d.line((x, 98, x + 20, 72), fill='#f4e4b4', width=8)
    save('CVTVST', im, .2)


def western():
    w, h = 512 * K, 176 * K
    # A painted mesa at sunset, one canvas panel at a time.
    y, x = np.mgrid[:h, :w]
    im = img(ramp(.05 + .95 * y / h + (noise(w, h, (4, 9), 4, 5) - .5) * .22, ['3a1c5a', '8a2c6a', 'd8503c', 'ff9a3c', 'ffe08a', 'ffeeb8']))
    d = ImageDraw.Draw(im)
    r = np.random.default_rng(8)
    d.ellipse((900, 300, 1130, 530), fill='#fff2b0')
    for k, (base, lo, hi, c) in enumerate(((520, 150, 330, '#9a3c4a'), (600, 90, 260, '#6a2434'))):
        px = -60
        while px < w:
            bw = int(r.integers(160, 420)); q = int(r.integers(lo, hi))
            d.polygon([(px, base), (px + 40, base - q), (px + bw - 40, base - q), (px + bw, base)], fill=c)
            for z in range(3):
                d.line((px + 30, base - q + 24 + z * 26, px + bw - 32, base - q + 24 + z * 26), fill='#4a1828', width=5)
            px += bw + int(r.integers(30, 220))
    im.paste(img(ramp(noise(w, h - 590, (24, 3), 6, 4), ['3a1c10', '7c4422', 'b87434', 'e0a45c'])), (0, 590))
    d = ImageDraw.Draw(im)
    for _ in range(26):
        px, q = int(r.integers(0, w)), int(r.integers(40, 130)); b = 610 + int(r.integers(0, 50))
        d.rounded_rectangle((px, b - q, px + q // 4, b), q // 8, fill='#1e3a22'); d.rounded_rectangle((px - q // 4, b - q * 3 // 4, px - q // 8, b - q // 3), 5, fill='#1e3a22'); d.rectangle((px - q // 4, b - q // 3 - 8, px, b - q // 3), fill='#1e3a22')
    for px in range(0, w, 512):                          # canvas seams
        d.line((px, 0, px, h), fill='#3a2018', width=5); d.line((px + 5, 0, px + 5, h), fill='#ffd8a0', width=2)
    save('CVMESA', im, .1)
    # False fronts on plank siding.
    for i, (name, words, c, s) in enumerate((('CVSALN', 'SALOON', '#ffd25e', 5), ('CVBANK', 'BANK', '#f4efe0', 6), ('CVJAIL', 'JAIL', '#d8dde4', 7), ('CVDRYG', 'DRY GOODS', '#ffb060', 9), ('CVHOTL', 'HOTEL', '#f4a0c0', 4))):
        w, h = 192 * K, 176 * K
        im = img(wood(w, h, 90 + s, (STREET, DRY)[i % 2], 48))
        raised(im, (0, 0, w, 40), '#5e3018', 9)
        raised(im, (50, 70, w - 50, 230), ('#7a1f16', '#1f3a2c', '#33363e', '#24406a', '#5a1e44')[i], 9)
        im = letters(im, words, w / 2, 150, 140, w - 150, c, 7, False)
        raised(im, (0, 260, w, 292), '#8e5228', 7)
        for x0 in (70, w - 270):
            raised(im, (x0, 350, x0 + 200, 610), '#deb070', 9)
            im.paste(grad(168, 228, .9, .3, ['2a1206', '7a4216', 'ffb040', 'ffe6a6'], i + x0), (x0 + 16, 366))
            d = ImageDraw.Draw(im)
            if words == 'JAIL':
                for z in range(5):
                    d.line((x0 + 32 + z * 34, 366, x0 + 32 + z * 34, 594), fill='#15171c', width=12)
            else:
                d.line((x0 + 100, 366, x0 + 100, 594), fill='#8e5228', width=12); d.line((x0 + 16, 480, x0 + 184, 480), fill='#8e5228', width=12)
        save(name, im, .32)
    w = h = 128 * K
    save('CVPLNK', img(wood(w, h, 97, DRY, 64)), .34)
    save('CVDIRT', img(ramp(noise(w, h, 7, 12, 6) * .7 + noise(w, h, 40, 13, 3) * .3, ['3a2212', '7a5030', 'a87848', 'cfa470'])), .4)
    im = img(wood(w, h, 98, DRY, 256))                    # back of a flat
    for b in ((0, 0, w, 40), (0, h - 40, w, h), (0, 0, 40, h), (w - 40, 0, w, h), (0, 236, w, 276)):
        raised(im, b, '#cdb08a', 6)
    d = ImageDraw.Draw(im); d.line((40, 470, 470, 40), fill='#7c5a3c', width=40); d.line((40, 466, 470, 36), fill='#cdb08a', width=30)
    d.text((256, 380), 'STAGE 3', font=font(70), fill='#5e1c12', anchor='mm')
    save('CVFLAT', im, .3)
    im = img(wood(w, h, 99, STREET, 64))
    for x0 in (0, 256):
        raised(im, (x0 + 6, 100, x0 + 250, 440), '#8e5228', 11)
        for y0 in range(130, 420, 34):
            raised(im, (x0 + 40, y0, x0 + 216, y0 + 22), '#bb7a40', 5)
    save('CVBATW', im, .3)
    # Bars for the lockup.
    im = grad(w, h, .3, .1, ['050506', '14161a', '2c3038', '444a54'], 4)
    for x0 in range(20, w, 60):
        raised(im, (x0, 0, x0 + 24, h), '#8d949e', 8, 10)
    for y0 in (90, 380):
        raised(im, (0, y0, w, y0 + 32), '#767d88', 7)
    raised(im, (210, 220, 310, 320), '#c98a24', 9, 8); ImageDraw.Draw(im).ellipse((246, 250, 274, 278), fill='#17151a')
    save('CVBARS', im, .3)


def horror():
    w, h = 512 * K, 176 * K
    y, x = np.mgrid[:h, :w]
    im = img(ramp(.1 + .75 * y / h + (noise(w, h, (5, 9), 14, 5) - .5) * .35, ['04060e', '0e1838', '243a6a', '4a6a90', '8aa8b8']))
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).ellipse((1300, 70, 1500, 270), fill=255)
    im = glow(im, m, '#c8e4ff', 70, 1.5); im.paste(img(ramp(.6 + .4 * noise(w, h, 14, 7, 4), ['6a7a88', 'b8ccd4', 'f4faf4'])), mask=m)
    d = ImageDraw.Draw(im)
    r = np.random.default_rng(31)
    k = '#070a12'
    d.polygon([(200, 560), (420, 330), (760, 330), (1000, 560)], fill=k)
    for a, q, t in ((440, 180, 70), (540, 90, 90), (650, 150, 60)):   # castle on the hill
        d.rectangle((a, q, a + t, 340), fill=k); d.polygon([(a - 12, q), (a + t / 2, q - 80), (a + t + 12, q)], fill=k)
        d.rectangle((a + t / 2 - 7, q + 34, a + t / 2 + 7, q + 64), fill='#ffc648')
    for _ in range(26):                                   # bare trees
        a, q = int(r.integers(0, w)), int(r.integers(180, 330)); b = 640
        d.line((a, b, a, b - q), fill=k, width=16)
        for z in range(7):
            v = b - q + int(r.integers(0, q * 2 // 3)); s = 1 if z % 2 else -1; u = int(r.integers(40, 100))
            d.line((a, v + 40, a + s * u, v - 20), fill=k, width=7); d.line((a + s * u // 2, v + 10, a + s * u // 2 + s * 12, v - 50), fill=k, width=4)
    im.paste(img(ramp(noise(w, h - 600, (30, 4), 16, 4), ['03050a', '0a120e', '1a2a20'])), (0, 600))
    d = ImageDraw.Draw(im)
    for px in range(0, w, 512):
        d.line((px, 0, px, h), fill='#020308', width=5); d.line((px + 5, 0, px + 5, h), fill='#4a6a90', width=2)
    save('CVMOON', im, .1)
    w, h = 384 * K, 176 * K
    im = img(wood(w, h, 111, ['0a0a10', '1c1e2a', '363a48', '565c68', '7e858c'], 64, vertical=False))
    raised(im, (0, 0, w, 60), '#22242e', 9); raised(im, (0, 330, w, 366), '#22242e', 8)
    for i in range(6):
        x0 = 60 + i * 252
        for y0, q in ((100, 180), (410, 220)):
            raised(im, (x0, y0, x0 + 140, y0 + q), '#4a4e5a', 8)
            lit = (i * 3 + y0) % 4 == 0
            im.paste(grad(112, q - 28, .9, .4, ['1c2c08', '4a8a10', '9ae030', 'e8ffa0'] if lit else ['020308', '0a1020', '16243a'], i), (x0 + 14, y0 + 14))
            d = ImageDraw.Draw(im)
            d.line((x0 + 70, y0 + 10, x0 + 70, y0 + q - 10), fill='#22242e', width=9)
            if not lit:
                d.line((x0 - 14, y0 + 30, x0 + 154, y0 + q - 40), fill='#0a0a10', width=34); d.line((x0 - 14, y0 + 26, x0 + 154, y0 + q - 44), fill='#7a6248', width=26)
    save('CVHAUN', im, .32)
    w = h = 128 * K
    im = grad(w, h, .5, .3, ['140a10', '34182a', '5c2c44', '8a4a62'], 9)
    a = arr(im); yy, xx = np.mgrid[:h, :w]
    p = np.cos(xx / w * 8 * np.pi) * np.cos(yy / h * 6 * np.pi) + .6 * np.cos(xx / w * 16 * np.pi)
    im = img(a * (.86 + .3 * (p > .5))[..., None])
    im.paste(img(wood(w, 160, 115, ['0c0605', '2a120c', '4a2416', '6e3c24', '94603c'], 64)), (0, h - 160)); raised(im, (0, h - 170, w, h - 150), '#6e3c24', 5)
    d = ImageDraw.Draw(im); r = np.random.default_rng(6)
    for _ in range(5):
        px, py = r.integers(40, 470), 0
        for _ in range(9):
            nx, ny = px + r.integers(-26, 27), py + r.integers(20, 50); d.line((px, py, nx, ny), fill='#0c0508', width=4); px, py = nx, ny
    save('CVHALL', im, .25)
    im = img(bricks(w, h, 44, 128, 64, ('0e1114', '2a3034', '4c5452', '6e7870', '98a290')))
    a = arr(im); n = noise(w, h, 5, 45, 5); g = np.clip((n - .52) * 5, 0, 1)[..., None]
    save('CVSTON', img(a * (1 - g * .6) + rgb('#2c4a1c') * g * .6), .45)
    w, h = 64 * K, 64 * K
    for i, t in enumerate(('BE KIND', 'REWIND', 'LATE FEES')):
        im = img(ramp(.35 + .5 * noise(w, h, 6, 50 + i, 5), ['1a1c20', '4c5054', '868a88', 'bcc0b8']))
        raised(im, (0, 0, w, h), '#6e7472', 9)
        im.paste(img(ramp(.35 + .5 * noise(w - 24, h - 24, 6, 50 + i, 5), ['1a1c20', '4c5054', '868a88', 'bcc0b8'])), (12, 12))
        d = ImageDraw.Draw(im)
        for z, (s, q) in enumerate((('R.I.P.', 46), (t, 40), (('1978', '1985', '$487.50')[i], 36))):
            f = fit(s, q, 210); d.text((w / 2 + 2, 62 + z * 62 + 2), s, font=f, fill='#c8ccc4', anchor='mm'); d.text((w / 2, 62 + z * 62), s, font=f, fill='#14161a', anchor='mm')
        save('CVTMB' + 'ABC'[i], im, .4)
    w = h = 128 * K
    save('CVGRAV', img(ramp(noise(w, h, 9, 61, 6) * .8 + noise(w, h, 50, 62, 3) * .2, ['060a08', '142016', '2a3a22', '46523a'])), .45)
    im = img(wood(w, h, 118, ['0c0605', '2a120c', '4a2416', '6e3c24', '94603c'], 64))
    for b in ((60, 40, 236, 230), (276, 40, 452, 230), (60, 270, 236, 476), (276, 270, 452, 476)):
        raised(im, b, '#4a2416', 12)
    raised(im, (440, 236, 474, 276), '#c98a24', 6, 16)
    save('CVHDOR', im, .3)


def staff():
    w, h = 128 * K, 128 * K
    im = grad(w, h, .6, .4, ['1a2026', '4a545e', '7c8894', 'aab6c0'], 14)
    raised(im, (0, 0, w, h), '#6a7682', 14)
    raised(im, (60, 60, w - 60, 200), BLUE, 9, 8)
    im = letters(im, 'EMPLOYEES', w / 2, 98, 62, 350, '#f4f6ee', 3, False)
    im = letters(im, 'ONLY', w / 2, 164, 54, 350, GOLD, 3, False)
    raised(im, (w - 70, 250, w - 24, 340), '#2d7df0', 8, 8)
    d = ImageDraw.Draw(im); d.ellipse((w - 58, 270, w - 36, 292), fill='#02060d'); d.rectangle((w - 52, 286, w - 42, 318), fill='#02060d')
    raised(im, (0, h - 70, w, h - 8), '#aeb6bf', 6)
    save('CVBLUE', im, .2)
    # Stockroom shelves full of cassettes and dead monitors.
    w = 256 * K
    im = grad(w, h, .45, .3, ['16181c', '34383e', '5c626a', '8a929a'], 15)
    r = np.random.default_rng(71); d = ImageDraw.Draw(im)
    for y in (150, 310, 480):
        x = 16
        while x < w - 90:
            if r.random() < .3:
                raised(im, (x, y - 118, x + 150, y), '#22242a', 8, 8); raised(im, (x + 14, y - 104, x + 112, y - 16), '#3c5a60', 4, 14); x += 160
            elif r.random() < .5:
                raised(im, (x, y - 90, x + 110, y), '#a87848', 6); d.text((x + 55, y - 44), 'TAPES', font=font(30), fill='#3a2212', anchor='mm'); x += 118
            else:
                for _ in range(5):
                    raised(im, (x, y - 80, x + 20, y), ('#17151a', '#7a1f16', '#1c3f9c', '#c98a24')[r.integers(4)], 3); x += 22
        raised(im, (0, y, w, y + 18), '#aeb6bf', 6)
    for x in (0, w // 2 - 9, w - 18):
        raised(im, (x, 0, x + 18, h), '#8d949e', 5)
    save('CVSTOK', im, .35)
    # A shelf with one gold tape sticking out.
    im = Image.open(HIRES / 'LM22B.png').convert('RGB').crop((0, 0, 384, 384)).resize((512, 512), Image.LANCZOS)
    raised(im, (232, 178, 268, 326), GOLD, 7, 3); ImageDraw.Draw(im).text((250, 252), '3', font=font(44), fill='#17151a', anchor='mm')
    raised(im, (0, 0, 12, 512), '#bb7a40', 4); raised(im, (500, 0, 512, 512), '#bb7a40', 4)
    save('CVHINT', im, .16)
    # Loose slab in the crypt.
    im = Image.open(HIRES / 'CVSTON.png').convert('RGB'); a = arr(im) * np.array([1.25, 1.2, .9]); a[:, :9] *= .25; a[:, -9:] *= .25
    im = img(a); im = letters(im, 'REWIND', 256, 250, 90, 380, '#c8b060', 3, False); save('CVSLAB', im, .3)
    # Checkout counter.
    w, h = 256 * K, 48 * K
    im = grad(w, h, .7, .4, ['0a1536', '14307c', '2450c0', '4a80ec'], 6)
    for y in (60, 86, 112):
        ImageDraw.Draw(im).rectangle((0, y, w, y + 12), fill=GOLD)
    raised(im, (0, 0, w, 24), '#d8d2bf', 6); raised(im, (0, h - 22, w, h), '#17151a', 5)
    raised(im, (350, 40, 674, 160), '#0d1c4c', 7, 8); im = letters(im, 'RETURNS', w / 2, 100, 74, 290, '#f4f6ee', 3, False)
    save('CVCNTR', im, .2)


if __name__ == '__main__':
    storefront(); wall(); neighbors(); static(); set_frame(); western(); horror(); staff()
