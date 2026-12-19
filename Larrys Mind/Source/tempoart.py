"""Art for the drivable Tempo on Arlington Heights Road (MAP02).

Run from Source with `python -I tempoart.py`. It needs Pillow, plus Impact or
the bundled fonts/Anton-Regular.ttf for the signs. It writes into indexed/:

- sprites LMTV: the parked Tempo in five rotations, cut from Jeff's four-view
  sheet (tempo4.png) and his side profile (tempo.png). Frame A is the clean
  car, frame B the burnt-out wreck.
- graphics for the driver's seat, drawn by TempoDrive in zscript/tempo.zs
  at half size over the 480x270 virtual screen: LMDASH (pillars, roof
  liner, mirror, hood and dashboard), LMWHL0-6 (the zebra-covered steering
  wheel turned from full left to full right), LMFRSH (the pine air
  freshener), LMCRK1-2 (windshield cracks), LMSPL0-2 (splats) and LMSTM
  (radiator steam).
- textures LMCLOSD (ROAD CLOSED barricade board), LMBARR (barricade
  stripes), LMGASS (station canopy sign), LMPUMPF (pump face) and LMSTORE
  (shop front).
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops
import math, os, random

HERE = Path(__file__).resolve().parent
os.chdir(HERE)
R = random.Random(1990)
IDX = Path('indexed')


def font(size):
    for f in ['C:/Windows/Fonts/impact.ttf', str(HERE / 'fonts' / 'Anton-Regular.ttf')]:
        if Path(f).exists():
            return ImageFont.truetype(f, size)
    raise SystemExit('Needs Impact or fonts/Anton-Regular.ttf')


def indexed(im, colors=255):
    """Hard-edged palette image with index 255 transparent."""
    alpha = im.getchannel('A').point(lambda v: 255 if v >= 128 else 0)
    rgb = Image.new('RGB', im.size, (0, 0, 0))
    rgb.paste(im.convert('RGB'), mask=alpha)
    q = rgb.quantize(colors, dither=Image.Dither.NONE)
    pal = (q.getpalette() + [0] * 768)[:colors * 3] + [255, 0, 255] * (256 - colors)
    q.putpalette(pal)
    q.paste(255, mask=alpha.point(lambda v: 0 if v else 255))
    q.info['transparency'] = 255
    return q


def save_sprite(im, name):
    indexed(im, 160).save(IDX / 'sprites' / (name + '.png'), transparency=255)


def save_graphic(im, name):
    indexed(im).save(IDX / 'graphics' / (name + '.png'), transparency=255)


def save_texture(im, name, colors=96):
    im.convert('RGB').quantize(colors, dither=Image.Dither.NONE).save(IDX / 'textures' / (name + '.png'))


def noise(im, amount, box=None, seed=0):
    """Grain like the rest of the hand-shaded art."""
    rnd = random.Random(seed)
    px = im.load()
    x0, y0, x1, y1 = box or (0, 0, im.width, im.height)
    for y in range(y0, y1):
        for x in range(x0, x1):
            p = px[x, y]
            if len(p) == 4 and p[3] == 0:
                continue
            n = rnd.randint(-amount, amount)
            px[x, y] = tuple(max(0, min(255, c + n)) for c in p[:3]) + tuple(p[3:])


# ------------------------------------------------------------------ parked car
# Doom rotation 1 faces the viewer, 3 shows the car's left flank with the nose
# to the viewer's left, 5 is the rear. 2/4 are the three-quarter views and
# 6-8 are their mirror images.
SPRITE_H = 92            # pixels from roof to tyre bottom; Scale 0.5 in game
sheet = Image.open('tempo4.png').convert('RGBA')
side = Image.open('tempo.png').convert('RGBA')
quads = {'A2': (0, 0, 768, 512), 'A4': (768, 0, 1536, 512),
         'A1': (0, 512, 768, 1024), 'A5': (768, 512, 1536, 1024)}


def cut(im):
    a = im.getchannel('A').point(lambda v: 255 if v > 118 else 0)
    im = im.copy()
    im.putalpha(a)
    return im.crop(a.getbbox())


views = {k: cut(sheet.crop(b)) for k, b in quads.items()}
views['A3'] = cut(side)
# One scale for the sheet so the four views stay consistent with each other.
k = SPRITE_H / views['A1'].height
for name in list(views):
    im = views[name]
    s = SPRITE_H / im.height if name == 'A3' else k
    views[name] = im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.Resampling.LANCZOS)


def wreck(im, seed):
    """Burnt shell: soot, blistered paint, blown-out glass."""
    rnd = random.Random(seed)
    out = im.copy()
    px = out.load()
    for y in range(out.height):
        for x in range(out.width):
            r, g, b, a = px[x, y]
            if not a:
                continue
            lum = (r + g + b) / 3
            glass = b > r + 18 and b > 70
            if glass:
                v = rnd.randint(8, 26)
                px[x, y] = (v + 6, v, v, 255)
                continue
            soot = 0.26 + 0.07 * math.sin(x * 0.21 + y * 0.13) + rnd.uniform(-0.06, 0.06)
            v = 10 + lum * max(0.1, soot)
            rust = 1.0 if rnd.random() > 0.93 else 0.0
            px[x, y] = (int(min(255, v * 1.15 + 38 * rust)), int(v * 0.95 + 12 * rust), int(v * 0.85), 255)
    return out


for name, im in views.items():
    for frame, art in (('A', im), ('B', wreck(im, len(name)))):
        tag = 'LMTV' + frame + name[1]
        if name in ('A2', 'A4'):
            tag += frame + str(10 - int(name[1]))
        if name == 'A3':
            tag += frame + '7'
        save_sprite(art, tag)

# ------------------------------------------------------------------ driver's seat
W, H = 960, 540


def poly(d, pts, fill, edge=None, width=3):
    d.polygon(pts, fill=fill)
    if edge:
        d.line(pts + [pts[0]], fill=edge, width=width, joint='curve')


def shade_band(im, box, top, bottom):
    d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = box
    for y in range(y0, y1):
        t = (y - y0) / max(1, y1 - y0 - 1)
        d.line((x0, y, x1, y), fill=tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3)) + (255,))


def dash_art():
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # Hood: the white Tempo hood seen over the dash, catching the sky.
    hood = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    hd = ImageDraw.Draw(hood)
    hood_top = [(int(30 + i * 9.0), int(404 - 56 * math.sin(math.pi * i / 100) ** 0.7)) for i in range(101)]
    hd.polygon(hood_top + [(W, 470), (0, 470)], fill=(226, 230, 238, 255))
    shade = Image.new('RGBA', (W, H))
    shade_band(shade, (0, 360, W, 470), (178, 186, 204), (238, 240, 246))
    hood = Image.composite(shade, hood, hood.getchannel('A'))
    hood.putalpha(Image.new('L', (W, H), 0))
    m = Image.new('L', (W, H), 0)
    ImageDraw.Draw(m).polygon(hood_top + [(W, 470), (0, 470)], fill=255)
    hood.putalpha(m)
    hd = ImageDraw.Draw(hood)
    for i in range(6):          # sky streaks in the paint
        y = 370 + i * 7
        hd.line((300 + i * 30, y, 660 - i * 20, y + 2), fill=(250, 252, 255, 255), width=2)
    for x0, x1 in ((330, 300), (630, 690)):     # the two hood creases
        hd.line((x0, 356, x1, 430), fill=(150, 158, 178, 255), width=3)
        hd.line((x0 + 3, 356, x1 + 3, 430), fill=(252, 252, 255, 255), width=1)
    hd.line(hood_top, fill=(70, 74, 88, 255), width=4)
    hd.line([(p[0], p[1] + 5) for p in hood_top[8:93]], fill=(252, 252, 255, 255), width=2)
    im.alpha_composite(hood)
    # Dashboard face.
    dash_top = [(int(i * 9.6), int(420 - 14 * math.sin(math.pi * i / 100))) for i in range(101)]
    poly(d, dash_top + [(W, H), (0, H)], (44, 43, 48, 255))
    shade_band_im = Image.new('RGBA', (W, H))
    shade_band(shade_band_im, (0, 400, W, H), (58, 57, 63), (26, 25, 29))
    mask = Image.new('L', (W, H), 0)
    ImageDraw.Draw(mask).polygon(dash_top + [(W, H), (0, H)], fill=255)
    im.paste(shade_band_im, (0, 0), mask)
    d = ImageDraw.Draw(im)
    d.line(dash_top, fill=(16, 15, 18, 255), width=4)
    d.line([(x, y + 6) for x, y in dash_top], fill=(78, 77, 84, 255), width=2)
    # Defroster slots along the top.
    for i in range(14):
        x = 380 + i * 22
        d.rounded_rectangle((x, 422, x + 14, 428), 2, fill=(14, 14, 16, 255))
    # Instrument binnacle behind the wheel.
    d.chord((150, 330, 450, 560), 180, 360, fill=(34, 33, 38, 255), outline=(12, 12, 14, 255), width=4)
    d.rectangle((150, 444, 450, 520), fill=(34, 33, 38, 255))
    d.rounded_rectangle((176, 380, 424, 500), 26, fill=(9, 10, 12, 255), outline=(70, 70, 76, 255), width=3)
    # Speedometer, 0-85 mph across 240 degrees. The needle is drawn live.
    cx, cy, r = 300, 438, 50
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(14, 15, 18, 255), outline=(120, 124, 132, 255), width=2)
    for mph in range(0, 86, 5):
        a = math.radians(210 - mph / 85 * 240)
        inner = r - (11 if mph % 10 == 0 else 6)
        d.line((cx + math.cos(a) * inner, cy - math.sin(a) * inner, cx + math.cos(a) * (r - 3), cy - math.sin(a) * (r - 3)),
               fill=(236, 236, 228, 255), width=2 if mph % 10 == 0 else 1)
    small = font(11)
    for mph in range(0, 86, 20):
        a = math.radians(210 - mph / 85 * 240)
        tx, ty = cx + math.cos(a) * (r - 21), cy - math.sin(a) * (r - 21)
        s = str(mph)
        w = d.textlength(s, font=small)
        d.text((tx - w / 2, ty - 7), s, font=small, fill=(236, 236, 228, 255))
    d.text((cx - 11, cy + 14), 'MPH', font=font(9), fill=(190, 190, 184, 255))
    d.ellipse((cx - 5, cy - 5, cx + 5, cy + 5), fill=(60, 60, 64, 255))
    # Engine temperature (the car's damage) right, fuel left.
    for gx, lo, hi in ((392, 'C', 'H'), (208, 'E', 'F')):
        gy, gr = 452, 22
        d.ellipse((gx - gr, gy - gr, gx + gr, gy + gr), fill=(14, 15, 18, 255), outline=(120, 124, 132, 255), width=2)
        for i in range(5):
            a = math.radians(150 - i * 30)
            d.line((gx + math.cos(a) * (gr - 7), gy - math.sin(a) * (gr - 7), gx + math.cos(a) * (gr - 2), gy - math.sin(a) * (gr - 2)),
                   fill=(220, 60, 50, 255) if (lo == 'C' and i == 4) else (230, 230, 224, 255), width=2)
        d.text((gx - gr + 2, gy + 2), lo, font=font(9), fill=(220, 220, 214, 255))
        d.text((gx + gr - 8, gy + 2), hi, font=font(9), fill=(220, 220, 214, 255))
    # Center stack: vents and a cassette radio.
    for vx in (528, 622):
        d.rounded_rectangle((vx, 436, vx + 74, 470), 6, fill=(20, 20, 23, 255), outline=(70, 70, 76, 255), width=2)
        for j in range(5):
            d.line((vx + 6, 443 + j * 6, vx + 68, 443 + j * 6), fill=(54, 54, 60, 255), width=2)
    d.rounded_rectangle((540, 482, 712, 528), 5, fill=(22, 22, 25, 255), outline=(84, 84, 90, 255), width=2)
    d.rectangle((556, 490, 640, 506), fill=(40, 70, 40, 255))
    d.text((562, 489), '104.3 FM', font=font(13), fill=(150, 255, 140, 255))
    d.rectangle((556, 512, 690, 518), fill=(8, 8, 9, 255))        # cassette slot
    for kx in (662, 692):
        d.ellipse((kx - 9, 488, kx + 9, 506), fill=(60, 60, 66, 255), outline=(12, 12, 14, 255), width=2)
    # Glovebox and the passenger side vent.
    d.rounded_rectangle((744, 470, 930, 540), 8, fill=(38, 37, 42, 255), outline=(16, 16, 18, 255), width=3)
    d.rounded_rectangle((812, 482, 862, 492), 3, fill=(70, 70, 76, 255))
    d.rounded_rectangle((850, 436, 924, 462), 6, fill=(20, 20, 23, 255), outline=(70, 70, 76, 255), width=2)
    # Wipers parked at the base of the windshield.
    for a, b in (((150, 426), (470, 400)), ((520, 424), (850, 398))):
        d.line(a + b, fill=(12, 12, 14, 255), width=7)
        d.line((a[0], a[1] - 3, b[0], b[1] - 3), fill=(64, 64, 70, 255), width=2)
    noise(im, 6, (0, 340, W, H), 3)
    d = ImageDraw.Draw(im)
    # A-pillars and roof liner, grey cloth trim.
    trim, edge = (92, 92, 100, 255), (24, 24, 28, 255)
    poly(d, [(0, 0), (178, 0), (66, 300), (22, 420), (0, 432)], trim, edge, 4)
    poly(d, [(0, 0), (120, 0), (30, 300), (0, 360)], (70, 70, 78, 255))
    poly(d, [(870, 0), (W, 0), (W, 412), (938, 400), (928, 300)], trim, edge, 4)
    liner = [(0, 0), (W, 0), (W, 30)] + [(int(W - i * 9.6), int(30 + 20 * math.sin(math.pi * i / 100))) for i in range(101)] + [(0, 30)]
    poly(d, liner, (104, 104, 112, 255), edge, 4)
    d.line((300, 10, 660, 10), fill=(120, 120, 128, 255), width=2)
    d.line((176, 4, 64, 300), fill=(128, 128, 136, 255), width=3)
    d.line((874, 4, 932, 300), fill=(128, 128, 136, 255), width=3)
    noise(im, 9, (0, 0, W, H), 11)
    d = ImageDraw.Draw(im)
    # Rear-view mirror, right of the driver's line of sight.
    d.rounded_rectangle((574, 42, 590, 66), 4, fill=(30, 30, 34, 255))
    d.rounded_rectangle((492, 58, 672, 104), 14, fill=(26, 26, 30, 255))
    glass = Image.new('RGBA', (164, 32))
    shade_band(glass, (0, 0, 164, 32), (96, 132, 186), (190, 150, 120))
    gm = Image.new('L', (164, 32), 0)
    ImageDraw.Draw(gm).rounded_rectangle((0, 0, 163, 31), 10, fill=255)
    im.paste(glass, (500, 65), gm)
    d.line((504, 92, 664, 92), fill=(40, 40, 46, 255), width=3)          # back window frame
    noise(im, 5, (0, 0, W, 110), 4)
    return im


def wheel_art(turn):
    """Zebra-covered wheel, 2x supersampled. turn in degrees, + is left."""
    S = 2
    size = 440 * S
    im = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = size / 2
    ro, ri = 200 * S, 166 * S
    rot = math.radians(turn)
    # Spokes and hub (under the rim).
    for sa in (200, 340, 270):
        a = math.radians(sa) + rot
        x1, y1 = c + math.cos(a) * (ri + 8 * S), c - math.sin(a) * (ri + 8 * S)
        d.line((c, c, x1, y1), fill=(30, 30, 34, 255), width=34 * S)
        d.line((c, c - 6 * S, x1, y1 - 6 * S), fill=(58, 58, 64, 255), width=8 * S)
    pad = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    pd = ImageDraw.Draw(pad)
    pd.rounded_rectangle((c - 78 * S, c - 58 * S, c + 78 * S, c + 62 * S), 34 * S, fill=(36, 36, 40, 255), outline=(12, 12, 14, 255), width=4 * S)
    pd.rounded_rectangle((c - 60 * S, c - 44 * S, c + 60 * S, c + 40 * S), 26 * S, fill=(52, 52, 58, 255))
    pd.ellipse((c - 24 * S, c - 14 * S, c + 24 * S, c + 14 * S), outline=(140, 140, 150, 255), width=3 * S)
    pad = pad.rotate(turn, center=(c, c), resample=Image.Resampling.BICUBIC)
    im.alpha_composite(pad)
    # Rim with the fuzzy zebra cover.
    px = im.load()
    rmid = (ro + ri) / 2
    for y in range(int(c - ro) - 2, int(c + ro) + 2):
        for x in range(int(c - ro) - 2, int(c + ro) + 2):
            dx, dy = x - c, c - y
            rr = math.hypot(dx, dy)
            if ri <= rr <= ro:
                th = math.atan2(dy, dx) - rot
                stripe = math.sin(th * 15 + 2.2 * math.sin(th * 4) + (rr - rmid) / (9 * S))
                fuzz = R.uniform(-0.25, 0.25)
                light = 0.75 + 0.25 * (dy / ro)        # lit from above
                edge = 1 - abs(rr - rmid) / ((ro - ri) / 2)
                if stripe + fuzz > 0.25:
                    v = int(26 + 20 * edge)
                    px[x, y] = (v, v, v + 2, 255)
                else:
                    v = int((176 + 70 * edge) * light)
                    px[x, y] = (v, v, int(v * 0.95), 255)
            elif ro < rr <= ro + 3 * S or ri - 3 * S <= rr < ri:
                px[x, y] = (12, 12, 14, 255)
    return im.resize((440, 440), Image.Resampling.LANCZOS)


def freshener():
    im = Image.new('RGBA', (40, 64), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    tree = [(20, 2), (30, 16), (25, 16), (34, 30), (27, 30), (37, 46), (23, 46), (23, 56), (17, 56), (17, 46), (3, 46), (13, 30), (6, 30), (15, 16), (10, 16)]
    d.polygon(tree, fill=(34, 150, 66, 255), outline=(10, 50, 22, 255))
    d.line((20, 8, 20, 50), fill=(70, 190, 100, 255), width=2)
    d.rectangle((17, 46, 23, 56), fill=(110, 76, 40, 255))
    return im


def cracks(level):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rnd = random.Random(level * 7)
    hubs = [(720, 170)] if level == 1 else [(720, 170), (330, 120), (560, 300)]
    for hx, hy in hubs:
        for _ in range(9 if level == 1 else 12):
            a = rnd.uniform(0, math.tau)
            x, y = hx, hy
            for _ in range(rnd.randint(4, 8)):
                a += rnd.uniform(-0.5, 0.5)
                n = rnd.uniform(14, 34)
                nx, ny = x + math.cos(a) * n, y + math.sin(a) * n
                d.line((x, y + 1, nx, ny + 1), fill=(40, 50, 60, 255), width=1)
                d.line((x, y, nx, ny), fill=(236, 244, 250, 255), width=2)
                x, y = nx, ny
        for ring in (12, 26):
            pts = [(hx + math.cos(t / 10 * math.tau) * ring * rnd.uniform(.7, 1.3), hy + math.sin(t / 10 * math.tau) * ring * rnd.uniform(.7, 1.3)) for t in range(11)]
            d.line(pts, fill=(220, 230, 240, 255), width=1)
    return im


def splat(seed):
    rnd = random.Random(seed)
    im = Image.new('RGBA', (180, 150), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for _ in range(26):
        x, y = rnd.gauss(90, 26), rnd.gauss(60, 20)
        r = rnd.uniform(4, 22)
        d.ellipse((x - r, y - r * .8, x + r, y + r * .8), fill=(rnd.randint(110, 170), 8, 10, 255))
    for _ in range(7):
        x = rnd.uniform(50, 130)
        top = rnd.uniform(60, 80)
        d.line((x, top, x, top + rnd.uniform(20, 66)), fill=(120, 6, 8, 255), width=rnd.randint(3, 6))
    for _ in range(10):
        x, y = rnd.gauss(80, 18), rnd.gauss(52, 12)
        d.ellipse((x - 3, y - 2, x + 3, y + 2), fill=(214, 60, 60, 255))
    return im


def steam():
    im = Image.new('RGBA', (96, 72), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for i in range(14):
        x, y, r = R.gauss(48, 13), R.gauss(38, 9), R.uniform(9, 20)
        v = R.randint(196, 236)
        d.ellipse((x - r, y - r, x + r, y + r), fill=(v, v, v + 4, 255))
    return im


save_graphic(dash_art(), 'LMDASH')
for i, turn in enumerate((60, 40, 20, 0, -20, -40, -60)):
    save_graphic(wheel_art(turn), 'LMWHL%d' % i)
save_graphic(freshener(), 'LMFRSH')
save_graphic(cracks(1), 'LMCRK1')
save_graphic(cracks(2), 'LMCRK2')
for i in range(3):
    save_graphic(splat(i + 5), 'LMSPL%d' % i)
save_graphic(steam(), 'LMSTM')

# ------------------------------------------------------------------ road textures
def sign_band(text, w, h=48, ink=(255, 232, 176), size=27):
    im = Image.new('RGB', (w, h), (12, 10, 10))
    d = ImageDraw.Draw(im)
    for y in (2, h - 5):
        for x in range(0, w, 8):
            d.rectangle((x, y, x + 4, y + 2), fill=ink)
    f = font(size)
    tw = d.textlength(text, font=f)
    d.text(((w - tw) / 2, (h - size) / 2 - 3), text, font=f, fill=ink)
    return im


save_texture(sign_band('GROVE GAS  &  FOOD   /   OPEN 24 HRS', 320, ink=(255, 196, 92)), 'LMGASS')


def stripes(w, h, dark=(30, 24, 22), light=(246, 122, 32), width=16):
    im = Image.new('RGB', (w, h), dark)
    d = ImageDraw.Draw(im)
    for x in range(-h, w + h, width * 2):
        d.polygon([(x, h), (x + width, h), (x + width + h, 0), (x + h, 0)], fill=light)
    return im


bar = Image.new('RGB', (64, 64), (230, 230, 226))
bar.paste(stripes(64, 24, (244, 244, 240), (238, 104, 24), 12), (0, 6))
bar.paste(stripes(64, 24, (244, 244, 240), (238, 104, 24), 12), (0, 34))
ImageDraw.Draw(bar).rectangle((0, 0, 63, 5), fill=(60, 52, 48))
noise(bar, 10, seed=5)
save_texture(bar, 'LMBARR', 48)

closed = Image.new('RGB', (128, 48), (238, 104, 24))
cd = ImageDraw.Draw(closed)
closed.paste(stripes(128, 8, (244, 244, 240), (238, 104, 24), 10), (0, 0))
cd.rectangle((4, 9, 123, 39), fill=(246, 246, 240))
f = font(20)
tw = cd.textlength('ROAD CLOSED', font=f)
cd.text(((128 - tw) / 2, 8), 'ROAD CLOSED', font=f, fill=(16, 14, 14))
note = 'LOCAL TRAFFIC ON FOOT'
nf = font(8)
cd.text(((128 - cd.textlength(note, font=nf)) / 2, 30), note, font=nf, fill=(16, 14, 14))
closed.paste(stripes(128, 8, (244, 244, 240), (238, 104, 24), 10), (0, 40))
noise(closed, 8, seed=6)
save_texture(closed, 'LMCLOSD', 64)

pump = Image.new('RGB', (64, 64), (226, 226, 222))
pd = ImageDraw.Draw(pump)
pd.rectangle((0, 0, 63, 12), fill=(196, 32, 30))
pd.text((6, -1), 'UNLEADED', font=font(11), fill=(255, 255, 255))
pd.rectangle((10, 18, 54, 34), fill=(20, 22, 20))
pd.text((14, 19), '1.09', font=font(12), fill=(250, 120, 40))
pd.rectangle((10, 40, 30, 58), fill=(60, 60, 64))
pd.line((40, 40, 40, 60), fill=(20, 20, 20), width=4)
pd.rectangle((36, 38, 48, 46), fill=(30, 30, 34))
noise(pump, 8, seed=7)
save_texture(pump, 'LMPUMPF', 64)

store = Image.new('RGB', (256, 128), (196, 186, 168))
sd = ImageDraw.Draw(store)
for y in range(0, 128, 8):
    for x in range((y // 8 % 2) * 12, 256, 24):
        sd.rectangle((x, y, x + 22, y + 6), fill=(186 + R.randint(-12, 10), 176 + R.randint(-12, 8), 158 + R.randint(-10, 8)))
sd.rectangle((0, 0, 255, 22), fill=(196, 32, 30))
sd.text((60, -2), 'FOOD  MART', font=font(20), fill=(255, 244, 220))
for x0 in (12, 148):
    sd.rectangle((x0, 34, x0 + 96, 110), fill=(36, 44, 52))
    sd.rectangle((x0 + 4, 38, x0 + 92, 106), fill=(70, 104, 128))
    for k in range(3):
        sd.line((x0 + 10 + k * 26, 40, x0 + 30 + k * 26, 104), fill=(120, 160, 186), width=2)
    sd.text((x0 + 10, 44), 'COLD POP' if x0 < 100 else 'LOTTO', font=font(14), fill=(255, 220, 80))
sd.rectangle((112, 34, 144, 127), fill=(30, 36, 40))
sd.rectangle((116, 38, 140, 127), fill=(76, 108, 130))
noise(store, 8, seed=8)
save_texture(store, 'LMSTORE', 96)
print('Tempo art written to indexed')
