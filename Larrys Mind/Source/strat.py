"""MAP14, Everything Must Go: Stratford Square in Bloomingdale, after closing.

Drawn on the gridkit grid (128 units a square, y grows south). The Festival
Court is in the middle: lower level at 0, upper level at 160, the terraced
waterfall in the northwest corner and the theater behind the north balcony.

Route: south entrance, Festival Court, Round One in the west wing (blue key,
opens 71), mall office off the south hall (breaker). The breaker lights the
mall, runs the waterfall, drops the escalator barrier (90) and opens 73 and
78. Upstairs: Montgomery Ward at the end of the east wing (red key, opens 76
and 77), Theatre 1. Walking down to the screen starts the show (74, 75).
When its audience is dead the fire door (70) opens.
"""
from facade import Facades
from secret import gold_room

LITE, SKY, TRUSS, CEIL, TRIM = 'LOLITE', 'F_SKY1', 'ROTRUSS', 'LOCEIL', 'IPSTEL'
FLOOR, CLAY, WALL, UP, TOP = 'SQFLOR', 'SQCLAY', 'SQWALL', 160, 704
BREAKER, OAK, PRICEGUN, ARCADE, RETURN = 12211, 12021, 12200, 12240, 9001
DARKLY = 150                                                 # sectors on the mall's breaker

STORES = ('SQRADI', 'SQFANN', 'SQPANT', 'SQTIE', 'SQHONY', 'SQGIFT', 'SQSCAR', 'SQSCA2', 'SQFOOD')
SKIN = Facades({**{s: (256, 128) for s in STORES}, **{s: (128, 128) for s in (
                    'SQOFFC', 'SQRDOR', 'SQBRK0', 'SQDIRC', 'SQEXIT', 'SQHNTA', 'SQHNTB', 'SQHNTC', 'SQDOOR', 'SQRECS', 'SQWALL', 'SQPLET')}, 'SQSEAT': (128, 64), 'SVTOYS': (256, 128),
                'SQSCR0': (256, 128), 'SQESCA': (256, 64), 'SQRAIL': (128, 128), 'SQELEV': (128, 160), 'BWTREES': (256, 128), 'WMARCADE': (128, 32)},
               ('SQRAIL', 'SQWALL', 'SQPLET', 'SQRECS', 'SQSEAT'), ('SQRAIL', 'SQRECS', 'SQSEAT'),
               {'SQBRK0': 235, 'SQEXIT': 250, 'SQSCR0': 220, 'SQHNTC': 230},
               {'SQFRNT': (512, 160), 'SQROND': (256, 160), 'SQHOUL': (256, 160), 'SQWARD': (256, 160), 'SQPLIT': (256, 160)},
               {'SQRECS': 128}, {'SQFRNT': 'SQBRIK', None: WALL})
fit_faces = SKIN.fit


def mall(g):
    from home import (cast, COP, CART, BRO, KNIGHT, NAIL, LEAD, SMOKE, RACER, WINE, MED, SHELL, AMMO, ARMOR, CAKE)
    g.route = [(0, 25), (0, 14), (0, 4), (-7, .7), (-15, .7), (-24, .7), (-22.5, -5.6), (-15, .7), (0, 6), (-1, 11.3), (-7, 11.3), (-12, 12.3),
               (0, 9), (2.4, 4.3), (9.6, 4.3), (9.6, -1), (20, -1), (30, -1), (36, -1), (12, -1), (9.6, -8.5), (5, -8.5), (5, -13), (5.5, -18), (5.5, -28), (9.7, -29), (9.5, -34)]
    kit = g.kit
    SKIN.placed.clear()
    late_calls = []

    def late(call, *args, **kw):
        late_calls.append((call, args, kw))

    def door(o, x, y, n, tex, wall, key=0, z=0, floor=FLOOR):
        g.door(o, x, y, n, tex, key, h=z, light=205, floor=floor, ceil=LITE, jamb=wall)
        # Lintels, so that the door is 128 high under a taller ceiling.
        X, Y, W = x * 128, -y * 128, n * 128
        for a, b in ((-12, -4), (4, 12)):
            r = (X, Y + a, X + W, Y + b) if o == 'h' else (X + a, Y - W, X + b, Y)
            g.units(*map(round, r), z, z + 128, 205, floor, LITE, wall)

    def store(o, x, y, n, side, tex, z=0):
        late(g.plaque, o, x, y, n, side, tex, z, 160, WALL, 190, FLOOR, LITE)

    def hall(x0, y0, x1, y1, z, c, light=148, floor=FLOOR, ceil=CEIL, wall=WALL, power=True, **kw):
        g.room(x0, y0, x1, y1, z, c, light, floor, ceil, wall, **({'id': DARKLY} if power else {}), **kw)

    def piece(x0, y0, x1, y1, z, c, light, floor, ceil, wall, power=True, **kw):
        g.block(x0, y0, x1, y1, z, c, light, floor, ceil, wall, **({'id': DARKLY} if power else {}), **kw)

    # ----------------------------------------------------------- south lot
    g.block(-13, 19.25, 13, 28, 0, TOP, 170, 'ILROAD', SKY, 'SQBRIK')
    for x0, y0, x1, y1 in ((-13, 27.4, 13, 28), (-13, 19.25, -12.4, 28), (12.4, 19.25, 13, 28)):
        g.block(x0, y0, x1, y1, 0, 208, 170, 'RFGRASS', SKY, 'BWTREES')
    for x in range(-10, 11, 2):
        g.block(x, 23.5, x + .06, 25.6, 0, TOP, 200, 'ILWHITE', SKY, TRIM)
    g.block(-6, 19.25, 6, 21, 0, TOP, 186, CLAY, SKY, TRIM)
    # ------------------------------------------------------ Festival Court
    hall(-8, -10, 11, 7, 0, 480, 152, ceil=TRUSS)
    X, Y = g.p(-.4, 1.9)
    kit.layer(kit.octagon(X, Y, 372), 0, 480, 150, FLOOR, SKY, WALL, id=DARKLY)
    for r, h, f, w in ((112, 22, CLAY, CLAY), (92, 16, 'RFGRASS', CLAY)):
        kit.layer(kit.octagon(X, Y, r), h, 480, 150, f, SKY, w, id=DARKLY)
    g.put(-.4, 1.9, OAK)
    # Upper level: balcony, glass rail, and storefronts under its edge.
    edge = [(-2.4, 'SQFOOD'), (.1, 'SQFOOD'), (2.6, 'SQHONY')]
    piece(-2.4, -9.90625, 10.90625, -7.2, UP, 480, 156, FLOOR, TRUSS, WALL)
    piece(8.2, -9.90625, 10.90625, 6.90625, UP, 480, 156, FLOOR, TRUSS, WALL)
    for x, tex in edge:
        piece(x, -7.45, x + 2.5, -7.2, UP, 480, 156, CLAY, TRUSS, tex)
    for y, tex in ((-7.2, 'SQGIFT'), (-4.7, 'SQFANN'), (-2.2, 'SQSCAR'), (.3, 'SQTIE')):
        piece(8.2, y, 8.45, y + 2.5, UP, 480, 156, CLAY, TRUSS, tex)
    rails = [(-2.4, -7.4, 5.3, -7.33), (7.3, -7.4, 8.4, -7.33), (8.33, -7.4, 8.4, 3.55), (8.33, 6.7, 8.4, 6.90625), (-2.4, -9.90625, -2.33, -7.33)]
    for box in rails:
        piece(*box, UP + 36, 480, 170, 'WFGOLD', TRUSS, 'SQRAIL')
    # The pair of escalators, their glass sides and the barrier.
    for y in (3.55, 5.15):
        for k in range(20):
            x = 3.4 + k * .24
            piece(x, y, x + .24, y + 1.45, 8 * (k + 1), 480, 160, TRIM, TRUSS, 'SQSTEP')
    for y in (3.45, 5., 6.6):
        for k in range(10):
            x = 3.4 + k * .48
            piece(x, y, x + .48, y + .15, 16 * (k + 1) + 32, 480, 170, 'WFGOLD', TRUSS, 'SQRAIL')
    g.block(3.1, 3.45, 3.4, 6.75, 64, 480, 190, 'ILYELLOW', TRUSS, 'SQESCA', id=90)
    g.block(5.4, -7.2, 7.2, -5.5, UP, 480, 196, TRIM, TRUSS, 'SQELEV', id=91)
    for x in (5.3, 7.2):
        g.block(x, -7.2, x + .1, -5.5, 330, 480, 196, 'WFGOLD', TRUSS, 'SQRAIL')
    # The waterfall: two stacks of terraces, a channel between them, the pool.
    g.block(-7.90625, -9.90625, -2.4, -9.4, 0, 336, 152, 'SQBED', TRUSS, 'SQDRY', id=DARKLY)
    for x0, x1 in ((-7.90625, -6), (-4.3, -2.4)):
        g.block(x0, -9.4, x1, -8.2, 132, 480, 152, 'SQBED', TRUSS, 'SQDRY', id=DARKLY)
        g.block(x0, -9.90625, x1, -9.4, 220, 336, 152, 'SQBED', TRUSS, 'SQDRY', id=DARKLY)
        g.block(x0, -8.2, x1, -6.9, 64, 480, 152, 'SQBED', TRUSS, 'SQDRY', id=DARKLY)
    g.block(-7.8, -6.9, -2.2, -3.3, 14, 480, 156, CLAY, TRUSS, CLAY, id=DARKLY)
    g.block(-7.7, -6.9, -2.4, -3.5, -8, 480, 156, 'SQBED', TRUSS, CLAY, id=DARKLY)
    g.block(-6, -9.4, -4.3, -6.9, -8, 480, 156, 'SQBED', TRUSS, 'SQDRY', id=DARKLY)
    g.block(-6, -9.90625, -4.3, -9.8, 0, 128, 152, 'SQBED', TRUSS, 'SQDRY', id=DARKLY)
    late(g.secret_door, 'h', -5.6875, -10, 1.0625, 'SQHNTA', 'SQDRY', h=0, floor='SQBED', ceil=LITE)
    gx, gy = g.p(-5.15625, -13)
    g.units(gx - 236, 1280 + 12, gx + 236, gy + 190, 0, 0, 160, TRIM, TRIM, 'LMGOLDW')
    g.units(gx - 60, 1280 + 12, gx + 60, gy - 176, 0, 128, 220, 'LMGOLDF', TRUSS, 'LMGOLDW')
    gold_room(kit.layer, kit.obj, gx, gy, 0, w=448, h=352, facing=270)

    # -------------------------------------------------- south hall, stores
    g.units(-13 * 128, -19.25 * 128 - 12, 13 * 128, -19 * 128, 0, 0, 160, TRIM, TRIM, 'SQBRIK')
    hall(-3.5, 7, 3.5, 19.25, 0, 256, 152)
    for y in (9.5, 13, 16.5):
        piece(-1, y - .5, 1, y + .5, 0, 256, 176, FLOOR, LITE, WALL)
    late(g.gap, 'h', -3.2, 7, 6.4, 0, 256, 136, FLOOR, CEIL, WALL)
    SKIN.front(g, 'h', -6, 19.25, 12, 1, 'SQFRNT', 440, CLAY, SKY, 186, more=0)
    for x, n in ((-12.5, 6.5), (6, 6.5)):
        g.block(x, 19.34375, x + n, 19.41, 0, 340, 186, CLAY, SKY, 'SQBRIK')
    late(door, 'h', -1, 19.25, 2, 'SQDOOR', 'SQFRNT')
    for y, tex in ((8, 'SQSCA2'), (13.4, 'SQPANT'), (16.3, 'SQTIE')):
        store('v', -3.5, y, 2.5, 1, tex)
    g.room(3.5, 8, 10, 13, 0, 176, 150, 'LOCARP', CEIL, WALL)
    late(g.gap, 'v', 3.5, 9.2, 2.6, 0, 160, 190, FLOOR, LITE, WALL)
    store('v', 10, 9.2, 2.5, -1, 'SQRADI')
    g.block(5.2, 8.09375, 7.6, 8.8, 72, 176, 150, 'LODECK', CEIL, 'WFSHELF')
    g.block(5.6, 11.2, 8.4, 11.9, 42, 176, 170, 'LOWOOD', CEIL, 'WFCASE')
    g.room(3.5, 14.5, 8, 18.4, 0, 176, 110, 'LOCARP', CEIL, WALL)
    late(g.shutter, 'v', 3.5, 15.2, 2.5, 78, 'SQGIFT', floor=FLOOR, ceil=LITE, jamb=WALL)
    # Mall office.
    g.room(-9, 10, -3.5, 12.6, 0, 144, 150, 'LOCARP', CEIL, 'LOWALL')
    g.room(-14.5, 9.6, -9, 15, 0, 176, 120, 'LMCONC', TRUSS, 'IPSHOP')
    late(door, 'v', -3.5, 10.65, 1.3, 'SQOFFC', WALL, 130)
    late(g.gap, 'v', -9, 10.6, 1.4, 0, 128, 170, 'LMCONC', LITE, 'LOWALL')
    late(g.plaque, 'v', -14.5, 11.7, 1.2, 1, 'SQBRK0', 8, 120, 'IPSTEL', 235, 'LMCONC', LITE, (130, 414))
    g.put(-13.4, 14.4, BREAKER, id=414)
    g.block(-8.6, 10.1, -6.4, 10.6, 40, 144, 170, 'LOWOOD', CEIL, 'LOCAB')
    for x in (-13.4, -11.6):
        g.block(x, 13.2, x + 1, 14.8, 88, 176, 130, TRIM, TRUSS, 'IPSTEL')

    # ----------------------------------------------------- west wing, lower
    hall(-20, -2, -8, 3.5, 0, 224)
    for x in (-18.5, -15, -11.5):
        piece(x - .5, -.2, x + .5, 1.6, 0, 224, 170, FLOOR, LITE, WALL)
    late(g.gap, 'v', -8, -1.7, 4.9, 0, 224, 140, FLOOR, CEIL, WALL)
    store('h', -11.6, -2, 2.5, 1, 'SQFANN')
    store('h', -19.4, -2, 2.5, 1, 'SQHONY')
    store('h', -11.4, 3.5, 2.5, -1, 'SQSCAR')
    g.room(-17, -6.5, -12, -2, 0, 176, 104, 'LOCARP', CEIL, WALL)
    late(g.shutter, 'h', -15.6, -2, 2.5, 71, 'SQSCA2', floor=FLOOR, ceil=LITE, jamb=WALL)
    # Houlihan's.
    g.room(-19, 3.5, -10, 9, 0, 176, 132, 'WFWOOD', 'WFCEIL', 'PKPANEL')
    SKIN.front(g, 'h', -18, 3.5, 5, -1, 'SQHOUL', 224, FLOOR, CEIL, 150, lit=200)
    late(g.gap, 'h', -16.3, 3.5, 1.6, 0, 136, 190, 'WFWOOD', LITE, 'SQHOUL')
    g.block(-18.2, 7.2, -11.6, 7.7, 44, 176, 176, 'WFOAK', 'WFCEIL', 'WFOAK')
    g.block(-17.6, 8.5, -12.2, 8.90625, 96, 176, 196, 'WFOAK', 'WFCEIL', 'WFCASE')
    for x in (-18.4, -13.2, -11.2):
        g.block(x, 4.2, x + .8, 5.4, 34, 176, 150, 'WFOAK', 'WFCEIL', 'WFOAK')
    # Round One.
    g.room(-37, -9, -20, 10, 0, 240, 152, 'SQCARP', TRUSS, 'SQPLET')
    SKIN.front(g, 'v', -20, -2, 5.5, 1, 'SQROND', 224, FLOOR, CEIL, 150, lit=226)
    late(g.gap, 'v', -20, -.2, 2, 0, 136, 200, 'SQCARP', LITE, 'SQROND')
    for y in range(-8, 4, 2):
        g.block(-35.6, y, -28.4, y + 1.6, 0, 240, 176, 'PKLANE', TRUSS, TRIM)
        g.block(-35.6, y + 1.6, -28.4, y + 2, -8, 240, 130, TRIM, TRUSS, TRIM)
    g.block(-36.90625, -8.90625, -35.6, 4, 128, 240, 190, TRIM, TRUSS, 'PKPINS')
    g.block(-28.4, -8.4, -27.9, 4.4, 0, 240, 200, 'WFWOOD', LITE, TRIM)
    for row, y in enumerate((5.4, 7.6)):
        for i in range(7):
            x = -35.6 + i * 1.15
            g.units(round(x * 128), round(-y * 128) - 62, round(x * 128) + 64, round(-y * 128), 96, 240, 226, 'WFBRASS', TRUSS, 'WMCAB%d' % ((i + row) % 3))
    g.block(-24.6, -8.2, -20.4, -7.6, 42, 240, 200, 'LODECK', TRUSS, 'LOCAB')
    g.block(-24.6, -8.90625, -20.09375, -8.55, 110, 240, 200, 'LODECK', TRUSS, 'SVTOYS')
    g.put(-22.5, -7.72, 5)
    late(g.plaque, 'v', -20, 4.4, 2, -1, 'WMARCADE', 76, 64, 'SQPLET', 230)
    g.room(-28, 10, -23, 14, 0, 176, 190, 'SQCARP', TRUSS, 'SQPLET', special=1024)
    late(g.secret_door, 'h', -26, 10, 1, 'SQHNTC', 'SQPLET', h=0, floor='SQCARP', ceil=LITE)
    g.put(-25.5, 12.6, ARCADE, 270)
    g.put(-25.5, 8.6, RETURN, 90, id=1420)

    # ----------------------------------------------------- east wing, upper
    hall(11, -4, 26, 2, UP, 384)
    for x in (13, 17.5, 22):
        piece(x, -1.9, x + 1.6, -.1, UP, 384, 176, FLOOR, LITE, WALL)
    late(g.gap, 'v', 11, -3.6, 5.2, UP, 384, 140, FLOOR, CEIL, WALL)
    for x, y, s, tex in ((12, -4, 1, 'SQPANT'), (22.6, -4, 1, 'SQGIFT'), (12, 2, -1, 'SQHONY'), (22.6, 2, -1, 'SQFANN')):
        store('h', x, y, 2.5, s, tex, UP)
    g.room(15, -10, 22, -4, UP, 336, 150, 'LOCARP', CEIL, WALL)              # Record Town
    late(g.gap, 'h', 17, -4, 3, UP, 320, 190, FLOOR, LITE, WALL)
    for x in (15.8, 17.6, 19.4):
        g.block(x, -8.8, x + .7, -5.6, UP + 48, 336, 170, 'LOWOOD', CEIL, 'SQRECS')
    g.block(15.09375, -9.90625, 21.90625, -9.5, UP + 112, 336, 170, 'LOWOOD', CEIL, 'SQRECS')
    g.room(16, 2, 21.5, 6.5, UP, 336, 104, 'LOCARP', CEIL, WALL)
    late(g.shutter, 'h', 17.4, 2, 2.5, 73, 'SQSCA2', h=UP, floor=FLOOR, ceil=LITE, jamb=WALL)
    # Montgomery Ward, stripped to the columns.
    g.room(26, -10, 41, 8, UP, 352, 132, 'LOCARP', CEIL, WALL)
    SKIN.front(g, 'v', 26, -4, 6, -1, 'SQWARD', 384, FLOOR, CEIL, 150, base=UP, lit=190)
    late(g.gap, 'v', 26, -2.4, 2.8, UP, UP + 144, 170, FLOOR, LITE, 'SQWARD')
    for x in (30, 36):
        for y in (-6, 3.4):
            g.block(x, y, x + .8, y + .8, 352, 352, 120, TRIM, TRIM, WALL)
    g.block(27, -2.6, 40.8, .6, UP, 352, 124, 'LOMARB', CEIL, TRIM)
    for x in (31, 35):
        g.block(x, -1.5, x + 2.2, -.5, UP, 352, 186, 'LOMARB', LITE, TRIM)
    for x, y in ((28, -8.4), (32, -8.4), (28, 5.4), (32.4, 5.4), (37.6, -7.8)):
        g.block(x, y, x + 2, y + .7, UP + 52, 352, 110, 'LODECK', CEIL, 'WFSHELF')
    g.block(37, -1.5, 38.6, -.5, UP + 40, 352, 200, 'WFGOLD', LITE, 'LOCAB')
    g.put(37.1, -1, 13)
    for y, tag, n in ((-10, 76, -14.5), (8, 77, 12)):
        g.room(31, min(y, n), 37, max(y, n), UP, 336, 100, 'LMCONC', TRUSS, 'IPSHOP')
        late(g.shutter, 'h', 33, y, 2.2, tag, 'LMSHUT', h=UP, floor='LMCONC', ceil=LITE, jamb=WALL)
    g.room(41, 3, 44.5, 6.4, UP, 320, 180, 'LOCARP', LITE, WALL, special=1024)
    late(g.secret_door, 'v', 41, 4, 1, 'SQHNTB', WALL, h=UP, floor='LOCARP', ceil=LITE)

    # ------------------------------------------------------------ theaters
    g.room(0, -16, 11, -10, UP, 368, 150, 'SQCARP', CEIL, 'SQPLET', id=DARKLY)
    SKIN.front(g, 'h', 2.5, -10, 5, 1, 'SQPLIT', 480, FLOOR, TRUSS, 170, base=UP, lit=226)
    late(g.gap, 'h', 3.8, -10, 2.4, UP, UP + 136, 200, 'SQCARP', LITE, 'SQPLIT')
    g.block(1, -14.6, 1.7, -11.4, UP + 42, 368, 190, 'LODECK', LITE, 'LOCAB')
    late(g.plaque, 'v', 11, -14.6, 2.4, -1, 'SQSCR0', UP + 40, 112, 'SQPLET', 220)
    g.room(0, -30, 11, -16, 88, 416, 122, 'SQCARP', TRUSS, 'SQPLET')
    for k in range(9):
        y = -16.09375 if k == 0 else -17.2 - (k - 1) * .95
        g.block(.09375, -17.2 - k * .95, 10.90625, y, UP - 8 * k, 416, 122, 'SQCARP', TRUSS, 'SQPLET')
        if k:
            for x0, x1 in ((1.3, 4.6), (6.4, 9.7)):
                g.block(x0, y - .62, x1, y - .3, UP - 8 * k + 30, 416, 124, 'LXVELV', TRUSS, 'SQSEAT')
    late(door, 'h', 4.85, -16, 1.3, 'SQRDOR', 'SQPLET', 129, z=UP, floor='SQCARP')
    late(g.plaque, 'h', 2.4, -30, 5, 1, 'SQSCR0', 124, 272, 'SQPLET', 220)
    g.room(-5, -29.4, 0, -25.6, 88, 240, 96, 'LMCONC', TRUSS, 'IPSHOP')
    g.room(11, -29.4, 16, -25.6, 88, 240, 96, 'LMCONC', TRUSS, 'IPSHOP')
    late(g.shutter, 'v', 0, -28.6, 2.2, 74, 'SQDOOR', h=88, floor='LMCONC', ceil=LITE, jamb='SQPLET')
    late(g.shutter, 'v', 11, -28.6, 2.2, 75, 'SQDOOR', h=88, floor='LMCONC', ceil=LITE, jamb='SQPLET')
    g.room(7.75, -36, 12.5, -30, 88, 264, 160, 'LMCONC', TRUSS, 'IPSHOP')
    late(g.shutter, 'h', 8.6, -30, 1.6, 70, 'SQDOOR', h=88, floor='LMCONC', ceil=LITE, jamb='SQPLET')
    late(g.plaque, 'h', 8.6, -36, 1.4, 1, 'SQEXIT', 92, 132, 'IPSTEL', 250, 'LMCONC', LITE, 243)

    for call, args, kw in late_calls:
        call(*args, **kw)
    # A kiosk where the south hall meets the court.
    g.block(-2.9, 7.6, -2.1, 8.4, 128, 256, 190, 'LOWOOD', CEIL, 'SQDIRC')

    # --------------------------------------------------------------- cast
    # Behind shutters. The theater's audience carries tid 880.
    for x, y, what in ((-16, -5, BRO), (-14.5, -5.4, COP), (-13, -5, RACER), (-14, -4, LEAD),
                       (5, 16, BRO), (6.4, 15.4, SMOKE), (6.6, 17.4, WINE), (5, 17.4, COP),
                       (17, 5, BRO), (18.6, 5.4, KNIGHT), (20.4, 4.8, RACER),
                       (32.4, -13, COP), (34, -12.8, KNIGHT), (35.6, -13, BRO), (32.4, 11, LEAD), (34, 11, RACER), (35.6, 11, BRO)):
        g.put(x, y, what)
    for x, y, what in ((-1.4, -28, KNIGHT), (-3, -27, LEAD), (-3.6, -28.6, RACER), (12.4, -28, KNIGHT), (14, -27, COP), (14.6, -28.6, BRO)):
        g.put(x, y, what, id=880)
    cast(g, (0, 26, 1), (-1.4, 25.8, SHELL), (1.4, 25.8, ARMOR), (0, 22.6, 2001), (-8, 26.4, MED), (9, 26.6, AMMO),
         (-6, 22.6, BRO), (7.4, 22, BRO), (0, 15, CART), (-1.4, 11.6, BRO), (2.4, 9, WINE),
         (4.4, 12.4, SHELL), (9.2, 12.4, MED), (7, 10, LEAD), (7, 11.5, CAKE), (9.4, 8.6, AMMO), (4.2, 18, 2002), (7.4, 18, SHELL), (7.4, 15, MED),
         # court and balcony
         (-6.4, 3.4, BRO), (4.6, -.6, COP), (1, -5.6, LEAD), (-3.2, 5.4, SMOKE), (6.4, -4.4, 2046), (-7.4, 6.4, SHELL), (7.4, 2, MED), (-7.2, 1.6, AMMO), (2.4, -6.6, SHELL), (-5.1, -5, CAKE),
         (9.6, -3, BRO), (9.8, -8.6, COP), (1, -8.8, BRO), (9.8, 1.6, WINE), (-1.6, -9.2, SHELL), (10.2, 6.2, MED), (-1.6, -8, AMMO), (7.6, -9.2, ARMOR),
         # west wing
         (-12, .8, COP), (-17.4, 2.4, BRO), (-9.4, -1.2, SHELL), (-19, -1.2, MED), (-12.6, -6, AMMO), (-16.4, -6, 2046), (-16.4, -3, SHELL),
         (-15.4, 8.1, WINE), (-11, 5.8, BRO), (-18.2, 6.4, SHELL), (-10.6, 8.4, 2003), (-14, 7.45, CAKE), (-12.4, 7.45, CAKE), (-10.6, 4.2, MED),
         (-26, -4, BRO), (-24.4, 3, LEAD), (-27, 6, COP), (-31, -5, RACER), (-33, 6.6, SMOKE), (-22, -5.8, BRO), (-32, 1, KNIGHT), (-21, 9.2, SHELL), (-36.2, 9.2, MED), (-21, -4, AMMO), (-36.2, 4.8, SHELL), (-24, -8.38, CAKE), (-24.4, 8.6, 2047),
         (-27.4, 13.2, SHELL), (-23.6, 13.2, 2013),
         # office
         (-7.6, 12, LEAD), (-12, 10.6, COP), (-10, 14.4, SMOKE), (-9.7, 10.2, SHELL), (-14, 10.2, MED), (-4.4, 12.2, AMMO), (-14, 12.7, 2046),
         # east wing
         (14.6, 1, BRO), (19, -2.6, COP), (24.6, -2.8, RACER), (24.8, 1.2, SHELL), (16.6, -4.9, LEAD), (21, -7, BRO), (18.9, -8, WINE), (15.4, -5, SHELL), (21.4, -9, MED), (18.9, -6.2, AMMO), (21.4, -4.8, 2046), (16.4, 6, SHELL), (21, 6, MED),
         # Ward
         (29, -4, COP), (34, 1.6, BRO), (34.4, -4, KNIGHT), (39.6, 3, LEAD), (39.4, -6, BRO), (29, 3.4, RACER), (30, 7.2, SMOKE), (27, 7, SHELL), (27, -9.2, MED), (40, -9.2, AMMO), (40, 7.2, SHELL), (39.8, 1.4, PRICEGUN), (34, 4.6, ARMOR), (34, -7, 2046), (31.8, -14, SHELL), (36.4, -14, MED), (31.8, 11.6, AMMO), (36.4, 11.6, 2047),
         (43.6, 3.8, 2013), (43.6, 5.6, 83),
         # theater
         (2.6, -13, WINE), (9, -12, COP), (8, -15, BRO), (10.4, -15.4, SHELL), (.6, -10.6, MED), (.6, -15.4, AMMO), (1.35, -12.4, CAKE), (1.35, -13.6, CAKE), (10.4, -10.6, ARMOR),
         (.7, -21, BRO), (10.3, -23, LEAD), (5.5, -25, COP), (5.5, -28.6, KNIGHT), (.6, -17, SHELL), (10.4, -17, SHELL), (.6, -26.6, MED), (10.4, -26.8, AMMO), (1, -29.4, 2046), (8, -29.4, SHELL), (5.5, -27.4, MED),
         (11.6, -31, MED), (8.4, -31, SHELL))
