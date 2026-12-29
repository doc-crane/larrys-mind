"""MAP24, All Skate: Orbit Skate Center, Palatine.

Drawn on the gridkit grid (128 units a square, y grows south).

Route: the lot, the lobby, out to the rink. Blue key at the skate rental, west
(opens 71 and 72), blue door to the locker room (red key, opens 73 and 74),
red door to the sound room. The ALL SKATE button drops the lights' crowd on
you: 75 to 78 open around the floor, and the back door 70 opens when the last
song ends. A dead arcade cabinet in the snack bar leads to MAP27.
"""
from facade import Facades
from secret import gold_room

LITE, SKY, STEEL, TOP, HIGH = 'LOLITE', 'F_SKY1', 'IPSTEL', 512, 416
RUG, CEIL, WALL, MAPLE = 'OHCARP', 'ROCEIL', 'WFOAK', 'NRMAPLE'
CAR, OAK, SWITCH = 12121, 12021, 12500

SKIN = Facades({'ORMENU': (256, 128), 'ORBALL': (64, 64), 'ORKNEE': (128, 40), 'ORCNTR': (128, 40), 'TXEXIT': (128, 64), 'TXPLAY': (128, 64), 'TXBLUE': (128, 128), 'LMGAME1': (256, 128), 'WFOAK': (128, 128), 'WXCONS': (128, 40), 'LORACK': (128, 128), 'LMSHUT': (128, 128), 'ORMURL': (512, 256), 'ILBRICK': (128, 128),
                **{s: (128, 128) for s in ('ORSKAT', 'ORLOCK', 'ORHNTA', 'ORHNTB', 'ORHNTC', 'ORRULE', 'ORREDD', 'ORDJA', 'ORDJB')}},
               ('WFOAK', 'ORKNEE', 'ORCNTR', 'ORSKAT', 'ORLOCK', 'WXCONS', 'ORMURL', 'ILBRICK', 'ORBALL'), ('WFOAK', 'ORKNEE', 'ORCNTR', 'ORSKAT', 'ORLOCK', 'WXCONS', 'ORMURL', 'ILBRICK', 'ORBALL'),
               {'ORMENU': 236, 'ORBALL': 250, 'ORRULE': 224, 'TXEXIT': 250, 'TXPLAY': 250, 'ORHNTC': 232, 'ORHNTB': 214, 'ORDJA': 246, 'ORDJB': 246, 'LMGAME1': 232, 'ORMURL': 206, 'ORREDD': 226},
               {'ORBAY': (512, 256), 'ORENT': (512, 416)}, {'WFOAK': 144, 'ORSKAT': 128, 'ORLOCK': 128, 'ORMURL': HIGH, 'ILBRICK': 128, 'ORBALL': 64}, {None: WALL, 'ORENT': STEEL})


def fit_faces(side, here, there, length, a, b):
    """As in facade.py, but the mural runs on past corners and doorways."""
    SKIN.fit(side, here, there, length, a, b)
    k = 0 if abs(b[0] - a[0]) > abs(b[1] - a[1]) else 1
    for part in ('mid', 'top', 'bottom'):
        if side.get({'mid': 'texturemiddle'}.get(part, 'texture' + part)) == 'ORMURL':
            side['offsetx_' + part] = round((a[k] if b[k] > a[k] else -a[k]) % (512 * HIGH / 256) - side.get('offsetx', 0), 3)


def build(g):
    from home import cast, COP, CART, BRO, KNIGHT, LEAD, SMOKE, RACER, WINE, MED, SHELL, AMMO, ARMOR, CAKE
    from shapely import box
    kit, late_calls = g.kit, []
    SKIN.placed.clear()
    g.route = [(0, 23), (0, 15), (0, 11), (0, 8), (0, 0), (-12, 5), (-18, 5), (-12, 0), (-12, -6), (-18, -6), (0, -8), (12, -6), (18, -6), (0, -5), (0, -16.5), (0, -21)]

    def show(o, x, y, n, side, tex, z, h, light=214, special=0):
        late_calls.append((o, x, y, n, side, tex, z, h, STEEL, light, STEEL, STEEL, special))

    # ---------------------------------------------------------------- lot
    g.block(-18, 14.09375, 18, 26, 0, TOP, 172, 'ILROAD', SKY, 'BWTREES')
    for x0, y0, x1, y1 in ((-18, 14.09375, -17.5, 26), (17.5, 14.09375, 18, 26), (-18, 25.5, 18, 26)):
        g.block(x0, y0, x1, y1, 0, 208, 172, 'RFGRASS', SKY, 'BWTREES')
    g.block(-17.5, 14.09375, 17.5, 15.4, 8, TOP, 196, 'LMCONC', SKY, 'ILCURB')
    for x in range(-16, 17, 2):
        if abs(x) > 2: g.block(x - .03125, 16.6, x + .03125, 18.6, 0, TOP, 206, 'ILWHITE', SKY, STEEL)
    for x, y, a in ((-13, 17.6, 4), (-7, 17.6, 1), (5, 17.6, 0), (9, 17.6, 3), (15, 17.6, 2), (-9, 22.6, 0), (7, 22.6, 1)): g.put(x, y, CAR, 0, arg0=a)
    for x in (-13, 13):
        g.block(x - .8, 20.4, x + .8, 21.2, 8, TOP, 184, 'RFGRASS', SKY, 'ILCURB'); g.put(x, 20.8, OAK)

    # ----------------------------------------------------------- the rooms
    g.room(-6, 10, 6, 14, 0, 144, 196, RUG, CEIL, WALL)
    g.room(-14, -18, 14, 10, 0, HIGH, 168, RUG, 'ROTRUSS', 'ORMURL')
    g.room(-22, 0, -14, 9, 0, 144, 184, RUG, CEIL, 'ORSKAT')
    g.room(14, 0, 22, 9, 0, 144, 192, 'TXCHECK', CEIL, WALL)
    g.room(-22, -12, -14, -1, 0, 144, 172, 'LMCONC', CEIL, 'ORLOCK')
    g.room(14, -12, 22, -1, 0, 144, 180, RUG, CEIL, WALL)
    g.room(-6, -25, 6, -18, 0, 176, 170, 'LMCONC', CEIL, 'ILBRICK')
    # Closets.
    for box_, wall in (((-21, 9, -16, 12), WALL), ((16, 9, 21, 12), WALL), ((-21, -15, -16, -12), 'ORLOCK'), ((16, -15, 21, -12), WALL),
                       ((-18, -19, -14, -15.4), WALL), ((14, -19, 18, -15.4), WALL), ((-12, -22, -7, -18), WALL), ((7, -22, 12, -18), WALL)):
        g.room(*box_, 0, 128, 136, 'LMCONC', CEIL, wall)
    g.room(-25, 3, -22, 6, 0, 112, 176, RUG, LITE, 'ORSKAT', special=1024)
    g.room(22, 2.5, 25.5, 5.5, 0, 128, 170, RUG, CEIL, 'LMGAME1', special=1024)
    # Lobby.
    g.block(-5.9, 11.7, 5.9, 12.3, 0, 144, 228, RUG, LITE, WALL)
    g.block(-5.6, 11, -3.6, 11.5, 42, 144, 214, 'LOWOOD', CEIL, 'ORCNTR'); g.block(3.6, 11, 5.6, 11.5, 42, 144, 214, 'LOWOOD', CEIL, 'ORCNTR')
    show('h', -4.4, 10, 1, 1, 'ORRULE', 16, 120); show('h', 3.4, 10, 1, 1, 'ORRULE', 16, 120)
    # The floor: maple inside a rail with rounded corners, gaps on each side.
    def pill(x0, y0, x1, y1, r):
        a, b = g.p(x0, y1), g.p(x1, y0)
        return box(a[0] + r, a[1] + r, b[0] - r, b[1] - r).buffer(r, quad_segs=2)
    kit.layer(pill(-10, -14, 10, 6, 512), 40, HIGH, 190, 'LOWOOD', 'ROTRUSS', 'ORKNEE')
    kit.layer(pill(-9.8, -13.8, 9.8, 5.8, 486), 0, HIGH, 196, MAPLE, 'ROTRUSS', 'ORKNEE')
    for x0, y0, x1, y1 in ((-1.5, 5.5, 1.5, 6.2), (-1.5, -14.2, 1.5, -13.5), (-10.2, -5.5, -9.5, -2.5), (9.5, -5.5, 10.2, -2.5)):
        g.block(x0, y0, x1, y1, 0, HIGH, 200, MAPLE, 'ROTRUSS', 'ORKNEE')
    # Colored spots on the maple under the mirror ball.
    for x, y, r, c in ((-5, 1.6, 150, 0xff5fa8), (5, 1.6, 150, 0x58d8ff), (-5, -9.6, 150, 0xffc850), (5, -9.6, 150, 0x7aff9a), (0, -4, 210, 0xffffff), (-7, -4, 110, 0xb080ff), (7, -4, 110, 0xff9050)):
        kit.layer(kit.octagon(*g.p(x, y), r), 0, HIGH, 240, MAPLE, LITE if r > 200 else 'ROTRUSS', 'ORKNEE', lightcolor=c)
    kit.layer(kit.octagon(*g.p(0, -4), 48), 0, HIGH, 255, MAPLE, LITE, 'ORBALL', id=95)
    X, Y = 4200, 4200
    g.units(X, Y, X + 64, Y + 64, 232, 312, 255, 'IPSTEL', 'IPSTEL', 'ORBALL')
    kit.sign(X, Y, X + 64, Y, 'ORBALL', dict(special=160, arg0=95, arg1=1, arg2=0, arg3=255))
    # Low skate-in blocks for cover, benches on the carpet.
    for x, y in ((-3.4, 3.2), (2.6, 3.2), (-3.4, -11.6), (2.6, -11.6), (-7.6, -7.4), (6.8, -7.4), (-7.6, -.6), (6.8, -.6)):
        g.block(x, y, x + .8, y + .8, 56, HIGH, 204, 'LOCARPR', 'ROTRUSS', 'ORKNEE')
    for y in (-12.4, -8.6, .6, 4.2):
        for x in (-12.2, 11.6): g.block(x, y, x + .6, y + 1.8, 20, HIGH, 190, 'WFBOOTH', 'ROTRUSS', 'LOWOOD')
    for y in (8, -16.2): g.block(-13.4, y - .2, 13.4, y + .2, 0, HIGH, 224, RUG, LITE, 'ORMURL')
    # Rental: a counter across the room, racks behind it.
    g.block(-18.4, .09375, -17.8, 6.2, 42, 144, 212, 'LOWOOD', CEIL, 'ORCNTR')
    for y in (1.4, 5): g.block(-20.6, y, -19.2, y + .5, 112, 144, 190, 'LOWOOD', CEIL, 'ORSKAT')
    g.block(-16.4, .4, -15.9, 8.6, 0, 144, 228, RUG, LITE, 'ORSKAT')
    # Snack bar.
    g.block(18.6, .09375, 19.2, 1.9, 42, 144, 214, 'LOWOOD', CEIL, 'ORCNTR'); g.block(18.6, 6.2, 19.2, 8.90625, 42, 144, 214, 'LOWOOD', CEIL, 'ORCNTR')
    show('h', 15, 0, 2, 1, 'ORMENU', 32, 100, 236); show('v', 22, 6.4, 2, -1, 'ORMENU', 32, 100, 236)
    for x, y in ((15.2, 2.2), (15.2, 6.6), (17, 4.4)): g.block(x, y, x + .9, y + .9, 34, 144, 218, 'WFMINT', LITE, 'ORCNTR')
    show('v', 22, .6, 2, -1, 'LMGAME1', 0, 128, 226)
    # Locker room: two rows and benches.
    for y in (-9.6, -6.4, -3.4): g.block(-19.4, y, -16.6, y + .6, 100, 144, 180, STEEL, CEIL, 'ORLOCK')
    for y in (-8, -4.8): g.block(-19.2, y, -16.8, y + .3, 20, 144, 196, 'LOWOOD', CEIL, 'LOWOOD')
    g.block(-15.7, -11.6, -15.3, -1.4, 0, 144, 226, 'LMCONC', LITE, 'ORLOCK')
    # Sound room: window on the rink, consoles, amp racks.
    g.block(15, -9, 15.7, -6, 38, 144, 214, 'LOWOOD', LITE, 'WXCONS')
    for y in (-10.8, -3.6): g.block(18.6, y, 20.4, y + .7, 108, 144, 180, STEEL, CEIL, 'LORACK')
    g.block(16.6, -11.6, 17, -1.4, 0, 144, 224, RUG, LITE, WALL)
    # Back hall with the spare pop crates.
    g.block(-5.8, -21.8, 5.8, -21.5, 0, 176, 226, 'LMCONC', LITE, 'ILBRICK')
    for x, y in ((-5, -20.4), (3.6, -20.6), (-3, -23.4), (2, -23.6)): g.block(x, y, x + 1.2, y + .9, 52, 176, 180, 'LMPLANK', CEIL, 'LMPLANK')

    # ------------------------------------------------------------ openings
    for x, n in ((-17.5, 5.5), (-12, 5), (-7, 5), (2, 5), (7, 5), (12, 5.5)): SKIN.front(g, 'h', x, 14, n, 1, 'ORBAY', 256, 'LMCONC', SKY, 192, 8, lit=206)
    SKIN.front(g, 'h', -2, 14, 4, 1, 'ORENT', 416, 'LMCONC', SKY, 206, 8, lit=234)
    g.gap('h', -1, 14, 2, 8, 120, 220, RUG, LITE, 'ORENT')
    g.gap('h', -1.5, 10, 3, 0, 128, 214, RUG, LITE, STEEL)
    g.gap('v', -14, 3.4, 2, 0, 128, 210, RUG, LITE, STEEL); g.gap('v', 14, 3.4, 2, 0, 128, 210, RUG, LITE, STEEL)
    a, b = 6 * 128, 9 * 128; g.units(14 * 128 - 12, a, 14 * 128 + 12, b, 44, 116, 206, STEEL, LITE, WALL)
    for k in range(2): kit.sign(14 * 128 - 12, a + 192 * k, 14 * 128 - 12, a + 192 * (k + 1), 'DNPANE', dict(blocking=True))
    for o, x, y, tag in (('h', -19.5, 9, 71), ('h', 17.5, 9, 72), ('h', -19.5, -12, 73), ('h', 17.5, -12, 74), ('v', -14, -18, 75), ('v', 14, -18, 76), ('h', -10.5, -18, 77), ('h', 8.5, -18, 78)):
        g.shutter(o, x, y, 2, tag, 'SQDOOR', floor=RUG, ceil=LITE, jamb=STEEL)
    g.shutter('h', -1, -18, 2, 70, 'LMSHUT', floor='LMCONC', ceil=LITE, jamb=STEEL)
    g.door('v', -14, -5, 1.25, 'TXBLUE', 130, 0, 206, RUG, LITE, STEEL)
    g.door('v', 14, -3.6, 1.25, 'ORREDD', 129, 0, 206, RUG, LITE, STEEL)
    show('h', -.5, -25, 1, 1, 'TXEXIT', 24, 64, 250, 243)
    show('v', 22, -6.6, 1, -1, 'ORDJA', 16, 112, 246, (130, 810)); g.put(21.6, -6.1, SWITCH, id=810, arg0=0)
    # Secrets.
    g.secret_door('v', -22, -7, 1, 'ORHNTA', 'ORLOCK', 0, floor='LMCONC', ceil=LITE)
    gx, gy = -22 * 128 - 28 - 224, round(6.5 * 128)
    g.units(gx - 236, gy - 190, -22 * 128 - 12, gy + 190, 0, 0, 160, WALL, WALL, 'LMGOLDW')
    g.units(gx + 220, gy - 60, -22 * 128 - 12, gy + 60, 0, 128, 220, 'LMGOLDF', LITE, 'LMGOLDW')
    gold_room(kit.layer, kit.obj, gx, gy, 0, w=448, h=352, facing=0)
    g.secret_door('v', -22, 4, 1, 'ORHNTB', 'ORSKAT', 0, floor=RUG, ceil=LITE)
    g.secret_door('v', 22, 3.5, 1, 'ORHNTC', WALL, 0, floor=RUG, ceil=LITE)
    show('v', 25.5, 3.5, 1, -1, 'TXPLAY', 24, 64, 250, 244)
    for args in late_calls: g.plaque(*args)

    # ---------------------------------------------------------------- cast
    g.put(0, 23, 1, 90)
    for x, y, what in ((-20, 10.6, BRO), (-18.6, 11, COP), (-17, 10.6, BRO), (17, 10.6, BRO), (18.6, 11, LEAD), (20, 10.6, BRO), (-20, -13.4, BRO), (-18.6, -13.8, KNIGHT), (-17, -13.4, COP), (17, -13.4, BRO), (18.6, -13.8, LEAD), (20, -13.4, COP),
                       (-16, -17.8, RACER), (-16.6, -16.4, BRO), (-15, -16.6, BRO), (16, -17.8, RACER), (16.6, -16.4, BRO), (15, -16.6, BRO), (-10.4, -20, KNIGHT), (-8.4, -20, COP), (-9.4, -21, BRO), (8.6, -20, KNIGHT), (10.6, -20, COP), (9.6, -21, BRO)):
        g.put(x, y, what)
    cast(g, (-.8, 22.4, 2001), (.8, 22.4, SHELL), (-2, 19.6, AMMO), (2, 19.6, 2018), (15.6, 20, MED), (-15.6, 20, SHELL),
         (-4, 18.4, BRO), (4, 19, COP), (-11, 16, LEAD), (12, 16, BRO), (7, 15.9, SMOKE),
         (-2.6, 11.2, COP), (4.4, 13, BRO), (-4.6, 13, MED), (2.6, 13.2, SHELL),
         (-3, 0, RACER), (3, -2, RACER), (-6, -11, RACER), (0, -8, KNIGHT), (4.4, -6, BRO), (-4.4, -6, COP), (0, 4.2, KNIGHT), (6, 3.6, LEAD), (-7.4, 3, BRO), (5.4, -11.8, WINE),
         (-12.6, 8.8, COP), (12.6, 8.8, BRO), (-12, -3.4, LEAD), (12.4, -6, BRO), (-3, -15.6, BRO), (4, -16.8, COP), (0, 1.4, 2048), (0, -12.4, SHELL), (-12.8, -10, MED), (12.8, 2.6, MED), (-13, 9.2, SHELL), (13, 9.2, 2046), (0, -6, CAKE), (12.8, -14.6, 2046), (-12.8, -14.6, SHELL),
         (-15.2, 7.8, BRO), (-17, 2, COP), (-20.4, 3.4, LEAD), (12.6, -11, KNIGHT), (-20.2, 7.4, WINE), (-21.2, .8, 5), (-15, .8, SHELL), (-21.3, 8.3, MED), (-14.8, 8.4, 2003), (-17, 8.2, 2046),
         (15.6, 5.4, BRO), (18, 7.8, CART), (17.6, 2.6, COP), (20.6, 4.6, BRO), (21.2, 8.2, MED), (21.2, .8, AMMO), (15, 8.4, SHELL), (18, 1, 2048),
         (-15, -10, BRO), (-20.6, -5, COP), (-18, -7.2, KNIGHT), (-20.6, -9.8, LEAD), (-16, -2.2, BRO), (-20.8, -2, 13), (-21.2, -11.2, SHELL), (-15, -11.2, MED), (-18, -10.6, AMMO), (-21.2, -7.8, 2046),
         (16.2, -10.4, BRO), (20.4, -8.6, KNIGHT), (17.8, -5, LEAD), (20.8, -2, WINE), (15, -11.2, SHELL), (21.2, -11.2, MED), (15, -1.8, AMMO), (21.2, -4.6, 2045),
         (0, -20.2, LEAD), (-2.6, -21.2, BRO), (4.4, -22.6, COP), (-5, -24.2, SHELL), (5, -24.2, MED), (-5.2, -18.9, 2046),
         (-23.4, 4.5, 2013), (-24.2, 3.8, 2046), (-24.2, 5.2, SHELL), (24, 3.2, 2047), (24, 4.8, SHELL))
