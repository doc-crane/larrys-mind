"""Textures and sprites for MAP15, One Schaumburg Place in Schaumburg.

The mall stood on Martingale Road from 1991 to 2000. The outside follows a
county aerial from 1998 and one news photo of the demolition: a long green
steel and glass front on pale split stone, a round glass drum in front of a
horseshoe rotunda, gabled entrances, banners on the piers and a pennant every
few yards along the roof. Everything is redrawn: no photo is used or copied.
Tenants really were there, with their names set in plain letters. The inside
of the nightclub is invented. Uses bowlart.py's toolkit at 4x.

Run it with: python -I osart.py   (needs NumPy and Pillow)
"""
from pathlib import Path
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from surfaceart import noise, ramp, font, fit, rgb
from bowlart import BASE, HIRES, K, img, arr, save, wood, steel, raised, glow
from houseart import bricks, grad
from santaart import text
from stratart import tiles, grime, grille, neonword, bulbrow

GREEN, DARK, PALE, STONE, INK, CREAM = '#2f7462', '#163f36', '#6fa896', '#cfc6b2', '#14120f', '#f1ead6'
ORANGE, BLUE, RED, GOLD = '#ef7b23', '#2f5fae', '#c4231c', '#f0b93a'


def stone(w, h, seed):
    return img(np.asarray(bricks(w, h, seed, 128, 56, ('6b6353', '978d78', 'b8ae97', 'd2c9b3', 'ebe4d1')), float))


def glass(w, h, seed, warm=.0):
    """Dusk in green glass. warm lights the hall behind it."""
    y, x = np.mgrid[:h, :w]
    n = noise(w, h, (3, 2), seed, 4)
    a = ramp(np.clip(.28 + .5 * (1 - y / h) + (n - .5) * .3, 0, 1), ['07191c', '123c3e', '2b6d68', '6da89a', 'd8d8b0'])
    s = np.clip(1 - np.abs(((x + y * .55) % 620) - 200) / 60, 0, 1) * .14
    a = a + s[..., None] * 255
    return img(a * (1 - warm) + warm * ramp(np.clip(.8 - .45 * y / h + (n - .5) * .4, 0, 1), ['2a1c0c', '7a5420', 'd8a24a', 'ffe6a8']))


def glazed(im, box, cols, rows, seed, warm=0., frame=GREEN, bar=12):
    x0, y0, x1, y1 = map(int, box)
    im.paste(glass(x1 - x0, y1 - y0, seed, warm), (x0, y0))
    for i in range(cols + 1):
        x = x0 + (x1 - x0) * i // cols; raised(im, (x - bar // 2, y0, x + bar // 2, y1), frame, 3)
    for j in range(rows + 1):
        y = y0 + (y1 - y0) * j // rows; raised(im, (x0, y - bar // 2, x1, y + bar // 2), frame, 3)
    raised(im, (x0 - 10, y0 - 10, x1 + 10, y0 + 8), frame, 4); raised(im, (x0 - 10, y1 - 8, x1 + 10, y1 + 10), frame, 4)


def banner(im, x, y0, y1, color, mark):
    raised(im, (x - 44, y0 - 10, x + 44, y0), '#d8dcd4', 3)
    d = ImageDraw.Draw(im); d.polygon([(x - 38, y0), (x + 38, y0), (x + 38, y1), (x, y1 - 34), (x - 38, y1)], fill=color)
    d.line((x - 32, y0, x - 32, y1 - 12), fill='#ffffff', width=4)
    cy = (y0 + y1) // 2
    if mark == 0: d.polygon([(x, cy - 40), (x + 24, cy), (x, cy + 40), (x - 24, cy)], fill=CREAM)
    elif mark == 1: d.ellipse((x - 24, cy - 24, x + 24, cy + 24), fill=CREAM); d.ellipse((x - 10, cy - 10, x + 10, cy + 10), fill=color)
    else: [d.rectangle((x - 22, cy - 36 + q * 26, x + 24, cy - 24 + q * 26), fill=CREAM) for q in range(3)]


def cornice(im, y, h):
    """Green standing seam roof edge with a pale gutter."""
    w = im.width; d = ImageDraw.Draw(im)
    raised(im, (0, y, w, y + h), PALE, 5)
    for x in range(0, w, 64): d.line((x, y + 4, x, y + h - 16), fill=DARK, width=5); d.line((x + 5, y + 4, x + 5, y + h - 16), fill='#b8d8cc', width=3)
    raised(im, (0, y + h - 18, w, y + h), '#dfe3d8', 5)


def outside():
    # One bay of the hall: 256 x 368. Piers fall on both edges.
    for k, (name, c1) in enumerate((('OSHALA', ORANGE), ('OSHALB', BLUE))):
        w, h = 256 * K, 368 * K
        im = stone(w, h, 4 + k)
        glazed(im, (100, 176, w - 100, 780), 4, 4, 3 + k, .28)
        raised(im, (90, 782, w - 90, 880), GREEN, 8)
        glazed(im, (100, 884, w - 100, h - 240), 4, 2, 8 + k, .45)
        raised(im, (80, h - 232, w - 80, h - 200), '#e4dcc8', 6)
        for x in (0, w): raised(im, (x - 84, 176, x + 84, 196), GREEN, 5)
        cornice(im, 0, 168)
        for x, s in ((-6, 0), (w + 6, 1)): raised(im, (x - 70, 168, x + 70, h), '#d6cdb9', 9)
        for x in (0, w): banner(im, x + (44 if x == 0 else -44), 300, 800, c1 if x == 0 else (BLUE if k == 0 else RED), k)
        save(name, grime(im, 5 + k, .22), .2)
    # Gabled entrance: 512 x 520, eaves at 368.
    def gab(name, sign, sub, field, letter):
        w, h = 512 * K, 520 * K; eave = (520 - 368) * K
        im = stone(w, h, len(sign)); d = ImageDraw.Draw(im)
        d.polygon([(0, eave), (w / 2, 0), (w, eave), (w, eave + 40), (0, eave + 40)], fill=DARK)
        m = Image.new('L', im.size); ImageDraw.Draw(m).polygon([(150, eave + 70), (w / 2, 110), (w - 150, eave + 70), (w - 150, 1500), (150, 1500)], fill=255)
        g = im.copy(); glazed(g, (150, 100, w - 150, 1500), 9, 8, 21 + len(sign), .4); im.paste(g, mask=m)
        d = ImageDraw.Draw(im)
        for q, c in ((78, DARK), (54, GREEN), (24, PALE)): d.line([(-20, eave + 40), (w / 2, 46), (w + 20, eave + 40)], fill=c, width=q, joint='curve')
        for x in (70, w - 70): raised(im, (x - 70, eave + 60, x + 70, h), '#d6cdb9', 9); banner(im, x, eave + 200, eave + 820, ORANGE if x < 200 else BLUE, 1)
        for x in (150, w - 150): raised(im, (x - 22, eave + 40, x + 22, h), GREEN, 7)
        raised(im, (300, 1010, w - 300, 1250), field, 14, 20); text(im, sign, w / 2, 1104 if sub else 1130, 150, letter, w - 700)
        if sub: text(im, sub, w / 2, 1204, 54, letter, w - 800)
        raised(im, (150, 1500, w - 150, 1580), PALE, 8)
        for i in range(6):
            x = 190 + i * 280; glazed(im, (x, 1600, x + 260, h - 20), 2, 1, i + 5, .6, '#c9d2c8', 10); raised(im, (x + 116, 1830, x + 126, 1960), '#e8ece4', 3); raised(im, (x + 136, 1830, x + 146, 1960), '#e8ece4', 3)
        save(name, grime(im, 6, .2), .18)
    gab('OSGABA', 'MALL ENTRANCE', '', DARK, CREAM)
    gab('OSGABB', 'CINEPLEX ODEON', '9 SCREENS', RED, '#ffffff')
    gab('OSGABC', 'PHAR-MOR', 'POWER BUYING', RED, '#ffffff')
    # The two ends of the horseshoe: 384 x 560, taller and plainer.
    w, h = 384 * K, 560 * K; eave = 150 * K
    im = stone(w, h, 31); d = ImageDraw.Draw(im); d.polygon([(0, eave), (w / 2, 0), (w, eave), (w, eave + 20), (0, eave + 20)], fill=DARK)
    m = Image.new('L', im.size); ImageDraw.Draw(m).polygon([(60, eave + 60), (w / 2, 110), (w - 60, eave + 60), (w - 60, h - 620), (60, h - 620)], fill=255)
    g = im.copy(); glazed(g, (60, 90, w - 60, h - 620), 8, 9, 14, .3); im.paste(g, mask=m); d = ImageDraw.Draw(im)
    for q, c in ((72, DARK), (50, GREEN), (22, PALE)): d.line([(-20, eave + 26), (w / 2, 44), (w + 20, eave + 26)], fill=c, width=q, joint='curve')
    for x in (30, w - 30): raised(im, (x - 30, eave + 30, x + 30, h - 610), GREEN, 7)
    raised(im, (0, h - 640, w, h - 590), PALE, 8); glazed(im, (300, h - 460, w - 300, h - 110), 4, 2, 77, .55)
    save('OSBAY', grime(im, 9, .22), .18)
    # The drum, painted flat and cut into one picture per facet. 84 x 416 each.
    n, fw, h = 14, 84 * K, 416 * K; w = n * fw; base = 160 * K
    im = stone(w, h, 11); cornice(im, 0, 190); raised(im, (0, 150, w, 190), GREEN, 8)
    im.paste(glass(w, h - base - 200, 13, .35), (0, 196))
    for i in range(n + 1): raised(im, (i * fw - 9, 190, i * fw + 9, h - base), GREEN, 5)
    for y in (196, 420, 620, 820, h - base - 14): raised(im, (0, y - 8, w, y + 8), GREEN, 4)
    raised(im, (0, h - base - 6, w, h - base + 26), '#e8e0cc', 8)
    f = fit('ONE SCHAUMBURG PLACE', 150, fw * 9); m = Image.new('L', im.size); ImageDraw.Draw(m).text((w / 2, h - base + 118), 'ONE SCHAUMBURG PLACE', font=f, fill=255, anchor='mm')
    im.paste('#4a4436', (6, 7), m); im.paste('#1f7a5e', mask=m); im.paste('#4fb590', mask=m.filter(ImageFilter.MinFilter(7)))
    im = grime(im, 3, .2)
    for i in range(n):
        lit = 1.08 - .035 * abs(i - 5) - .02 * max(0, i - 7)
        save(f'OSDR{i:02}', img(arr(im.crop((i * fw, 0, (i + 1) * fw, h))) * lit), .12)
    for i in (6, 7): save(f'OSDT{i:02}', img(arr(im.crop((i * fw, 0, (i + 1) * fw, h - 112 * K)))), .12)
    # Montgomery Ward's blank walls, and the plain stone either side.
    for name, w, sign in (('OSWARX', 512, 1), ('OSSTON', 256, 0)):
        w *= K; h = 352 * K; im = stone(w, h, w); cornice(im, 0, 110)
        for x in range(0, w + 1, 128 * K): raised(im, (x - 30, 110, x + 30, h), '#d9d1be', 7)
        raised(im, (0, 1000, w, 1040), GREEN, 7)
        if sign:
            text(im, 'Montgomery Ward', w / 2 + 8, 418, 270, '#5a5240', w - 260); text(im, 'Montgomery Ward', w / 2, 408, 270, '#1f4a8a', w - 260); raised(im, (w / 2 - 420, 640, w / 2 + 420, 760), '#f1e64a', 5); text(im, 'CLOSED. THANK YOU SCHAUMBURG.', w / 2, 702, 66, INK, 780)
        save(name, grime(im, 2, .28), .2)
    # South tower, 448 x 460.
    w, h = 448 * K, 460 * K; im = stone(w, h, 41); cornice(im, 0, 150)
    glazed(im, (300, 210, w - 300, 900), 5, 4, 5, .35); raised(im, (220, 940, w - 220, 1130), DARK, 12); text(im, 'PARKING', w / 2, 1036, 150, CREAM, 1000)
    for x in (120, w - 120): banner(im, x, 260, 900, ORANGE if x < 400 else BLUE, 2)
    for i in range(3): glazed(im, (330 + i * 400, 1200, 660 + i * 400, h - 60), 2, 2, i, .5)
    save('OSTOWR', grime(im, 8, .22), .2)
    # Rooftop machinery and the penthouse doors.
    w, h = 512, 512; im = img(steel(w, h, 9, .55)); d = ImageDraw.Draw(im)
    for y in range(40, 470, 26): raised(im, (30, y, 482, y + 18), '#7c8a86', 5)
    raised(im, (0, 0, w, 28), PALE, 6); raised(im, (0, 484, w, 512), '#4a5452', 6); save('OSVENT', im, .3)
    im = img(np.zeros((512, 512, 3)) + rgb('#3a4442')); d = ImageDraw.Draw(im)
    raised(im, (10, 10, 502, 502), '#6d7a76', 10); d.ellipse((40, 40, 472, 472), fill='#0a0c0c')
    for a in range(0, 360, 45): d.pieslice((60, 60, 452, 452), a, a + 24, fill='#8b9995'); d.pieslice((60, 60, 452, 452), a + 18, a + 24, fill='#39423f')
    for r in range(60, 216, 26): d.ellipse((256 - r, 256 - r, 256 + r, 256 + r), outline='#c7d0cb', width=4)
    d.ellipse((216, 216, 296, 296), fill='#a9b5b0'); save('OSFAN', im, .25)
    y, x = np.mgrid[:512, :512]; save('OSROOF', img(ramp(np.clip(.4 + (noise(512, 512, 60, 3, 3) - .5) * .5 + (noise(512, 512, 5, 8, 5) - .5) * .5, 0, 1), ['3e3c37', '5e5b53', '7f7b70', '9c978a'])), .3)


STORE = dict(OSCROW=('SUPER CROWN BOOKS', '#7a1626', '#f0c95a', 0), OSCHLD=('CHILD WORLD', '#2f5fae', '#ffd23c', 0), OSHIGH=('HIGHLAND', '#c4231c', '#ffffff', 1),
             OSCHER=("CHERNIN'S SHOES", '#ece2c8', '#17458f', 0), OSOFFI=('OFFICE DEPOT', '#c4231c', '#ffffff', 1))


def stores():
    w, h = 256 * K, 160 * K
    def frame(seed):
        im = stone(w, h, seed); raised(im, (0, 0, w, 26), GREEN, 7)
        for x in (0, w): raised(im, (x - 36, 0, x + 36, h), GREEN, 8)
        return im
    for i, (name, (words, field, color, closed)) in enumerate(STORE.items()):
        im = frame(i); raised(im, (50, 44, w - 50, 200), field, 10); text(im, words, w / 2 + 5, 128, 118, '#0c0a08', w - 170); text(im, words, w / 2, 122, 118, color, w - 170)
        grille(im, (56, 220, w - 56, h - 16))
        if closed: raised(im, (300, 330, 724, 500), '#f1e64a', 5); text(im, 'GOING OUT', 512, 380, 70, RED, 390); text(im, 'OF BUSINESS', 512, 450, 70, RED, 390)
        save(name, grime(im, i, .25), .18)
    for i, (name, lines) in enumerate((('OSVACA', ('SPACE AVAILABLE', 'SINCE 1991')), ('OSVACB', ('COMING SOON', 'NOTHING')))):
        im = frame(20 + i); d = ImageDraw.Draw(im)
        raised(im, (50, 44, w - 50, h - 16), ('#d9d3c2', '#3f8a74')[i], 8)
        for x in range(300, w - 60, 242): d.line((x, 50, x, h - 20), fill='#8a8474' if i == 0 else '#235a4a', width=5)
        text(im, lines[0], w / 2, 250, 120, (DARK, CREAM)[i], w - 200); text(im, lines[1], w / 2, 380, 90, (RED, GOLD)[i], w - 300)
        save(name, grime(im, 9 + i, .3), .2)
    # Under the rotunda balcony: green columns, a lit case between them.
    for i, (name, words, c) in enumerate((('OSUNDA', 'GIFTS', ORANGE), ('OSUNDB', 'T-SHIRTS', BLUE), ('OSUNDC', 'YOUR NAME HERE', RED))):
        W, H = 128 * K, 160 * K; im = stone(W, H, 50 + i)
        raised(im, (0, 0, W, 60), GREEN, 8); raised(im, (40, 80, W - 40, 170), c, 8); text(im, words, W / 2, 126, 66, '#ffffff', W - 110)
        im.paste(grad(W - 90, 330, .8, .15, ['0a0806', '3a2a16', '9a7030', 'ffe2a0'], i, .3), (45, 190)); d = ImageDraw.Draw(im)
        r = np.random.default_rng(i)
        for q in range(9): x = 60 + q * 44; z = int(r.integers(30, 90)); d.rectangle((x, 420 - z, x + 30, 420), fill=('#6a2f5c', '#1f7a78', '#c89a44', '#d8d0c0')[q % 4]); d.rectangle((x, 516 - z, x + 30, 516), fill=('#c4231c', '#2f5fae', '#e8dfc8')[q % 3])
        d.rectangle((45, 420, W - 45, 428), fill='#c9d2c8'); raised(im, (30, 520, W - 30, H), GREEN, 7)
        for x in (0, W): raised(im, (x - 26, 60, x + 26, H), GREEN, 7)
        save(name, im, .2)
    # Big interior fronts.
    w, h = 576 * K, 224 * K; im = stone(w, h, 71)
    raised(im, (40, 30, w - 40, 340), RED, 14); text(im, 'PHAR-MOR', w / 2, 180, 270, '#ffffff', w - 300)
    raised(im, (40, 350, w - 40, 420), '#17458f', 6); text(im, 'PHARMACY     PHOTO     VIDEO RENTAL     CHEAP POP', w / 2, 386, 52, '#ffffff', w - 160)
    for i in range(8): x = 70 + i * 276; glazed(im, (x, 440, x + 250, h - 20), 2, 2, i, .55, '#c9d2c8', 10)
    save('OSPHAR', grime(im, 4, .2), .15)
    w, h = 512 * K, 200 * K; im = stone(w, h, 72)
    raised(im, (60, 40, w - 60, 300), '#1d1a18', 12); text(im, "Filene's Basement", w / 2, 168, 210, '#f1ead6', w - 260)
    for i in range(6): x = 80 + i * 318; im.paste(grad(290, 430, .8, .3, ['1a1206', '6a4a20', 'c89a50', 'ffeec0'], i, .3), (x, 340)); raised(im, (x + 40, 440, x + 250, 560), RED, 6); text(im, '75% OFF', x + 145, 490, 54, '#fff', 190); text(im, 'THE 50% OFF', x + 145, 534, 28, '#fff', 190)
    save('OSFILN', grime(im, 6, .2), .15)
    w, h = 512 * K, 224 * K; im = img(tiles(w, h, 64, 3, ['1a1024', '2c1a40', '402860', '583a80'], '#120a1c', 4))
    raised(im, (60, 40, w - 60, 420), '#15111c', 14); im = bulbrow(im, 86, 66, w - 86, 396)
    text(im, 'CINEPLEX ODEON', w / 2, 170, 210, '#ffffff', w - 320)
    for i, s in enumerate(('1 TWISTER OF FATE', '4 THE LAST RAMP', '7 MALLRATS IN HEAT', '9 NO REFUNDS')): text(im, s, 420 + (i % 2) * 1210, 290 + (i // 2) * 62, 52, GOLD, 1000)
    for i in range(6): x = 90 + i * 314; glazed(im, (x, 460, x + 290, h - 20), 2, 1, i, .5, '#b98ad0', 10)
    save('OSCINE', im, .15)
    w, h = 512 * K, 224 * K; im = stone(w, h, 73); text(im, 'Montgomery Ward', w / 2 + 6, 206, 240, '#4a4436', w - 240); text(im, 'Montgomery Ward', w / 2, 198, 240, '#8d8674', w - 240)
    raised(im, (60, 380, w - 60, h - 16), '#b99a62', 6); d = ImageDraw.Draw(im)
    for x in range(260, w - 60, 384): d.line((x, 384, x, h - 20), fill='#6a5230', width=6)
    text(im, 'UNDER CONSTRUCTION', w / 2 - 520, 520, 90, DARK, 700); text(im, 'WE MEAN IT THIS TIME', w / 2 - 520, 620, 60, RED, 700)
    save('OSWARI', grime(im, 7, .3), .2)
    w, h = 512 * K, 256 * K; im = img(tiles(w, h, 128, 6, ['0a0814', '141024', '221a3a', '342a54'], '#06050c', 4))
    im = neonword(im, 'VENUS', w / 2, 180, 330, '#ff4ab0'); im = neonword(im, 'NIGHT CLUB', w / 2, 400, 90, '#4ad0ff')
    save('OSVENU', im, .12)
    # Food counters.
    w, h = 256 * K, 160 * K
    for name, set_ in (('OSFODA', (('SUBWAY', '#1f7a3c', '#ffd23c'), ('GYROS', '#1f5fb0', '#fff'))), ('OSFODB', (('PIZZA', RED, '#fff'), ('PRETZELS', '#6a3c18', '#ffe0a0')))):
        im = img(tiles(w, h, 48, 8, ['8a8474', 'b0aa98', 'd0cab8', 'e8e2d0'], '#6d6656', 3)); d = ImageDraw.Draw(im)
        for i, (n, c, b) in enumerate(set_):
            x = 16 + i * 500; raised(im, (x, 16, x + 490, 170), c, 9); text(im, n, x + 245, 96, 116, b, 440); d.rectangle((x + 10, 186, x + 480, 450), fill='#15110d')
            for k in range(4):
                raised(im, (x + 22 + k * 114, 198, x + 126 + k * 114, 300), '#ffeec0', 3)
                for q in range(4): d.rectangle((x + 30 + k * 114, 212 + q * 20, x + 66 + k * 114 + (q * 17 + k * 11) % 40, 218 + q * 20), fill='#5b4c38')
            d.rectangle((x + 30, 340, x + 200, 440), fill='#4a4640'); d.rectangle((x + 250, 360, x + 430, 440), fill='#5a3a20')
        im.paste(img(steel(w, 180, 5, .62)), (0, h - 180)); raised(im, (0, h - 190, w, h - 168), '#e4e4dc', 5)
        save(name, grime(im, 3, .22), .18)


def walls():
    w, h = 512, 512
    im = stone(w, h, 5); raised(im, (0, 296, w, 330), GREEN, 7); raised(im, (0, 452, w, 512), '#5d584c', 7); save('OSWALL', grime(im, 3, .2), .2)
    im = img(tiles(w, h, 256, 5, ['a69f8e', 'c3bcaa', 'd6d0be', 'e6e1d1'], '#857e6d', 4)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w, 44), fill=GREEN); d.rectangle((0, 0, 44, h), fill=GREEN); d.rectangle((0, 0, 44, 44), fill=ORANGE)
    save('OSFLOR', img(arr(im) * (.8 + .32 * noise(w, h, 5, 11, 5))[..., None]), .2)
    im = img(steel(w, h, 3, .4)); im = img(arr(im) * .35 + rgb(GREEN) * .75 * (arr(im).mean(2) / 128)[..., None]); d = ImageDraw.Draw(im)
    for x in (0, 256): raised(im, (x, 0, x + 40, h), GREEN, 8); raised(im, (x + 216, 0, x + 256, h), GREEN, 8)
    for y in range(20, h, 64): [d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=PALE) for x in (20, 236, 276, 492)]
    save('OSGREN', im, .2)
    y, x = np.mgrid[:h, :w]
    save('OSRIBS', img(ramp(np.clip(.62 + .22 * np.sin(x / 512 * 2 * np.pi * 24) + (noise(w, h, 4, 5, 4) - .5) * .16, 0, 1), ['4e524f', '8b908a', 'c3c7c0', 'eceee8'])), .12)
    im = img(ramp(np.clip(.4 + (noise(w, h, 7, 9, 4) - .5) * .3, 0, 1), ['2a302e', '47504d', '66706c'])); d = ImageDraw.Draw(im)
    for q in (0, 256): raised(im, (q, 0, q + 26, h), GREEN, 5); raised(im, (0, q, w, q + 26), GREEN, 5)
    for q in range(-512, 1024, 256): d.line((q, 0, q + 512, 512), fill='#5f9485', width=8); d.line((q + 512, 0, q, 512), fill='#3e7565', width=8)
    save('OSTRUS', im, .15)
    # Hall wall between the windows, 256 x 384, and the rotunda's upper wall.
    W, H = 256 * K, 384 * K; im = stone(W, H, 15); raised(im, (0, 0, W, 90), GREEN, 9)
    for q in (0, W): raised(im, (q - 60, 0, q + 60, H), GREEN, 9)
    glazed(im, (110, 130, W - 110, 900), 4, 4, 6, 0); glazed(im, (110, 960, W - 110, H - 220), 4, 2, 9, 0)
    save('OSGLAS', grime(im, 4, .15), .15)
    W, H = 128 * K, 352 * K; im = img(np.zeros((H, W, 3)) + rgb('#c9c6ba')); d = ImageDraw.Draw(im)
    im = img(arr(im) * (.85 + .25 * noise(W, H, 6, 5, 4))[..., None]); raised(im, (0, 0, W, 60), GREEN, 9)
    for q in (0, W): raised(im, (q - 34, 0, q + 34, H), DARK, 8)
    glazed(im, (190, 130, 322, 250), 1, 1, 3, 0, PALE, 10); raised(im, (0, 320, W, 356), GREEN, 7); glazed(im, (60, 420, W - 60, 900), 2, 3, 5, .2); raised(im, (0, 940, W, 980), GREEN, 7)
    save('OSCLER', im, .16)
    im = grad(512, 512, .55, .3, ['0c1c20', '24484c', '5a8c8a', 'c4dcd0'], 4, .25)
    raised(im, (0, 0, 512, 44), GREEN, 9); raised(im, (0, 220, 512, 240), GREEN, 5); raised(im, (0, 476, 512, 512), '#5a5648', 6); [raised(im, (q, 0, q + 26, 512), GREEN, 5) for q in (0, 256)]; save('OSRAIL', im, .15)
    im = img(steel(512, 128, 3, .62)); d = ImageDraw.Draw(im); [d.line((q, 0, q, 128), fill='#2a2c30', width=6) for q in range(8, 512, 16)]; raised(im, (0, 0, 512, 14), GOLD, 3); save('OSSTEP', im, .15)
    # Real windows: green bars, faint green glass.
    for name, W, H, rows, spandrel in (('OSPANE', 192, 140, 2, 0), ('OSPANT', 192, 264, 4, 150)):
        W *= K; H *= K; f = Image.new('RGB', (W, H), '#7fc0ae'); a = Image.new('L', (W, H), 34); d = ImageDraw.Draw(a)
        def bar(b): raised(f, b, GREEN, 3); d.rectangle(b, fill=255)
        for i in range(5): x = i * (W - 20) // 4; bar((x, 0, x + 20, H))
        for j in range(rows + 1): y = j * (H - 20) // rows; bar((0, y, W, y + 20))
        if spandrel: bar((0, spandrel * K - 50, W, spandrel * K + 50))
        q = f.convert('RGBA'); q.putalpha(a); q.save(HIRES / (name + '.png')); q.resize((W // K, H // K), Image.LANCZOS).save(BASE / (name + '.png'))
    # Cinema: purple carpet, plum walls, seats. Club: tiles, mirror, bar.
    r = np.random.default_rng(12); im = img(rgb('#3a1a5c')[None, None] * (.8 + .4 * noise(w, h, 20, 6, 4))[..., None]); d = ImageDraw.Draw(im)
    for i in range(64):
        a, b = map(int, r.integers(0, 512, 2)); c = ('#d05ac8', '#4ab8d8', '#f0b93a', '#8a5ae0')[i % 4]; q = int(r.integers(14, 32))
        for ox in (-512, 0, 512):
            for oy in (-512, 0, 512):
                if i % 3: d.arc((a + ox - q, b + oy - q, a + ox + q, b + oy + q), i * 40, i * 40 + 220, fill=c, width=8)
                else: d.rectangle((a + ox - 9, b + oy - 9, a + ox + 9, b + oy + 9), fill=c)
    save('OSCARP', im, .2)
    save('OSPLUM', img(ramp(np.clip(.5 + .4 * np.sin(x / 512 * 2 * np.pi * 8 + .8 * np.sin(x / 512 * 4 * np.pi)) + (noise(w, h, 9, 3, 4) - .5) * .2, 0, 1), ['0c0618', '22103c', '402464', '6a3f94'])), .2)
    im = img(np.zeros((256, 512, 3)) + rgb('#120a1c'))
    for i in range(4): raised(im, (i * 128 + 10, 6, i * 128 + 118, 236), '#5a2f8a', 14, 30); raised(im, (i * 128 + 26, 30, i * 128 + 102, 150), '#7444a8', 5, 20); raised(im, (i * 128 + 2, 120, i * 128 + 16, 256), '#2a2624', 4)
    save('OSSEAT', im, .2)
    pal = ('#ff4ab0', '#4ad0ff', '#ffd23c', '#7a4aff', '#4ade6a')
    for f in range(4):
        im = img(np.zeros((512, 512, 3)) + rgb('#0c0a14')); d = ImageDraw.Draw(im)
        for i in range(4):
            for j in range(4):
                c = pal[(i * 3 + j * 2 + f * (1 + (i + j) % 3)) % 5]; on = (i + j + f) % 2 == 0
                t = rgb(c) * (1 if on else .3); yy, xx = np.mgrid[:116, :116]; q = np.clip(1.25 - np.hypot(xx - 58, yy - 58) / 90, .3, 1.2)
                im.paste(img(t[None, None] * q[..., None]), (i * 128 + 6, j * 128 + 6))
        save(f'OSDNC{f + 1}', im, .08)
    im = grad(512, 512, .75, .25, ['0a0a14', '2a2448', '6a5aa0', 'e0d0ff'], 5, .3); [raised(im, (q, 0, q + 10, 512), '#c0b8d8', 3) for q in range(0, 512, 128)]; [raised(im, (0, q, 512, q + 10), '#c0b8d8', 3) for q in range(0, 512, 128)]; save('OSMIRR', im, .1)
    im = img(tiles(512, 512, 128, 6, ['0e0a1c', '1a1430', '2a2048', '3c3064'], '#06050c', 4)); raised(im, (0, 60, 512, 78), '#ff4ab0', 4); raised(im, (0, 440, 512, 512), '#17121f', 6); save('OSCLUB', im, .2)
    im = img(np.zeros((512, 512, 3)) + rgb('#b9a37a')); im = img(arr(im) * (.8 + .3 * noise(512, 512, 6, 3, 4))[..., None]); d = ImageDraw.Draw(im); im.paste('#2b241a', (0, 0, 512, 512)); im = img(arr(im) * (.7 + .6 * noise(512, 512, 8, 3, 4))[..., None])
    for q in (0, 128, 256, 384): raised(im, (q, 0, q + 26, 512), '#a7b0ae', 6)
    raised(im, (0, 0, 512, 24), '#a7b0ae', 5); raised(im, (0, 488, 512, 512), '#a7b0ae', 5); raised(im, (0, 250, 512, 266), '#7d8785', 4); save('OSSTUD', im, .25)


def panel(name, body, draw, w=128, h=128, smooth=.15):
    im = body if isinstance(body, Image.Image) else img(np.zeros((h * K, w * K, 3)) + rgb(body)); im = draw(im, ImageDraw.Draw(im)) or im; save(name, im, smooth)


def signs():
    def key(name, words, sub, c, dark):
        def f(im, d): raised(im, (8, 8, 504, 504), c, 10); raised(im, (248, 8, 264, 504), dark, 4); raised(im, (40, 60, 472, 190), CREAM, 6); text(im, words, 256, 108, 64, c, 400); text(im, sub, 256, 162, 34, INK, 400); raised(im, (300, 260, 372, 360), GOLD, 8); d.ellipse((324, 288, 348, 312), fill=INK); d.rectangle((332, 306, 340, 340), fill=INK)
        panel(name, c, f)
    key('OSKEYB', 'GARAGE', 'BLUE KEY  /  RAMP TO LEVEL 2', '#1f4a8a', '#122c54'); key('OSKEYR', 'VENUS', 'RED KEY  /  NO SNEAKERS', '#a01c3c', '#5a0c20')
    def f(im, d):
        for i in range(-8, 24): d.polygon([(i * 64, 0), (i * 64 + 32, 0), (i * 64 - 224, 256), (i * 64 - 256, 256)], fill=INK)
        raised(im, (90, 40, 934, 216), CREAM, 8); text(im, 'LEVEL 2 CLOSED', 512, 106, 90, RED, 800); text(im, 'USE THE GARAGE RAMP. YES, WALK UP IT.', 512, 176, 38, INK, 800)
    panel('OSESCA', '#f1c22c', f, 256, 64)
    def f(im, d):
        raised(im, (10, 10, 502, 502), DARK, 10); text(im, 'ONE SCHAUMBURG PLACE', 256, 56, 46, CREAM, 440); d.rectangle((40, 92, 472, 330), fill='#e8dfc8')
        for b, c in (((60, 150, 130, 270), '#8a93b0'), ((140, 150, 220, 270), PALE), ((225, 130, 300, 290), GREEN), ((305, 150, 380, 270), PALE), ((385, 160, 455, 260), '#b0a080')): d.rectangle(b, fill=c, outline=INK, width=4)
        d.ellipse((250, 262, 274, 286), fill='#e02a1c')
        for i, s in enumerate(("N  WARD'S, VENUS", 'S  PHAR-MOR, PARKING RAMP', 'LEVEL 2  FOOD, 9 MOVIES')): text(im, s, 256, 366 + i * 44, 34, CREAM, 450)
    panel('OSDIRC', '#0e2a26', f)
    def scr(on):
        def f(im, d):
            if on:
                im.paste(grad(1024, 512, .95, .5, ['1a2a4a', '4a7ab0', 'c8dcec', 'ffffff'], 3, .3), (0, 0)); text(im, 'YOUR EXIT INTERVIEW', 512, 180, 100, '#10203a', 900); text(im, 'IS NEXT DOOR', 512, 310, 120, '#8a120c', 900)
            for b in ((0, 0, 1024, 22), (0, 490, 1024, 512), (0, 0, 22, 512), (1002, 0, 1024, 512)): ImageDraw.Draw(im).rectangle(b, fill='#0c0a0c')
        return f
    panel('OSSCR0', grad(1024, 512, .5, .35, ['1a1a1c', '4a4a4c', '7a7a78', 'a8a8a0'], 3, .3), scr(0), 256); panel('OSSCR1', '#ffffff', scr(1), 256)
    # Pay phones: ringing, and hung up for good.
    for i in (1, 2, 3):
        def f(im, d, i=i):
            raised(im, (70, 10, 442, 502), '#8f98a0', 12, 24); raised(im, (100, 34, 412, 110), '#1f4a8a', 6); text(im, f'LINE {i}', 256, 74, 66, '#fff', 280)
            raised(im, (110, 130, 230, 440), '#17181c', 14, 40); d.ellipse((120, 140, 220, 220), fill='#2a2c32'); d.ellipse((120, 350, 220, 430), fill='#2a2c32')
            for r in range(4):
                for c in range(3): raised(im, (256 + c * 48, 200 + r * 44, 294 + c * 48, 236 + r * 44), '#e4e8ea', 4); text(im, '123456789*0#'[r * 3 + c], 275 + c * 48, 218 + r * 44, 26, INK)
            raised(im, (256, 136, 390, 180), '#0f2a14', 4); text(im, 'HOLD', 323, 158, 36, '#5aff7a', 110); raised(im, (270, 400, 380, 440), '#2a2c30', 4); d.line([(170, 440), (190, 490), (300, 480), (340, 446)], fill='#c9ced2', width=9)
        panel(f'OSPH{i}', '#231b33', f)
        def f(im, d, i=i):
            raised(im, (70, 10, 442, 502), '#6a7278', 12, 24); raised(im, (100, 34, 412, 110), '#2a2c30', 6); text(im, f'LINE {i}', 256, 74, 66, '#7a8086', 280)
            raised(im, (110, 130, 230, 440), '#0c0d10', 8, 40); d.line([(170, 200), (150, 330), (190, 500)], fill='#c9ced2', width=9); d.line([(250, 140), (300, 240), (270, 330), (350, 440)], fill='#0a0a0c', width=8); raised(im, (256, 136, 390, 180), '#1a0f0f', 4); text(im, 'DEAD', 323, 158, 36, '#ff4a3a', 110)
        panel(f'OSPX{i}', '#231b33', f)
    def f(im, d): raised(im, (16, 60, 496, 496), DARK, 12); im = neonword(im, 'EXIT', 256, 160, 150, '#ff5a3a'); raised(im, (90, 250, 422, 330), CREAM, 5); text(im, 'NORTH GARAGE', 256, 290, 50, DARK, 310); raised(im, (206, 350, 306, 460), '#d8dcd4', 8); d = ImageDraw.Draw(im); d.ellipse((226, 372, 286, 438), fill='#3ad06a'); return im
    panel('OSEXIT', '#241c18', f)
    def f(im, d):
        im.paste(img(steel(1024, 180, 5, .7)), (0, 332)); raised(im, (0, 0, 1024, 90), '#17458f', 8); text(im, 'PHARMACY', 512, 48, 76, '#fff', 700)
        r = np.random.default_rng(4)
        for y in (110, 184, 258):
            for x in range(8, 1010, 30): q = int(r.integers(26, 54)); d.rectangle((x, y + 60 - q, x + 22, y + 60), fill=('#e8842a', '#f1ead6', '#c4231c', '#2f5fae', '#d8a83a')[int(r.integers(5))]); d.rectangle((x, y + 60 - q, x + 22, y + 66 - q), fill='#f8f8f4')
            raised(im, (0, y + 60, 1024, y + 72), '#c9d2c8', 3)
    panel('OSPHRM', '#3a3a36', f, 256)
    def f(im, d):
        r = np.random.default_rng(7)
        for y in range(0, 512, 128):
            for x in range(0, 512, 32): q = int(r.integers(54, 96)); c = ('#c4231c', '#2f5fae', '#f0b93a', '#2f8a5a', '#e8dfc8', '#8a4ab0')[int(r.integers(6))]; raised(im, (x + 2, y + 104 - q, x + 30, y + 104), c, 4); d.rectangle((x + 7, y + 118 - q, x + 25, y + 130 - q), fill='#f8f4e8')
            raised(im, (0, y + 104, 512, y + 128), '#d8d2c0', 4); d.rectangle((0, y + 110, 512, y + 120), fill='#f1e64a')
    panel('OSSHLF', '#1c1814', f)
    def f(im, d):
        im.paste(img(wood(1024, 512, 4, ['120a06', '2c160c', '4a2814', '7a4a28'], 0)), (0, 0)); r = np.random.default_rng(9)
        for y in (30, 190, 350):
            im.paste(grad(984, 130, .9, .3, ['14081c', '5a2070', 'c04ac0', 'ffc8f0'], y, .2), (20, y)); d = ImageDraw.Draw(im)
            for x in range(34, 990, 40): q = int(r.integers(70, 112)); c = ('#2a6a3a', '#b06a1a', '#e8e0c8', '#8a1a2a', '#2a5ab0')[int(r.integers(5))]; d.rectangle((x, y + 128 - q * .66, x + 24, y + 128), fill=c); d.rectangle((x + 8, y + 128 - q, x + 16, y + 128 - q * .6), fill=c); d.line((x + 4, y + 134 - q * .6, x + 4, y + 122), fill='#fff', width=3)
            raised(im, (10, y + 128, 1014, y + 144), '#c89a44', 3)
        return im
    panel('OSBAR', '#1a0e08', f, 256)
    def f(im, d):
        raised(im, (0, 0, 1024, 512), '#17131f', 12)
        for x in (190, 834): raised(im, (x - 150, 150, x + 150, 450), '#2b2736', 10); d.ellipse((x - 120, 180, x + 120, 420), fill='#0a0a0c'); [d.ellipse((x - q, 300 - q, x + q, 300 + q), outline='#3a3a44', width=3) for q in range(40, 118, 14)]; d.ellipse((x - 34, 266, x + 34, 334), fill='#ff4ab0')
        raised(im, (400, 190, 624, 450), '#2b2736', 8); [raised(im, (430 + q * 44, 220, 442 + q * 44, 400), '#6a6480', 3) for q in range(5)]; [raised(im, (420 + q * 44, 240 + (q * 53) % 110, 452 + q * 44, 262 + (q * 53) % 110), '#4ad0ff', 3) for q in range(5)]
        return neonword(im, 'LAST CALL', 512, 80, 110, '#ffd23c')
    panel('OSDJ', '#17131f', f, 256)
    def f(im, d):
        raised(im, (0, 0, 512, 512), '#4a4f58', 10); raised(im, (60, 60, 452, 230), '#23262c', 8); [d.ellipse((90 + q * 180, 80, 230 + q * 180, 220), outline='#9aa2ae', width=10) for q in (0, 1)]; raised(im, (180, 260, 332, 400), '#1a1c20', 8); d.ellipse((206, 280, 306, 380), fill='#fff2c0'); d.ellipse((226, 300, 286, 360), fill='#ffffff'); text(im, 'PLATTER 4', 256, 454, 46, GOLD, 300)
    panel('OSPROJ', '#33363c', f)
    for i, (t, s, a, b) in enumerate((('THE LAST RAMP', 'Theatre 4', '#1a3a5a', '#e8a03a'), ('MALLRATS IN HEAT', 'Theatre 7', '#5a1a3a', '#ffb0c8'), ('NO REFUNDS', 'Theatre 9', '#1a1a1a', '#e02a1c'))):
        def f(im, d, t=t, s=s, a=a, b=b, i=i):
            raised(im, (40, 0, 472, 512), '#c89a44', 8); im.paste(grad(392, 400, .2, .95, ['050508', a[1:], b[1:]], i + 3, .3), (60, 20)); d = ImageDraw.Draw(im)
            if i == 0: d.polygon([(60, 420), (452, 230), (452, 420)], fill='#0a0a0c'); d.rectangle((250, 280, 330, 318), fill='#c9d2c8'); d.ellipse((262, 308, 286, 332), fill='#000'); d.ellipse((300, 296, 324, 320), fill='#000')
            elif i == 1: d.ellipse((180, 120, 330, 270), fill='#0a0a0c'); d.ellipse((150, 90, 220, 160), fill='#0a0a0c'); d.ellipse((290, 90, 360, 160), fill='#0a0a0c'); d.polygon([(200, 260), (310, 260), (380, 420), (130, 420)], fill='#0a0a0c')
            else: d.rectangle((170, 120, 340, 380), fill='#e8dfc8'); text(im, 'TICKET', 256, 180, 50, INK, 150); d.line((150, 130, 370, 370), fill='#e02a1c', width=26)
            text(im, t, 256, 60, 52, '#fff', 370); raised(im, (60, 430, 452, 500), '#0c0a10', 5); text(im, s, 256, 466, 50, GOLD, 350)
        panel(f'OSPOS{i + 1}', '#22103c', f)
    # Hidden panels.
    def f(im, d): raised(im, (100, 60, 412, 470), '#e8e2d0', 6); text(im, 'PAY HERE', 256, 130, 64, RED, 280); text(im, 'BEFORE RETURNING', 256, 200, 36, INK, 280); text(im, 'TO YOUR VEHICLE', 256, 246, 36, INK, 280); raised(im, (200, 300, 312, 330), '#0c0a08', 3); d.line((412, 60, 412, 470), fill=GOLD, width=9)
    panel('OSHNTA', img(np.zeros((512, 512, 3)) + rgb('#8b8a84') * (.75 + .4 * noise(512, 512, 7, 3, 5))[..., None]), f)
    def f(im, d): raised(im, (60, 30, 452, 490), '#8c9a96', 8); [raised(im, (80, y, 432, y + 18), '#7c8a86', 5) for y in range(60, 470, 30)]; d.line((452, 34, 452, 486), fill=GOLD, width=9); raised(im, (180, 210, 332, 290), '#f1e64a', 4); text(im, 'NO STEP', 256, 252, 40, INK, 140)
    panel('OSHNTB', img(steel(512, 512, 9, .5)), f)
    def f(im, d): raised(im, (50, 20, 462, 500), '#c4231c', 10); [d.rectangle((50 + q * 82, 20, 91 + q * 82, 500), fill='#f1ead6') for q in range(5)]; raised(im, (100, 180, 412, 320), '#17131c', 8); im = neonword(im, 'POPCORN', 256, 250, 86, '#ffd23c'); ImageDraw.Draw(im).line((462, 24, 462, 496), fill=GOLD, width=9); return im
    panel('OSHNTC', '#22103c', f)


BIG = ('OSGABA', 'OSGABB', 'OSGABC', 'OSBAY', 'OSTOWR', 'OSWARX', 'OSSTON', 'OSHALA', 'OSHALB', 'OSPHAR', 'OSWARI', 'OSFILN', 'OSCINE', 'OSVENU', 'OSGLAS')


def slim():
    """Whole building fronts are seen from far off: 2.5x is plenty for them."""
    for name in BIG:
        im = Image.open(HIRES / (name + '.png')).convert('RGB'); w, h = Image.open(BASE / (name + '.png')).size
        im.resize((w * 5 // 2, h * 5 // 2), Image.LANCZOS).quantize(255, dither=Image.Dither.NONE).save(HIRES / (name + '.png'))


def pennants():
    """Four frames of a pennant in a steady wind, orange and blue."""
    out = HERE / 'indexed' / 'sprites'
    for name, c in (('OSFO', '#f07a22'), ('OSFB', '#3a68b8')):
        for f in range(4):
            W, H = 320, 480; im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im)
            d.rectangle((14, 14, 25, H), fill='#e6e8e2'); d.rectangle((21, 14, 25, H), fill='#8d958f'); d.ellipse((8, 0, 31, 23), fill='#f0c95a')
            n = 60
            for i in range(n):
                t = i / n; y = 100 + 20 * t + 24 * t * np.sin(t * 7 - f * np.pi / 2); half = 76 * (1 - t) + 2
                s = .78 + .34 * np.cos(t * 7 - f * np.pi / 2); q = tuple(int(min(255, v * s)) for v in rgb(c))
                x = 26 + t * 280; d.rectangle((x, y - half, x + 5.5, y + half), fill=q + (255,))
            a = im.getchannel('A').point(lambda v: 255 if v > 127 else 0); im.putalpha(a)
            put(out, f'{name}{"ABCD"[f]}0', im, (80, 120), 5)


def put(out, name, im, size, x):
    """Bottom of the pole in the middle, where build.py puts the anchor."""
    big = im.resize(size, Image.LANCZOS); big.putalpha(big.getchannel('A').point(lambda v: 255 if v > 110 else 0))
    full = Image.new('RGBA', (2 * (size[0] - x), size[1])); full.paste(big, (size[0] - 2 * x, 0)); full.save(out / (name + '.png'))


if __name__ == '__main__':
    outside(); stores(); walls(); signs(); pennants(); slim()
