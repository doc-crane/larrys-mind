"""Textures for MAP23, the all-night chrome diner on Higgins Road.

Follows the look of the older LM23A picture: fluted chrome, pink neon, teal
and white tile. LM23B, LM23C, TXBLUE and ROKITW are still used inside.

Run it with: python -I dinerart.py   (needs NumPy and Pillow)
"""
from pathlib import Path
import sys
import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from surfaceart import noise, ramp, rgb
from bowlart import K, HIRES, BASE, img, save, raised, glow, neon, wood, steel as plate
from houseart import grad
from santaart import text
from stratart import grime, tiles, neonword
from osart import panel

INK, CREAM, RED, TEAL, PINK, CYAN, GOLD = '#14120f', '#f4ecd8', '#c4231c', '#127a7e', '#ff4fae', '#58e6ff', '#f0b93a'


def steel(w, h, seed, tone=.5):
    return img(plate(w, h, seed, tone))


def chrome(w, h, seed, flutes=0):
    """Bright metal with the night in it: dark sky, a warm horizon, pavement."""
    y = np.linspace(0, 1, h)[:, None] * np.ones((1, w)); n = noise(w, h, (max(2, w // 200), 3), seed, 3) - .5
    if flutes:
        t = (np.arange(h) % flutes / flutes)[:, None] * np.ones((1, w)); v = .22 + .72 * np.sin(np.pi * t) ** 1.6 + n * .3
    else:
        v = .84 - .7 * np.exp(-((y - .56) / .16) ** 2) + .1 * np.sin(y * 21) + n * .3
    return img(ramp(np.clip(v, 0, 1), ['141a24', '4a5464', '98a2b0', 'd8e0e8', 'ffffff']))


def dark(im, f=.5):
    return img(np.asarray(im, float) * f * rgb('#f0e4ff') / 255)


def checks(im, x0, y0, x1, y1, s=64):
    for j, y in enumerate(range(y0, y1, s)):
        for i, x in enumerate(range(x0, x1, s)):
            raised(im, (x, y, min(x + s, x1), min(y + s, y1)), TEAL if (i + j) % 2 else '#dfe6e0', 4)


def strips(im, y, x0, x1, color, n=3, gap=26):
    def f(d, c, w):
        for i in range(n): d.line((x0 + i * 18, y + i * gap, x1 - i * 18, y + i * gap), fill=c, width=w)
    return neon(im, f, color, 11)


def outside():
    # One bay, 512 x 224: checker skirt, window band, fluted chrome, neon.
    w, h = 512 * K, 224 * K
    im = dark(chrome(w, h, 3, 40)); checks(im, 0, h - 176, w, h, 88)
    raised(im, (0, h - 200, w, h - 172), '#c9d0d8', 8)
    im.paste(img(np.asarray(chrome(w, 440, 4)) * .62), (0, 296))
    for x in (0, 512, 1024, 1536, w): raised(im, (x - 22, 280, x + 22, h - 190), '#dfe5ea', 9)
    raised(im, (0, 262, w, 300), '#e2e8ee', 9); raised(im, (0, 0, w, 36), '#e2e8ee', 9)
    im = strips(im, 92, 0, w, PINK, 3, 44); im = strips(im, 238, 0, w, CYAN, 1)
    save('DNBAY', im, .12)
    # The way in, 512 x 400: glass block, the name above the roof, a clock.
    w, h = 512 * K, 400 * K; im = img(np.zeros((h, w, 3)) + rgb('#0d0a18')); top = 176 * K
    im.paste(dark(chrome(w, h - top, 5, 40)), (0, top)); checks(im, 0, h - 176, w, h, 88)
    for x0, x1 in ((40, 700), (1348, 2008)):
        for y in range(top + 250, h - 190, 66):
            for x in range(x0, x1 - 60, 66): raised(im, (x, y, x + 62, y + 62), ('#4ab8c0', '#6ad4da', '#3a9aa8')[(x * 7 + y * 3) % 5 % 3], 8, 8)
    raised(im, (0, h - 200, w, h - 172), '#c9d0d8', 8); raised(im, (24, 40, w - 24, top + 40), '#2a1030', 22, 60); raised(im, (56, 72, w - 56, top + 8), '#14081e', 12, 44)
    im = neonword(im, 'MIDNIGHT', w / 2, 236, 330, PINK); im = neonword(im, 'GRILL', w / 2, 540, 330, PINK)
    im = strips(im, 470, 96, 560, CYAN, 4, 42); im = strips(im, 470, w - 560, w - 96, CYAN, 4, 42)
    im = strips(im, top + 84, 0, w, PINK, 3, 40); raised(im, (w // 2 - 330, top + 168, w // 2 + 330, top + 284), '#14081e', 9, 16); im = neonword(im, 'OPEN 24 HOURS', w / 2, top + 224, 96, '#ffd24a')
    save('DNENT', im, .1)
    for n in ('DNBAY', 'DNENT'):
        q = Image.open(HIRES / (n + '.png')).convert('RGB'); a, b = Image.open(BASE / (n + '.png')).size
        q.resize((a * 5 // 2, b * 5 // 2), Image.LANCZOS).quantize(255, dither=Image.Dither.NONE).save(HIRES / (n + '.png'))
    # The road sign, 256 x 320, both faces.
    w, h = 256 * K, 320 * K; im = img(np.zeros((h, w, 3)) + rgb('#17202e')); raised(im, (0, 0, w, h), '#9aa4b0', 20); raised(im, (36, 36, w - 36, h - 36), '#1c1030', 14)
    im = neonword(im, 'MIDNIGHT', w / 2, 170, 210, PINK); im = neonword(im, 'GRILL', w / 2, 370, 250, PINK)
    raised(im, (80, 520, w - 80, 1010), CREAM, 12)
    for i, s in enumerate(('ALL NITE BREAKFAST', 'TRY THE CHILI AGAIN', 'TRUCKS PARK IN REAR')): text(im, s, w / 2, 610 + i * 150, 120, (RED, INK, TEAL)[i], w - 230)
    im = neonword(im, '24 HRS', w / 2, 1130, 190, CYAN); save('DNPOLE', im, .1)


def walls():
    w = h = 512
    # Dining room: teal tile, chrome rail, cream wall with a red band.
    im = img(ramp(np.clip(.7 + (noise(w, h, 5, 2, 4) - .5) * .35, 0, 1), ['8a7a5a', 'c8b48a', 'eadcb8', 'fff6da'])); checks(im, 0, 340, w, h, 64)
    raised(im, (0, 308, w, 344), '#d2d9e0', 10); raised(im, (0, 0, w, 30), '#d2d9e0', 8); raised(im, (0, 44, w, 72), RED, 6); save('DNWALL', grime(im, 3, .25), .2)
    # Party room: dark oak and burgundy paper.
    im = img(ramp(np.clip(.5 + (noise(w, h, (40, 5), 6, 4) - .5) * .5, 0, 1), ['2a0c14', '541a26', '7a2a34'])); d = ImageDraw.Draw(im)
    for y in range(0, 300, 64):
        for x in range(0, w, 64): q = x + (y // 64 % 2) * 32; d.polygon([(q, y + 8), (q + 12, y + 30), (q, y + 52), (q - 12, y + 30)], fill='#a8803a'); d.ellipse((q - 4, y + 26, q + 4, y + 34), fill='#f0d080')
    im.paste(img(wood(w, 212, 5, ['1e0e08', '4a2614', '7a4424', 'a86a3a'])), (0, 300)); raised(im, (0, 296, w, 324), '#8a5230', 7); raised(im, (0, 484, w, 512), '#3a1e10', 6)
    for x in (24, 280): d = ImageDraw.Draw(im); d.rectangle((x, 350, x + 208, 466), outline='#24100a', width=8)
    save('DNPART', grime(im, 4, .3), .22)
    # Kitchen tile and the cooler's frosted panels.
    im = img(tiles(w, h, 64, 8, ['8a8878', 'c6c2b0', 'e6e2d2', 'fbf8ec'])); raised(im, (0, 256, w, 276), '#aab2ba', 6); save('DNTILE', grime(im, 6, .5), .3)
    y, x = np.mgrid[:h, :w]; a = np.asarray(steel(w, h, 7, .62), float); f = noise(w, h, 4, 9, 5) * (.35 + .65 * np.abs(y / h - .5) * 2); im = img(a * (1 - f[..., None] * .7) + rgb('#dff2ff') * f[..., None] * .8)
    for q in (0, 256): raised(im, (q, 0, q + 14, h), '#8fa4b4', 4)
    save('DNCOLD', im, .1)
    # Restroom: small pink tile, and the stall doors.
    im = img(tiles(w, h, 64, 11, ['7a4a4a', 'b87a76', 'dca49c', 'f6ccc0'], '#8a6a62', 3)); raised(im, (0, 230, w, 258), '#20282a', 5); save('DNPINK', grime(im, 9, .55), .3)
    # Booth back, 64 x 48: tufted red vinyl with a chrome edge.
    w, h = 64 * K, 48 * K; y, x = np.mgrid[:h, :w]; t = np.abs(np.sin(np.pi * x / 42)) ** .5; im = img(ramp(np.clip(.2 + .6 * t + .2 * (1 - y / h), 0, 1), ['1a0306', '4a080c', '9a161c', 'd83a34'])); raised(im, (0, 0, w, 18), '#dfe5ea', 6); raised(im, (0, h - 20, w, h), '#3a3e44', 5); save('DNBOTH', im, .15)
    # Counter front, 128 x 40.
    w, h = 128 * K, 40 * K; im = chrome(w, h, 12, 22); checks(im, 0, 58, w, h - 24, 40); raised(im, (0, 0, w, 24), '#e6ecf0', 8); raised(im, (0, h - 22, w, h), '#2a2e34', 5); save('DNCNTR', im, .15)


def machines():
    # Behind the counter, 256 x 176: urns, pie case, shakes, cups, orders.
    w, h = 256 * K, 176 * K; im = chrome(w, h, 21, 0); im = img(np.asarray(im) * .55 + rgb('#5a4a3a') * .3); d = ImageDraw.Draw(im)
    im = strips(im, 36, 0, w, PINK, 2, 30)
    for y in (150, 262):
        raised(im, (30, y, 560, y + 14), '#dfe5ea', 5)
        for i in range(9): raised(im, (44 + i * 57, y - 52, 86 + i * 57, y), (CREAM, '#c8d8d8')[(i + y) % 2], 7, 6)
    for x in (70, 240): raised(im, (x, 300, x + 130, 500), '#cfd6dc', 14, 24); raised(im, (x + 34, 282, x + 96, 306), INK, 5, 8); raised(im, (x + 52, 440, x + 78, 520), INK, 5); raised(im, (x + 40, 340, x + 90, 420), '#5a2a10', 5)
    raised(im, (440, 330, 560, 512), RED, 10, 14); text(im, 'SHAKE', 500, 372, 40, CREAM, 100); raised(im, (470, 400, 530, 500), '#dfe5ea', 6, 8)
    raised(im, (600, 110, 990, 512), '#aeb8c0', 12, 18); im.paste(grad(330, 340, .95, .6, ['5a2a08', 'c87a28', 'ffd88a', 'fff6da'], 9, .1), (630, 140)); d = ImageDraw.Draw(im)
    for j in range(3):
        raised(im, (630, 236 + j * 112, 960, 248 + j * 112), '#f4f8fa', 3)
        for i in range(2):
            x = 650 + i * 160; d = ImageDraw.Draw(im); d.pieslice((x, 176 + j * 112, x + 130, 300 + j * 112), 180, 360, fill=('#8a4a1a', '#c4231c', '#5a2a5a')[j]); d.rectangle((x, 226 + j * 112, x + 130, 238 + j * 112), fill='#e0b070')
            for q in range(5): d.line((x + 14 + q * 24, 204 + j * 112, x + 8 + q * 26, 230 + j * 112), fill='#f4d8a0', width=7)
    raised(im, (610, 56, 980, 108), INK, 5); text(im, 'PIE. DON\'T ASK.', 795, 84, 44, GOLD, 380)
    raised(im, (0, 512, w, 546), '#e6ecf0', 9); checks(im, 0, 546, w, h - 20, 70); raised(im, (0, h - 24, w, h), '#24282c', 5); save('DNBACK', grime(im, 5, .25), .2)
    # Jukebox, 96 x 128, playing and (secret) stuck on B-69.
    for name, song in (('DNJUKE', 'A-14'), ('DNHNTA', 'B-69')):
        w, h = 96 * K, 128 * K; im = img(np.zeros((h, w, 3)) + rgb('#2a1c14')); d = ImageDraw.Draw(im)
        for i, c in enumerate(('#3a1408', '#ff5a2a', '#ffb52a', '#ffe88a', '#4ad8a0', '#3a1408')): d.pieslice((14 + i * 13, 12 + i * 13, w - 14 - i * 13, 380 - i * 13), 180, 360, fill=c); d.rectangle((14 + i * 13, 190, w - 14 - i * 13, h - 10), fill=c)
        m = Image.new('L', im.size); ImageDraw.Draw(m).arc((40, 38, w - 40, 354), 180, 360, fill=255, width=22); im = glow(im, m, '#ffb52a', 30, 1.)
        raised(im, (92, 110, 292, 236), '#0c0a10', 6); d = ImageDraw.Draw(im)
        for q in range(5): d.ellipse((100 + q * 34, 130, 176 + q * 34, 216), outline='#5a5a66', width=4)
        text(im, song, w / 2, 262, 52, '#ffef9a', 180); raised(im, (92, 288, 292, 352), CREAM, 5)
        for q in range(4): d = ImageDraw.Draw(im); d.line((104, 300 + q * 13, 280, 300 + q * 13), fill=RED if q % 2 else INK, width=4)
        raised(im, (92, 370, 292, 490), '#c8a04a', 9, 20); d = ImageDraw.Draw(im)
        for q in range(8): d.line((108 + q * 24, 382, 108 + q * 24, 478), fill='#2a1408', width=7)
        save(name, im, .12)
    # Cook line, 128 x 48, and the hood over it, 128 x 48.
    w, h = 128 * K, 48 * K; im = steel(w, h, 31, .55); raised(im, (0, 0, w, 24), '#d6dde2', 7)
    for i in range(6): raised(im, (22 + i * 82, 38, 66 + i * 82, 78), '#16181a', 6, 20)
    for x in (14, 262): raised(im, (x, 90, x + 236, h - 14), '#5a6268', 8); raised(im, (x + 30, 104, x + 206, 118), '#d6dde2', 4)
    d = ImageDraw.Draw(im); [d.polygon([(x, 90), (x + 9, 70), (x + 18, 90)], fill='#4aa8ff') for x in range(30, 480, 82)]; save('DNGRIL', grime(im, 6, .55), .3)
    im = steel(w, h, 32, .7); raised(im, (0, h - 30, w, h), '#8a949c', 7); save('DNHOOD', grime(im, 7, .45), .3)
    # Hanging beef, 64 x 80, on cooler rails.
    w, h = 64 * K, 80 * K; im = img(ramp(np.clip(noise(w, h, (5, 3), 6, 5) * 1.1 + .18 * np.sin(np.arange(w) / 18)[None], 0, 1), ['3a0a0c', '8a1e20', 'c8483e', 'f0c8b0', 'fff0e0'])); d = ImageDraw.Draw(im)
    for q in range(9): d.arc((40, 60 + q * 22, w - 20, 170 + q * 22), 190, 292, fill=('#d89a88', '#c07a6a')[q % 2], width=5)
    raised(im, (0, 0, w, 14), '#5a6066', 4); save('DNBEEF', im, .2)
    # Cans on a shelf, 128 x 128.
    w = h = 512; im = img(np.zeros((h, w, 3)) + rgb('#141210')); r = np.random.default_rng(8)
    for j in range(4):
        y = 122 + j * 126; x = 8
        while x < 470:
            q = int(r.integers(44, 76)); t = int(r.integers(66, 104)); c = (RED, '#2f6a3a', GOLD, '#dfe0d8', '#2a5a9a')[int(r.integers(5))]; raised(im, (x, y - t, x + q, y), c, 6, 6); raised(im, (x + 2, y - t * 2 // 3, x + q - 2, y - t // 4), CREAM, 3); x += q + 5
        raised(im, (0, y, w, y + 14), '#9aa2a8', 5)
    save('DNCANS', grime(im, 3, .3), .25)


def signs():
    def red(im, d):
        raised(im, (6, 6, 506, 506), '#b8c0c6', 14); raised(im, (34, 34, 478, 330), RED, 10); text(im, 'OFFICE', 256, 108, 104, CREAM, 380); text(im, '& BACK DOOR', 256, 196, 62, CREAM, 380); text(im, 'RED KEY', 256, 278, 58, '#ffd0a0', 380); raised(im, (190, 366, 322, 470), INK, 7); d = ImageDraw.Draw(im); d.ellipse((234, 382, 278, 426), fill='#ff5a3a'); d.rectangle((249, 418, 263, 460), fill='#ff5a3a')
    panel('DNREDD', '#6a7076', red)
    def mirror(im, d):
        raised(im, (30, 30, 482, 420), '#c8ced2', 12); im.paste(grad(412, 350, .8, .4, ['1a2a30', '5a7a84', 'a8c8d0', 'eafcff'], 4, .3), (50, 50)); d = ImageDraw.Draw(im)
        for a in range(9): q = a * .7 + .2; d.line((250, 210, 250 + 170 * np.cos(q), 210 + 150 * np.sin(q)), fill='#f4ffff', width=5)
        text(im, 'LARRY WAS HERE', 250, 350, 58, '#c4234a', 380); raised(im, (60, 440, 452, 506), '#f2eee4', 10, 20)
    panel('DNHNTB', '#c89088', mirror)
    def plain(im, d):
        raised(im, (30, 30, 482, 420), '#c8ced2', 12); im.paste(grad(412, 350, .85, .5, ['1a2a30', '5a7a84', 'a8c8d0', 'eafcff'], 5, .2), (50, 50)); raised(im, (60, 440, 452, 506), '#f2eee4', 10, 20); raised(im, (226, 418, 286, 446), '#d8dee2', 5)
    panel('DNSINK', '#c89088', plain)
    def trailer(im, d):
        raised(im, (0, 0, 256, 512), '#c8c6bc', 8); raised(im, (256, 0, 512, 512), '#c8c6bc', 8)
        for x in (90, 180, 332, 422): raised(im, (x, 0, x + 12, 512), '#7a8086', 4)
        text(im, 'PRODUCE', 256, 150, 90, '#2f7a3a', 420); text(im, 'WASH ME', 380, 330, 60, '#8a8a80', 200); raised(im, (190, 300, 216, 400), '#c4231c', 5)
    panel('DNHNTC', '#c8c6bc', trailer)
    def gate(im, d):
        raised(im, (10, 10, 502, 502), '#23392e', 12); q = neonword(im, 'EXIT', 256, 130, 150, '#5aff8a'); raised(q, (70, 230, 442, 330), CREAM, 6); text(q, 'HIGGINS ROAD', 256, 280, 60, INK, 340); ImageDraw.Draw(q).polygon([(190, 372), (190, 472), (330, 422)], fill='#5aff8a'); return q
    panel('DNEXIT', '#3a4046', gate)
    for k in range(2):
        def call(im, d, k=k):
            raised(im, (40, 20, 472, 492), '#5a6268', 14); raised(im, (80, 60, 432, 210), GOLD, 8); text(im, 'TRUCK GATE', 256, 108, 70, INK, 320); text(im, ('RING FOR DRIVER', 'ORDER UP')[k], 256, 170, 50, RED, 320); raised(im, (156, 250, 356, 450), INK, 10, 100); d = ImageDraw.Draw(im); c = ('#d8241c', '#3ad86a')[k]; [d.ellipse((186 + q, 280 + q, 326 - q, 420 - q), fill=tuple(int(v * (.62 + q / 140)) for v in rgb(c))) for q in range(0, 60, 4)]
        panel('DNBEL' + 'AB'[k], '#6a5a4a', call)
    # Reefer trailer side, 256 x 112.
    w, h = 256 * K, 112 * K; im = img(np.asarray(steel(w, h, 41, .8)) * .95)
    for x in range(0, w, 32): raised(im, (x, 24, x + 5, h - 40), '#98a2a8', 2)
    raised(im, (0, 0, w, 24), '#dfe5ea', 6); raised(im, (0, h - 40, w, h), '#3a4046', 8); text(im, 'NORTHWEST PROVISION', w / 2, 150, 130, '#1f4a8a', w - 170); text(im, 'MEAT  EGGS  WHATEVER', w / 2, 270, 70, RED, w - 300); save('DNTRLR', grime(im, 9, .5), .3)
    # Window pane with a see-through middle, 192 x 96.
    w, h = 192 * K, 96 * K; im = Image.new('RGB', (w, h)); 
    for box in ((0, 0, w, 14), (0, h - 14, w, h), (0, 0, 14, h), (w - 14, 0, w, h), (w // 2 - 7, 0, w // 2 + 7, h)): raised(im, box, '#dfe5ea', 4)
    m = np.zeros((h, w), bool); m[:14] = m[-14:] = True; m[:, :14] = m[:, -14:] = m[:, w // 2 - 7:w // 2 + 7] = True
    y, x = np.mgrid[:h, :w]; streak = ((x + y) % 330 < 26) & ((x + y * 3) % 5 == 0); a = np.asarray(im).copy(); a[streak & ~m] = (190, 220, 235)
    out = Image.fromarray(np.dstack([a, np.where(m | streak, 255, 0).astype(np.uint8)]), 'RGBA'); out.save(HIRES / 'DNPANE.png')
    small = out.resize((w // K, h // K), Image.BOX); small.putalpha(small.getchannel('A').point(lambda v: 255 if v > 127 else 0)); small.save(BASE / 'DNPANE.png')


if __name__ == '__main__':
    outside(); walls(); machines(); signs()
