"""MAP16, Please Hold: the phone company's call center under the industrial park.

Reached through the phone behind the pinball factory's supervisor (MAP12).
Route: reception, the call floor, break room (blue key, opens the stock room
71), switch room, stairs, the supervisor's glass booth over the floor, gold
phone. Hanging it up opens the freight lift (72) and the booth's closet (74).
The lift comes out at Santa's Village (MAP13). One square is 128 units.
"""
from facade import Facades
from secret import gold_room

WALL, FLOOR, CARPET, LITE, CEIL = 'CCWALL', 'WFTILE', 'LOCARP', 'LOLITE', 'LOCEIL'
SKIN = Facades({'CCWALL': (128, 128), 'CCRACK': (128, 128), 'CCPART': (128, 128), 'CCDSKA': (128, 64), 'CCDSKB': (128, 64), 'CCBORD': (384, 112), 'CCSIGN': (256, 80),
                'LOCOPY': (128, 128), **{t: (128, 128) for t in ('CCBLUE', 'CCHINT', 'CCVEND', 'CCEXIT', 'CCGOLD', 'CCPOS1', 'CCPOS2', 'CCPOS3')}},
               ('CCWALL', 'CCRACK', 'CCPART'), ('CCRACK', 'CCPART'), {'CCBORD': 240, 'CCGOLD': 240, 'CCEXIT': 246, 'CCSIGN': 230, 'CCVEND': 226, 'CCHINT': 214},
               {}, {'CCWALL': 128, 'CCRACK': 128, 'CCPART': 66}, {None: WALL})
fit_faces = SKIN.fit


def floor(g):
    from home import cast, COP, CART, BRO, KNIGHT, LEAD, SMOKE, RACER, WINE, MED, SHELL, AMMO, ARMOR, CAKE
    CONTROL, BOT = 12204, 12206
    g.route = [(0, 17), (0, 12), (0, 5), (8, 6), (17, 8), (8, 0), (-8, -2), (-14, -2), (-20, -2), (-20, -12), (-12, -12), (0, -12), (8, -12)]
    kit = g.kit

    # Reception, with the switchboard desk across the middle.
    g.room(-5, 12, 5, 18, 0, 160, 196, FLOOR, CEIL, WALL)
    g.block(-2, 14, 2, 14.8, 40, 160, 200, 'LOWOOD', CEIL, 'CCDSKA')
    g.block(-3, 15.5, 3, 16.5, 0, 160, 226, FLOOR, LITE, WALL)

    # The call floor: rows of double desks under one low ceiling.
    g.room(-14, -8, 14, 12, 0, 224, 168, CARPET, CEIL, WALL)
    for x in (-11, -7.5, -4, 4, 7.5, 11):
        g.block(x - .25, -6, x + .25, 10.5, 0, 224, 206, CARPET, LITE, WALL)
    for k, x in enumerate((-11, -7.5, -4, 4, 7.5, 11)):
        for j, y in enumerate((-5, -.9, 3.2, 7.3)):
            if (k, j) in ((2, 1), (3, 2), (0, 2), (5, 1)):
                continue                                     # knocked down: a way through and a longer view
            g.block(x - .8, y, x - .0625, y + 2, 40, 224, 176, 'LOWOOD', CEIL, 'CCDSK' + 'AB'[(k + j) % 2])
            g.block(x + .0625, y, x + .8, y + 2, 40, 224, 176, 'LOWOOD', CEIL, 'CCDSK' + 'AB'[(k + j + 1) % 2])
            g.block(x - .0625, y - .3, x + .0625, y + 2.3, 66, 224, 176, 'LOCUBE', CEIL, 'CCPART')

    for y in (-3.4,):
        g.block(-.8, y, .8, y + .6, 72, 224, 176, CEIL, CEIL, 'LOCOPY')

    # Break room, its stock closet and the gold behind the pop machine.
    g.room(14, 3, 22, 12, 0, 160, 188, FLOOR, CEIL, WALL)
    for x, y in ((16.6, 9.6), (19.4, 9.6), (19.2, 5)):
        kit.layer(kit.octagon(round(x * 128), round(-y * 128), 60), 34, 160, 194, 'LOWOOD', CEIL, 'WFBRASS')
    g.block(16, 6.6, 20, 7.4, 0, 160, 228, FLOOR, LITE, WALL)
    g.room(15, 12, 21, 15, 0, 144, 128, 'LMCONC', CEIL, WALL)
    gx, gy = 22 * 128 + 28 + 224, round(-6.5 * 128)
    g.units(22 * 128 + 12, gy - 190, gx + 236, gy + 190, 0, 0, 160, WALL, WALL, 'LMGOLDW')
    g.units(22 * 128 + 12, gy - 60, gx - 220, gy + 60, 0, 128, 220, 'LMGOLDF', LITE, 'LMGOLDW')
    gold_room(kit.layer, kit.obj, gx, gy, 0, w=448, h=352, facing=180)

    # Switch room: relay frames in rows, then stairs to the upper level.
    g.room(-26, -8, -14, 5, 0, 208, 158, 'LMGRATE', 'RMDECK', 'CCRACK')
    for x in (-23.4, -20.8, -18.2):
        for y0, y1 in ((-6, -2.8), (-1.2, 3)):
            g.block(x - .4, y0, x + .4, y1, 144, 208, 166, 'RMDECK', 'RMDECK', 'CCRACK')
    for x in (-24.7, -22.1, -19.5, -16.4):
        g.block(x - .2, -6.5, x + .2, 3.6, 0, 208, 196, 'LMGRATE', LITE, 'CCRACK')
    g.room(-26, -16, -6, -8, 64, 224, 158, 'LMCONC', CEIL, WALL)
    for k in range(4):
        g.block(-25.90625, -8.09375 - 2 + k * .5, -23, -8.09375 - 1.5 + k * .5, 48 - 16 * k, 224, 176, 'IPSTEL', CEIL, WALL)
    g.block(-22, -13, -8, -12, 64, 224, 210, 'LMCONC', LITE, WALL)
    for x in (-19, -15, -11):
        g.block(x - .6, -10.6, x + .6, -10, 136, 224, 160, CEIL, CEIL, 'LOCOPY')

    # The booth: a glass front over the call floor, waist-high from inside.
    g.room(-6, -16, 6, -8, 64, 224, 196, 'LOCARP', CEIL, 'LOWOOD')
    g.block(-3, -13, 3, -11, 64, 224, 236, 'LOCARP', LITE, WALL)
    g.block(-4.6, -9.2, 4.6, -8.7, 100, 224, 200, 'LOWOOD', CEIL, 'CCDSKB')
    g.room(6, -14, 9, -10, 64, 208, 214, 'IPSTEL', LITE, 'IPSHOP')
    g.room(-5, -19, 5, -16, 64, 208, 120, 'LMCONC', CEIL, WALL)

    # Openings go in last so the solid walls cannot cover them.
    for x in (-4, 2.5):
        g.gap('h', x, 12, 1.5, 0, 128, 200, FLOOR, LITE, WALL)
    g.gap('v', 14, 6, 2, 0, 128, 200, FLOOR, LITE, WALL)
    g.gap('h', -26 + .1, -8, 2.9, 0, 192, 170, 'LMGRATE', LITE, WALL)
    for x in (-5, -1.6, 1.8):
        g.gap('h', x, -8, 3.2, 100, 200, 200, 'LOWOOD', LITE, 'WFBRASS')
    g.gap('v', -6, -13, 2, 64, 192, 200, CARPET, LITE, WALL)
    g.shutter('h', 16, 12, 4, 71, 'LMSHUT', floor=FLOOR, ceil=LITE, jamb=WALL)
    g.shutter('v', 6, -13, 2, 72, 'SQDOOR', h=64, floor='IPSTEL', ceil=LITE, jamb='WFBRASS')
    g.shutter('h', -2, -16, 4, 74, 'SQDOOR', h=64, floor='LMCONC', ceil=LITE, jamb='LOWOOD')
    g.door('v', -14, -2.625, 1.25, 'CCBLUE', 130, 0, 200, 'LMGRATE', LITE, WALL)
    g.secret_door('v', 22, 6, 1, 'CCHINT', WALL, 0, floor=FLOOR, ceil=LITE)
    g.secret_door('v', -26, -12, 1, 'CCPOS3', WALL, 64, floor='LMCONC', ceil=LITE)
    g.room(-29, -13, -26, -10, 64, 192, 150, 'LMCONC', CEIL, WALL)
    g.secret_door('v', -26, -12, 1, 'CCPOS3', WALL, 64, floor='LMCONC', ceil=LITE)
    g.block(-28.9, -12.9, -26.1, -10.1, 64, 192, 190, 'LMCONC', CEIL, WALL, special=1024)

    def show(o, x, y, n, side, tex, z, h, light=214, special=0):
        g.plaque(o, x, y, n, side, tex, z, h, 'WFBRASS', light, 'LOWOOD', 'LOWOOD', special)
    show('h', -1.5, 12, 3, 1, 'CCSIGN', 24, 120)
    show('h', -6, -8, 1, 1, 'CCPOS1', 24, 128); show('h', 5, -8, 1, 1, 'CCPOS2', 24, 128)
    show('v', -14, 6, 1, 1, 'CCPOS2', 24, 128); show('v', 14, -3, 1, -1, 'CCPOS3', 24, 128)
    show('v', -5, 14, 1, 1, 'CCPOS1', 16, 128); show('v', 5, 14, 1, -1, 'CCPOS3', 16, 128)
    show('h', 19, 3, 1, 1, 'CCVEND', 0, 128); show('h', 17.5, 3, 1, 1, 'CCVEND', 0, 128); show('v', 22, 8.4, 1, -1, 'CCHINT', 0, 128)
    show('v', -14, 1, 4, 1, 'CCBORD', 60, 149); show('h', -1.6, 12, 3.2, -1, 'CCBORD', 90, 120)
    show('h', 3.5, -16, 1, 1, 'CCGOLD', 76, 128, 240, (130, 401))
    show('v', 9, -12.5, 1, -1, 'CCEXIT', 68, 128, 246, 243)
    g.put(0, 5, CONTROL, 0, id=401, arg0=1)

    # ------------------------------------------------------------------ cast
    g.put(0, 17.2, 1, 90)
    for x, y, what in ((16, 13.6, COP), (17.4, 14, BRO), (18.6, 13.6, RACER), (20, 14, KNIGHT), (-3.4, -17.6, COP), (-1.2, -18, BRO), (1.2, -18, KNIGHT), (3.4, -17.6, LEAD)):
        g.put(x, y, what)
    g.put(0, -13.8, BOT, 270, ambush=True)
    cast(g, (-1.4, 16.8, 2001), (1.4, 16.8, SHELL), (-4.2, 17, AMMO), (4.2, 17, MED), (0, 13.3, 2018),
         (-9.2, 9.6, BRO), (9.2, 9.6, BRO), (0, 6.4, LEAD), (-2, 1.4, BRO), (2, -2, BRO), (-9.2, 1.5, COP), (9.4, 1.6, COP), (-12.8, -4, WINE), (12.8, -5.4, SMOKE), (0, -6.6, CART), (-5.8, -6.8, LEAD), (6, 5, RACER),
         (12.8, 10.8, SHELL), (-12.8, 10.8, AMMO), (0, 2.6, MED), (12.8, -7, 2003), (-13, -7, SHELL), (-2.4, -4, AMMO), (2.4, 8.6, SHELL), (-9.2, 5.4, MED), (9.2, -2.8, MED),
         (18, 10.6, COP), (20.6, 8.4, BRO), (15.4, 4.2, WINE), (18.84, 5, 5), (16.6, 9.6, CAKE), (19.4, 9.6, CAKE), (21, 11, SHELL), (14.9, 11, MED), (15.6, 14.4, 2046), (20.4, 14.4, SHELL),
         (-15.4, 1.6, COP), (-19.5, -4.4, BRO), (-22.1, 1, BRO), (-24.8, -4, LEAD), (-19.4, 3.8, CART), (-16.2, -7, SHELL), (-25, 4, MED), (-15.2, 4.2, AMMO), (-22, -7.2, 2046), (-25.2, 1, 2002),
         (-21, -14.6, KNIGHT), (-17, -9, BRO), (-13, -14.8, COP), (-9, -9.2, BRO), (-22, -9, MED), (-19, -15, SHELL), (-7.4, -15, AMMO), (-11, -15, 2047),
         (-4.6, -14.8, MED), (5, -9.8, SHELL), (-4.8, -10, 2046), (-3.4, -18.4, SHELL), (3.4, -18.4, MED), (-27.6, -11.6, 2013), (-28.3, -10.8, 2047), (-28.3, -12.4, SHELL))
