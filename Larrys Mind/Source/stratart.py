"""Textures for MAP14, Stratford Square in Bloomingdale after its last day.

The real mall opened in 1981 and closed in April 2024. Its published history
describes the Festival Court: a terraced waterfall falling from the second
floor past a mezzanine into a marsh-like pool, a glass elevator, nine counters
of fast food and a four-screen theater behind the water. Tenants named here
were there at one time or another. Their names are set in plain letters: no
logo or photo is copied. Uses bowlart.py's toolkit at 4x.

Run it with: python -I stratart.py   (needs NumPy and Pillow)
"""
from pathlib import Path
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from surfaceart import noise, ramp, font, fit, rgb
from bowlart import K, img, arr, save, wood, steel, raised, neon, letters, glow
from houseart import bricks, grad
from santaart import text

CREAM, TEAL, PLUM, BRASS, INK = '#d8cdb4', '#1f7a78', '#6a2f5c', '#c89a44', '#14120f'


def tiles(w, h, size, seed, stops, grout='#3a332a', gw=5, diag=False):
    y, x = np.mgrid[:h, :w]
    r = np.random.default_rng(seed).random((h // size + 2, w // size + 2))
    a = ramp(np.clip(.5 + (r[y // size, x // size] - .5) * .3 + (noise(w, h, 7, seed, 5) - .5) * .5, 0, 1), stops)
    e = np.minimum(np.minimum(x % size, size - 1 - x % size), np.minimum(y % size, size - 1 - y % size))
    a = np.where((e < gw)[..., None], rgb(grout)[None, None], a * np.where(e < gw + 4, 1.12, 1)[..., None])
    return a


def grime(im, seed, amount=.35):
    w, h = im.size
    n = noise(w, h, (4, 2), seed, 5); y = np.mgrid[:h, :w][0] / h
    return img(arr(im) * (1 - amount * np.clip(n * 1.5 - .55 + (y - .5) * .35, 0, 1))[..., None])


def grille(im, box):
    """A rolling security grille with the empty store dark behind it."""
    x0, y0, x1, y1 = map(int, box)
    im.paste(grad(x1 - x0, y1 - y0, .32, .05, ['040404', '14120f', '2c2720', '5a4e3a'], x0 + 1, .3), (x0, y0))
    d = ImageDraw.Draw(im)
    for s in (.2, .55, .8):                              # a ladder, a counter, a rack left behind
        x = x0 + (x1 - x0) * s; d.rectangle((x, y0 + (y1 - y0) * (.5 + .2 * s), x + 70, y1), fill='#0c0b09')
    for y in range(y0, y1, 26):
        d.line((x0, y, x1, y), fill='#23211d', width=9); d.line((x0, y - 2, x1, y - 2), fill='#a49c8a', width=4)
    for i, x in enumerate(range(x0 + 10, x1, 46)):
        for y in range(y0, y1, 52):
            q = y + 26 * (i % 2); d.line((x, q, x, min(y1, q + 26)), fill='#8a8374', width=4)
    raised(im, (x0, y1 - 22, x1, y1), '#8d8778', 4)


def store(name, words, field, color, sign='#f3ead2', closed=False, scar=False):
    w, h = 256 * K, 128 * K
    im = img(tiles(w, h, 64, len(words), ['8a7c62', 'b0a184', 'cbbd9f', 'e2d7bc'], '#6d6350', 3))
    raised(im, (20, 12, w - 20, 148), field, 10)
    if scar:                                             # the letters are gone, their shadow is not
        m = Image.new('L', im.size); ImageDraw.Draw(m).text((w / 2, 80), words, font=fit(words, 104, w - 150), fill=150, anchor='mm')
        im.paste(sign, mask=m.filter(ImageFilter.GaussianBlur(3)))
        d = ImageDraw.Draw(im)
        for x in range(110, w - 90, 97): d.ellipse((x - 5, 46, x + 5, 56), fill='#1a1713'); d.line((x, 56, x + 3, 140), fill='#6a5a44', width=3)
    else:
        text(im, words, w / 2 + 5, 86, 104, '#120e0a', w - 150); text(im, words, w / 2, 80, 104, color, w - 150)
    grille(im, (44, 164, w - 44, h - 14))
    d = ImageDraw.Draw(im); d.rectangle((0, h - 14, w, h), fill='#4b4032')
    if closed:
        raised(im, (330, 250, 700, 420), '#f1e64a', 4); text(im, 'STORE CLOSING', 515, 296, 46, '#b3170f', 340); text(im, 'EVERYTHING MUST GO', 515, 352, 36, INK, 340); text(im, 'EVEN THIS SIGN', 515, 394, 26, INK, 340)
    save(name, grime(im, len(words) + 4, .3), .2)


def stores():
    store('SQRADI', 'RADIO SHACK', '#e9e1cc', '#c01a14')
    store('SQFANN', 'FANNIE MAY', '#efe6d2', '#5a2a18')
    store('SQPANT', 'JUST PANTS', '#24508a', '#f4ecd6', closed=True)
    store('SQTIE', 'TIE KNOT', '#5a1626', '#e9c878')
    store('SQHONY', 'HONEY BEAR', '#e6b43a', '#4a2408')
    store('SQGIFT', 'GIFTS ETC.', '#1f6a5a', '#f4ecd6', closed=True)
    store('SQSCAR', 'EXPRESS', '#4c463c', '#fff', '#a39a84', scar=True)
    store('SQSCA2', 'WALDENBOOKS', '#6b5238', '#fff', '#b9a888', scar=True)
    # The court's nine counters: one long menu board above a steel shelf.
    w, h = 256 * K, 128 * K
    im = img(tiles(w, h, 42, 8, ['5a1a10', '8c2c1a', 'b03c24', 'd05a3a'], '#d8cdb4', 4)); d = ImageDraw.Draw(im)
    for i, (n, c, b) in enumerate((('GYROS', '#1f5fb0', '#fff'), ('PIZZA', '#1f7a3c', '#ffe9b0'), ('HOT DOGS', '#c4231c', '#ffd23c'))):
        x = 22 + i * 328
        raised(im, (x, 16, x + 316, 150), c, 8); text(im, n, x + 158, 84, 88, b, 280)
        d.rectangle((x + 8, 166, x + 308, 352), fill='#15110d')
        for k in range(3):
            raised(im, (x + 18 + k * 98, 176, x + 106 + k * 98, 262), '#cfc3a2', 3)
            for q in range(4): d.rectangle((x + 26 + k * 98, 188 + q * 18, x + 26 + k * 98 + 30 + (q * 17 + k * 11 + i * 7) % 40, 193 + q * 18), fill='#5b4c38')
    im.paste(img(steel(w, 60, 5, .62)), (0, 352)); raised(im, (0, 350, w, 364), '#d9d9d2', 4)
    save('SQFOOD', grime(im, 3, .3), .2)


def anchors():
    w, h = 256 * K, 160 * K
    # Montgomery Ward, upper level: two sets of dead doors under a labelscar.
    im = img(tiles(w, h, 128, 4, ['6a5f50', '8d806c', 'a99b84', 'c2b59c'], '#4a4236', 5)); d = ImageDraw.Draw(im)
    m = Image.new('L', im.size); ImageDraw.Draw(m).text((w / 2, 120), 'Montgomery Ward', font=fit('Montgomery Ward', 130, 880), fill=210, anchor='mm')
    im.paste('#efe6cf', mask=m.filter(ImageFilter.GaussianBlur(4)))
    for x in range(130, 900, 88): d.ellipse((x - 6, 60, x + 6, 72), fill='#241f18'); d.line((x, 72, x + 2, 210), fill='#7a6248', width=4)
    save('SQWARD', grime(im, 9, .4), .2)
    # Round One, lower level of the Carson's wing.
    im = img(steel(w, h, 7, .25)); d = ImageDraw.Draw(im)
    for i in range(18):
        x = i * 60 - 20; d.polygon([(x, 0), (x + 30, 0), (x - 90, h), (x - 120, h)], fill='#1c1a24')
    raised(im, (60, 40, w - 60, 250), '#111018', 12, 20)
    im = neonword(im, 'ROUND ONE', w / 2, 130, 140, '#ff5a30')
    text(im, 'BOWLING   ARCADE   KARAOKE', w / 2, 222, 38, '#ffd23c', 800)
    save('SQROND', im, .15)
    # Houlihan's Old Place, the restaurant on the court.
    im = img(wood(w, h, 3, ['120a06', '2c160c', '4a2814', '6a3c20', '9a6438'], 90)); d = ImageDraw.Draw(im)
    raised(im, (90, 40, w - 90, 220), '#123a26', 12, 26); text(im, "HOULIHAN'S", w / 2, 116, 118, '#e8c26a', 760); text(im, 'OLD PLACE', w / 2, 188, 44, '#e8c26a', 500)
    for x in (120, 760): raised(im, (x - 10, 290, x + 154, h - 60), '#2a1408', 6); im.paste(grad(144, h - 360, .7, .2, ['1a0c06', '5a3416', 'b07830', 'e8c26a'], x, .3), (x, 300))
    save('SQHOUL', im, .15)
    # The theater box office wall behind the waterfall.
    im = img(tiles(w, h, 64, 2, ['3a1430', '5a2248', '742f5c', '8e4474'], '#2a0e22', 4)); d = ImageDraw.Draw(im)
    raised(im, (40, 36, w - 40, 300), '#17131c', 12)
    im = bulbrow(im, 62, 58, w - 62, 278)
    text(im, 'THEATRES 1 2 3 4', w / 2, 116, 100, '#ffe9b0', 860)
    d = ImageDraw.Draw(im)
    for i, s in enumerate(('THE LAST SHIFT', 'NIGHT OF THE LIVING MALL', 'SHOWGIRLS', 'CLOSED')):
        x = 90 + (i % 2) * 440; y = 196 + (i // 2) * 44; text(im, f'{i + 1}  {s}', x + 200, y, 32, '#fff6dc', 400)
    save('SQPLIT', im, .15)


def neonword(im, words, x, y, size, color):
    m = Image.new('L', im.size); ImageDraw.Draw(m).text((x, y), words, font=fit(words, size, im.width - 170), fill=255, anchor='mm')
    im = glow(im, m, color, 26, 1.3); im.paste(color, mask=m)
    im.paste('#fff0dc', mask=m.filter(ImageFilter.MinFilter(9))); return im


def bulbrow(im, x0, y0, x1, y1, step=46, c='#ffcf5a'):
    pts = [(x, y) for y in (y0, y1) for x in range(x0, x1 + 1, step)] + [(x, y) for x in (x0, x1) for y in range(y0, y1 + 1, step)]
    m = Image.new('L', im.size); d = ImageDraw.Draw(m)
    for x, y in pts: d.ellipse((x - 8, y - 8, x + 8, y + 8), fill=255)
    im = glow(im, m, c, 14, 1.2); im.paste('#fff2c4', mask=m); return im


def outside():
    # The south entrance: brown brick, a green metal canopy and a glass vestibule.
    w, h = 512 * K, 160 * K
    im = img(np.asarray(bricks(w, h, 4, 64, 22, ('1e120c', '46291b', '6e4530', '8d6248', 'b08a6a')), float)); d = ImageDraw.Draw(im)
    for x in range(0, w + 1, 256): raised(im, (x - 26, 0, x + 26, h), '#a08c70', 8)
    raised(im, (0, 0, w, 44), '#c2b08e', 8)
    cx = w // 2
    d.polygon([(cx - 420, 300), (cx, 60), (cx + 420, 300)], fill='#17443c')
    for i in range(-10, 11): d.line((cx, 60, cx + i * 42, 300), fill='#2f6d60', width=6)
    d.line([(cx - 430, 306), (cx, 58), (cx + 430, 306)], fill='#d8cdb4', width=22, joint='curve')
    raised(im, (cx - 430, 296, cx + 430, 410), '#efe6d0', 10)
    text(im, 'STRATFORD SQUARE', cx, 356, 92, '#17443c', 800)
    for k in range(-4, 4):
        x = cx + k * 96; im.paste(grad(84, h - 440, .7, .25, ['10181a', '2c4a4c', '6a9a94', 'd9e6c8'], k + 9, .4), (x + 6, 424))
    d = ImageDraw.Draw(im)
    for s in (-1, 1):
        x = cx + s * 700; raised(im, (x - 180, 300, x + 180, 400), '#e6dcc4', 8); text(im, 'MALL ENTRANCE' if s < 0 else 'FESTIVAL COURT', x, 350, 50, '#5a2a18', 330)
    raised(im, (cx + 440, 440, cx + 640, 590), '#f4ecd6', 4); text(im, 'CLOSED', cx + 540, 486, 50, '#b3170f', 170); text(im, 'APRIL 21, 2024', cx + 540, 530, 26, INK, 170); text(im, 'THANK YOU', cx + 540, 564, 26, INK, 170)
    save('SQFRNT', grime(im, 6, .3), .2)
    im = img(np.asarray(bricks(512, 640, 8, 64, 22, ('1e120c', '46291b', '6e4530', '8d6248', 'b08a6a')), float)); raised(im, (0, 0, 512, 44), '#c2b08e', 8); save('SQBRIK', im, .2)
    im = img(np.zeros((512, 512, 3)) + rgb('#1c2c2c')); d = ImageDraw.Draw(im)
    for x in (0, 256):
        im.paste(grad(210, 440, .75, .3, ['10181a', '2c4a4c', '6a9a94', 'd9e6c8'], x + 3, .4), (x + 23, 30)); raised(im, (x + 23, 250, x + 233, 276), '#c9ccc4', 4)
    raised(im, (246, 0, 266, 512), '#8d9690', 4); raised(im, (196, 180, 222, 330), '#d8dcd4', 5); raised(im, (290, 180, 316, 330), '#d8dcd4', 5)
    save('SQDOOR', im, .15)


def walls():
    w, h = 512, 512
    im = img(tiles(w, h, 128, 3, ['8f836c', 'b3a68a', 'cdc1a4', 'e4dac0'], '#8a7d64', 4)); raised(im, (0, 300, w, 340), TEAL, 6); raised(im, (0, 344, w, 354), BRASS, 3); raised(im, (0, 470, w, 512), '#4b4032', 8)
    save('SQWALL', grime(im, 2, .25), .22)
    # 1999 floor: cream stone, clay border and a small green diamond.
    im = img(tiles(w, h, 256, 5, ['a2957c', 'bfb294', 'd2c7ab', 'e2d8bf'], '#7d705a', 4)); d = ImageDraw.Draw(im)
    for x in (0, 256, 512):
        for y in (0, 256, 512): d.polygon([(x - 46, y), (x, y - 46), (x + 46, y), (x, y + 46)], fill='#8f5a3c', outline='#5a3826'); d.polygon([(x - 22, y), (x, y - 22), (x + 22, y), (x, y + 22)], fill=TEAL)
    save('SQFLOR', img(arr(im) * (.8 + .3 * noise(w, h, 5, 11, 5))[..., None]), .2)
    save('SQCLAY', img(tiles(w, h, 64, 6, ['5a2e1c', '7d4530', '985c42', 'b57c5e'], '#3c2418', 4)), .22)
    # Dry slate, stained where the water used to run, and the same slate wet.
    y, x = np.mgrid[:h, :w]
    n = noise(w, h, (3, 9), 21, 5); led = (y % 64) / 64
    slate = ramp(np.clip(.25 + n * .5 + .25 * (led < .12) - .25 * (led > .88), 0, 1), ['24262b', '42464c', '666a6e', '8e8a84', 'b8ae9c'])
    lime = np.clip(noise(w, h, (22, 1), 5, 4) * 1.7 - .8, 0, 1)[..., None]
    dry = slate * (1 - .5 * lime) + rgb('#b9ad92') * .5 * lime
    save('SQDRY', img(dry), .22)
    for f in range(4):
        s = np.roll(noise(w, h, (26, 3), 31, 5), f * 128, 0); q = np.roll(noise(w, h, (60, 5), 37, 4), f * 256 % 512, 0)
        t = np.clip(s * .75 + q * .55 - .12, 0, 1)
        a = ramp(t, ['0a2c3c', '1c6480', '4aa4bc', 'a6e0e6', 'ffffff'])
        a = np.where((led > .88)[..., None], a * .7 + 70, a)
        save(f'SQFAL{f + 1}', img(a), .15)
    save('SQBED', img(ramp(np.clip(noise(w, h, 8, 41, 5) * 1.2 - .1, 0, 1), ['1c1a14', '3a3626', '5e573e', '8a7f5c'])), .25)
    for f in range(4):
        t = 2 * np.pi * np.array([x / w, y / h]); r = np.random.default_rng(3); v = 0
        for _ in range(9):
            a, b = r.integers(-4, 5, 2); v = v + np.sin(a * t[0] + b * t[1] + r.random() * 6.28 + f * np.pi / 2 * (1 if _ % 2 else -1))
        v = np.abs(v) / 6
        save(f'SQWAT{f + 1}', img(ramp(np.clip(1 - v * 1.6, 0, 1) ** 2 * .8 + .12, ['06283a', '0e5a74', '2a98a8', 'a8f0e8'])), .15)
    # Escalator side, step face, glass rail and elevator.
    im = img(steel(512, 128, 3, .55)); d = ImageDraw.Draw(im)
    for q in range(8, 512, 16): d.line((q, 0, q, 128), fill='#2a2c30', width=6)
    raised(im, (0, 0, 512, 14), '#d8b43a', 3); save('SQSTEP', im, .15)
    im = grad(512, 512, .55, .3, ['0c1c20', '24484c', '5a8c8a', 'b8dcd0'], 4, .25); d = ImageDraw.Draw(im)
    for q in (60, 190, 330): d.line((q, 512, q + 150, 0), fill='#9cc4bc', width=12)
    raised(im, (0, 0, 512, 40), BRASS, 8); raised(im, (0, 480, 512, 512), '#5a5648', 6); raised(im, (0, 0, 14, 512), '#8a8270', 3); save('SQRAIL', im, .15)
    im = grad(512, 640, .7, .35, ['0c1c20', '24484c', '5a8c8a', 'd8f0e0'], 6, .2)
    for q in (0, 246, 492): raised(im, (q, 0, q + 20, 640), BRASS, 6)
    for q in (0, 310, 620): raised(im, (0, q, 512, q + 20), BRASS, 6)
    raised(im, (196, 372, 316, 540), '#e8e0c8', 6); d = ImageDraw.Draw(im); d.polygon([(256, 390), (290, 436), (222, 436)], fill=TEAL); d.polygon([(256, 520), (290, 474), (222, 474)], fill='#b3170f'); save('SQELEV', im, .15)
    # Theater: carpet and a pleated curtain wall.
    r = np.random.default_rng(12); im = img(rgb('#2c1030')[None, None] * (.8 + .4 * noise(w, h, 20, 6, 4))[..., None]); d = ImageDraw.Draw(im)
    for i in range(60):
        a, b = r.integers(0, 512, 2); c = ('#c4386a', '#2a9a98', '#e0a83a')[i % 3]
        for ox in (-512, 0, 512):
            for oy in (-512, 0, 512):
                if i % 2: d.arc((a + ox - 24, b + oy - 24, a + ox + 24, b + oy + 24), i * 40, i * 40 + 190, fill=c, width=7)
                else: d.polygon([(a + ox, b + oy - 12), (a + ox + 12, b + oy + 9), (a + ox - 12, b + oy + 9)], fill=c)
    save('SQCARP', im, .2)
    save('SQPLET', img(ramp(np.clip(.5 + .42 * np.sin(x / 512 * 2 * np.pi * 9 + .8 * np.sin(x / 512 * 4 * np.pi)) + (noise(w, h, 9, 3, 4) - .5) * .2, 0, 1), ['14060c', '3a0e1c', '6a1a2c', '9a2c3c'])), .2)

    im = img(np.zeros((256, 512, 3)) + rgb('#1a0a0c'))
    for i in range(4):
        raised(im, (i * 128 + 10, 6, i * 128 + 118, 236), '#9a1f2c', 14, 30); raised(im, (i * 128 + 26, 30, i * 128 + 102, 150), '#b52a38', 5, 20); raised(im, (i * 128 + 2, 120, i * 128 + 16, 256), '#2a2624', 4)
    save('SQSEAT', im, .2)


def panel(name, body, draw, w=128, h=128, smooth=.15):
    im = body if isinstance(body, Image.Image) else img(np.zeros((h * K, w * K, 3)) + rgb(body)); im = draw(im, ImageDraw.Draw(im)) or im; save(name, im, smooth)


def signs():
    def f(im, d): raised(im, (8, 8, 504, 504), '#1f4a8a', 10); raised(im, (248, 8, 264, 504), '#122c54', 4); raised(im, (40, 60, 472, 170), '#efe6d0', 6); text(im, 'MALL OFFICE', 256, 115, 62, '#1f4a8a', 400); raised(im, (300, 250, 372, 350), '#e0b03a', 8); d.ellipse((324, 278, 348, 302), fill=INK); d.rectangle((332, 296, 340, 330), fill=INK)
    panel('SQOFFC', '#1f4a8a', f)
    def f(im, d): raised(im, (8, 8, 504, 504), '#a01c1c', 10); raised(im, (248, 8, 264, 504), '#5a0c0c', 4); raised(im, (60, 60, 452, 180), '#17131c', 6); text(im, 'THEATRE 1', 256, 120, 66, '#ffe9b0', 370); raised(im, (300, 260, 372, 360), '#e0b03a', 8); d.ellipse((324, 288, 348, 312), fill=INK); d.rectangle((332, 306, 340, 340), fill=INK)
    panel('SQRDOR', '#a01c1c', f)
    def brk(on):
        def f(im, d):
            raised(im, (20, 10, 492, 502), '#5d6a66', 10); raised(im, (60, 40, 452, 120), '#f1e64a', 5); text(im, 'MALL POWER', 256, 82, 60, INK, 370)
            for i in range(8): raised(im, (76 + i % 2 * 190, 150 + i // 2 * 46, 236 + i % 2 * 190, 186 + i // 2 * 46), '#262a2a', 4); d.rectangle((90 + i % 2 * 190 + (70 if on else 0), 158 + i // 2 * 46, 150 + i % 2 * 190 + (70 if on else 0), 178 + i // 2 * 46), fill='#ff6a2a' if on else '#8a8f8c')
            raised(im, (206, 350, 306, 480), '#1c1f1f', 6); raised(im, (226, 360 if on else 410, 286, 420 if on else 470), '#c4231c', 8)
            d.ellipse((390, 400, 440, 450), fill='#4ade6a' if on else '#3a1210')
        return f
    panel('SQBRK0', '#3a4442', brk(0)); panel('SQBRK1', '#3a4442', brk(1))
    def f(im, d):
        for i in range(-8, 24): d.polygon([(i * 64, 0), (i * 64 + 32, 0), (i * 64 - 224, 256), (i * 64 - 256, 256)], fill=INK)
        raised(im, (90, 40, 934, 216), '#f4ecd6', 8); text(im, 'ESCALATOR CLOSED', 512, 106, 86, '#b3170f', 800); text(im, 'NO POWER.  TRY WALKING.  OH WAIT.', 512, 176, 36, INK, 800)
    panel('SQESCA', '#f1c22c', f, 256, 64)
    def f(im, d):
        raised(im, (10, 10, 502, 502), '#17443c', 10); text(im, 'DIRECTORY', 256, 60, 62, '#f4ecd6', 420); d.rectangle((40, 104, 472, 330), fill='#e8dfc8')
        for b, c in (((60, 190, 170, 240), '#c98a5a'), ((170, 130, 330, 310), '#5aa4a0'), ((330, 180, 450, 230), '#c98a5a'), ((225, 290, 275, 326), '#c98a5a'), ((215, 112, 285, 160), '#8a4a7c')): d.rectangle(b, fill=c, outline=INK, width=4)
        d.ellipse((238, 296, 262, 320), fill='#e02a1c')
        for i, s in enumerate(('YOU ARE HERE. NOBODY ELSE IS.', 'ROUND ONE  W     WARD  E UP', 'OFFICE  S     THEATRES  N UP')): text(im, s, 256, 366 + i * 44, 31, '#f4ecd6', 450)
    panel('SQDIRC', '#0e2a26', f)
    def scr(on):
        def f(im, d):
            if on:
                im.paste(grad(1024, 512, .95, .55, ['3a3a3a', '8a8a86', 'd6d4c8', 'fffdf0'], 3, .3), (0, 0)); text(im, 'PLEASE SILENCE', 512, 190, 100, '#1a1a1a', 900); text(im, 'YOUR SCREAMS', 512, 310, 120, '#8a120c', 900); r = np.random.default_rng(1)
                for _ in range(9): q = int(r.integers(1024)); d.line((q, 0, q + 4, 512), fill='#6a6a66', width=2)
            for b in ((0, 0, 1024, 22), (0, 490, 1024, 512), (0, 0, 22, 512), (1002, 0, 1024, 512)): d.rectangle(b, fill='#0c0a0c')
        return f
    panel('SQSCR0', grad(1024, 512, .5, .35, ['1a1a1c', '4a4a4c', '7a7a78', 'a8a8a0'], 3, .3), scr(0), 256); panel('SQSCR1', '#ffffff', scr(1), 256)
    def f(im, d): raised(im, (16, 60, 496, 496), '#1f7a3c', 12); im = neonword(im, 'EXIT', 256, 170, 150, '#ff5a3a'); raised(im, (186, 280, 326, 440), '#e8e0c8', 8); d = ImageDraw.Draw(im); d.polygon([(220, 310), (220, 410), (300, 360)], fill='#b3170f'); return im
    panel('SQEXIT', '#241c18', f)
    # Hidden panels: a crack in the dry slate, a mirror and a loose poster.
    base = Image.open(HERE / 'indexed' / 'hires' / 'SQDRY.png').convert('RGB')
    def f(im, d): d.line([(250, 20), (230, 120), (270, 210), (240, 330), (262, 500)], fill='#07080a', width=9); d.line([(270, 210), (350, 260)], fill='#07080a', width=6); d.line([(257, 22), (237, 122), (277, 212)], fill='#d8a83a', width=4)
    panel('SQHNTA', base.copy(), f)
    def f(im, d):
        im.paste(grad(420, 470, .8, .4, ['24343a', '5a7a80', 'a6c4c4', 'f0fbf4'], 5, .2), (46, 20)); raised(im, (30, 8, 482, 26), '#a08c70', 4); d.line([(300, 20), (270, 150), (340, 240), (300, 480)], fill='#101418', width=6); text(im, 'FITTING ROOMS', 256, 66, 44, '#5a2a18', 380)
    panel('SQHNTB', '#a08c70', f)
    def f(im, d): raised(im, (90, 30, 422, 480), '#17131c', 8); im = neonword(im, 'PIER', 256, 130, 110, '#4aa8ff'); im = neonword(im, 'PANIC', 256, 240, 110, '#ff7ad0'); text(im, 'OUT OF ORDER', 256, 340, 46, '#f1e64a', 300); text(im, '(IT ISN\'T)', 256, 390, 34, '#f1e64a', 300); return im
    panel('SQHNTC', '#2a2430', f)
    def f(im, d):
        for i in range(6): d.rectangle((i * 86, 0, i * 86 + 84, 512), fill=('#c4231c', '#1f5fb0', '#e0a83a', '#1f7a3c', '#6a2f5c', '#d8cdb4')[i])
        for y in range(0, 512, 64): raised(im, (0, y + 50, 512, y + 64), '#2a2018', 3)
        for y in range(0, 512, 64):
            for x in range(6, 512, 20): d.rectangle((x, y + 6, x + 14, y + 50), fill=('#17131c', '#e8dfc8', '#3a6a9a', '#9a3a3a')[(x // 20 + y // 64 * 3) % 4])
    panel('SQRECS', '#2a2018', f)


if __name__ == '__main__':
    stores(); anchors(); outside(); walls(); signs()
