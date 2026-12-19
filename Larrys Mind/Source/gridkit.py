"""Helpers for building a Chapter 2 map straight from its plan drawing.

The drawings in the project files are on a grid where one square is 128 map
units, x to the east and y counted down the page. `G` converts those squares
to map units (y flipped, north up) and builds rooms the way the drawing shows
them: each area becomes a room with a 24-unit wall centred on its drawn
outline, later areas carve into earlier ones (so a closet drawn inside a room
gets its own walls), and doors, openings and wall signs are placed on the
drawn edges. office.py (MAP09) and mind.py (MAP10) use it.
"""
from math import atan2, degrees, hypot
from shapely.geometry import box

S = 128          # map units per drawing square
WALL = 12        # half the wall thickness


class G:
    def __init__(self, kit):
        self.kit = kit
        self.tag = 0
        self.route = []

    # ------------------------------------------------------------ coordinates
    @staticmethod
    def p(x, y):
        return (round(x * S), round(-y * S))

    @staticmethod
    def r(x0, y0, x1, y1, grow=0):
        """Drawing rectangle (squares) to a map-unit box, grown by `grow` units."""
        return box(round(x0 * S) - grow, round(-y1 * S) - grow, round(x1 * S) + grow, round(-y0 * S) + grow)

    def next_tag(self):
        self.tag += 1
        assert self.tag < 60, 'use-door tags stop at 59'
        return self.tag

    # ------------------------------------------------------------ geometry
    def room(self, x0, y0, x1, y1, h=0, c=128, light=192, floor='LOCARP', ceil='LOCEIL', wall='LOWALL', walls=True, **kw):
        """An area from the drawing, walled on its drawn outline."""
        if walls:
            self.kit.layer(self.r(x0, y0, x1, y1, WALL), 0, 0, light, floor, ceil, wall)
        self.kit.layer(self.r(x0, y0, x1, y1, -WALL), h, c, light, floor, ceil, wall, **kw)

    def block(self, x0, y0, x1, y1, h, c, light, floor, ceil, wall, **kw):
        """A plain sector over the given squares (furniture, pits, hazards)."""
        self.kit.layer(self.r(x0, y0, x1, y1), h, c, light, floor, ceil, wall, **kw)

    def units(self, a, b, x, y, h, c, light, floor, ceil, wall, **kw):
        """A plain sector in map units."""
        self.kit.layer(box(a, b, x, y), h, c, light, floor, ceil, wall, **kw)

    def _edge(self, o, x, y, n, depth=WALL):
        if o == 'h':
            return box(round(x * S), round(-y * S) - depth, round((x + n) * S), round(-y * S) + depth)
        return box(round(x * S) - depth, round(-(y + n) * S), round(x * S) + depth, round(-y * S))

    def door(self, o, x, y, n, tex='LOWOOD', key=0, h=0, light=180, floor='LOCARP', ceil='LOCEIL', jamb='RMPIPE'):
        """A Doom use-door across a drawn wall. key: 129 red, 130 blue, 131 yellow."""
        tag = self.next_tag()
        self.kit.layer(self._edge(o, x, y, n), h, h, light, floor, ceil, jamb, id=tag)
        self.kit.doors[tag] = (tex, key)
        return tag

    def gap(self, o, x, y, n, h=0, c=128, light=180, floor='LOCARP', ceil='LOCEIL', wall='LOWALL', **kw):
        """An open doorway (no door) across a drawn wall."""
        self.kit.layer(self._edge(o, x, y, n), h, c, light, floor, ceil, wall, **kw)

    def shutter(self, o, x, y, n, tag, tex='LMSHUT', h=0, light=180, floor='LOCARP', ceil='LOCEIL', jamb='RMPIPE'):
        """A remote shutter (tag 60 and up) raised by a boss's death special."""
        assert tag >= 60
        self.kit.layer(self._edge(o, x, y, n), h, h, light, floor, ceil, jamb, id=tag)
        self.kit.doors[tag] = (tex, 0)

    def secret_door(self, o, x, y, n, hint, wall, h=0, light=180, floor='LOCARP', ceil='LOCEIL'):
        """A hidden panel (secret.py's hidden_door) across a drawn wall."""
        from secret import hidden_door
        r = self._edge(o, x, y, n)
        hidden_door(self.kit.layer, self.kit.doors, r.bounds, h, self.next_tag(), hint, wall, light)

    def wall_sign(self, x0, y0, x1, y1, tex, special=0, inset=WALL):
        """Texture (and optionally a use special) on a straight one-sided wall,
        given in squares on the drawn outline; `inset` moves it onto the room's
        actual wall face (positive = into the room to the south/east)."""
        a, b = self.p(x0, y0)
        c, d = self.p(x1, y1)
        if a == c:
            a = c = a + inset
        else:
            b = d = b - inset
        self.kit.sign(a, b, c, d, tex, special)

    def plaque(self, o, x, y, n, side, tex, z=72, hgt=48, wall='LOWALL', light=200, floor='LOWOOD', ceil='LOWOOD', special=0):
        """A sign set into a wall: an 8-deep recess whose back wall is exactly
        the sign's height, so the sign never tiles. side +1 when the room is
        south/east of the drawn line, -1 when north/west."""
        if o == 'h':
            Y = round(-y * S) - WALL * side          # the room's wall face
            a, b = (Y, Y + 8) if side > 0 else (Y - 8, Y)
            back = b if side > 0 else a
            self.units(round(x * S), a, round((x + n) * S), b, z, z + hgt, light, floor, ceil, wall)
            self.kit.sign(round(x * S), back, round((x + n) * S), back, tex, special)
        else:
            X = round(x * S) + WALL * side
            a, b = (X - 8, X) if side > 0 else (X, X + 8)
            back = a if side > 0 else b
            self.units(a, round(-(y + n) * S), b, round(-y * S), z, z + hgt, light, floor, ceil, wall)
            self.kit.sign(back, round(-(y + n) * S), back, round(-y * S), tex, special)

    # ------------------------------------------------------------ things
    def put(self, x, y, typ, angle=None, hard=False, ambush=False, **extra):
        X, Y = self.p(x, y)
        if angle is None:
            angle = self.face(x, y)
        self.kit.obj(X, Y, typ, angle, hard, ambush, **extra)

    def face(self, x, y):
        """Turn toward the nearest point on the main route, so enemies face
        the way the player comes in."""
        if not self.route:
            return 270
        tx, ty = min(self.route, key=lambda q: hypot(q[0] - x, q[1] - y))
        if hypot(tx - x, ty - y) < .01:
            return 270
        return round(degrees(atan2(-(ty - y), tx - x))) % 360

    def group(self, x, y, typ, n=1, spacing=.5, hard=False, ambush=False):
        """n enemies around a drawing point, in a loose cluster."""
        offs = [(0, 0), (spacing, 0), (-spacing, 0), (0, spacing), (0, -spacing),
                (spacing, spacing), (-spacing, -spacing), (spacing, -spacing), (-spacing, spacing)]
        for dx, dy in offs[:n]:
            self.put(x + dx, y + dy, typ, None, hard, ambush)
