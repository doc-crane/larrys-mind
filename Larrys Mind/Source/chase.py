"""The Tempo chase that ends MAP08: Regional's limo out of Busse Woods.

Walking up to the limo at the red gate cuts to the hero back behind the
wheel of the Tempo on Higgins Road, the limo a block ahead (ChaseCue in
castlebusse.zs does the cut and seats him, as MAP02's drive does at the
start). The limo keeps just out of reach: it speeds up when the Tempo closes
in and waits when it falls back, so the chase lasts. Higgins Road runs east,
bends onto Golf Road through Schaumburg, and turns north up the office park
drive to Regional's tower. The limo pulls into the garage, the door comes
down, and the driveway in front of it is the exit.

Built the same way as drive.py: a road centre line and verges. The verge's
outer wall is a painted strip-mall backdrop (BWSUBUR) with the street signs
(Higgins, Golf, Schaumburg) set into it at the straight stretches. The strip sits north
of the park (y > 1400) and touches nothing else in the map.
"""
from shapely.geometry import LineString, box, Point
from shapely import set_precision
from math import hypot

GRASS, ROAD, BRICK, SKY, CONC = 'ILGRASS', 'ILROAD', 'ILBRICK', 'F_SKY1', 'LMCONC'
CEIL = 260
HW = 128
VERGE = 140
LINE = LineString([(0, 1700), (5200, 1700), (6200, 2700), (11600, 2700), (12400, 3500), (12400, 7200)])
GARAGE_Y = 7600


def snap(g):
    g = set_precision(g, 1.0).buffer(0)
    if g.geom_type == 'MultiPolygon':
        g = max(g.geoms, key=lambda p: p.area)
    return g


def along(d):
    p = LINE.interpolate(d)
    q = LINE.interpolate(min(LINE.length, d + 1))
    n = hypot(q.x - p.x, q.y - p.y) or 1
    return p.x, p.y, (q.x - p.x) / n, (q.y - p.y) / n


def build(kit, plan):
    layer, obj, sign = kit.layer, kit.obj, kit.sign

    def area(poly, h, floor, wall, light=200, c=CEIL, **kw):
        layer(poly, h, c, light, floor, SKY, wall, **kw)

    verge = snap(LINE.buffer(HW + VERGE, join_style='round'))
    area(verge, 4, GRASS, 'BWSUBUR', 200)
    # Street signs: a short stretch of each straight verge edge gets its own
    # sector so its wall can carry the sign panel.
    E = HW + VERGE
    for x0, y0, x1, y1, tex in [(1200, 1700 + E, 1456, 1700 + E, 'BWHIGG'), (3400, 1700 - E, 3656, 1700 - E, 'BWHIGG'),
                                (7000, 2700 + E, 7256, 2700 + E, 'BWGOLF'), (9600, 2700 - E, 9856, 2700 - E, 'BWGOLF'),
                                (12400 + E, 4600, 12400 + E, 4856, 'BWSCHM'), (12400 - E, 5400, 12400 - E, 5656, 'BWSCHM')]:
        nx, ny = (16 if x0 == x1 else 0), (16 if y0 == y1 else 0)
        sx = -nx if x0 > 12400 else nx
        sy = -ny if y0 > 1700 + (1000 if x0 > 6000 else 0) else ny
        area(box(min(x0, x0 + sx), min(y0, y0 + sy), max(x1, x1 + sx), max(y1, y1 + sy)), 4, GRASS, 'BWSUBUR', 200)
        sign(x0, y0, x1, y1, tex)
    road = snap(LINE.buffer(HW, cap_style='flat', join_style='round'))
    area(road, 0, ROAD, BRICK, 206)
    for side in (-118, 118):
        area(snap(LINE.offset_curve(side, join_style='round').buffer(2, cap_style='flat')), 0, 'ILWHITE', BRICK, 206)
    d = 0
    while d < LINE.length - 400:
        seg = LineString([LINE.interpolate(d), LINE.interpolate(d + 160)])
        area(snap(seg.buffer(4, cap_style='flat')), 0, 'ILYELLOW', BRICK, 206)
        d += 400

    # The office park: Regional's tower closes the end of the drive. The
    # garage door is open until the limo is inside (tag 91).
    end = LINE.coords[-1]
    tower = box(end[0] - 900, GARAGE_Y, end[0] + 900, GARAGE_Y + 700)
    lot = box(end[0] - 600, end[1] - 100, end[0] + 600, GARAGE_Y)
    area(lot, 0, ROAD, 'BWOFFC', 214)
    layer(box(end[0] - 600, GARAGE_Y - 40, end[0] - 160, GARAGE_Y), 0, 0, 0, 'RMDECK', 'RMDECK', 'BWOFFC')
    layer(box(end[0] + 160, GARAGE_Y - 40, end[0] + 600, GARAGE_Y), 0, 0, 0, 'RMDECK', 'RMDECK', 'BWOFFC')
    layer(box(end[0] - 160, GARAGE_Y - 24, end[0] + 160, GARAGE_Y), 0, 128, 180, CONC, 'RMDECK', CONC, id=91)
    kit.doors[91] = ('BWGARG', 0)
    layer(box(end[0] - 200, GARAGE_Y, end[0] + 200, GARAGE_Y + 400), 0, 128, 120, CONC, 'RMDECK', CONC)
    sign(end[0] - 600, GARAGE_Y - 40, end[0] - 160, GARAGE_Y - 40, 'BWOFFC')
    sign(end[0] + 160, GARAGE_Y - 40, end[0] + 600, GARAGE_Y - 40, 'BWOFFC')
    sign(end[0] - 600, end[1] - 100, end[0] - 600, GARAGE_Y, 'BWOFFC')
    sign(end[0] + 600, end[1] - 100, end[0] + 600, GARAGE_Y, 'BWOFFC')
    # Exit: the driveway in front of the garage.
    plan.trigger(end[0] - 590, GARAGE_Y - 260, end[0] + 590, GARAGE_Y - 260, dict(special=243, playercross=True),
                 0, CEIL, 214, ROAD, SKY, 'BWOFFC')

    # The cut lands here: the Tempo idles on Higgins, the limo a block ahead.
    obj(200, 1640, 12077, 0, id=92)
    obj(200, 1640, 12126, 0, id=90, arg0=92, arg1=93, arg2=94)
    d0 = 900
    x, y, dx, dy = along(d0)
    limo = (x - dy * 60, y + dx * 60)
    # Limo route: a spot every 500 units along the right lane, then into the garage.
    spots = []
    d = d0 + 500
    while d < LINE.length:
        x, y, dx, dy = along(d)
        spots.append((x - dy * 60, y + dx * 60))
        d += 500
    spots += [(end[0], end[1] + 200), (end[0], GARAGE_Y + 200)]
    for k, (x, y) in enumerate(spots):
        obj(round(x), round(y), 9001, 0, id=900 + k, arg0=1 if k == len(spots) - 1 else 0, arg1=91 if k == len(spots) - 1 else 0)
    obj(round(limo[0]), round(limo[1]), 12120, 0, id=93, arg0=900, arg1=len(spots))

    # Trouble on the road: Lanyard Bros and Cart Guys to run down, a rent-a-cop
    # roadblock of parked cruisers at the Golf Road bend, barrels.
    def foe(dist, side, typ, ang=180):
        x, y, dx, dy = along(dist)
        obj(round(x - dy * side), round(y + dx * side), typ, ang, False, False)
    for dist, side in [(2000, -40), (2060, 30), (2120, -70), (2200, 50), (2240, 0)]:
        foe(dist, side, 12102)
    for dist, side in [(3200, -60), (4300, 60), (8200, -40), (10200, 50)]:
        foe(dist, side, 12101)
    rb = 6300
    x, y, dx, dy = along(rb)
    for side in (-102, 0, 102):
        obj(round(x - dy * side + dx * 40), round(y + dx * side + dy * 40), 12121, 90, arg0=4, arg1=1)
    for side in (-120, -40, 40, 120):
        foe(rb + 160, side, 12100)
    for dist, side in [(7600, -80), (7640, -40), (7680, 0), (9000, 70), (9040, 100), (11200, -60)]:
        x, y, dx, dy = along(dist)
        obj(round(x - dy * side), round(y + dx * side), 2035)
    for dist, side in [(9800, -60), (9850, 0), (9900, 60), (9950, -30), (10000, 30), (10050, 0)]:
        foe(dist, side, 12102)
    for dist, side in [(12000, -70), (12100, 70)]:
        foe(dist, side, 12100)
    for dist in (2600, 5400, 8800, 11600):
        x, y, dx, dy = along(dist)
        obj(round(x - dy * 200), round(y + dx * 200), 12021 + (dist // 100) % 2)
