"""Textures and sprites for MAP12, the industrial park east of Busse Road.

Elk Grove Village grew up around Centex Industrial Park, and a pinball factory
works there today. The map is a night shift in that factory: truck docks, a
rail spur, the cabinet shop, the assembly line and one enormous prototype.
Every machine, playfield and backglass is invented for the game. Company names
are plain lettering, never a copied logo. Uses bowlart.py's toolkit at 4x.

Run it with: python -I worksart.py   (needs NumPy and Pillow)
"""
from pathlib import Path
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from surfaceart import noise, ramp, font, fit, rgb
from bowlart import HIRES, K, MAPLE, WALNUT, img, arr, save, wood, steel, raised, neon, letters, glow, shadow
from houseart import bricks, grad

CONC = ['161616', '3c3a36', '64605a', '8c867c', 'b4ad9f', 'd8d2c2']
YEL, RED, BLUE, INK, PALE = '#f2b81c', '#c5281c', '#1f55b8', '#15161a', '#f0ead8'
BUFF = ('2a241c', '5a4e3c', '8a7a5e', 'b4a282', 'd8c8a6')


def rivets(im, pts, r=6):
    d = ImageDraw.Draw(im)
    for x, y in pts:
        d.ellipse((x - r, y - r, x + r, y + r), fill='#22252a'); d.ellipse((x - r + 1, y - r, x + r - 3, y + r - 4), fill='#aeb6bf')


def hazard(im, box, step=48):
    x0, y0, x1, y1 = map(int, box)
    t = Image.new('RGB', (x1 - x0, y1 - y0), YEL); d = ImageDraw.Draw(t)
    h = y1 - y0
    for x in range(-h, x1 - x0 + h, step * 2):
        d.polygon([(x, h), (x + step, h), (x + step + h, 0), (x + h, 0)], fill=INK)
    im.paste(t, (x0, y0))


def text(im, words, x, y, size, color, width=9999, anchor='mm'):
    ImageDraw.Draw(im).text((x, y), words, font=fit(words, size, width), fill=color, anchor=anchor)


# ------------------------------------------------------- outside
def precast(w, h, seed):
    """Tilt-up concrete panels with a ribbed band, the look of the whole park."""
    a = ramp(.52 + (noise(w, h, 7, seed, 5) - .5) * .4, CONC)
    x = np.arange(w)[None, :]
    rib = np.where((x // 16) % 2, .78, 1.06)
    a[h * 5 // 8:h * 7 // 8] *= np.broadcast_to(rib, (h * 7 // 8 - h * 5 // 8, w))[..., None]
    im = img(a); d = ImageDraw.Draw(im)
    for q in range(0, w, 512):
        d.rectangle((q, 0, q + 7, h), fill='#2a2824'); d.line((q + 9, 0, q + 9, h), fill='#c8c0b0', width=3)
    for y in (h * 5 // 8, h * 7 // 8):
        d.line((0, y, w, y), fill='#37342e', width=6); d.line((0, y + 6, w, y + 6), fill='#c8c0b0', width=2)
    return im


def outside():
    save('IPWALL', precast(512, 512, 4), .4)
    # Office front: buff brick, a ribbon window and the name in plain letters.
    w, h = 384 * K, 160 * K
    im = img(bricks(w, h, 5, 72, 26, BUFF))
    raised(im, (0, 0, w, 190), '#2b2f38', 10)
    im = letters(im, 'STERN PINBALL', w / 2, 98, 150, w - 180, '#ff5a38', 10)
    raised(im, (60, 226, w - 60, 520), '#9aa2ac', 9)
    for i in range(6):
        x = 78 + i * 231
        g = grad(214, 260, .85, .35, ['1c2a34', '4c7078', 'a8c4b4', 'f6f0d0'], i + 3, .3); d = ImageDraw.Draw(g)
        if i in (1, 2, 4):                      # games lit up in the lobby
            for k in range(2):
                q = 22 + k * 94
                raised(g, (q, 70, q + 78, 146), ('#c5281c', '#5a2c9c', '#1f55b8')[(i + k) % 3], 6)
                d.ellipse((q + 18, 84, q + 60, 128), fill=('#ffe07a', '#7affd0')[k])
                raised(g, (q + 4, 150, q + 74, 196), '#15161a', 5); d.rectangle((q + 8, 196, q + 14, 260), fill='#15161a'); d.rectangle((q + 64, 196, q + 70, 260), fill='#15161a')
        elif i == 5:
            for y in range(0, 260, 16): d.line((0, y, 214, y), fill='#d8dcd0', width=7)
        im.paste(g, (x, 243))
    d = ImageDraw.Draw(im)
    r = np.random.default_rng(2)
    for x in range(0, w, 26):
        q = int(r.integers(30, 74)); d.ellipse((x - 26, h - q, x + 40, h + 50), fill=('#1c3418', '#2c4a22', '#3d5e2c')[int(r.integers(3))])
    save('IPFRNT', im, .22)
    # Truck dock: overhead door, bumpers, number and the red and green light.
    for name, n in (('IPDOKA', '12'), ('IPDOKB', '13')):
        w, h = 192 * K, 176 * K
        im = precast(w, h, 9 + int(n))
        raised(im, (84, 96, w - 84, h - 60), '#17181c', 12)
        for i in range(7):
            y = 120 + i * 72
            if y + 66 < h - 50: raised(im, (108, y, w - 108, y + 66), '#8d949e', 6, sheen=.2)
        raised(im, (300, 200, 468, 246), '#26343c', 5)
        for x in (84, w - 148): raised(im, (x, h - 118, x + 64, h - 12), '#15161a', 8)
        hazard(im, (0, h - 24, w, h))
        raised(im, (w / 2 - 74, 8, w / 2 + 74, 90), YEL, 7, 8); text(im, n, w / 2, 50, 84, INK)
        for k, c in enumerate(('#ff3a28', '#1c4a24')):
            raised(im, (12, 130 + k * 58, 66, 182 + k * 58), '#22252a', 5, 6); ImageDraw.Draw(im).ellipse((20, 137 + k * 58, 58, 175 + k * 58), fill=c)
        save(name, im, .34)
    # Low roofs, dock lights and a jet on final for the airport next door.
    w, h = 768 * K, 128 * K
    im = grad(w, h, .25, 1, ['7a1c30', 'b8342c', 'e85c26', 'ff9434'], 7, .3); d = ImageDraw.Draw(im); r = np.random.default_rng(12)
    px = 0
    signs = iter(('COLD STORAGE', 'PAPER & BOX', 'TOOL & DIE', 'AIR FREIGHT', 'PLATING', 'SCREW CO.', 'PRINTING'))
    k = 0
    while px < w:
        bw = int(r.integers(330, 520)); q = int(r.integers(150, 235)); bw = min(bw, w - px)
        im.paste(precast(bw, q, 30 + k).point(lambda v: int(v * .4)), (px, h - 70 - q)); d = ImageDraw.Draw(im)
        for x in range(px + 40, px + bw - 60, 96):
            raised(im, (x, h - 170, x + 62, h - 70), ('#23262c', '#b89a5a')[r.random() < .34], 5)
            d.ellipse((x + 22, h - 192, x + 40, h - 178), fill='#ffe6a0')
        t = next(signs, None)
        if t and bw > 300: text(im, t, px + bw / 2, h - 70 - q + 34, 44, ('#ffd27a', '#8fd0ff', '#ff8a6a')[k % 3], bw - 60)
        for x in range(px + 60, px + bw - 60, 170): d.rectangle((x, h - 70 - q - 22, x + 44, h - 70 - q), fill='#14161c')
        px += bw + int(r.integers(10, 60)); k += 1
    im.paste(grad(w, 70, .2, .5, ['0c0d10', '1e2024', '3a3c40'], 3), (0, h - 70)); d = ImageDraw.Draw(im)
    for x in range(0, w, 128): d.rectangle((x, h - 38, x + 60, h - 31), fill='#b8943a')
    for x in range(200, w, 768):
        d.rectangle((x, 130, x + 9, h - 60), fill='#1a1c22')
        m = Image.new('L', im.size, 0); ImageDraw.Draw(m).ellipse((x - 18, 114, x + 28, 146), fill=255); im = glow(im, m, '#ffc46a', 34, 1.4); im.paste('#fff2cc', mask=m); d = ImageDraw.Draw(im)
    x, y = 1720, 92
    d.polygon([(x, y), (x + 190, y - 18), (x + 214, y - 8), (x + 190, y + 10), (x + 30, y + 16)], fill='#9aa4b8'); d.polygon([(x + 4, y), (x - 14, y - 46), (x + 14, y - 46), (x + 44, y - 4)], fill='#2f62b8'); d.polygon([(x + 90, y + 4), (x + 60, y + 40), (x + 84, y + 40), (x + 140, y + 4)], fill='#707a90')
    for q in range(x + 40, x + 180, 14): d.rectangle((q, y - 8, q + 6, y - 2), fill='#ffe6a0')
    save('IPPARK', im, .12)
    # Monument sign at the corner.
    w, h = 256 * K, 96 * K
    im = img(bricks(w, h, 21, 72, 26, ('201010', '4a1e16', '7c3424', 'a4543a', 'c88060')))
    raised(im, (50, 46, w - 50, h - 60), '#e4dcc6', 12)
    text(im, 'CENTEX', w / 2, 136, 150, '#173a7a', w - 220); text(im, 'INDUSTRIAL PARK', w / 2, 246, 88, '#173a7a', w - 190)
    ImageDraw.Draw(im).rectangle((110, 296, w - 110, 305), fill=RED)
    save('IPSIGN', im, .3)
    # Freight car on the spur.
    w, h = 256 * K, 112 * K
    n = noise(w, h, 6, 3, 5)
    a = ramp(.45 + (n - .5) * .7, ['1c0a06', '4a1c10', '7a3018', '9c4a26', 'b86a3c']); a = a * np.where(np.arange(w)[None, :, None] % 64 < 7, .6, 1)
    im = img(a)
    raised(im, (0, 0, w, 24), '#6a2a16', 6); raised(im, (0, h - 34, w, h), '#22201e', 8)
    text(im, 'ELK GROVE', 250, 130, 84, '#e4d8bc', 380); text(im, '& WESTERN', 250, 214, 60, '#e4d8bc', 380); text(im, 'E.G.W. 60007', 780, 330, 52, '#e4d8bc', 380)
    save('IPRAIL', im, .45)
    save('IPCARE', Image.open(HIRES / 'IPRAIL.png').convert('RGB').crop((448, 24, 704, 280)).resize((512, 512), Image.LANCZOS), .2)
    w, h = 128 * K, 128 * K
    im = Image.new('RGB', (w, h), '#0b1422'); g = grad(w, h, .9, .35, ['1c2a34', '4c7078', 'a8c4b4', 'f6f0d0'], 9, .3); im.paste(g, (0, 0))
    for b in ((0, 0, 512, 26), (0, 440, 512, 512), (0, 0, 26, 512), (486, 0, 512, 512), (242, 0, 270, 512)): raised(im, b, '#2b2f38', 6)
    for x in (206, 288): raised(im, (x, 210, x + 18, 380), '#c8ced6', 5, 8)
    raised(im, (70, 90, 200, 150), PALE, 4); text(im, 'VISITORS', 135, 121, 40, RED, 116)
    save('IPDOOR', im, .16)


# ------------------------------------------------------- inside
def shop_walls():
    # Painted steel for posts, frames and machine edges.
    im = img(steel(512, 512, 23, .4))
    for x in (0, 256): raised(im, (x, 0, x + 40, 512), '#727985', 6); raised(im, (x + 216, 0, x + 256, 512), '#727985', 6)
    rivets(im, [(x, y) for x in (20, 236, 276, 492) for y in range(32, 512, 64)])
    save('IPSTEL', im, .34)
    # Two-tone painted block: grey over factory blue with a yellow line.
    w = h = 512
    a = bricks(w, h, 14, 128, 64, ('2c2f34', '6c7278', '9aa0a4', 'bcc0c0', 'dcdeda'))
    low = bricks(w, h, 14, 128, 64, ('0c1a34', '1a3664', '2a5290', '3c6cb0', '6a96cc'))
    a[320:] = low[320:]
    im = img(a); ImageDraw.Draw(im).rectangle((0, 308, w, 324), fill=YEL)
    save('IPSHOP', im, .34)
    # Pegboard over parts bins.
    w, h = 256 * K, 128 * K
    im = img(steel(w, h, 8, .42)); raised(im, (0, 0, w, 236), '#b89a6a', 9); d = ImageDraw.Draw(im)
    for y in range(22, 226, 22):
        for x in range(20, w - 10, 22): d.ellipse((x - 3, y - 3, x + 3, y + 3), fill='#4a3820')
    r = np.random.default_rng(6)
    for x in range(50, w - 60, 88):
        kind = int(r.integers(4)); c = ('#c5281c', '#f2b81c', '#1f55b8', '#2f7a3a')[int(r.integers(4))]
        if kind == 0: raised(im, (x, 40, x + 18, 122), '#c8ced6', 5, 6); raised(im, (x - 6, 118, x + 24, 200), c, 6, 9)
        elif kind == 1: d.ellipse((x - 24, 60, x + 44, 128), outline='#c8ced6', width=13); raised(im, (x, 126, x + 20, 206), '#aeb6bf', 5)
        elif kind == 2: raised(im, (x - 26, 52, x + 50, 96), c, 7, 10); raised(im, (x + 6, 94, x + 34, 172), c, 6, 6); d.line((x + 20, 170, x + 28, 222), fill=INK, width=7)
        else:
            for k in range(4): d.arc((x - 26 + k * 3, 54 + k * 6, x + 46 - k * 3, 180 + k * 6), 0, 360, fill=c, width=7)
    for j in range(3):
        for i in range(13):
            x, y = 14 + i * 77, 250 + j * 86; c = ('#c5281c', '#1f55b8', '#f2b81c', '#2f7a3a')[(i * 3 + j) % 4]
            raised(im, (x, y, x + 70, y + 78), '#1b1d22', 4); raised(im, (x + 3, y + 30, x + 67, y + 78), c, 6)
            for _ in range(12):
                q, v = x + int(r.integers(6, 56)), y + int(r.integers(8, 28)); d.ellipse((q, v, q + 11, v + 11), fill=('#e6ecf2', '#d8a040', '#a5adb8')[int(r.integers(3))])
            d.rectangle((x + 14, y + 48, x + 56, y + 62), fill=PALE)
    save('IPBINS', im, .26)
    # Cabinet shop wall: plywood blanks, clamps and a sheet saw schedule.
    im = img(bricks(w, h, 14, 128, 64, ('2c2f34', '6c7278', '9aa0a4', 'bcc0c0', 'dcdeda'))); d = ImageDraw.Draw(im)
    for i in range(6): raised(im, (30 + i * 26, 150 - i * 12, 330 + i * 26, h - 20), ('#c48d48', '#d8a860')[i % 2], 6)
    im.paste(img(wood(300, 420, 3, MAPLE)).crop((0, 0, 290, 400)), (166, 96)); raised(im, (560, 60, 990, 90), '#6a3c18', 6)
    for i in range(7):
        x = 580 + i * 58; raised(im, (x, 86, x + 14, 330), '#8d949e', 4); raised(im, (x - 12, 90, x + 34, 120), RED, 5); raised(im, (x - 12, 240 + i % 3 * 24, x + 34, 268 + i % 3 * 24), RED, 5)
    for i in range(5): raised(im, (560 + i * 84, 370, 632 + i * 84, h - 24), ('#15161a', '#2a1a58', '#7a1c14')[i % 3], 7); d = ImageDraw.Draw(im); d.polygon([(566 + i * 84, 460), (600 + i * 84, 386), (626 + i * 84, 460)], fill=('#ffce2e', '#ff5a38')[i % 2])
    save('IPWOOD', im, .32)
    # Pallet racking. Blue uprights, orange beams, cartons of finished games.
    w, h = 256 * K, 240 * K
    im = Image.new('RGB', (w, h), '#0d0e12'); d = ImageDraw.Draw(im)
    for j in range(3):
        base = 300 + j * 320
        for i in range(4):
            x = 40 + i * 240
            if (i * 5 + j * 3) % 7 == 0: continue
            top = base - 210 - int(r.integers(0, 40)); raised(im, (x, top, x + 214, base - 24), ('#b08650', '#a07844', '#bc9460')[int(r.integers(3))], 8)
            d.rectangle((x + 98, top, x + 114, base - 24), fill='#d8c08a'); raised(im, (x + 16, top + 40, x + 90, top + 84), PALE, 3)
            text(im, 'PINBALL', x + 150, base - 84, 34, '#4a2c10', 78); d.polygon([(x + 136, base - 110), (x + 150, base - 134), (x + 164, base - 110)], fill='#4a2c10')
            for q in range(3): raised(im, (x + q * 90, base - 24, x + 34 + q * 90, base), '#7a5a34', 4)
        raised(im, (0, base, w, base + 30), '#e2701c', 7)
    for x in (0, 500, w - 26): raised(im, (x, 0, x + 26, h), '#1f55b8', 6); rivets(im, [(x + 13, y) for y in range(20, h, 48)], 5)
    save('IPRACK', im, .3)
    # Carton sides, for stacks in the open.
    im = Image.new('RGB', (256, 256)); raised(im, (0, 0, 256, 256), '#b08650', 7); d = ImageDraw.Draw(im); d.rectangle((112, 0, 142, 256), fill='#d8c08a')
    text(im, 'PINBALL', 128, 150, 64, '#4a2c10', 220); text(im, 'THIS END UP', 128, 214, 34, '#4a2c10', 220); raised(im, (20, 26, 96, 84), PALE, 3)
    save('IPCRTN', im, .36)


def line():
    # Conveyor skirt with stop buttons, and the side and end of a cabinet.
    w, h = 128 * K, 48 * K
    im = img(steel(w, h, 17, .3)); raised(im, (0, 0, w, 36), '#59606b', 6); hazard(im, (0, h - 30, w, h), 28)
    for x in range(32, w, 64): ImageDraw.Draw(im).ellipse((x - 20, 58, x + 20, 98), fill='#aeb6bf'); ImageDraw.Draw(im).ellipse((x - 8, 70, x + 8, 86), fill='#22252a')
    raised(im, (224, 48, 292, 116), YEL, 5, 5); ImageDraw.Draw(im).ellipse((238, 62, 278, 102), fill=RED)
    save('IPLINE', im, .3)
    # Finished machine seen from its end: coin door, lockbar, legs, art.
    im = Image.new('RGB', (64 * K, 48 * K), '#0b0c10'); raised(im, (0, 0, 256, 150), '#2a1a58', 8); d = ImageDraw.Draw(im)
    d.polygon([(0, 150), (60, 16), (110, 150)], fill='#ff5a38'); d.polygon([(256, 150), (196, 16), (150, 150)], fill='#ffce2e'); raised(im, (76, 30, 180, 140), '#23262c', 7)
    for x in (96, 134): raised(im, (x, 48, x + 26, 92), '#aeb6bf', 4); d.rectangle((x + 9, 56, x + 15, 76), fill='#ff3a28')
    raised(im, (0, 0, 256, 16), '#d8dde4', 4)
    for x in (4, 226): raised(im, (x, 120, x + 26, 192), '#aeb6bf', 5)
    save('IPCABF', im, .16)
    im = Image.new('RGB', (128 * K, 48 * K), '#0b0c10'); raised(im, (0, 0, 512, 150), '#2a1a58', 8); d = ImageDraw.Draw(im)
    for i in range(9): d.polygon([(256, 150), (i * 64, 14), (i * 64 + 34, 14)], fill=('#ff5a38', '#ffce2e', '#7affd0')[i % 3])
    d.ellipse((190, 40, 322, 150), fill='#f0ead8'); d.ellipse((206, 54, 306, 150), fill=INK)
    raised(im, (0, 0, 512, 14), '#d8dde4', 4)
    for x in (6, 480): raised(im, (x, 110, x + 26, 192), '#aeb6bf', 5)
    save('IPCABS', im, .16)
    # Backglass for the ordinary machines.
    im = Image.new('RGB', (64 * K, 64 * K)); raised(im, (0, 0, 256, 256), '#15161a', 8); g = grad(228, 180, .2, .9, ['1a0a3a', '5a1c7c', 'd8387a', 'ffb04a'], 5, .3); im.paste(g, (14, 12)); d = ImageDraw.Draw(im)
    d.ellipse((78, 50, 178, 150), fill='#ffe07a'); d.polygon([(30, 192), (80, 90), (120, 192)], fill='#1c0c30'); d.polygon([(110, 192), (170, 70), (226, 192)], fill='#1c0c30')
    im = letters(im, 'ELK RUN', 128, 44, 60, 190, '#fff2cc', 4, False); raised(im, (40, 204, 216, 244), '#050608', 4); text(im, '00 1999', 128, 226, 40, '#ff7a2a', 160)
    save('IPBACK', im, .08)
    # Two playfields to a flat, foot of the table to the south.
    im = Image.new('RGB', (512, 512))
    for q in (0, 256):
        t = img(wood(256, 512, 40 + q, MAPLE)); d = ImageDraw.Draw(t)
        d.polygon([(20, 60), (236, 60), (200, 300), (56, 300)], fill=('#3a1c7c', '#1c5a6c')[q > 0])
        for x, y, c in ((80, 120, RED), (170, 110, YEL), (126, 190, '#2f9a5a')):
            d.ellipse((x - 34, y - 34, x + 34, y + 34), fill='#f4efe0'); d.ellipse((x - 24, y - 24, x + 24, y + 24), fill=c); d.ellipse((x - 9, y - 9, x + 9, y + 9), fill='#fff6d0')
        for i in range(6): d.polygon([(60 + i * 26, 350), (72 + i * 26, 318), (84 + i * 26, 350)], fill=('#ffce2e', '#ff5a38')[i % 2])
        d.line((66, 420, 116, 452), fill='#fff', width=17); d.line((190, 420, 140, 452), fill='#fff', width=17); d.line((222, 90, 222, 490), fill='#c8ced6', width=6)
        for b in ((0, 0, 256, 14), (0, 0, 13, 512), (243, 0, 256, 512), (0, 486, 256, 512)): raised(t, b, '#c8ced6', 4)
        im.paste(t, (q, 0))
    save('IPPLAY', im, .1)


def office():
    # Time clock, rack of cards and the only safety poster anybody reads.
    w = h = 512
    im = img(bricks(w, h, 14, 128, 64, ('2c2f34', '6c7278', '9aa0a4', 'bcc0c0', 'dcdeda')))
    raised(im, (30, 90, 200, 330), '#59606b', 9, 10); raised(im, (56, 114, 174, 226), PALE, 5, 50); d = ImageDraw.Draw(im); d.line((115, 170, 115, 126), fill=INK, width=8); d.line((115, 170, 146, 184), fill=INK, width=8); raised(im, (70, 256, 160, 280), '#0b0c10', 4)
    raised(im, (226, 60, 350, 400), '#2b2f38', 7)
    for j in range(9):
        for i in range(2): raised(im, (236 + i * 56, 74 + j * 35, 284 + i * 56, 100 + j * 35), ('#f0ead8', '#e8c97a')[(i + j) % 3 == 0], 3)
    raised(im, (372, 70, 492, 250), YEL, 5); text(im, 'DAYS SINCE', 432, 100, 34, INK, 104); raised(im, (396, 122, 468, 196), PALE, 5); text(im, '0', 432, 160, 76, RED); text(im, 'LAST TILT', 432, 224, 34, INK, 104)
    save('IPTIME', im, .24)
    for name, c, word in (('IPBLUE', '#1c4fae', 'ASSEMBLY'), ('IPREDD', '#a81f18', 'PROTOTYPE')):
        im = Image.new('RGB', (512, 512)); raised(im, (0, 0, 512, 512), c, 12); d = ImageDraw.Draw(im); raised(im, (244, 0, 268, 512), '#17181c', 5)
        for x in (60, 300): raised(im, (x, 70, x + 152, 190), '#17181c', 7); im.paste(grad(132, 100, .8, .3, ['1c2a34', '4c7078', 'e8e4c4'], x), (x + 10, 80))
        raised(im, (56, 222, 456, 296), PALE, 6); text(im, word, 256, 261, 66, INK, 370); hazard(im, (0, 440, 512, 512))
        raised(im, (284, 320, 340, 410), '#22252a', 6, 6); d = ImageDraw.Draw(im); d.rectangle((296, 336, 328, 346), fill=c); d.ellipse((304, 370, 320, 386), fill='#ff3a28')
        for x in (190, 206): raised(im, (x, 318, x + 12, 416), '#c8ced6', 4)
        save(name, im, .26)
    # A row of parts bins with one that never slides back quite right.
    im = Image.open(HIRES / 'IPBINS.png').convert('RGB').crop((0, 0, 512, 512)); a = arr(im); a[250:336, 168:240] = a[250:336, 168:240] * .35 + 160; im = img(a); text(im, 'SCRAP', 204, 294, 30, INK, 62); d = ImageDraw.Draw(im); d.rectangle((0, 0, 7, 512), fill='#0b0c10'); d.rectangle((505, 0, 512, 512), fill='#0b0c10')
    save('IPHNTA', im, .26)
    im = Image.open(HIRES / 'IPRACK.png').convert('RGB').crop((0, 320, 512, 832)); text(im, 'RETURNS', 150, 220, 70, RED, 190); save('IPHNTB', im, .3)
    im = Image.open(HIRES / 'IPSHOP.png').convert('RGB'); raised(im, (96, 90, 416, 270), PALE, 6); text(im, 'ON HOLD?', 256, 144, 76, RED, 280); text(im, 'PUSH HARDER', 256, 218, 50, INK, 280); d = ImageDraw.Draw(im); d.rectangle((0, 0, 7, 512), fill='#1a1c22'); d.rectangle((505, 0, 512, 512), fill='#1a1c22'); save('IPHNTC', im, .3)
    # Wall phone with one line blinking.
    im = Image.open(HIRES / 'IPSHOP.png').convert('RGB'); raised(im, (136, 60, 376, 440), '#d8c9a0', 12, 22); raised(im, (156, 84, 206, 414), '#c4b080', 8, 22); raised(im, (150, 80, 212, 150), '#c4b080', 8, 22); raised(im, (150, 350, 212, 420), '#c4b080', 8, 22)
    for j in range(4):
        for i in range(3): raised(im, (236 + i * 42, 190 + j * 40, 268 + i * 42, 220 + j * 40), PALE, 4, 4)
    for i, c in enumerate(('#6a2018', '#ff3a28', '#6a2018')): raised(im, (236 + i * 42, 112, 268 + i * 42, 136), c, 3)
    text(im, 'LINE 2', 298, 384, 40, INK, 120); save('IPPHON', im, .2)


# ------------------------------------------------------- the prototype
def prototype():
    # Its backglass. Seven machines wide.
    w, h = 512 * K, 224 * K
    y, x = np.mgrid[:h, :w]
    ray = .5 + .5 * np.sin(np.arctan2(y - h * .62, x - w / 2) * 22)
    dist = np.hypot((x - w / 2) / w, (y - h * .62) / h)
    im = img(ramp(np.clip(1.05 - dist * 1.25 + (ray - .5) * .26 + (noise(w, h, 7, 3, 4) - .5) * .2, 0, 1), ['0c0428', '2c0c6a', '8a1c8c', 'ec3c6a', 'ff9a3c', 'ffe88a']))
    d = ImageDraw.Draw(im)
    # A head with the top swung open and the works showing.
    cx, cy = w // 2, 512
    d.ellipse((cx - 300, cy - 250, cx + 300, cy + 330), fill='#1a0a2c'); d.ellipse((cx - 280, cy - 230, cx + 280, cy + 310), fill='#e8b48a'); d.pieslice((cx - 280, cy - 230, cx + 280, cy + 310), 180, 360, fill='#1a0a2c')
    for i in range(5):
        q = cx - 200 + i * 100; c = (RED, YEL, '#2f9a5a', '#3c7ce0', '#d83c9a')[i]
        d.ellipse((q - 58, cy - 150 + abs(i - 2) * 34, q + 58, cy - 34 + abs(i - 2) * 34), fill='#f4efe0'); d.ellipse((q - 42, cy - 134 + abs(i - 2) * 34, q + 42, cy - 50 + abs(i - 2) * 34), fill=c)
    for s in (-1, 1):
        q = cx + s * 110; d.ellipse((q - 66, cy + 50, q + 66, cy + 150), fill='#fff'); d.ellipse((q - 30 + s * 12, cy + 70, q + 30 + s * 12, cy + 130), fill='#c8ced6'); d.ellipse((q - 14 + s * 12, cy + 78, q + 6 + s * 12, cy + 98), fill='#fff')
        d.line((q - 70, cy + 34 - s * 14, q + 70, cy + 34 + s * 14), fill='#3a1c10', width=22)
    d.rounded_rectangle((cx - 120, cy + 206, cx + 120, cy + 262), 20, fill='#7a1c14')
    for i in range(6): d.rectangle((cx - 104 + i * 36, cy + 212, cx - 78 + i * 36, cy + 256), fill='#f4efe0')
    im = letters(im, "LARRY'S MIND", w / 2, 150, 250, w - 200, '#ffe07a', 16)
    for q, t, c in ((330, 'MULTI', '#7affd0'), (w - 330, 'BALL', '#7affd0')): im = letters(im, t, q, 520, 170, 440, c, 10)
    raised(im, (240, h - 116, w - 240, h - 22), '#050608', 9, 8); text(im, 'GAME OVER   ' * 1 + '  BALL 3   ' + '  MATCH 07', w / 2, h - 68, 78, '#ff7a2a', w - 560)
    for q in range(24, w, 64):
        for v in (16, h - 14): d = ImageDraw.Draw(im); d.ellipse((q - 11, v - 11, q + 11, v + 11), fill='#fff2b0')
    save('IPGLAS', im, .06)
    # Side rail: chrome over wood with a rubber band and lamps.
    w = h = 512
    im = img(wood(w, h, 51, WALNUT, vertical=False)); raised(im, (0, 0, w, 90), '#c8ced6', 12); raised(im, (0, 200, w, 244), RED, 10, 20)
    for q in range(64, w, 128):
        d = ImageDraw.Draw(im); d.polygon([(q - 40, 420), (q, 300), (q + 40, 420)], fill='#ffce2e'); d.polygon([(q - 20, 402), (q, 338), (q + 20, 402)], fill='#fff6c8')
    raised(im, (0, 460, w, 512), '#2b2f38', 8); save('IPSIDE', im, .16)
    # Playfield wood, laid in long strips under clear lacquer.
    im = img(wood(512, 512, 61, MAPLE, 128)); save('IPFELD', im, .12)
    a = ramp(.5 + (noise(512, 512, 6, 7, 5) - .5) * .5, ['16084a', '2c147c', '4a24b0', '7448dc']); save('IPFLDB', img(a), .08)
    a = ramp(.5 + (noise(512, 512, 6, 8, 5) - .5) * .5, ['5a0c0c', '981c14', 'd8382a', 'ff7a5a']); save('IPFLDR', img(a), .08)
    a = ramp(.6 + (noise(512, 512, 6, 9, 5) - .5) * .4, ['8a5a08', 'd89a14', 'ffd23c', 'fff2a0']); save('IPFLDY', img(a), .06)
    im = Image.new('RGB', (128 * K, 32 * K)); raised(im, (0, 0, 512, 128), '#f0ead8', 14); raised(im, (0, 36, 512, 92), RED, 12, 0); save('IPFLIP', im, .12)
    # Stop sign over the exit scoop.
    im = Image.new('RGB', (512, 512)); raised(im, (0, 0, 512, 512), '#17181c', 12); im = neon(im, lambda d, f, t: d.text((256, 170), 'EXTRA', font=font(150), fill=f, anchor='mm', stroke_width=max(0, t // 4), stroke_fill=f), '#ff5a38', 8)
    im = neon(im, lambda d, f, t: d.text((256, 330), 'BALL', font=font(190), fill=f, anchor='mm', stroke_width=max(0, t // 4), stroke_fill=f), '#ffd23c', 8); hazard(im, (12, 440, 500, 500)); save('IPEXIT', im, .1)


def sprites():
    out = HERE / 'indexed' / 'sprites'
    def put(name, im, size):
        im = im.resize(size, Image.LANCZOS); a = np.array(im); a[..., 3] = np.where(a[..., 3] > 110, 255, 0); a[a[..., 3] == 0] = 0
        Image.fromarray(a, 'RGBA').save(out / (name + '.png'))
    # Pop bumper: skirt, body, lit cap. A idle, B flash, C knocked out.
    for f, cap, lamp in (('A', '#b8201a', '#ffd27a'), ('B', '#ffde5a', '#ffffff'), ('C', '#2fb86a', '#d8ffe0')):
        im = Image.new('RGBA', (416, 384)); d = ImageDraw.Draw(im)
        d.ellipse((16, 280, 400, 382), fill='#15161a'); d.ellipse((30, 276, 386, 364), fill='#e6ecf2'); d.ellipse((60, 280, 356, 340), fill='#8d949e')
        body = Image.new('RGB', (200, 190)); x = np.arange(200) / 199.; body = img(np.tile((rgb('#f4efe0')[None] * (1.05 - .9 * np.abs(x - .36) ** 1.2)[:, None])[None], (190, 1, 1))); im.paste(body, (108, 128)); d.ellipse((108, 290, 308, 336), fill='#b8b2a0')
        for q in range(120, 300, 30): d.line((q, 140, q, 310), fill=('#c5281c' if f != 'C' else '#1c7a44'), width=9)
        d.ellipse((12, 78, 404, 196), fill='#3a0c0a' if f != 'C' else '#0c3a20'); d.ellipse((12, 44, 404, 168), fill=cap); d.ellipse((58, 58, 358, 148), fill=lamp); d.ellipse((96, 68, 320, 134), fill=cap)
        for k in range(8):
            t = k * np.pi / 4; X, Y = 208 + 88 * np.cos(t), 101 + 25 * np.sin(t); d.polygon([(208, 101), (X - 12, Y), (X + 12, Y)], fill=lamp)
        d.arc((26, 48, 390, 160), 190, 300, fill='#ffffff', width=7)
        put('IPBM' + f + '0', im, (104, 96))
    # The ball, a yard across, mirror steel with the room in it.
    for f in range(4):
        s = 288; y, x = np.mgrid[:s, :s]; u, v = (x - 143.5) / 142, (y - 143.5) / 142; r = np.hypot(u, v)
        nz = np.sqrt(np.clip(1 - r * r, 0, 1)); band = np.sin(np.arcsin(np.clip(v, -1, 1)) * 5 + .5 * np.sin(np.arctan2(u, nz + .01) * 3 + f * np.pi / 2))
        t = np.clip(.52 - v * .42 + .2 * band + .9 * np.exp(-((u + .36) ** 2 + (v + .42) ** 2) / .03) - .5 * r ** 6, 0, 1)
        a = ramp(t, ['06070a', '2c2436', '5c6474', '98a4b4', 'dce6f0', 'ffffff']); rgba = np.dstack([np.clip(a, 0, 255), (r <= 1) * 255]).astype(np.uint8)
        put('IPSB' + 'ABCD'[f] + '0', Image.fromarray(rgba, 'RGBA'), (72, 72))


if __name__ == '__main__':
    outside(); shop_walls(); line(); office(); prototype(); sprites()
