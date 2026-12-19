"""Painted backdrops for the Chapter 2 arrivals (MAP05 to MAP10).

arrivalart.py calls the function for each map; each returns the 1024x344 scene
above the sidewalk at 2x the virtual resolution, painted the same long way as
nightscenes.py (dithered skies, per-panel and per-brick colour, lamp light
pools and bloom) so Chapter 2 sits next to the Chapter 1 drive-ups.

Every stop is a real place on Regional's itinerary, painted from how it looks:
  05 O'Hare Terminal 1 lower-level arrivals, Friday night, under the departures deck
  06 Rosemont: hotel tower, skybridge and the convention center, Saturday morning
  07 Medieval Times on Roselle Road, Schaumburg: the castle at night
  08 Busse Woods (Ned Brown Preserve): brown forest preserve sign, the elk pasture,
     the lake and the company picnic shelter, Sunday afternoon
  09 Regional's glass office tower off Golf Road, Monday 6 AM
  10 Inside Larry's Mind: Chapter 1 melting into itself
"""
from PIL import Image, ImageDraw, ImageChops, ImageFilter
import math

from nightscenes import (Canvas, W, TOP, hexc, font, load, night_sky, precast, brick,
                         parked_car, bulb, crowd, ferris, BULBS)


def mix(a, b, f):
    a, b = hexc(a) if isinstance(a, str) else a, hexc(b) if isinstance(b, str) else b
    return tuple(round(u + (v - u) * f) for u, v in zip(a, b))


def scale(c, k):
    c = hexc(c) if isinstance(c, str) else c
    return tuple(max(0, min(255, round(v * k))) for v in c)


def clouds(cv, y0, y1, tint, n, seed_shift=0, alpha=1.0):
    """Soft cumulus banks: stacked ellipses, lit on top, shaded underneath, dithered edge."""
    layer = Image.new('RGBA', (W, TOP))
    ld = ImageDraw.Draw(layer)
    lit, mid, dark = (scale(tint, 1.0), scale(tint, .86), scale(tint, .7))
    for _ in range(n):
        cx = cv.rng.randrange(-60, W + 60)
        cy = cv.rng.randrange(y0, y1)
        w = cv.rng.randrange(70, 190)
        for k in range(cv.rng.randrange(4, 8)):
            bx = cx + cv.rng.randrange(-w // 2, w // 2)
            by = cy + cv.rng.randrange(-10, 6)
            r = cv.rng.randrange(14, 30)
            ld.ellipse((bx - r * 1.5, by - r, bx + r * 1.5, by + r * .6), dark + (255,))
            ld.ellipse((bx - r * 1.3, by - r * 1.05, bx + r * 1.3, by + r * .25), mid + (255,))
            ld.ellipse((bx - r * 1.0, by - r * 1.1, bx + r * .9, by - r * .3), lit + (255,))
    a = layer.getchannel('A')
    if alpha < 1:
        a = a.point(lambda v: round(v * alpha))
    layer.putalpha(a)
    cv.im.alpha_composite(layer)


def day_sky(cv, y1, stops):
    cv.vgrad(0, 0, W, y1, stops)


def window_grid(cv, x0, y0, x1, y1, cw, ch, frame, glass, lit_p=0.0, lit='#ffd890', gap=2, rng=None):
    rng = rng or cv.rng
    cv.rect(x0, y0, x1, y1, frame)
    for y in range(y0 + gap, y1 - 1, ch):
        for x in range(x0 + gap, x1 - 1, cw):
            on = rng.random() < lit_p
            c = lit if on else glass
            if not on:
                k = rng.uniform(.85, 1.12)
                c = scale(glass, k)
            cv.rect(x, y, min(x1 - 1, x + cw - gap), min(y1 - 1, y + ch - gap), c)
            if on:
                cv.gd.rectangle((x, y, x + cw - gap, y + ch - gap), scale(lit, .35))


def overhead_sign(cv, x0, y0, x1, y1, lines, bg='#1b3f8c', fg='#ffffff', size=13):
    """Blue airport guide sign: white rim, Helvetica-ish text, backlit."""
    cv.rect(x0 - 2, y0 - 2, x1 + 2, y1 + 2, '#0c0c14')
    cv.rect(x0, y0, x1, y1, bg)
    cv.rect(x0 + 2, y0 + 2, x1 - 2, y0 + 3, scale(bg, 1.5))
    h = (y1 - y0) / len(lines)
    for i, s in enumerate(lines):
        cv.text(((x0 + x1) / 2, y0 + h * (i + .5)), s, font(size, 'arialbd'), fg)
    cv.gd.rectangle((x0, y0, x1, y1), scale(bg, .5))


def luggage_cart(cv, x, base, s=1.0):
    c = '#9aa0a8'
    cv.rect(round(x), round(base - 22 * s), round(x + 2), round(base), c)
    cv.rect(round(x), round(base - 4 * s), round(x + 30 * s), round(base - 2 * s), c)
    cv.rect(round(x + 2), round(base - 18 * s), round(x + 26 * s), round(base - 5 * s), '#3a3d48')
    cv.rect(round(x + 4), round(base - 16 * s), round(x + 18 * s), round(base - 6 * s), '#7a2a2a')
    cv.rect(round(x + 14 * s), round(base - 12 * s), round(x + 25 * s), round(base - 6 * s), '#2a4a7a')
    for u in (4, 26):
        cv.d.ellipse((x + u * s - 3, base - 3, x + u * s + 3, base + 2), '#141418')


def person(cv, x, base, h, body, rim=None, bag=None):
    hy = base - h
    cv.d.ellipse((x - 3, hy, x + 3, hy + 6), '#c89878')
    cv.rect(x - 3, hy - 1, x + 3, hy + 2, '#2a1a14')
    cv.poly([(x - 5, hy + 7), (x + 5, hy + 7), (x + 4, base - h * .45), (x - 4, base - h * .45)], body)
    cv.rect(x - 4, round(base - h * .45), x - 1, base, '#1e2230')
    cv.rect(x + 1, round(base - h * .45), x + 4, base, '#1e2230')
    if rim:
        cv.rect(x + 4, hy + 7, x + 5, round(base - h * .45), rim)
    if bag:
        cv.rect(x + 6, base - 12, x + 16, base - 1, bag)
        cv.rect(x + 10, base - 22, x + 11, base - 12, '#8a8a94')


# ================================================================ 05 O'Hare
def ohare():
    cv = Canvas(seed=5)
    night_sky(cv, 150, '#c8603c')
    # Distant airfield: the old control tower, a 737 climbing out with its lights on.
    cv.rect(0, 128, W, 150, '#141024')
    tx, ty = 214, 40
    cv.poly([(tx - 6, 132), (tx + 6, 132), (tx + 4, ty + 26), (tx - 4, ty + 26)], '#2a2638')
    cv.rect(tx - 16, ty + 10, tx + 16, ty + 26, '#3a3650')
    cv.rect(tx - 14, ty + 13, tx + 14, ty + 22, '#7ad0c0')
    cv.gd.rectangle((tx - 14, ty + 13, tx + 14, ty + 22), '#1a4a44')
    cv.rect(tx - 1, ty, tx + 1, ty + 10, '#5a5670')
    cv.light(tx, ty, 4, '#ff3030', 1)
    # 737 climbing to the north-west, nose up.
    px, py = 760, 62
    a = math.radians(-12)
    def rot(u, v):
        return (px + u * math.cos(a) - v * math.sin(a), py + u * math.sin(a) + v * math.cos(a))
    hull = [rot(*p) for p in [(-60, -4), (50, -5), (60, -1), (52, 4), (-58, 4), (-66, -16), (-56, -16), (-48, -4)]]
    cv.poly(hull, '#2c3040')
    cv.poly([rot(*p) for p in [(-8, 0), (10, 0), (-22, 20), (-30, 20)]], '#20232f')
    cv.poly([rot(*p) for p in [(-50, -2), (-40, -2), (-56, 8), (-62, 8)]], '#20232f')
    for u in range(-44, 46, 6):
        x_, y_ = rot(u, -1)
        cv.d.point((x_, y_), '#ffe6a8')
    for (u, v), c in (((60, 0), '#ffffff'), ((-26, 20), '#30ff60'), ((-64, -16), '#ffffff'), ((10, 4), '#ff3030')):
        x_, y_ = rot(u, v)
        cv.light(x_, y_, 9 if c == '#ffffff' else 5, c, 1)
    lx, ly = rot(62, 1)
    cv.gd.polygon([(lx, ly), (lx + 150, ly - 40), (lx + 160, ly - 10)], '#3a3628')
    # Terminal 1's barrel-vaulted roof: glass and white steel arches, lit from inside.
    roof_y = 150
    for k, (x0, x1) in enumerate([(-40, 330), (320, 700), (690, 1070)]):
        cx, rx = (x0 + x1) / 2, (x1 - x0) / 2
        before = cv.im.copy()
        cv.vgrad(round(max(0, x0)), roof_y - 70, round(min(W, x1)), roof_y, [(0, '#14264a'), (.5, '#2a5a9a'), (.85, '#6aa8d8'), (1, '#ffd8a0')], 10)
        vault = Image.new('L', (W, TOP))
        ImageDraw.Draw(vault).pieslice((x0, roof_y - 70, x1, roof_y + 70), 180, 360, 255)
        cv.im = Image.composite(cv.im, before, vault)
        cv.d = ImageDraw.Draw(cv.im)
        for i in range(1, 12):
            u = i / 12
            ang = math.pi * (1 + u)
            cv.line([(cx, roof_y), (cx + rx * math.cos(ang), roof_y + 70 * math.sin(ang))], '#a8c0e0', 1)
        for rr in (1.0, .78, .55):
            cv.d.arc((cx - rx * rr, roof_y - 70 * rr, cx + rx * rr, roof_y + 70 * rr), 180, 360, '#e8f0ff' if rr == 1.0 else '#b8c8e0', 2)
        cv.gd.pieslice((x0, roof_y - 70, x1, roof_y + 70), 180, 360, '#14304a')
    # The departures deck: thick concrete slab with railings and a row of headlights on it.
    cv.vgrad(0, 150, W, 186, [(0, '#5a5664'), (.2, '#8a8494'), (.25, '#3a3644'), (1, '#24202c')], 8)
    cv.rect(0, 150, W, 153, '#b0aab8')
    for x in range(0, W, 8):
        cv.rect(x, 140, x + 1, 150, '#6a6676')
    cv.rect(0, 139, W, 141, '#9a96a6')
    for x in range(40, W, 140):
        cv.light(x, 146, 6, '#fff2c0', 2)
        cv.light(x + 16, 146, 6, '#fff2c0', 2)
        cv.light(x + 90, 147, 4, '#ff2a2a', 1)
    # Underneath: the covered arrivals curb, ceiling coffers and fluorescent tubes.
    cv.vgrad(0, 186, W, 214, [(0, '#1a1822'), (1, '#2c2a36')], 6)
    for x in range(20, W, 96):
        cv.rect(x, 196, x + 50, 199, '#f4fbff')
        cv.light(x + 25, 198, 26, '#5a7a8a')
    # Terminal wall: glass curtain wall with mullions, warm baggage claim behind it.
    cv.vgrad(0, 214, W, 316, [(0, '#c8a878'), (.5, '#e8c490'), (1, '#a07c58')], 10)
    for x in range(0, W, 44):
        cv.rect(x, 214, x + 3, 316, '#3a3a46')
    cv.rect(0, 250, W, 253, '#3a3a46')
    # Carousels and travellers inside, silhouetted against the claim hall.
    for x in (150, 520, 860):
        cv.rect(x - 70, 290, x + 70, 300, '#5a5664')
        cv.rect(x - 70, 288, x + 70, 290, '#9a96a6')
    for x in range(30, W, 37):
        person(cv, x + cv.rng.randrange(-8, 8), 312, cv.rng.randrange(28, 36),
               cv.rng.choice(['#3a2a3a', '#2a3a5a', '#5a3a2a', '#3a4a3a']),
               bag=cv.rng.choice([None, '#3a3a48', '#6a2a2a']))
    cv.shade((0, 214, W, 316), '#9a9ab8', '#ffffff')
    # Sliding doors, numbered like the real ones.
    for i, x in enumerate((96, 330, 600, 860)):
        cv.rect(x - 34, 262, x + 34, 316, '#fff0cc')
        cv.rect(x - 1, 262, x + 1, 316, '#5a5a66')
        cv.rect(x - 36, 256, x + 36, 262, '#2a2a34')
        cv.text((x, 259), 'DOOR  %d' % (i * 2 + 1), font(9, 'arialbd'), '#ffffff')
        cv.pool(x, 330, 70, 12, '#ffd8a0', .9)
    # Concrete columns holding up the deck.
    for x in (0, 216, 470, 730, 990):
        cv.rect(x, 186, x + 26, 344, '#6a6672')
        cv.rect(x, 186, x + 5, 344, '#8a8694')
        cv.rect(x + 21, 186, x + 26, 344, '#3e3a46')
        cv.rect(x, 300, x + 26, 304, '#f2c218')
        for y in range(304, 344, 10):
            cv.rect(x, y, x + 26, y + 5, '#1a1a1e')
            cv.rect(x, y + 5, x + 26, y + 10, '#f2c218')
    # The overhead guide signs everyone reads: terminal, airline, claim.
    overhead_sign(cv, 270, 218, 452, 248, ['TERMINAL  1', 'BAGGAGE CLAIM  1 - 9'], size=12)
    overhead_sign(cv, 520, 218, 690, 248, ['UNITED', 'ARRIVALS'], size=13)
    overhead_sign(cv, 772, 222, 946, 246, ['TAXI   /   SHUTTLES   >'], size=11)
    # Skycap podium, carts and a waiting cab at the curb.
    luggage_cart(cv, 120, 340, 1.2)
    luggage_cart(cv, 640, 338, 1.1)
    cv.rect(900, 300, 930, 340, '#2a3a6a')
    cv.rect(898, 296, 932, 302, '#ffffff')
    cv.text((915, 318), 'SKY', font(8, 'arialbd'), '#ffffff')
    cv.text((915, 328), 'CAP', font(8, 'arialbd'), '#ffffff')
    cab = '#f2c21a'
    parked_car(cv, 370, 342, 86, cab)
    cv.rect(406, 312, 420, 317, '#202020')
    cv.text((413, 314), 'TAXI', font(6, 'arialbd'), '#f2c21a')
    return cv.finish(150)


# ================================================================ 06 Rosemont
def rosemont():
    cv = Canvas(seed=6)
    day_sky(cv, 300, [(0, '#2a5aa8'), (.45, '#5e92d2'), (.8, '#a8c8e6'), (1, '#f2dcb4')])
    clouds(cv, 70, 170, '#fff6ec', 11)
    # Plane on final approach over Rosemont, gear down.
    px, py = 860, 70
    cv.poly([(px - 46, py), (px + 40, py - 2), (px + 48, py + 2), (px + 40, py + 6), (px - 44, py + 6), (px - 50, py - 10), (px - 42, py - 10)], '#e8ecf2')
    cv.rect(px - 44, py + 4, px + 44, py + 6, '#2a4a9a')
    cv.poly([(px - 6, py + 4), (px + 8, py + 4), (px - 14, py + 16), (px - 22, py + 16)], '#b0b8c4')
    cv.rect(px + 4, py + 6, px + 5, py + 11, '#3a3a40')
    cv.rect(px - 10, py + 6, px - 9, py + 11, '#3a3a40')
    for u in range(-36, 36, 5):
        cv.d.point((px + u, py + 1), '#3a4a6a')
    # Hotel tower on the left: concrete frame, bronze glass, rooftop sign.
    hx0, hx1, hy = 30, 290, 60
    window_grid(cv, hx0, hy, hx1, 300, 13, 10, '#b4aa9c', '#5a6a7c', .05, '#e8f0ff')
    cv.shade((hx0, hy, hx1, 300), '#ffffff', '#b8b0c0')
    for x in range(hx0, hx1, 52):
        cv.rect(x, hy, x + 4, 300, '#d8d0c0')
    cv.rect(hx0 - 6, hy - 10, hx1 + 6, hy, '#d8d0c0')
    cv.rect(hx0 + 60, hy - 26, hx1 - 60, hy - 10, '#2a2a34')
    cv.text(((hx0 + hx1) / 2, hy - 18), 'ROSEMONT  HOTEL  &  TOWERS', font(10, 'arialbd'), '#f2f2ff')
    # Convention center on the right: long low hall, white panels, a glass entry.
    cx0 = 470
    precast(cv, cx0, 170, W, 300, '#d8d4cc', 60, [184, 280])
    cv.rect(cx0, 160, W, 172, '#8a8c94')
    cv.rect(cx0, 168, W, 170, '#eeeeea')
    cv.shade((cx0, 160, W, 300), '#e8eef8', '#ffffff')
    cv.vgrad(620, 196, 900, 300, [(0, '#3a6a9a'), (.6, '#6aa0c8'), (1, '#2a4a6a')], 8)
    for x in range(620, 901, 28):
        cv.rect(x, 196, x + 2, 300, '#d8dce4')
    cv.rect(620, 240, 900, 242, '#d8dce4')
    cv.rect(600, 186, 920, 196, '#e8e8ea')
    cv.text((760, 178), 'ROSEMONT  CONVENTION  CENTER', font(13, 'arialbd'), '#2a3a5a')
    # The skybridge across River Road from hotel to hall.
    cv.rect(hx1, 150, cx0, 182, '#c4c8d0')
    cv.vgrad(hx1, 156, cx0, 176, [(0, '#5a8ab8'), (1, '#2a4a6a')], 6)
    for x in range(hx1, cx0, 20):
        cv.rect(x, 156, x + 2, 176, '#e8ecf2')
    for x in (330, 430):
        cv.rect(x, 182, x + 14, 300, '#a8a8b0')
    # The kickoff banner hung across the convention center glass.
    bx0, bx1, by0, by1 = 636, 884, 206, 262
    cv.rect(bx0, by0, bx1, by1, '#0e1430')
    cv.rect(bx0, by0, bx1, by0 + 4, '#ffbb3e')
    cv.rect(bx0, by1 - 4, bx1, by1, '#ffbb3e')
    for x in range(bx0 + 6, bx1 - 6, 14):
        cv.rect(x, by0 + 6, x + 7, by0 + 7, '#ffbb3e')
    cv.text(((bx0 + bx1) / 2, by0 + 24), 'REGIONAL  KICKOFF  2002', font(20, 'impact'), '#ffffff', shadow='#000000')
    cv.text(((bx0 + bx1) / 2, by0 + 44), 'SYNERGY  /  ACCOUNTABILITY  /  RESULTS', font(10, 'impact'), '#ffbb3e')
    # Flags on poles in front of the hall, all hanging the same way in the breeze.
    flags = [('#b22234', '#ffffff'), ('#2a4ab8', '#ffffff'), ('#0e1430', '#ffbb3e')]
    for i, x in enumerate((500, 545, 590)):
        cv.rect(x, 170, x + 2, 300, '#d0d0d8')
        a, b = flags[i]
        cv.rect(x + 2, 172, x + 34, 192, a)
        for y in range(174, 192, 6):
            cv.rect(x + 2, y, x + 34, y + 2, b)
    # Plaza: planters, lanyard crowd heading in.
    cv.vgrad(0, 300, W, TOP, [(0, '#b8b0a4'), (1, '#8a8478')], 6)
    for x in range(0, W, 40):
        cv.rect(x, 300, x + 1, TOP, '#9a9488')
    for x in (60, 250, 440, 940):
        cv.rect(x - 24, 312, x + 24, 330, '#6a5e52')
        cv.rect(x - 24, 312, x + 24, 314, '#a89a8a')
        oak = load('sprites', 'LMILB0')
        cv.paste(oak, x, 316, .32)
    for x in range(470, W, 26):
        xx = x + cv.rng.randrange(-8, 8)
        person(cv, xx, 336, cv.rng.randrange(28, 34), cv.rng.choice(['#2a2a3a', '#4a5a7a', '#e8e8e8', '#6a2a3a']))
        cv.line([(xx - 3, 336 - 28), (xx, 336 - 18)], '#c22237', 1)
        cv.rect(xx - 1, 336 - 19, xx + 2, 336 - 15, '#ffffff')
    out = cv.finish(60)
    return out


# ================================================================ 07 Medieval Times
def ashlar(cv, x0, y0, x1, y1, stone, bw=22, bh=11):
    """Big dressed stone blocks: mortar line, lit top edge, shaded bottom, per-block colour."""
    cv.rect(x0, y0, x1, y1, scale(stone, .55))
    for row, y in enumerate(range(y0, y1 - 4, bh)):
        off = (bw // 2) * (row & 1)
        for xx in range(x0 - off, x1, bw):
            a, b = max(x0, xx + 1), min(x1, xx + bw - 1)
            if b <= a:
                continue
            c = scale(stone, cv.rng.uniform(.84, 1.08))
            yb = min(y1, y + bh - 1)
            cv.rect(a, y + 1, b, yb, c)
            cv.rect(a, y + 1, b, y + 2, scale(c, 1.14))
            cv.rect(a, yb - 1, b, yb, scale(c, .8))
            for _ in range(2):
                cv.d.point((cv.rng.randrange(a, b), cv.rng.randrange(y + 2, yb)), scale(c, .88))


def tower(cv, x, w, top, base, stone, flag=None):
    ashlar(cv, x, top, x + w, base, stone)
    # crenellations
    for xx in range(x - 4, x + w + 4, 12):
        cv.rect(xx, top - 12, xx + 7, top, scale(stone, 1.05))
    cv.rect(x - 4, top - 2, x + w + 4, top + 4, scale(stone, .8))
    if flag:
        cv.rect(x + w // 2, top - 50, x + w // 2 + 2, top - 12, '#3a2a20')
        a, b = flag
        pts = [(x + w // 2 + 2, top - 50), (x + w // 2 + 34, top - 44), (x + w // 2 + 2, top - 36)]
        cv.poly(pts, a)
        cv.poly([(x + w // 2 + 2, top - 46), (x + w // 2 + 20, top - 43), (x + w // 2 + 2, top - 40)], b)


def medieval_times():
    cv = Canvas(seed=7)
    night_sky(cv, 300, '#7a3a5a')
    stone = '#cdb894'
    # Curtain wall and gatehouse, sand-coloured block, like the Roselle Road castle.
    # Floodlight beams raking the sky behind the towers.
    for x, ang in ((180, -.25), (512, 0.0), (840, .25)):
        cv.gd.polygon([(x - 6, 300), (x + 6, 300), (x + 260 * math.sin(ang) + 60, 0), (x + 260 * math.sin(ang) - 60, 0)], '#1c1830')
    ashlar(cv, 60, 150, 964, 300, stone)
    for x in range(56, 968, 14):
        cv.rect(x, 138, x + 8, 150, scale(stone, 1.04))
    cv.rect(56, 148, 968, 153, scale(stone, .78))
    tower(cv, 30, 70, 104, 300, stone, ('#c22237', '#ffd23a'))
    tower(cv, 924, 70, 104, 300, stone, ('#ffd23a', '#c22237'))
    tower(cv, 330, 60, 90, 300, stone, ('#1f4fb0', '#ffd23a'))
    tower(cv, 634, 60, 90, 300, stone, ('#1f8a3a', '#ffd23a'))
    tower(cv, 450, 124, 60, 300, stone, ('#c22237', '#ffd23a'))
    # Arrow slits and the arched main entrance with a portcullis.
    for x in (64, 360, 664, 958):
        cv.rect(x - 2, 160, x + 2, 186, '#1a120e')
        cv.light(x, 172, 5, '#c87a2a')
    door = [(482, 300), (482, 230), (512, 206), (542, 230), (542, 300)]
    cv.poly(door, '#2a1a12')
    cv.poly([(486, 300), (486, 232), (512, 212), (538, 232), (538, 300)], '#ffb860')
    for x in range(488, 538, 8):
        cv.rect(x, 214, x + 2, 300, '#2a1a12')
    for y in range(230, 300, 10):
        cv.rect(486, y, 538, y + 2, '#2a1a12')
    cv.light(512, 262, 40, '#a8582a')
    # Striped pennants hanging off the curtain wall between the towers.
    for x in range(120, 320, 42):
        for xs in (x, x + 520):
            cv.rect(xs, 156, xs + 22, 208, '#c22237')
            for k in range(1, 4):
                cv.rect(xs + k * 5, 156, xs + k * 5 + 2, 208, '#ffd23a')
            cv.poly([(xs, 208), (xs + 11, 220), (xs + 22, 208)], '#c22237')
    # Floodlights wash the stone up from the lawn: warm at the base, fading up.
    cv.shade((0, 40, W, 300), '#5a5078', '#ffe6c0')
    for x in (130, 300, 512, 720, 900):
        cv.pool(x, 290, 110, 120, '#ff9a48', .7)
    # Torches either side of the gate.
    for x in (466, 558):
        cv.rect(x - 2, 236, x + 2, 260, '#3a2a1a')
        cv.light(x, 232, 14, '#ff8a20', 3)
        cv.poly([(x - 4, 234), (x, 220), (x + 4, 234)], '#ffd060')
    # Lawn and the roadside sign on its stone base.
    cv.vgrad(0, 300, W, TOP, [(0, '#1e3420'), (1, '#142416')], 6)
    for _ in range(700):
        cv.d.point((cv.rng.randrange(W), cv.rng.randrange(302, TOP)), cv.rng.choice(['#2a4a2a', '#1a2c1a']))
    sx0, sx1, sy0, sy1 = 704, 980, 238, 300
    for y in range(sy1, 330, 7):
        for x in range(sx0 + 40 - 6 * ((y // 7) & 1), sx1 - 40, 12):
            cv.rect(max(sx0 + 40, x), y, min(sx1 - 40, x + 11), y + 6, scale('#8a7a68', cv.rng.uniform(.85, 1.1)))
    cv.rect(sx0, sy0, sx1, sy1, '#2a0e14')
    cv.rect(sx0 + 3, sy0 + 3, sx1 - 3, sy1 - 3, '#7a1424')
    cv.rect(sx0 + 3, sy0 + 3, sx1 - 3, sy0 + 5, '#ffd23a')
    cv.rect(sx0 + 3, sy1 - 5, sx1 - 3, sy1 - 3, '#ffd23a')
    cv.text(((sx0 + sx1) / 2, sy0 + 22), 'MEDIEVAL TIMES', font(22, 'georgiab', 'timesbd'), '#ffd23a', glow='#a06a10', shadow='#000000')
    cv.text(((sx0 + sx1) / 2, sy0 + 46), 'DINNER  &  TOURNAMENT', font(11, 'impact'), '#fff0d0', glow='#5a3a20')
    for x in (sx0 + 20, sx1 - 20):
        cv.light(x, sy1 + 22, 10, '#ffcf80', 2)
        cv.cone(x, sy1 + 20, 30, -60, '#2a1a0a')
    # Lot lights and a couple of cars with the shield pennant on the antenna.
    for x in (60, 260):
        cv.rect(x - 2, 200, x + 2, 330, '#2a2630')
        cv.rect(x - 12, 196, x + 12, 202, '#2a2630')
        cv.light(x, 203, 10, '#ffb45a', 2)
        cv.pool(x, 330, 80, 12, '#ffae58')
    for i, x in enumerate((96, 180, 300, 390)):
        parked_car(cv, x, 332, 62, ['#5a1a22', '#c7c2b2', '#1e3d6a', '#2a2a30'][i], flip=i % 2 == 1)
    return cv.finish(150)


# ================================================================ 08 Busse Woods
def preserve_sign(cv, x0, y0, x1, y1):
    """Cook County forest preserve sign: brown routed boards, cream letters, timber posts."""
    for x in (x0 + 16, x1 - 26):
        cv.rect(x, y0 - 6, x + 10, 330, '#4a3020')
        cv.rect(x, y0 - 6, x + 3, 330, '#6a4a30')
    cv.rect(x0, y0, x1, y1, '#4a2e1c')
    for y in range(y0 + 2, y1, 6):
        cv.rect(x0 + 2, y, x1 - 2, y + 1, '#5a3a24')
    cv.rect(x0, y0, x1, y0 + 3, '#6e4a30')
    cv.rect(x0, y1 - 3, x1, y1, '#2e1a10')
    cv.text(((x0 + x1) / 2, y0 + 14), 'FOREST  PRESERVES  OF  COOK  COUNTY', font(8, 'arialbd'), '#f2e6c8')
    cv.text(((x0 + x1) / 2, y0 + 34), 'NED BROWN PRESERVE', font(16, 'georgiab', 'timesbd'), '#f6ead0', shadow='#1a0e08')
    cv.text(((x0 + x1) / 2, y0 + 54), 'BUSSE WOODS', font(13, 'georgiab', 'timesbd'), '#e8c878', shadow='#1a0e08')


def busse_woods():
    cv = Canvas(seed=8)
    day_sky(cv, 260, [(0, '#3a6ac0'), (.5, '#6a9ad8'), (.85, '#b0d0ee'), (1, '#e6eef0')])
    clouds(cv, 60, 160, '#ffffff', 13)
    oak, maple, elk = load('sprites', 'LMILB0'), load('sprites', 'LMILC0'), load('sprites', 'LMILA0')
    # Far shore tree line across Busse Lake, hazed blue.
    for i, x in enumerate(range(-30, W + 40, 44)):
        cv.paste(oak, x + cv.rng.randrange(-8, 8), 214, cv.rng.uniform(.38, .5),
                 tint=(150, 175, 200), flip=i % 2 == 0)
    # The lake: sky reflected, broken by ripples.
    cv.vgrad(0, 210, W, 246, [(0, '#8ab4d8'), (1, '#4a7aa8')], 8)
    for _ in range(260):
        x, y = cv.rng.randrange(W), cv.rng.randrange(212, 246)
        w = cv.rng.randrange(4, 18)
        cv.rect(x, y, x + w, y + 1, cv.rng.choice(['#c8e0f4', '#3a6a98', '#a8cce8']))
    # Pontoon at the boat launch.
    cv.rect(120, 232, 200, 238, '#d8d8d0')
    cv.rect(124, 224, 196, 232, '#2a6a4a')
    cv.rect(126, 218, 194, 220, '#e8e8e0')
    # Near bank: grass meadow, the elk pasture fence with the herd behind it.
    cv.vgrad(0, 244, W, TOP, [(0, '#6a9a3a'), (.5, '#4e8030'), (1, '#3a6a26')], 8)
    for _ in range(1600):
        x, y = cv.rng.randrange(W), cv.rng.randrange(246, TOP)
        cv.rect(x, y, x + 1, y + cv.rng.randrange(1, 4), cv.rng.choice(['#7aaa44', '#3a6a26', '#8aba54', '#4a7a2e']))
    # Big oaks framing the scene.
    for x, b, s, f in [(-10, 300, 1.05, False), (300, 268, .7, True), (690, 270, .68, False), (1020, 300, 1.1, True)]:
        cv.paste(oak, x, b, s, flip=f)
    # Elk pasture: tall woven-wire fence on timber posts, elk grazing behind it.
    fy0, fy1 = 254, 290
    for i, x in enumerate((60, 150, 230)):
        cv.paste(elk, x, 286, .55 + .05 * (i % 2), flip=i == 1)
    for x in range(0, 330, 36):
        cv.rect(x, fy0, x + 4, fy1, '#6a5038')
    for y in range(fy0 + 2, fy1, 5):
        cv.rect(0, y, 330, y + 1, '#b8b8b0')
    for x in range(0, 330, 6):
        cv.rect(x, fy0 + 2, x + 1, fy1, '#9a9a94')
    cv.rect(206, 230, 304, 252, '#3a2a1c')
    cv.rect(208, 232, 302, 250, '#5a3a26')
    cv.text((255, 241), 'ELK  PASTURE', font(10, 'arialbd'), '#f2e6c8')
    cv.rect(252, 252, 256, 262, '#3a2a1c')
    # Picnic shelter with the company banner, grills smoking, tables and coolers.
    sx0, sx1 = 520, 860
    cv.poly([(sx0 - 20, 214), ((sx0 + sx1) / 2, 176), (sx1 + 20, 214)], '#6a3a26')
    for k in range(0, 18):
        u = k / 17
        cv.line([(sx0 - 20 + u * (sx1 - sx0 + 40), 214), ((sx0 + sx1) / 2, 176)], '#5a2e1c', 1)
    cv.rect(sx0 - 22, 212, sx1 + 22, 218, '#4a2a18')
    for x in range(sx0, sx1 + 1, 68):
        cv.rect(x, 218, x + 6, 296, '#7a5a3a')
        cv.rect(x, 218, x + 2, 296, '#9a7a52')
    cv.shade((sx0 - 20, 218, sx1 + 20, 296), '#7a8a7a', '#c8d0c0')
    bx0, bx1 = 560, 820
    cv.rect(bx0, 222, bx1, 252, '#ffffff')
    cv.rect(bx0, 222, bx1, 226, '#c22237')
    cv.rect(bx0, 248, bx1, 252, '#c22237')
    cv.text(((bx0 + bx1) / 2, 237), 'MANDATORY  COMPANY  PICNIC', font(14, 'impact'), '#0e1430')
    for x in (bx0 + 4, bx1 - 4):
        cv.line([(x, 222), (x - 4, 218)], '#e8e8e8', 1)
    for x in (560, 660, 760):
        cv.rect(x - 34, 276, x + 34, 282, '#9a6a3e')
        cv.rect(x - 30, 282, x - 26, 296, '#6a4a2a')
        cv.rect(x + 26, 282, x + 30, 296, '#6a4a2a')
        for k in range(-30, 31, 6):
            cv.rect(x + k, 276, x + k + 2, 278, '#c22237' if (k // 6) % 2 else '#ffffff')
    # Grills on posts, charcoal glow and smoke rising.
    for x in (470,):
        cv.rect(x - 2, 270, x + 2, 300, '#2a2a2a')
        cv.rect(x - 16, 260, x + 16, 272, '#1a1a1a')
        cv.rect(x - 14, 258, x + 14, 261, '#ff6a20')
        cv.light(x, 259, 8, '#8a2a00')
        for k in range(8):
            r = 6 + k * 3
            cv.d.ellipse((x - r + k * 4, 250 - k * 14 - r, x + r + k * 4, 250 - k * 14 + r // 2),
                         scale('#e8e8ec', 1 - k * .03))
    # Coolers and lawn chairs.
    cv.rect(610, 300, 632, 314, '#1f4fb0'); cv.rect(610, 300, 632, 304, '#ffffff')
    cv.rect(720, 302, 740, 314, '#c22237'); cv.rect(720, 302, 740, 305, '#ffffff')
    # The limo: long and black, idling by the shelter, door open.
    lx, lb, lw = 70, 300, 170
    h = 26
    cv.poly([(lx, lb - 10), (lx + 8, lb - h + 10), (lx + 40, lb - h + 6), (lx + 52, lb - h), (lx + lw - 50, lb - h),
             (lx + lw - 34, lb - h + 10), (lx + lw, lb - h + 14), (lx + lw, lb - 4), (lx, lb - 4)], '#14141a')
    cv.rect(lx + 56, lb - h + 3, lx + lw - 54, lb - h + 13, '#2a3a4a')
    for x in range(lx + 90, lx + lw - 60, 40):
        cv.rect(x, lb - h + 3, x + 2, lb - h + 13, '#14141a')
    cv.line([(lx + 4, lb - 20), (lx + lw - 2, lb - 20)], '#5a5a6a', 1)
    cv.rect(lx + lw - 6, lb - h + 16, lx + lw, lb - h + 20, '#fff4c0')
    for u in (40, lw - 40):
        cv.d.ellipse((lx + u - 12, lb - 18, lx + u + 12, lb + 4), '#0a0a0e')
        cv.d.ellipse((lx + u - 6, lb - 12, lx + u + 6, lb - 2), '#8a8a94')
    preserve_sign(cv, 806, 246, 1018, 312)
    return cv.finish(40)


# ================================================================ 09 Regional office
def regional_office():
    cv = Canvas(seed=9)
    # Monday, 6 AM: deep blue overhead, a thin orange line in the east.
    cv.vgrad(0, 0, W, 300, [(0, '#0a1030'), (.4, '#1e2a5a'), (.75, '#7a4a6a'), (.9, '#f08a4a'), (1, '#ffd08a')])
    for _ in range(80):
        cv.d.point((cv.rng.randrange(W), cv.rng.randrange(56, 120)), cv.rng.choice(['#c8c8f0', '#8a8ac8']))
    # Low suburban skyline behind: other office boxes, a water tower.
    for x0, w_, h_ in [(0, 120, 60), (110, 90, 40), (720, 140, 50), (860, 170, 70)]:
        cv.rect(x0, 300 - h_, x0 + w_, 300, '#1a1a34')
        for y in range(300 - h_ + 6, 300, 8):
            for x in range(x0 + 4, x0 + w_ - 4, 9):
                if cv.rng.random() < .15:
                    cv.rect(x, y, x + 5, y + 3, '#ffd890')
    # The tower: blue-green reflective glass, 30 floors, mullions catching the dawn.
    tx0, tx1, ty = 330, 690, 40
    floors = 30
    fh = (300 - ty) / floors
    for i in range(floors):
        y0 = ty + i * fh
        f = i / floors
        glass = mix('#5a7aa0', '#1e3050', f)
        cv.rect(tx0, round(y0), tx1, round(y0 + fh), glass)
        # dawn reflected on the east (right) half
        cv.rect((tx0 + tx1) // 2, round(y0), tx1, round(y0 + fh), mix(glass, '#f0a070', .35 * (1 - f)))
        cv.rect(tx0, round(y0 + fh) - 1, tx1, round(y0 + fh), '#9aaac0')
    for x in range(tx0, tx1 + 1, 18):
        cv.rect(x, ty, x + 1, 300, '#2a3a54')
    # A few early lights on, and the corner office on top blazing.
    for _ in range(26):
        fl = cv.rng.randrange(4, floors)
        x = tx0 + cv.rng.randrange(0, (tx1 - tx0) // 18) * 18 + 2
        y = ty + fl * fh + 1
        cv.rect(x, round(y), x + 15, round(y + fh - 2), '#ffe0a0')
        cv.gd.rectangle((x, y, x + 15, y + fh - 2), '#3a2a10')
    cv.rect(tx1 - 90, ty + 1, tx1, round(ty + fh * 2), '#fff0c0')
    cv.light(tx1 - 45, ty + 8, 40, '#6a4a20')
    cv.rect(tx1 - 70, round(ty + 2), tx1 - 66, round(ty + fh * 2), '#2a1a10')    # a silhouette at the window
    cv.d.ellipse((tx1 - 72, ty + 2, tx1 - 64, ty + 8), '#2a1a10')
    # Roof: mechanical penthouse, helipad, helicopter.
    cv.rect(tx0 - 4, ty - 6, tx1 + 4, ty, '#3a4a64')
    cv.rect(tx0 + 40, ty - 26, tx0 + 160, ty - 6, '#2a3044')
    cv.rect(tx0 + 40, ty - 26, tx0 + 160, ty - 24, '#6a7a94')
    cv.rect(tx0 + 220, ty - 10, tx1 - 30, ty - 6, '#4a5468')
    hx = tx0 + 260
    cv.d.ellipse((hx - 8, ty - 30, hx + 46, ty - 10), '#14182a')
    cv.poly([(hx + 40, ty - 22), (hx + 90, ty - 22), (hx + 92, ty - 26), (hx + 40, ty - 18)], '#14182a')
    cv.rect(hx + 88, ty - 32, hx + 92, ty - 20, '#14182a')
    cv.rect(hx - 4, ty - 32, hx + 54, ty - 30, '#3a3a4a')
    cv.line([(hx - 40, ty - 34), (hx + 90, ty - 30)], '#4a4a5a', 1)
    cv.rect(hx + 2, ty - 26, hx + 18, ty - 18, '#7ab0d0')
    cv.rect(hx + 10, ty - 10, hx + 12, ty - 7, '#2a2a3a')
    cv.light(hx + 91, ty - 32, 5, '#ff2a2a', 1)
    cv.light(tx0 + 2, ty - 8, 4, '#ff2a2a', 1)
    cv.light(tx1 - 2, ty - 8, 4, '#ff2a2a', 1)
    # Lobby: two-storey glass, lit, with the security desk.
    cv.rect(tx0, 268, tx1, 300, '#ffe2b0')
    for x in range(tx0, tx1 + 1, 30):
        cv.rect(x, 268, x + 2, 300, '#2a2a34')
    cv.rect(tx0 - 10, 262, tx1 + 10, 268, '#2a3044')
    cv.rect(480, 288, 540, 300, '#3a2a22')
    cv.pool(512, 300, 200, 12, '#ffd090', 1.0)
    # Monument sign at the drive.
    mx0, mx1 = 840, 1016
    cv.rect(mx0, 232, mx1, 318, '#2a2a30')
    precast(cv, mx0 + 4, 236, mx1 - 4, 314, '#8a8a92', 44, [])
    cv.rect(mx0 + 12, 244, mx1 - 12, 300, '#14141a')
    cv.rect(mx0 + 12, 244, mx1 - 12, 246, '#c22237')
    cv.text(((mx0 + mx1) / 2, 264), 'REGIONAL', font(24, 'impact'), '#ffffff', glow='#6a6a8a', shadow='#000000')
    cv.text(((mx0 + mx1) / 2, 286), 'OPERATIONS  CENTER', font(9, 'arialbd'), '#c8c8d8')
    cv.text(((mx0 + mx1) / 2, 307), '1500  GOLF  ROAD', font(8, 'arialbd'), '#14141a')
    for x in (mx0 + 30, mx1 - 30):
        cv.light(x, 324, 8, '#c8d8ff', 2)
    # Lot: a few early cars, lot lights still on, landscaped berm.
    cv.vgrad(0, 300, W, TOP, [(0, '#2a2a3a'), (1, '#1a1a26')], 6)
    for x in (120, 280, 760):
        cv.rect(x - 2, 210, x + 2, 320, '#2a2630')
        cv.rect(x - 14, 206, x + 14, 212, '#2a2630')
        cv.light(x, 213, 10, '#c8e0ff', 2)
        cv.pool(x, 320, 80, 12, '#c8d8ff', .8)
    for i, x in enumerate((60, 170, 250)):
        parked_car(cv, x, 326, 60, ['#c7c2b2', '#1e3d6a', '#5a5d66'][i], flip=i == 1)
    for x in range(0, 330, 12):
        h = cv.rng.randrange(5, 10)
        cv.d.ellipse((x - 3, 334 - h, x + 12, 346), '#1d3324')
    return cv.finish(130)


# ================================================================ 10 Inside Larry's Mind
def swirl_sky(cv, y1):
    """Psychedelic sky: bands of colour twisted round a point, Bayer-dithered."""
    from nightscenes import BAYER
    cols = [hexc(c) for c in ('#2a0a4a', '#6a1a8a', '#c22a8a', '#ff7a3a', '#ffd23a', '#3ad08a', '#1a6ac0', '#2a0a4a')]
    px = cv.im.load()
    cx, cy = 512, 120
    for y in range(y1):
        for x in range(W):
            dx, dy = x - cx, (y - cy) * 1.6
            r = math.hypot(dx, dy)
            a = math.atan2(dy, dx)
            v = (a / (2 * math.pi) + r / 260) % 1.0
            t = v * (len(cols) - 1)
            k = int(t)
            f = t - k
            c = cols[k] if f * 16 <= BAYER[y & 3][x & 3] else cols[k + 1]
            px[x, y] = c + (255,)


def melt(im, box, amount, seed):
    """Drip a region downward column by column, like wax."""
    import random
    r = random.Random(seed)
    x0, y0, x1, y1 = box
    src = im.crop(box)
    out = src.copy()
    sp, op = src.load(), out.load()
    w, h = src.size
    drop = 0.0
    for x in range(w):
        drop = max(0, min(amount, drop + r.uniform(-3, 3)))
        for y in range(h):
            sy = max(0, y - int(drop * (y / h)))
            op[x, y] = sp[x, sy]
    im.paste(out, (x0, y0))


def larrys_mind():
    cv = Canvas(seed=10)
    swirl_sky(cv, 300)
    cv.shade((0, 0, W, 300), '#8a7a9a', '#c8b8d0')
    # Arizona: the red mesas on the left, sliding off the horizon.
    cv.poly([(0, 300), (0, 190), (40, 180), (60, 150), (170, 150), (190, 186), (260, 196), (290, 300)], '#7a2a1a')
    cv.poly([(0, 300), (0, 210), (60, 196), (150, 200), (250, 214), (290, 300)], '#a83a22')
    for y in range(150, 300, 6):
        cv.rect(0, y, 290, y + 1, '#5a1a12')
    melt(cv.im, (0, 150, 300, 330), 40, 1)
    # Rose Garden Cafe hanging upside down from the sky.
    rx0, rx1 = 770, 1010
    cv.rect(rx0, 40, rx1, 110, '#e8d8c0')
    brick(cv, rx0, 40, rx1, 70, '#8a3a2a')
    cv.rect(rx0 - 10, 110, rx1 + 10, 118, '#1f6a4a')
    for x in range(rx0 + 20, rx1 - 20, 50):
        cv.rect(x, 76, x + 34, 104, '#ffe2a0')
    sign = Image.new('RGBA', (rx1 - rx0, 30))
    ImageDraw.Draw(sign).text(((rx1 - rx0) / 2, 15), 'ROSE GARDEN CAFE', font=font(18, 'georgiab', 'timesbd'), fill='#ff4a7a', anchor='mm')
    sign = sign.transpose(Image.Transpose.ROTATE_180)
    cv.im.alpha_composite(sign, (rx0, 116))
    cv.gd.bitmap((rx0, 116), sign.getchannel('A'), fill='#8a1a3a')
    for x in range(rx0, rx1, 30):
        cv.rect(x, 0, x + 2, 40, '#3a2a3a')
    # Woodfield's fountain on the right overflowing into everything.
    fx = 880
    cv.poly([(fx - 120, 300), (fx - 90, 250), (fx + 90, 250), (fx + 120, 300)], '#d8c8a8')
    cv.d.ellipse((fx - 90, 240, fx + 90, 262), '#5ad0ff')
    for k in range(9):
        a = math.pi * (k / 8)
        cv.d.arc((fx - 80 + k * 4, 130 + k * 4, fx + 80 - k * 4, 330), 180, 360, '#9ae8ff', 2)
    cv.light(fx, 210, 60, '#1a6a8a')
    # The Rotary Fest Ferris wheel, standing in the middle, lit and turning.
    ferris(cv, 640, 196, 84, 300)
    # Ground: the Woodfield food-court checkerboard running off to a vanishing point.
    gy0 = 300
    cv.vgrad(0, gy0, W, TOP, [(0, '#1a0a24'), (1, '#3a1a4a')], 6)
    vx = 512
    for k in range(-24, 25):
        x_far = vx + k * 22
        x_near = vx + k * 120
        cv.line([(x_far, gy0), (x_near, TOP)], '#ff4ab8', 1)
    for i in range(1, 8):
        y = gy0 + (TOP - gy0) * (i / 7) ** 1.8
        cv.rect(0, round(y), W, round(y) + 1, '#ff4ab8')
    cv.gd.rectangle((0, gy0, W, gy0 + 3), '#8a2a6a')
    # Smoke from the bong rolling across the bottom of the picture.
    for k in range(40):
        x = cv.rng.randrange(-40, W)
        y = cv.rng.randrange(250, 330)
        r = cv.rng.randrange(14, 40)
        cv.gd.ellipse((x - r, y - r // 2, x + r, y + r // 2), '#3a4a3a')
    out = cv.finish(220)
    return out
