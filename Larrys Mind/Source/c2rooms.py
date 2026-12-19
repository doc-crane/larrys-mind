"""Shared helpers for the Chapter 2 maps built from the plan drawings
(castle.py for MAP07 and busse.py for MAP08).

The drawings are on a grid of 128-unit squares with y growing down the page.
Map space has north up, so a drawing square (tx, ty) sits at x = 128*tx,
y = -128*ty, as CHAPTER2.md says.

Rooms are drawn the Chapter 1 way, as stacked layers where the topmost layer
wins. A room first punches a void (solid) rectangle the size of its drawing
box, then fills it inset by half a wall, so two rooms that touch on the
drawing end up with a 16-unit wall between them. Doors and arches are laid
across that gap afterwards.
"""
from shapely.geometry import box, Point

U = 128          # one drawing square
HALF = 8         # half a wall


def T(tx, ty):
    return (U * tx, -U * ty)


def R(tx, ty, w, h, inset=0):
    """Drawing rectangle (left, top, width, height) as a map box."""
    return box(U * tx + inset, -U * (ty + h) + inset, U * (tx + w) - inset, -U * ty - inset)


def rect(r):
    """(x0, y0, x1, y1) tuple of a shapely box, for the secret.py helpers."""
    return tuple(round(v) for v in r.bounds)


# Item letters on the drawings. AM rotates through the ammo kinds.
ITEMS = {'H': 2011, 'MK': 2012, 'A': 2018, 'MA': 2019, 'SS': 2013, 'MS': 83, 'BP': 8, 'RK': 2046}
AMMO = [2049, 2048, 2049, 17, 2048, 2046]
# Enemy letters. GU is the Gull outdoors and the Falcon in the castle.
FOES = {'RC': 12100, 'CG': 12101, 'LB': 12102, 'WN': 12104, 'KN': 12106,
        'SL': 12001, 'SD': 12003, 'FR': 12004, 'WL': 12005}
SPREAD = [(0, 0), (60, 0), (-60, 0), (0, 60), (0, -60), (60, 60), (-60, -60), (60, -60), (-60, 60),
          (120, 0), (-120, 0), (0, 120), (0, -120)]


class Plan:
    def __init__(self, kit, gull=12103):
        self.kit = kit
        self.layer = kit.layer
        self.doors = kit.doors
        self.gull = gull
        self.ammo = 0
        self.route = []

    # ------------------------------------------------------------ geometry
    def void(self, poly):
        self.layer(poly, 0, 0, 0, 'RMDECK', 'RMDECK', 'RMPIPE')

    def room(self, tx, ty, w, h, f, c, light, floor, ceil, wall, inset=HALF, **kw):
        self.void(R(tx, ty, w, h))
        self.layer(R(tx, ty, w, h, inset), f, c, light, floor, ceil, wall, **kw)

    def gap(self, o, x, y, L, depth=HALF):
        """The strip of wall a door or arch on the drawing sits in."""
        if o == 'h':
            return box(U * x, -U * y - depth, U * (x + L), -U * y + depth)
        return box(U * x - depth, -U * (y + L), U * x + depth, -U * y)

    def door(self, o, x, y, L, tag, tex, f, key=0, jamb='RMPIPE', light=160, floor='RMDECK', height=128, frame=24):
        # A short frame on each side, so the wall above the opening is the
        # jamb material and not more door, and outdoor gates get a lintel.
        if frame:
            self.layer(self.gap(o, x, y, L, HALF + frame), f, f + height, light, floor, floor, jamb)
        self.layer(self.gap(o, x, y, L), f, f, light, floor, floor, jamb, id=tag)
        self.doors[tag] = (tex, key)

    def arch(self, o, x, y, L, f, c, light, floor, ceil, wall):
        self.layer(self.gap(o, x, y, L), f, c, light, floor, ceil, wall)

    def trigger(self, x0, y0, x1, y1, special, f, c, light, floor, ceil, wall):
        """A walk-over line across a room: a hairline strip one light step off
        its room, so the compiler makes a real line, with the special on the
        strip's first edge."""
        if y0 == y1:
            strip = box(min(x0, x1), y0, max(x0, x1), y0 + 2)
        else:
            strip = box(x0, min(y0, y1), x0 + 2, max(y0, y1))
        self.layer(strip, f, c, light + 1, floor, ceil, wall)
        self.kit.sign(x0, y0, x1, y1, None, dict(special))

    # -------------------------------------------------------------- things
    def put(self, code, tx, ty, n=1, angle=None, hard=False, **extra):
        x, y = T(tx, ty)
        if code in FOES or code == 'GU':
            typ = self.gull if code == 'GU' else FOES[code]
        elif code == 'AM':
            typ = AMMO[self.ammo % len(AMMO)]
            self.ammo += 1
        else:
            typ = ITEMS[code]
        for dx, dy in SPREAD[:n]:
            a = angle if angle is not None else self.face(x + dx, y + dy)
            ambush = typ >= 12000
            self.kit.obj(x + dx, y + dy, typ, a, hard, ambush, **extra)

    def face(self, x, y):
        """Enemies look toward the nearest stretch of the main route."""
        from math import atan2, degrees
        if not self.route:
            return 270
        px, py = min(self.route, key=lambda p: (p[0] - x) ** 2 + (p[1] - y) ** 2)
        if (px - x) ** 2 + (py - y) ** 2 < 1:
            return 270
        return round(degrees(atan2(py - y, px - x))) % 360
