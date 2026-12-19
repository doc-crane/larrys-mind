"""Painted night backdrops for the Woodfield Mall and Rotary Fest arrivals.

arrivalart.py calls woodfield() and rotaryfest(); each returns the 1024x344
scene above the sidewalk at 2x the virtual resolution. They are painted the
long way (dithered gradients, per-brick and per-panel colour, lamp light
pools and bloom) so they sit next to the hand-shaded Arizona and Elk Grove
arrivals instead of looking like flat fills.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops
import math, random

HERE = Path(__file__).resolve().parent
IDX = HERE / 'indexed'
W, TOP = 1024, 344
BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]


def hexc(c):
    c = c.lstrip('#')
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def font(size, *faces):
    """Windows fonts on the dev PC, then the bundled Anton, then Linux fallbacks."""
    linux = {'georgiab': 'DejaVuSerif-Bold', 'arialbd': 'LiberationSans-Bold',
             'timesbd': 'LiberationSerif-Bold', 'impact': None}
    for f in faces:
        for path in ('C:/Windows/Fonts/%s.ttf' % f,
                     str(HERE / 'fonts' / 'Anton-Regular.ttf') if f == 'impact' else '',
                     '/usr/share/fonts/truetype/liberation/%s.ttf' % linux.get(f),
                     '/usr/share/fonts/truetype/dejavu/%s.ttf' % linux.get(f)):
            try:
                return ImageFont.truetype(path, size)
            except OSError:
                pass
    return ImageFont.load_default()


def load(kind, name):
    return Image.open(IDX / kind / (name + '.png')).convert('RGBA')


class Canvas:
    def __init__(self, w=W, h=TOP, seed=0):
        self.im = Image.new('RGBA', (w, h), (0, 0, 0, 255))
        self.d = ImageDraw.Draw(self.im)
        self.glow = Image.new('RGB', (w, h))
        self.gd = ImageDraw.Draw(self.glow)
        self.rng = random.Random(seed)
        self.w, self.h = w, h

    # ---- painting primitives
    def vgrad(self, x0, y0, x1, y1, stops, steps=24):
        """Vertical multi-stop gradient, Bayer dithered between colour steps."""
        stops = [(p, hexc(c)) for p, c in stops]
        px = self.im.load()
        for y in range(y0, y1):
            f = (y - y0) / max(1, y1 - y0 - 1)
            for k in range(len(stops) - 1):
                if stops[k][0] <= f <= stops[k + 1][0]:
                    a, b = stops[k], stops[k + 1]
                    break
            t = (f - a[0]) / max(1e-6, b[0] - a[0]) * steps
            base = int(t)
            frac = t - base
            for x in range(x0, x1):
                q = (base + (1 if frac * 16 > BAYER[y & 3][x & 3] else 0)) / steps
                q = min(1, q)
                px[x, y] = tuple(round(u + (v - u) * q) for u, v in zip(a[1], b[1])) + (255,)

    def rect(self, x0, y0, x1, y1, c):
        self.d.rectangle((x0, y0, x1 - 1, y1 - 1), c)

    def poly(self, pts, c):
        self.d.polygon(pts, c)

    def line(self, pts, c, w=1):
        self.d.line(pts, c, w)

    def light(self, x, y, r, c, core=None):
        """A lamp: bright core on the picture plus a soft bloom on the glow layer."""
        self.gd.ellipse((x - r, y - r, x + r, y + r), c)
        if core:
            self.d.ellipse((x - core, y - core, x + core, y + core), '#fffbe8')

    def cone(self, x, y, half, length, c):
        self.gd.polygon([(x - 3, y), (x + 3, y), (x + half, y + length), (x - half, y + length)], c)

    def text(self, xy, s, f, c, anchor='mm', glow=None, shadow=None):
        if shadow:
            self.d.text((xy[0] + 2, xy[1] + 2), s, font=f, fill=shadow, anchor=anchor)
        self.d.text(xy, s, font=f, fill=c, anchor=anchor)
        if glow:
            self.gd.text(xy, s, font=f, fill=glow, anchor=anchor)

    def paste(self, sprite, cx, bottom, scale=1.0, tint=None, flip=False):
        s = sprite
        if flip:
            s = s.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        if scale != 1:
            s = s.resize((round(s.width * scale), round(s.height * scale)), Image.Resampling.LANCZOS)
            s.putalpha(s.getchannel('A').point(lambda a: 255 if a > 118 else 0))
        if tint:
            a = s.getchannel('A')
            s = ImageChops.multiply(s.convert('RGB'), Image.new('RGB', s.size, tint)).convert('RGBA')
            s.putalpha(a)
        self.im.alpha_composite(s, (round(cx - s.width / 2), round(bottom - s.height)))

    def shade(self, box, top, bottom, mode='multiply'):
        """Multiply a region by a vertical colour ramp (lighting falloff)."""
        x0, y0, x1, y1 = box
        ramp = Image.new('RGB', (1, y1 - y0))
        a, b = hexc(top), hexc(bottom)
        for y in range(y1 - y0):
            f = y / max(1, y1 - y0 - 1)
            ramp.putpixel((0, y), tuple(round(u + (v - u) * f) for u, v in zip(a, b)))
        ramp = ramp.resize((x1 - x0, y1 - y0))
        region = self.im.crop(box).convert('RGB')
        out = ImageChops.multiply(region, ramp) if mode == 'multiply' else ImageChops.screen(region, ramp)
        self.im.paste(out, box)

    def pool(self, cx, cy, rx, ry, c, strength=1.0):
        """Additive pool of lamp light on a surface (no bloom)."""
        layer = Image.new('RGB', (rx * 2, ry * 2))
        ld = ImageDraw.Draw(layer)
        steps = 10
        for i in range(steps):
            f = 1 - i / steps
            col = tuple(round(v * strength * (i + 1) / steps * .35) for v in hexc(c))
            ld.ellipse((rx * (1 - f), ry * (1 - f), rx * (1 + f), ry * (1 + f)), col)
        box = (cx - rx, cy - ry, cx + rx, cy + ry)
        region = self.im.crop(box).convert('RGB')
        self.im.paste(ImageChops.add(region, layer), box)

    def finish(self, bloom=190):
        """Blend the bloom layer back in at quarter size and return RGBA."""
        small = self.glow.resize((self.w // 4, self.h // 4), Image.Resampling.BILINEAR)
        wide = small.filter(ImageFilter.GaussianBlur(5)).resize((self.w, self.h), Image.Resampling.BILINEAR)
        tight = self.glow.resize((self.w // 2, self.h // 2), Image.Resampling.BILINEAR)
        tight = tight.filter(ImageFilter.GaussianBlur(2)).resize((self.w, self.h), Image.Resampling.BILINEAR)
        rgb = self.im.convert('RGB')
        rgb = ImageChops.add(rgb, ImageChops.multiply(wide, Image.new('RGB', rgb.size, (bloom, bloom, bloom))))
        rgb = ImageChops.screen(rgb, ImageChops.multiply(tight, Image.new('RGB', rgb.size, (150, 150, 150))))
        out = rgb.convert('RGBA')
        return out


def night_sky(cv, y1, horizon_glow):
    """Painted Illinois night: the Elk Grove cloud sky, darkened and cooled."""
    cv.vgrad(0, 0, W, y1, [(0, '#06061a'), (.45, '#151338'), (.8, '#3a1f4c'), (1, horizon_glow)])
    clouds = load('textures', 'ILSKY').convert('RGB')
    clouds = ImageChops.multiply(clouds, Image.new('RGB', clouds.size, (92, 84, 150)))
    mask = clouds.convert('L').point(lambda v: min(255, max(0, (v - 18) * 6)))
    sky = cv.im.crop((0, 64, W, 64 + clouds.height)).convert('RGB')
    blended = Image.composite(ImageChops.screen(sky, clouds), sky, mask)
    cv.im.paste(blended, (0, 64))
    for _ in range(170):
        x, y = cv.rng.randrange(W), cv.rng.randrange(56, int(y1 * .6))
        c = cv.rng.choice(['#9a94c8', '#f4ecd8', '#6c63a0', '#c8c0e8'])
        cv.d.point((x, y), c)
        if cv.rng.random() < .08:
            cv.gd.point((x, y), '#8888aa')


# --------------------------------------------------------------- Woodfield
def precast(cv, x0, y0, x1, y1, base, joint=46, band=None):
    """Tan precast concrete panels with joints, staining and reveal bands."""
    b = hexc(base)
    for x in range(x0, x1, joint):
        k = cv.rng.uniform(-.06, .05)
        col = tuple(max(0, min(255, round(v * (1 + k)))) for v in b)
        cv.rect(x, y0, min(x1, x + joint), y1, col)
        # weather streaks running down from the coping
        for _ in range(3):
            sx = cv.rng.randrange(x + 3, min(x1, x + joint) - 2) if min(x1, x + joint) - 2 > x + 3 else x
            ln = cv.rng.randrange(8, max(9, (y1 - y0) // 2))
            cv.rect(sx, y0 + 4, sx + 1, y0 + 4 + ln, tuple(round(v * .9) for v in col))
        cv.rect(x, y0, x + 1, y1, tuple(round(v * .62) for v in b))
        cv.rect(x + 1, y0, x + 2, y1, tuple(min(255, round(v * 1.08)) for v in b))
    for by in (band or []):
        cv.rect(x0, by, x1, by + 2, tuple(round(v * .6) for v in b))
        cv.rect(x0, by + 2, x1, by + 3, tuple(min(255, round(v * 1.1)) for v in b))


def brick(cv, x0, y0, x1, y1, base, bw=12, bh=5):
    b = hexc(base)
    mortar = tuple(round(v * .55) for v in b)
    cv.rect(x0, y0, x1, y1, mortar)
    for row, y in enumerate(range(y0, y1, bh)):
        off = (bw // 2) * (row & 1)
        for x in range(x0 - off, x1, bw):
            k = cv.rng.uniform(-.12, .1)
            col = tuple(max(0, min(255, round(v * (1 + k)))) for v in b)
            cv.rect(max(x0, x), y, min(x1, x + bw - 1), min(y1, y + bh - 1), col)
            cv.rect(max(x0, x), y, min(x1, x + bw - 1), y + 1, tuple(min(255, round(v * 1.12)) for v in col))


def parked_car(cv, x, base, w, body, flip=False):
    """Small shaded 90s sedan seen side-on in the lot."""
    b = hexc(body)
    dark = tuple(round(v * .45) for v in b)
    lite = tuple(min(255, round(v * 1.35 + 20)) for v in b)
    h = round(w * .3)
    pts = [(0, .62), (.06, .42), (.28, .36), (.38, .08), (.7, .06), (.82, .34), (1, .42), (1, .78), (0, .8)]
    if flip:
        pts = [(1 - u, v) for u, v in pts]
    P = [(x + u * w, base - h + v * h) for u, v in pts]
    cv.poly(P, body)
    cv.poly([(x + (1 - u if flip else u) * w, base - h + v * h) for u, v in [(.4, .12), (.68, .1), (.78, .36), (.33, .38)]], '#1a2236')
    cv.line([(P[1][0], P[1][1] + 1), (P[2][0], P[2][1] + 1)], lite, 1)
    cv.rect(round(x + 2), round(base - h * .3), round(x + w - 2), round(base - h * .2), dark)
    for u in (.2, .8):
        cx = x + u * w
        cv.d.ellipse((cx - h * .19, base - h * .36, cx + h * .19, base + 1), '#0e0c14')
        cv.d.ellipse((cx - h * .08, base - h * .25, cx + h * .08, base - h * .1), '#6c6a74')


def woodfield():
    cv = Canvas(seed=1998)
    night_sky(cv, 300, '#d27a4a')
    # Parking lot first, so the building and lamps sit on it.
    cv.vgrad(0, 290, W, TOP, [(0, '#2e2a36'), (1, '#1c1922')])
    for x in range(-40, W + 40, 34):
        cv.line([(x, 296), (x - 22, TOP)], '#8f8a86', 1)
    # Left anchor: JCPenney.
    precast(cv, 0, 168, 300, 292, '#b99a7a', 50, [186, 262])
    brick(cv, 0, 262, 300, 292, '#7c4a3a')
    cv.rect(0, 160, 300, 170, '#4b2d26')
    cv.rect(0, 168, 300, 170, '#d8b48a')
    # Right anchor: Sears.
    precast(cv, 724, 164, W, 292, '#b39375', 50, [184, 262])
    brick(cv, 724, 262, W, 292, '#7c4a3a')
    cv.rect(724, 156, W, 166, '#4b2d26')
    cv.rect(724, 164, W, 166, '#d8b48a')
    # Mall wings between the anchors, lower.
    precast(cv, 300, 206, 724, 292, '#a98a6c', 38, [220])
    brick(cv, 300, 250, 724, 292, '#6e4234')
    cv.rect(300, 200, 724, 208, '#3e2620')
    # Centre court entrance: two brick pylons and a lit glass atrium.
    brick(cv, 352, 150, 392, 292, '#874f3c')
    brick(cv, 632, 150, 672, 292, '#874f3c')
    # Night shading: buildings fall off upward, warm at the base.
    cv.shade((0, 150, W, 292), '#3a345e', '#e6c6a6')
    for x in (110, 300, 724, 914):
        cv.pool(x, 250, 70, 50, '#ff9a48', .7)
    cv.poly([(380, 196), (512, 118), (644, 196)], '#2a2034')
    for i in range(13):
        u = i / 12
        cv.line([(380 + u * 264, 196), (512, 118)], '#7a6a6a', 1)
    cv.poly([(392, 196), (512, 128), (632, 196)], '#ffcf86')
    cv.vgrad(392, 196, 632, 292, [(0, '#ffe2a8'), (.55, '#f6b46a'), (1, '#c5743c')], 12)
    # Mullions, interior columns, the fountain and ficus inside.
    for x in range(392, 633, 30):
        cv.rect(x, 196, x + 2, 292, '#3a2a2a')
    for y in (222, 252):
        cv.rect(392, y, 632, y + 2, '#3a2a2a')
    for x in (440, 584):
        cv.rect(x, 230, x + 8, 292, '#b0784a')
    palm = load('sprites', 'WFPMA0')
    cv.paste(palm, 452, 290, .5, tint=(120, 84, 70))
    cv.paste(palm, 574, 290, .5, tint=(120, 84, 70), flip=True)
    cv.poly([(486, 290), (512, 262), (538, 290)], '#9ed0e6')
    cv.light(512, 262, 22, '#ffd896')
    # Canopy over the doors with down lights.
    cv.rect(380, 254, 644, 262, '#2a2030')
    cv.rect(380, 261, 644, 263, '#e2b780')
    for x in range(400, 630, 28):
        cv.light(x, 264, 8, '#ffcf80', 1)
        cv.pool(x, 290, 18, 6, '#ffbf70')
    # Doors.
    for x in (452, 512, 572):
        cv.rect(x - 22, 266, x + 22, 292, '#ffe4b0')
        cv.rect(x - 1, 266, x + 1, 292, '#3a2a2a')
        cv.rect(x - 22, 266, x + 22, 268, '#3a2a2a')
    # Big WOODFIELD letters on the atrium fascia, lit from behind.
    cv.rect(372, 196, 652, 222, '#2a1a1c')
    cv.rect(372, 196, 652, 198, '#d8b48a')
    cv.text((512, 209), 'WOODFIELD', font(24, 'georgiab', 'timesbd'), '#ffffff', glow='#fff0c8', shadow='#1a0e10')
    # Anchor store signs, back-lit channel letters.
    cv.text((150, 214), 'JCPenney', font(34, 'arialbd'), '#ff3b45', glow='#ff2a3a', shadow='#250808')
    cv.text((874, 212), 'SEARS', font(36, 'arialbd'), '#e8f0ff', glow='#4f8cff', shadow='#08102a')
    # Anchor entrances and display windows glowing.
    for x0 in (40, 196, 760, 916):
        cv.rect(x0, 266, x0 + 64, 292, '#ffd9a0')
        cv.rect(x0, 266, x0 + 64, 268, '#3a2622')
        for k in range(1, 4):
            cv.rect(x0 + k * 16, 268, x0 + k * 16 + 1, 292, '#5a3a30')
        cv.light(x0 + 32, 278, 20, '#7a5a3a')
        cv.pool(x0 + 32, 296, 46, 8, '#ffc078', .8)
    # Rooftop units and parapet caps catch the sky.
    for x, w_, y in [(40, 30, 160), (120, 18, 160), (780, 34, 156), (880, 22, 156), (330, 20, 200), (680, 26, 200)]:
        cv.rect(x, y - 10, x + w_, y, '#1e1a2a')
        cv.rect(x, y - 10, x + w_, y - 9, '#5a5478')
    # Parked cars and lot trees.
    colours = ['#8d1f2c', '#1e3d6a', '#c7c2b2', '#204a34', '#5a5d66', '#6b2a52', '#b9a27a']
    for i, x in enumerate(range(12, W, 74)):
        if 330 < x < 690 and i % 3 == 0:
            continue
        parked_car(cv, x + cv.rng.randrange(-6, 6), 316 + (i & 1) * 2, 58,
                   colours[cv.rng.randrange(len(colours))], flip=i % 2 == 1)
    oak = load('sprites', 'LMILB0')
    for x in (212, 812):
        cv.rect(x - 26, 306, x + 26, 312, '#3c5a2c')
        cv.paste(oak, x, 310, .52, tint=(70, 82, 120))
    # Sodium lot lights: tall poles, twin heads, orange cones and pools.
    for x in (110, 300, 724, 914):
        cv.rect(x - 2, 110, x + 2, 318, '#2a2630')
        cv.rect(x - 1, 110, x, 318, '#5a5560')
        for dx in (-18, 18):
            cv.rect(x + dx - 10, 104, x + dx + 10, 110, '#2a2630')
            cv.rect(x + dx - 8, 110, x + dx + 8, 112, '#ffe0a0')
            cv.light(x + dx, 111, 10, '#ffb45a')
            cv.cone(x + dx, 112, 30, 190, '#221608')
        cv.pool(x, 318, 90, 14, '#ffae58', 1.1)
    # Parking direction sign by the curb.
    cv.rect(960, 268, 963, TOP, '#2a2630')
    cv.rect(930, 250, 994, 272, '#14325a')
    cv.rect(931, 251, 993, 252, '#7fa0d0')
    cv.text((962, 261), 'PARKING  >', font(11, 'arialbd'), '#f4f4ff')
    # Curb-side hedge.
    for x in range(0, W, 10):
        h = cv.rng.randrange(5, 9)
        cv.d.ellipse((x - 3, 334 - h, x + 11, 346), '#1d3324')
        cv.d.ellipse((x, 334 - h, x + 7, 340 - h + 4), '#2f5236')
    return cv.finish(120)


# ---------------------------------------------------------------- Rotary Fest
BULBS = ['#ff4f8a', '#fff1c8', '#ffc44a', '#5cf4ff']


def bulb(cv, x, y, c, r=2):
    cv.d.ellipse((x - r - 1, y - r - 1, x + r + 1, y + r + 1), '#120e1c')
    cv.d.ellipse((x - r, y - r, x + r, y + r), c)
    cv.d.point((x - r // 2, y - r // 2), '#ffffff')
    cv.gd.ellipse((x - r * 3, y - r * 3, x + r * 3, y + r * 3), c)


def ferris(cv, cx, cy, R, legs_to):
    steel = '#c8ccd8'
    shadow = '#4a4c62'
    # A-frame legs, lit on one side.
    for side in (-1, 1):
        fx = cx + side * R * .62
        cv.poly([(cx - 5, cy), (cx + 5, cy), (fx + 8 * side + 6, legs_to), (fx + 8 * side - 6, legs_to)], shadow)
        cv.line([(cx, cy), (fx + 8 * side, legs_to)], steel if side < 0 else '#8a8ea4', 3)
        for t in (.35, .65):
            y = cy + (legs_to - cy) * t
            cv.line([(cx + side * (fx - cx) * t * .2, y), (cx + side * abs(fx - cx) * t, y)], '#6a6c84', 2)
    # Spokes in pairs and the trussed rim.
    n = 16
    for i in range(n):
        a = i * 2 * math.pi / n
        for da in (-.02, .02):
            cv.line([(cx, cy), (cx + R * math.cos(a + da), cy + R * math.sin(a + da))], '#9aa0b8', 1)
    for rr, c, w in ((R, steel, 3), (R - 12, '#8a8ea4', 2)):
        cv.d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), outline=c, width=w)
    for i in range(n * 3):
        a = i * 2 * math.pi / (n * 3)
        b = (i + 1) * 2 * math.pi / (n * 3)
        cv.line([(cx + R * math.cos(a), cy + R * math.sin(a)), (cx + (R - 12) * math.cos(b), cy + (R - 12) * math.sin(b))], '#7c8098', 1)
    # Lights chasing along every spoke and round the rim.
    for i in range(n):
        a = i * 2 * math.pi / n
        for k in range(3, 10):
            r = R * k / 10
            bulb(cv, cx + r * math.cos(a), cy + r * math.sin(a), BULBS[(i + k) % 4], 1)
    for i in range(n * 4):
        a = i * 2 * math.pi / (n * 4)
        bulb(cv, cx + (R + 1) * math.cos(a), cy + (R + 1) * math.sin(a), BULBS[i % 4], 1)
    # Hub.
    cv.d.ellipse((cx - 13, cy - 13, cx + 13, cy + 13), '#2a2038')
    cv.d.ellipse((cx - 10, cy - 10, cx + 10, cy + 10), '#ff7a2a')
    cv.light(cx, cy, 16, '#c86a2a', 4)
    # Gondolas hang below the rim pins, shaded with a lit window.
    cols = ['#d62a4a', '#2a9ad6', '#f2b02a', '#36b45a', '#a24ad6', '#f06a2a']
    for i in range(n):
        a = i * 2 * math.pi / n + .1
        px, py = cx + R * math.cos(a), cy + R * math.sin(a)
        c = hexc(cols[i % len(cols)])
        dark = tuple(round(v * .5) for v in c)
        cv.line([(px, py), (px, py + 7)], '#2a2a3a', 2)
        cv.poly([(px - 9, py + 7), (px + 9, py + 7), (px + 11, py + 11), (px - 11, py + 11)], c)
        cv.rect(round(px - 9), round(py + 11), round(px + 9), round(py + 22), dark)
        cv.rect(round(px - 7), round(py + 12), round(px + 7), round(py + 17), '#ffe6b0')
        cv.rect(round(px - 9), round(py + 11), round(px - 7), round(py + 22), c)


def tent(cv, x, w, top, base, stripe, label, sign_col, glowc):
    h = base - top
    peak = top
    eave = top + h * .42
    cream = '#fff0d0'
    # Canopy: alternating stripes, each shaded from peak to eave.
    n = 8
    for i in range(n):
        u0, u1 = i / n, (i + 1) / n
        c = stripe if i % 2 == 0 else cream
        cv.poly([(x + w / 2, peak), (x + u0 * w, eave), (x + u1 * w, eave)], c)
    cv.shade((round(x), round(peak), round(x + w), round(eave) + 1), '#b8a8d8', '#ffffff')
    # Scalloped valance.
    for i in range(n * 2):
        sx = x + i * w / (n * 2)
        c = stripe if (i // 2) % 2 == 0 else cream
        cv.d.pieslice((sx, eave - 6, sx + w / (n * 2), eave + 8), 0, 180, c)
    # Lit booth under the canopy, prizes on the back wall.
    cv.rect(round(x + 4), round(eave + 4), round(x + w - 4), base, '#ffd890')
    cv.vgrad(round(x + 6), round(eave + 6), round(x + w - 6), base - 12, [(0, '#ffdca0'), (1, '#e09050')], 8)
    for k in range(round(x + 10), round(x + w - 14), 12):
        cv.d.ellipse((k, eave + 12, k + 10, eave + 22), cv.rng.choice(['#ff5a8a', '#5ad0ff', '#ffe04a', '#8a5aff', '#5aff8a']))
    cv.rect(round(x), base - 12, round(x + w), base, '#6a2a2a')
    cv.rect(round(x), base - 12, round(x + w), base - 10, '#ffc860')
    cv.light(x + w / 2, eave + 20, round(w * .55), glowc)
    # Sign board over the valance.
    f = font(12, 'impact')
    cv.rect(round(x + w * .15), round(eave - 24), round(x + w * .85), round(eave - 8), '#160f22')
    cv.text((x + w / 2, eave - 16), label, f, sign_col, glow=sign_col)
    for k in range(4):
        bulb(cv, x + w * (.18 + k * .21), eave - 26, BULBS[k], 1)
    # Poles.
    for px in (x + 2, x + w - 4):
        cv.rect(round(px), round(eave), round(px) + 3, base, '#3a2a30')


def crowd(cv, y, n):
    """Fest-goers walking in: heads, shoulders, legs, rim-lit by the midway."""
    for _ in range(n):
        x = cv.rng.randrange(0, W)
        h = cv.rng.randrange(17, 25)
        c = cv.rng.choice(['#1a1424', '#221a2e', '#16121e', '#2a1e30'])
        shirt = cv.rng.choice([c, c, '#3a2440', '#283048', '#40242a'])
        rim = cv.rng.choice(['#ff8a5a', '#ffd07a', '#7ad8ff', '#ff6aa8'])
        hy = y - h
        cv.d.ellipse((x - 2, hy, x + 3, hy + 5), c)
        cv.poly([(x - 4, hy + 6), (x + 5, hy + 6), (x + 4, y - 8), (x - 3, y - 8)], shirt)
        cv.rect(x - 3, y - 8, x, y, c)
        cv.rect(x + 1, y - 8, x + 4, y - 1, c)
        cv.rect(x + 4, hy + 6, x + 5, y - 9, rim)
        cv.d.point((x + 3, hy + 1), rim)
        if cv.rng.random() < .25:  # balloon or cotton candy
            cv.line([(x - 4, hy + 8), (x - 6, hy - 10)], '#8a8a9a', 1)
            cv.d.ellipse((x - 10, hy - 18, x - 2, hy - 9), cv.rng.choice(['#ff4f8a', '#5cf4ff', '#ffc44a', '#ff9ad0']))


def rotaryfest():
    cv = Canvas(seed=20020615)
    cv.vgrad(0, 0, W, 300, [(0, '#0b0820'), (.35, '#2a1446'), (.62, '#7a2a5c'), (.82, '#e2643e'), (1, '#ffb05a')])
    sky = load('textures', 'RFSKY').convert('RGB')
    cloud = ImageChops.multiply(sky, Image.new('RGB', sky.size, (255, 200, 220)))
    mask = sky.convert('L').point(lambda v: 120 if v > 40 else 0)
    base = cv.im.crop((0, 40, W, 40 + sky.height)).convert('RGB')
    cv.im.paste(Image.composite(ImageChops.screen(base, cloud), base, mask), (0, 40))
    for _ in range(90):
        cv.d.point((cv.rng.randrange(W), cv.rng.randrange(56, 150)), cv.rng.choice(['#e8d8ff', '#a898d8']))
    # Lions Park tree line, cooled into silhouettes with warm fringes.
    oak, maple = load('sprites', 'LMILB0'), load('sprites', 'LMILC0')
    for i, x in enumerate(range(-30, W + 40, 62)):
        cv.paste(oak if i % 3 else maple, x + cv.rng.randrange(-10, 10), 268, cv.rng.uniform(.55, .7),
                 tint=(46, 34, 70), flip=i % 2 == 0)
    cv.vgrad(0, 262, W, TOP, [(0, '#203424'), (1, '#15221a')])
    for _ in range(900):
        x, y = cv.rng.randrange(W), cv.rng.randrange(264, TOP)
        cv.d.point((x, y), cv.rng.choice(['#2e4a30', '#1a2c1e', '#3a5a34']))
    # Ferris wheel on the right, swing ride on the left.
    ferris(cv, 846, 166, 118, 300)
    # Swing ride: lit crown, chains and chairs flying out.
    sx, sy = 156, 150
    cv.rect(sx - 4, sy, sx + 4, 300, '#3a3046')
    cv.rect(sx - 2, sy, sx, 300, '#8a80a0')
    cv.poly([(sx - 56, sy + 18), (sx, sy - 18), (sx + 56, sy + 18)], '#d62a4a')
    for k in range(7):
        u = k / 6
        cv.poly([(sx, sy - 18), (sx - 56 + u * 112 - 6, sy + 18), (sx - 56 + u * 112 + 6, sy + 18)], '#fff0d0')
    cv.rect(sx - 58, sy + 18, sx + 58, sy + 26, '#2a2038')
    for k in range(12):
        bulb(cv, sx - 56 + k * 10.2, sy + 22, BULBS[k % 4], 1)
    for k in range(9):
        a = math.pi * (k / 8)
        ex, ey = sx + math.cos(a) * 92, sy + 70 + math.sin(a) * 10
        cv.line([(sx + math.cos(a) * 50, sy + 26), (ex, ey)], '#b0a8c0', 1)
        cv.rect(round(ex - 5), round(ey), round(ex + 5), round(ey + 6), BULBS[k % 4])
    cv.light(sx, sy + 14, 34, '#4a1a34')
    # Game tents along the midway.
    tent(cv, 238, 112, 186, 298, '#c22237', 'RING TOSS', '#ffd060', '#6a3a20')
    tent(cv, 600, 112, 192, 298, '#1f6fd0', 'FUNNEL CAKE', '#7af0ff', '#5a3a20')
    # ROTARY FEST arch over the midway entrance.
    gx0, gx1, gy = 362, 590, 168
    for px in (gx0, gx1 - 10):
        cv.rect(px, gy, px + 10, 300, '#2a1a26')
        cv.rect(px + 2, gy, px + 4, 300, '#ffbb3e')
    cv.rect(gx0 - 6, gy - 6, gx1 + 6, gy + 44, '#c22237')
    cv.rect(gx0 - 2, gy - 2, gx1 + 2, gy + 40, '#160f22')
    cv.text(((gx0 + gx1) / 2, gy + 15), 'ROTARY FEST', font(26, 'impact'), '#ffc64a', glow='#ff9a2a', shadow='#000000')
    cv.text(((gx0 + gx1) / 2, gy + 33), 'LIONS PARK  /  MIDWAY  /  2002', font(10, 'impact'), '#5cf4ff', glow='#2a90a0')
    for x in range(gx0 - 4, gx1 + 6, 9):
        bulb(cv, x, gy - 4, BULBS[(x // 9) % 4], 1)
        bulb(cv, x, gy + 42, BULBS[(x // 9 + 2) % 4], 1)
    # Strings of bulbs swagged between poles across the whole midway.
    poles = [20, 200, 362, 590, 720, 1010]
    for a, b in zip(poles, poles[1:]):
        for k in range(0, 21):
            u = k / 20
            x = a + (b - a) * u
            y = 214 + 20 * math.sin(u * math.pi)
            if k:
                cv.line([(px_, py_), (x, y)], '#2a2030', 1)
            px_, py_ = x, y
            bulb(cv, x, y, BULBS[k % 4], 2)
    for p in poles:
        cv.rect(p - 2, 208, p + 2, 300, '#3a2a30')
    # Beer tent sign and a ticket booth near the curb.
    cv.paste(load('sprites', 'RFBRA0'), 974, 318, .7)
    tix = load('textures', 'RFTIX').resize((150, 70), Image.Resampling.NEAREST)
    cv.im.alpha_composite(tix, (56, 236))
    cv.rect(56, 306, 206, 312, '#3b2531')
    cv.light(131, 268, 50, '#5a2a3a')
    # Midway glow on the grass, then the crowd heading in.
    for x in (160, 294, 476, 656, 846):
        cv.pool(x, 304, 90, 14, '#ff9a5a', 1.1)
    crowd(cv, 330, 46)
    crowd(cv, 342, 30)
    return cv.finish()
