"""MAP26, Dead Air: WSEX 92.7 FM in Arlington Heights, the last stop.

Drawn on the gridkit grid (128 units a square, y grows south).

Route: the lot, the lobby, the record library (blue key, opens the sales
closet 73 and the shipping room 74), blue hall door, the production room (red
key, opens 77 and 78), red booth door, the ON AIR switch (studio doors 70),
the DJ in the big studio (71), the tower field, the main breaker in the
transmitter hut (sheds 75 and 76, gate 72).
"""
from facade import Facades
from secret import gold_room

LITE, SKY, STEEL, TOP = 'LOLITE', 'F_SKY1', 'IPSTEL', 512
RUG, CEIL, WALL, FOAM = 'LOCARPR', 'WFCEIL', 'WXWALL', 'WXFOAM'
CAR, OAK, SWITCH, DJ = 12121, 12021, 12500, 12501

SKIN = Facades({'LM26B': (256, 128), 'WXGOLD': (256, 112), 'WXCONS': (128, 40), 'WXTOWR': (192, 512), 'TXLIVE': (128, 64), 'TXMUTE': (128, 64), 'TXEXIT': (128, 64), 'TXBLUE': (128, 128), 'LORACK': (128, 128), 'TXLOCK': (256, 128), 'IPDOKA': (192, 176), 'IPDOKB': (192, 176),
                **{s: (128, 128) for s in ('WXWALL', 'WXFOAM', 'WXRECS', 'WXFENC', 'WXXMTR', 'WXHNTA', 'WXHNTB', 'WXHNTC', 'WXCHRT', 'WXPOST', 'WXREDD', 'WXMAIA', 'WXMAIB', 'ILBRICK')}},
               ('WXWALL', 'WXFOAM', 'WXRECS', 'WXFENC', 'WXCONS', 'WXXMTR', 'ILBRICK'), ('WXWALL', 'WXFOAM', 'WXRECS', 'WXFENC', 'WXCONS', 'WXXMTR', 'ILBRICK'),
               {'LM26B': 226, 'WXCHRT': 222, 'WXPOST': 214, 'WXGOLD': 226, 'WXHNTA': 226, 'TXLIVE': 246, 'TXMUTE': 240, 'TXEXIT': 250, 'WXMAIA': 240, 'WXMAIB': 200, 'WXTOWR': 236, 'WXREDD': 222},
               {'WXBAY': (512, 224), 'WXENT': (512, 336)}, {'WXWALL': 144, 'WXFOAM': 128, 'WXRECS': 128, 'WXFENC': 128, 'WXXMTR': 128, 'ILBRICK': 128}, {None: WALL, 'WXENT': STEEL})
fit_faces = SKIN.fit


def build(g):
    from home import cast, COP, CART, BRO, KNIGHT, LEAD, SMOKE, RACER, WINE, MED, SHELL, AMMO, ARMOR, CAKE
    kit, late_calls = g.kit, []
    SKIN.placed.clear()
    g.route = [(0, 21), (0, 13), (0, 8.5), (8, 9), (10, 5), (0, 7), (0, 3), (-7, -2), (-10, -4), (0, -2.5), (7, -2.5), (0, -6), (0, -10), (0, -18), (0, -25), (0, -29), (9, -33), (0, -40)]

    def show(o, x, y, n, side, tex, z, h, light=214, special=0):
        late_calls.append(((o, x, y, n, side, tex, z, h, STEEL, light, STEEL, STEEL, special), {}))

    # --------------------------------------------------- lot, office front
    g.block(-17, 12.09375, 17, 24, 0, TOP, 176, 'ILROAD', SKY, 'BWTREES')
    for x0, y0, x1, y1 in ((-17, 12.09375, -16.5, 24), (16.5, 12.09375, 17, 24), (-17, 23.5, 17, 24)):
        g.block(x0, y0, x1, y1, 0, 208, 176, 'RFGRASS', SKY, 'BWTREES')
    g.block(-16.5, 12.09375, 16.5, 13.4, 8, TOP, 196, 'LMCONC', SKY, 'ILCURB')
    for x0, x1 in ((-14, -2.4), (2.4, 14)):
        g.block(x0, 12.3, x1, 12.8, 14, TOP, 184, 'RFGRASS', SKY, 'ILCURB')
    g.block(-6, 18.4, 6, 19.2, 8, TOP, 184, 'RFGRASS', SKY, 'ILCURB')
    for x in range(-14, 15, 2):
        if abs(x) > 2: g.block(x - .03125, 14, x + .03125, 16, 0, TOP, 206, 'ILWHITE', SKY, STEEL)
    for x, y, a in ((-13, 15, 2), (-7, 15, 0), (5, 15, 4), (11, 15, 1), (13, 15, 3)): g.put(x, y, CAR, 0, arg0=a)
    for x in (-4, 4): g.put(x, 18.8, OAK)

    # ----------------------------------------------------------- the rooms
    g.room(-6, 5, 6, 12, 0, 176, 200, 'LOMARB', CEIL, WALL)
    g.block(-5.9, 8.4, 5.9, 9.2, 0, 176, 230, 'LOMARB', LITE, WALL)
    g.room(-14, 2, -6, 12, 0, 144, 184, RUG, CEIL, WALL)
    g.room(6, 2, 14, 12, 0, 144, 172, RUG, CEIL, 'WXRECS')
    g.room(-3, -7, 3, 5, 0, 144, 176, RUG, CEIL, FOAM)
    g.room(-13, -6, -3, 2, 0, 144, 172, RUG, CEIL, FOAM)
    g.room(3, -6, 13, 2, 0, 144, 180, RUG, CEIL, FOAM)
    g.room(-13, -24, 13, -7, 0, 304, 200, 'WFWOOD', 'ROTRUSS', FOAM)
    # Closets.
    g.room(-18, 4, -14, 8, 0, 128, 140, RUG, CEIL, WALL)
    g.room(14, 5, 18, 9, 0, 128, 140, 'LMCONC', CEIL, 'WXRECS')
    g.room(-17, -4, -13, 0, 0, 128, 140, 'LMCONC', CEIL, 'WXXMTR')
    g.room(13, -4, 17, 0, 0, 128, 140, 'LMCONC', CEIL, WALL)
    g.room(14, 9.6, 17, 12, 0, 128, 170, RUG, LITE, 'WXRECS', special=1024)
    # Lobby: the desk, a round rug step, couches.
    g.block(-2.6, 6.4, 2.6, 7, 44, 176, 216, 'LOWOOD', CEIL, 'LOWOOD')
    for x in (-4.6, 4.6): g.block(x - .8, 10.2, x + .8, 11, 22, 176, 206, 'WFBOOTH', CEIL, 'LOWOOD')
    show('v', -6, 10, 1.4, 1, 'WXCHRT', 30, 112); show('v', 6, 10, 1.4, -1, 'WXPOST', 30, 112)
    show('h', -5.4, 5, 2.2, 1, 'WXGOLD', 30, 100); show('h', 3.2, 5, 2.2, 1, 'WXGOLD', 30, 100)
    # Sales: cubicles.
    for x in (-12.2, -9.6):
        for y in (3.4, 6.2, 9):
            g.block(x, y, x + .08, y + 1.8, 72, 144, 184, STEEL, CEIL, WALL); g.block(x + .08, y, x + 1.6, y + .08, 72, 144, 184, STEEL, CEIL, WALL)
            g.block(x + .08, y + .08, x + .7, y + 1.8, 36, 144, 206, 'LOWOOD', CEIL, 'LOWOOD')
    g.block(-7.9, 2.6, -7.3, 11.4, 0, 144, 226, RUG, LITE, WALL)
    show('h', -12, 2, 1.4, 1, 'WXPOST', 24, 104); show('h', -9.4, 2, 1.4, 1, 'WXCHRT', 24, 104)
    # Library: aisles of records, a listening table at the back.
    for y in (4.6, 7, 9.4):
        g.block(7.6, y, 12.2, y + .6, 112, 144, 172, 'LOWOOD', CEIL, 'WXRECS')
    for y in (3.8, 6.2, 8.6, 10.9): g.block(7.6, y, 12.4, y + .4, 0, 144, 224, RUG, LITE, 'WXRECS')
    # Hall and rooms on either side of the glass.
    g.block(-.4, -6, .4, 4.4, 0, 144, 224, RUG, LITE, FOAM)
    g.block(-11.6, -3.4, -8.6, -2.4, 38, 144, 210, 'LOWOOD', LITE, 'WXCONS')
    g.block(-6.6, -1.2, -4.8, -.4, 38, 144, 200, 'LOWOOD', CEIL, 'WXCONS')
    for x in (-12.4, -5.2): g.block(x, -5.4, x + 1.2, -4.8, 104, 144, 176, STEEL, CEIL, 'LORACK')
    g.block(6.4, -4.4, 10.4, -3.4, 38, 144, 214, 'LOWOOD', LITE, 'WXCONS')
    for x in (3.6, 11.6): g.block(x, 1, x + .8, 1.8, 96, 144, 180, STEEL, CEIL, 'LORACK')
    show('h', -10.6, 2, 2, -1, 'LM26B', 24, 120); show('h', 7.4, 2, 2, -1, 'LM26B', 24, 120)
    show('v', -3, -5.4, 1.2, 1, 'WXPOST', 24, 108); show('v', 3, -5.4, 1.2, -1, 'WXCHRT', 24, 108)

    # ------------------------------------------------------- the big studio
    for r, h in ((400, 12), (330, 24)):
        kit.layer(kit.octagon(*g.p(0, -19.4), r), h, 304, 214 + h, RUG, LITE, 'LOWOOD')
    for x in (-8, 8):
        for y in (-11, -15.4, -20.4):
            g.block(x - .7, y - .6, x + .7, y + .6, 128, 304, 184, 'RMDECK', 'ROTRUSS', 'LORACK')
    for x in (-4, 4):
        g.block(x - .8, -13.2, x + .8, -12.6, 72, 304, 190, 'RMDECK', 'ROTRUSS', 'LORACK')
    for y in (-10, -14): g.block(-12.9, y - .3, 12.9, y + .3, 0, 304, 230, 'WFWOOD', LITE, FOAM)
    for x in (-13, 13):
        side = 1 if x < 0 else -1
        show('v', x, -12.8, 2, side, 'TXMUTE', 36, 100, 240, (130, 811))
        show('v', x, -18, 2.4, side, 'LM26B', 40, 140)
    g.put(-12.6, -11.8, SWITCH, id=811, arg0=1)
    show('h', -7, -24, 2.4, 1, 'WXGOLD', 40, 130); show('h', 4.6, -24, 2.4, 1, 'WXGOLD', 40, 130)

    # ----------------------------------------------------- the tower field
    g.block(-17, -42, 17, -24.09375, 0, TOP, 160, 'RFGRASS', SKY, 'ILBRICK')
    g.block(-17, -42, -16.9375, -24.09375, 0, 176, 160, 'RFGRASS', SKY, 'WXFENC'); g.block(16.9375, -42, 17, -24.09375, 0, 176, 160, 'RFGRASS', SKY, 'WXFENC')
    g.block(-17, -42, 17, -41.9375, 0, 176, 160, 'RFGRASS', SKY, 'WXFENC')
    g.block(-17, -24.15625, 17, -24.09375, 0, 304, 170, 'LMCONC', SKY, 'ILBRICK')
    g.block(-1.4, -41.9, 1.4, -24.2, 0, TOP, 172, 'LMCONC', SKY, STEEL)
    g.block(-1.4, -33.6, 9, -31.8, 0, TOP, 172, 'LMCONC', SKY, STEEL)
    g.block(-7.4, -36.4, -2.6, -31.6, 10, TOP, 176, 'LMCONC', SKY, 'ILCURB')
    g.block(-5.75, -34.75, -4.25, -33.25, 24, TOP, 206, STEEL, SKY, STEEL)
    x0, y0, x1, y1 = -736, 4256, -544, 4448
    for a, b, c, d in ((x0, y0, x1, y0), (x1, y0, x1, y1), (x1, y1, x0, y1), (x0, y1, x0, y0)):
        late_calls.append(((a, b, c, d, 'WXTOWR', dict(blocking=True)), None))
    def shed(x0, y0, x1, y1, tex, light, high=128):
        g.block(x0, y0, x1, y1, 144, 145, 168, STEEL, SKY, tex)
        g.block(x0 + .15625, y0 + .15625, x1 - .15625, y1 - .15625, 0, high, light, 'LMCONC', LITE if light > 150 else STEEL, 'WXXMTR')
    def lip(x, y, n): g.block(x, y, x + .0625, y + n, 0, 145, 176, 'LMCONC', SKY, 'ILBRICK')
    # The hut, with its doorway on the west side.
    shed(9, -36, 15, -30, 'ILBRICK', 206, 142); lip(9, -33.5, 1.5)
    g.block(9.0625, -33.5, 9.2, -32, 0, 112, 206, 'LMCONC', LITE, 'ILBRICK')
    for y in (-35.2, -31.4): g.block(11, y, 13.4, y + .6, 100, 142, 190, STEEL, LITE, 'WXXMTR')
    # Two equipment sheds that open on the breaker.
    shed(-15, -30, -10.5, -26.5, 'ILBRICK', 140); lip(-10.5625, -29, 1.5)
    shed(5, -41, 9.5, -38, 'ILBRICK', 140); lip(5, -40.25, 1.5)
    g.shutter('v', -10.65625, -29, 1.5, 75, 'IPDOKA', floor='LMCONC', ceil=STEEL, jamb=STEEL)
    g.shutter('v', 5.15625, -40.25, 1.5, 76, 'IPDOKB', floor='LMCONC', ceil=STEEL, jamb=STEEL)
    for x, y in ((-12.6, -36.6), (3.4, -28), (12, -27.4), (-8.6, -39.4), (11, -39.4)):
        g.block(x, y, x + 1.4, y + 1, 52, TOP, 164, 'LMGRATE', SKY, 'ILCARGO')
    for x, y in ((-14.4, -33), (-3, -39.6), (6, -29), (15, -25.8)): g.put(x, y, OAK)

    # ------------------------------------------------------------ openings
    for x in (-14, -10, -6, 2, 6, 10):
        SKIN.front(g, 'h', x, 12, 4, 1, 'WXBAY', 224, 'LMCONC', SKY, 196, 8, lit=212)
    for x in (-16.5, 14): SKIN.front(g, 'h', x, 12, 2.5, 1, 'ILBRICK', 200, 'LMCONC', SKY, 180, 8, lit=190)
    SKIN.front(g, 'h', -2, 12, 4, 1, 'WXENT', 336, 'LMCONC', SKY, 206, 8, lit=230)
    g.gap('h', -1, 12, 2, 8, 120, 220, 'LOMARB', LITE, 'WXENT')
    g.gap('v', -6, 6.4, 2, 0, 128, 206, RUG, LITE, STEEL); g.gap('v', 6, 6.4, 2, 0, 128, 206, RUG, LITE, STEEL)
    g.gap('v', -3, -1, 2, 0, 128, 200, RUG, LITE, STEEL)
    # Glass between the hall, the booth and the studio.
    def glass(o, x, y, n):
        if o == 'h':
            a, b, Y = round(x * 128), round((x + n) * 128), round(-y * 128)
            g.units(a, Y - 12, b, Y + 12, 44, 116, 206, STEEL, LITE, FOAM)
            for k in range(2): kit.sign(a + (b - a) * k // 2, Y - 12, a + (b - a) * (k + 1) // 2, Y - 12, 'DNPANE', dict(blocking=True))
        else:
            X, a, b = round(x * 128), round(-(y + n) * 128), round(-y * 128)
            g.units(X - 12, a, X + 12, b, 44, 116, 206, STEEL, LITE, FOAM); kit.sign(X - 12, a, X - 12, b, 'DNPANE', dict(blocking=True))
    glass('v', -3, -4, 2); glass('v', 3, -4, 1); glass('v', 3, 0, 1.5)
    # The booth looks into the big studio through a deep window.
    g.units(480, 6 * 128 - 12, 896, 7 * 128 + 12, 44, 116, 200, 'LOWOOD', LITE, FOAM)
    for k in range(2): kit.sign(480 + 208 * k, 7 * 128 + 12, 688 + 208 * k, 7 * 128 + 12, 'DNPANE', dict(blocking=True))
    g.shutter('v', -14, 5, 2, 73, 'SQDOOR', floor=RUG, ceil=LITE, jamb=STEEL)
    g.shutter('v', 14, 6, 2, 74, 'SQDOOR', floor=RUG, ceil=LITE, jamb=STEEL)
    g.shutter('v', -13, -3, 2, 77, 'SQDOOR', floor=RUG, ceil=LITE, jamb=STEEL)
    g.shutter('v', 13, -3, 2, 78, 'SQDOOR', floor=RUG, ceil=LITE, jamb=STEEL)
    g.shutter('h', -1, -7, 2, 70, 'TXLOCK', floor='WFGOLD', ceil=LITE, jamb=STEEL)
    g.shutter('h', -1, -24, 2, 71, 'TXLOCK', floor='WFGOLD', ceil=LITE, jamb=STEEL)
    g.door('h', -.625, 5, 1.25, 'TXBLUE', 130, 0, 206, RUG, LITE, STEEL)
    g.door('v', 3, -2.5, 1.25, 'WXREDD', 129, 0, 206, RUG, LITE, STEEL)
    # Gate in the north fence.
    g.room(-1.5, -44.5, 1.5, -42.09375, 0, 144, 206, 'LMCONC', LITE, 'ILBRICK')
    g.block(-1.5, -42, 1.5, -41.75, 0, 176, 190, 'LMCONC', SKY, 'ILBRICK')
    g.block(-1, -42, 1, -41.9375, 0, 144, 190, 'LMCONC', STEEL, 'ILBRICK')
    g.shutter('h', -1, -42.09375, 2, 72, 'TXLOCK', floor='LMCONC', ceil=LITE, jamb=STEEL)
    show('h', -1, -44.5, 2, 1, 'TXEXIT', 24, 112, 250, 243)
    show('h', 7.6, -6, 2, 1, 'TXLIVE', 32, 104, 246, (130, 810)); g.put(8.6, -5.6, SWITCH, id=810, arg0=0)
    # Secrets.
    g.secret_door('v', -14, 9.5, 1, 'WXHNTA', WALL, 0, floor=RUG, ceil=LITE)
    gx, gy = -14 * 128 - 28 - 224, -10 * 128
    g.units(gx - 236, gy - 190, -14 * 128 - 12, gy + 190, 0, 0, 160, WALL, WALL, 'LMGOLDW')
    g.units(gx + 220, gy - 60, -14 * 128 - 12, gy + 60, 0, 128, 220, 'LMGOLDF', LITE, 'LMGOLDW')
    gold_room(kit.layer, kit.obj, gx, gy, 0, w=448, h=352, facing=0)
    g.secret_door('v', 14, 10, 1, 'WXHNTB', 'WXRECS', 0, floor=RUG, ceil=LITE)
    g.room(-21, -36, -17.09375, -33, 0, 128, 150, 'RFGRASS', STEEL, 'WXFENC', special=1024)
    g.secret_door('v', -17.09375, -35, 1, 'WXHNTC', 'WXFENC', 0, floor='RFGRASS', ceil=STEEL)
    for args, kw in late_calls:
        if kw is None: kit.sign(*args)
        else: g.plaque(*args)
    # The main breaker, on the hut's east wall.
    X = round(14.84375 * 128); g.units(X, 32 * 128 + 32, X + 8, 33 * 128 + 32, 16, 144, 240, STEEL, STEEL, STEEL)
    kit.sign(X + 8, 32 * 128 + 32, X + 8, 33 * 128 + 32, 'WXMAIA', dict(special=130, arg0=812, playeruse=True, playeruseback=True)); g.put(14.4, -32.75, SWITCH, id=812, arg0=2)

    # ---------------------------------------------------------------- cast
    g.put(0, 21, 1, 90)
    g.put(0, -19.4, DJ, 270, ambush=True)
    for x, y, what in ((-16.4, 5, BRO), (-16.4, 6.2, COP), (-15.4, 7.2, BRO), (16.4, 6, BRO), (16.4, 7.2, LEAD), (16.4, 8.2, BRO), (-15.6, -.8, COP), (-15.6, -2, BRO), (-15.6, -3.2, BRO), (15.6, -.8, BRO), (15.6, -2, KNIGHT), (15.6, -3.2, COP),
                       (-13.6, -28.8, KNIGHT), (-13.6, -27.4, BRO), (-12.2, -28.2, BRO), (-12.2, -27.2, COP), (7.6, -40.2, COP), (7.6, -39, BRO), (8.7, -39.6, KNIGHT)):
        g.put(x, y, what)
    cast(g, (-.8, 20.4, 2001), (.8, 20.4, SHELL), (-2, 17.4, AMMO), (2, 17.4, 2018), (15, 17, MED), (-15, 17, SHELL), (-15, 21, 2048),
         (-5, 16.6, BRO), (7, 17, COP), (-11, 17.4, BRO), (12.6, 18.6, LEAD), (3, 13.7, SMOKE),
         (-4.6, 7.6, BRO), (4.4, 7.6, COP), (0, 5.8, LEAD), (-3, 10.6, BRO), (5.2, 9.6, BRO), (2.4, 11.2, MED), (-2.4, 11.2, SHELL),
         (-7.2, 10.4, COP), (-10.6, 8.2, BRO), (-13, 4.4, LEAD), (-7.2, 3.6, BRO), (-13.2, 11.2, CART), (-10.6, 5.6, SMOKE), (-11, 2.7, SHELL), (-6.8, 11.4, MED), (-13.3, 8.4, AMMO), (-8.4, 2.7, 2003),
         (7, 5.8, BRO), (13, 8.2, COP), (10, 6.4, BRO), (13, 3.4, LEAD), (7, 11.2, WINE), (10, 8.8, BRO), (10, 3, 5), (13.2, 11.3, SHELL), (6.8, 3, MED), (13.2, 5.6, AMMO), (15.6, 10.8, 2013), (16.3, 10.3, 2046), (16.3, 11.3, SHELL),
         (-1.6, 3.6, BRO), (1.6, 0, COP), (0, -4.6, KNIGHT), (-1.8, -5.8, BRO), (2.2, 4.3, SHELL), (-2.2, 4.3, MED), (2.2, -6.3, AMMO),
         (-10, -1.4, BRO), (-7.4, -4.2, LEAD), (-4, .8, COP), (-12, 1, BRO), (-10, -4.8, 13), (-6.6, 1.3, SHELL), (-8, -5.4, MED), (-4, -3.6, 2046),
         (5, -4.6, BRO), (11.8, -4.6, COP), (8.4, -1, LEAD), (11.6, 0, BRO), (9, .6, 2045), (12.3, -5.4, MED), (3.8, -5.4, SHELL), (6, 1.3, AMMO), (4.6, .4, SHELL),
         (-5, -9.4, BRO), (5, -9.4, BRO), (-10.6, -14, COP), (10.6, -15, COP), (-6, -18, BRO), (6, -18, BRO), (-10, -22, KNIGHT), (10, -22, KNIGHT), (0, -11.6, LEAD),
         (-12, -8.4, SHELL), (12, -8.4, SHELL), (-2, -8, 2048), (2, -8, SHELL), (-12, -22.6, MED), (12, -22.6, MED), (-11.8, -16, 2046), (11.8, -16, 2047), (0, -14.8, CAKE), (-6, -22.8, 2018), (6, -22.8, SHELL), (-9.8, -8.4, MED), (9.8, -8.4, 2046),
         (-6, -28, BRO), (5.2, -26.4, COP), (-12, -39.2, LEAD), (-9, -31, RACER), (3, -36, BRO), (12.4, -33.8, LEAD), (10.6, -28.6, BRO), (-5, -38.4, COP), (12.6, -37.6, SMOKE), (2.6, -30.4, KNIGHT),
         (0, -26, SHELL), (2.4, -25.4, MED), (-2.4, -25.4, 2047), (14, -31.6, SHELL), (14, -34.4, 2046), (10.2, -34.6, MED), (-15.6, -40.6, SHELL), (15.6, -40.6, ARMOR), (-15.8, -31.6, AMMO), (2.4, -40.6, MED), (-13, -28, SHELL),
         (-19.8, -34.5, 2013), (-20, -33.7, 2046), (-20, -35.3, SHELL), (-18.6, -35.3, 2012))
