"""MAP13, Off Season: Santa's Village in Dundee, shut for the winter.

Drawn on the gridkit grid (128 units a square, y grows south). The frozen
North Pole stands in the middle and everything else faces it.

Route: parking lot, ticket arch, Santa's House (blue key in the workshop at
the back, taking it opens the fireplace, 74), Toy Factory, the button on its
catwalk. The button lights the giant tree, opens the Polar Dome (71), the
puppet stage (72) and the ticket rooms (73, 75). The Conductor is on the ice.
Beat him and the back door (70) opens on the Magic Train.
"""
from secret import gold_room

LITE, SKY, TRIM, TRUSS = 'LOLITE', 'F_SKY1', 'IPSTEL', 'ROTRUSS'
SNOW, PATH, ICE, TOP = 'SVSNOW', 'SVPATH', 'SVICE', 704
SWITCH, TOAD, CANE, SNOWMAN, SOLDIER, JACK, STAR = range(12211, 12218)
CONDUCTOR, OAK = 12202, 12021

# Picture size of everything that is stretched to fit its wall.
FACES = {'SVPINE': (768, 128), 'SVSTOK': (128, 128), 'SVLODG': (128, 128), 'SVFIRE': (256, 128), 'SVTOYS': (256, 128),
         'SVGEAR': (256, 128), 'SVRINK': (256, 48), 'SVBTTN': (128, 128), 'SVDOOR': (128, 128), 'SVBLUE': (128, 128),
         'SVCURT': (128, 128), 'SVRNKD': (128, 128), 'SVHNTA': (128, 128), 'SVHNTB': (128, 128), 'SVHNTC': (128, 128),
         'SVTRAN': (256, 80), 'SVBORD': (128, 128), 'SVPINK': (128, 128), 'SVTREE': (128, 128), 'SVGIFT': (64, 64),
         'SVSIDR': (128, 128), 'SVSIDG': (128, 128), 'SVSIDB': (128, 128), 'SVSIDK': (128, 128)}
RUNS = {'SVPINE', 'SVSTOK', 'SVLODG', 'SVRINK', 'SVPINK', 'SVTREE', 'SVSIDR', 'SVSIDG', 'SVSIDB', 'SVSIDK', 'SVGIFT'}
GLOW = {'SVPINE': 190, 'SVFIRE': 244, 'SVBTTN': 250, 'SVBORD': 250, 'SVTRAN': 210}
FRONT = {'SVHOUS': (256, 160), 'SVGING': (256, 160), 'SVCNDY': (256, 160), 'SVBARN': (256, 160), 'SVPUPT': (256, 160),
         'SVTOYF': (320, 160), 'SVDOME': (512, 128), 'SVGATE': (512, 128)}
# One entry a facade: the wall it is painted on, in map units, and its height.
PLACED = []


def fit_faces(side, here, there, length, a, b):
    parts = {'mid': ('texturemiddle', here['heightceiling'] - here['heightfloor'])}
    if there is not None:
        parts = {'bottom': ('texturebottom', there['heightfloor'] - here['heightfloor']),
                 'top': ('texturetop', here['heightceiling'] - there['heightceiling'])}
    for part, (key, rise) in parts.items():
        name = side.get(key)
        if name in GLOW and rise > 0:
            side.update(light=GLOW[name], lightabsolute=True)
        if name in FRONT and rise > 0:
            # Paint the picture across the wall as one piece, whatever columns
            # and doorways cut the wall up. Offsets are in map units.
            for tex, axis, line, lo, hi, tall in PLACED:
                other = 1 - axis
                if tex == name and abs(a[other] - line) < 1 and abs(b[other] - line) < 1 and lo - 1 <= min(a[axis], b[axis]) and max(a[axis], b[axis]) <= hi + 1:
                    break
            else:
                side[key] = 'SVBRIK' if name in ('SVTOYF', 'SVDOME') else 'SVRBRD'
                continue
            width, height = FRONT[name]
            sx, sy = width / (hi - lo), height / tall
            start = a[axis] - lo if b[axis] > a[axis] else hi - a[axis]
            side.update({'scalex_' + part: round(sx, 6), 'scaley_' + part: round(sy, 6), 'light': 214, 'lightabsolute': True,
                         'offsetx_' + part: round(start - side.get('offsetx', 0), 3)})
            if part == 'mid':
                side['offsety_mid'] = round(tall - here['heightceiling'], 3)
            elif part == 'top':
                side['offsety_top'] = -there['heightceiling']
            continue
        if name not in FACES or rise <= 0 or not length:
            continue
        width, height = FACES[name]
        if name in RUNS:
            tall = {'SVGIFT': 48}.get(name, rise)
            side['scaley_' + part] = round(height / tall, 6)
            if name in ('SVPINE', 'SVSTOK', 'SVRINK', 'SVGIFT'):
                side['scalex_' + part] = round(height / tall, 6)
            continue
        side['scalex_' + part] = round(width * max(1, round(length / width * height / rise)) / length, 6)
        side['scaley_' + part] = round(height / rise, 6)
        side['offsetx_' + part] = -side.get('offsetx', 0)


def gable(tall, eave=330 / 640):
    return lambda t: tall * (eave + (1 - eave) * (1 - abs(2 * t - 1)))


def arch(tall):
    """The painted arc on the dome: a circle through (0, .86) and (.5, 1)."""
    return lambda t: tall * (1 - .56 * (t - .5) ** 2)


def village(g):
    from home import (cast, COP, CART, BRO, KNIGHT, NAIL, LEAD, SMOKE, RACER, WINE, MED, SHELL, AMMO, ARMOR, CAKE)
    g.route = [(17, 39), (17, 30), (17, 26.5), (9, 22.5), (4, 22.5), (-3, 22.5), (4, 22.5), (12, 20), (24, 14.4), (31.5, 13), (31.5, 6), (31.5, -2),
               (31.5, 13), (20, 11), (16, 9), (16, 4), (16, -4), (16, -11), (16, -14)]
    kit = g.kit
    PLACED.clear()
    late_calls = []

    def late(call, *args, **kw):
        late_calls.append((call, args, kw))

    def front(o, x, y, n, side, tex, tall, profile, step=8, more=0):
        """Cut the open sky down to the outline of a facade: a row of narrow
        sectors against the wall, each with its sky at the height of the roof."""
        if o == 'h':
            face, lo = round(-y * 128) - 12 * side, round(x * 128)
        else:
            face, lo = round(x * 128) + 12 * side, round(-(y + n) * 128)
        lo, width = lo - more, round(n * 128) + 2 * more      # more: out to the corners
        PLACED.append((tex, 0 if o == 'h' else 1, face, lo, lo + width, tall))
        count = 1 if profile is None else width // step
        for i in range(count):
            p, q = lo + width * i // count, lo + width * (i + 1) // count
            sky = tall if profile is None else round(profile((i + .5) / count))
            near, far = sorted((face, face + (-8 if o == 'h' else 8) * side))
            box = (p, near, q, far) if o == 'h' else (near, p, far, q)
            g.units(*box, 0, sky, 190, SNOW, SKY, tex)

    def door(o, x, y, n, tex, out, inn, side, key=0, shut=0, hgt=132, floor='WFWOOD'):
        """A door in the middle of its wall. out and inn are what the wall is
        made of on the outdoor and the indoor face; side as in front()."""
        if shut:
            g.shutter(o, x, y, n, shut, tex, light=200, floor=floor, ceil=LITE, jamb=inn)
        else:
            g.door(o, x, y, n, tex, key, light=214, floor=floor, ceil=LITE, jamb=inn)
        X, Y, W = x * 128, -y * 128, n * 128
        for lo, hi in ((-12, -4), (4, 12)):
            outside = (lo < 0) == ((side > 0) if o == 'h' else (side < 0))
            r = (X, Y + lo, X + W, Y + hi) if o == 'h' else (X + lo, Y - W, X + hi, Y)
            g.units(*map(round, r), 0, hgt, 206, floor, LITE, out if outside else inn)

    def picture(o, x, y, n, side, tex, z, hgt, light=220, frame='WFOAK', special=0):
        g.plaque(o, x, y, n, side, tex, z, hgt, frame, light, 'WFWOOD', LITE, special)

    # ------------------------------------------------------------ grounds
    g.block(0, 8.09375, 33, 41.5, 0, TOP, 172, SNOW, SKY, 'SVSTOK')
    g.block(33, 12.09375, 38, 20, 0, TOP, 172, SNOW, SKY, 'SVSTOK')
    for x0, y0, x1, y1 in ((0, 8.09375, .5, 41.5), (0, 40.9, 33, 41.5), (32.4, 20, 33, 41.5), (37.4, 12.09375, 38, 20), (32.4, 19.4, 38, 20)):
        g.block(x0, y0, x1, y1, 0, 176, 172, SNOW, SKY, 'SVPINE')
    g.block(0, 8.09375, 33, 8.6, 0, 176, 172, SNOW, SKY, 'SVSTOK')
    for x0, y0, x1, y1 in ((15.4, 26, 18.6, 34.2), (7.1, 21, 14.6, 23.4), (15.4, 8.4, 18.6, 21), (18.6, 12.8, 33, 15), (19, 22.6, 27.8, 25), (7.1, 12, 15.4, 14.4), (24.5, 25, 27.8, 30), (7.1, 30, 15.4, 32)):
        g.block(x0, y0, x1, y1, 0, TOP, 188, PATH, SKY, TRIM)
    g.block(4, 36.6, 29, 40.6, 0, TOP, 176, PATH, SKY, TRIM)
    for x in range(6, 28, 3):
        g.block(x, 37, x + .06, 39.2, 0, TOP, 200, 'ILWHITE', SKY, TRIM)
    # North Pole: a frozen post on a ring of ice.
    X, Y = g.p(17, 23.6)
    for r, h, f, w, c in ((330, 0, PATH, TRIM, 0), (180, 8, SNOW, 'ILCURB', 0), (120, 16, ICE, SNOW, 0x9fd8ff), (30, 330, 'WFGOLD', 'SVCANE', 0), (18, 372, 'WFGOLD', 'WFGOLD', 0)):
        kit.layer(kit.octagon(X, Y, r), h, TOP, 226, f, SKY, w, **({'lightcolor': c} if c else {}))
    # The giant tree. Tags 140 to 147 are lit by the button.
    X, Y = g.p(12, 17.4)
    kit.layer(kit.octagon(X, Y, 300), 0, TOP, 196, PATH, SKY, TRIM)
    for i, (r, h) in enumerate(((226, 70), (196, 132), (166, 194), (136, 256), (106, 316), (76, 374), (48, 428), (22, 470))):
        kit.layer(kit.octagon(X, Y, r), h, TOP, 118, SNOW, SKY, 'SVTREE', id=140 + i)
    g.put(12, 17.4, STAR)
    # Skating pond.
    kit.layer(kit.octagon(*g.p(24, 18.6), 250), 0, TOP, 206, ICE, SKY, TRIM, frictionfactor=.975, movefactor=.02)

    # ------------------------------------------------------- ticket arch
    g.units(0, -34 * 128 - 12, 33 * 128, -34 * 128 + 12, 0, 0, 160, TRIM, TRIM, 'SVSTOK')
    for a, b in ((0, 11), (23, 33)):
        for y in (33.8437, 34.09375):
            g.block(a, y, b, y + .0625, 0, 150, 172, SNOW, SKY, 'SVSTOK')
    g.room(11, 31.6, 23, 34, 0, 0, 160, TRIM, TRIM, 'SVGATE')
    g.room(11.5, 31.8, 15.375, 33.8, 0, 144, 176, 'WFWOOD', 'WFCEIL', 'SVLODG')
    g.room(18.625, 31.8, 22.5, 33.8, 0, 144, 176, 'WFWOOD', 'WFCEIL', 'SVLODG')
    front('h', 11, 34, 12, 1, 'SVGATE', 384, None)
    front('h', 11, 31.6, 12, -1, 'SVGATE', 384, None)
    g.units(round(15.375 * 128), -34 * 128 - 12, round(18.625 * 128), round(-31.6 * 128) + 12, 0, 148, 216, PATH, LITE, 'SVGATE')
    late(door, 'v', 15.375, 32.1, 1.3, 'SVDOOR', 'SVLODG', 'SVLODG', 1, shut=73)
    late(door, 'v', 18.625, 32.1, 1.3, 'SVDOOR', 'SVLODG', 'SVLODG', -1, shut=75)

    # ------------------------------------------------------ Santa's House
    g.room(1, 19.5, 7, 25.5, 0, 208, 196, 'WFWOOD', 'WFCEIL', 'SVLODG')
    g.room(-5, 19.5, 1, 25.5, 0, 160, 176, 'WFWOOD', 'WFCEIL', 'SVLODG')
    g.room(-5, 16.5, -.4, 19.5, 0, 160, 120, 'IPSTEL', TRUSS, 'SVBRIK')
    front('v', 7, 19.5, 6, 1, 'SVHOUS', 440, gable(440), more=12)
    for y, s in ((19.5, -1), (25.5, 1)):
        front('h', .5, y, 6.6, s, 'SVSIDR', 228, None)
    late(door, 'v', 7, 21.8, 1.4, 'SVDOOR', 'SVHOUS', 'SVLODG', 1)
    late(g.gap, 'v', 1, 21.7, 1.7, 0, 136, 210, 'WFWOOD', LITE, 'WFOAK')
    late(picture, 'h', 2.4, 19.5, 2.9, 1, 'SVFIRE', 0, 190, 240)
    late(door, 'h', -3.6, 19.5, 2.4, 'SVFIRE', 'SVBRIK', 'SVBRIK', 1, shut=74)
    late(picture, 'h', -3.6, 25.5, 2.4, -1, 'SVTOYS', 14, 140)
    kit.layer(kit.octagon(*g.p(4.2, 22.6), 120), 0, 208, 214, 'LOCARPR', LITE, TRIM)
    g.block(2.6, 24.2, 4.8, 24.9, 44, 208, 210, 'WFOAK', 'WFCEIL', 'WFOAK')
    g.block(-3.2, 21.4, -.8, 22.3, 42, 160, 220, 'WFOAK', LITE, 'WFOAK')
    g.block(-4.8, 24, -3.9, 25, 48, 160, 190, 'WFOAK', 'WFCEIL', 'SVGIFT')
    g.put(-2, 22.2, 5)
    g.room(-8, 20.7, -5, 23.7, 0, 136, 210, 'LOCARPR', LITE, 'SVLODG', special=1024)
    late(g.secret_door, 'v', -5, 21.7, 1.1, 'SVHNTA', 'WFOAK', h=0, floor='WFWOOD', ceil=LITE)

    # ------------------------------------------------------ Reindeer Barn
    g.room(-3, 10, 7, 16, 0, 224, 172, 'CVDIRT', TRUSS, 'SVRBRD')
    front('v', 7, 10, 6, 1, 'SVBARN', 440, gable(440), more=12)
    for y, s in ((10, -1), (16, 1)):
        front('h', .5, y, 6.6, s, 'SVSIDK', 228, None)
    late(door, 'v', 7, 12.3, 1.4, 'SVDOOR', 'SVBARN', 'SVRBRD', 1, floor='CVDIRT')
    for x in (-1.6, .6, 2.8):                            # stalls down both sides
        for a, b in ((10.1, 12), (14, 15.9)):
            g.block(x, a, x + .16, b, 68, 224, 170, 'WFOAK', TRUSS, 'SVRBRD')
    for x, y in ((-2.6, 10.2), (1, 15), (3.2, 10.2)):
        g.block(x, y, x + 1.1, y + .7, 34, 224, 176, 'CVDIRT', TRUSS, 'WFOAK')
    g.room(-6, 11.6, -3, 14.6, 0, 144, 190, 'CVDIRT', LITE, 'SVRBRD', special=1024)
    late(g.secret_door, 'v', -3, 12.5, 1.1, 'SVHNTB', 'WFOAK', h=0, floor='CVDIRT', ceil=LITE)

    # ----------------------------------------------------- Puppet Theatre
    g.room(0, 28.6, 7, 33.1, 0, 168, 120, 'BWDECK', TRUSS, 'SVRBRD')
    front('v', 7, 28.6, 4.5, 1, 'SVPUPT', 330, gable(330), more=12)
    front('h', .5, 28.6, 6.6, -1, 'SVSIDR', 170, None)
    late(door, 'v', 7, 29.7, 2.3, 'SVCURT', 'SVPUPT', 'SVRBRD', 1, shut=72, hgt=150, floor='BWDECK')

    # ------------------------------------------------------ Candy Kitchen
    g.room(28, 20.8, 32.25, 25.3, 0, 168, 210, 'WFTILE', LITE, 'SVPINK')
    front('v', 28, 20.8, 4.5, -1, 'SVCNDY', 330, gable(330), more=12)
    late(door, 'v', 28, 22.35, 1.4, 'SVDOOR', 'SVCNDY', 'SVPINK', -1, floor='WFTILE')
    g.block(30.4, 21.6, 31, 24.6, 44, 168, 226, 'WFTILE', LITE, 'SVPINK')
    # -------------------------------------------------- Gingerbread House
    g.room(28, 27, 32.25, 31.5, 0, 168, 196, 'WFWOOD', 'WFCEIL', 'SVGWAL')
    front('v', 28, 27, 4.5, -1, 'SVGING', 330, gable(330), more=12)
    late(door, 'v', 28, 28.55, 1.4, 'SVDOOR', 'SVGING', 'SVGWAL', -1)
    kit.layer(kit.octagon(*g.p(30.2, 30.4), 52), 44, 168, 216, 'WFOAK', LITE, 'SVCANE')
    for y, s, a in ((20.8, -1, 'SVSIDB'), (25.3, 1, 'SVSIDB'), (27, -1, 'SVSIDR'), (31.5, 1, 'SVSIDR')):
        front('h', 27.9, y, 4.5, s, a, 170, None)
    late(g.secret_door, 'v', 32.25, 28.75, 1, 'SVHNTC', 'WFOAK', h=0, floor='WFWOOD', ceil=LITE)
    gx, gy = g.p(35.4, 29.25)
    g.units(round(32.25 * 128) + 12, gy - 184, gx + 232, gy + 184, 0, 0, 160, TRIM, TRIM, 'LMGOLDW')
    g.units(round(32.25 * 128) + 12, gy - 48, gx - 224, gy + 48, 0, 128, 220, 'LMGOLDF', 'ROTRUSS', 'LMGOLDW')
    gold_room(kit.layer, kit.obj, gx, gy, 0, w=448, h=352, facing=180)

    # -------------------------------------------------------- Toy Factory
    g.room(26, -5, 37, 12, 0, 336, 182, 'LMCONC', TRUSS, 'SVBRIK')
    front('h', 27, 12, 9, 1, 'SVTOYF', 540, gable(540))
    front('h', 25.9, 12, 1.1, 1, 'SVSIDG', 278, None)
    front('h', 36, 12, 1.4, 1, 'SVSIDG', 278, None)
    front('v', 26, 8.09375, 4, -1, 'SVSIDG', 278, None)
    late(door, 'h', 30.8, 12, 1.4, 'SVBLUE', 'SVTOYF', 'SVBRIK', 1, key=130, floor='LMCONC')
    for y in (.6, 4, 7.4):
        g.block(28, y, 33.6, y + .9, 30, 336, 224, 'OHBELT', LITE, 'IPLINE')
        for k in range(3):
            g.block(28.5 + k * 1.8 + y % .7, y + .2, 29 + k * 1.8 + y % .7, y + .7, 62, 336, 230, 'LOCARPR', LITE, 'SVGIFT')
    for y in (-3.4, .8, 5):
        late(picture, 'v', 26, y, 3.4, 1, 'SVGEAR', 40, 220, frame='SVBRIK')
    late(picture, 'v', 37, 7.6, 3, -1, 'SVTOYS', 24, 190, frame='SVBRIK')
    # Catwalk across the north end, stairs up the east wall.
    g.block(26.09375, -4.90625, 36.90625, -2.8, 96, 336, 206, TRIM, TRUSS, 'IPSTEL')
    for k in range(6):
        g.block(35, 1.4 - k * .7 if k < 5 else -2.8, 36.90625, 2.1 - k * .7, 16 * (k + 1), 336, 200, TRIM, TRUSS, 'IPSTEL')
    late(picture, 'h', 28.6, -5, 1, 1, 'SVBTTN', 108, 112, 250, 'IPSTEL', (130, 413))
    g.put(27.2, -4, SWITCH, 0, id=413, arg0=1)
    late(picture, 'h', 31, -5, 3.4, 1, 'SVGEAR', 110, 200, frame='IPSTEL')
    # Wrapping and storage.
    g.room(37, -3, 43, 7, 0, 176, 178, 'WFWOOD', 'WFCEIL', 'SVWRAP')
    late(g.gap, 'v', 37, 3.4, 2, 0, 140, 210, 'LMCONC', LITE, TRIM)
    for x, y, w, h in ((38, -2.6, 1.6, 48), (38, -1.4, .8, 96), (41.2, 3.4, 1.4, 48), (40, 5.6, 2.6, 48), (41.8, -2.6, .8, 96), (39.4, 1, 1, 48)):
        g.block(x, y, x + w, y + 1, h, 176, 196, 'LOCARPR', 'WFCEIL', 'SVGIFT')

    # --------------------------------------------------------- Polar Dome
    g.room(7, -13, 25, 8, 0, 416, 170, 'LMCONC', TRUSS, 'IPSHOP')
    front('h', 9, 8, 14, 1, 'SVDOME', 440, arch(440), 16)
    late(door, 'h', 14.8, 8, 2.4, 'SVRNKD', 'SVDOME', 'IPSHOP', 1, shut=71, hgt=170, floor='LMCONC')
    for s in (-1, 1):                                    # bleachers
        for k in range(3):
            a, b = sorted((16 + s * (8.90625 - k * .6), 16 + s * (8.3 - k * .6)))
            g.block(a, -10, b, 5, 48 - 16 * k, 416, 184, 'MTSEATF', TRUSS, 'MTSEAT')

    for x in (7.09375, 24.8):
        g.block(x, -10, x + .10625, 5, 48, 416, 184, 'MTSEATF', TRUSS, 'IPSHOP')

    def sheet(q):
        """The rink outline shrunk by q squares: a rectangle with cut corners."""
        w, h, c = 6.2 - q, 8.2 - q, 2.6 - q * .59
        return [g.p(16 + x, -2.5 + y) for x, y in ((-w, -h + c), (-w + c, -h), (w - c, -h), (w, -h + c), (w, h - c), (w - c, h), (-w + c, h), (-w, h - c))]
    kit.layer(sheet(0), 44, 416, 216, 'WFTILE', TRUSS, 'SVRINK')
    slick = dict(frictionfactor=.978, movefactor=.018)
    kit.layer(sheet(.2), 0, 416, 232, ICE, TRUSS, 'SVRINK', **slick)
    for y in (-10.75, 5.45):
        g.block(14.8, y, 17.2, y + .3, 0, 416, 232, 'LMCONC', TRUSS, 'SVRINK')
    for x in (9.75, 21.95):
        g.block(x, -3.7, x + .3, -1.3, 0, 416, 232, 'LMCONC', TRUSS, 'SVRINK')
    for y, t in ((-6.2, 'IPFLDB'), (-2.56, 'IPFLDR'), (1.2, 'IPFLDB')):
        g.block(10.1, y, 21.9, y + .12, 0, 416, 236, t, TRUSS, TRIM, **slick)
    for y in (-8.6, 3.4):                                # goals
        g.block(15.08, y, 16.92, y + .5, 48, 416, 226, 'WFTILE', TRUSS, 'SVRINK')
    for x in (12, 16, 20):
        g.block(x - .5, -8, x + .5, 3, 0, 416, 240, ICE, LITE, TRIM, **slick)
    for x in (8.4, 21.6):
        late(picture, 'h', x, -13, 2.4, 1, 'SVTOYS', 24, 150, frame='IPSHOP')
    # ------------------------------------------------- Magic Train depot
    g.room(9, -21, 23, -13, 0, 256, 190, 'BWDECK', TRUSS, 'SVLODG')
    late(door, 'h', 14.8, -13, 2.4, 'SVRNKD', 'IPSHOP', 'SVLODG', -1, shut=70, hgt=160, floor='BWDECK')
    g.block(9.1, -18.9, 22.9, -16.7, 0, 256, 176, 'LMGRAVL', TRUSS, TRIM)
    for y in (-18.4, -17.3):
        g.block(9.1, y, 22.9, y + .08, 5, 256, 200, TRIM, TRUSS, TRIM)
    g.block(11.6, -18.3, 16.1, -17.3, 180, 256, 210, 'LOCARPR', TRUSS, 'SVTRAN')
    late(picture, 'h', 18, -21, 1.6, 1, 'SVBORD', 8, 200, 250, 'IPSTEL', 243)
    late(picture, 'h', 11, -21, 4, 1, 'SVTOYS', 14, 220)
    for x in (16.6, 20.6):
        g.put(x, -20.4, 12080, arg0=9)

    for call, args, kw in late_calls:
        call(*args, **kw)

    # --------------------------------------------------------------- cast
    for x, y, what in ((-4, 17.3, KNIGHT), (-2.8, 17.6, BRO), (-1.6, 17.4, RACER), (-3.4, 18.6, LEAD),
                       (3, 30, BRO), (4.4, 30, SMOKE), (5.6, 30.4, RACER), (3, 32, LEAD), (5, 32, KNIGHT), (2, 31, BRO),
                       (12.6, 32.8, COP), (14, 32.8, BRO), (20, 32.8, BRO), (21.4, 32.8, COP)):
        g.put(x, y, what)
    for x, y, what in ((13.8, 30.4, CANE), (20.2, 30.4, CANE), (13.8, 28, CANE), (20.2, 28, CANE), (13, 35.4, CANE), (21, 35.4, CANE),
                       (22.6, 28.4, TOAD), (10, 28.4, TOAD), (22, 11.2, TOAD), (9.4, 26.4, TOAD), (30, 36, TOAD),
                       (24.8, 32.4, SNOWMAN), (26, 17.8, SNOWMAN), (8, 9.4, SNOWMAN), (4, 35.6, SNOWMAN),
                       (30, 13, SOLDIER), (33, 13, SOLDIER), (13.8, 9.2, SOLDIER), (18.4, 9.2, SOLDIER), (12, 11, JACK), (22.4, 21.6, JACK)):
        g.put(x, y, what, 270)
    cast(g, (17, 39.8, 1), (15.6, 39.6, SHELL), (18.4, 39.6, ARMOR), (24, 40, AMMO), (9, 40, MED), (17, 36, 2001),
         # lot and hub
         (5, 38.6, BRO), (28, 38.4, COP), (28.6, 35.6, BRO), (17, 29.2, BRO), (24.4, 29.4, LEAD), (11.4, 24.6, COP), (22.4, 24, RACER), (26, 21.4, BRO), (15, 14.4, BRO), (21, 13.6, WINE), (9, 14.8, LEAD), (26, 13.8, COP), (34.8, 17, CART), (12, 29.6, SMOKE), (16.6, 11, BRO), (28.6, 17.8, BRO),
         (8.2, 27, SHELL), (24, 18.6, 2046), (36.6, 13.4, 2002), (36.4, 18.6, SHELL), (1.4, 9, MED), (24.6, 9.4, AMMO), (12, 27, 2035), (21, 34.8, 2035), (1.4, 27, SHELL), (30, 19, MED), (30.6, 33, AMMO), (2, 17.8, 2035),
         # house
         (5.6, 20.4, WINE), (2, 23.2, BRO), (3.6, 24.5, CAKE), (6.3, 25, MED), (-4.4, 20.4, BRO), (.3, 24.8, LEAD), (-2.6, 24.4, SHELL), (-1, 24.9, AMMO), (-.2, 20.2, SHELL),
         (-6.4, 21.6, 2013), (-7.4, 23, 2046), (-7.4, 21.4, SHELL),
         # barn
         (-.6, 11, BRO), (5.4, 15, COP), (5.6, 11, RACER), (-2.2, 15, KNIGHT), (1.8, 11, 82), (4, 15.2, SHELL), (-.6, 15, MED), (-2.2, 13, AMMO), (-5, 12.4, 83), (-5, 13.8, 2047),
         # candy and gingerbread
         (29.4, 21.6, WINE), (31.6, 23, BRO), (31.6, 21.8, SHELL), (31.6, 24.4, MED), (30.7, 23, CAKE), (30.7, 24, CAKE), (29, 24.6, 2003), (29.2, 27.8, WINE), (31.4, 31, LEAD), (29, 31, SHELL), (30.2, 30.4, CAKE), (31.5, 27.8, AMMO),
         # factory
         (27.4, 10.6, COP), (34.6, 10.4, BRO), (30.8, 6, RACER), (27.2, 2.4, BRO), (34.4, 5.8, LEAD), (30.6, 2.6, SMOKE), (32, -1.4, KNIGHT), (28, -1.4, BRO), (30.4, -3.6, COP), (34.4, -4, LEAD), (36.2, -4, SHELL), (27.4, 11.4, MED), (36.2, 11.2, SHELL), (27, 8.4, AMMO), (36, 3.2, MED), (34.4, -.6, NAIL), (27, -1.8, 2035), (34.4, 2.4, 2035),
         (41.6, 0, COP), (39, 4.6, BRO), (42, 2.4, RACER), (42.2, 4.8, ARMOR), (40.4, -2, SHELL), (38.4, 6.2, AMMO), (40.4, 3, 2047), (42.2, .8, MED),
         # dome
         (8.9, 7, MED), (23.2, 7, MED), (12, 7, SHELL), (20, 7, SHELL), (9.4, -11.8, SHELL), (22.6, -11.8, SHELL), (9.4, -7, AMMO), (22.8, -7, AMMO), (16, -11.8, MED), (22.8, 2, 2046), (9.2, 2, 2046), (16, 2, ARMOR),
         (12.4, -7, BRO), (19.6, -7, BRO), (11.6, 1, LEAD), (20.4, 1, RACER), (22.6, -2.6, COP), (9.2, -2.6, COP), (12, -11.6, KNIGHT), (20, -11.6, KNIGHT), (29, 9.8, KNIGHT),
         # depot
         (10.4, -14.4, SHELL), (21.6, -14.4, MED))
    g.put(16, -7, CONDUCTOR, 270)
