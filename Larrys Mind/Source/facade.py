"""Pictures that belong to a wall rather than to a line.

front() cuts a shallow row of sectors in front of a wall. Outdoors their sky
follows the outline of the roof. fit() is called by level.py for every side:
it lays a front picture across the whole wall in one piece, doorways included,
and stretches the other pictures to the face they hang on. Side offsets are in
map units.
"""


from math import hypot


class Facades:
    def __init__(self, faces, runs=(), square=(), glow=None, fronts=None, tall=None, spare=None):
        self.faces, self.runs, self.square = faces, set(runs), set(square)
        self.glow, self.fronts, self.tall, self.spare = glow or {}, fronts or {}, tall or {}, spare or {}
        self.placed = []

    def front(self, g, o, x, y, n, side, tex, top, floor, ceil, light, base=0, profile=None, step=8, more=0, lit=214):
        """Hang tex on the drawn wall (o, x, y, n) from base to top. side as in
        gridkit's plaque. profile maps 0..1 along the wall to a roof height."""
        if o == 'h':
            face, lo = round(-y * 128) - 12 * side, round(x * 128)
        else:
            face, lo = round(x * 128) + 12 * side, round(-(y + n) * 128)
        lo, width = lo - more, round(n * 128) + 2 * more      # more: out to the corners
        self.placed.append((tex, 0 if o == 'h' else 1, face, lo, lo + width, base, top, lit))
        count = 1 if profile is None else width // step
        for i in range(count):
            p, q = lo + width * i // count, lo + width * (i + 1) // count
            high = top if profile is None else round(profile((i + .5) / count))
            near, far = sorted((face, face + (-8 if o == 'h' else 8) * side))
            g.units(*((p, near, q, far) if o == 'h' else (near, p, far, q)), base, high, light, floor, ceil, tex)

    def fit(self, side, here, there, length, a, b):
        length = hypot(b[0] - a[0], b[1] - a[1])
        parts = {'mid': ('texturemiddle', here['heightceiling'] - here['heightfloor'])}
        if there is not None:
            parts = {'bottom': ('texturebottom', there['heightfloor'] - here['heightfloor']),
                     'top': ('texturetop', here['heightceiling'] - there['heightceiling']),
                     'mid': ('texturemiddle', min(here['heightceiling'], there['heightceiling']) - max(here['heightfloor'], there['heightfloor']))}
        for part, (key, rise) in parts.items():
            name = side.get(key)
            if rise <= 0 or not length:
                continue
            if name in self.glow:
                side.update(light=self.glow[name], lightabsolute=True)
            if name in self.fronts:
                for tex, axis, line, lo, hi, base, top, lit in self.placed:
                    other = 1 - axis
                    if tex == name and abs(a[other] - line) < 1 and abs(b[other] - line) < 1 and lo - 1 <= min(a[axis], b[axis]) and max(a[axis], b[axis]) <= hi + 1:
                        break
                else:
                    side[key] = self.spare.get(name, self.spare.get(None, name))
                    continue
                width, height = self.fronts[name]
                start = a[axis] - lo if b[axis] > a[axis] else hi - a[axis]
                side.update({'scalex_' + part: round(width / (hi - lo), 6), 'scaley_' + part: round(height / (top - base), 6),
                             'light': lit, 'lightabsolute': True, 'offsetx_' + part: round(start - side.get('offsetx', 0), 3)})
                if part == 'mid':
                    side['offsety_mid'] = round(top - here['heightceiling'], 3)
                elif part == 'top':
                    side['offsety_top'] = base - there['heightceiling']
            elif name in self.faces:
                width, height = self.faces[name]
                if name in self.runs:
                    side['scaley_' + part] = round(height / self.tall.get(name, rise), 6)
                    if name in self.square:
                        side['scalex_' + part] = side['scaley_' + part]
                else:
                    side['scalex_' + part] = round(width * max(1, round(length / width * height / rise)) / length, 6)
                    side['scaley_' + part] = round(height / rise, 6)
                    side['offsetx_' + part] = -side.get('offsetx', 0)
