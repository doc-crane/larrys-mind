"""MAP02 opening drive: Arlington Heights Road into Elk Grove Village.

The level starts behind the wheel of the Tempo a mile south of town. The road
bends past an all-night gas station, through a barrel roadblock and up to the
town line, where a ROAD CLOSED barricade stops the car. The posts are 40 units
apart: wide enough to walk through, too narrow for the car, so the hero parks
and walks the last stretch to the Higgins Road crossing where the level always
began. North is up; everything here sits south of y=-245.
"""
from shapely.geometry import LineString, box, Polygon, Point
from shapely import set_precision
from math import hypot

GRASS, ROAD, WOOD, BRICK, SKY = 'ILGRASS', 'ILROAD', 'ILPLANK', 'ILBRICK', 'F_SKY1'
CEIL = 176          # low sky so the canopy and shop fronts get short faces
HW = 109            # half road width, matches Arlington Hts Rd north of here
VERGE = 150
TOWN = -245         # where the existing map begins
LINE = LineString([(0, -4800), (0, -3700), (760, -3000), (760, -2250), (0, -1550), (0, TOWN)])
CLIP = box(-3000, -6000, 3000, TOWN)
LOT = box(869, -2930, 1560, -2330)


def snap(g):
    g = set_precision(g.intersection(CLIP), 1.0)
    if g.geom_type == 'MultiPolygon':
        g = max(g.geoms, key=lambda p: p.area)
    return g.buffer(0)


def along(d):
    """Point and unit heading d units along the road."""
    p = LINE.interpolate(d)
    q = LINE.interpolate(min(LINE.length, d + 1))
    n = hypot(q.x - p.x, q.y - p.y) or 1
    return p.x, p.y, (q.x - p.x) / n, (q.y - p.y) / n


def make_drive(layer, obj, sign):
    def area(poly, h, floor, wall, light=196, c=CEIL, **kw):
        layer(poly, h, c, light, floor, SKY, wall, **kw)

    def block(a, b, x, y, h, wall, floor='RMDECK', light=176):
        layer(box(a, b, x, y), h, CEIL, light, floor, SKY, wall)

    def tree(x, y, kind=1):
        obj(x, y, 12020 + kind)
        layer(box(x - 13, y - 13, x + 13, y + 13), 32, CEIL, 153, GRASS, SKY, WOOD)

    verge = snap(LINE.buffer(HW + VERGE, join_style='round').union(LOT))
    fence = snap(verge.buffer(8, join_style='mitre').difference(verge))
    # A closed sky sector against the fence acts as a solid vertical curtain
    # across the next bend. Keep the sightline open all the way to the
    # warehouses, stopping short of the cafe. The compiler blocks the edges
    # of '-' sectors, so the new scenery cannot bypass the town roadblock.
    backdrop = box(-1200, -5160, 2360, -540).union(box(-680, -560, 380, TOWN))
    area(backdrop, 4, GRASS, '-', 166, c=640)
    area(fence, 35, WOOD, WOOD, 178)
    area(verge, 4, GRASS, BRICK)
    area(snap(LINE.buffer(HW, cap_style='flat', join_style='round')), 0, ROAD, BRICK)
    # Lane paint stops at the barricade so its board and posts are single faces.
    gap = box(-300, -650, 300, -606)
    for side in (-103, 103):
        for part in snap(LINE.offset_curve(side, join_style='round').buffer(2, cap_style='flat')).difference(gap).geoms:
            area(part, 0, 'ILWHITE', BRICK)
    for part in snap(LINE.buffer(5, cap_style='flat', join_style='round')).difference(gap).geoms:
        area(part, 0, 'ILYELLOW', BRICK)

    # Business park warehouses behind the fence give the road a skyline.
    for rect in [(-760, -4500, -330, -3900), (-700, -3500, -340, -2700), (330, -4500, 900, -3950),
                 (1240, -3700, 1900, -3050), (1650, -2900, 2100, -2300), (1060, -2150, 1600, -1600),
                 (-700, -2400, -300, -1700), (-650, -1400, -320, -800), (330, -1200, 700, -700)]:
        mass = set_precision(box(*rect).difference(verge.buffer(24)), 1.0).buffer(0)
        if mass.geom_type == 'MultiPolygon':
            mass = max(mass.geoms, key=lambda p: p.area)
        if mass.area > 1000:
            layer(mass, 148, CEIL + 64, 170, 'RMDECK', SKY, 'ILCARGO' if rect[0] > 0 else 'EGMART')

    # Start: the Tempo idles in the northbound lane with the hero at the wheel.
    obj(-62, -4640, 1, 90)
    obj(0, -4640, 12077, 90, arg0=1)
    for x, y, k in [(-200, -4720, 1), (190, -4560, 2), (-210, -4300, 2), (200, -4050, 1), (-195, -3820, 1),
                    (420, -3500, 2), (-90, -3260, 1), (930, -3150, 2), (590, -2700, 1), (590, -2420, 2),
                    (930, -2140, 1), (180, -1700, 2), (-200, -1450, 1), (210, -1050, 2), (-205, -880, 1),
                    (200, -460, 1), (-200, -520, 2)]:
        if verge.contains(Point(x, y).buffer(16)) and LINE.distance(Point(x, y)) > HW + 30:
            tree(x, y, k)

    def foe(x, y, t=12001, ang=270, hard=False):
        obj(x, y, t, ang, hard, False)

    # Straight one: a few Shift Leads standing in the road. Easy roadkill.
    foe(30, -4180); foe(-50, -3990, ang=250); foe(60, -3840, ang=280); foe(-185, -3920, ang=0, hard=True)
    # The bend: two Foot Racers charge head-on.
    foe(470, -3260, 12004, 225); foe(590, -3150, 12004, 225, True)
    # Gas station: the bong duo by the shop, Wine Lady at the pumps, barrels.
    block(1420, -2880, 1560, -2380, 120, BRICK)
    sign(1420, -2880, 1420, -2630, 'EGGAS')
    sign(1420, -2630, 1420, -2380, 'LMSTORE')
    layer(box(1000, -2800, 1320, -2460), 0, 128, 236, 'RMDECK', 'WFCEIL', 'RMPIPE')
    for face in [(1000, -2800, 1320, -2800), (1000, -2460, 1320, -2460), (1000, -2800, 1000, -2460), (1320, -2800, 1320, -2460)]:
        sign(*face, 'LMGASS' if face[1]==face[3] else 'LMBPSIDE')
    for x in (1030, 1276):
        for y in (-2780, -2496):
            layer(box(x, y, x + 14, y + 16), 0, 0, 200, 'RMDECK', 'RMDECK', 'RMPIPE')
    for x in (1110, 1196):
        for y in (-2700, -2576):
            block(x, y, x + 26, y + 18, 56, 'LMPUMPF', 'RMDECK', 220)
    obj(1300, -2620, 12003, 180); foe(1150, -2420, 12005, 220); foe(980, -2760, ang=150); foe(1350, -2860, ang=150, hard=True)
    for x, y in [(1080, -2640), (1250, -2650), (1320, -2520), (1390, -2420)]:
        obj(x, y, 2035)
    obj(1460, -2340, 2049); obj(1395, -2860, 2012)
    # Roadblock across the second bend: a line of barrels, gunmen behind it.
    x0, y0, dx, dy = along(LINE.project(Point(380, -1900)))
    nx, ny = -dy, dx
    for k in range(-3, 4):
        obj(x0 + nx * 32 * k, y0 + ny * 32 * k, 2035)
    for k, t in [(-2, 12001), (0, 12001), (2, 12001), (1, 12004)]:
        foe(x0 + nx * 58 * k + dx * 120, y0 + ny * 58 * k + dy * 120, t, 315)
    foe(x0 + nx * 190 + dx * 60, y0 + ny * 190 + dy * 60, 12005, 300, True)
    # Town line: the welcome sign, then a last crowd at the barricade.
    obj(200, -1270, 12025)
    foe(-40, -1050); foe(60, -930, ang=260); foe(0, -790, 12004); foe(-190, -840, 12005, 330)
    foe(150, -720, ang=250, hard=True)
    # ROAD CLOSED: a board across the lanes and striped posts 40 apart out to the fences.
    y0, y1 = -640, -616
    block(-64, y0, 64, y1, 68, 'LMBARR', 'RMDECK', 210)
    for y in (y0,y1):sign(-64,y,64,y,'LMCLOSD')
    for sgn in (-1, 1):
        x = 64
        while x < HW + VERGE:
            x += 40
            a, b = x, min(x + 24, HW + VERGE + 8)
            block(min(sgn * a, sgn * b), y0, max(sgn * a, sgn * b), y1, 48, 'LMBARR', 'RMDECK', 210)
            x = b
    obj(70, -560, 2008); obj(-70, -560, 2048)
