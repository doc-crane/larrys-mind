"""MAP25, The B'Ginning of the End: B'Ginnings, Schaumburg.

Drawn on the gridkit grid (128 units a square, y grows south).

Route: the shopping center lot, the ticket lobby, the indoor street. East, the
arcade (blue key, opens 71 and 72) and stairs to the east el platform (one
mixer). West, the tavern and its blue door up to the west platform (red key,
opens 73, 74 and the train gate 77). The el bridge crosses over the street.
The red stage door leads to the dressing rooms (the other mixer). Both mixers
raise the curtain 70 to the loading dock and the exit.
"""
from facade import Facades
from secret import gold_room

LITE, SKY, STEEL, TOP, HIGH, EL = 'LOLITE', 'F_SKY1', 'IPSTEL', 512, 352, 160
RUG, CEIL, WALL, ROAD = 'LOCARPR', 'ROCEIL', 'ILBRICK', 'ILROAD'
CAR, OAK, SWITCH, BAND, LIGHTS = 12121, 12021, 12500, 12047, 12043

SKIN = Facades({'LM25B': (256, 128), 'LM25C': (256, 128), 'BGTRAN': (256, 112), 'BGSTOP': (32, 96), 'BGBLD1': (128, 32), 'BGBLD2': (128, 32), 'TXMIX': (128, 64), 'TXEXIT': (128, 64), 'TXBLUE': (128, 128), 'WXGOLD': (256, 112), 'RFAMP': (128, 128), 'LMGAME1': (256, 128), 'WFOAK': (128, 128), 'LMSHUT': (128, 128),
                **{s: (128, 128) for s in ('BGTICK', 'BGREDD', 'BGHNTA', 'BGHNTB', 'BGHNTC', 'BGMAP', 'ILBRICK')}},
               ('ILBRICK', 'WFOAK'), ('ILBRICK', 'WFOAK'),
               {'LM25B': 232, 'LM25C': 236, 'BGSTOP': 250, 'BGBLD1': 226, 'BGBLD2': 226, 'TXMIX': 244, 'TXEXIT': 250, 'BGTICK': 226, 'BGMAP': 220, 'BGHNTC': 220, 'BGHNTA': 232, 'WXGOLD': 222, 'LMGAME1': 232, 'BGTRAN': 214, 'BGREDD': 216},
               {'BGBAY': (512, 224), 'BGENT': (512, 336), 'BGTAVN': (512, 256), 'BGARCD': (512, 256)}, {'ILBRICK': 128, 'WFOAK': 144}, {None: WALL, 'BGENT': STEEL, 'BGTAVN': WALL, 'BGARCD': WALL})
fit_faces = SKIN.fit


def build(g):
    from home import cast, COP, CART, BRO, KNIGHT, LEAD, SMOKE, RACER, WINE, MED, SHELL, AMMO, ARMOR, CAKE
    kit, late_calls = g.kit, []
    SKIN.placed.clear()
    g.route = [(0, 23), (0, 15), (0, 11), (0, 6), (12, 6), (16.8, 3), (16.8, -4), (10, -2), (0, 5), (-12, 6), (-16.9, 3), (-16.9, -4), (-10, -2), (0, -5), (6, -8.8), (13, -9), (0, -9), (0, -13.6), (0, -20)]

    def show(o, x, y, n, side, tex, z, h, light=214, special=0):
        late_calls.append((o, x, y, n, side, tex, z, h, STEEL, light, STEEL, STEEL, special))

    slabs = []

    def slab(tag, lo, hi, w, tex, top, under):
        """A floor in the air over every sector tagged tag: el decks, signs."""
        x = 4200 + 640 * len(slabs); slabs.append(tag)
        g.units(x, 4200, x + w, 4264, lo, hi, 210, under, top, tex)
        kit.sign(x, 4200, x + w, 4200, tex, dict(special=160, arg0=tag, arg1=1, arg2=0, arg3=255))

    # ---------------------------------------------------- shopping center lot
    g.block(-16, 14.09375, 16, 26, 0, TOP, 172, ROAD, SKY, 'BWTREES')
    for x0, y0, x1, y1 in ((-16, 14.09375, -15.5, 26), (15.5, 14.09375, 16, 26), (-16, 25.5, 16, 26)):
        g.block(x0, y0, x1, y1, 0, 208, 172, 'RFGRASS', SKY, 'BWTREES')
    g.block(-15.5, 14.09375, 15.5, 15.4, 8, TOP, 196, 'LMCONC', SKY, 'ILCURB')
    for x in range(-14, 15, 2):
        if abs(x) > 2: g.block(x - .03125, 16.6, x + .03125, 18.6, 0, TOP, 206, 'ILWHITE', SKY, STEEL)
    for x, y, a in ((-13, 17.6, 0), (-9, 17.6, 3), (-5, 17.6, 1), (7, 17.6, 2), (11, 17.6, 4), (-7, 22.6, 2), (9, 22.6, 0)): g.put(x, y, CAR, 0, arg0=a)
    for x in (-12, 12):
        g.block(x - .8, 20.4, x + .8, 21.2, 8, TOP, 184, 'RFGRASS', SKY, 'ILCURB'); g.put(x, 20.8, OAK)

    # ----------------------------------------------------------- the rooms
    g.room(-5, 10, 5, 14, 0, 144, 190, RUG, CEIL, 'WFOAK')
    g.room(-8, -16, 8, 10, 0, HIGH, 176, ROAD, 'ROTRUSS', WALL)
    g.room(-18, 2, -8, 10, 0, 144, 172, 'WFWOOD', CEIL, 'WFOAK')
    g.room(8, 2, 18, 10, 0, 144, 168, 'OHCARP', CEIL, WALL)
    g.room(-18, -6, -8, 2, EL, 320, 186, 'RMDECK', 'ROTRUSS', WALL)
    g.room(8, -6, 18, 2, EL, 320, 186, 'RMDECK', 'ROTRUSS', WALL)
    g.room(8, -16, 18, -7, 0, 144, 180, RUG, CEIL, 'WFOAK')
    g.room(-8, -23, 8, -16, 48, 256, 176, 'LMCONC', 'ROTRUSS', WALL)
    # Closets.
    g.room(-16, 10, -11, 13, 0, 128, 130, 'LMCONC', CEIL, WALL)
    g.room(18, 3, 22, 7, 0, 128, 130, 'LMCONC', CEIL, WALL)
    g.room(-14, -14, -8, -10, 0, 160, 130, 'LMCONC', CEIL, WALL)
    g.room(18, -14, 22, -10, 0, 128, 130, 'LMCONC', CEIL, WALL)
    g.room(-21, 4.4, -18, 7.4, 0, 112, 170, 'WFMINT', LITE, STEEL, special=1024)
    g.room(18, -5, 21, -2, EL, EL + 112, 170, 'RMDECK', LITE, WALL, special=1024)
    # Lobby: ticket windows, brass rail down the middle.
    g.block(-4.9, 11.6, 4.9, 12.2, 0, 144, 226, RUG, LITE, 'WFOAK')
    show('v', -5, 11.2, 1.6, 1, 'BGTICK', 0, 128, 226); show('v', 5, 11.2, 1.6, -1, 'BGTICK', 0, 128, 226)
    show('h', -4.4, 10, 2, 1, 'WXGOLD', 36, 104); show('h', 2.4, 10, 2, 1, 'WXGOLD', 36, 104)
    # The indoor street: curbs, center line, lamps' pools of light.
    for x0, x1 in ((-7.90625, -5), (5, 7.90625)):
        g.block(x0, .4, x1, 9.90625, 8, HIGH, 190, 'LMCONC', 'ROTRUSS', WALL)
        g.block(x0, -11, x1, -4.6, 8, HIGH, 186, 'LMCONC', 'ROTRUSS', WALL)
    for y in (8.6, 6.8, 5, 3.2, 1.4, -5.6, -7.4, -9.2):
        g.block(-.0625, y - .5, .0625, y + .5, 0, HIGH, 210, 'ILYELLOW', 'ROTRUSS', STEEL)
    for y in (7.6, 1.8, -6.6): g.block(-4.8, y - .25, 4.8, y + .25, 0, HIGH, 226, ROAD, LITE, STEEL)
    # The el: a steel deck on posts, crossing over the street.
    for x in (-5.4, 5.1):
        for y in (-3.9, -1.4): g.block(x, y, x + .3, y + .3, 0, 0, 170, STEEL, STEEL, STEEL)
    g.block(-7.90625, -4, 7.90625, -1, 0, HIGH, 158, ROAD, 'ROTRUSS', STEEL, id=95)
    slab(95, EL - 16, EL, 384, STEEL, 'LMGRATE', STEEL)
    for x, y in ((-4.6, 1), (4.35, 1), (-4.6, -5.4), (4.35, -5.4)):
        g.block(x, y, x + .25, y + .25, 0, HIGH, 200, ROAD, 'ROTRUSS', STEEL, id=96)
    slab(96, 176, 272, 32, 'BGSTOP', STEEL, STEEL)
    g.block(-3.4, 2.4, -2.4, 2.46875, 0, HIGH, 200, ROAD, 'ROTRUSS', STEEL, id=97); g.block(2.4, 2.4, 3.4, 2.46875, 0, HIGH, 200, ROAD, 'ROTRUSS', STEEL, id=98)
    slab(97, 184, 216, 128, 'BGBLD1', STEEL, STEEL); slab(98, 184, 216, 128, 'BGBLD2', STEEL, STEEL)
    g.put(3.4, 4.6, CAR, 90, arg0=1)
    # The pit and the stage.
    g.block(-6, -15.90625, 6, -12, 48, HIGH, 206, 'WFWOOD', 'ROTRUSS', 'LOWOOD')
    for k in range(3): g.block(-1.4, -12 + k * .3, 1.4, -11.7 + k * .3, 36 - 12 * k, HIGH, 210, 'WFWOOD', 'ROTRUSS', 'LOWOOD')
    g.block(-5.8, -15, 5.8, -14.4, 48, HIGH, 240, 'WFWOOD', LITE, 'LOWOOD')
    for x in (-5.8, 4.8): g.block(x, -13.4, x + 1, -12.5, 176, HIGH, 204, STEEL, 'ROTRUSS', 'RFAMP')
    for x in (-3.8, 2.8): g.block(x, -12.5, x + 1, -12.1, 84, HIGH, 204, STEEL, 'ROTRUSS', 'RFAMP')
    show('h', -4.4, -16, 2.4, 1, 'LM25C', 48, 168, 236); show('h', 2, -16, 2.4, 1, 'LM25C', 48, 168, 236)
    for x in (-3.4, 3.4): g.put(x, -14.9, BAND)
    for x in (-7, 7): g.put(x, -12.6, LIGHTS)
    for x in (-3.2, 2.4): g.block(x, -8.6, x + .8, -8, 48, HIGH, 184, 'LOWOOD', 'ROTRUSS', 'LOWOOD')
    # Tavern: long bar on the west wall, booths by the window.
    g.block(-16.4, 4, -15.8, 9.4, 42, 144, 206, 'LOWOOD', CEIL, 'LOWOOD')
    show('v', -18, 7.6, 2, 1, 'LM25B', 24, 128, 232)
    for y in (4.4, 5.6, 6.8, 8, 9.1): kit.layer(kit.octagon(*g.p(-15.4, y), 18), 26, 144, 180, 'WFBOOTH', CEIL, STEEL)
    for y in (4, 7.4):
        g.block(-11, y, -9.2, y + .4, 24, 144, 180, 'WFBOOTH', CEIL, 'WFBOOTH'); g.block(-11, y + .8, -9.2, y + 1.2, 38, 144, 210, 'LOWOOD', LITE, 'LOWOOD'); g.block(-11, y + 1.6, -9.2, y + 2, 24, 144, 180, 'WFBOOTH', CEIL, 'WFBOOTH')
    g.block(-13.6, 2.6, -13, 9.6, 0, 144, 224, 'WFWOOD', LITE, 'WFOAK')
    # Arcade: two rows of cabinets.
    for x in (10, 13):
        for y in (3.4, 6.8): g.block(x, y, x + .8, y + 2, 104, 144, 214, STEEL, CEIL, 'LMGAME1')
    g.block(8.3, 5.8, 17.7, 6.1, 0, 144, 230, 'OHCARP', LITE, WALL)
    # El platforms: stairs, benches, a parked train, the light boards.
    for side in (-1, 1):
        a, b = (-17.90625, -15.9) if side < 0 else (15.9, 17.90625)
        for k in range(9):
            g.block(a, 1.4 - k * .5, b, 1.90625 - k * .5 if k == 0 else 1.9 - k * .5, 16 * (k + 1), 320, 190, 'RMDECK', 'ROTRUSS', STEEL)
        x0, x1 = (-14.6, -9.6) if side < 0 else (9.6, 14.6)
        g.block(x0, -5.90625, x1, -4.9, EL + 112, 320, 180, STEEL, 'ROTRUSS', 'BGTRAN')
        g.block(x0 + 1, 1, x1 - 1, 1.5, EL + 24, 320, 190, 'LOWOOD', 'ROTRUSS', 'LOWOOD')
        g.block(x0 - .6, -2.7, x1 + .6, -2.3, EL, 320, 226, 'RMDECK', LITE, STEEL)
    show('h', -10.4, 2, 1, -1, 'BGMAP', EL + 24, 104, 220)
    # Dressing rooms: a hall, mirrors, a sound booth.
    g.block(8.09375, -11.6, 14.4, -11.4, 0, 0, 170, WALL, WALL, 'WFOAK')
    g.block(12, -15.90625, 12.2, -11.5, 0, 0, 170, WALL, WALL, 'WFOAK')
    g.block(10, -11.6, 11.2, -11.4, 0, 120, 200, RUG, LITE, 'WFOAK')
    g.block(8.6, -9.4, 17.4, -9.1, 0, 144, 226, RUG, LITE, 'WFOAK')
    g.block(8.3, -15.6, 11.7, -15.1, 36, 144, 220, 'LOWOOD', LITE, 'LOWOOD'); g.block(13, -13.6, 15.6, -12.8, 38, 144, 210, 'LOWOOD', LITE, 'WXCONS')
    show('h', 9, -7, 2.4, -1, 'WXGOLD', 28, 116); show('h', 13.4, -7, 2.4, -1, 'WXGOLD', 28, 116)
    # Loading dock.
    g.block(-7.8, -19.6, 7.8, -19.3, 48, 256, 226, 'LMCONC', LITE, WALL)
    for x, y, w, z in ((-6.6, -18.4, 1.6, 104), (5, -18.6, 1.6, 104), (-4, -21.6, 1.2, 92), (3, -21.4, 1.2, 92)): g.block(x, y, x + w, y + .9, z, 256, 180, 'LMGRATE', 'ROTRUSS', 'ILCARGO')
    show('h', -6.6, -23, 1.5, 1, 'IPDOKA', 48, 168, 190); show('h', 5.1, -23, 1.5, 1, 'IPDOKB', 48, 168, 190)

    # ------------------------------------------------------------ openings
    for x, n in ((-15.5, 4), (-11.5, 4), (-7.5, 5.5), (2, 4), (6, 5.5), (11.5, 4)): SKIN.front(g, 'h', x, 14, n, 1, 'BGBAY', 224, 'LMCONC', SKY, 192, 8, lit=206)
    SKIN.front(g, 'h', -2, 14, 4, 1, 'BGENT', 336, 'LMCONC', SKY, 206, 8, lit=232)
    g.gap('h', -1, 14, 2, 8, 120, 220, RUG, LITE, 'BGENT')
    g.gap('h', -1.5, 10, 3, 0, 128, 210, RUG, LITE, STEEL)
    SKIN.front(g, 'v', -8, 2, 8, 1, 'BGTAVN', 256, 'LMCONC', STEEL, 196, 8, lit=214); SKIN.front(g, 'v', 8, 2, 8, -1, 'BGARCD', 256, 'LMCONC', STEEL, 196, 8, lit=214)
    g.gap('v', -8, 5, 2, 8, 112, 206, 'LMCONC', LITE, 'BGTAVN'); g.gap('v', 8, 5, 2, 8, 112, 206, 'LMCONC', LITE, 'BGARCD')
    g.gap('h', 16.2, 2, 1.5, 0, 128, 206, 'RMDECK', LITE, STEEL)
    g.gap('v', 8, -4, 3, EL, 304, 206, 'RMDECK', LITE, STEEL)
    g.shutter('v', -8, -4, 3, 77, 'LMSHUT', h=EL, floor='RMDECK', ceil=LITE, jamb=STEEL)
    g.shutter('h', -14.5, 10, 2, 71, 'SQDOOR', floor=RUG, ceil=LITE, jamb=STEEL)
    g.shutter('v', 18, 4, 2, 72, 'SQDOOR', floor=RUG, ceil=LITE, jamb=STEEL)
    g.shutter('v', -8, -13, 2, 73, 'SQDOOR', floor=RUG, ceil=LITE, jamb=STEEL)
    g.shutter('v', 18, -13, 2, 74, 'SQDOOR', floor=RUG, ceil=LITE, jamb=STEEL)
    g.shutter('h', -1.25, -16, 2.5, 70, 'TXSTAGE', h=48, floor='WFGOLD', ceil=LITE, jamb=STEEL)
    g.door('h', -17.5, 2, 1.25, 'TXBLUE', 130, 0, 206, 'WFWOOD', LITE, STEEL)
    g.door('v', 8, -9.4, 1.25, 'BGREDD', 129, 8, 206, RUG, LITE, STEEL)
    show('h', -.5, -23, 1, 1, 'TXEXIT', 72, 64, 250, 243)
    # Mixers: 810 in the sound booth, 811 on the east platform.
    show('h', 14, -16, 1, 1, 'TXMIX', 30, 64, 244, (130, 810)); g.put(14.5, -15.6, SWITCH, id=810, arg0=0)
    show('h', 11.5, 2, 1, -1, 'TXMIX', EL + 40, 64, 244, (130, 811)); g.put(12, 1.7, SWITCH, id=811, arg0=1)
    # Secrets.
    g.secret_door('h', 10, -16, 1, 'BGHNTA', 'WFOAK', 0, floor=RUG, ceil=LITE)
    gx, gy = round(10.5 * 128), 16 * 128 + 28 + 176
    g.units(gx - 236, 16 * 128 + 12, gx + 236, gy + 190, 0, 0, 160, WALL, WALL, 'LMGOLDW')
    g.units(gx - 60, 16 * 128 + 12, gx + 60, gy - 170, 0, 128, 220, 'LMGOLDF', LITE, 'LMGOLDW')
    gold_room(kit.layer, kit.obj, gx, gy, 0, w=448, h=352, facing=270)
    g.secret_door('v', -18, 5, 1, 'BGHNTB', 'WFOAK', 0, floor='WFMINT', ceil=LITE)
    g.secret_door('v', 18, -4, 1, 'BGHNTC', WALL, EL, floor='RMDECK', ceil=LITE)
    for args in late_calls: g.plaque(*args)

    # ---------------------------------------------------------------- cast
    g.put(0, 23, 1, 90)
    for x, y, what in ((-15, 11.4, BRO), (-13.6, 12.2, COP), (-12.2, 11.4, BRO), (20.6, 4, BRO), (20.6, 5, LEAD), (20.6, 6.2, BRO), (-10, -11, KNIGHT), (-10, -13, BRO), (-11.4, -12, COP), (20.6, -11, COP), (20.6, -12, BRO), (20.6, -13.2, KNIGHT),
                       (-3.4, -18.6, KNIGHT), (5, -17.4, COP), (0, -18.4, LEAD), (-2.4, -20.6, BRO), (2.2, -20.2, BRO), (6.4, -20.6, RACER), (-6.4, -20.6, SMOKE)):
        g.put(x, y, what)
    cast(g, (-.8, 22.4, 2001), (.8, 22.4, SHELL), (-2, 19.6, AMMO), (2, 19.6, 2018), (14.4, 20, MED), (-14.4, 20, SHELL),
         (-3.4, 18.4, BRO), (4, 18.8, COP), (-10.8, 16, LEAD), (9, 16, BRO), (13, 16.2, WINE),
         (-3.4, 13, COP), (3.4, 11, BRO), (-3, 11, SMOKE), (4.2, 13.2, MED), (-4.2, 13.2, SHELL),
         (-3.4, 8, BRO), (2.4, 7, COP), (-6.4, 3, LEAD), (6.6, 1.2, BRO), (0, 2, KNIGHT), (-2, -.4, BRO), (1.6, 9.2, 2048), (-6.4, 9, MED), (6.6, 9, SHELL), (6.6, 3.6, 2046),
         (-14, 5, BRO), (-14.4, 8.4, COP), (-12, 3, LEAD), (-17.2, 4.4, WINE), (-9.6, 6.3, BRO), (-17.3, 9, 2003), (-17.3, 8, 2046), (-8.8, 9.5, SHELL), (-14.4, 3, MED), (-12.2, 9.5, AMMO),
         (9, 9, BRO), (11.8, 5, COP), (15.4, 8.6, LEAD), (11.8, 8.6, SMOKE), (15, 3.6, CART), (17, 9.2, 5), (9, 2.8, SHELL), (12, 2.7, MED), (16.4, 6.6, AMMO),
         (10, -1, BRO), (14.8, -3.6, COP), (12.4, -4, BRO), (15, -1.4, WINE), (9, 1.4, SHELL), (17.4, -4.6, MED), (9, -5.2, 2046),
         (-14.6, -1.2, BRO), (-10, -3.6, KNIGHT), (-14.4, -4, COP), (-9.4, -.6, BRO), (-9, 1.4, 13), (-17, -5, SHELL), (-8.8, -5.2, MED), (-15.2, 1.4, AMMO), (-15.2, -5.4, 2047),
         (-3, -6.4, BRO), (0, -7, KNIGHT), (4, 8, LEAD), (-6.4, -7.4, LEAD), (12, .2, KNIGHT), (3, -6.2, BRO), (-6.4, -9, COP), (0, -9.8, LEAD), (4.6, -10, RACER), (-3, -13.6, COP), (3.2, -13.4, WINE), (-6.6, -5.4, SHELL), (6.6, -5.4, MED), (-7, -10.6, AMMO), (7, -11.4, 2046), (0, -14, 2045),
         (10, -8, BRO), (16.6, -8.2, COP), (9.4, -13, LEAD), (16.8, -14, BRO), (13, -14.8, COP), (9, -8, SHELL), (17.2, -10.6, MED), (8.8, -12.2, CAKE), (12.8, -12, SHELL), (17.2, -15.2, 2046),
         (0, -17.2, SHELL), (-7.2, -17, MED), (7.2, -17, 2048), (-7.2, -22, SHELL), (7.2, -22, MED),
         (-19.8, 5.2, 2013), (-20.2, 6.6, 2046), (-19, 6.8, SHELL), (19.4, -3.5, 2012), (20.2, -4.3, 2047), (20.2, -2.7, SHELL), (19.2, -2.5, ARMOR))
