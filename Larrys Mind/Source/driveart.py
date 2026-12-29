"""Textures for MAP19, the 53 Drive-In on Hicks Road in Palatine.

Painted at four times map size with bowlart.py's toolkit, so the late levels
share one light direction and grime. The place, its three screens, the
playground under the big screen, the Swap-O-Rama flea market and the dusk to
dawn horror marathons are real. The lettering, colors and films are invented.

Run it with: python -I driveart.py   (needs NumPy and Pillow)
"""
from pathlib import Path
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from surfaceart import noise, ramp, font, fit, rgb
from bowlart import (HIRES, K, STEEL, WALNUT, CREAM, img, arr, save, wood, steel, raised, shadow,
                     glow, neon, letters, seed_of, BASE)

SLATE = ['0d0f14', '272b33', '4b515c', '7a818d', 'aab1bb', 'dde2e8']
RED, TEAL, BUTTER, INK = '#c5281c', '#1f8d88', '#ffd25e', '#14141c'


def bulbs(im, spots, r=9, color='#ffb14a'):
    m = Image.new('L', im.size, 0)
    d = ImageDraw.Draw(m)
    for x, y in spots:
        d.ellipse((x - r, y - r, x + r, y + r), fill=255)
    im = glow(im, m, color, 22, 1.6)
    im.paste('#fff3c4', mask=m)
    return im


def stained(im, amount=.3, seed=1):
    """Rain streaks below the seams of anything that stands outside."""
    w, h = im.size
    n = noise(w, h, (30, 2), seed, 4)
    return img(arr(im) * (1 - amount * np.clip(n * 1.6 - .5, 0, 1))[..., None])


# --------------------------------------------------------------- screens
SW, SH = 320 * K, 160 * K


def seams(im, dark=.12):
    a = arr(im)
    y, x = np.mgrid[:SH, :SW]
    d = np.minimum(np.minimum(x % 160, 159 - x % 160), np.minimum(y % 160, 159 - y % 160))
    return img(a * (1 - dark * (d < 3))[..., None])


def border(im):
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, SW - 1, SH - 1), outline='#0a0a0d', width=18)
    return im


def screens():
    r = np.random.default_rng(53)
    yy, xx = np.mgrid[:SH, :SW]
    blank = ramp(.62 + (noise(SW, SH, 5, 3, 5) - .5) * .32 - .1 * yy / SH, SLATE) * np.array([1.02, 1, .95])
    im = stained(img(blank), .34, 9)
    d = ImageDraw.Draw(im)
    for _ in range(14):                      # patched panels, no two alike
        x, y = r.integers(0, 8) * 160, r.integers(0, 4) * 160
        t = int(r.integers(110, 175))
        d.rectangle((x + 4, y + 4, x + 155, y + 155), fill=(t, t + 2, t + 4))
    im = Image.blend(im, img(blank), .6)
    save('DISCR0', border(seams(im, .3)), .3)

    film = Image.open(HIRES / 'LM19B.png').convert('RGB')
    w, h = film.size
    film = film.crop((int(w * .055), int(h * .02), int(w * .945), int(h * .98))).resize((SW, SH), Image.Resampling.LANCZOS)
    film = img(arr(film) * 1.12 + 10)
    save('DISCR1', border(seams(film, .1)), .04)

    # Intermission at the flea market screen.
    ang = np.degrees(np.arctan2(SH * .56 - yy, xx - SW / 2))
    rays = np.where((np.floor(ang / 10).astype(int) % 2 == 0)[..., None], rgb('#d8432a'), rgb('#f0a03a'))
    im = img(rays * (1.1 - .35 * np.hypot(xx - SW / 2, yy - SH / 2)[..., None] / SW))
    im = letters(im, 'INTERMISSION', SW / 2, 104, 140, SW - 160, '#fff0c2', 9, False)
    d = ImageDraw.Draw(im)

    def limbs(x, y, s, col):
        for sx in (-1, 1):
            d.line([(x + sx * 40 * s, y), (x + sx * 88 * s, y - 34 * s), (x + sx * 104 * s, y - 82 * s)], fill=col, width=int(11 * s))
            d.ellipse((x + sx * 104 * s - 15 * s, y - 100 * s, x + sx * 104 * s + 15 * s, y - 70 * s), fill='#fffaf0')
            d.line([(x + sx * 22 * s, y + 110 * s), (x + sx * 34 * s, y + 170 * s)], fill=col, width=int(11 * s))
            d.ellipse((x + sx * 44 * s - 28 * s, y + 158 * s, x + sx * 44 * s + 28 * s, y + 184 * s), fill='#28131a')

    def face(x, y, s):
        for sx in (-1, 1):
            d.ellipse((x + sx * 17 * s - 12 * s, y - 17 * s, x + sx * 17 * s + 12 * s, y + 17 * s), fill='white')
            d.ellipse((x + sx * 15 * s - 6 * s, y - 6 * s, x + sx * 15 * s + 6 * s, y + 12 * s), fill='#111')
        d.chord((x - 27 * s, y + 8 * s, x + 27 * s, y + 50 * s), 0, 180, fill='#5a0f14')
    # Hot dog
    x, y = 330, 370
    limbs(x, y, 1, '#28131a')
    d.rounded_rectangle((x - 62, y - 118, x + 62, y + 118), 60, fill='#28131a')
    d.rounded_rectangle((x - 56, y - 112, x + 56, y + 112), 54, fill='#e3a24e')
    d.rounded_rectangle((x - 36, y - 150, x + 36, y + 140), 36, fill='#28131a')
    d.rounded_rectangle((x - 30, y - 144, x + 30, y + 134), 30, fill='#b63a20')
    d.line([(x + 14 * (-1) ** k, y - 116 + k * 22) for k in range(3)], fill='#ffd23c', width=10)
    d.line([(x + 14 * (-1) ** k, y + 60 + k * 16) for k in range(5)], fill='#ffd23c', width=10)
    face(x, y - 26, .9)
    # Popcorn
    x, y = 650, 380
    limbs(x, y, 1.05, '#28131a')
    for k in range(46):
        px, py = x + r.integers(-84, 85), y - 96 - r.integers(0, 54)
        d.ellipse((px - 22, py - 20, px + 22, py + 20), fill='#c99a45'); d.ellipse((px - 20, py - 20, px + 18, py + 14), fill='#fff1bd')
    d.polygon([(x - 104, y - 92), (x + 104, y - 92), (x + 76, y + 124), (x - 76, y + 124)], fill='#28131a')
    for k in range(7):
        a, b = -96 + k * 27.4, -96 + (k + 1) * 27.4
        d.polygon([(x + a, y - 86), (x + b, y - 86), (x + b * .73, y + 118), (x + a * .73, y + 118)], fill=('#c5281c', '#fff4e0')[k % 2])
    d.ellipse((x - 62, y - 58, x + 62, y + 66), fill='#fff4e0')
    face(x, y - 8, 1.1)
    # Pop
    x, y = 960, 380
    limbs(x, y, 1, '#28131a')
    d.line([(x + 6, y - 100), (x + 34, y - 176), (x + 74, y - 188)], fill='#28131a', width=20)
    d.line([(x + 6, y - 100), (x + 34, y - 176), (x + 74, y - 188)], fill='#fff4e0', width=11)
    d.polygon([(x - 82, y - 112), (x + 82, y - 112), (x + 58, y + 128), (x - 58, y + 128)], fill='#28131a')
    d.polygon([(x - 75, y - 84), (x + 75, y - 84), (x + 53, y + 122), (x - 53, y + 122)], fill=TEAL)
    d.rounded_rectangle((x - 90, y - 120, x + 90, y - 88), 12, fill='#fff4e0', outline='#28131a', width=6)
    face(x, y - 14, 1)
    im = letters(im, 'SHOW STARTS IN 10 MINUTES', SW / 2, SH - 58, 46, SW - 460, '#fff0c2', 5, False)
    save('DISCR2', border(seams(im, .08)), .05)

    # Film leader for the marathon screen. ANIMDEFS runs the count.
    for k, n in enumerate('4321'):
        base = ramp(.7 + (noise(SW, SH, 6, 40 + k, 4) - .5) * .16, SLATE) * np.array([1.05, 1, .86])
        a = np.degrees(np.arctan2(yy - SH / 2, xx - SW / 2)) + 90
        sweep = (a % 360) < 90 * k + 45
        im = img(np.where(sweep[..., None], base * .62, base))
        d = ImageDraw.Draw(im)
        d.line((SW / 2, 0, SW / 2, SH), fill=INK, width=6); d.line((0, SH / 2, SW, SH / 2), fill=INK, width=6)
        for q in (270, 232):
            d.ellipse((SW / 2 - q, SH / 2 - q, SW / 2 + q, SH / 2 + q), outline=INK, width=9)
        d.text((SW / 2, SH / 2 + 4), n, font=font(400), fill=INK, anchor='mm')
        for t, x in (('DUSK TO DAWN', 210), ('5 BIG FRIGHTS', SW - 210)):
            d.text((x, SH / 2 - 60), t, font=fit(t, 64, 330), fill='#8f1712', anchor='mm')
        for _ in range(5):
            x = int(r.integers(20, SW - 20))
            d.line((x, 0, x + int(r.integers(-9, 9)), SH), fill='#3b3d42', width=int(r.integers(1, 4)))
        save('DISCR3' if k == 0 else 'DISC3' + 'ABC'[k - 1], border(seams(im, .08)), .06)


def tower():
    """The screen's painted corrugated skin and its steel frame."""
    w, h = 128 * K, 128 * K
    yy, xx = np.mgrid[:h, :w]
    f = .55 + .22 * np.cos(xx / 32 * 2 * np.pi) + (noise(w, h, 5, 8, 5) - .5) * .3
    im = stained(img(ramp(f, ['0f1418', '26353a', '476067', '7c959a', 'b6c6c6'])), .5, 4)
    for y in (0, 250):
        raised(im, (0, y, w, y + 34), '#6a4330', 7)
        d = ImageDraw.Draw(im)
        for x in range(32, w, 64):
            d.ellipse((x - 6, y + 11, x + 6, y + 23), fill='#c69a78'); d.ellipse((x - 4, y + 14, x + 7, y + 25), fill='#2a1710')
    save('DITWR', im, .4)


# ---------------------------------------------------------------- signs
def marquee():
    """The roof sign: gold 53 over a white letter board with yellow wings.

    Laid out after the real entrance. Everything around it is see-through."""
    w, h = 448 * K, 252 * K
    im = Image.new('RGB', (w, h), '#000000')
    keep = Image.new('L', (w, h), 0)
    m = ImageDraw.Draw(keep)
    top, low = 344, h - 60
    for x in range(330, w - 300, 190):                       # stand-off posts
        raised(im, (x, low - 8, x + 24, h), '#4a4f58', 5)
        m.rectangle((x, low - 8, x + 23, h), fill=255)
    for flip in (False, True):
        pts = [(40, top - 34), (330, top - 34), (330, low + 10), (150, low + 10)]
        if flip:
            pts = [(w - x, y) for x, y in pts]
        wing = img(ramp(.45 + .4 * np.linspace(1, 0, h)[:, None] * np.ones((1, w)) + (noise(w, h, 5, 31, 4) - .5) * .25,
                        ['5a3a06', 'a8740e', 'e8a91f', 'ffd25e', 'fff0b0']))
        q = Image.new('L', (w, h), 0)
        ImageDraw.Draw(q).polygon(pts, fill=255)
        im.paste(wing, mask=q)
        ImageDraw.Draw(im).line(pts + pts[:1], fill='#5a3a06', width=8)
        m.polygon(pts, fill=255)
    raised(im, (196, top, w - 196, low), '#f4f0e2', 12, 4)
    m.rectangle((196, top, w - 197, low - 1), fill=255)
    d = ImageDraw.Draw(im)
    for y in range(top + 148, low, 144):
        d.line((212, y, w - 212, y), fill='#c4bda6', width=4)
    for i, (n, t) in enumerate((('1', 'TENTACLES OVER PALATINE'), ('2', 'LETS ALL EAT'),
                                ('3', 'DUSK TO DAWN  5 FRIGHTS'), ('', 'SUNDAY SWAP-O-RAMA'))):
        y = top + 78 + i * 144
        d.text((244, y), n, font=font(136), fill=INK, anchor='lm')
        x, f = 370 if n else 250, fit(t, 104, w - 640)
        for ch in t:                          # letters slid in by hand
            d.text((x, y + (seed_of(ch + str(x)) % 9 - 4)), ch, font=f, fill='#a31b14' if not n else INK, anchor='lm')
            x += d.textlength(ch, font=f) + 5
    for x, t in ((w / 2 - 150, '5'), (w / 2 + 150, '3')):      # open gold numerals
        q = Image.new('L', (w, h), 0)
        ImageDraw.Draw(q).text((x, 166), t, font=font(330), fill=255, anchor='mm')
        m.bitmap((0, 0), q, fill=255)
        im.paste('#c98a14', mask=q)
        im.paste('#ffd25e', mask=q.filter(ImageFilter.MinFilter(9)))
        im.paste('#fff6d8', mask=q.filter(ImageFilter.MinFilter(25)))
    for x in (w // 2 - 160, w // 2 + 136):
        raised(im, (x, 290, x + 24, top + 10), '#8a5a12', 5); m.rectangle((x, 290, x + 23, top + 10), fill=255)
    im = img(arr(im) * (1 - .1 * noise(w, h, 7, 12, 4))[..., None])
    out = im.convert('RGBA'); out.putalpha(keep)
    out.save(HIRES / 'DIPYLN.png', optimize=True)
    small = out.resize((w // K, h // K), Image.Resampling.LANCZOS)
    small.putalpha(small.getchannel('A').point(lambda v: 255 * (v > 127)))
    small.save(BASE / 'DIPYLN.png', optimize=True)


def office():
    """The red gatehouse beside the lanes: white doors and a window band."""
    w, h = 320 * K, 112 * K
    im = img(ramp(.55 + (noise(w, h, 5, 27, 4) - .5) * .3, ['2a0705', '6a130d', 'a92519', 'd24a30', 'f08a62']))
    for x in range(0, w, 128):
        ImageDraw.Draw(im).line((x, 60, x, h), fill='#5a100b', width=5)
    im = stained(im, .4, 3)
    raised(im, (0, 0, w, 56), '#ddd6c2', 9)
    for x in (60, 760):
        raised(im, (x, 100, x + 440, 270), '#c9ced6', 9)
        im.paste(img(ramp(np.linspace(.9, .35, 142)[:, None] * np.ones((1, 412)), ['3a1c0c', '8c5320', 'dc9f4c', 'fff0be'])), (x + 14, 114))
        for k in (140, 280):
            raised(im, (x + k, 110, x + k + 10, 262), '#8d949f', 3)
    for x in (540, 640):
        raised(im, (x, 110, x + 88, h), '#ece7d8', 8)
        ImageDraw.Draw(im).ellipse((x + 64, 280, x + 78, 294), fill='#c9942c')
    raised(im, (0, h - 20, w, h), '#3a3a3e', 5)
    save('DIOFFC', im, .22)


def booth():
    """Ticket booth, the same on all four sides."""
    w, h = 192 * K, 128 * K
    im = img(ramp(.55 + (noise(w, h, 5, 17, 4) - .5) * .3, ['2a0705', '6a130d', 'a92519', 'd24a30', 'f08a62']))
    im = stained(im, .4, 3)
    raised(im, (0, 0, w, 104), '#143c40', 12)
    im = letters(im, 'TICKETS', w / 2, 53, 80, 420, '#fff0c8', 6)
    raised(im, (44, 124, w - 44, 330), '#b9bfc8', 10)
    light = ramp(np.linspace(.95, .4, 170)[:, None] * np.ones((1, w - 120)) + (noise(w - 120, 170, 4, 2, 3) - .5) * .2,
                 ['3a1c0c', '8c5320', 'dc9f4c', 'fff0be'])
    im.paste(img(light), (60, 142))
    d = ImageDraw.Draw(im)
    for x in (150, 560):                      # rolls of tickets and a till
        for q, c in ((40, '#7e1b14'), (34, '#e9803a'), (12, '#40150c')):
            d.ellipse((x - q, 268 - q, x + q, 268 + q), fill=c)
    raised(im, (300, 224, 440, 312), '#2b3038', 8, 6)
    d.rectangle((318, 236, 422, 258), fill='#73f0a0')
    d.text((w / 2, 180), 'CARLOAD  5.00', font=fit('CARLOAD  5.00', 46, 300), fill='#6a1710', anchor='mm')
    for x in (60, w // 2 - 4, w - 68):
        raised(im, (x, 140, x + 8, 314), '#8d949f', 2)
    raised(im, (24, 326, w - 24, 356), '#d8dde4', 6)
    d.polygon([(620, 142), (680, 142), (560, 312), (500, 312)], fill=None)
    for x in range(-100, w, 120):
        d.polygon([(x, h), (x + 60, h), (x + 100, h - 44), (x + 40, h - 44)], fill='#e6b02c')
    im = bulbs(im, [(x, 104) for x in range(32, w, 64)], 8)
    save('DIBOOT', im, .2)


def snack_sign():
    w, h = 512 * K, 80 * K
    im = img(steel(w, h, 7, .22))
    raised(im, (0, 0, w, h), '#0f3b3f', 14)
    raised(im, (30, 30, w - 30, h - 30), '#0a1c22', 8)
    im = letters(im, 'SNACK BAR', w / 2, h / 2 + 4, 190, 1000, BUTTER, 11)
    for sx in (-1, 1):
        cx = w / 2 + sx * 760
        im = neon(im, lambda d, f, t: d.rounded_rectangle((cx - 130, 118, cx + 130, 204), 42, outline=f, width=t), '#ff5a36', 11)
        im = neon(im, lambda d, f, t: d.line([(cx - 90 + 26 * k, 146 + 30 * (k % 2)) for k in range(8)], fill=f, width=t), '#ffd23c', 9)
    im = bulbs(im, [(x, y) for x in range(40, w, 80) for y in (16, h - 16)])
    save('DISNAK', im, .14)


def swap_sign():
    w, h = 256 * K, 144 * K
    im = img(wood(w, h, 14, WALNUT, 96))
    raised(im, (10, 10, w - 10, 330), '#e8d9a8', 10)
    im = letters(im, 'SWAP-O-RAMA', w / 2, 96, 130, w - 90, '#c5281c', 7, False)
    d = ImageDraw.Draw(im)
    for i, t in enumerate(('SUNDAYS 7 AM', 'BUY  SELL  TRADE  NO REFUNDS')):
        d.text((w / 2, 194 + i * 74), t, font=fit(t, 70 - 14 * i, w - 120), fill='#21303a', anchor='mm')
    im.paste(img(np.zeros((h - 340, w, 3)) + rgb('#0b0d10')), (0, 340))
    for x in (90, w - 130):
        raised(im, (x, 330, x + 40, h), '#7c5636', 8)
    im.paste(img(wood(w, h - 340, 15, WALNUT, 64) * .8), (0, 340))
    for x in (90, w - 130):
        raised(im, (x, 330, x + 40, h), '#7c5636', 8)
    save('DISWAP', im, .25)


def gate():
    """Chain link and pipe between the lots, with a tin sign wired on."""
    w, h = 256 * K, 104 * K
    yy, xx = np.mgrid[:h, :w]
    back = img(ramp(.2 + yy / h * .25 + noise(w, h, 6, 6, 4) * .25, ['07080c', '141a20', '27303a', '3f4a52']))
    mesh = np.minimum(np.abs((xx + yy) % 44 - 22), np.abs((xx - yy) % 44 - 22))
    im = img(np.where((mesh < 3)[..., None], rgb('#9aa6ad'), np.where((mesh < 5)[..., None], arr(back) * .4, arr(back))))
    for b in ((0, 0, w, 26), (0, h - 26, w, h), (0, 0, 26, h), (w - 26, 0, w, h), (w // 2 - 15, 0, w // 2 + 15, h)):
        raised(im, b, '#9aa3ab', 7, 8)
    shadow(im, (250, 96, w - 250, 324), 8)
    raised(im, (250, 90, w - 250, 324), '#e6b02c', 9, 8)
    im = letters(im, 'LOT CLOSED', w / 2, 164, 92, 470, INK, 1, False)
    ImageDraw.Draw(im).text((w / 2, 262), 'UNTIL THE PICTURE STARTS', font=fit('UNTIL THE PICTURE STARTS', 44, 460), fill='#8f1712', anchor='mm')
    save('DIGATE', im, .35)


# ----------------------------------------------------- doors and fittings
def restrooms():
    for name, text, col in (('DIMEN', 'MEN', '#1d5a86'), ('DIWOM', 'WOMEN', '#8c2f58')):
        w, h = 128 * K, 128 * K
        im = img(ramp(.5 + (noise(w, h, 6, seed_of(name), 5) - .5) * .4, ['10151a', '2b3a42', '51666e', '86999c']))
        raised(im, (0, 0, w, h), col, 16)
        raised(im, (50, 40, w - 50, 210), '#efe6cc', 10, 12)
        im = letters(im, text, w / 2, 124, 120, 340, INK, 3, False)
        raised(im, (50, h - 110, w - 50, h - 24), '#a6adb5', 9)
        raised(im, (w - 100, 246, w - 62, 372), '#d9dde2', 7, 8)
        raised(im, (70, 240, w - 140, 330), '#ded9c4', 6)
        d = ImageDraw.Draw(im)
        d.text((221, 285), 'LINE FORMS HERE', font=fit('LINE FORMS HERE', 44, 270), fill='#8f1712', anchor='mm')
        save(name, stained(im, .35, 2), .35)


def key_door():
    w, h = 128 * K, 128 * K
    im = img(steel(w, h, 19, .38))
    raised(im, (8, 8, w - 8, h), '#4c5766', 14)
    raised(im, (46, 60, w - 46, 236), '#123a86', 12, 14)
    im = letters(im, 'PROJECTION', w / 2, 120, 78, 370, '#bfe0ff', 5)
    ImageDraw.Draw(im).text((w / 2, 194), 'BLUE KEY', font=font(46), fill='#ffffff', anchor='mm')
    raised(im, (w - 122, 300, w - 72, 410), '#2d7df0', 8, 8)
    d = ImageDraw.Draw(im)
    d.ellipse((w - 107, 328, w - 87, 348), fill='#02060d'); d.rectangle((w - 101, 342, w - 93, 374), fill='#02060d')
    raised(im, (46, 290, w - 150, h - 40), '#3f4957', 9)
    save('DIBLUE', im, .3)


def counter():
    """Glass candy case along the snack counter."""
    w, h = 128 * K, 48 * K
    im = img(steel(w, h, 23, .55))
    im.paste(img(ramp(np.linspace(.9, .45, 118)[:, None] * np.ones((1, w - 32)), ['3a1c0c', '9a5a24', 'f0bb62', 'fff2c8'])), (16, 18))
    r = np.random.default_rng(6)
    d = ImageDraw.Draw(im)
    for y in (66, 124):
        x = 24
        while x < w - 60:
            q = int(r.integers(30, 54)); t = int(r.integers(24, 40))
            raised(im, (x, y - t, x + q, y), ('#c5281c', '#7a2f8a', '#1f7ac0', '#e8a91f', '#2c8f4a', '#f0e6cc')[r.integers(6)], 4, 3)
            d.line((x + 6, y - t / 2, x + q - 6, y - t / 2), fill='#fff6dc', width=5)
            x += q + 5
        raised(im, (16, y, w - 16, y + 8), '#d8dde4', 3)
    d.polygon([(90, 18), (130, 18), (70, 134), (30, 134)], fill='#ffe9b4')
    raised(im, (0, 0, w, 16), '#e6ebf0', 5)
    raised(im, (0, 140, w, h), TEAL, 8)
    save('DICNTR', im, .2)


def menu():
    """The wall behind the counter: lit menu, popper, pizza oven, pop."""
    w, h = 384 * K, 160 * K
    yy, xx = np.mgrid[:h, :w]
    tile = np.minimum(np.minimum(xx % 64, 63 - xx % 64), np.minimum(yy % 64, 63 - yy % 64))
    im = img(ramp(.66 + (noise(w, h, 6, 3, 4) - .5) * .25, ['3a342a', '7c725c', 'b8ab8a', 'e6dcbc']) * np.where(tile < 3, .55, 1)[..., None])
    raised(im, (20, 16, w - 20, 246), '#13161e', 12, 8)
    for i, (t, rows) in enumerate((('HOT STUFF', ('HOT DOG      1.25', 'PIZZA SLICE  1.50', 'NACHOS       1.75')),
                                   ('POPCORN', ('SMALL         .75', 'LARGE        1.50', 'BUTTER?       YES')),
                                   ('COLD STUFF', ('POP           .60', 'SLUSH         .90', 'CANDY         .50')))):
        x0 = 44 + i * 494
        raised(im, (x0, 34, x0 + 460, 228), '#fff2cc', 7, 6)
        d = ImageDraw.Draw(im)
        d.rectangle((x0 + 8, 42, x0 + 452, 90), fill=('#c5281c', '#d98a1c', '#1f7a8d')[i])
        d.text((x0 + 230, 66), t, font=font(42), fill='#fff8e4', anchor='mm')
        for j, q in enumerate(rows):
            a, b = q.rsplit(' ', 1)
            d.text((x0 + 24, 118 + j * 38), a.strip(), font=font(32), fill=INK, anchor='lm')
            d.text((x0 + 436, 118 + j * 38), b, font=font(32), fill='#a31b14', anchor='rm')
    raised(im, (0, 470, w, 500), '#d8dde4', 7); raised(im, (0, 500, w, h), '#175a5c', 10)
    # Popper
    raised(im, (70, 266, 400, 472), '#b3271d', 11, 8)
    im.paste(img(ramp(np.linspace(1, .5, 140)[:, None] * np.ones((1, 280)), ['5a2a0a', 'c47e28', 'ffd978', 'fff6d0'])), (95, 304))
    d = ImageDraw.Draw(im)
    r = np.random.default_rng(15)
    for _ in range(420):
        x, y = r.integers(96, 372), 442 - abs(r.normal(0, 26))
        d.ellipse((x - 9, y - 8, x + 9, y + 8), fill='#b9822e'); d.ellipse((x - 8, y - 9, x + 7, y + 5), fill='#fff0b4')
    raised(im, (190, 304, 280, 352), '#c9ced6', 7, 8)
    d.text((235, 286), 'POPCORN', font=font(34), fill='#fff0c8', anchor='mm')
    # Oven and roller grill
    raised(im, (470, 280, 840, 472), '#8d949e', 12, 6)
    im.paste(img(ramp(noise(290, 84, (9, 2), 3, 4), ['1a0603', '7a1d08', 'ee7a1c', 'ffe08a'])), (510, 318))
    raised(im, (510, 418, 800, 434), '#e6ebf0', 5, 6)
    raised(im, (890, 380, 1160, 472), '#9aa1ab', 9, 6)
    for k in range(5):
        d.rounded_rectangle((910, 326 + k * 14, 1140, 340 + k * 14), 7, fill=('#a83a1e', '#c9562c')[k % 2])
    d.rectangle((900, 312, 906, 384), fill='#dfe4ea'); d.rectangle((1144, 312, 1150, 384), fill='#dfe4ea')
    # Pop fountain
    raised(im, (1210, 276, 1480, 472), '#1f7a8d', 12, 10)
    for k, c in enumerate(('#c5281c', '#e8a91f', '#2c8f4a', '#5a2a7a')):
        raised(im, (1230 + k * 60, 296, 1280 + k * 60, 350), c, 5, 6)
        raised(im, (1246 + k * 60, 356, 1264 + k * 60, 392), '#d8dde4', 4)
    raised(im, (1226, 440, 1464, 458), '#2b3038', 4)
    save('DIMENU', im, .14)


def reels():
    w, h = 128 * K, 128 * K
    im = img(steel(w, h, 29, .18))
    r = np.random.default_rng(16)
    for j in range(4):
        y = j * 128
        x = 14
        while x < w - 80:
            if r.random() < .5:
                for q, c in ((50, '#6d747e'), (44, '#aab1ba'), (14, '#20232a')):
                    ImageDraw.Draw(im).ellipse((x + 52 - q, y + 58 - q, x + 52 + q, y + 58 + q), fill=c)
                for k in range(3):
                    a = k * 2.09 + j
                    px, py = x + 52 + 26 * np.cos(a), y + 58 + 26 * np.sin(a)
                    ImageDraw.Draw(im).ellipse((px - 11, py - 11, px + 11, py + 11), fill='#20232a')
                x += 110
            else:
                n = int(r.integers(2, 5))
                for k in range(n):
                    raised(im, (x, y + 88 - k * 21, x + 104, y + 107 - k * 21), ('#8d949e', '#7a3226', '#4d6470')[r.integers(3)], 4, 5)
                    ImageDraw.Draw(im).rectangle((x + 26, y + 92 - k * 21, x + 78, y + 102 - k * 21), fill='#efe6cc')
                x += 118
        raised(im, (0, y + 108, w, y + 126), '#59606b', 5)
    save('DIREEL', im, .3)


def hint():
    """The poster frame that is not screwed down: LOST LARRY."""
    im = Image.open(HIRES / 'HCFILM.png').convert('RGB').resize((192 * K, 128 * K), Image.Resampling.LANCZOS)
    im = im.crop((60, 0, 60 + 330, 512)).resize((128 * K, 128 * K), Image.Resampling.LANCZOS)
    a = arr(im) * np.array([1.0, .93, .72])
    a[:, :7] *= .3; a[:, -7:] *= .3
    im = img(a)
    raised(im, (w := 190, 300, w + 130, 340), '#ffe7a0', 5, 4)
    ImageDraw.Draw(im).text((w + 65, 320), 'STAFF', font=font(28), fill=INK, anchor='mm')
    save('DIHINT', im, .1)


# --------------------------------------------------------------- the lots
def pole():
    """Speaker post: two cast speakers hung on a junction box."""
    w, h = 24 * K, 56 * K
    im = img(ramp(.35 + (noise(w, h, 4, 12, 4) - .5) * .4, ['14161b', '30353d', '5d646e', '969ea8']))
    for x in (2, 50):
        raised(im, (x, 14, x + 44, 92), '#aeb6bf', 6, 8)
        d = ImageDraw.Draw(im)
        for y in range(28, 70, 8):
            d.line((x + 9, y, x + 35, y), fill='#22262d', width=4)
        d.ellipse((x + 16, 74, x + 28, 86), fill='#c5281c')
    raised(im, (20, 96, 76, 122), '#d6a62c', 5, 4)
    raised(im, (0, h - 34, w, h), '#d6a62c', 5)
    save('DIPOLE', im, .4)


def table():
    """Flea market table: goods heaped over a printed cloth."""
    w, h = 160 * K, 48 * K
    yy, xx = np.mgrid[:h, :w]
    chk = ((xx // 32 + yy // 32) % 2)
    im = img(np.where(chk[..., None], rgb('#c23a2c'), rgb('#eadfc4')) * (.62 + .3 * np.sin(xx / 37.) ** 2 * (yy / h) + .25 * (1 - yy / h))[..., None])
    im.paste('#0c0a0c', (0, 0, w, 92))
    r = np.random.default_rng(18)
    d = ImageDraw.Draw(im)
    x = 4
    while x < w - 40:
        kind = r.integers(5)
        if kind == 0:                         # records in a crate
            for k in range(9):
                raised(im, (x + k * 9, 14 + k % 3 * 4, x + 8 + k * 9, 88), ('#c5281c', '#1f7a8d', '#e8a91f', '#4a2a78', '#ded6c0')[r.integers(5)], 2)
            raised(im, (x - 2, 58, x + 84, 94), '#8a5a2e', 5); x += 92
        elif kind == 1:                       # television
            raised(im, (x, 8, x + 104, 92), '#6d4426', 7, 8)
            im.paste(img(ramp(noise(66, 56, 3, x, 3), ['0a1418', '1d3a42', '5f8c8e', 'c0dcd4'])), (x + 10, 20))
            for y in (30, 52):
                d.ellipse((x + 82, y, x + 96, y + 14), fill='#d8b46a')
            x += 110
        elif kind == 2:                       # lamp
            c = ('#e8a91f', '#d8d0b8', '#c5562c')[r.integers(3)]
            d.polygon([(x + 14, 6), (x + 42, 6), (x + 56, 46), (x, 46)], fill=c); d.rectangle((x + 24, 46, x + 32, 70), fill='#8a6a2c')
            d.ellipse((x + 12, 62, x + 44, 94), fill='#1f7a8d'); x += 60
        elif kind == 3:                       # tapes
            for j in range(4):
                for k in range(3):
                    raised(im, (x + k * 34, 14 + j * 20, x + 32 + k * 34, 32 + j * 20), ('#15171c', '#23262e', '#b3271d', '#e6dec8')[r.integers(4)], 2)
            x += 106
        else:                                 # tools
            raised(im, (x, 48, x + 90, 92), '#a3231a', 6, 4); d.arc((x + 22, 26, x + 68, 70), 180, 360, fill='#c9ced6', width=8); x += 96
    raised(im, (0, 90, w, 104), '#f0e6cc', 4)
    save('DIFLEA', im, .25)


def vans():
    """The brown parcel trucks that took over the lot after the last show."""
    for name, w in (('DIVAN', 288 * K), ('DIVANB', 112 * K)):
        h = 112 * K
        yy = np.linspace(0, 1, h)[:, None] * np.ones((1, w))
        im = img(ramp(.7 - yy * .42 + (noise(w, h, 5, seed_of(name), 4) - .5) * .12, ['120a06', '321a0d', '5c3318', '8a552c', 'c08a56']))
        raised(im, (0, 0, w, 40), '#c9b79a', 8)
        d = ImageDraw.Draw(im)
        if name == 'DIVAN':
            for x in range(230, w - 40, 104):
                d.line((x, 48, x, 340), fill='#2a140a', width=5); d.line((x + 5, 48, x + 5, 340), fill='#a06a3c', width=3)
            raised(im, (330, 110, 960, 250), '#4a2611', 9, 8)
            im = letters(im, 'TOMORROW PARCEL', 645, 180, 90, 570, '#ffc24a', 4, False)
            raised(im, (40, 70, 200, 206), '#0d141c', 8, 10)
            ImageDraw.Draw(im).polygon([(70, 82), (120, 82), (84, 194), (52, 194)], fill='#4b6272')
            raised(im, (44, 226, 200, 372), '#5c3318', 8)
            for cx in (190, w - 230):
                d = ImageDraw.Draw(im)
                d.ellipse((cx - 92, 280, cx + 92, 464), fill='#070607')
                for q, c in ((78, '#1b1b1e'), (44, '#a89a80'), (32, '#5c4630'), (12, '#c9b79a')):
                    d.ellipse((cx - q, 372 - q, cx + q, 372 + q), fill=c)
        else:
            for x in (24, w // 2 + 4):
                raised(im, (x, 60, x + w // 2 - 28, 372), '#64391c', 10)
                raised(im, (x + 24, 84, x + w // 2 - 52, 176), '#0d141c', 6, 8)
            raised(im, (w // 2 - 34, 236, w // 2 + 34, 258), '#d8dde4', 5, 5)
            for x in (28, w - 72):
                raised(im, (x, 382, x + 44, 412), '#ff3a24', 5, 5)
            raised(im, (0, 418, w, h), '#24221f', 8)
        save(name, im, .3)


def merry():
    w, h = 128 * K, 24 * K
    im = Image.new('RGB', (w, h))
    for i in range(4):
        raised(im, (i * 128, 0, i * 128 + 128, h), ('#b3271d', '#d99a22', '#1f7a8d', '#3b7a34')[i], 9)
    save('DIMGR', stained(im, .5, 3), .45)


if __name__ == '__main__':
    screens(); tower(); marquee(); office(); booth(); snack_sign(); swap_sign(); gate(); restrooms(); key_door()
    counter(); menu(); reels(); hint(); pole(); table(); vans(); merry()
