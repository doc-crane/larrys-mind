"""MAP15, Last Call: One Schaumburg Place on Martingale Road, 1998.

Drawn on the gridkit grid (128 units a square, y grows south). The plan follows
the county aerial of that year, shortened: one long hall behind a glass front
on the east side, the horseshoe rotunda with its round glass drum in the
middle, Montgomery Ward and the club Venus at the north end, Phar-Mor and the
parking garage at the south end, the food court and the nine-screen theater
west of the rotunda. Level 1 is at 0, level 2 at 160, the roof at 384.

Route: lot, drum, rotunda, south hall, Phar-Mor (blue key, opens 71 and 72),
garage ramp, bridge, level 2 (drops the escalator barrier 90), food court,
theater, projection booth (red key, opens 73, 74 and the roof stairs 75), roof,
north hall (opens 76 and the gate 78), Ward's, Venus. Hanging up a pay phone
opens 77, 79 or 80. When all three lines are dead HR can be hurt, and when she
is down the north garage (70) opens.
"""
from math import cos, sin, radians
from shapely.geometry import Polygon, box
from facade import Facades
from secret import gold_room

LITE, SKY, TRUSS, CEIL, STEEL = 'LOLITE', 'F_SKY1', 'OSTRUS', 'LOCEIL', 'OSGREN'
FLOOR, WALL, UP, ROOF, TOP = 'OSFLOR', 'OSWALL', 160, 384, 720
EAST = 24.25                                                 # the long front
SWITCH, PENNANT, CAR, OAK, HR, PRICEGUN = 12211, 12218, 12121, 12021, 12203, 12200

STORES = ('OSCROW', 'OSCHLD', 'OSHIGH', 'OSCHER', 'OSOFFI', 'OSVACA', 'OSVACB', 'OSFODA', 'OSFODB')
FRONTS = {'OSHALA': (256, 368), 'OSHALB': (256, 368), 'OSGABA': (512, 520), 'OSGABB': (512, 520), 'OSGABC': (512, 520), 'OSBAY': (384, 560),
          'OSWARX': (512, 352), 'OSSTON': (256, 352), 'OSTOWR': (448, 460), 'OSVENT': (128, 128), 'OSPHAR': (576, 224), 'OSFILN': (512, 200),
          'OSCINE': (512, 224), 'OSWARI': (512, 224), 'OSVENU': (512, 256)}
SKIN = Facades({**{s: (256, 160) for s in STORES}, **{s: (128, 160) for s in ('OSUNDA', 'OSUNDB', 'OSUNDC')},
                **{f'OSDR{i:02}': (84, 416) for i in range(14)}, 'OSDT06': (84, 304), 'OSDT07': (84, 304),
                **{s: (128, 128) for s in ('OSKEYB', 'OSKEYR', 'OSDIRC', 'OSEXIT', 'OSPROJ', 'OSPOS1', 'OSPOS2', 'OSPOS3', 'OSHNTA', 'OSHNTB', 'OSHNTC', 'OSFAN', 'OSSHLF',
                                           'OSWALL', 'OSPLUM', 'OSMIRR', 'OSCLUB', 'OSSTUD', 'OSRAIL', 'SQDOOR') + tuple(f'OSP{k}{i}' for k in 'HX' for i in (1, 2, 3))},
                'OSESCA': (256, 64), 'OSSEAT': (128, 64), 'OSSCR0': (256, 128), 'OSPHRM': (256, 128), 'OSBAR': (256, 128), 'OSDJ': (256, 128),
                'OSGLAS': (256, 384), 'OSCLER': (128, 352), 'OSPANE': (192, 140), 'OSPANT': (192, 264)},
               ('OSWALL', 'OSPLUM', 'OSMIRR', 'OSCLUB', 'OSSTUD', 'OSRAIL', 'OSSEAT', 'OSSHLF', 'OSGLAS'), ('OSRAIL', 'OSSEAT', 'OSSHLF', 'OSMIRR'),
               {'OSSCR0': 220, 'OSEXIT': 250, 'OSHNTC': 230, 'OSBAR': 226, 'OSDJ': 226, **{f'OSPH{i}': 240 for i in (1, 2, 3)}},
               FRONTS, {'OSSHLF': 128, 'OSMIRR': 128}, {'OSVENU': 'OSCLUB', 'OSCINE': 'OSPLUM', 'OSVENT': 'OSROOF', None: WALL})
fit_faces = SKIN.fit


def ring(x, y, r, a0=0, a1=360, step=15):
    return [(round(x + r * cos(radians(a))), round(y + r * sin(radians(a)))) for a in range(a0, a1 + (a1 - a0 < 360), step)]


def roofline(y):
    """Height of the front's roof at y, for the pennants."""
    for a, b, eave, peak in ((17.5, 21.5, 368, 520), (44.5, 48.5, 368, 520), (54.5, 58.5, 368, 520), (27.5, 30.5, 410, 560), (35.5, 38.5, 410, 560)):
        if a < y < b:
            return round(eave + (peak - eave) * (1 - abs(2 * (y - a) / (b - a) - 1)))
    return 460 if y >= 66.5 else 352 if y < 13.5 else 368


def mall(g):
    from home import (cast, COP, CART, BRO, GULL, KNIGHT, LEAD, SMOKE, RACER, WINE, MED, SHELL, AMMO, ARMOR, CAKE)
    g.route = [(40, 33), (30, 33), (24, 33), (21, 34), (21.5, 40), (21.7, 50), (22, 60), (17, 64), (22.6, 69), (22.6, 75), (15, 84), (5, 89), (4, 80), (8, 74), (8, 60), (11, 55.5), (17, 55), (17, 42),
               (15, 37), (12.4, 33), (5, 33), (-4, 33), (-16, 33), (-25, 33), (-26, 25), (-26, 18), (-10, 16), (8, 18), (17, 18), (19, 14), (15, 8), (12.8, 2), (13, -3), (13, -14), (13, -18)]
    kit, late_calls = g.kit, []
    SKIN.placed.clear()

    def late(call, *args, **kw):
        late_calls.append((call, args, kw))

    def door(o, x, y, n, tex, wall, key=0, z=0, floor=FLOOR):
        g.door(o, x, y, n, tex, key, h=z, light=205, floor=floor, ceil=LITE, jamb=wall)
        X, Y, W = x * 128, -y * 128, n * 128
        for a, b in ((-12, -4), (4, 12)):                    # lintels: 128 high under a taller ceiling
            r = (X, Y + a, X + W, Y + b) if o == 'h' else (X + a, Y - W, X + b, Y)
            g.units(*map(round, r), z, z + 128, 205, floor, LITE, wall)

    def store(o, x, y, side, tex, z=0):
        late(g.plaque, o, x, y, 2.5, side, tex, z, 160, WALL, 190, FLOOR, LITE)

    def pane(y, low, high, tex, x=EAST, inner=-12, n=1.5):
        """A real window in the front, with an 8 unit reveal."""
        X = round(x * 128)
        g.units(X - 12, round(-(y + n) * 128), X + 12, round(-y * 128), low, high, 190, STEEL, STEEL, STEEL)
        if x == EAST:                                        # the outer face carries on the front's picture
            g.units(X, round(-(y + n) * 128), X + 12, round(-y * 128), low, high, 190, STEEL, STEEL, bays[max(b for b in bays if b <= y)])
        kit.sign(X + inner, round(-(y + n) * 128), X + inner, round(-y * 128), tex, dict(blocking=True))

    def edge(x0, y0, x1, y1, h):
        """A parapet: the sky comes down to its top, so nothing shows behind."""
        g.block(x0, y0, x1, y1, h, h + 2, 180, 'OSROOF', SKY, 'OSVENT' if h > 300 else 'LMCONC')

    # --------------------------------------------------- the lot, the front
    g.units(3116, -72 * 128, 48 * 128, 0, 0, TOP, 172, 'ILROAD', SKY, 'BWTREES')
    for x0, y0, x1, y1 in ((47.4, 0, 48, 72), (24.5, 71.4, 48, 72), (24.5, 0, 48, .6)):
        g.block(x0, y0, x1, y1, 0, 208, 172, 'RFGRASS', SKY, 'BWTREES')
    g.block(24.34375, .6, 28, 71.4, 0, TOP, 188, 'SQCLAY', SKY, STEEL)
    for row in (31, 38):
        for y in range(6, 68, 2):
            if abs(y - 33) > 3:
                g.block(row, y, row + 4.4, y + .0625, 0, TOP, 200, 'ILWHITE', SKY, STEEL)
    for y in (5, 17, 27, 39, 49, 59, 68):
        g.block(35.4, y, 38, y + .8, 8, TOP, 176, 'RFGRASS', SKY, 'ILCURB')
        g.put(36.7, y + .4, OAK)
    for x, y, a in ((33, 9, 0), (33, 21, 1), (33, 43, 2), (40.4, 13, 3), (40.4, 47, 4), (40.4, 57, 0), (33, 63, 3), (40.4, 25, 2)):
        g.put(x, y, CAR, 0, arg0=a)
    g.block(28, 31.4, 47.4, 34.6, 0, TOP, 188, 'SQCLAY', SKY, STEEL)

    def front(y, n, tex, top, profile=None, more=0):
        SKIN.front(g, 'v', EAST, y, n, 1, tex, top, 'SQCLAY', SKY, 188, 0, profile, more=more, lit=212)
    front(2, 3.75, 'OSSTON', 352); front(5.75, 4, 'OSWARX', 352); front(9.75, 3.75, 'OSSTON', 352)
    rows = [13.5, 15.5, 21.5, 23.5, 25.5, 38.5, 40.5, 42.5, 48.5, 50.5, 52.5, 58.5, 60.5, 62.5, 64.5]
    bays = {y: 'OSHALB' if i % 2 else 'OSHALA' for i, y in enumerate(rows)}
    for y, tex in bays.items():
        front(y, 2, tex, 368)
    for y, tex in ((17.5, 'OSGABA'), (44.5, 'OSGABB'), (54.5, 'OSGABC')):
        front(y, 4, tex, 520, lambda t: 368 + 152 * (1 - abs(2 * t - 1)))
    for y in (27.5, 35.5):
        front(y, 3, 'OSBAY', 560, lambda t: 410 + 150 * (1 - abs(2 * t - 1)))
    front(66.5, 3.5, 'OSTOWR', 460)
    g.block(24.34375, .6, 24.40625, 2, 0, 208, 188, 'SQCLAY', SKY, 'BWTREES')
    g.block(24.34375, 70, 24.40625, 71.4, 0, 208, 188, 'SQCLAY', SKY, 'BWTREES')
    # Pennants, every two squares along the whole roof.
    for i in range(35):
        y = 2.1 + i * 2
        if not 30.4 < y < 35.6:
            g.put(24.47, y, PENNANT, 0, arg0=i % 2, height=roofline(y) - 8)
    for y in (19.5, 29, 37, 46.5, 56.5):
        g.put(24.47, y, PENNANT, 0, arg0=1, height=roofline(y) - 8)

    # The drum: a skin of 24 facets, sky above its flat top.
    dx, dy = 25 * 128, -33 * 128
    kit.layer(Polygon(ring(dx, dy, 328)).intersection(box(3116, -9000, 9000, 0)), 0, 416, 190, 'SQCLAY', SKY, STEEL)
    kit.layer(Polygon(ring(dx, dy, 320)).intersection(box(3104, -9000, 9000, 0)), 0, 0, 190, STEEL, STEEL, 'OSDR00')
    skin = ring(dx, dy, 320, -105, 105)
    for i, (a, b) in enumerate(zip(skin, skin[1:])):
        kit.sign(*a, *b, f'OSDT{i:02}' if i in (6, 7) else f'OSDR{i:02}')
    for i, a in enumerate((-60, -30, 0, 30, 60)):
        kit.obj(round(dx + 334 * cos(radians(a))), round(dy + 334 * sin(radians(a))), PENNANT, 0, False, False, arg0=i % 2, height=408)

    # ------------------------------------------------- food court, then the
    # rotunda over its corner, then the halls' openings into the rotunda
    g.room(-1, 27.5, 12, 38.5, UP, 384, 174, FLOOR, TRUSS, WALL)
    g.room(15, 35.5, EAST, 58, 0, 368, 178, FLOOR, TRUSS, WALL)
    # South hall: level 1 lane by the glass, level 2 walk above the shops.
    g.block(15.09375, 35.6, 19.5, 57.90625, UP, 368, 178, FLOOR, TRUSS, WALL)
    for i, tex in enumerate(('OSCROW', 'OSVACA', 'OSHIGH', 'OSCHLD', 'OSVACB', 'OSOFFI', 'OSCHER')):
        g.block(19.25, 40 + i * 2.5, 19.5, 42.5 + i * 2.5, UP, 368, 178, FLOOR, TRUSS, tex)
    g.block(19.125, 39.2, 19.1875, 57.90625, UP + 36, 368, 170, STEEL, TRUSS, 'OSRAIL')
    for y in range(41, 57, 4):                               # ridge skylight
        g.block(19.5, y, 21.5, y + 3, 0, 416, 178, FLOOR, SKY, STEEL)
    rx, ry = round(17.5 * 128), dy
    kit.layer(ring(rx, ry, 806), 0, 0, 160, STEEL, STEEL, WALL)
    kit.layer(ring(rx, ry, 782), 0, 512, 182, FLOOR, 'OSRIBS', 'OSCLER')
    parts = [(60, 135, 'OSUNDA'), (135, 225, 'OSUNDB'), (225, 285, 'OSUNDC')]
    for a, b, tex in parts:
        for r, q, h, wall in ((512, 522, UP, tex), (522, 532, UP + 36, 'OSRAIL'), (532, 782, UP, 'OSCLER')):
            kit.layer(ring(rx, ry, r, a, b) + ring(rx, ry, q, a, b)[::-1], h, 512, 182, FLOOR, 'OSRIBS', wall)
    for a in range(0, 360, 30):                              # green ribs under the white roof
        c, s = cos(radians(a)), sin(radians(a)); w = 9
        for lo, hi, z in ((90 if a else 170, 512, 0), (532, 770, UP)):
            if z and not 60 < a < 285: z = 0
            if lo < 200 or not 55 < a < 65:
                kit.layer([(round(rx + p * c + e * -s), round(ry + p * s + e * c)) for p, e in ((lo, -w), (hi, -w), (hi, w), (lo, w))], z, 492, 182, FLOOR, STEEL, STEEL)
    kit.layer(ring(rx, ry, 92, step=45), 0, 484, 214, 'SQCLAY', LITE, STEEL)
    for a in (62, 283):                                      # rails across the two ends of the horseshoe
        c, s = cos(radians(a)), sin(radians(a)); e = 5
        kit.layer([(round(rx + p * c + q * -s), round(ry + p * s + q * c)) for p, q in ((522, -e), (780, -e), (780, e), (522, e))], UP + 36, 512, 170, STEEL, 'OSRIBS', 'OSRAIL')
    # Escalator from the floor to the west balcony, closed until you are up.
    for k in range(20):
        x = 18.3 - k * .24
        g.block(x - .24, 32.2, x, 33.8, 8 * (k + 1), 512, 170, STEEL, 'OSRIBS', 'OSSTEP')
    for y in (32.1, 33.8):
        for k in range(10):
            x = 18.3 - k * .48
            g.block(x - .48, y, x, y + .1, 16 * (k + 1) + 32, 512, 176, STEEL, 'OSRIBS', 'OSRAIL')
    g.block(13.2, 32.2, 13.5, 33.8, UP, 512, 170, FLOOR, 'OSRIBS', STEEL)
    g.block(18.3, 32.1, 18.6, 33.9, 64, 512, 200, 'ILYELLOW', 'OSRIBS', 'OSESCA', id=90)
    g.block(11, 31, 12.3, 35, UP, 320, 170, FLOOR, STEEL, WALL)
    # Drum lobby, and the way through it.
    kit.layer(Polygon(ring(dx, dy, 292)).intersection(box(3060, -9000, 9000, 0)), 0, 208, 178, FLOOR, 'OSRIBS', WALL)
    kit.layer(box(2990, dy - 192, 3064, dy + 192), 0, 176, 178, FLOOR, STEEL, WALL)
    kit.layer(ring(dx, dy, 320, -15, 15) + ring(dx, dy, 292, -15, 15)[::-1], 0, 112, 206, FLOOR, LITE, STEEL)

    g.block(15.09375, 36.6, 18.9, 39.2, UP, 320, 170, FLOOR, STEEL, WALL)
    g.block(20, 35.8, 23, 38.9, 0, 320, 170, FLOOR, STEEL, WALL)
    g.block(24.09375, 38.5, 24.15625, 57.90625, 0, 368, 178, FLOOR, TRUSS, 'OSGLAS')
    for y in (42.75, 48.75, 50.75, 52.75):
        pane(y, 56, 320, 'OSPANT')
    for y, tex in ((40, 'OSVACB'), (51, 'OSCHLD')):
        store('v', 15, y, 1, tex, UP)
    # Filene's Basement, on level 2.
    g.room(3, 41, 15, 53.5, UP, 352, 146, 'LOCARP', CEIL, WALL)
    SKIN.front(g, 'v', 15, 44.5, 5, 1, 'OSFILN', 360, FLOOR, TRUSS, 160, base=UP, lit=214)
    late(g.gap, 'v', 15, 45.75, 2.5, UP, UP + 128, 190, FLOOR, LITE, 'OSFILN')
    for x in (4.5, 7.5, 10.5):
        for y in (43, 49.5):
            g.block(x, y, x + 1.6, y + 1.6, UP + 34, 352, 158, 'LOCARP', CEIL, 'SVTOYS')
    g.block(5, 46.6, 11, 47.4, UP + 46, 352, 158, 'LODECK', CEIL, 'WFSHELF')
    for x, y in ((6, 45.2), (12.6, 51.6), (12.6, 42.4)):
        g.block(x, y, x + .5, y + .5, 352, 352, 150, STEEL, STEEL, STEEL)

    # -------------------------------------------------- south end: Phar-Mor
    g.room(14, 58, EAST, 70, 0, 224, 168, FLOOR, CEIL, WALL)
    SKIN.front(g, 'h', 19.625, 58, 4.5, -1, 'OSPHAR', 224, FLOOR, TRUSS, 160, lit=220)
    late(g.gap, 'h', 20.625, 58, 2.5, 0, 128, 200, FLOOR, LITE, 'OSPHAR')
    for x in (16.5, 18.75, 21):
        g.block(x, 61, x + .75, 66, 84, 224, 176, 'LODECK', CEIL, 'OSSHLF')
    for x in (18, 20.25, 22.5):
        g.block(x - .1, 61, x + .1, 66, 0, 224, 206, FLOOR, LITE, WALL)
    late(g.plaque, 'v', 14, 63, 3, 1, 'OSPHRM', 0, 160, 'IPSTEL', 226, FLOOR, LITE)
    g.block(15, 62.5, 15.4, 66.5, 42, 224, 190, FLOOR, CEIL, 'LOCAB')
    g.put(15.33, 64.5, 5)
    for x in (16, 18.4):                                     # checkouts
        g.block(x, 59, x + 1.4, 59.5, 40, 224, 176, 'LODECK', CEIL, 'LOCAB')
    g.room(14, 70, 17.5, 73, 0, 176, 110, 'LMCONC', TRUSS, 'IPSHOP')
    g.room(17.5, 70, 21.25, 73, 0, 176, 110, 'LMCONC', TRUSS, 'IPSHOP')
    late(g.shutter, 'h', 14.75, 70, 2, 71, 'LMSHUT', floor='LMCONC', ceil=LITE, jamb=WALL)
    late(g.shutter, 'h', 18.375, 70, 2, 72, 'LMSHUT', floor='LMCONC', ceil=LITE, jamb=WALL)
    g.room(21.25, 70, EAST, 73, 0, 160, 176, 'LMCONC', TRUSS, 'IPSHOP')
    late(door, 'h', 22, 70, 1.25, 'OSKEYB', WALL, 130)

    # ------------------------------------------- parking garage and its ramp
    g.room(2, 73, EAST, 90, 0, 152, 150, 'LMCONC', 'LMCONC', 'LMCONC')
    late(g.gap, 'h', 22, 73, 1.5, 0, 128, 190, 'LMCONC', LITE, 'LMCONC')
    for x in (13.5, 18.5):
        for y in (77, 81.5, 86):
            g.block(x, y, x + .5, y + .5, 152, 152, 150, STEEL, STEEL, 'LMCONC')
            g.block(x - .1, y - .1, x + .6, y, 40, 152, 170, 'ILYELLOW', 'LMCONC', 'ILYELLOW')
    for y in (75.5, 80, 84.5):
        g.block(12.6, y, 20.4, y + .4, 0, 152, 196, 'LMCONC', LITE, 'LMCONC')
    for y in range(75, 90, 2):
        g.block(21, y, 24.1, y + .0625, 0, 152, 170, 'ILWHITE', 'LMCONC', 'LMCONC')
    for y in (76, 80, 88):
        g.put(22.6, y, CAR, 180, arg0=y // 4 % 5)
    for x, y in ((8.5, 80.5), (10.5, 80.5), (8.5, 85)):
        g.put(x, y, CAR, 90, arg0=round(x) % 5)
    g.block(2.09375, 73.09375, 12, 78, UP, TOP, 176, 'LMCONC', SKY, 'LMCONC')
    for k in range(20):
        g.block(2.09375, 78 + k * .5, 6, 78.5 + k * .5, 152 - 8 * k, TOP, 176, 'LMCONC', SKY, 'LMCONC')
    g.block(2.09375, 88, 6, 89.90625, 0, TOP, 176, 'LMCONC', SKY, 'LMCONC')
    g.block(5.9375, 88, 6, 89.90625, 0, 208, 176, 'LMCONC', SKY, 'LMCONC')
    edge(2.09375, 73.09375, 2.21875, 89.90625, 208)
    edge(2.09375, 89.78125, 6, 89.90625, 208)
    edge(2.09375, 73.09375, 6.5, 73.21875, 208)
    edge(9.5, 73.09375, 12, 73.21875, 208)
    edge(5.875, 78, 6, 88, 208)
    edge(11.875, 73.09375, 12, 78, 208)
    edge(5.875, 77.875, 12, 78, 208)
    SKIN.front(g, 'h', 6.5, 73, 3, 1, 'OSSTON', 340, 'LMCONC', SKY, 180, base=UP, lit=200)
    # The bridge back to level 2, glass on both sides.
    g.room(6.5, 58, 9.5, 73, UP, 288, 176, FLOOR, TRUSS, WALL)
    g.units(round(5.6 * 128), -73 * 128 + 12, 820, -58 * 128 - 12, 0, TOP, 150, 'ILROAD', SKY, WALL)
    g.units(round(5.6 * 128), -73 * 128 + 12, round(5.7 * 128), -58 * 128 - 12, 0, 150, 150, 'ILROAD', SKY, 'BWTREES')
    g.units(1228, -73 * 128 + 12, round(10.5 * 128), -58 * 128 - 12, 0, TOP, 150, 'ILROAD', SKY, WALL)
    g.units(round(10.4 * 128), -73 * 128 + 12, round(10.5 * 128), -58 * 128 - 12, 0, 150, 150, 'ILROAD', SKY, 'BWTREES')
    for y in (59.5, 62, 64.5, 67, 69.5):
        pane(y, UP + 28, UP + 116, 'OSPANE', 6.5, 12)
        pane(y, UP + 28, UP + 116, 'OSPANE', 9.5, -12)
    late(g.gap, 'h', 7.25, 73, 1.5, UP, UP + 112, 196, FLOOR, LITE, 'OSSTON')
    g.room(6.5, 53.5, 15, 58, UP, 368, 178, FLOOR, TRUSS, WALL)
    late(g.gap, 'h', 6.75, 58, 2.5, UP, 280, 170, FLOOR, STEEL, WALL)
    late(g.gap, 'v', 15, 54, 3.5, UP, 320, 170, FLOOR, STEEL, WALL)
    # The gold room, behind the ticket machine in the garage.
    late(g.secret_door, 'v', EAST, 84, 1, 'OSHNTA', 'LMCONC', h=0, floor='LMCONC', ceil=LITE)
    gx, gy = 3116 + 28 + 224, round(-84.5 * 128)
    g.units(3116, gy - 190, gx + 236, gy + 190, 0, 0, 160, STEEL, STEEL, 'LMGOLDW')
    g.units(3116, gy - 60, gx - 220, gy + 60, 0, 128, 220, 'LMGOLDF', TRUSS, 'LMGOLDW')
    gold_room(kit.layer, kit.obj, gx, gy, 0, w=448, h=352, facing=180)

    # -------------------------------------------------- food court, theater
    for x, tex in ((.5, 'OSFODA'), (3.75, 'OSFODB'), (7, 'OSFODA')):
        store('h', x, 27.5, 1, tex, UP)
        store('h', x, 38.5, -1, 'OSFODB' if tex == 'OSFODA' else 'OSFODA', UP)
    for i, x in enumerate((0, 2.5, 5, 7.5)):                 # the stepped gable skylight
        w = 1.6 - .35 * i
        g.block(x, 33 - w, x + 2.5, 33 + w, UP, 432, 176, FLOOR, SKY, STEEL)
    for i, (x, y) in enumerate(((1.2, 30.2), (4, 30.6), (7, 30.2), (9.6, 30.8), (1.2, 35.8), (4, 35.4), (7, 35.8), (9.6, 35.2))):
        X, Y = g.p(x, y)
        kit.layer(kit.octagon(X, Y, 30), UP + 34, 384, 166, ('WFRED', 'ILYELLOW', 'WFGREEN', 'WFMINT')[i % 4], TRUSS, STEEL)
        for a, b in ((-52, 0), (52, 0), (0, -52), (0, 52)):
            kit.layer(kit.octagon(X + a, Y + b, 11), UP + 20, 384, 166, ('ILYELLOW', 'WFRED', 'WFMINT', 'WFGREEN')[i % 4], TRUSS, STEEL)
    SKIN.front(g, 'v', -1, 30.5, 5, 1, 'OSCINE', 384, FLOOR, TRUSS, 160, base=UP, lit=222)
    g.room(-9, 28, -1, 38, UP, 336, 150, 'OSCARP', CEIL, 'OSPLUM')
    late(g.gap, 'v', -1, 31.75, 2.5, UP, UP + 128, 200, 'OSCARP', LITE, 'OSCINE')
    g.block(-8.4, 29.6, -5.6, 30.2, UP + 42, 336, 200, 'LODECK', LITE, 'LOCAB')
    late(g.secret_door, 'h', -4.75, 28, 1, 'OSHNTC', 'OSPLUM', h=UP, floor='OSCARP', ceil=LITE)
    g.room(-7, 24.5, -3.5, 28, UP, 304, 190, 'WFTILE', LITE, 'OSPLUM', special=1024)
    g.room(-7, 38, -3, 41, UP, 304, 110, 'LMCONC', TRUSS, 'IPSHOP')
    late(g.shutter, 'h', -6, 38, 2, 74, 'SQDOOR', h=UP, floor='LMCONC', ceil=LITE, jamb='OSPLUM')
    g.room(-22.5, 31.5, -9, 34.5, UP, 288, 150, 'OSCARP', CEIL, 'OSPLUM')
    late(g.gap, 'v', -9, 32, 2, UP, UP + 128, 180, 'OSCARP', LITE, 'OSPLUM')
    for x in (-11, -14.5, -18):
        g.block(x - .4, 32.4, x + .4, 33.6, UP, 288, 190, 'OSCARP', LITE, 'OSPLUM')
    for y0, y1, wide in ((23, 31.5, 8.5), (34.5, 43, 8.5)):
        g.room(-21, y0, -10, y1, UP, 368, 124, 'OSCARP', TRUSS, 'OSPLUM')
        for k in range(7):
            x = -13.5 - k * .95
            g.block(-20.90625, y0 + .09375, x, y1 - .09375, UP - 8 * (k + 1), 368, 124, 'OSCARP', TRUSS, 'OSPLUM')
            for a, b in ((1.4, 3.9), (4.7, 7.1)):
                g.block(x - .62, y0 + a, x - .3, y0 + b, UP - 8 * (k + 1) + 30, 368, 126, 'LXVELV', TRUSS, 'OSSEAT')
        late(g.plaque, 'v', -21, y0 + 2.25, 4, 1, 'OSSCR0', UP - 20, 200, 'OSPLUM', 220)
    late(g.shutter, 'h', -12.5, 31.5, 1.5, 73, 'SQDOOR', h=UP, floor='OSCARP', ceil=LITE, jamb='OSPLUM')
    late(g.gap, 'h', -12.5, 34.5, 1.5, UP, UP + 112, 170, 'OSCARP', LITE, 'OSPLUM')
    for x, y, s, tex in ((-15.5, 31.5, 1, 'OSPOS1'), (-15.5, 34.5, -1, 'OSPOS2'), (-19, 31.5, 1, 'OSPOS3'), (-19, 34.5, -1, 'OSPOS1')):
        late(g.plaque, 'h', x, y, 1, s, tex, UP + 8, 112, 'WFBRASS', 214, 'OSCARP', LITE)
    # Projection booth, and the stairs from it to the roof.
    g.room(-29, 29, -22.5, 37, UP, 288, 140, 'LMCONC', TRUSS, 'IPSHOP')
    late(g.gap, 'v', -22.5, 32.25, 1.5, UP, UP + 112, 180, 'LMCONC', LITE, 'OSPLUM')
    for y in (30.4, 34.6):
        g.block(-25, y, -23.8, y + 1, UP + 64, 288, 170, 'IPSTEL', TRUSS, 'OSPROJ')
    g.block(-28.4, 32.4, -27.8, 34.6, UP + 40, 288, 200, 'LODECK', LITE, 'LOCAB')
    g.put(-27.9, 33.5, 13)
    g.room(-27.5, 22, -24.5, 29, UP, 512, 160, 'LMCONC', TRUSS, 'IPSHOP')
    for k in range(14):
        g.block(-27.40625, 22.09375, -24.59375, 29 - k * .5, UP + 16 * (k + 1), 512, 160, 'LMCONC', TRUSS, 'LMCONC')
    late(g.shutter, 'h', -27, 29, 2, 75, 'SQDOOR', h=UP, floor='LMCONC', ceil=LITE, jamb='IPSHOP')

    # --------------------------------------------------------------- the roof
    g.room(-28, 11, 10, 22, ROOF, TOP, 176, 'OSROOF', SKY, 'OSVENT')
    for x0, y0, x1, y1 in ((-27.90625, 11.09375, -12, 11.21875), (-8, 11.09375, 9.90625, 11.21875), (-27.90625, 11.09375, -27.78125, 21.90625),
                           (-27.90625, 21.78125, -27.5, 21.90625), (-24.5, 21.78125, 9.90625, 21.90625), (9.78125, 11.09375, 9.90625, 16.5), (9.78125, 20, 9.90625, 21.90625)):
        edge(x0, y0, x1, y1, ROOF + 40)
    SKIN.front(g, 'h', -27.5, 22, 3, -1, 'OSVENT', 528, 'OSROOF', SKY, 190, base=ROOF, lit=170)
    SKIN.front(g, 'h', -12, 11, 4, 1, 'OSVENT', 500, 'OSROOF', SKY, 190, base=ROOF, lit=170)
    SKIN.front(g, 'v', 10, 16.5, 3.5, -1, 'OSVENT', 528, 'OSROOF', SKY, 190, base=ROOF, lit=170)
    late(g.gap, 'h', -26.75, 22, 1.5, ROOF, ROOF + 112, 200, 'OSROOF', LITE, 'OSVENT')
    late(g.gap, 'v', 10, 17.5, 1.5, ROOF, ROOF + 112, 200, 'OSROOF', LITE, 'OSVENT')
    for i in range(18):
        g.put(-26.5 + i * 2.1, 11.5, PENNANT, 0, arg0=i % 2, height=30)
        if i:
            g.put(-26.5 + i * 2.1, 21.5, PENNANT, 0, arg0=(i + 1) % 2, height=30)
    for x in (-19, -16.25):                                  # the cooling fans, two by two
        for y in (14, 16.75):
            g.block(x, y, x + 2.5, y + 2.5, ROOF + 60, TOP, 186, 'OSFAN', SKY, 'OSVENT')
    for x, y, w, n, h in ((-6, 13, 1.2, 1.2, 40), (-3.4, 18.4, 1.6, 1, 48), (4.6, 13.2, 1.4, 1.4, 44), (-9.5, 18.6, 1, 1.6, 36), (-23.5, 13.4, 1.2, 1, 40)):
        g.block(x, y, x + w, y + n, ROOF + h, TOP, 180, 'OSFAN', SKY, 'OSVENT')
    for x in (-1, 2.5):                                      # lit skylights over the food court side
        g.block(x, 15.4, x + 2.6, 16.8, ROOF + 26, TOP, 226, LITE, SKY, STEEL)
    late(g.secret_door, 'h', -10.5, 11, 1, 'OSHNTB', 'OSVENT', h=ROOF, floor='OSROOF', ceil=LITE)
    g.room(-12, 8.5, -8, 11, ROOF, ROOF + 128, 190, 'IPSTEL', LITE, 'IPSHOP', special=1024)
    g.room(10, 17, 15, 19.5, UP, 512, 160, 'LMCONC', TRUSS, 'IPSHOP')
    for k in range(14):
        g.block(10.09375, 17.09375, 14.6 - k * .33, 19.40625, UP + 16 * (k + 1), 512, 160, 'LMCONC', TRUSS, 'LMCONC')

    # -------------------------------------------- north hall, Ward's, Venus
    g.room(15, 13.5, EAST, 26, UP, 368, 178, FLOOR, TRUSS, WALL)
    late(g.gap, 'v', 15, 17.5, 1.5, UP, UP + 112, 180, FLOOR, LITE, WALL)
    g.block(16, 26.09375, 19.5, 27.7, UP, 320, 170, FLOOR, STEEL, WALL)
    late(g.shutter, 'h', 16.5, 26, 2.5, 78, 'LMSHUT', h=UP, floor=FLOOR, ceil=LITE, jamb=WALL)
    g.block(24.09375, 13.59375, 24.15625, 25.90625, UP, 368, 178, FLOOR, TRUSS, 'OSGLAS')
    for y in (13.875, 21.75, 23.75):
        pane(y, 184, 320, 'OSPANE')
    for y in (15, 19, 22.5):
        g.block(18.5, y, 20.5, y + 2.4, UP, 416, 178, FLOOR, SKY, STEEL)
    store('v', 15, 14.25, 1, 'OSVACA', UP)
    store('h', 20.5, 26, -1, 'OSCHER', UP)
    g.room(10, 20.75, 15, 25.5, UP, 336, 104, 'LOCARP', CEIL, WALL)
    late(g.shutter, 'v', 15, 21.75, 2.5, 76, 'OSCHLD', h=UP, floor=FLOOR, ceil=LITE, jamb=WALL)
    # Ward's: half demolished, half never finished.
    g.room(6, 1.5, EAST, 13.5, UP, 400, 150, 'LMCONC', TRUSS, 'OSSTUD')
    SKIN.front(g, 'h', 16, 13.5, 5, 1, 'OSWARI', 368, FLOOR, TRUSS, 160, base=UP, lit=196)
    late(g.gap, 'h', 17, 13.5, 2.5, UP, UP + 128, 180, FLOOR, LITE, 'OSWARI')
    for x in (9.5, 14.5, 19.5):
        for y in (4.5, 9):
            g.block(x, y, x + .6, y + .6, 400, 400, 150, STEEL, STEEL, STEEL)
    g.block(15.5, 2.5, 18, 11.5, UP, 448, 172, 'LMCONC', SKY, STEEL)       # the unfinished vault
    for y in (4, 6.2, 8.4, 10.6):
        g.block(15.5, y, 18, y + .2, UP, 416, 164, 'LMCONC', STEEL, STEEL)
    for x, y, w, n, h, tex in ((7, 3, 2, 1, 40, 'PKPANEL'), (11, 6.4, 1.2, 2, 56, 'LMCONC'), (21, 6.5, 2, 1.2, 48, 'PKPANEL'), (7.4, 10.6, 2.4, 1, 64, 'OSSTUD'), (21.4, 10.4, 1.4, 1.4, 34, 'LMCONC')):
        g.block(x, y, x + w, y + n, UP + h, 400, 156, 'LOWOOD', TRUSS, tex)
    SKIN.front(g, 'h', 10.5, 1.5, 5, 1, 'OSVENU', 400, 'LMCONC', TRUSS, 150, base=UP, lit=226)
    late(door, 'h', 12.375, 1.5, 1.25, 'OSKEYR', 'OSVENU', 129, z=UP, floor='OSCARP')
    # Venus: a landing, wide steps, the dance floor at 64.
    g.room(2, -15, EAST, 1.5, 64, 384, 154, 'WFWOOD', TRUSS, 'OSCLUB')
    g.block(2.09375, -1.5, 24.15625, 1.40625, UP, 384, 160, 'OSCARP', TRUSS, 'OSMIRR')
    for x0, x1 in ((2.09375, 9), (18, 24.15625)):
        g.block(x0, -1.5, x1, -1.4, UP + 36, 384, 150, STEEL, TRUSS, 'OSRAIL')
    for k in range(11):
        g.block(9, -1.5 - k * .3 - .3, 18, -1.5 - k * .3, UP - 8 * (k + 1), 384, 146, 'OSCARP', TRUSS, 'OSSTEP')
    g.block(8, -13, 19, -5.5, 64, 384, 200, 'OSDNC1', TRUSS, 'OSCLUB')
    for x in (9, 17.4):
        for y in (-12.4, -6.6):
            g.block(x, y, x + .6, y + .6, 384, 384, 170, STEEL, STEEL, 'OSMIRR')
    X, Y = g.p(13.5, -9.25)
    for r, h, f in ((170, 72, 'LMGOLDF'), (120, 80, 'OSDNC1')):
        kit.layer(kit.octagon(X, Y, r), h, 384, 226, f, TRUSS, 'WFBRASS')
    late(g.plaque, 'v', 2, -8.5, 5, 1, 'OSBAR', 64 + 40, 150, 'WFOAK', 226)
    g.block(3.4, -8.5, 4, -3.5, 64 + 42, 384, 160, 'WFOAK', TRUSS, 'WFOAK')
    g.block(15.5, -14.90625, 19.5, -13.6, 64 + 40, 384, 176, 'OSCARP', TRUSS, 'OSMIRR')
    late(g.plaque, 'h', 15.5, -15, 4, 1, 'OSDJ', 64 + 48, 160, 'OSCLUB', 226)
    for i, (o, x, y, s) in enumerate((('v', 2, -10.25, 1), ('v', EAST, -8, -1), ('h', 6.5, -15, 1)), 1):
        late(g.plaque, o, x, y, 1, s, f'OSPH{i}', 64 + 8, 112, 'WFBRASS', 240, 'WFWOOD', LITE, (130, 420 + i))
        g.put(13.5, .4, SWITCH, 0, id=420 + i, arg0=i)
        for d in (-.3, 1.3):
            g.put(x + (.24 * s if o == 'v' else d), y + (d if o == 'v' else .24 * s), 12080, arg0=i)
    g.room(-2, -14.5, 2, -10.75, 64, 224, 110, 'WFWOOD', TRUSS, 'OSCLUB')
    late(g.shutter, 'v', 2, -13.75, 2.25, 77, 'SQDOOR', h=64, floor='WFWOOD', ceil=LITE, jamb='OSCLUB')
    g.room(EAST, -14.5, 28.25, -10, 64, 224, 110, 'WFWOOD', TRUSS, 'OSCLUB')
    late(g.shutter, 'v', EAST, -13.5, 2.25, 79, 'SQDOOR', h=64, floor='WFWOOD', ceil=LITE, jamb='OSCLUB')
    g.room(20, -19, 24, -15, 64, 224, 110, 'WFWOOD', TRUSS, 'OSCLUB')
    late(g.shutter, 'h', 20.75, -15, 2.25, 80, 'SQDOOR', h=64, floor='WFWOOD', ceil=LITE, jamb='OSCLUB')
    g.room(9, -20, 18, -15, 64, 216, 150, 'LMCONC', 'LMCONC', 'LMCONC')
    late(g.shutter, 'h', 11, -15, 2.5, 70, 'LMSHUT', h=64, floor='LMCONC', ceil=LITE, jamb='OSCLUB')
    late(g.plaque, 'h', 11.75, -20, 1, 1, 'OSEXIT', 68, 120, 'IPSTEL', 250, 'LMCONC', LITE, 243)
    g.put(15.6, -16.4, CAR, 180, arg0=2)
    g.block(9.4, -17.6, 17.6, -17.2, 64, 216, 200, 'LMCONC', LITE, 'LMCONC')

    for call, args, kw in late_calls:
        call(*args, **kw)
    g.block(24.9, 34.4, 25.6, 34.9, 104, 208, 200, 'LOWOOD', 'OSRIBS', 'OSDIRC')

    # ------------------------------------------------------------------ cast
    for x, y, what in ((14.8, 72, COP), (16, 71.6, BRO), (16.8, 72.2, RACER), (18.4, 72, KNIGHT), (20.6, 72.2, LEAD),
                       (-20, 25, BRO), (-15.5, 27, KNIGHT), (-12, 25, LEAD), (-12.4, 28.4, RACER), (-6, 39.6, COP), (-4.4, 40, BRO),
                       (11, 22, KNIGHT), (13.8, 22.2, COP), (11.2, 24.6, RACER),
                       (-1, -13, BRO), (.6, -11.8, COP), (-1, -11.6, RACER), (25.4, -13, KNIGHT), (27, -13.4, BRO), (26.6, -11.2, LEAD), (21, -17.8, BRO), (22.8, -17.6, COP), (22, -16.4, RACER), (23, -16.2, WINE)):
        g.put(x, y, what)
    g.put(13.5, -9.25, HR, 270, ambush=True)
    g.put(40, 33, 1, 165)
    cast(g, (38.5, 32, 2001), (38.5, 34, SHELL), (37, 33, ARMOR), (36, 20.6, MED), (36, 45, AMMO), (29, 12, SHELL), (28.4, 60, 2018), (44, 60, 2012), (44, 8, SHELL),
         (30, 28, BRO), (30, 38, BRO), (29.4, 18, CART), (34, 56, COP), (33, 10, LEAD), (28, 7, WINE),
         # rotunda and lane
         (21.6, 31.4, BRO), (19.4, 35.6, COP), (15.6, 30.4, LEAD), (19.8, 29.8, WINE), (21, 34.8, SHELL), (16, 35.6, MED), (22.6, 31, 2002), (17.8, 29.6, AMMO),
         (15.6, 38, COP), (16, 27.6, BRO), (13.4, 36, SMOKE), (18, 28, MED), (14, 28.6, SHELL),
         (21.4, 43.4, BRO), (22.8, 47, CART), (21, 52, COP), (23.6, 41, SHELL), (23.6, 50, MED), (20, 57, AMMO), (23.6, 57.2, 2003),
         # Phar-Mor
         (17.8, 63, BRO), (22.6, 62, COP), (23.4, 67.4, WINE), (17, 68, LEAD), (15, 60.6, SMOKE), (15, 59.4, SHELL), (18, 60.4, MED), (20.4, 67.6, SHELL), (23.4, 60, AMMO), (14.8, 68.8, 2046), (16.6, 59.25, CAKE), (19, 59.25, CAKE), (23, 71.5, MED),
         # garage, ramp, bridge
         (19.8, 78.6, COP), (16, 83, BRO), (20, 88.6, BRO), (9.4, 88, LEAD), (16, 77, KNIGHT), (4, 83, CART), (4, 75, COP), (24, 74.4, SHELL), (17, 89.2, SHELL), (12.8, 79.6, MED), (7, 89, AMMO), (19.4, 84.6, 2047), (11, 74.6, SHELL), (3, 77, MED), (7, 77, 2046),
         (8, 68, BRO), (8, 62, LEAD), (7, 60, SHELL),
         # level 2 south
         (9, 55.4, COP), (12.6, 56.6, BRO), (17, 50.4, BRO), (17.6, 41, COP), (7.4, 57.2, MED), (16, 57.2, SHELL), (18.4, 47.4, AMMO), (13.6, 54.2, SHELL),
         (9.6, 45, BRO), (12.6, 48.6, LEAD), (4, 46, SMOKE), (5, 52.6, PRICEGUN), (13.8, 42, MED), (3.8, 42, 2047), (9.6, 52.6, SHELL), (8, 47, CAKE), (13.6, 52.8, ARMOR),
         # food court, theater
         (6, 33, BRO), (2.6, 34.4, CART), (9.8, 37.4, COP), (5.6, 29.2, WINE), (.2, 37.4, LEAD), (11, 29.4, SHELL), (-.2, 28.4, MED), (8.6, 37.8, AMMO), (4, 30.6, CAKE), (7, 35.8, CAKE), (-.4, 36.8, 2046),
         (-4, 35, BRO), (-7.4, 36.6, COP), (-7.6, 28.8, WINE), (-2, 36.8, SHELL), (-8.2, 34.6, MED), (-6.4, 29.9, CAKE), (-7.4, 29.9, CAKE), (-2, 29, AMMO), (-5.2, 26, 2013), (-4.2, 25.4, SHELL), (-6.2, 25.4, 2047),
         (-14, 33, BRO), (-20, 32.6, LEAD), (-12, 38, COP), (-19.6, 38.6, BRO), (-10.8, 42, SHELL), (-10.8, 36, MED), (-20.4, 35.4, AMMO), (-20.4, 42.4, 2046), (-10.8, 24, SHELL), (-20.4, 24, MED), (-10.8, 30.6, AMMO),
         (-25.6, 33, SMOKE), (-23.6, 36.2, COP), (-28, 36, SHELL), (-28.2, 30.2, MED), (-23.2, 33.4, AMMO),
         # the roof
         (-22, 19.6, BRO), (-11.6, 14, RACER), (-6, 16.4, BRO), (1, 19.6, LEAD), (7.4, 14, COP), (-20.6, 12.6, GULL), (-1, 13, GULL), (7, 20, GULL),
         (-26.8, 12.4, SHELL), (-14, 12.4, MED), (-20.4, 20.6, AMMO), (2, 12.2, SHELL), (8.8, 21, MED), (8.8, 12.2, 2046), (-11.2, 9.6, 2013), (-9, 9.6, 2047), (-10, 9.2, 83),
         # north hall and Ward's
         (17, 22, BRO), (22.4, 17, COP), (22.6, 24, RACER), (23.4, 20, SHELL), (16, 25, MED), (23.4, 14.4, AMMO), (14, 25, SHELL), (10.8, 21.6, 2046),
         (12, 11, BRO), (8, 7, COP), (20, 11.6, BRO), (22.6, 4, KNIGHT), (13, 4, LEAD), (9, 12.6, SMOKE), (7, 1.96 + .5, SHELL), (23.4, 12.8, MED), (6.8, 12.8, 2018), (23.4, 2.4, SHELL), (6.8, 5, 2003), (11.4, 2.4, AMMO), (15, 2.4, MED),
         # Venus
         (5, 0, SHELL), (21, 0, SHELL), (4, .8, 2013), (22, .8, ARMOR), (20, -.6, MED), (7, -.6, AMMO), (7, -.6 + .7, 2047),
         (5.4, -5, COP), (21, -6, BRO), (6, -13, LEAD), (2.8, -5, WINE), (3, -14.2, MED), (23.4, -4, SHELL), (3, -2.4, SHELL), (23.4, -2.4, MED), (6, -10.4, 2046), (21, -9, AMMO), (3.7, -4.4, CAKE), (3.7, -7.4, CAKE),
         (13, -18.6, MED), (10, -16, SHELL))
