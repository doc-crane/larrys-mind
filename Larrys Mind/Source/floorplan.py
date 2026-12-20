"""Shared building kit for the Chapter 2 maps drawn on the 128-unit plan grid
(chapter-2 drawings: x = 128*tx, y = -128*ty, north is up).

Rooms are inset from their drawn outline, so neighbouring rooms end up with a
solid wall between them (2*WALL thick) and the gap is what a door or an
opening bridges. Doors follow the Chapter 1 rules: use-doors take tags under
60 (the compiler gives them Door_Open / Door_LockedRaise), remote shutters
take 60 and up and open from a line special.
"""
from shapely.geometry import box
from secret import hidden_door, HIDDEN

T = 128
WALL = 12
E = WALL / T   # a room's inset, in plan squares
KEYS = {'blue': ('ILBLUE', 130), 'yellow': ('RMGATE', 131), 'red': ('RMLIFT', 129)}


def P(tx, ty):
    return (round(T * tx), round(-T * ty))


def rect(tx, ty, tw, th, inset=WALL):
    """Box for a drawn area, inset on every side."""
    return box(round(T * tx) + inset, round(-T * (ty + th)) + inset,
               round(T * (tx + tw)) - inset, round(-T * ty) - inset)


def trect(x0, y0, x1, y1):
    """Box between two plan points given in tiles (any order)."""
    a, b = P(x0, y0), P(x1, y1)
    return box(min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1]))


class Plan:
    def __init__(self, kit):
        self.k = kit
        self.tag = 1          # use-doors and hidden panels
        self.remote = 60      # shutters opened by a line special
        self.pending = []     # doors and openings, laid last so no room covers them

    # ------------------------------------------------------------ geometry
    def layer(self, poly, z, c, light, floor, ceil, wall, **kw):
        self.k.layer(poly, z, c, light, floor, ceil, wall, **kw)

    def room(self, tx, ty, tw, th, z, c, light, floor, ceil, wall, inset=WALL, **kw):
        r = rect(tx, ty, tw, th, inset)
        self.layer(r, z, c, light, floor, ceil, wall, **kw)
        self.cur = (z, c, light, floor, ceil)
        return r

    def rooms(self, parts, z, c, light, floor, ceil, wall, inset=WALL, **kw):
        """One room made of several drawn boxes (an L or a T), inset as a whole."""
        from shapely.ops import unary_union
        u = unary_union([rect(*p, inset=0) for p in parts]).buffer(-inset, join_style=2)
        self.layer(u, z, c, light, floor, ceil, wall, **kw)
        self.cur = (z, c, light, floor, ceil)
        return u

    def area(self, x0, y0, x1, y1, z, c, light, floor, ceil, wall, **kw):
        """Exact box between two plan points (no inset): furniture, pits, ledges."""
        r = trect(x0, y0, x1, y1)
        self.layer(r, z, c, light, floor, ceil, wall, **kw)
        return r

    def void(self, x0, y0, x1, y1):
        self.k.layer(trect(x0, y0, x1, y1), 0, 0)

    def block(self, x0, y0, x1, y1, top, toptex, wall, light=None):
        """Solid furniture standing in the last room built: its top is at
        height top, its ceiling is the room's, so only its sides show."""
        z, c, l, f, ceil = self.cur
        r = trect(x0, y0, x1, y1)
        self.layer(r, top, c, light or l, toptex, ceil, wall)
        return r

    def hanging(self, x0, y0, x1, y1, texture, drop=48, edge='OHSIGNE', faces='both'):
        """An overhead sign: a bulkhead hung from the last room's ceiling with
        the sign on both long faces (drop units tall, like the texture)."""
        z, c, l, f, ceil = self.cur
        r = trect(x0, y0, x1, y1)
        self.layer(r, z, c - drop, l, f, ceil, edge)
        a, b, X, Y = r.bounds
        if faces == 'both':
            faces = 'ns' if X - a >= Y - b else 'we'
        # Plan north is +y in map units.
        for f in faces:
            self.k.sign(*{'s': (a, b, X, b), 'n': (a, Y, X, Y), 'w': (a, b, a, Y), 'e': (X, b, X, Y)}[f], texture)
        return r

    def wallsign(self, x0, y0, x1, y1, texture, facing, *, wall, drop=48):
        """A sign on a bulkhead against a wall; facing is the side that shows
        ('n', 's', 'e' or 'w', the direction the reader looks from)."""
        # On a flush mount the entire wall below the sign shares the
        # bulkhead material. Never let thin hanging-sign trim fill this face.
        return self.hanging(x0, y0, x1, y1, texture, drop, wall, facing)

    # --------------------------------------------------------------- doors
    def _gap(self, o, tx, ty, n, margin, depth):
        """The door opening across the wall line: o='h' runs along y=ty from
        tx to tx+n, o='v' along x=tx from ty to ty+n."""
        margin = round(margin)
        if o == 'h':
            x0, x1 = round(T * tx) + margin, round(T * (tx + n)) - margin
            y = round(-T * ty)
            return box(x0, y - depth, x1, y + depth)
        y0, y1 = round(-T * (ty + n)) + margin, round(-T * ty) - margin
        x = round(T * tx)
        return box(x - depth, y0, x + depth, y1)

    def opening(self, o, tx, ty, n, z, head, light, floor, ceil, wall, margin=16, **kw):
        """A doorless opening through the wall with a lintel at z+head."""
        g = self._gap(o, tx, ty, n, margin, WALL)
        self.pending.append(lambda: self.layer(g, z, z + head, light, floor, ceil, wall, **kw))
        return g

    def door(self, o, tx, ty, n, z, tex, light=176, key=None, head=128, floor='RMDECK',
             frame='RMPIPE', margin=16, tag=None, width=None):
        """A Doom door in the wall: a 16-unit slab between two lintels, so it
        opens to a door-sized height whatever the rooms' ceilings are."""
        if key:
            default, lock = KEYS[key]
            tex = tex or default
            width = width or 128     # key doors are one panel wide, as in Chapter 1
        else:
            lock = 0
        if width:
            margin = (n * T - width) / 2
        if tag is None:
            tag = self.tag
            self.tag += 1
        def lay():
            self.layer(self._gap(o, tx, ty, n, margin, WALL + 8), z, z + head, light, floor, frame, frame)
            self.layer(self._gap(o, tx, ty, n, margin, 8), z, z, light, floor, frame, tex, id=tag)
        self.pending.append(lay)
        self.k.doors[tag] = (tex, lock)
        return tag

    def shutter(self, o, tx, ty, n, z, tex, light=176, head=128, floor='RMDECK', frame='RMPIPE', margin=16):
        """A remote shutter, opened by a line special elsewhere."""
        tag = self.remote
        self.remote += 1
        self.door(o, tx, ty, n, z, tex, light, None, head, floor, frame, margin, tag)
        return tag

    def secret(self, o, tx, ty, n, z, hint, wall, light=176, head=128, margin=16):
        """A hidden panel (flagged secret on the automap) that opens on use."""
        tag = self.tag
        self.tag += 1
        def lay():
            self.layer(self._gap(o, tx, ty, n, margin, WALL + 8), z, z + head, light, 'RMDECK', wall, wall)
            g = self._gap(o, tx, ty, n, margin, 8)
            hidden_door(self.k.layer, self.k.doors, g.bounds, z, tag, hint, wall, light)
        self.pending.append(lay)
        return tag

    def flush(self):
        """Lay the doors and openings, after every room."""
        for f in self.pending:
            f()
        self.pending.clear()

    # ------------------------------------------------------- line specials
    def lines(self, poly, special, texture=None):
        """Put a line special (dict) on every edge of a box."""
        x0, y0, x1, y1 = poly.bounds
        for a, b, c, d in [(x0, y0, x1, y0), (x1, y0, x1, y1), (x0, y1, x1, y1), (x0, y0, x0, y1)]:
            self.k.sign(a, b, c, d, texture, special)

    def face(self, x0, y0, x1, y1, texture, special=0):
        """Texture (and optionally a special) on one wall, given in tiles."""
        a, b = P(x0, y0)
        c, d = P(x1, y1)
        self.k.sign(a, b, c, d, texture, special)

    # -------------------------------------------------------------- things
    def thing(self, tx, ty, typ, angle=90, **kw):
        x, y = P(tx, ty)
        self.k.obj(x, y, typ, angle, **kw)

    def group(self, tx, ty, typ, n=1, angle=90, spacing=56, hard=False, ambush=True, **kw):
        """n enemies standing together around a plan point, in a tidy cluster."""
        spots = [(0, 0), (1, 0), (0, 1), (1, 1), (-1, 0), (0, -1), (-1, 1), (1, -1), (-1, -1), (2, 0), (0, 2), (2, 1)]
        x, y = P(tx, ty)
        for dx, dy in spots[:n]:
            self.k.obj(x + dx * spacing, y - dy * spacing, typ, angle, hard, ambush, **kw)


# Width and height in map units of indivisible panels. Trim on the edges of
# furniture takes its own material, never part of a picture or word.
_PANELS = {
    'OHHS1': (224, 112), 'OH737N': (64, 112), 'OH737A': (64, 120), 'OHENG': (64, 56),
    'OHARCH': (64, 128), 'OHTUG': (115, 40), 'OHCART': (96, 44),
    'OHFLAP': (64, 80), 'OHODOOR': (64, 128), 'OHPOD': (128, 44),
    'ROBANR': (256, 96), 'ROLECT': (64, 80), 'ROSVCD': (256, 112),
    'ROTRLD': (128, 104), 'ROHNT': (64, 128), 'ROVEGH': (128, 128),
    'LMSW1': (64, 128), 'LMSHUT': (128, 128),
}
# Long runs can take several complete display bays.
_BAYS = {
    'OHSHELF': (128, 128), 'OHSHLFH': (128, 128), 'OHSEATS': (128, 32),
    'OHWIND': (256, 192), 'OHBARW': (128, 128), 'OHBARF': (160, 44),
    'ROBARF': (160, 44), 'ROREGD': (128, 44), 'RODESK': (160, 44),
    'ROBALLW': (192, 144), 'ROELEV': (128, 128), 'ROTRLR': (128, 128),
}


def terminal_fit(side, here, there, a, b):
    """Fit complete panels in O'Hare and Rosemont after applying wall signs."""
    width = abs(a[0] - b[0]) + abs(a[1] - b[1])
    floor, ceiling = here['heightfloor'], here['heightceiling']
    if there is None:
        part, height = 'mid', ceiling - floor
    elif there['heightceiling'] < ceiling:
        part, height = 'top', ceiling - max(floor, there['heightceiling'])
    elif there['heightfloor'] > floor:
        part, height = 'bottom', min(ceiling, there['heightfloor']) - floor
    else:
        return
    key = 'texturemiddle' if part == 'mid' else 'texture' + part
    name = side.get(key)
    if not name or height <= 0:
        return
    if name.startswith('ROBTH'):
        # Each booth has one branded backboard and plain fabric returns.
        if width < 100:
            side[key] = 'RODRAPE'
            return
        w, h = 128, 120
    elif name == 'ROVEGAS':
        # The west face is split in three by the secret. Continue its artwork
        # from the compiler's texture offset across the closed panel.
        width = 435
        side['offsetx'] = round(side.get('offsetx', 0) * 128 / width)
        w, h = 128, 128
    elif name == 'OHENG' and a[1] == b[1]:
        side[key] = 'OHCARS'  # nacelle side, only the ends show fans
        return
    elif name == 'OHXRAY':
        if width > 100:
            side[key] = 'OHCARS'
            return
        w, h = 128, 40
    elif name == 'ROTRLD' and width < 50:
        side[key] = 'OHCARS'
        return
    elif name in _PANELS:
        w, h = _PANELS[name]
    elif name in _BAYS and height >= 32:
        w, h = _BAYS[name]
        w *= max(1, round(width / w))
    else:
        return
    if w != width:
        side['scalex_' + part] = round(w / width, 6)
    if h != height:
        side['scaley_' + part] = round(h / height, 6)
