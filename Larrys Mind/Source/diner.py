"""MAP23, Midnight Grill: an all-night chrome diner on Higgins Road.

Drawn on the gridkit grid (128 units a square, y grows south).

Route: the lot, the dining room, the party room (blue order ticket, opens the
coat room 71 and the men's stalls 72), blue kitchen door, cook line, walk-in
cooler (red key, opens the ice room 73 and the dish pit 74), red office door,
stairs down to the truck yard, the dispatcher's button on the shack (opens two
trailers 75, 76 and the truck gate 70).
"""
from facade import Facades
from secret import gold_room

LITE, SKY, STEEL, TOP, YARD = 'LOLITE', 'F_SKY1', 'IPSTEL', 512, -48
FLOOR, CEIL, WALL, KITCH = 'TXCHECK', 'WFCEIL', 'DNWALL', 'DNTILE'
SEMI, CAR, OAK, SWITCH = 12027, 12121, 12021, 12500

SKIN = Facades({'DNBACK': (256, 176), 'DNBOTH': (64, 48), 'DNCNTR': (128, 40), 'DNGRIL': (128, 48), 'DNHOOD': (128, 48), 'DNBEEF': (64, 80), 'DNCANS': (128, 128), 'DNTRLR': (256, 112),
                'DNPOLE': (256, 320), 'DNJUKE': (96, 128), 'DNHNTA': (96, 128), 'LM23B': (256, 128), 'LM23C': (256, 128), 'LMGAME1': (256, 128), 'TXBLUE': (128, 128), 'ROKITW': (128, 128), 'IPDOKA': (192, 176), 'IPDOKB': (192, 176),
                **{s: (128, 128) for s in ('DNWALL', 'DNPART', 'DNTILE', 'DNCOLD', 'DNPINK', 'DNHNTB', 'DNHNTC', 'DNSINK', 'DNREDD', 'DNEXIT', 'DNBELA', 'DNBELB', 'ILBRICK')}},
               ('DNWALL', 'DNPART', 'DNTILE', 'DNCOLD', 'DNPINK', 'DNCNTR', 'DNBOTH', 'DNGRIL', 'DNHOOD', 'ILBRICK'), ('DNWALL', 'DNPART', 'DNTILE', 'DNCOLD', 'DNPINK', 'DNCNTR', 'DNBOTH', 'ILBRICK'),
               {'DNPOLE': 246, 'DNJUKE': 240, 'DNHNTA': 236, 'DNEXIT': 250, 'DNBELA': 236, 'DNBELB': 236, 'LMGAME1': 230, 'LM23C': 226, 'LM23B': 226, 'DNBACK': 214},
               {'DNBAY': (512, 224), 'DNENT': (512, 400), }, {'DNWALL': 144, 'DNPART': 144, 'DNTILE': 128, 'DNCOLD': 128, 'DNPINK': 128, 'ILBRICK': 128}, {None: WALL, 'DNENT': STEEL})
fit_faces = SKIN.fit


def build(g):
    from home import cast, COP, CART, BRO, KNIGHT, LEAD, SMOKE, RACER, WINE, MED, SHELL, AMMO, ARMOR, CAKE
    kit, late_calls = g.kit, []
    SKIN.placed.clear()
    g.route = [(0, 19), (0, 12), (0, 8), (9, 6), (14, 6), (17, 5), (8, 6), (0, 3.4), (0, 0), (5, -2.6), (11, -4), (15, -6), (5, -6.6), (0, -9), (0, -12), (6, -15), (10, -19), (0, -24)]

    def late(call, *args, **kw):
        late_calls.append((call, args, kw))

    def show(o, x, y, n, side, tex, z, h, light=214, special=0):
        late(g.plaque, o, x, y, n, side, tex, z, h, STEEL, light, STEEL, STEEL, special)

    # ------------------------------------------------------- lot and front
    g.block(-18, 11.09375, 18, 24, 0, TOP, 176, 'ILROAD', SKY, 'BWTREES')
    for x0, y0, x1, y1 in ((-18, 11.09375, -17.5, 24), (17.5, 11.09375, 18, 24), (-18, 23.5, 18, 24)):
        g.block(x0, y0, x1, y1, 0, 208, 168, 'RFGRASS', SKY, 'BWTREES')
    g.block(-17.5, 11.09375, 17.5, 12.4, 8, TOP, 196, 'LMCONC', SKY, 'ILCURB')
    g.block(-17.5, 19.6, 17.5, 20, 8, TOP, 176, 'RFGRASS', SKY, 'ILCURB')
    g.block(-3.2, 19.6, 3.2, 20, 0, TOP, 176, 'ILROAD', SKY, 'ILCURB')
    for x in range(-15, 16, 5):
        g.block(x, 21.7, x + 2.2, 21.75, 0, TOP, 206, 'ILYELLOW', SKY, STEEL)
    for x in (-15, -12.6, -10.2, -7.8, -5.4, 5.4, 7.8, 10.2, 12.6, 15):
        g.block(x - .03125, 12.6, x + .03125, 14.6, 0, TOP, 206, 'ILWHITE', SKY, STEEL)
    for x, y, a in ((-13.8, 13.6, 1), (-9, 13.6, 3), (6.6, 13.6, 2), (11.4, 13.6, 0), (13.8, 13.6, 4)):
        g.put(x, y, CAR, 0, arg0=a)
    g.put(-13.5, 17.6, SEMI, 0)
    for x in (-16, 16):
        g.put(x, 19.8, OAK)
    # The sign on its pole by the road.
    g.block(7.9, 18.9, 8.1, 19.1, 224, TOP, 200, STEEL, SKY, STEEL)
    g.block(7, 18.875, 9, 19.125, 0, TOP, 200, STEEL, SKY, STEEL)
    kit.layer(g.r(7, 18.875, 9, 19.125), 352, 353, 200, STEEL, SKY, 'DNPOLE')

    # ---------------------------------------------------------- the diner
    g.room(-10, 2, 10, 11, 0, 176, 204, FLOOR, CEIL, WALL)
    g.block(-9.9, 6.6, 9.9, 7.4, 0, 176, 232, FLOOR, LITE, WALL)
    g.room(10, 1, 20, 11, 0, 160, 176, 'LOCARPR', CEIL, 'DNPART')
    g.room(-17, 1, -10, 8, 0, 144, 182, 'WFTILE', CEIL, 'DNPINK')
    g.room(13, -2, 17, 1, 0, 136, 140, 'LOCARPR', CEIL, 'DNPART')
    # Booths along the glass, chrome tables, stools and the counter.
    for x in (-8.7, -6.3, -3.9, 3.9, 6.3, 8.7):
        for k in (-1, 1):
            g.block(x + k * .74 - .24, 8.9, x + k * .74 + .24, 10.7, 20, 176, 204, 'WFBOOTH', CEIL, 'DNBOTH')
            g.block(x + k * .98 - .06, 8.85, x + k * .98 + .06, 10.75, 50, 176, 204, 'WFBOOTH', CEIL, 'DNBOTH')
        g.block(x - .34, 9.1, x + .34, 10.7, 36, 176, 224, 'WFMINT', LITE, STEEL)
    g.block(-7, 4.5, 7, 5.15, 42, 176, 216, 'WFMINT', CEIL, 'DNCNTR')
    g.block(-.75, 4.5, .75, 5.15, 0, 176, 224, FLOOR, LITE, 'DNCNTR')
    for i in range(12):
        x = -6.4 + i * 1.1 + (.7 if i > 5 else 0)
        kit.layer(kit.octagon(*g.p(x, 5.75), 20), 24, 176, 204, 'WFBOOTH', CEIL, STEEL)
    for x in (-7, -4.5, 2.2, 4.7):
        show('h', x, 2, 2.3, 1, 'DNBACK', 0, 176)
    show('h', -1.9, 2, .9, 1, 'DNJUKE', 0, 128, 240)
    show('v', -10, 8.6, 2, 1, 'LM23C', 40, 128); show('v', 10, 8.6, 2, -1, 'LM23C', 40, 128)
    show('v', -10, 2.2, .9, 1, 'DNJUKE', 0, 144, 240)
    # Party room: long tables, a low stage, the ticket on its spindle.
    for y in (3.4, 8.4):
        g.block(12, y, 18, y + .7, 36, 160, 190, 'WFMINT', LITE, 'LOWOOD')
        for x in (12.6, 14.2, 15.8, 17.4):
            for q in (y - .35, y + 1.05): kit.layer(kit.octagon(*g.p(x, q), 17), 22, 160, 176, 'WFBOOTH', CEIL, STEEL)
    g.block(18.4, 3, 19.90625, 9, 16, 160, 226, 'WFWOOD', LITE, 'LOWOOD')
    show('h', 11, 11, 2.5, -1, 'LM23C', 24, 124); show('h', 11, 1, 1.5, 1, 'LMGAME1', 30, 110); show('h', 18, 1, 1.5, 1, 'LMGAME1', 30, 110)
    show('v', 20, 3.2, 1, -1, 'DNJUKE', 16, 128, 240)
    # Men's room: sinks, stalls, a cracked mirror.
    for y in (2.6, 4.2, 5.8):
        g.block(-16.90625, y - .05, -14.6, y + .05, 100, 144, 176, STEEL, CEIL, 'DNPINK')
        g.block(-16.6, y + .5, -16, y + 1, 26, 144, 190, 'WFMINT', CEIL, 'WFMINT')
    g.block(-13.5, 1.09375, -10.4, 1.6, 34, 144, 200, 'WFMINT', LITE, 'WFMINT')
    show('h', -13.4, 1, 1, 1, 'DNSINK', 34, 110); show('h', -11.6, 1, 1, 1, 'DNSINK', 34, 110)
    g.block(-13.4, 4.2, -11, 5.2, 0, 144, 226, 'WFTILE', LITE, 'DNPINK')
    g.room(-17, 8, -11, 10.5, 0, 136, 130, 'LMCONC', CEIL, 'DNPINK')
    g.room(-21, 4, -17, 7, 0, 128, 150, 'LMCONC', CEIL, 'DNPINK', special=1024)

    # ---------------------------------------------------------- the kitchen
    g.room(-9, -8, 9, 2, 0, 160, 186, 'WFTILE', CEIL, KITCH)
    for x0, x1 in ((-7, -1.8), (1.8, 7)):
        g.block(x0 - .3, -4.6, x1 + .3, -2.2, 0, 112, 214, 'WFTILE', LITE, 'DNHOOD')
        g.block(x0, -3.9, x1, -2.9, 48, 112, 224, 'LMGRATE', 'RMDECK', 'DNGRIL')
        g.block(x0, -.7, x1, .1, 40, 160, 198, 'WFMINT', LITE, STEEL)
    g.block(-6, -6.9, -2, -6.3, 40, 160, 190, 'WFMINT', CEIL, STEEL); g.block(3, -6.9, 7, -6.3, 40, 160, 190, 'WFMINT', CEIL, STEEL)
    for x in (-7.8, -5.6, 3.4, 5.6):
        show('h', x, -8, 1.6, 1, 'ROKITW', 0, 150)
    show('h', -6.4, 2, 2.6, -1, 'LM23B', 24, 132); show('h', 3.8, 2, 2.6, -1, 'LM23B', 24, 132)
    # Walk-in cooler with the beef on its rails, and the ice room.
    g.room(9, -9, 18, -2, 0, 160, 164, 'WFMINT', CEIL, 'DNCOLD')
    for x in (11.2, 13, 14.8, 16.6):
        g.block(x - .06, -8.4, x + .06, -2.4, 0, 148, 168, 'WFMINT', STEEL, STEEL)
        for y in (-7.4, -5.6, -3.4):
            if (x, y) not in ((14.8, -5.6), (11.2, -3.4)):
                g.block(x - .28, y - .16, x + .28, y + .16, 0, 62, 176, 'WFMINT', STEEL, 'DNBEEF')
    g.block(9.09375, -4.6, 17.9, -4.3, 0, 160, 226, 'WFMINT', LITE, 'DNCOLD')
    g.room(18, -8, 21, -3, 0, 144, 130, 'WFMINT', CEIL, 'DNCOLD')
    # Dish pit.
    g.room(-15, -8, -9, 0, 0, 144, 158, 'LMCONC', CEIL, KITCH)
    g.block(-14.90625, -5.6, -13.8, -1, 40, 144, 190, 'WFMINT', LITE, STEEL)
    show('v', -15, -5, 1.6, 1, 'ROKITW', 40, 104); show('v', -15, -3, 1.6, 1, 'ROKITW', 40, 104)
    g.room(-14, -11, -10, -8, 0, 136, 130, 'LMCONC', CEIL, KITCH)

    # --------------------------------------------- office, stairs, the yard
    g.room(-3, -12, 3, -8, 0, 144, 176, 'LOCARPR', CEIL, 'LOWOOD')
    g.block(-2.8, -11.4, -1.6, -9.4, 36, 144, 200, 'LOWOOD', LITE, 'LOWOOD')
    show('v', 3, -10.8, 1.6, -1, 'DNCANS', 0, 128, 176)
    g.block(-17, -31, 17, -12.09375, YARD, TOP, 156, 'LMCONC', SKY, 'ILBRICK')
    for x0, y0, x1, y1 in ((-17, -31, -16.5, -12), (16.5, -31, 17, -12), (-17, -31, 17, -30.5)):
        g.block(x0, y0, x1, y1, YARD, 176, 156, 'RFGRASS', SKY, 'BWTREES')
    g.block(-16.5, -12.3, 16.5, -12.09375, YARD, 176, 170, 'LMCONC', SKY, 'ILBRICK')
    g.block(-2.2, -14.4, 2.2, -12.09375, -36, TOP, 176, STEEL, SKY, STEEL)
    g.block(-2.2, -13.7, 2.2, -12.09375, -24, TOP, 180, STEEL, SKY, STEEL)
    g.block(-2.2, -13, 2.2, -12.09375, -12, TOP, 184, STEEL, SKY, STEEL)
    # Trailers: two solid, two that open, one with the produce door.
    for x0, y0, x1, y1 in ((-13, -17.6, -9.4, -16), (-6.4, -24.6, -2.8, -23)):
        g.block(x0, y0, x1, y1, YARD + 128, TOP, 168, 'IPSTEL', SKY, 'DNTRLR')
    # Their sky comes down to the roof, so nothing hangs in the air above.
    LOW = YARD + 129
    def trailer(x0, y0, x1, y1, light, ceil, **kw):
        g.block(x0, y0, x1, y1, YARD + 128, LOW, 168, 'IPSTEL', SKY, 'DNTRLR')
        g.block(x0 + .15625, y0 + .15625, x1 - .15625, y1 - .15625, YARD, YARD + 112, light, 'RMDECK', ceil, 'LMPLANK', **kw)
    def lip(x, y, n): g.block(x, y, x + .0625, y + n, YARD, LOW, 176, 'LMCONC', SKY, 'DNTRLR')
    trailer(-14.75, -24.625, -11, -22.375, 140, STEEL); lip(-11.0625, -24.25, 1.5)
    trailer(4.375, -29.625, 8.125, -27.375, 140, STEEL); lip(4.375, -29.25, 1.5)
    g.shutter('v', -11.15625, -24.25, 1.5, 75, 'IPDOKA', h=YARD, floor='LMCONC', ceil=STEEL, jamb=STEEL)
    g.shutter('v', 4.53125, -29.25, 1.5, 76, 'IPDOKB', h=YARD, floor='LMCONC', ceil=STEEL, jamb=STEEL)
    trailer(12.375, -28, 16.5, -25.625, 160, LITE, special=1024); lip(12.375, -27.3125, 1)
    # Dispatcher's shack: stairs up the west side, windows over the yard.
    g.block(9, -21, 14, -16.6, 48, 201, 170, 'RMDECK', SKY, 'BWSIDING')
    for k in range(6):
        g.block(6 + k * .5, -20, 6.5 + k * .5, -18, YARD + 16 * (k + 1), TOP, 172, STEEL, SKY, STEEL)
    g.block(9.09, -20.9, 13.9, -16.7, 200, 201, 170, 'RMDECK', SKY, 'BWSIDING')
    g.block(9.3, -20.7, 13.7, -16.9, 48, 176, 210, 'RMDECK', LITE, 'LOWOOD')
    g.block(9.08, -19.8, 9.35, -18.2, 48, 160, 200, 'RMDECK', LITE, 'BWSIDING')
    for x in (10, 12): g.block(x, -20.92, x + 1.5, -20.6, 92, 152, 200, 'LOWOOD', LITE, 'BWSIDING')
    # Dumpsters and pallets, for cover.
    for x, y in ((-6.5, -14.6), (-15.2, -20), (3, -20.4), (-1, -27.4), (11, -24)):
        g.block(x, y, x + 1.6, y + .9, YARD + 52, TOP, 160, 'LMGRATE', SKY, 'ILCARGO')
    for x, y in ((-8, -20.6), (6, -24.4), (13.4, -14.4)):
        g.block(x, y, x + .9, y + .9, YARD + 40, TOP, 164, 'LMPLANK', SKY, 'LMPLANK')
    for x, y in ((-10, -28), (0, -18.6)):
        g.put(x, y, 12402, 0, arg0=0)

    # ------------------------------------------------------------ openings
    for x in (-17.5, 10, 13.75):
        SKIN.front(g, 'h', x, 11, 7.5 if x < 0 else 3.75, 1, 'DNBAY' if x > 0 else 'ILBRICK', 224, 'LMCONC', SKY, 190, 8, lit=200)
    for x in (-10, -6, 2, 6):
        SKIN.front(g, 'h', x, 11, 4, 1, 'DNBAY', 224, 'LMCONC', SKY, 200, 8, lit=216)
    SKIN.front(g, 'h', -2, 11, 4, 1, 'DNENT', 400, 'LMCONC', SKY, 206, 8, lit=230)
    for x in (-9.6, -5.6, 2.4, 6.4):
        a, b = round(x * 128), round((x + 3.2) * 128)
        g.units(a, -11 * 128 - 12, b, -11 * 128 + 12, 52, 140, 214, STEEL, LITE, 'DNBAY')
        for k in range(2): kit.sign(a + (b - a) * k // 2, -11 * 128 - 12, a + (b - a) * (k + 1) // 2, -11 * 128 - 12, 'DNPANE', dict(blocking=True))
    g.gap('h', -1, 11, 2, 8, 136, 220, FLOOR, LITE, 'DNENT')
    g.gap('v', 10, 5, 2.4, 0, 136, 214, 'LOCARPR', LITE, STEEL)
    g.gap('v', -10, 4.6, 1.4, 0, 128, 206, 'WFTILE', LITE, STEEL)
    g.gap('v', 9, -3.6, 1.8, 0, 128, 200, 'WFMINT', LITE, STEEL)
    g.gap('v', -9, -4.6, 1.8, 0, 128, 180, 'LMCONC', LITE, STEEL)
    g.gap('h', -1, -12, 2, 0, 128, 190, STEEL, LITE, 'ILBRICK')
    g.shutter('h', 14, 1, 2, 71, 'SQDOOR', floor='LOCARPR', ceil=LITE, jamb=STEEL)
    g.shutter('h', -15, 8, 2, 72, 'SQDOOR', floor='WFTILE', ceil=LITE, jamb=STEEL)
    g.shutter('v', 18, -6.5, 2, 73, 'LMSHUT', floor='WFMINT', ceil=LITE, jamb=STEEL)
    g.shutter('h', -13, -8, 2, 74, 'LMSHUT', floor='LMCONC', ceil=LITE, jamb=STEEL)
    g.door('h', -.75, 2, 1.5, 'TXBLUE', 130, 0, 214, 'WFTILE', LITE, STEEL)
    g.door('h', -.625, -8, 1.25, 'DNREDD', 129, 0, 206, 'WFTILE', LITE, STEEL)
    # The truck gate: a shutter in the north fence.
    g.room(-1.5, -33.5, 1.5, -31.09375, YARD, YARD + 144, 200, 'LMCONC', LITE, 'ILBRICK')
    g.block(-1.5, -31, 1.5, -30.5, YARD, 176, 190, 'LMCONC', SKY, 'ILBRICK')
    g.block(-1, -31, 1, -30.9375, YARD, YARD + 144, 190, 'LMCONC', STEEL, 'ILBRICK')
    g.shutter('h', -1, -31.09375, 2, 70, 'IPDOKA', h=YARD, floor='LMCONC', ceil=LITE, jamb=STEEL)
    show('h', -.5, -33.5, 1, 1, 'DNEXIT', YARD + 8, 128, 250, 243)
    # Secrets: the stuck jukebox (gold), the cracked mirror, the produce truck.
    g.secret_door('v', 20, 6, 1, 'DNHNTA', 'DNPART', 16, floor='WFWOOD', ceil=LITE)
    gx, gy = 20 * 128 + 28 + 224, round(-6.5 * 128)
    g.units(20 * 128 + 12, gy - 190, gx + 236, gy + 190, 0, 0, 160, WALL, WALL, 'LMGOLDW')
    g.units(20 * 128 + 12, gy - 60, gx - 220, gy + 60, 0, 128, 220, 'LMGOLDF', LITE, 'LMGOLDW')
    gold_room(kit.layer, kit.obj, gx, gy, 0, w=448, h=352, facing=180)
    g.secret_door('v', -17, 5, 1, 'DNHNTB', 'DNPINK', 0, floor='WFTILE', ceil=LITE)
    g.units(1592, round(26.3125 * 128), 1628, round(27.3125 * 128), YARD, YARD, 180, 'LMCONC', STEEL, STEEL, id=59)
    kit.doors[59] = ('DNHNTC', 0)
    for call, args, kw in late_calls: call(*args, **kw)
    # The button on the shack's east wall.
    X = round(13.7 * 128); g.units(X, 18 * 128 + 32, X + 8, 19 * 128 + 32, 64, 160, 236, STEEL, STEEL, STEEL)
    kit.sign(X + 8, 18 * 128 + 32, X + 8, 19 * 128 + 32, 'DNBELA', dict(special=130, arg0=810, playeruse=True, playeruseback=True)); g.put(13.2, -18.75, SWITCH, id=810, arg0=0)

    # ---------------------------------------------------------------- cast
    g.put(0, 21, 1, 90)
    for x, y, what in ((14, -.6, COP), (15, -1.2, BRO), (16, -.6, RACER), (-15.6, 9.2, BRO), (-14, 9.6, COP), (-12.4, 9.2, BRO), (19.4, -4, BRO), (19.4, -5.6, KNIGHT), (19.4, -7.2, COP),
                       (-12.8, -9.6, LEAD), (-11.2, -9.6, BRO), (-13, -23.5, KNIGHT), (-14, -23.5, BRO), (-12, -23.2, BRO), (6.4, -28.6, COP), (7.4, -28.6, KNIGHT), (5.6, -28.6, BRO)):
        g.put(x, y, what)
    cast(g, (-.8, 20.6, 2001), (.8, 20.6, SHELL), (-2, 17.4, AMMO), (2.4, 17, 2018), (15.8, 16, MED), (-15.6, 15.6, SHELL),
         (-6, 16.2, BRO), (5.2, 15.8, BRO), (10.6, 16.6, COP), (-10.4, 15.6, LEAD), (15, 12, SMOKE),
         (-2.4, 7.9, BRO), (3.2, 7.6, COP), (-8.9, 4.4, CART), (8.6, 3.6, WINE), (-3, 3.5, LEAD), (4, 3.5, BRO), (-9.2, 8, BRO), (9.3, 7.8, RACER), (-2.4, 10.2, SHELL), (2.4, 10.2, MED), (-6, 3.3, AMMO), (6, 3.3, SHELL), (-.4, 3.4, 2048),
         (11.6, 6.4, BRO), (15, 6, LEAD), (17.4, 6.8, COP), (13, 10, SMOKE), (18.8, 4, WINE), (19, 7.8, KNIGHT), (19.1, 5.4, 5), (11, 10, SHELL), (19.2, 10.2, MED), (11, 2.2, AMMO), (17, 2.2, CAKE), (14.4, -1.4, 2046), (16.4, -1.4, SHELL),
         (-11.4, 7, COP), (-13, 3, BRO), (-10.8, 2.4, MED), (-15.3, 7.2, SHELL), (-12, 10, SHELL), (-20, 5.5, 2013), (-20, 4.6, 2046), (-20, 6.4, SHELL),
         (-8, 1, BRO), (8, 1, COP), (0, -3.2, KNIGHT), (-4.6, -5.4, LEAD), (4.6, -5.4, BRO), (8.2, -6.6, CART), (-8.2, -1.8, BRO), (0, -6.6, SMOKE), (-8.4, -7.2, SHELL), (8.4, -7.4, MED), (.8, .9, 2003), (-.8, .9, 2046), (-4.4, -1.8, AMMO), (4.4, -1.8, SHELL),
         (12, -7.8, BRO), (12, -2.9, COP), (15.8, -4.8, BRO), (17.2, -2.9, LEAD), (17.2, -8, 13), (15.6, -8.2, MED), (10, -8.2, SHELL), (17.2, -5.2, ARMOR), (20.3, -3.8, SHELL), (20.3, -7.4, 2046),
         (-11, -6.6, BRO), (-12, -1.2, WINE), (-10, -.8, MED), (-13, -7.2, SHELL), (-10.8, -10.4, SHELL),
         (1.6, -9.2, COP), (-.8, -11.2, BRO), (2.2, -11.3, SHELL), (2.3, -8.6, AMMO), (-2.2, -8.7, MED),
         (-4, -16, BRO), (4.4, -16.4, BRO), (-8, -18.8, COP), (0, -21, KNIGHT), (-14.6, -14.6, LEAD), (14.6, -23, COP), (8.4, -23.4, BRO), (-9.4, -26.4, BRO), (3.6, -24.2, RACER), (-2, -29, WINE), (11.4, -17.8, LEAD), (12.4, -19.8, BRO),
         (0, -15.4, SHELL), (-12, -14, 2046), (15.6, -13.2, MED), (15.4, -20, SHELL), (10, -17.4, MED), (10, -20.2, 2047), (-15.8, -28, SHELL), (10, -29.4, 2012), (-8.4, -29.8, AMMO), (2.4, -26, 2046), (-14, -19, 2048),
         (13.4, -26.8, 2045), (14.6, -26.4, 2013), (15.6, -27.2, 2046), (15.6, -26.2, SHELL), (-12.4, -22.9, SHELL), (6.4, -28, SHELL))
