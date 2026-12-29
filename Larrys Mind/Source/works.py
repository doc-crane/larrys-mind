"""MAP12, Second Shift: the pinball factory in Elk Grove's industrial park.

Drawn on the gridkit grid (128 units a square, y grows south). The yard and
its rail spur wrap around the south and west of the building.

Route: truck yard, boxcar on the spur (blue badge, taking it opens the engine
shed, 75), lobby, blue door to the assembly floor, cabinet shop, warehouse.
The red badge at the far docks opens three trailers (71 to 73) and a shortcut
back to the floor (74). The red door leads to the prototype: a pinball table
twenty squares long with its ball already running. Three bumpers must be
knocked out. The first two open closets (76, 77), the third the exit (70).
"""
from secret import gold_room

LITE, SKY, TRIM, DARK = 'LOLITE', 'F_SKY1', 'IPSTEL', 'ROTRUSS'
TRUSS, CONC, EAVE, TOP, HALL = 'ROTRUSS', 'LMCONC', 280, 512, 512
BUMPER, WAGON, SEMI, FORK, PINOAK = 12210, 12121, 12027, 12131, 12021

FACES = {'IPFRNT': (384, 160), 'IPDOKA': (192, 176), 'IPDOKB': (192, 176), 'IPPARK': (768, 128), 'IPSIGN': (256, 96),
         'IPRAIL': (256, 112), 'IPDOOR': (128, 128), 'IPBINS': (256, 128), 'IPWOOD': (256, 128), 'IPRACK': (256, 240),
         'IPCRTN': (64, 64), 'IPLINE': (128, 48), 'IPCABF': (64, 48), 'IPCABS': (128, 48), 'IPBACK': (64, 64),
         'IPTIME': (128, 128), 'IPBLUE': (128, 128), 'IPREDD': (128, 128), 'IPHNTA': (128, 128), 'IPHNTB': (128, 128),
         'IPHNTC': (128, 128), 'IPPHON': (128, 128), 'IPGLAS': (512, 224), 'IPSIDE': (128, 128), 'IPFLIP': (128, 32),
         'IPEXIT': (128, 128)}
RUNS = {'IPPARK', 'IPRACK', 'IPLINE', 'IPCRTN'}
SCENES = {'IPPARK', 'IPRACK', 'IPCRTN'}               # keep the picture's own shape
GLOW = {'IPFRNT': 226, 'IPPARK': 206, 'IPGLAS': 250, 'IPBACK': 236, 'IPDOOR': 226, 'IPSIGN': 222, 'IPEXIT': 240}


def fit_faces(side, here, there, length):
    parts = {'mid': ('texturemiddle', here['heightceiling'] - here['heightfloor'])}
    if there is not None:
        parts = {'bottom': ('texturebottom', there['heightfloor'] - here['heightfloor']),
                 'top': ('texturetop', here['heightceiling'] - there['heightceiling'])}
    for part, (key, rise) in parts.items():
        name = side.get(key)
        # A game is one sector: its short ends get the coin door, its long
        # sides the side art. The backbox is only a picture from the front.
        if name == 'IPCABF' and length > 90:
            name = 'IPCABS'
        if name == 'IPBACK' and (length < 40 or rise > 80):
            name = TRIM
        if name == 'IPRAIL' and (length < 230 or here['heightfloor'] == 40):
            name = 'IPCARE'
        if name != side.get(key):
            side[key] = name
        if name in GLOW and rise > 0:
            side.update(light=GLOW[name], lightabsolute=True)
        if name not in FACES or rise <= 0 or not length:
            continue
        width, height = FACES[name]
        if name in RUNS:
            tall = 240 if name == 'IPRACK' else 48 if name == 'IPCRTN' else rise
            side['scaley_' + part] = round(height / tall, 6)
            if name in SCENES:
                side['scalex_' + part] = round(height / tall, 6)
            continue
        side['scalex_' + part] = round(width * max(1, round(length / width * height / rise)) / length, 6)
        side['scaley_' + part] = round(height / rise, 6)
        side['offsetx_' + part] = -side.get('offsetx', 0)


def works(g):
    from home import (finish, cast, COP, CART, BRO, KNIGHT, NAIL, LEAD, SMOKE, RACER, WINE,
                      MED, SHELL, AMMO, ARMOR, CAKE, PALM)
    g.route = [(19, 38), (6, 33), (-11, 28), (-11, 14), (-11, 28), (19, 27), (19, 20), (21, 12), (21, 5), (13, 1.2), (6, 2),
               (3.2, 9), (-1, 14), (-6.6, 20), (11, 13), (22, 5), (22, -3), (22, -8), (22, -14), (29, -22)]
    kit = g.kit
    openings = []

    def late(call, *args, **kw):
        """Rooms lay their own solid walls, so openings wait for all of them."""
        openings.append((call, args, kw))

    def picture(o, x, y, n, side, tex, z, hgt, light=214, frame=TRIM, special=0):
        g.plaque(o, x, y, n, side, tex, z, hgt, frame, light, CONC, LITE, special)

    def set_door(o, x, y, n, tex, key=0, z=0, hgt=136, wall='IPSHOP', shut=0, floor=CONC):
        """A door hung in the middle of its wall, with the wall going on above."""
        if shut:
            g.shutter(o, x, y, n, shut, tex, h=z, light=200, floor=floor, ceil=LITE, jamb=wall)
        else:
            g.door(o, x, y, n, tex, key, h=z, light=214, floor=floor, ceil=LITE, jamb=wall)
        X, Y, W = x * 128, -y * 128, n * 128
        for a, b in ((-12, -4), (4, 12)):
            r = (X, Y + a, X + W, Y + b) if o == 'h' else (X + a, Y - W, X + b, Y)
            g.units(*map(round, r), z, z + hgt, 206, floor, LITE, wall)

    def game(x, y, c, z=0, ceil=LITE, light=206):
        """A pinball machine on whole squares, so its playfield flat lines up."""
        g.block(x, y, x + .5, y + 1, z + 44, c, light, 'IPPLAY', ceil, 'IPCABF')
        g.block(x, y, x + .5, y + .22, z + 104, c, light, TRIM, ceil, 'IPBACK')

    # --------------------------------------------------------------- yard
    g.block(-17, 26.09375, 36, 41, 0, TOP, 166, 'ILROAD', SKY, 'IPWALL')
    g.block(-17, 3.09375, -8.09375, 41, 0, TOP, 166, 'ILROAD', SKY, 'IPWALL')
    g.block(-8.09375, 26.09375, 36, 27.4, 0, EAVE, 184, CONC, SKY, 'IPWALL')
    g.block(12.6, 27.4, 24.4, 28.2, 8, TOP, 184, CONC, SKY, 'ILCURB')
    g.block(12.6, 26.09375, 24.4, 27.4, 8, EAVE, 196, CONC, SKY, 'IPWALL')
    g.block(-9.4, 3.09375, -8.09375, 26.09375, 0, EAVE, 176, 'ILROAD', SKY, 'IPWALL')
    g.block(-17, 3.09375, -8.09375, 4.2, 0, 192, 176, 'ILROAD', SKY, 'IPWALL')
    g.block(-17, 40.2, 36, 41, 0, 160, 160, 'ILROAD', SKY, 'IPPARK')
    g.block(35.2, 26.09375, 36, 41, 0, 160, 160, 'ILROAD', SKY, 'IPPARK')
    g.block(-17, 3.09375, -16.2, 41, 0, 160, 160, 'ILROAD', SKY, 'IPPARK')
    for x in (-7.6, -5, -2.4, .2, 2.8, 5.4):            # truck lanes
        g.block(x - .04, 28.4, x + .04, 33, 0, TOP, 178, 'ILYELLOW', SKY, TRIM)
    for x, t in ((-7.4, 'IPDOKA'), (-4.8, 'IPDOKB'), (-2.2, 'IPDOKA'), (.4, 'IPDOKB'), (3, 'IPDOKA'), (5.6, 'IPDOKB')):
        late(picture, 'h', x, 26, 2.18, 1, t, 0, 256, 206, 'IPWALL')
    late(picture, 'h', 17.6, 26, 5, 1, 'IPFRNT', 8, 266, 220, 'IPWALL')
    late(set_door, 'h', 15, 26, 1.4, 'IPDOOR', z=8, hgt=136, wall='IPWALL')
    # Monument sign on a planted island, and a stack of empties.
    g.block(25.4, 30.6, 31.4, 33.4, 8, TOP, 176, 'ILGRASS', SKY, 'ILCURB')
    g.block(26.6, 31.7, 30.2, 32.2, 150, TOP, 200, CONC, SKY, 'IPSIGN')
    g.block(8.4, 31.2, 10.4, 33.2, 72, TOP, 184, 'WFOAK', SKY, 'IPCRTN')
    g.block(9, 33.2, 10.4, 34.4, 40, TOP, 184, 'WFOAK', SKY, 'IPCRTN')
    # Rail spur, with the boxcar pushed up against the fence.
    g.block(-15.8, 3.09375, -12.6, 40.2, 0, TOP, 160, 'LMGRAVL', SKY, TRIM)
    g.block(-15.8, 3.09375, -12.6, 4.2, 0, 192, 160, 'LMGRAVL', SKY, 'IPWALL')
    for x in (-15.06, -13.42):
        g.block(x, 4.2, x + .08, 40.2, 5, TOP, 188, TRIM, SKY, TRIM)
    g.block(-15.7, 10, -12.7, 18, 160, 161, 170, TRIM, SKY, 'IPRAIL')
    g.block(-15.6, 10.1, -12.8, 17.9, 40, 152, 168, 'WFWOOD', 'WFCEIL', 'WFOAK')
    g.block(-12.8, 13.1, -12.7, 15.1, 40, 160, 190, 'WFWOOD', SKY, 'IPCARE')
    for k in range(2):
        g.block(-12.7 + k * .7, 13, -12 + k * .7, 15.2, 28 - 14 * k, TOP, 190, 'WFWOOD', SKY, 'WFOAK')
    g.block(-15.6, 10.1, -14.2, 11.3, 88, 152, 170, 'WFOAK', 'WFCEIL', 'IPCRTN')
    g.block(-15.6, 16.6, -13.7, 17.9, 88, 152, 170, 'WFOAK', 'WFCEIL', 'IPCRTN')
    g.put(-15, 14.1, 5)
    # Engine shed at the end of the track.
    g.room(-15.8, -1.4, -9.6, 3, 0, 176, 120, CONC, TRUSS, 'IPWALL')
    late(set_door, 'h', -15.4, 3, 2.6, 'IPDOKB', shut=75, wall='IPWALL')
    late(set_door, 'h', -12.2, 3, 2, 'IPDOKA', shut=78, wall='IPWALL')

    # -------------------------------------------------------------- lobby
    g.room(14, 17, 25, 26, 8, 184, 204, 'WFTILE', 'WFCEIL', 'LOWOOD')
    g.block(14.6, 21.2, 17.6, 21.9, 52, 184, 220, 'ROGRAN', LITE, 'WFOAK')
    late(picture, 'v', 14, 22.6, 2.4, 1, 'IPTIME', 8, 170, 220, 'WFOAK')
    for y in (18, 21, 24):
        late(picture, 'v', 25, y - .6, 1.3, -1, 'IPBACK', 8, 166, 236, 'WFOAK')
    for x in (21, 22, 23):
        game(x, 22, 184, 8)
        game(x, 19, 184, 8)
    late(set_door, 'h', 18.9, 17, 1.4, 'IPBLUE', 130, z=8, wall='LOWOOD')

    # ----------------------------------------------------- assembly floor
    g.room(12, -4, 32, 17, 0, 288, 188, CONC, TRUSS, 'IPSHOP')
    g.block(18.4, 16.2, 20.8, 16.90625, 8, 288, 200, CONC, TRUSS, 'ILCURB')
    for x in (13.2, 21.6, 28.6):                         # walkway paint
        g.block(x, -3.8, x + .06, 16.2, 0, 288, 204, 'ILYELLOW', TRUSS, TRIM)
    for y in (2, 7, 12):
        for a, b in ((14.6, 20.6), (23, 27.6)):
            g.block(a, y - .1, b, y + 1.1, 26, 288, 226, 'OHBELT', LITE, 'IPLINE')
        for i, x in enumerate((15, 17, 19, 23, 25, 26)):
            if (i + y) % 4:
                game(x, y, 288, 26)
    for x, y in ((21.2, -1.4), (28.2, 5.2), (28.2, 10.2)):
        g.block(x, y, x + .4, y + .4, 288, 288, 190, TRIM, TRIM, TRIM)
    for y in (4, 9):
        late(picture, 'v', 12, y, 2.6, 1, 'IPBINS', 24, 166, 226)
    late(picture, 'h', 14, -4, 2.6, 1, 'IPBINS', 24, 166, 226)
    late(picture, 'h', 17.2, -4, 2.6, 1, 'IPBINS', 24, 166, 226)
    # Stairs up to the supervisor.
    for k in range(6):
        g.block(30.2, 4.6 - k * .8, 31.90625, 5.4 - k * .8, 16 * (k + 1), 288, 190, 'BWDECK', TRUSS, TRIM)
    g.block(30.2, -3.90625, 31.90625, .6, 96, 288, 196, 'BWDECK', TRUSS, TRIM)
    g.room(32, -4, 38, 2, 96, 232, 206, 'LOCARP', 'LOCEIL', 'LOWALL')
    late(g.gap, 'v', 32, -2, 1.5, 96, 220, 214, 'LOCARP', LITE, 'LOWALL')
    g.block(34, -2.6, 35.2, -.4, 134, 232, 220, 'LOWOOD', LITE, 'LOWOOD')
    for x in (32.6, 34.4, 36.2):
        late(picture, 'h', x, 2, 1.2, -1, 'LOCOPY', 96, 90, 206, 'LOWALL')
    g.room(38, -3.4, 41, .2, 96, 224, 220, 'LOCARP', 'LOCEIL', 'IPSHOP', special=1024)
    late(g.secret_door, 'v', 38, -2.2, 1.1, 'IPHNTC', 'LOWOOD', h=96, floor='LOCARP', ceil=LITE)
    late(picture, 'v', 41, -2.2, 1.1, -1, 'IPPHON', 96, 124, 248, TRIM, 244)
    # Burn-in: every finished game runs here for a night.
    g.room(32, 5, 41, 17, 0, 184, 160, 'LOCARP', TRUSS, 'IPSHOP')
    late(g.gap, 'v', 32, 9.6, 2.4, 0, 144, 210, CONC, LITE, TRIM)
    for y in (6, 9, 13):
        for x in (34, 35, 36, 38, 39):
            game(x, y, 184, 0, TRUSS, 196)

    # -------------------------------------------------------- cabinet shop
    g.room(-3, -4, 12, 8, 0, 208, 196, 'WFWOOD', TRUSS, 'IPSHOP')
    late(g.gap, 'v', 12, 0, 2.6, 0, 160, 214, CONC, LITE, TRIM)
    late(g.gap, 'h', 2, 8, 2.6, 0, 160, 214, CONC, LITE, TRIM)
    for x in (-2.4, 1, 7.4):
        late(picture, 'h', x, -4, 2.8, 1, 'IPWOOD', 12, 180, 224)
    late(picture, 'v', -3, 3.4, 2.8, 1, 'IPBINS', 12, 180, 224)
    late(picture, 'v', -3, -3.4, 2.8, 1, 'IPBINS', 12, 180, 224)
    for x, y in ((.4, .6), (5, .6)):                     # table saws
        g.block(x, y, x + 2.6, y + 1.8, 40, 208, 230, TRIM, LITE, 'IPLINE')
        g.block(x + 1.26, y + .5, x + 1.32, y + 1.2, 58, 208, 240, TRIM, LITE, TRIM)
    for x, y, h in ((9.4, 4.8, 64), (6.4, 5.4, 40), (-1.6, 5.6, 72)):
        g.block(x, y, x + 1.8, y + 1.2, h, 208, 208, 'WFOAK', TRUSS, 'WFOAK')
    late(g.secret_door, 'v', -3, -.35, 1, 'IPHNTA', TRIM, h=0, floor='WFWOOD', ceil=LITE)
    gx, gy = g.p(-6.1, .15)
    g.units(gx - 232, gy - 184, -3 * 128 - 12, gy + 184, 0, 0, 160, TRIM, TRIM, 'LMGOLDW')
    g.units(gx + 224, gy - 48, -3 * 128 - 12, gy + 48, 0, 128, 220, 'LMGOLDF', DARK, 'LMGOLDW')
    gold_room(kit.layer, kit.obj, gx, gy, 0, w=448, h=352, facing=0)

    # ----------------------------------------------------------- warehouse
    g.room(-8, 8, 12, 22.4, 0, 320, 142, CONC, TRUSS, 'IPSHOP')
    for x in (-5.4, -2.2, 1, 4.2):
        for a, b in ((10.4, 14.4), (15.9, 19.9)):
            g.block(x, a, x + 1.1, b, 240, 320, 160, TRIM, TRUSS, 'IPRACK')
    for x in (-3.6, -.4, 2.8, 6):
        g.block(x + .1, 10, x + .7, 20.4, 0, 320, 206, CONC, LITE, TRIM)
    for x, y, w, h in ((8.4, 9.6, 1.4, 96), (9.8, 9.6, 1, 48), (8.6, 17, 1.6, 48), (10.2, 17, 1.2, 96), (-7.6, 9.4, 1, 48), (8, 20.6, 1.2, 48)):
        g.block(x, y, x + w, y + 1.2, h, 320, 176, 'WFOAK', TRUSS, 'IPCRTN')
    g.put(9.4, 14.6, FORK, 200)
    g.put(-6.9, 20.6, 13)
    for i, x in enumerate((-7.4, -2.2, 3)):              # trailers backed up to the docks
        g.room(x, 22.4, x + 2.4, 25.6, 0, 136, 130, 'WFWOOD', TRIM, 'IPWALL')
        late(set_door, 'h', x + .1, 22.4, 2.18, 'IPDOKA' if i % 2 else 'IPDOKB', shut=71 + i, hgt=200)
    late(set_door, 'v', 12, 12.2, 2, 'IPDOKB', shut=74, hgt=170)
    g.room(-7.8, 4.6, -4, 8, 0, 144, 206, CONC, LITE, 'IPSHOP', special=1024)
    late(g.secret_door, 'h', -6.3, 8, 1.1, 'IPHNTB', TRIM, h=0, floor=CONC, ceil=LITE)

    # ----------------------------------------------------------- prototype
    g.room(12, -24, 32, -4, 0, HALL, 196, 'IPFELD', DARK, 'IPSIDE')
    late(set_door, 'h', 21.3, -4, 1.4, 'IPREDD', 129, wall='IPSIDE')

    def shape(points, h, light, floor, wall, c=HALL):
        kit.layer([g.p(x, y) for x, y in points], h, c, light, floor, DARK, wall)

    shape([(14.6, -21.6), (29.4, -21.6), (26, -10.6), (18, -10.6)], 0, 206, 'IPFLDB', TRIM)
    for x in range(16, 29, 2):                           # rollover lanes
        g.block(x - .06, -22, x + .06, -20.4, 56, HALL, 226, 'IPFLDY', DARK, 'IPFLIP')
        if x < 28:
            kit.layer(kit.octagon(*g.p(x + 1, -21.2), 34), 0, HALL, 250, 'IPFLDY', DARK, TRIM, lightcolor=0xffe28a)
    for x, y, c in ((22, -17.8, 0xff9a7a), (18.8, -15.2, 0xffd27a), (25.2, -15.2, 0x9affd0)):
        kit.layer(kit.octagon(*g.p(x, y), 104), 0, HALL, 236, 'WFTILE', DARK, TRIM)
        kit.layer(kit.octagon(*g.p(x, y), 88), 0, HALL, 250, 'IPFLDR', DARK, TRIM, lightcolor=c)
        g.put(x, y, BUMPER, 270, arg0={22: 0, 18.8: 1, 25.2: 2}[x])
    for s in (-1, 1):
        q = lambda x, y: (22 + s * x, y)
        shape([q(6.4, -13.4), q(4.9, -10.2), q(6.4, -11)][::s], 56, 236, 'IPFLDR', 'IPFLIP')
        shape([q(6.4, -9.6), q(6.1, -9.6), q(3.9, -8.3), q(3.9, -7.9)][::s], 40, 220, 'IPFLDY', 'IPFLIP')
        shape([q(3.7, -8.5), q(3.4, -7.9), q(1.5, -7), q(1.4, -7.3)][::s], 40, 246, 'WFTILE', 'IPFLIP')
        for k in range(3):
            shape([q(5.4 - k * .5, -14.6 - k), q(4.8 - k * .5, -14.2 - k), q(5 - k * .5, -15 - k)][::s], 0, 250, 'IPFLDY', TRIM)
    late(picture, 'h', 17.4, -24, 9.2, 1, 'IPGLAS', 0, 512, 250)
    finish(g, 30, -24, 'IPEXIT', 'IPDOKB')
    for x, tag in ((8, 76), (32, 77)):
        g.room(x, -17, x + 4, -11, 0, 160, 120, CONC, TRUSS, 'IPSHOP')
        late(set_door, 'v', 12 if x < 20 else 32, -15, 2, 'IPDOKB', shut=tag, wall='IPSIDE')

    for call, args, kw in openings:
        call(*args, **kw)

    # --------------------------------------------------------------- cast
    # Everyone behind a shutter waits awake; works.zs calls them out.
    for x, y, what in ((-14.6, 1.6, BRO), (-13.4, .6, RACER), (-11.6, 1.4, COP), (-10.6, .2, BRO), (-12.4, -.4, LEAD),
                       (-6.2, 24, KNIGHT), (-6.8, 25, BRO), (-1, 24, BRO), (-.6, 25, LEAD), (-1.6, 24.8, RACER), (4.2, 24, KNIGHT),
                       (10, -15.6, BRO), (9.4, -14, KNIGHT), (10.8, -12.4, LEAD), (9.4, -12, RACER), (34, -15.6, SMOKE), (34.6, -14, BRO), (33.4, -12.4, COP)):
        g.put(x, y, what)
    for x, y, k in ((33.4, 28.4, 1), (31, 28.4, 3), (28.4, 28.4, 0)):
        g.put(x, y, WAGON, 270, arg0=k)
    for x, y in ((-3.4, 36.2), (5.4, 36.2)):
        g.put(x, y, SEMI, 90)
    for x, y in ((25.9, 31.1), (30.9, 31), (26, 32.9)):
        g.put(x, y, PINOAK)
    cast(g, (20, 38.4, 1), (18.6, 38, SHELL), (21.4, 38, ARMOR), (17, 34, AMMO), (15.4, 38.6, 2001), (24.6, 38.4, MED),
         # yard and spur
         (5, 29, COP), (-3, 30, BRO), (9.6, 29.6, LEAD), (33, 36.4, BRO), (-6.8, 37.6, CART), (-10.6, 31, RACER), (4, 38.4, BRO),
         (-10.8, 20, BRO), (-10.4, 9, LEAD), (-14.2, 12.4, WINE), (-15, 7, 2002), (-13.4, 15.9, SHELL), (-10.4, 6, MED), (-11, 24, AMMO), (0, 38.4, SHELL), (34.4, 30, AMMO), (11.4, 38.4, 2035), (-7.2, 33.6, 2035),
         # lobby
         (16.2, 19, COP), (20.2, 24.4, BRO), (24.3, 20.6, SMOKE), (15.4, 24.8, SHELL), (24.4, 25.2, MED), (15.6, 21.5, CAKE), (17.4, 25.2, PALM),
         # assembly
         (22.2, 14.4, BRO), (14.2, 10.6, COP), (26.4, 10.4, LEAD), (22, 5, RACER), (25, 0, COP), (15.4, -1.4, BRO), (29.4, 1, CART), (24.6, 5.6, BRO),
         (31.2, -2.6, LEAD), (36.6, -1.4, SMOKE), (13, 15.8, SHELL), (31, 15.8, MED), (22.2, 9.6, AMMO), (30.8, 6.2, 2035), (13, -3, 2035), (27.6, -3, SHELL),
         (36.8, .8, 2003), (33, 1, SHELL), (37, -3.2, AMMO), (39.6, -2.9, 2046), (39.6, -.6, 2013),
         # burn-in
         (33.2, 7.6, RACER), (40.2, 12, BRO), (37.4, 15.6, WINE), (40, 7.8, COP), (33.2, 16, ARMOR), (40.2, 16, SHELL), (40.3, 5.8, MED), (37.3, 8.2, CAKE), (37.4, 11.6, 2047),
         # cabinet shop
         (9, 3.4, COP), (-1.6, 2.8, BRO), (4, 4.2, LEAD), (4, -2.6, RACER), (11, -3, KNIGHT), (-2, 7, SMOKE), (2, .2, NAIL), (10.8, 7, AMMO), (4.2, -1.4, AMMO), (-2.2, -2.8, MED), (8.8, -1.4, SHELL),
         # warehouse
         (7, 12, BRO), (7.2, 18.4, CART), (.2, 21.2, COP), (-3.4, 13.4, RACER), (-6.6, 12, BRO), (-.6, 17, LEAD), (2.6, 11.4, WINE), (11, 11, KNIGHT), (-6.8, 17, COP), (2.6, 18.6, SMOKE),
         (11, 21.6, MED), (-7.2, 14.6, SHELL), (5.8, 15.2, AMMO), (-3.8, 21.6, SHELL), (6.8, 21.4, 2035), (-1.2, 9.2, 2035), (-7.2, 21.8, MED), (10.8, 8.8, 2046),
         (-5.4, 5.6, 2013), (-7, 5.6, 2046), (-7, 7.2, SHELL),
         # prototype
         (13.4, -5.2, MED), (30.6, -5.2, MED), (24.8, -5, SHELL), (19.2, -5, AMMO), (13, -22.8, SHELL), (13, -17.8, 2046), (31, -17.6, 2046), (22, -11.6, 2003), (14.8, -22.8, MED), (26.8, -22.9, SHELL), (22, -13.6, ARMOR),
         (17, -19, RACER), (27, -19, BRO), (22, -20, LEAD), (15.4, -16, BRO), (28.8, -14.6, WINE))
