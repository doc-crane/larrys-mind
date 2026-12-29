"""MAP21, One More Song: a basement party in an Elk Grove Village ranch house.

The upstairs is a single-story builder ranch like the ones the village started
with. It is no particular address. Drawn on the gridkit grid (128 units a
square, y grows south). The ground is at 128, the house at 144 and the
basement at 0, down the stairs to the north.

Route: street, front door or garage, living room, kitchen, patio. The blue key
is in the backyard shed; taking it drops the fence gate (75) on the guests
behind it. The key opens the basement stairs. In the music room Larry's echo
breaks the three amps, and each one opens a closet (71 to 73). The radio on the
north wall is the exit (70).

HomeEcho and HomeHints in home.zs depend on the music room staying at
x 3 to 19, y 0 to 12.
"""
from random import Random
from secret import gold_room

LITE, SKY, TRIM, DARK, BEAM = 'LOLITE', 'F_SKY1', 'RMPIPE', 'LMVELV', 'ROCEIL'
YARD, UP, TOP, EAVE, SOFFIT = 128, 144, 576, 392, 280
PAPER, OUT, GRASS = 'HMPAPR', 'HMWALL', 'RFGRASS'
GATE = 75

FACES = {'HMWALL': (128, 128), 'HMWIN': (256, 128), 'HMDOOR': (128, 128), 'HMSTRT': (768, 128), 'HMSIGN': (128, 40),
         'HMSHED': (128, 128), 'HMPAPR': (128, 128), 'HMKITC': (384, 136), 'HMGARG': (256, 128), 'HMWASH': (256, 128),
         'HMROOM': (256, 128), 'HMTV': (96, 64), 'HMBAR': (256, 128), 'HMBLUE': (128, 128), 'HMPATI': (128, 128),
         'HMHINT': (128, 128), 'HMROOF': (128, 112), 'HMHRTH': (128, 128), 'HMCIND': (128, 128), 'HMIDR': (128, 128), 'HMSHDR': (128, 128), 'HMBED': (128, 40), 'LOWOOD': (128, 128)}
RUNS = {'HMWALL', 'HMCIND', 'HMPAPR', 'LOWOOD', 'HMSTRT', 'HMROOF'}        # repeat along the wall
LIT = {'HMTV', 'HMWIN', 'HMSTRT', 'HMHRTH'}


def fit_faces(side, here, there, length):
    parts = {'mid': ('texturemiddle', here['heightceiling'] - here['heightfloor'])}
    if there is not None:
        parts = {'bottom': ('texturebottom', there['heightfloor'] - here['heightfloor']),
                 'top': ('texturetop', here['heightceiling'] - there['heightceiling'])}
    for part, (key, rise) in parts.items():
        name = side.get(key)
        if name == 'HMROOF' and part != 'top':
            name = side[key] = OUT if part == 'mid' else 'ILCURB'
        if name not in FACES or rise <= 0 or not length:
            continue
        if part != 'mid' and name in ('HMWALL', 'HMPAPR'):
            # Under a window is brick outside and wainscot inside.
            side[key] = {('HMWALL', 'bottom'): 'ILBRICK', ('HMWALL', 'top'): 'WFWOOD'}.get((name, part), 'WFOAK')
            continue
        if name == 'HMTV' and length < 90:
            side[key] = 'WFOAK'
            continue
        width, height = FACES[name]
        if name in LIT:
            side.update(light=235 if name != 'HMSTRT' else 190, lightabsolute=True)
        if name in RUNS:
            if name == 'HMROOF':
                side['scaley_' + part] = round(height / rise, 6)
                side.update(light=196, lightabsolute=True)
            if part == 'mid':
                side['scaley_mid'] = round(height / rise, 6)
                if name == 'HMSTRT':
                    side['scalex_mid'] = round(height / rise, 6)
            continue
        side['scalex_' + part] = round(width * max(1, round(length / width * height / rise)) / length, 6)
        side['scaley_' + part] = round(height / rise, 6)


def basement(g):
    from home import (panel, finish, cast, TARGET, ECHO, COP, CART, BRO, KNIGHT, NAIL, LEAD, SMOKE, RACER, WINE,
                      MED, SHELL, AMMO, ARMOR, CAKE, PALM, LIGHTS)
    g.route = [(10, 50), (10, 46), (10, 40), (10, 31), (4, 29), (-4, 29), (-13, 22), (-4, 29), (11, 28), (11, 22), (11, 18), (11, 12), (11, 7)]
    kit = g.kit
    rng = Random(1957)

    def picture(o, x, y, n, side, tex, z, hgt, light=214, frame='WFOAK'):
        g.plaque(o, x, y, n, side, tex, z, hgt, frame, light, 'WFWOOD', LITE)

    # ------------------------------------------- the block, front to back
    g.units(-26*128, -48*128, 34*128, -19*128, YARD, TOP, 140, 'ILGRASS', SKY, 'LMCEDAR')
    for a, b in ((-26, -8), (28, 34)):
        g.block(a, 47, b, 53, YARD, TOP, 140, 'ILGRASS', SKY, 'LMCEDAR')
    g.block(-8, 43, 28, 47, YARD, TOP, 166, GRASS, SKY, OUT)
    g.block(-8, 47, 28, 47.7, YARD + 4, TOP, 176, 'LMCONC', SKY, 'ILCURB')
    g.block(-8, 47.7, 28, 51.4, YARD, TOP, 170, 'ILROAD', SKY, 'LMCEDAR')
    g.block(-8, 51.4, 28, 52, YARD + 4, YARD + 192, 170, 'LMCONC', SKY, 'HMSTRT')
    for x in range(-7, 28, 3):
        g.block(x, 49.5, x + 1.3, 49.58, YARD, TOP, 184, 'ILYELLOW', SKY, TRIM)
    g.block(-18, 20, 3, 34, YARD, TOP, 156, GRASS, SKY, OUT)
    for x in (*range(-25, -9, 2), 31.8, 33.4):
        for y in (36, 39, 42, 45, 48.4, 51):
            g.put(x + rng.uniform(-.3, .3), y + rng.uniform(-.3, .3), 12022 if rng.randrange(4) == 0 else 12021)
    for y in range(20, 35, 2):
        g.put(-23.6 + rng.uniform(-.3, .3), y, 12021)
    # The sky steps down along the house to the ridge, and a soffit against the
    # wall carries the shingles.
    g.block(-9, 43, 31, 45.4, YARD, EAVE, 178, GRASS, SKY, OUT)
    g.block(-7, 43, 30, 43.5, YARD, SOFFIT, 158, GRASS, 'WFWOOD', 'HMROOF')
    g.block(1.2, 20, 3, 34, YARD, EAVE, 168, GRASS, SKY, OUT)
    g.block(-8, 32.2, -6, 45.4, YARD, EAVE, 168, GRASS, SKY, OUT)
    g.block(-8, 32.2, 3, 34, YARD, EAVE, 168, GRASS, SKY, OUT)
    g.block(2.5, 20, 3, 34, YARD, SOFFIT, 158, GRASS, 'WFWOOD', 'HMROOF')
    g.block(-7, 33.5, 3, 34, YARD, SOFFIT, 158, GRASS, 'WFWOOD', 'HMROOF')
    g.block(-7, 33.5, -6, 43.5, YARD, SOFFIT, 158, GRASS, 'WFWOOD', 'HMROOF')
    # The basement is under the yard's north end, behind the neighbor's fence.
    g.block(-8.6, 11, 28, 20, 0, 0, 160, TRIM, TRIM, OUT)
    g.block(-9.4, 20, 3, 20.6, YARD, YARD + 112, 156, GRASS, SKY, 'LMCEDAR')
    g.block(18.4, 43, 25.6, 47, YARD + 2, TOP, 186, 'LMCONC', SKY, 'ILCURB')
    g.block(18.4, 43, 25.6, 45.4, YARD + 2, EAVE, 196, 'LMCONC', SKY, OUT)
    g.block(18.4, 43, 25.6, 43.5, YARD + 2, SOFFIT, 206, 'LMCONC', LITE, 'HMROOF')
    g.block(9, 43, 11, 47, YARD + 4, TOP, 190, 'LMCONC', SKY, 'ILCURB')
    g.block(9, 43.5, 11, 45.4, YARD + 4, EAVE, 200, 'LMCONC', SKY, 'ILCURB')
    g.block(8.4, 43, 11.6, 44.2, YARD + 10, SOFFIT, 224, 'LMCONC', LITE, 'HMROOF')
    for x in (8.4, 11.45):
        g.block(x, 44, x + .15, 44.2, SOFFIT, SOFFIT, 190, TRIM, TRIM, 'WFWOOD')
    g.block(-6.4, 46.2, -5.3, 46.28, 240, TOP, 226, TRIM, SKY, 'HMSIGN')
    for x, y, k in ((-3, 48.6, 1), (14.4, 48.6, 3), (27, 50.4, 0), (22.8, 46, 2)):
        g.put(x, y, 12121, 90, arg0=k)

    # ------------------------------------------------------------ upstairs
    g.block(-6.094, 33.906, 29.6, 43.094, 0, 0, 160, TRIM, TRIM, OUT)
    g.block(3, 19, 28, 34, 0, 0, 160, TRIM, TRIM, OUT)
    g.room(3, 26, 17, 34, UP, 288, 206, 'HMLINO', 'WFCEIL', PAPER)
    g.room(3, 34, 17, 43, UP, 288, 186, 'HMSHAG', 'WFCEIL', PAPER)
    g.room(-6, 34, 3, 43, UP, 288, 168, 'LOCARP', 'WFCEIL', 'HMROOM')
    g.room(17, 34, 27, 43, YARD, 288, 176, 'LMCONC', 'ROTRUSS', 'WFBRICK')
    g.door('h', 9.4, 43, 1.2, 'HMDOOR', h=UP, light=226, floor='LMCONC', ceil=LITE, jamb='WFWOOD')
    # Drapes are drawn: nobody inside sees Larry until he's through the door.
    for x in (4.2, 12.8):
        picture('h', x, 43, 3, 1, 'HMWIN', YARD, 150, 220, OUT)
    picture('h', -4, 43, 4, 1, 'HMWIN', YARD, 150, 220, OUT)
    g.gap('h', 19, 43, 6, YARD, 256, 206, 'LMCONC', LITE, OUT)
    g.gap('h', 8, 34, 4, UP, 264, 206, 'HMLINO', LITE, 'WFOAK')
    g.gap('v', 17, 40, 1.6, UP, 264, 206, 'HMLINO', LITE, 'WFOAK')
    g.door('v', 3, 36, 1.2, 'HMIDR', h=UP, light=206, floor='HMSHAG', ceil=LITE, jamb='WFOAK')
    # living room: sectional, coffee table, console television
    for a, b, x, y in ((4, 38.4, 4.8, 42), (4.8, 41.2, 8, 42)):
        g.block(a, b, x, y, UP + 26, 288, 186, 'ROSOFAT', 'WFCEIL', 'ROSOFA')
    g.block(3.5, 38.4, 4, 42.4, UP + 50, 288, 186, 'ROSOFAT', 'WFCEIL', 'ROSOFA')
    g.block(4, 42, 8, 42.4, UP + 50, 288, 186, 'ROSOFAT', 'WFCEIL', 'ROSOFA')
    g.block(5.8, 39, 7.4, 40.2, UP + 26, 288, 206, 'WFOAK', 'WFCEIL', 'WFOAK')
    g.block(5, 34.2, 6.1, 34.9, UP + 72, 288, 200, 'WFOAK', 'WFCEIL', 'HMTV')
    # Brick fireplace, open both ways, between the living and dining ends.
    g.block(10.6, 36.4, 11.5, 40, 288, 288, 200, TRIM, 'WFCEIL', 'HMHRTH')
    g.block(10.4, 36.2, 11.7, 40.2, UP + 14, 288, 206, 'ILBRICK', 'WFCEIL', 'ILBRICK')
    g.block(10.6, 36.4, 11.5, 40, 288, 288, 200, TRIM, 'WFCEIL', 'HMHRTH')
    kit.layer(kit.octagon(*g.p(14.2, 39.4), 92), UP + 36, 288, 224, 'WFOAK', LITE, 'WFOAK')
    for x, y in ((13.2, 38.4), (15.2, 38.4), (13.2, 40.4), (15.2, 40.4)):
        g.block(x - .25, y - .25, x + .25, y + .25, UP + 24, 288, 200, 'ROSOFAT', 'WFCEIL', 'WFWOOD')
    for x in (12.9, 15.4):
        g.block(x - .55, 41, x + .55, 42, UP + 28, 288, 186, 'ROSOFAT', 'WFCEIL', 'ROSOFA')
    for x, y in ((8.6, 42.3), (16.3, 34.7), (3.7, 34.8)):
        g.put(x, y, PALM)
    # kitchen
    picture('v', 17, 26.3, 3.5, -1, 'HMKITC', UP, 138, 236)
    picture('v', 17, 30, 3.5, -1, 'HMKITC', UP, 138, 236)
    kit.layer(kit.octagon(*g.p(7, 29.6), 84), UP + 36, 288, 220, 'WFOAK', LITE, 'WFOAK')
    for x, y in ((6, 28.4), (8, 28.4), (6, 30.8), (8, 30.8)):
        g.block(x - .25, y - .25, x + .25, y + .25, UP + 24, 288, 200, 'ROSOFAT', 'WFCEIL', 'WFWOOD')
    g.block(13, 28.4, 14.6, 31.2, UP + 44, 288, 220, 'ROGRAN', LITE, 'WFOAK')
    g.door('v', 3, 28, 2, 'HMPATI', h=UP, light=196, floor='LMCONC', ceil=LITE, jamb='WFWOOD')
    # his old bedroom
    g.block(-5.8, 38, -2, 40.4, UP + 34, 288, 184, 'HMLINO', 'WFCEIL', 'HMBED')
    g.block(-5.9, 38, -5.5, 40.4, UP + 60, 288, 184, 'WFOAK', 'WFCEIL', 'WFOAK')
    g.block(-1, 41.6, 1.6, 42.8, UP + 40, 288, 206, 'WFOAK', LITE, 'WFOAK')
    # garage
    for x in (17.6, 20.8, 24):
        picture('h', x, 34, 2.5, 1, 'HMGARG', YARD, 136, 226)
    g.put(23.6, 39.4, 12121, 90, arg0=1)
    for x, y in ((18, 36.2), (26.2, 36.2), (26.2, 42)):
        g.put(x, y, 2035)
    g.room(27, 37, 29.4, 40, YARD, 264, 214, 'LMCONC', LITE, 'WFBRICK', special=1024)
    g.secret_door('v', 27, 38, 1.2, 'HMSHED', TRIM, h=YARD, floor='LMCONC', ceil=LITE)
    cast(g, (28.4, 38.6, 2013), (28.8, 37.6, 2046), (28.8, 39.5, SHELL))

    # ------------------------------------------------------------ backyard
    g.block(-1.6, 26.8, 2.9, 31.6, UP, TOP, 190, 'BWDECK', SKY, 'BWDECK')
    g.block(2.2, 26.8, 3, 31.6, UP, EAVE, 206, 'BWDECK', SKY, OUT)
    g.block(-13.4, 23.4, -5.4, 31.2, YARD + 4, TOP, 190, 'LMCONC', SKY, 'ILCURB')
    kit.layer(kit.octagon(*g.p(-9.4, 27.3), 400), YARD - 16, TOP, 214, 'HMPOOL', SKY, 'WFBLUE')
    kit.layer(kit.octagon(*g.p(-9.4, 27.3), 90), YARD + 6, TOP, 206, 'WFYELL', SKY, 'WFYELL')
    for x, y in ((-1.2, 26.4), (-14.4, 23), (-14.4, 32)):
        g.put(x, y, LIGHTS)
    g.block(-3.2, 21.4, -1.8, 22.2, YARD + 40, TOP, 190, 'RMDECK', SKY, 'C3STEEL')
    g.room(-16.4, 16.6, -11, 20, YARD, 264, 176, 'WFWOOD', 'ROTRUSS', 'WFWOOD')
    g.block(-18, 20, -9.4, 20.7, YARD, 280, 172, GRASS, SKY, 'HMSHED')
    g.door('h', -14.4, 20, 1.2, 'HMSHDR', h=YARD, light=200, floor='WFWOOD', ceil=LITE)
    g.block(-14.6, 17.1, -12.8, 17.7, YARD + 24, 264, 224, 'WFOAK', LITE, 'WFOAK')
    g.put(-13.7, 17.5, 5)
    # Guests waiting on the far side of the fence.
    g.block(-21.4, 25, -18, 30, YARD, TOP, 140, GRASS, SKY, OUT)
    g.block(-18.4, 25, -18, 30, YARD + 108, TOP, 180, 'WFWOOD', SKY, 'HMSHED', id=GATE)

    # ------------------------------------------------- stairs and basement
    g.room(9.4, 20, 12.6, 26, UP, 288, 166, 'WFOAK', BEAM, 'LOWOOD')
    for k in range(9):
        g.block(9.494, 20.094 + .56*k, 12.506, 20.094 + .56*(k+1), 16*k, 288, 150 + 4*k, 'WFOAK', BEAM, 'WFOAK')
    g.door('h', 10.4, 26, 1.2, 'HMBLUE', 130, h=UP, light=230, floor='WFOAK', ceil=LITE, jamb='WFOAK')
    g.room(4, 12, 18, 20, 0, 218, 173, 'ROSUITF', BEAM, 'LOWOOD')
    g.gap('h', 9.8, 20, 2.4, 0, 176, 186, 'WFOAK', LITE, 'WFOAK')
    g.room(3, 0, 19, 12, 0, 216, 159, 'LOCARPR', BEAM, DARK)
    panel(g, 11, 12, 'LM21A')
    for x in (7, 15):
        g.gap('h', x - 1.15, 12, 2.3, 0, 164, 197, 'ROSUITF', BEAM, 'LOWOOD')
        g.put(x, 15.8, 12033)
        panel(g, 4 if x == 7 else 18, 15.2, 'LM21B', 'w' if x == 7 else 'e', 12, light=147)
    # Foosball, flanked by the red and teal pools of light.
    for x, c in ((8.35, 0xff5344), (13.65, 0x3fffd5)):
        kit.layer(kit.octagon(*g.p(x, 15.8), 157), 0, 218, 235, 'ROSUITF', BEAM, 'LOWOOD', lightcolor=c)
    g.block(9.5, 15, 12.5, 16.4, 37, 218, 178, 'WFOAK', BEAM, 'LOWOOD')
    g.block(9.6, 15.1, 12.4, 16.3, 38, 218, 205, 'HCGREEN', BEAM, 'WFOAK')
    for k in range(8):
        x = 9.75 + k*.35
        g.block(x, 14.94, x + .032, 16.46, 46, 218, 213, TRIM, BEAM, TRIM)
        for y in (15.25, 15.74, 16.13):
            t = 'LOCARPR' if k % 2 else 'OHCARP'
            g.block(x - .04, y, x + .075, y + .07, 51, 218, 238, t, BEAM, t)
    # laundry and furnace room
    g.room(-5, 12.6, 4, 20, 0, 200, 156, 'LMCONC', 'ROTRUSS', 'HMCIND')
    g.gap('v', 4, 17.6, 1.8, 0, 152, 176, 'LMCONC', LITE, 'LOWOOD')
    picture('h', -4.4, 12.6, 3.4, 1, 'HMWASH', 0, 160, 226, TRIM)
    picture('h', .2, 12.6, 3.4, 1, 'HMWASH', 0, 160, 226, TRIM)
    for x in (-3.4, .4):
        g.block(x, 15.6, x + 1.8, 16.6, 40, 200, 196, 'WFWOOD', LITE, 'WFOAK')
    g.room(-8, 15, -5, 18.4, 0, 136, 170, 'LMCONC', BEAM, 'HMCIND', special=1024)
    g.secret_door('v', -5, 16.2, 1.2, 'HMHINT', TRIM, h=0, floor='LMCONC', ceil=LITE)
    cast(g, (-6.8, 16, 83), (-7.4, 17.6, 2046), (-6, 17.7, 17))
    # the bar
    g.room(18, 12.6, 27, 20, 0, 208, 176, 'ROSUITF', BEAM, 'LOWOOD')
    g.gap('v', 18, 17.6, 1.8, 0, 152, 186, 'ROSUITF', LITE, 'LOWOOD')
    picture('h', 20.6, 12.6, 3.4, 1, 'HMBAR', 0, 168, 238)
    g.block(19.8, 14.6, 25, 15.2, 46, 208, 214, 'ROGRAN', LITE, 'WFOAK')
    for x in (20.6, 22, 23.4, 24.6):
        kit.layer(kit.octagon(*g.p(x, 15.7), 17), 32, 208, 190, 'ROSOFAT', BEAM, 'ROSOFA')
    g.block(19, 19, 21.2, 19.8, 124, 208, 214, TRIM, BEAM, 'LMGAME1')
    g.secret_door('v', 27, 17, 1, 'HMHINT', 'LOWOOD', h=0, floor='ROSUITF', ceil=LITE)
    gx, gy = g.p(29.8, 17.5)
    g.units(27*128 + 12, gy - 184, gx + 232, gy + 184, 0, 0, 160, TRIM, TRIM, 'LMGOLDW')
    g.units(27*128 + 12, gy - 48, gx - 224, gy + 48, 0, 128, 220, 'LMGOLDF', DARK, 'LMGOLDW')
    gold_room(kit.layer, kit.obj, gx, gy, 0, w=448, h=352, facing=180)

    # --------------------------------- music room: the double and three amps
    finish(g, 11, 0, 'HCGATE', 'LM21C')
    for i, (x, y) in enumerate(((5, 5.6), (11, 10), (17, 5.6))):
        kit.layer(kit.octagon(*g.p(x, y), 151), 0, 216, 229, 'HCAMP', BEAM, TRIM,
                  id=111 + i, xpanningfloor=(160 - x*128) % 320, ypanningfloor=round(160 - y*128) % 320)
        g.put(x, y, TARGET, arg0=i)
    for x, face in ((3, 'w'), (19, 'e')):
        panel(g, x, 5.6, 'LM21B', face, 18, light=183)
        g.put(x + (2 if x == 3 else -2), 2.5, MED)
        g.put(x + (3 if x == 3 else -3), 9.8, SHELL)
    # Closets behind the walls. Each broken amp opens one.
    for tag, (a, b, c, d), (o, x, y) in ((71, (-1.6, 8.4, 3, 11.6), ('v', 3, 9)), (72, (12.6, -3.4, 17.6, 0), ('h', 14.6, 0)),
                                         (73, (19, 8.4, 23.6, 11.6), ('v', 19, 9))):
        g.room(a, b, c, d, 0, 160, 120, 'LMCONC', 'ROTRUSS', 'WFBRICK')
        g.shutter(o, x, y, 2, tag, 'HCGATE', floor='LMCONC', ceil=LITE)
    g.put(7.5, 1.5, 12049)
    for r, t in ((143, 'WFGOLD'), (122, DARK), (98, 'HCRECORD')):
        kit.layer(kit.octagon(*g.p(11, 4.5), r), 12, 216, 207, t, LITE, TRIM,
                  **({'ypanningfloor': 64} if t == 'HCRECORD' else {}))
    g.put(11, 4.5, ECHO)

    # -------------------------------------------------------------- cast
    # Everyone behind the fence and the closet shutters comes out hunting.
    for x, y, what in ((-20, 26, BRO), (-20, 27.4, COP), (-20.4, 28.8, BRO), (-19.2, 29.2, CART), (-19.2, 25.8, LEAD), (-20.6, 27.4, KNIGHT),
                       (.6, 9.2, BRO), (.6, 10.8, COP), (-.6, 10, BRO), (1.8, 10, SMOKE),
                       (14, -1.4, KNIGHT), (16.4, -1.4, BRO), (15.4, -2.4, COP), (13.4, -2.6, LEAD),
                       (20.8, 9.2, KNIGHT), (21, 10.8, BRO), (22.4, 10, LEAD)):
        g.put(x, y, what)
    cast(g, (10, 50.6, 1), (8.6, 49.4, SHELL), (11.4, 49.4, ARMOR), (10, 46.2, AMMO),
         # street and front yard
         (25.4, 38.4, LEAD), (-6.6, 44.6, BRO), (18.6, 41.6, BRO), (26.2, 41.4, CART), (24.6, 41.6, BRO), (13.4, 42.2, COP), (-6.8, 45, MED), (27.2, 45, SHELL),
         # garage
         (20.4, 37.2, WINE), (25.2, 36.6, BRO), (19, 40.6, CART), (26, 40.6, LEAD), (18, 37.6, 2001), (21, 42, MED), (22, 35.4, AMMO),
         # living room
         (6.4, 37, BRO), (13, 36.6, LEAD), (15.6, 38.6, COP), (12.4, 37.6, BRO), (9, 36, SMOKE), (6.6, 39.6, CAKE), (15.8, 42.2, SHELL),
         # bedroom
         (-3, 36.6, WINE), (0, 40, BRO), (-1.4, 37.4, RACER), (-3.8, 39.2, 2003), (.4, 42.2, MED), (-5, 42, SHELL), (2, 35, AMMO),
         # kitchen
         (5, 32.6, COP), (12, 32, BRO), (15.2, 27.4, WINE), (8.6, 27.2, LEAD), (7, 29.6, CAKE), (16, 33.2, MED), (13.8, 29.8, AMMO), (4, 27, SHELL),
         # backyard
         (-.4, 32.8, BRO), (-3.6, 25, RACER), (-9.4, 27.3, WINE), (-15.8, 24.4, BRO), (-15.6, 30, LEAD), (-7, 32.4, COP), (-5, 21.6, BRO),
         (-12, 32.8, CART), (-16, 33, MED), (1.4, 21, SHELL), (-12, 18.4, SMOKE), (-15.6, 18.6, SHELL), (-15.6, 17.2, 2002), (-11.8, 17.2, MED),
         (1.2, 25.4, AMMO),
         # rec room, laundry, bar
         (7, 14, BRO), (15, 14, LEAD), (6, 18.8, COP), (16, 18.6, BRO), (5, 13, SMOKE), (13.4, 18.6, SHELL), (8.4, 19.2, MED),
         (-2, 14.4, RACER), (2.6, 15, BRO), (-1.6, 13.6, KNIGHT), (-3.6, 18.8, WINE), (1.4, 19, CART), (-4.2, 14, SHELL), (3.2, 13.8, AMMO), (-1.4, 19.3, MED),
         (22, 13.8, WINE), (24.6, 13.6, BRO), (20.4, 16.9, RACER), (25.6, 18.6, COP), (26.3, 13.4, SHELL), (22.4, 14.9, CAKE), (24, 19.2, MED), (26, 19.4, NAIL),
         # music room
         (4.3, 10.6, SHELL), (17.6, 10.8, MED), (11, 7, CAKE), (8, 4, SHELL), (14, 4, MED), (5, 1.4, COP), (17, 1.4, LEAD), (15.4, 9, SMOKE), (6.6, 9, RACER), (7.6, 8, BRO), (14.4, 8, BRO),
         (3.8, 3.6, 2046), (18.2, 3.6, AMMO))
