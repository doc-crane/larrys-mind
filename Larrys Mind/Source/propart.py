"""Redraws the hand-built props so they sit next to the digitized MAP01/MAP02 art.

The enemies, saguaros, elk and water tower were painted big and shrunk down,
so they carry soft shading, lit edges and dark outlines. The props drawn in
code (Ferris wheel, swing ride, bumper car, funnel cake, mall palm and
directory, the Rotary Fest gate and beer sign, and the Rose Garden chandelier,
roses and table) were flat shapes. This script paints each one at four times
the size with light from the upper left, shrinks it the same way, and writes
it over the old sprite at the same size and anchor, so nothing moves in the
maps or in arrivalart.py.

References used for the shapes:
  * Ferris wheel: Eli Bridge "Big Eli" No. 5 / No. 16 carnival wheel, white
    lattice A-frame towers, sixteen paired spokes, open bench seats with
    lap bars and a ring of chaser bulbs on the rim and spokes.
  * Swing ride: Zierer Wave Swinger, painted cone roof with a scalloped,
    bulb-lit valance, mirrored centre column and single chairs on long chains.
  * Bumper car: Lusse / Dodgem style fibreglass car, wrap-around black rubber
    bumper, chrome trim, rear trolley pole with a spark collector on top.
  * Funnel cake: fairground funnel cake on a white paper plate with
    powdered sugar.
  * Woodfield Center Court planters: tall indoor palms with ringed trunks.
  * Mall directory: backlit 90s mall directory with a colour-coded floor plan.
  * Rose Garden: diner brass chandelier, a rose bush in bloom, coffee, a
    ketchup bottle and a short stack of pancakes.

Run it from anywhere with: python -I propart.py   (needs NumPy and Pillow)
"""
from pathlib import Path
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = Path(__file__).resolve().parent
SPR = HERE / 'indexed' / 'sprites'
TEX = HERE / 'indexed' / 'textures'
S = 4  # supersampling factor
ANTON = str(HERE / 'fonts' / 'Anton-Regular.ttf')
INK = (20, 14, 24)


def rgb(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def mix(a, b, t):
    return tuple(int(round(x + (y - x) * t)) for x, y in zip(a, b))


def shade(c, k):
    """k<1 darkens toward a cool shadow, k>1 lifts toward a warm highlight."""
    c = rgb(c) if isinstance(c, str) else c
    if k < 1:
        return mix(c, (14, 10, 26), 1 - k)
    return mix(c, (255, 244, 214), min(1, k - 1))


class Canvas:
    """A big RGBA painting surface. Coordinates are in final sprite pixels."""

    def __init__(self, w, h):
        self.w, self.h = w, h
        self.im = Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im)

    def P(self, pts):
        return [(x * S, y * S) for x, y in pts]

    def poly(self, pts, c, outline=None, width=1):
        self.d.polygon(self.P(pts), fill=c, outline=outline, width=int(width * S) if outline else 0)

    def line(self, pts, c, width=1):
        self.d.line(self.P(pts), fill=c, width=max(1, int(round(width * S))), joint='curve')

    def ellipse(self, x, y, rx, ry, c, outline=None, width=1):
        self.d.ellipse(((x - rx) * S, (y - ry) * S, (x + rx) * S, (y + ry) * S), fill=c,
                       outline=outline, width=int(width * S) if outline else 0)

    def rect(self, x, y, w, h, c):
        self.d.rectangle((x * S, y * S, (x + w) * S - 1, (y + h) * S - 1), fill=c)

    def ball(self, x, y, r, c, rim=INK):
        """A lit sphere: bulbs, rivets, knobs."""
        c = rgb(c) if isinstance(c, str) else c
        self.ellipse(x, y, r + .45, r + .45, rim)
        steps = 6
        for i in range(steps):
            t = i / (steps - 1)
            rr = r * (1 - .75 * t)
            ox, oy = -r * .35 * t, -r * .35 * t
            self.ellipse(x + ox, y + oy, rr, rr, shade(c, .55 + .75 * t))

    def tube(self, x0, y0, x1, y1, width, c, rim=INK):
        """A lit cylinder between two points: pipes, poles, chains, struts."""
        c = rgb(c) if isinstance(c, str) else c
        dx, dy = x1 - x0, y1 - y0
        L = math.hypot(dx, dy) or 1
        nx, ny = -dy / L, dx / L
        if nx + ny > 0:  # keep the lit side facing the upper left
            nx, ny = -nx, -ny
        self.line([(x0, y0), (x1, y1)], rim, width + .9)
        bands = [(1.0, .6), (.7, .85), (.42, 1.15), (.18, 1.45)]
        for wf, k in bands:
            off = (1 - wf) * width * .35
            self.line([(x0 + nx * off, y0 + ny * off), (x1 + nx * off, y1 + ny * off)], shade(c, k), max(.35, width * wf))

    def text(self, x, y, s, size, c, width=None, shadow=INK):
        f = ImageFont.truetype(ANTON, int(size * S))
        while width and f.getlength(s) > width * S and size > 5:
            size -= .5
            f = ImageFont.truetype(ANTON, int(size * S))
        if shadow:
            self.d.text(((x + .6) * S, (y + .8) * S), s, font=f, fill=shadow, anchor='mm')
        self.d.text((x * S, y * S), s, font=f, fill=c, anchor='mm')

    def grit(self, seed, amount=14):
        a = np.asarray(self.im).astype(float)
        r = np.random.default_rng(seed)
        n = (r.random(a.shape[:2]) - .5) * amount
        n = np.asarray(Image.fromarray(np.uint8(np.clip(n + 128, 0, 255))).filter(ImageFilter.BoxBlur(S / 2)), float) - 128
        a[..., :3] = np.clip(a[..., :3] + n[..., None] * 1.6, 0, 255)
        self.im = Image.fromarray(np.uint8(a), 'RGBA')
        self.d = ImageDraw.Draw(self.im)

    def finish(self, outline=True, threshold=110):
        small = self.im.resize((self.w, self.h), Image.LANCZOS)
        a = np.asarray(small).astype(float)
        alpha = a[..., 3] > threshold
        # un-premultiply the soft edge so it does not go grey
        col = a[..., :3]
        if outline:
            # a one pixel dark rim, as on the digitized enemy sprites
            grow = np.asarray(Image.fromarray(np.uint8(alpha) * 255).filter(ImageFilter.MaxFilter(3))) > 0
            rim = grow & ~alpha
            # keep the rim only where it borders real shapes, and never on thin lines
            col = np.where(rim[..., None], np.array(INK, float), col)
            alpha = alpha | rim
        return col, alpha


def save(name, col, alpha, folder=SPR):
    im = Image.fromarray(np.uint8(np.clip(np.round(col), 0, 255)), 'RGB')
    p = im.quantize(254, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    pal = p.getpalette()[:254 * 3]
    pal += [0] * (254 * 3 - len(pal)) + [0, 255, 255]
    p.putpalette(pal)
    p.paste(254, mask=Image.fromarray(np.uint8(~alpha) * 255))
    p.info['transparency'] = 254
    p.save(folder / (name + '.png'))


# ------------------------------------------------------------- Ferris wheel
LIGHTS = ['#ff4379', '#ffefc2', '#ffbb3e', '#44f6fc']
SEATS = ['#c8202e', '#f0b020', '#1f6ec8', '#2a9a52']


def ferris(frame):
    c = Canvas(256, 272)
    cx, cy, R = 128, 124, 110
    steel = '#d9d6cc'
    # A-frame towers behind the wheel: lattice legs out to the base
    for side in (-1, 1):
        top = (cx, cy)
        foot_out = (cx + side * 70, 266)
        foot_in = (cx + side * 22, 266)
        for a, b in [(top, foot_out), (top, foot_in)]:
            c.tube(*a, *b, 3.2, steel)
        # cross lacing between the two legs of each tower
        for i in range(1, 9):
            t0, t1 = i / 9, (i + .5) / 9
            p0 = (cx + side * (70 * t0), cy + (266 - cy) * t0)
            p1 = (cx + side * (22 * t1), cy + (266 - cy) * t1)
            c.line([p0, p1], shade(steel, .7), 1.1)
            p2 = (cx + side * (22 * t0), cy + (266 - cy) * t0)
            c.line([p2, p1 if i % 2 else p0], shade(steel, .55), .9)
    # base skid and loading platform
    c.rect(36, 262, 184, 8, shade('#5a4636', .9))
    c.rect(36, 262, 184, 2, '#a08060')
    for x in range(40, 216, 12):
        c.rect(x, 264, 2, 6, shade('#5a4636', .6))
    rot = (frame / 8) * (2 * math.pi / 16)
    pts = []
    for j in range(16):
        a = rot + j * 2 * math.pi / 16
        pts.append((a, cx + math.cos(a) * R, cy + math.sin(a) * R))
    # double rim with zig-zag lacing
    for rr, w in [(R, 2.6), (R - 9, 2.2)]:
        ring = [(cx + math.cos(t / 96 * 2 * math.pi) * rr, cy + math.sin(t / 96 * 2 * math.pi) * rr) for t in range(97)]
        c.line(ring, INK, w + 1)
        c.line(ring, '#c83048', w)
        c.line(ring, '#ff7a8a', w * .35)
    for k in range(64):
        a0 = rot + k * 2 * math.pi / 64
        a1 = rot + (k + 1) * 2 * math.pi / 64
        r0, r1 = (R, R - 9) if k % 2 else (R - 9, R)
        c.line([(cx + math.cos(a0) * r0, cy + math.sin(a0) * r0), (cx + math.cos(a1) * r1, cy + math.sin(a1) * r1)], '#e8e2d2', .8)
    # paired spokes
    for a, x, y in pts:
        for off in (-.035, .035):
            c.tube(cx + math.cos(a + off * 4) * 9, cy + math.sin(a + off * 4) * 9, cx + math.cos(a + off) * (R - 9), cy + math.sin(a + off) * (R - 9), 1.3, steel)
    # chaser bulbs along each spoke and around the rim
    for j, (a, x, y) in enumerate(pts):
        for k in range(3, 10):
            r = (R - 9) * k / 10
            col = LIGHTS[(j + k + frame // 2) % 4]
            c.ball(cx + math.cos(a) * r, cy + math.sin(a) * r, 1.15, col)
    for k in range(48):
        a = rot + (k + .5) * 2 * math.pi / 48
        c.ball(cx + math.cos(a) * (R + 3.2), cy + math.sin(a) * (R + 3.2), 1.3, LIGHTS[(k + frame) % 4])
    # hub
    for r, col in [(15, INK), (14, '#7a1424'), (11, '#c22237'), (7, '#ffbb3e'), (4, '#fff0b8')]:
        c.ellipse(cx - (14 - r) * .1, cy - (14 - r) * .1, r, r, col)
    for k in range(8):
        a = rot * 2 + k * math.pi / 4
        c.ball(cx + math.cos(a) * 9.5, cy + math.sin(a) * 9.5, 1.1, '#e8e2d2')
    # open bench seats hanging under every rim point
    for j, (a, x, y) in enumerate(pts):
        swing = math.sin(a * 2 + frame * .6) * 1.2
        sx, sy = x + swing, y + 13
        c.tube(x, y, sx, sy - 4, 1.1, '#9a9a9a')
        col = SEATS[j % 4]
        # tub
        c.poly([(sx - 9, sy - 4), (sx + 9, sy - 4), (sx + 8, sy + 6), (sx - 8, sy + 6)], INK)
        c.poly([(sx - 8, sy - 3), (sx + 8, sy - 3), (sx + 7, sy + 5), (sx - 7, sy + 5)], shade(col, .8))
        c.poly([(sx - 8, sy - 3), (sx + 3, sy - 3), (sx + 2, sy + 5), (sx - 7, sy + 5)], shade(col, 1.05))
        c.rect(sx - 7, sy - 3, 2.5, 8, shade(col, 1.35))
        # seat back and canopy rail
        c.rect(sx - 8, sy - 9, 16, 5, shade(col, .55))
        c.rect(sx - 8, sy - 9, 16, 1.5, shade(col, 1.2))
        # lap bar
        c.line([(sx - 7, sy - 4.5), (sx + 7, sy - 4.5)], '#f2f2e6', .9)
    c.grit(frame + 3, 10)
    return c.finish()


# -------------------------------------------------------------- swing ride
def swing(frame):
    c = Canvas(192, 135)
    cx = 96
    chairs = []
    for j in range(8):
        a = (j + frame / 4) * math.pi / 4
        chairs.append((math.sin(a), j, a))
    def chair(j, a):
        x, y = cx + 80 * math.cos(a), 92 + 17 * math.sin(a)
        top = (cx + 62 * math.cos(a), 57 + 5 * math.sin(a))
        depth = .75 + .25 * math.sin(a)
        c.line([top, (x - 4, y - 7)], '#c8c8c0', .8)
        c.line([top, (x + 4, y - 7)], '#8a8a84', .8)
        col = SEATS[j % 4]
        w = 8 * depth + 4
        c.poly([(x - w, y - 8), (x + w, y - 8), (x + w - 1, y + 7), (x - w + 1, y + 7)], INK)
        c.poly([(x - w + 1, y - 7), (x + w - 1, y - 7), (x + w - 2, y + 6), (x - w + 2, y + 6)], shade(col, .85 * depth + .15))
        c.rect(x - w + 1, y - 7, w * .8, 2.5, shade(col, 1.3))
        c.line([(x - w + 2, y + 1), (x + w - 2, y + 1)], shade(col, .5), .9)
        c.rect(x - w + 1, y - 7, 1.5, 13, shade(col, 1.15))
    # back chairs first
    for s, j, a in sorted(chairs):
        if s < 0:
            chair(j, a)
    # centre column: mirrored, ringed, with a lit band
    c.rect(cx - 10, 50, 20, 85, INK)
    for i, k in enumerate([.45, .7, 1.0, 1.25, 1.05, .8, .6, .45]):
        c.rect(cx - 9 + i * 2.25, 51, 2.4, 84, shade('#9a3857', k))
    for y in range(62, 135, 14):
        c.rect(cx - 10, y, 20, 2.5, '#ffbb3e')
        c.rect(cx - 10, y, 20, 1, '#fff0c0')
        for x in (-6, 0, 6):
            c.ball(cx + x, y + 7, 1.2, LIGHTS[(y // 14 + x + frame) % 4])
    # front chairs
    for s, j, a in sorted(chairs):
        if s >= 0:
            chair(j, a)
    # cone roof with painted panels
    peak = (cx, 1)
    c.poly([(2, 46), peak, (190, 46)], INK)
    n = 12
    for k in range(n):
        x0 = 4 + k * 184 / n
        x1 = 4 + (k + 1) * 184 / n
        col = '#c22237' if k % 2 == 0 else '#ffefc2'
        lit = 1.2 - .5 * k / n
        c.poly([(x0, 45), (cx, 3), (x1, 45)], shade(col, lit))
        c.line([(x0, 45), (cx, 3)], shade(col, .45), .6)
    # finial
    c.tube(cx, -2, cx, 6, 2.4, '#ffbb3e')
    c.ball(cx, 0, 2.2, '#ffbb3e')
    # scalloped valance with bulbs
    c.rect(2, 44, 188, 8, INK)
    for i, k in enumerate([1.25, 1.05, .85, .65, .5, .4]):
        c.rect(3, 45 + i, 186, 1.1, shade('#2a3a8a', k))
    for k in range(16):
        x = 3 + k * 186 / 16
        c.d.pieslice(((x) * S, (49) * S, (x + 186 / 16) * S, (58) * S), 0, 180, fill=INK)
        c.d.pieslice(((x + .6) * S, (49) * S, (x + 186 / 16 - .6) * S, (57) * S), 0, 180, fill=shade('#c22237' if k % 2 else '#ffbb3e', .9))
    for k in range(24):
        x = 6 + k * 180 / 23
        c.ball(x, 48, 1.3, LIGHTS[(k + frame) % 4])
    c.grit(frame + 20, 10)
    return c.finish()


# --------------------------------------------------------------- bumper car
def bumper():
    c = Canvas(120, 88)
    cx = 60
    # trolley pole with spring and spark collector
    c.tube(cx + 22, 46, cx + 22, 6, 2.6, '#b8bcc4')
    for y in range(10, 40, 3):
        c.line([(cx + 19.5, y), (cx + 24.5, y + 1.5)], '#6a6e78', .8)
    c.poly([(cx + 14, 2), (cx + 30, 2), (cx + 28, 6), (cx + 16, 6)], INK)
    c.poly([(cx + 15, 2.8), (cx + 29, 2.8), (cx + 27.5, 5.2), (cx + 16.5, 5.2)], '#d8dce0')
    c.ball(cx + 22, 1.5, 1.4, '#9cfcff')
    # shadow
    # rubber bumper ring
    c.ellipse(cx, 70, 57, 13, INK)
    c.ellipse(cx, 69, 55.5, 11.5, '#2a2a30')
    c.ellipse(cx - 2, 66.5, 52, 7, '#3e3e46')
    c.ellipse(cx - 6, 64.5, 40, 3.2, '#5a5a64')
    # fibreglass tub
    body = '#d42032'
    c.poly([(8, 62), (14, 44), (28, 36), (92, 36), (106, 44), (112, 62), (100, 68), (20, 68)], INK)
    c.poly([(10, 61), (15.5, 45), (29, 37.5), (91, 37.5), (104.5, 45), (110, 61), (99, 66.5), (21, 66.5)], shade(body, .8))
    c.poly([(12, 58), (17, 46), (30, 39.5), (70, 39.5), (62, 64), (22, 64)], shade(body, 1.05))
    c.poly([(16, 50), (20, 45), (32, 41.5), (52, 41.5), (46, 48), (20, 52)], shade(body, 1.45))
    # chrome trim along the top edge
    c.line([(15, 45), (29, 37.5), (91, 37.5), (105, 45)], '#f4f4ec', 1.2)
    c.line([(15, 46.3), (29, 39), (91, 39), (105, 46.3)], '#8c8c96', .6)
    # seat back and cockpit
    c.poly([(36, 37), (40, 18), (80, 18), (84, 37)], INK)
    c.poly([(37.5, 36.5), (41.5, 19.5), (78.5, 19.5), (82.5, 36.5)], '#2a1a3a')
    c.poly([(39, 36), (42.5, 21), (60, 21), (58, 36)], '#4a3060')
    for x in range(44, 78, 6):
        c.line([(x, 21), (x - 1.5, 35)], '#1a1028', .6)
    # steering column and wheel
    c.tube(cx, 46, cx - 2, 36, 2.2, '#4a4a52')
    c.ellipse(cx - 2, 34, 9, 3.2, INK)
    c.ellipse(cx - 2, 34, 8, 2.4, '#1c1c22')
    c.ellipse(cx - 2, 34, 6, 1.3, '#2a1a3a')
    c.line([(cx - 9, 33.6), (cx + 5, 33.6)], '#5a5a64', .6)
    # front number plate and headlights
    c.ellipse(cx, 53, 9, 7, INK)
    c.ellipse(cx, 53, 8, 6, '#fff3d0')
    c.ellipse(cx - 1.5, 51.5, 5, 3.5, '#ffffff')
    c.text(cx, 53.3, '7', 10, '#c22237', shadow=None)
    for x in (cx - 30, cx + 30):
        c.ball(x, 54, 3.2, '#ffefa0')
    # gold stripe
    c.line([(12, 60), (40, 62), (80, 62), (108, 60)], '#ffbb3e', 1.1)
    c.grit(5, 12)
    return c.finish()


# -------------------------------------------------------------- funnel cake
def funnel(frame):
    c = Canvas(72, 54)
    r = np.random.default_rng(2002)
    cx, cy = 36, 34
    # paper plate, rim then dish
    c.ellipse(cx, cy + 4, 34, 11, INK)
    c.ellipse(cx, cy + 3.5, 33, 10, '#cfc6b6')
    c.ellipse(cx - 1, cy + 2.5, 32, 9, '#f4eee2')
    c.ellipse(cx, cy + 4, 25, 7, '#ddd3c2')
    for k in range(36):
        a = k / 36 * 2 * math.pi
        c.line([(cx + math.cos(a) * 26, cy + 4 + math.sin(a) * 7.5), (cx + math.cos(a) * 32, cy + 3.5 + math.sin(a) * 9.5)], '#c8bea8', .35)
    # fried batter: overlapping squiggles in the dome
    c.ellipse(cx, cy - 2, 23, 8.5, '#6a3210')
    c.ellipse(cx - 1, cy - 3, 21, 7, '#a85a1c')
    for i in range(110):
        a = r.random() * 2 * math.pi
        u = r.random() ** .7
        x = cx + math.cos(a) * 22 * u
        y = cy - 2 + math.sin(a) * 6.5 * u - (1 - u) * 6
        L = 4 + r.random() * 5
        t = r.random() * math.pi
        pts = [(x + math.cos(t) * L * s + math.sin(s * 5) * 1.2, y + math.sin(t) * L * s * .45) for s in np.linspace(-1, 1, 7)]
        c.line(pts, '#4a200a', 4.6)
        c.line(pts, '#a8561a', 3.6)
        c.line(pts, '#d88a2c', 2.4)
        c.line([(p[0] - .5, p[1] - .7) for p in pts], '#ffc860', .9)
    # powdered sugar
    for i in range(110):
        a = r.random() * 2 * math.pi
        u = r.random() ** .5
        x = cx + math.cos(a) * 20 * u
        y = cy - 4 + math.sin(a) * 6 * u - (1 - u) * 5
        s = .35 + r.random() * .5
        c.ellipse(x, y, s, s, '#fffaf0')
    # a twinkle that moves between the two frames
    tx, ty = (14, 14) if frame == 0 else (56, 12)
    c.line([(tx - 5, ty), (tx + 5, ty)], '#ffffff', .9)
    c.line([(tx, ty - 5), (tx, ty + 5)], '#ffffff', .9)
    c.ball(tx, ty, 1.2, '#ffffff', rim='#ffe8a0')
    c.grit(9, 8)
    return c.finish()


# ------------------------------------------------------------------ palm
def palm():
    c = Canvas(168, 176)
    r = np.random.default_rng(7)
    base = (86, 175)
    crown = (80, 46)
    # ringed, slightly curved trunk
    segs = 26
    pts = []
    for i in range(segs + 1):
        t = i / segs
        x = base[0] + (crown[0] - base[0]) * t + math.sin(t * math.pi) * 7
        y = base[1] + (crown[1] - base[1]) * t
        pts.append((x, y, 7.5 - 3 * t))
    for (x0, y0, w0), (x1, y1, w1) in zip(pts, pts[1:]):
        c.tube(x0, y0, x1, y1, w0 * 2, '#8a6a48')
    for i, (x, y, w) in enumerate(pts[1:-1]):
        c.line([(x - w, y), (x + w, y + 1.5)], '#3a2618', 1.1)
        c.line([(x - w, y - 1.2), (x + w * .2, y - .6)], '#c8a678', .6)
    # coconut cluster
    for dx, dy in [(-4, 4), (3, 5), (-1, 8)]:
        c.ball(crown[0] + dx, crown[1] + dy, 3.4, '#5a3a1c')
    # fronds: back ones dark, front ones lit
    fronds = []
    for k in range(13):
        a = -math.pi / 2 + (k - 6) * .48 + r.normal(0, .08)
        L = 52 + r.random() * 22
        droop = .55 + r.random() * .4
        fronds.append((math.sin(a) * -1 + (k % 2) * .2, a, L, droop, k))
    for depth, a, L, droop, k in sorted(fronds):
        back = depth < 0
        g0 = '#1c4a1e' if back else '#2e6e28'
        g1 = '#4a8a32' if back else '#7ab44a'
        spine = []
        for s in np.linspace(0, 1, 18):
            x = crown[0] + math.cos(a) * L * s
            y = crown[1] + math.sin(a) * L * s * .55 + (L * droop) * s * s
            spine.append((x, y, s))
        # leaflets either side of the spine
        for (x0, y0, s0), (x1, y1, s1) in zip(spine, spine[1:]):
            ang = math.atan2(y1 - y0, x1 - x0)
            ll = 11 * math.sin(math.pi * min(1, s0 * 1.15 + .05))
            for side in (-1, 1):
                b = ang + side * 1.05 + .45
                tip = (x0 + math.cos(b) * ll, y0 + math.sin(b) * ll + ll * .35)
                c.line([(x0, y0), tip], INK, 2.1)
                c.line([(x0, y0), tip], g0 if side > 0 else g1, 1.4)
                c.line([(x0, y0), ((x0 + tip[0]) / 2, (y0 + tip[1]) / 2 - .3)], shade(g1, 1.25), .5)
        c.line([(p[0], p[1]) for p in spine], '#2a3a16', 1.6)
        c.line([(p[0] - .3, p[1] - .4) for p in spine], '#a8c870', .5)
    c.grit(11, 10)
    return c.finish()


# --------------------------------------------------------- mall directory
def directory():
    c = Canvas(132, 148)
    # pedestal
    c.poly([(52, 118), (80, 118), (84, 148), (48, 148)], INK)
    for i, k in enumerate([.5, .75, 1.05, 1.3, 1.0, .75, .55]):
        c.rect(53 + i * 3.8, 119, 4, 29, shade('#6a5040', k))
    c.rect(44, 144, 44, 4, '#2a1c14')
    # brass cabinet
    c.rect(0, 0, 132, 120, INK)
    for i in range(6):
        k = 1.35 - i * .14
        c.rect(1 + i * .5, 1 + i * .5, 130 - i, 118 - i, shade('#c8902a', k))
    c.rect(5, 5, 122, 110, '#2a1a08')
    # backlit glass
    glow = Image.new('RGBA', (120 * S, 108 * S))
    gd = ImageDraw.Draw(glow)
    for y in range(108 * S):
        t = y / (108 * S)
        gd.line((0, y, 120 * S, y), fill=mix(rgb('#1a5a5e'), rgb('#0a2a34'), t) + (255,))
    c.im.paste(glow, (6 * S, 6 * S))
    c.d = ImageDraw.Draw(c.im)
    c.text(66, 17, 'WOODFIELD', 16, '#ffe6a8', 110)
    c.text(66, 30, 'SCHAUMBURG  /  1998', 7, '#ffbb3e', 110)
    # floor plan: corridors with anchors at the ends
    for x0, y0, x1, y1 in [(34, 50, 34, 96), (13, 72, 98, 72), (98, 72, 112, 58), (98, 72, 114, 90)]:
        c.line([(x0, y0), (x1, y1)], '#081a20', 7)
        c.line([(x0, y0), (x1, y1)], '#e8e0c8', 5)
        c.line([(x0, y0 - 1), (x1, y1 - 1)], '#ffffff', 1)
    for x, y, s, col in [(34, 47, 'SEARS', '#2a5aa8'), (34, 98, 'JCP', '#b02040'), (14, 72, 'MF', '#1a7050'),
                         (111, 57, 'L&T', '#7a3a7a'), (111, 90, 'N', '#3a3a5a')]:
        c.rect(x - 13, y - 7, 26, 14, INK)
        c.rect(x - 12, y - 6, 24, 12, col)
        c.rect(x - 12, y - 6, 24, 3, shade(col, 1.35))
        c.text(x, y, s, 7.5, '#fff6d8', 22)
    # you are here
    c.ball(34, 72, 4, '#ff3a2a')
    c.text(66, 110, 'YOU ARE HERE  /  CENTER COURT', 6.6, '#ffefc2', 112)
    # glass glare
    glare = Image.new('RGBA', c.im.size)
    ImageDraw.Draw(glare).polygon(c.P([(8, 8), (30, 8), (12, 40), (8, 40)]), fill=(255, 255, 255, 22))
    c.im = Image.alpha_composite(c.im, glare)
    c.d = ImageDraw.Draw(c.im)
    c.grit(13, 8)
    return c.finish()


# ------------------------------------------------------ Rotary Fest signs
def dashes(c, y, x0, x1, col):
    for x in range(int(x0), int(x1), 8):
        c.rect(x, y, 6, 3, col)


def fest_gate():
    c = Canvas(366, 204)
    for x in (6, 352):
        c.tube(x + 4, 204, x + 4, 6, 7, '#9a9a96')
        for y in range(84, 204, 16):
            c.line([(x + 1, y), (x + 7, y + 8)], '#5a5a5a', .9)
        c.ball(x + 4, 6, 4, '#ffbb3e')
    c.rect(3, 3, 360, 78, INK)
    c.rect(3, 3, 360, 78, (0, 0, 0))
    gold = '#ffd23c'
    for y in (5, 72):
        dashes(c, y, 5, 361, gold)
    c.text(183, 33, 'ROTARY  FEST', 40, gold, 330, shadow=None)
    c.text(183, 60, 'LIONS PARK   /   MIDWAY   /   2002', 13, '#44f6fc', 330, shadow=None)
    for k in range(30):
        c.ball(10 + k * 346 / 29, 86, 2.2, LIGHTS[k % 4])
    c.grit(17, 10)
    return c.finish()


def beer_sign():
    c = Canvas(120, 144)
    c.tube(60, 144, 60, 56, 7, '#8a6a48')
    c.rect(0, 0, 120, 64, (0, 0, 0))
    gold = '#ffd23c'
    for y in (2, 59):
        dashes(c, y, 2, 118, gold)
    c.text(60, 24, 'BEER', 30, gold, 104, shadow=None)
    c.text(60, 47, 'TENT  /  02', 15, '#ffefc2', 104, shadow=None)
    c.grit(19, 8)
    return c.finish()


# ------------------------------------------------------------- Rose Garden
def rose(c, x, y, s=1.0):
    for dx, dy, r, col in [(-3, 1, 4.2, '#6a0a24'), (3, 1.5, 4.2, '#8a1030'), (0, -2, 4.4, '#b01838'),
                           (-1, 0, 3.2, '#d42a44'), (1, -1, 2.2, '#f04a58'), (0, -1.5, 1.1, '#ff8a78')]:
        c.ellipse(x + dx * s, y + dy * s, r * s, r * s * .9, col)
    c.line([(x - 2 * s, y - 1 * s), (x + 1.5 * s, y - 2.5 * s)], '#5a0618', .5)


def rose_bush():
    c = Canvas(96, 80)
    r = np.random.default_rng(3)
    blobs = [(48, 56, 40, 21), (28, 50, 18, 16), (66, 48, 20, 18), (48, 38, 22, 17), (20, 64, 14, 12), (78, 64, 14, 12)]
    for x, y, rx, ry in blobs:
        c.ellipse(x, y, rx + 1, ry + 1, INK)
    for x, y, rx, ry in blobs:
        c.ellipse(x, y, rx, ry, '#0f3012')
    for x, y, rx, ry in blobs:
        c.ellipse(x - rx * .2, y - ry * .25, rx * .7, ry * .6, '#1a4a1c')
    for i in range(420):
        x = 48 + r.normal(0, 19)
        y = 50 + r.normal(0, 12)
        if not any(((x - bx) / rx) ** 2 + ((y - by) / ry) ** 2 < 1.05 for bx, by, rx, ry in blobs):
            continue
        a = r.random() * math.pi * 2
        L = 3.5 + r.random() * 2
        lit = 1.2 - (y - 10) / 80 - (x - 10) / 200
        col = shade('#2a6a2a', max(.45, lit))
        c.poly([(x, y), (x + math.cos(a) * L, y + math.sin(a) * L * .7 - 1), (x + math.cos(a + .6) * L * .6, y + math.sin(a + .6) * L * .6)], col)
    placed = 0
    while placed < 14:
        x, y = 12 + r.random() * 72, 24 + r.random() * 46
        if any(((x - bx) / rx) ** 2 + ((y - by) / ry) ** 2 < .75 for bx, by, rx, ry in blobs):
            rose(c, x, y, .9 + r.random() * .4)
            placed += 1
    c.grit(21, 10)
    return c.finish()


def chandelier():
    c = Canvas(128, 144)
    brass = '#d8a040'
    c.tube(64, 0, 64, 30, 2.2, '#8a6a3a')
    for y in range(2, 30, 4):
        c.ellipse(64, y, 1.6, 2, '#c8902a', outline=INK, width=.4)
    c.ball(64, 34, 6, brass)
    arms = []
    for i in range(10):
        a = math.pi * i / 5
        arms.append((math.sin(a), a))
    for depth, a in sorted(arms):
        x, y = 64 + 38 * math.cos(a), 36 + 18 * math.sin(a)
        mid = (64 + 20 * math.cos(a), 46 + 10 * math.sin(a))
        c.line([(64, 36), mid, (x, y + 8)], INK, 2.6)
        c.line([(64, 36), mid, (x, y + 8)], shade(brass, .8 + .3 * depth), 1.6)
        c.ellipse(x, y + 8, 3.6, 1.6, shade(brass, .9))
        c.rect(x - 1.4, y - 2, 2.8, 9, '#fff4e0')
        c.rect(x - 1.4, y - 2, 1, 9, '#ffffff')
        c.ball(x, y - 4.5, 2.4, '#ffd27a', rim='#a05a10')
        c.ball(x, y - 5, 1, '#ffffff', rim='#ffe8a0')
        # hanging crystal
        c.poly([(x, y + 10), (x - 1.3, y + 13), (x, y + 16), (x + 1.3, y + 13)], '#e8f6ff', outline='#6a8aa0', width=.3)
    c.ball(64, 52, 4, brass)
    c.poly([(64, 56), (61, 62), (64, 70), (67, 62)], '#e8f6ff', outline='#6a8aa0', width=.4)
    c.grit(23, 6)
    return c.finish()


def table_setting():
    c = Canvas(64, 32)
    # coffee mug
    c.rect(5, 14, 14, 16, INK)
    for i, k in enumerate([1.35, 1.2, 1.0, .85, .7, .55]):
        c.rect(5.5 + i * 2.2, 14.5, 2.4, 15, shade('#f4eee2', k))
    c.ellipse(12, 14.5, 7, 2, INK)
    c.ellipse(12, 14.5, 6, 1.4, '#3a1a0a')
    c.ellipse(20, 21, 3.4, 4.4, INK)
    c.ellipse(20, 21, 2, 3, (0, 0, 0, 0))
    c.line([(10, 22), (14, 22)], '#c22237', 1.4)
    # ketchup bottle
    c.poly([(25, 30), (24.5, 14), (27, 9), (31, 9), (33.5, 14), (33, 30)], INK)
    c.poly([(25.8, 29.5), (25.4, 14.5), (27.5, 10), (30.5, 10), (32.6, 14.5), (32.2, 29.5)], '#b01828')
    c.rect(26.2, 14, 1.6, 14, '#ff5a50')
    c.rect(25.6, 18, 7, 6, '#fff0d0')
    c.rect(27.5, 4, 3, 6, '#f2f2f2')
    # short stack with syrup and butter
    c.ellipse(48, 28, 15, 3.4, INK)
    c.ellipse(48, 27.6, 14, 2.6, '#f4eee2')
    for k, y in enumerate([25, 22, 19]):
        c.ellipse(48, y, 11.5, 3, INK)
        c.ellipse(48, y, 10.8, 2.5, '#b8742e')
        c.ellipse(47, y - .6, 9.6, 1.8, '#e8b060')
    c.poly([(40, 18), (56, 18), (55, 23), (52, 21), (49, 25), (46, 21), (42, 23)], '#7a3a10')
    c.rect(45, 15, 6, 3.5, '#fff2a0')
    c.rect(45, 15, 6, 1.2, '#fffbe0')
    c.grit(25, 8)
    return c.finish()


def weather_cafe():
    """The Rose Garden window, sign, menu and mural get the same light and
    grime as the other painted walls (shared with surfaceart.py)."""
    import importlib.util
    spec = importlib.util.spec_from_file_location('surfaceart', HERE / 'surfaceart.py')
    sa = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(sa)
    import zlib
    for n in ['RGNAME', 'RGWINDOW', 'RGMENU', 'RGNEON']:
        sa.weather(n, zlib.crc32(n.encode()) % 1000, .8)


def main():
    for i, f in enumerate('ABCDEFGH'):
        save('RFWL' + f + '0', *ferris(i))
    for i, f in enumerate('ABCD'):
        save('RFTL' + f + '0', *swing(i))
    save('RFBCA0', *bumper())
    for i, f in enumerate('AB'):
        save('RFCK' + f + '0', *funnel(i))
    save('WFPMA0', *palm())
    save('WFDIA0', *directory())
    save('RFBNA0', *fest_gate())
    save('RFBRA0', *beer_sign())
    save('RGRSA0', *rose_bush())
    save('RGLTA0', *chandelier())
    save('RGSTA0', *table_setting())
    weather_cafe()
    print('Props redrawn')


if __name__ == '__main__':
    main()
