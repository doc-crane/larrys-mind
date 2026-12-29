"""MAP22, Channel 3: the video store on the other side of the arcade cabinet.

Drawn on the gridkit grid (128 units a square, y grows south). A strip mall
lot, the rental store, then two soundstages reached through the big television
and the stockroom. The stages are painted sets under lighting trusses.

Route: lot, store, follow the tape (sector ids 140 to 161) through the big TV
to the western street. The blue key is in the saloon and taking it opens the
lockup (72). The key opens the stockroom, which leads to the graveyard, the
haunted house, the crypt and the birthday party. Tape again (162 to 175) up to
the gold remote. Grabbing it opens two closets (71, 73) and the exit (70).
"""
from secret import gold_room

LITE, SKY, TRIM, DARK = 'LOLITE', 'F_SKY1', 'RMPIPE', 'LMVELV'
TRUSS, CARP, EAVE, TOP, STAGE, HILL = 'ROTRUSS', 'OHCARP', 296, 512, 352, 64

FACES = {'CVFRNA': (384, 160), 'CVFRNB': (384, 160), 'CVLAUN': (256, 160), 'CVDONT': (256, 160), 'CVAWN': (256, 48),
         'CVDOOR': (128, 128), 'CVTVST': (256, 56), 'CVMESA': (512, 176), 'CVMOON': (512, 176), 'CVSALN': (192, 176),
         'CVBANK': (192, 176), 'CVJAIL': (192, 176), 'CVDRYG': (192, 176), 'CVHOTL': (192, 176), 'CVPLNK': (128, 128), 'CVFLAT': (128, 128),
         'CVBATW': (128, 128), 'CVBARS': (128, 128), 'CVHAUN': (384, 176), 'CVHALL': (128, 128), 'CVSTON': (128, 128),
         'CVTMBA': (64, 64), 'CVTMBB': (64, 64), 'CVTMBC': (64, 64), 'CVHDOR': (128, 128), 'CVBLUE': (128, 128),
         'CVSTOK': (256, 128), 'CVHINT': (128, 128), 'CVSLAB': (128, 128), 'CVCNTR': (256, 48), 'CVWALL': (128, 128),
         'HCSTORE': (712, 208), 'HCTVW': (712, 208), 'HCVHS': (422, 83), 'HCCRT': (304, 64), 'HMSTRT': (768, 128)}
RUNS = {'CVMESA', 'CVMOON', 'HMSTRT', 'CVPLNK', 'CVHALL', 'CVSTON', 'CVWALL', 'HCTVW'}
SCENES = {'CVMESA', 'CVMOON', 'HMSTRT', 'HCTVW'}       # keep the picture's own shape
GLOW = {'CVFRNA': 226, 'CVFRNB': 226, 'CVLAUN': 220, 'CVDONT': 220, 'CVAWN': 236, 'CVTVST': 226, 'CVMESA': 212,
        'CVMOON': 196, 'HMSTRT': 180, 'HCCRT': 240, 'CVDOOR': 226, 'CVSTAT': 240}
# What the wall above or below an opening is made of.
PLAIN = {'CVMESA': 'CVPLNK', 'CVMOON': 'CVPLNK', 'HCSTORE': 'RMPIPE', 'HCTVW': 'RMPIPE', 'CVHALL': 'WFOAK'}


def fit_faces(side, here, there, length):
    parts = {'mid': ('texturemiddle', here['heightceiling'] - here['heightfloor'])}
    if there is not None:
        parts = {'bottom': ('texturebottom', there['heightfloor'] - here['heightfloor']),
                 'top': ('texturetop', here['heightceiling'] - there['heightceiling'])}
    for part, (key, rise) in parts.items():
        name = side.get(key)
        if part == 'top':
            name = PLAIN.get(name, name)
        elif part == 'mid':
            name = {'CVTVST': 'CVSTAT', 'CVAWN': 'CVWALL'}.get(name, name)
        if name != side.get(key):
            side[key] = name
        if name in GLOW and rise > 0:
            side.update(light=GLOW[name], lightabsolute=True)
        if name not in FACES or rise <= 0 or not length:
            continue
        if name in ('HCVHS', 'HCCRT', 'CVCNTR') and length < 110:
            side[key] = {'HCVHS': 'WFOAK', 'HCCRT': 'HCBACK', 'CVCNTR': 'CVCNTR'}[name]
            if name != 'CVCNTR':
                continue
        width, height = FACES[name]
        if name in RUNS:
            if part == 'mid':
                side['scaley_mid'] = round(height / rise, 6)
                if name in SCENES:
                    side['scalex_mid'] = round(height / rise, 6)
            continue
        side['scalex_' + part] = round(width * max(1, round(length / width * height / rise)) / length, 6)
        side['scaley_' + part] = round(height / rise, 6)
        side['offsetx_' + part] = -side.get('offsetx', 0)


def video(g):
    from home import (panel, finish, cast, TARGET, COP, CART, BRO, KNIGHT, LEAD, SMOKE, RACER, WINE,
                      MED, SHELL, AMMO, ARMOR, CAKE, PALM)
    g.route = [(13, 42), (13, 35), (13, 32.5), (7, 28), (7, 20), (7, 14), (4, 9), (4, 4), (4, 9), (7, 20), (16, 21.6), (19.5, 21.4),
               (21, 15), (21, 11), (27.6, 3), (27.6, -2), (22, -4), (14, -4), (5, -5)]
    kit = g.kit

    def picture(o, x, y, n, side, tex, z, hgt, light=214, frame='RMPIPE'):
        g.plaque(o, x, y, n, side, tex, z, hgt, frame, light, 'WFWOOD', LITE)

    def set_door(o, x, y, n, tex, key=0, z=0, hgt=136, wall='CVPLNK', shut=0, floor='WFWOOD'):
        """A door hung in the middle of its wall, so the tall stage walls
        carry on above it."""
        if shut:
            g.shutter(o, x, y, n, shut, tex, h=z, light=200, floor=floor, ceil=LITE)
        else:
            g.door(o, x, y, n, tex, key, h=z, light=214, floor=floor, ceil=LITE, jamb=wall)
        X, Y, W = x * 128, -y * 128, n * 128
        for a, b in ((-12, -4), (4, 12)):
            r = (X, Y + a, X + W, Y + b) if o == 'h' else (X + a, Y - W, X + b, Y)
            g.units(*map(round, r), z, z + hgt, 206, floor, LITE, wall)

    # A room lays its own solid walls, so everything set into a wall waits
    # until all the rooms are down.
    openings = []

    def late(call, *args, **kw):
        openings.append((call, args, kw))

    # ---------------------------------------------------------------- lot
    g.block(-6, 34.09375, 32, 44, 0, TOP, 164, 'ILROAD', SKY, 'CVWALL')
    g.block(-6, 34.09375, 32, 36, 8, TOP, 178, 'LMCONC', SKY, 'ILCURB')
    g.block(-6, 34.09375, 32, 35.9, 8, EAVE, 188, 'LMCONC', SKY, 'CVWALL')
    for a, b in ((-6, -5.4), (31.4, 32)):
        g.block(a, 34.09375, b, 44, 0, 152, 150, 'LMCONC', SKY, 'CVWALL')
    g.block(-6, 43.2, 32, 44, 0, 192, 160, 'LMCONC', SKY, 'HMSTRT')
    for x in range(-4, 31, 3):
        g.block(x, 37.4, x + .08, 39.6, 0, TOP, 184, 'ILWHITE', SKY, TRIM)
    for x, k in ((-2.5, 1), (6.5, 2), (18.5, 0), (24.5, 3)):
        g.put(x, 38.4, 12121, 270, arg0=k)
    for x, n, t in ((-4.8, 4, 'CVLAUN'), (4.2, 5.4, 'CVFRNA'), (16.6, 5.4, 'CVFRNB'), (26.8, 4, 'CVDONT')):
        late(picture, 'h', x, 34, n, 1, t, 8, 280, 220, 'CVWALL')

    # -------------------------------------------------------------- store
    g.room(2, 20, 24, 34, 0, 224, 184, CARP, 'ROCEIL', 'HCSTORE')
    g.block(11.2, 34.09375, 15, 35.2, 8, 200, 224, 'LMCONC', LITE, 'CVAWN')
    late(set_door, 'h', 12.4, 34, 1.4, 'CVDOOR', z=0, hgt=152, wall='CVWALL', floor='LMCONC')
    for x in (3, 9.6):
        g.block(x, 23.4, x + 1, 30, 84, 224, 176, 'WFOAK', 'ROCEIL', 'HCVHS')
    for x in (13.4, 16.6):
        g.block(x, 23.4, x + 1, 28, 84, 224, 176, 'WFOAK', 'ROCEIL', 'HCVHS')
    # Checkout island, with the counter flap on its west side.
    g.block(17, 30, 23, 30.6, 44, 224, 214, 'ROGRAN', LITE, 'CVCNTR')
    g.block(17, 32.6, 23, 33.2, 44, 224, 214, 'ROGRAN', LITE, 'CVCNTR')
    g.block(22.4, 30, 23, 33.2, 44, 224, 214, 'ROGRAN', LITE, 'CVCNTR')
    # Monitors hung over the aisles.
    for x in (4.9, 11.4, 18.4):
        g.block(x, 25.8, x + 2, 26.4, 0, 148, 184, CARP, TRIM, 'HCCRT')
    for y in (21.4, 29.4):
        late(picture, 'v', 24, y, 3.4, -1, 'LM22B', 8, 208, 232)
    late(picture, 'v', 2, 29.6, 3.4, 1, 'LM22B', 8, 208, 232)
    # The tape: in the door, west along the front, then up the aisle.
    tape = [(12.9, 33 - k * .8, .3, .8) for k in range(2)] + [(12.1 - k * .8, 31.4, .8, .3) for k in range(7)]
    tape += [(7.0, 30.9 - k * .84, .3, .84) for k in range(13)]
    for i, (x, y, w, h) in enumerate(tape):
        g.block(x, y, x + w, y + h, 0, 224, 160, 'HCTAPE', 'ROCEIL', TRIM, id=140 + i)
    # The walk-in television.
    g.room(5.4, 18, 8.8, 20, 0, 176, 236, 'HCTAPE', LITE, 'CVSTAT')
    late(g.gap, 'h', 5.6, 20, 3, 0, 160, 236, 'HCTAPE', LITE, 'CVTVST')
    late(g.gap, 'h', 5.6, 18, 3, 0, 160, 236, 'HCTAPE', LITE, 'CVSTAT')
    # Gold room, behind the tape nobody ever returned.
    late(g.secret_door, 'v', 2, 25.2, 1, 'CVHINT', 'LOWOOD', h=0, floor=CARP, ceil=LITE)
    gx, gy = g.p(-1, 25.7)
    g.units(gx - 232, gy - 184, 2 * 128 - 12, gy + 184, 0, 0, 160, TRIM, TRIM, 'LMGOLDW')
    g.units(gx + 224, gy - 48, 2 * 128 - 12, gy + 48, 0, 128, 220, 'LMGOLDF', DARK, 'LMGOLDW')
    gold_room(kit.layer, kit.obj, gx, gy, 0, w=448, h=352, facing=0)

    # --------------------------------------------------- stage one: western
    g.room(-8, 7, 12, 18, 0, STAGE, 206, 'CVDIRT', TRUSS, 'CVMESA')
    for x in (-5, 2.4, 9):
        g.block(x - .8, 10, x + .8, 15, 0, STAGE, 232, 'CVDIRT', LITE, TRIM)
    g.block(-1.6, 7.09375, 8.6, 8.4, 12, STAGE, 206, 'BWDECK', TRUSS, 'CVPLNK')
    for x in (-1.5, 8.3):
        g.block(x, 8.1, x + .2, 8.3, STAGE, STAGE, 200, TRIM, TRIM, 'CVPLNK')
    for x, t, z in ((-7.4, 'CVHOTL', 0), (-.4, 'CVSALN', 12), (4.5, 'CVDRYG', 12), (8.7, 'CVHOTL', 0)):
        late(picture, 'h', x, 7, 3.2, 1, t, z, STAGE - z, 214, 'CVPLNK')
    for y in (7.1, 11.9):
        late(picture, 'v', -8, y, 3.2, 1, 'CVBANK', 0, STAGE, 214, 'CVPLNK')
    late(picture, 'v', 12, 7.9, 3.2, -1, 'CVJAIL', 0, STAGE, 214, 'CVPLNK')
    # Scenery: a wagon box, a stack of flats and hay.
    g.block(-4.4, 11.6, -1.8, 12.8, 52, STAGE, 210, 'CVPLNK', TRUSS, 'CVPLNK')
    g.block(8.2, 15.4, 10.6, 16.2, 104, STAGE, 210, 'CVPLNK', TRUSS, 'CVFLAT')
    g.block(-7.2, 16, -5.6, 17.2, 40, STAGE, 210, 'CVPLNK', TRUSS, 'CVPLNK')
    # saloon
    g.room(-.5, 1.6, 8, 7, 12, 188, 196, 'WFWOOD', 'WFCEIL', 'CVPLNK')
    late(set_door, 'h', 3, 7, 1.4, 'CVBATW', z=12)
    g.block(1, 3, 6.4, 3.7, 58, 188, 214, 'WFOAK', LITE, 'WFOAK')
    g.block(1.2, 1.7, 6.2, 2.1, 90, 188, 214, 'WFOAK', LITE, 'WFOAK')
    for x, y in ((1.7, 5.4), (6.3, 5.4)):
        kit.layer(kit.octagon(*g.p(x, y), 46), 46, 188, 210, 'WFOAK', LITE, 'WFOAK')
    g.put(7.3, 2.4, 5)
    # bank, with a hole through to the vault
    g.room(-12, 7, -8, 15.2, 0, 176, 190, 'WFWOOD', 'WFCEIL', 'CVPLNK')
    late(set_door, 'v', -8, 10.4, 1.4, 'CVHDOR')
    g.block(-10, 8.4, -9.5, 13, 48, 176, 206, 'WFOAK', LITE, 'WFOAK')
    g.room(-15.4, 9.6, -12, 12.4, 0, 136, 210, 'CVDIRT', LITE, 'CVSTON', special=1024)
    late(g.secret_door, 'v', -12, 10.4, 1.1, 'CVFLAT', TRIM, h=0, floor='CVDIRT', ceil=LITE)
    # lockup
    g.room(12, 7, 16, 13.3, 0, 176, 130, 'LMCONC', TRUSS, 'CVSTON')
    late(set_door, 'v', 12, 11.2, 2, 'CVBARS', shut=72, floor='LMCONC')

    # ---------------------------------------------------------- stockroom
    g.room(14, 13.6, 24, 20, 0, 208, 174, 'LMCONC', TRUSS, 'CVSTOK')
    late(set_door, 'h', 18.8, 20, 1.4, 'CVBLUE', 130, wall='RMPIPE', floor='LMCONC')
    for k in range(4):
        g.block(20, 16 - k * .56, 22, 16.56 - k * .56 if k else 16.6, 16 * (k + 1), 208, 190, 'LMCONC', TRUSS, 'ILCURB')
    g.block(20, 13.694, 22, 14.4, HILL, 208, 200, 'LMCONC', TRUSS, 'ILCURB')
    for x in (15.6, 18):
        g.block(x, 15.6, x + 1.2, 18, 72, 208, 180, 'WFOAK', TRUSS, 'CVFLAT')
    late(g.gap, 'h', 20.1, 13.6, 1.8, HILL, 200, 220, 'CVGRAV', LITE, 'CVPLNK')

    # -------------------------------------------------- stage two: graveyard
    g.room(17, 1, 37, 13.6, HILL, HILL + STAGE, 160, 'CVGRAV', TRUSS, 'CVMOON')
    g.block(26.6, 1.1, 28.6, 13, HILL, HILL + STAGE, 178, 'CVDIRT', TRUSS, TRIM)
    g.block(19, 11, 28.6, 12.6, HILL, HILL + STAGE, 178, 'CVDIRT', TRUSS, TRIM)
    for i, (x, y) in enumerate(((19, 9), (22, 9), (25, 9), (30, 9), (33, 9), (35.4, 9), (19, 5.6), (22, 5.6), (25, 5.6), (30, 5.6), (33, 5.6), (30, 12), (33.4, 12))):
        t = 'CVTMB' + 'ABC'[i % 3]
        g.block(x - .4, y - .12, x + .4, y + .12, HILL + 60, HILL + STAGE, 180, 'CVSTON', TRUSS, t)
        g.block(x - .4, y + .3, x + .4, y + 1.7, HILL + 6, HILL + STAGE, 160, 'CVDIRT', TRUSS, 'CVDIRT')
    for x, n in ((17.2, 9.6), (28.4, 8.4)):
        late(picture, 'h', x, 1, n, 1, 'CVHAUN', HILL, STAGE, 186, 'CVPLNK')
    # haunted house: hall, parlor, and the stairs behind the west door
    Z = HILL + 16
    g.room(22, -7, 33, 1, Z, Z + 160, 150, 'WFWOOD', 'WFCEIL', 'CVHALL')
    g.block(26.4, 1.09375, 28.8, 2.2, Z - 8, HILL + STAGE, 196, 'BWDECK', TRUSS, 'CVPLNK')
    late(set_door, 'h', 26.9, 1, 1.4, 'CVHDOR', z=Z)
    g.block(24.2, -3.4, 28.4, -3.1, Z, Z, 150, TRIM, TRIM, 'CVHALL')
    g.block(24.2, -3.4, 28.4, -3.1, Z + 160, Z + 160, 150, TRIM, 'WFCEIL', 'CVHALL')
    g.block(29.4, -5.6, 31.8, -3.6, Z + 40, Z + 160, 176, 'WFOAK', 'WFCEIL', 'WFOAK')
    for x, y in ((23.4, -6), (27.6, -5.4), (31.6, -.6), (23.4, -.6)):
        kit.layer(kit.octagon(*g.p(x, y), 60), Z, Z + 160, 206, 'WFWOOD', LITE, 'WFOAK', lightcolor=0xb6ff7a)
    late(g.gap, 'v', 22, -5, 2, Z, Z + 120, 160, 'WFWOOD', 'WFWOOD', 'WFOAK')
    # crypt
    g.room(12, -7, 22, -1, 0, Z + 120, 164, 'CVGRAV', TRUSS, 'CVSTON')
    for k in range(5):
        g.block(21.906 - (k + 1) * .56, -5.4, 21.906 - k * .56, -2.6, Z - 16 * k, Z + 120, 160 - 4 * k, 'CVSTON', TRUSS, 'CVSTON')
    for y in (-6.4, -2.2):
        g.block(14, y, 16.4, y + .8, 34, Z + 120, 170, 'CVSTON', TRUSS, 'CVSTON')
    kit.layer(kit.octagon(*g.p(15.2, -4), 120), 0, Z + 120, 190, 'CVGRAV', TRUSS, 'CVSTON', lightcolor=0x9fd0ff)
    g.room(14, -10.6, 17, -7, 0, 128, 200, 'CVSTON', LITE, 'CVSTON', special=1024)
    late(g.secret_door, 'h', 18.1 - 3, -7, 1.1, 'CVSLAB', TRIM, h=0, floor='CVSTON', ceil=LITE)

    # -------------------------------------------------------------- party
    g.room(-4, -10, 12, .4, 0, 208, 178, CARP, 'ROCEIL', 'HCTVW')
    late(g.gap, 'v', 12, -5, 2, 0, 144, 186, CARP, LITE, 'CVTVST')
    late(picture, 'h', -3.6, -10, 4.4, 1, 'LM22C', 8, 200, 236)
    late(picture, 'h', 6.9, -10, 4.4, 1, 'LM22C', 8, 200, 236)
    for x in (-3.4, -1.6, .2, 2, 6, 7.8, 9.6):
        g.block(x, -.5, x + 1.1, .3, 108, 208, 212, TRIM, 'ROCEIL', 'LMGAME1')
    g.block(-1, -3.6, 7.6, -2.4, 40, 208, 214, 'LOCARPR', LITE, 'LOCARPR')
    for x in (.4, 3.3, 6.2):
        g.put(x, -3, CAKE)
    for i in range(14):
        x, y, w, h = (12 - (i + 1) * .7, -4.4, .7, .3) if i < 10 else (4.7, -4.7 - (i - 10) * .4, .3, .4)
        g.block(x, y, x + w, y + h, 0, 208, 160, 'HCTAPE', 'ROCEIL', TRIM, id=162 + i)
    kit.layer(kit.octagon(*g.p(4.6, -7), 74), 8, 208, 240, 'WFGOLD', LITE, 'WFGOLD')
    g.put(4.6, -7, TARGET, arg0=0)
    finish(g, 4, -10, 'HCGATE', 'LM22C')
    g.room(-8, -7, -4, -3, 0, 160, 120, 'LMCONC', TRUSS, 'CVSTON')
    late(g.shutter, 'v', -4, -6, 2, 71, 'HCGATE', floor='LMCONC', ceil=LITE)
    g.room(-8, -12.4, -4, -8, 0, 160, 120, 'LMCONC', TRUSS, 'CVSTON')
    late(g.shutter, 'v', -4, -9.8, 1.6, 73, 'HCGATE', floor='LMCONC', ceil=LITE)

    for call, args, kw in openings:
        call(*args, **kw)

    # --------------------------------------------------------------- cast
    for x, y, what in ((14, 9.8, BRO), (14.8, 11.4, KNIGHT), (13.4, 12.2, BRO), (15, 9.8, LEAD), (13.4, 8, RACER), (15, 8, BRO),
                       (-6, -5, KNIGHT), (-5.4, -3.8, BRO), (-7, -6, LEAD), (-6.4, -9, BRO), (-5.4, -10.6, RACER), (-6.8, -11, SMOKE)):
        g.put(x, y, what)
    cast(g, (13, 42.4, 1), (11.6, 42, SHELL), (14.4, 42, ARMOR), (13, 37, AMMO),
         # lot
         (-3.6, 41.6, BRO), (29.6, 41.4, BRO), (28.8, 36, CART), (-4, 35.8, LEAD), (30, 36.6, SHELL), (-4.4, 37, MED),
         # store
         (4.8, 32, COP), (11.8, 27, BRO), (15.4, 24, LEAD), (5, 24.2, RACER), (20, 31.6, WINE), (21.6, 24.6, BRO), (18.6, 22, COP),
         (21.4, 31.8, 2001), (20.4, 32.2, SHELL), (12.4, 21.6, MED), (3, 32.8, AMMO), (22.8, 21, SHELL), (12, 29.4, CAKE), (22.6, 28, ARMOR),
         # western
         (-4, 15, BRO), (0, 10, COP), (10, 9, LEAD), (-6.6, 9, BRO), (6, 16.6, RACER), (1, 16.8, SHELL), (11, 17, MED), (-7, 7.8, 2002),
         (5.6, 11, BRO), (11, 8, AMMO), (-3.2, 14, 2035), (9, 14.8, 2035), (-7.4, 12.6, 2035), (0, 7.8, 2035),
         (6.6, 4.6, WINE), (2.4, 2.6, SMOKE), (.7, 4.6, BRO), (4, 3.35, CAKE), (.7, 6.4, MED), (7.4, 6.4, SHELL),
         (-11, 10, COP), (-11.3, 12.4, AMMO), (-10.8, 9.6, SHELL), (-9, 12.4, MED), (-14, 11, 2013), (-14.8, 10.2, 2046), (-14.8, 11.8, 17),
         (14.4, 12.3, MED),
         # stockroom
         (15, 19, BRO), (16.4, 14.6, COP), (23.2, 19, RACER), (23, 17, CART), (15, 14.6, LEAD), (17.4, 14.5, MED), (22.8, 14.6, SHELL), (14.8, 17, AMMO), (22.8, 19.2, 2003),
         # graveyard
         (18.4, 3, RACER), (24, 7.4, WINE), (31.6, 7.4, RACER), (35.6, 3, LEAD), (35.6, 12.4, WINE), (31.6, 3, KNIGHT), (23.6, 3.4, BRO),
         (28.6 + 1, 7.4, COP), (18, 12.6, SHELL), (36, 7, MED), (36, 5, AMMO), (18, 7, SHELL), (34.6, 6.2, 2004),
         # haunted house
         (25, -5, WINE), (31, -1.4, WINE), (24.6, -1.6, SMOKE), (32, -6.2, RACER), (30.6, -4.6, CAKE), (32.2, .2, SHELL), (22.8, .2, MED), (26, -6.4, AMMO),
         # crypt
         (13, -6.4, RACER), (13, -1.7, WINE), (18, -6.2, COP), (17.6, -1.6, MED), (15.2, -6, SHELL),
         (15, -9, 8), (16.2, -9.8, 2046), (14.8, -9.8, 83),
         # party
         (9.6, -8, BRO), (-1, -6, COP), (10.6, -6.6, SMOKE), (7, -5.4, BRO), (-3, -9.2, KNIGHT), (9.4, -1.6, LEAD), (-3, -1.4, SMOKE), (1.4, -8.4, BRO), (11.2, -9.2, SHELL), (11.2, -.9, MED), (-3.3, -7.4, MED), (-2.2, -8.6, SHELL))
