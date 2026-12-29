"""MAP11, Exact Change: the Northwest Tollway eastbound past Elk Grove, 2 AM.

Route 53, Arlington Heights Road, Elmhurst Road, the Des Plaines Oasis on its
bridge, a rail viaduct and the toll plaza, in that order as on the real road.
East always advances the stage. No keys or timers, and the finish works for
the car and on foot. The chopper in nightdrive.zs follows the same two ramps.
Billboards show the three levels that come after the industrial park.
"""
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

from facade import Facades
from nightdrive import LOWER, strip

ROAD, WHITE, GOLD, STONE, SKY, GRASS = 'ILROAD', 'ILWHITE', 'ILYELLOW', 'LMCONC', 'F_SKY1', 'ILGRASS'
TOP, SOUTH, NORTH, WEST0, WEST1 = 400, 1000, 1500, 700, 1040      # sky, edges of the world, the westbound lanes
UNDER, DECK0, DECK1 = 176, -320, 1080                             # clearance and span of every bridge
FRONTS = {'TWOVRA': (1400, 92), 'TWOVRB': (1400, 92), 'TWOVRC': (1400, 92), 'TWTRAN': (1400, 140), 'TWOASI': (1400, 184),
          'TWBACK': (640, 268), 'TWCANP': (640, 60), 'TWWELC': (1280, 192), **{f'TWGAN{i}': (600, 400) for i in (1, 2, 3)}, **{f'TWBIL{i}': (384, 400) for i in (1, 2, 3)}}
SKIN = Facades({'TWOFFC': (256, 200), 'TWWARE': (256, 112), 'TWMOTL': (192, 180), 'TWOASE': (256, 340), 'TWABUT': (128, 128), 'TWRAIL': (128, 32), 'LM11C': (384, 192), 'NRPIER': (64, 176)},
               ('TWABUT', 'TWRAIL'), (), {'TWOFFC': 210, 'TWWARE': 205, 'TWMOTL': 210, 'TWOASE': 226, 'LM11C': 224},
               FRONTS, {'TWABUT': 128}, {None: STONE})
fit_faces = SKIN.fit
WORLD = strip([(0, 0)] + LOWER[1:], -SOUTH, NORTH)


def parts(poly):
    return [p for p in getattr(poly, 'geoms', [poly]) if p.geom_type == 'Polygon' and p.area > 1]


def height(x):
    """Where the middle of the road is at x."""
    for (a, b), (u, v) in zip(LOWER, LOWER[1:]):
        if a <= x <= u:
            return round(b + (x - a) * (v - b) / (u - a))
    return 0


def ground():
    """Everything flat, bottom layer first: polygon, floor height, light, floor, wall."""
    out = [(WORLD, 0, 172, GRASS, 'BWTREES')]
    plaza = box(14208, -640, 15360, 640)
    lanes = unary_union([strip(LOWER, -300, 300), plaza])
    out += [(lanes.buffer(10, join_style=2).difference(lanes).intersection(WORLD), 30, 188, 'LMGRATE', 'TWRAIL'), (lanes, 0, 186, STONE, STONE)]
    for low, high in ((-192, 192), (WEST0, WEST1)):
        out.append((strip(LOWER, low, high), 0, 194, ROAD, STONE))
        # Heading for the plaza the yellow line is always on the left.
        near, far = (low, high) if low < 0 else (high, low)
        out.append((strip(LOWER, *sorted((near + (12 if low < 0 else -12), near + (18 if low < 0 else -18)))), 0, 206, WHITE, STONE))
        out.append((strip(LOWER, *sorted((far + (-12 if low < 0 else 12), far + (-18 if low < 0 else 18)))), 0, 206, GOLD, STONE))
        for v in (low + (high - low) // 3, low + 2 * (high - low) // 3):
            dashes = [strip([(u, height(u) + v), (u + 112, height(u + 112) + v)], -4, 4) for (a, _), (x, _) in zip(LOWER, LOWER[1:]) for u in range(a + 64, x - 128, 320)]
            out += [(p, 0, 208, WHITE, STONE) for p in dashes]
    out.append((plaza, 0, 210, ROAD, STONE))
    return out


def build(kit, number):
    add, thing, sign = kit.layer, kit.obj, kit.sign
    SKIN.placed.clear()
    flat = ground()

    def lay(clip, ceil=TOP, top=SKY, light=0, wall=None):
        for poly, h, lit, floor, side in flat:
            for p in parts(poly.intersection(clip) if clip is not WORLD else poly):
                add(p, h, ceil, lit + light, floor, top, wall or side)

    def lamp(x, y, mode=0): thing(x, y, 12402, 180, arg0=mode)

    lay(WORLD)
    # Trees close the view on every side, with open sky right above them.
    for p in parts(WORLD.difference(WORLD.buffer(-14, join_style=2))):
        add(p, 0, 208, 172, GRASS, SKY, 'BWTREES')

    thing(112, 0, 1, 0)
    thing(224, 0, 12077, 0, arg0=1)
    thing(110, -88, 2001)
    thing(110, -144, 2049)

    def hang(tex, x, lo, hi, base, top, lit=214):
        SKIN.placed.append((tex, 1, x, lo, hi, base, top, lit))

    def bridge(x, wide, top, front, back, y=0, ends='TWABUT', tall=None, pier=60):
        """A deck over all the lanes. The sky just in front of it ends at its roof line."""
        lay(box(x - 8, y + DECK0, x, y + DECK1), top)
        lay(box(x + wide, y + DECK0, x + wide + 8, y + DECK1), top)
        lay(box(x, y + DECK0, x + wide, y + DECK1), UNDER, 'LMCONC', -34, front)
        for a in (x + 30, x + wide - 30 - pier):
            add(box(a, y + 480, a + pier, y + 530), UNDER, UNDER, 170, STONE, STONE, 'NRPIER')
        hang(front, x, y + DECK0, y + DECK1, UNDER, top); hang(back, x + wide, y + DECK0, y + DECK1, UNDER, top)
        rise = tall or top
        if tall:
            for a, b in ((y - 660, y + DECK0), (y + DECK1, y + 1420)):
                add(box(x - 40, a, x + wide + 40, b), rise, TOP, 190, STONE, SKY, ends)
        else:      # earth ramps up to the road above
            for a, b in ((y - SOUTH, y + DECK0), (y + DECK1, y + NORTH)):
                add(box(x - 60, a, x + wide + 60, b), rise - 60, TOP, 176, GRASS, SKY, ends)
                add(box(x, a, x + wide, b), rise, TOP, 186, STONE, SKY, ends)

    def board(tex, x, lo, hi):
        lay(box(x, lo, x + 8, hi), TOP, SKY, 1)
        hang(tex, x, lo, hi, 0, TOP, 226)
        sign(x, lo, x, hi, tex)

    def block(x, y, w, d, h, tex): add(box(x, y, x + w, y + d), h, TOP, 180, STONE, SKY, tex)

    # Behind the start: the way back is shut.
    add(box(0, -SOUTH, 60, DECK0), 268, TOP, 176, STONE, SKY, 'TWABUT'); add(box(0, 320, 60, NORTH), 268, TOP, 176, STONE, SKY, 'TWABUT')
    lay(box(0, -320, 12, 320), 268, wall='TWBACK'); hang('TWBACK', 0, -320, 320, 0, 268, 200)

    board('TWGAN1', 940, -300, 300)
    bridge(1300, 190, 268, 'TWOVRA', 'TWOVRC')
    board('TWBIL1', 2240, -760, -376)
    bridge(2840, 190, 268, 'TWOVRB', 'TWOVRC')
    board('TWGAN2', 6260, 980, 1580)
    board('TWBIL2', 7000, 520, 904)
    bridge(8060, 300, 360, 'TWOASI', 'TWOASI', 1280, 'TWOASE', 380)
    bridge(12250, 130, 316, 'TWTRAN', 'TWTRAN')
    board('TWBIL3', 12800, -760, -376)
    board('TWGAN3', 13560, -300, 300)

    # The business park south of the road, offices and a motel to the north.
    for x, side, w, d, h, tex in ((900, -1, 340, 240, 150, 'TWOFFC'), (1640, -1, 420, 200, 100, 'TWWARE'), (1750, 1, 380, 260, 220, 'TWOFFC'), (2380, 1, 300, 200, 180, 'TWMOTL'),
                                  (3300, -1, 460, 220, 108, 'TWWARE'), (3900, 1, 420, 200, 200, 'TWOFFC'), (4300, -1, 420, 200, 104, 'TWWARE'), (5100, -1, 340, 180, 150, 'TWOFFC'), (5300, 1, 300, 200, 170, 'TWMOTL'),
                                  (6500, 1, 460, 240, 230, 'TWOFFC'), (6420, -1, 420, 240, 104, 'TWWARE'), (7300, -1, 460, 220, 112, 'TWWARE'), (8800, 1, 340, 220, 190, 'TWMOTL'), (8800, -1, 460, 240, 108, 'TWWARE'),
                                  (9700, 1, 420, 180, 180, 'TWOFFC'), (10100, -1, 420, 180, 104, 'TWWARE'), (11050, -1, 340, 180, 160, 'TWOFFC'), (11300, 1, 420, 200, 220, 'TWOFFC'),
                                  (12800, 1, 400, 240, 200, 'TWMOTL'), (13300, -1, 420, 240, 108, 'TWWARE'), (14300, 1, 460, 260, 240, 'TWOFFC'), (14400, -1, 420, 180, 108, 'TWWARE')):
        y0, y1 = height(x), height(x + w)
        block(x, max(y0, y1) + 1160 if side > 0 else min(y0, y1) - 700 - d, w, d, h, tex)

    # Twin lamps down the median, reflectors on the shoulders, arrows into the bends.
    for x in range(300, 15300, 512):
        if not any(a - 90 < x < b + 90 for a, b in ((1300, 1490), (2840, 3030), (8060, 8360), (12250, 12380))):
            thing(x, height(x) + 520 if x < 14100 else 800, 12406, 180)
    for (a, b), (x, y) in zip(LOWER, LOWER[1:]):
        bend = 2 if b < y else 3 if b > y else 0
        for u in range(a + 384, x - 64, 384 if bend else 768):
            if bend: lamp(u, height(u) + (264 if y > b else -264), bend)
            else: [lamp(u, b + s * 268) for s in (-1, 1)]
    for x, y, mode in ((3096, -230, 2), (5760, 1410, 3), (8912, 1520, 3), (11520, -132, 2)):
        lamp(x, y, mode)

    thing(920, 0, 12403, 180)
    thing(128, 0, 12405, 0)
    thing(6400, 1280, 12407, 180)
    for x, y in ((1780, 0), (7488, 1280), (12992, 0)):
        thing(x, y, 12400, 180)
    for x, y in ((3136, 0), (7168, 1280), (10368, 704), (13312, 0)):
        thing(x, y - 230, 2012)
        thing(x + 54, y - 230, 2049)
    def group(x, y, types):
        for i, typ in enumerate(types):
            thing(x + 74 * i, y + (0, -48, 62, 25, -15)[i], typ, 180, False, True)
    group(2230, 0, (12102, 12102, 12101, 12102))
    group(6550, 1280, (12101, 12102, 12102))
    group(8470, 1280, (12100, 12102, 12100))
    group(11900, 0, (12102, 12101, 12102))
    group(13640, 0, (12100, 12102, 12102, 12100))

    # The arm across the lane flies away when struck and never locks anybody out.
    for s in (-1, 1):
        add(box(14848, s * 384 - 192, 14888, s * 384 + 192), 192, TOP, 222, STONE, SKY, 'LM11C')
        for x in range(14240, 15040, 128):
            lamp(x, s * 176)
    thing(14848, 0, 12404, 180)
    for lo, lit in ((-640, 212), (0, 211)):
        add(box(15352, lo, 15360, lo + 640), 0, 252, lit, ROAD, SKY, 'TWCANP')
        add(box(15360, lo, 15600, lo + 640), 0, 192, lit, ROAD, 'OHCEIL', 'TWCANP')
    hang('TWCANP', 15360, -640, 0, 192, 252, 226); hang('TWCANP', 15360, 0, 640, 192, 252, 226)
    add(box(15600, -640, 16000, 640), 0, 192, 210, ROAD, 'OHCEIL', 'TWCANP')
    add(box(15744, -640, 16000, 640), 0, 192, 230, 'NRFIN', 'OHCEIL', 'TWABUT')
    sign(15744, -640, 15744, 640, None, dict(special=243, playercross=True))
    sign(16000, -640, 16000, 640, 'TWWELC'); hang('TWWELC', 16000, -640, 640, 0, 192, 220)
