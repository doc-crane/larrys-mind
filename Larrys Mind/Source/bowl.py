"""MAP18, Gutterball: Poplar Creek Bowl, league night.

The alley on Higgins Road in Hoffman Estates, with its lanes, a sports bar and
a kitchen. The rooms are arranged for the game, not measured from the building.
Drawn on the gridkit grid (128 units a square, y grows south).

Route: parking lot, lobby (or through the laundry and pro shop), concourse.
Lane 13 has no power. The staff key is on the lounge stage. It opens the pin
deck, whose breaker raises the lane 13 rack (tag 72) and the east return
shutter (also 72). Bowl the strike to open the exit (70) and the arcade (71).

HomePin, HomeBall and HomeShow in home.zs hold lane 13's position. Keep its
centre at x 11 with the approach at y 11.4 and the head pin at y 4.1.
"""
from random import Random
from secret import gold_room

PANEL, BRICK, CARP, LANE = 'PKPANEL', 'PKBRICK', 'PKCARP', 'PKLANE'
CEIL, LITE, SKY, TRIM = 'OHCEIL', 'LOLITE', 'F_SKY1', 'RMPIPE'
EXIT, ARCADE, POWER, STAGE = 70, 71, 72, 74

# One full picture per face; anything narrower than half of it gets plain trim.
FACES = {'PKSHOES': (128, 128), 'PKBALLS': (128, 96), 'PKPINS': (128, 128), 'PKWASH': (192, 96),
         'PKSHOP': (192, 128), 'PKPYLON': (256, 224), 'PKDOOR': (256, 128), 'PKBLUE': (256, 128),
         'PKGATE': (384, 192), 'PKHINT': (128, 128), 'PKRACKX': (384, 192), 'PKPRO': (256, 64),
         'PKWASHS': (256, 64), 'PKSIGN': (768, 128), 'PKPANEL': (128, 128),
         'PKPOOL': (128, 40)}


# Backlit signs keep their own brightness at dusk.
LIT = {'PKSIGN', 'PKPYLON', 'PKPRO', 'PKWASHS', 'PKLOUNG', 'PKMASK', 'PKGATE'}


def fit_faces(side, here, there, length):
    """Fit whole pictures to furniture, doors and paneled walls."""
    if LIT & {side.get('texturemiddle'), side.get('texturetop'), side.get('texturebottom')}:
        side.update(light=250, lightabsolute=True)
    parts = {'mid': ('texturemiddle', here['heightceiling'] - here['heightfloor'])}
    if there is not None:
        parts = {'bottom': ('texturebottom', there['heightfloor'] - here['heightfloor']),
                 'top': ('texturetop', here['heightceiling'] - there['heightceiling'])}
    for part, (key, rise) in parts.items():
        name = side.get(key)
        if name not in FACES or rise <= 0 or not length:
            continue
        width, height = FACES[name]
        if name == PANEL:
            # Paneling covers any width. Keep the rail at one height.
            if part == 'mid':
                side['scaley_mid'] = round(height / rise, 6)
            continue
        if length < width * .5:
            side[key] = 'WFWOOD' if name in ('PKSHOES', 'PKBALLS', 'PKSHOP') else TRIM
            continue
        side['scalex_' + part] = round(width * max(1, round(length / width * height / rise)) / length, 6)
        side['scaley_' + part] = round(height / rise, 6)


def lanes(g):
    from home import (panel, sign, finish, cast, PIN, COP, CART, BRO, NAIL, LEAD, SMOKE, RACER, WINE,
                      MED, SHELL, AMMO, ARMOR, CAKE, PALM, LIGHTS)
    g.route = [(11, 41), (11, 34), (11, 29), (6.5, 24), (11, 16), (-5, 25), (-10, 24), (-11, 17), (-11, 5),
               (0, -4), (11, -5), (28, -4), (33, 8), (33, 17), (11, 12)]
    kit = g.kit
    CONC = 'LMCONC'

    def picture(o, x, y, n, side, tex, z, hgt, light=236, frame='LOWOOD'):
        g.plaque(o, x, y, n, side, tex, z, hgt, frame, light, 'WFWOOD', LITE)

    def lamps(x0, y0, x1, y1, n, h, c, floor, light, wall, along='x', size=.45):
        """Fluorescent troughs with a pool of light under each."""
        for k in range(n):
            t = (k + .5) / n
            if along == 'x':
                a, b, X, Y = x0 + (x1-x0)*t - size, y0, x0 + (x1-x0)*t + size, y1
            else:
                a, b, X, Y = x0, y0 + (y1-y0)*t - size, x1, y0 + (y1-y0)*t + size
            g.block(a, b, X, Y, h, c, light, floor, LITE, wall)

    # ------------------------------------------------------- parking lot
    rng = Random(1963)
    g.units(-19*128, -49*128, 41*128, -32*128, 0, 448, 150, 'ILGRASS', SKY, 'LMCEDAR')
    g.room(-13, 32, 35, 43, 0, 448, 162, 'ILROAD', SKY, BRICK, walls=False)
    for y in (45, 47.2):
        for i in range(29):
            g.put(-17 + 2*i + rng.uniform(-.25, .25), y + rng.uniform(-.3, .3), 12022 if rng.randrange(4) == 0 else 12021)
    for x in (-15.2, 37.2):
        for y in (33.5, 36, 38.5, 41):
            g.put(x + rng.uniform(-.2, .2), y, 12021)
    # The sky steps down over the sidewalk so the brick stops at a roofline.
    g.block(-12.9, 32.05, 34.9, 34, 8, 264, 176, 'ILCURB', SKY, BRICK)

    def canopy(x0, x1, tex, c):
        g.block(x0, 32.05, x1, 33.5, 8, c, 226, 'ILCURB', LITE, 'WFWOOD')
        kit.sign(*g.p(x0, 33.5), *g.p(x1, 33.5), tex)

    canopy(8, 14, 'PKSIGN', 136)
    canopy(21, 23, 'PKPRO', 200)
    canopy(29.5, 31.5, 'PKWASHS', 200)
    g.plaque('h', -5, 32, 2, 1, 'PKLOUNG', 120, 64, 'WFWOOD', 250, TRIM, TRIM)
    for row, y in enumerate((36.6, 40)):
        for i, x in enumerate((-10.5, -7, -3.5, 0, 3.5, 18.5, 22, 30.5)):
            g.block(x - 1.55, y - 1, x - 1.5, y + 1, 0, 448, 170, 'ILWHITE', SKY, TRIM)
            if (i + row) % 3 != 2:
                g.put(x, y, 12121, 90, arg0=(i + 2*row) % 4)
    g.block(25.2, 37.6, 27.2, 37.95, 224, 448, 236, 'WFWOOD', SKY, 'PKPYLON')
    for x in (-10.4, -7.8, 2.2, 15.6):
        picture('h', x, 32, 1, 1, 'PKPOST', 48, 96, 244, 'WFWOOD')
    for x in (-12, -9, -1, 1.4, 7, 14.6, 17.6, 25.4, 34.2):
        g.block(x, 32.094, x + .3, 32.4, 240, 264, 170, 'ILCURB', SKY, BRICK)
    # Pools of light under the lot lamps.
    for x in (-8.75, -1.75, 6, 16.2, 32):
        kit.layer(kit.octagon(*g.p(x, 38.3), 190), 0, 448, 192, 'ILROAD', SKY, BRICK)
        kit.layer(kit.octagon(*g.p(x, 38.3), 9), 210, 448, 220, 'WFGOLD', SKY, 'ILCURB')

    # ------------------------------------------------- lobby and concourse
    g.room(4, 22, 18, 32, 8, 184, 184, CARP, CEIL, PANEL)
    g.room(-13, 15, 35, 22, 32, 224, 186, CARP, CEIL, PANEL)
    g.room(-9, 2, 31, 15, 0, 256, 164, LANE, CEIL, PANEL)

    def steps(x, n, low=8, y=22):
        """Up from a street-level room at y to the concourse."""
        g.gap('h', x, y, n, 32, 160, 206, CARP, LITE, 'LOWOOD')
        for k, h in enumerate((24, 16)):
            g.block(x, y + .094 + .3*k, x + n, y + .394 + .3*k, h, 184, 200, 'WFWOOD', CEIL, 'WFOAK')

    steps(5, 3); steps(14, 3)
    g.door('h', 10, 32, 2, 'PKDOOR', h=8, light=236, floor='ILCURB', ceil=LITE, jamb='WFWOOD')
    g.block(10, 26, 12, 27, 88, 184, 220, 'WFWOOD', LITE, 'PKSHOP')
    for x in (4.9, 17.1):
        g.put(x, 31, PALM)
        g.block(x - .5, 28.6, x + .5, 30.2, 30, 184, 184, 'ROSOFAT', CEIL, 'ROSOFA')

    # Down to the lanes: five broad openings with columns between them.
    for x in (-8, 0, 8, 16, 24):
        g.gap('h', x, 15, 6, 32, 208, 206, CARP, LITE, 'LOWOOD')
        g.block(x, 14.55, x + 6, 14.906, 16, 256, 190, 'WFWOOD', CEIL, 'WFOAK')
    lamps(-12, 16.2, 34, 16.5, 12, 32, 224, CARP, 216, 'LOWOOD', size=.9)
    lamps(-12, 20.6, 34, 20.9, 12, 32, 224, CARP, 216, 'LOWOOD', size=.9)
    lamps(5, 28.2, 17, 31.4, 3, 8, 184, CARP, 214, 'LOWOOD', size=.25)
    # Benches, trophy cases and a bank of coin games break up the long walk.
    for x in (-9.6, 5.4, 16.8, 25.6):
        g.block(x - .9, 18.7, x + .9, 19.2, 54, 224, 196, 'ROSOFAT', CEIL, 'ROSOFA')
    g.block(32.4, 21.2, 34.8, 21.906, 128, 224, 214, TRIM, CEIL, 'LMGAME1')
    for x in (-3.4, 9.2, 20):
        picture('h', x + .4, 22, 1.5, -1, 'PKSHOP', 48, 128, 240)
    # Shoe counter. The clerk's side is open at both ends.
    g.block(8, 17.3, 14, 17.8, 72, 224, 214, 'ROGRAN', CEIL, 'PKPANEL')
    g.block(8.5, 19.3, 13.5, 19.8, 160, 224, 226, 'WFWOOD', CEIL, 'PKSHOES')
    for x in (0, 22):
        g.block(x - 1.5, 18, x + 1.5, 18.5, 116, 224, 206, 'WFWOOD', CEIL, 'PKBALLS')
    for x in (-5, 28):
        kit.layer(kit.octagon(*g.p(x, 18.5), 62), 68, 224, 208, 'WFOAK', CEIL, 'LOWOOD')

    # ------------------------------------------------- behind the pins
    g.room(-13, -7, -9, 15, 0, 224, 164, CONC, CEIL, 'WFBRICK')
    g.room(31, -7, 35, 15, 0, 224, 164, CONC, CEIL, 'WFBRICK')
    g.room(-9, -7, 31, 0, 0, 224, 172, CONC, 'ROTRUSS', 'WFBRICK')
    lamps(-8, -2.6, 30, -2.35, 10, 0, 216, CONC, 224, 'C3STEEL', size=.8)
    for x in (-13, 31):
        g.block(x + .094, 9, x + 3.906, 14.906, 32, 224, 168, CONC, CEIL, 'WFBRICK')
        for k in range(3):
            g.block(x + .094, 9 - .5*(k+1), x + 3.906, 9 - .5*k, 24 - 8*k, 224, 164, CONC, CEIL, 'WFBRICK')
    g.door('h', -12, 15, 2, 'PKBLUE', 130, h=32, floor=CARP, ceil=LITE)
    g.shutter('h', 32, 15, 2, POWER, 'LMSHUT', h=32, floor=CARP, ceil=LITE)
    for x in (-9, 31):
        g.gap('v', x, -5.4, 4, 0, 168, 176, CONC, LITE, TRIM)
    for i in range(13):
        x = -7 + 3*i
        g.block(x - 1.05, -1.5, x + 1.05, -.094, 134, 224, 168, 'RMDECK', 'ROTRUSS', 'PKPINS')
    # Catwalk to the breaker, up at either end.
    g.block(0, -6.906, 22, -5.5, 64, 224, 190, 'LMGRATE', 'ROTRUSS', 'C3STEEL')
    for k in range(4):
        g.block(-.5*(k+1), -6.906, -.5*k, -5.5, 48 - 16*k, 224, 184, 'LMGRATE', 'ROTRUSS', 'C3STEEL')
        g.block(22 + .5*k, -6.906, 22.5 + .5*k, -5.5, 48 - 16*k, 224, 184, 'LMGRATE', 'ROTRUSS', 'C3STEEL')
    g.block(10, -6.906, 12, -5.5, 64, 224, 250, 'LMGRATE', LITE, 'C3STEEL')
    g.plaque('h', 10.5, -7, 1, 1, 'PKBRKR', 80, 96, TRIM, 252, TRIM, TRIM, special=(11, POWER, 24))
    # Racks of house balls for cover, and spilled lane oil that slides.
    for x in (-4.5, 3.5, 17, 25.5):
        g.block(x - 1, -3.9, x + 1, -3.3, 100, 224, 160, 'WFWOOD', 'ROTRUSS', 'PKBALLS')
    for x in (7.2, 14.8):
        kit.layer(kit.octagon(*g.p(x, -3.4), 150), 0, 224, 186, 'ROGRAN', 'ROTRUSS', TRIM, frictionfactor=.99)
    for x in (-8, 30):
        g.put(x, -6.2, 2035); g.put(x, -5.7, 2035)

    # ------------------------------------------------------------- lanes
    for i in range(13):
        x = -7 + 3*i
        g.block(x-1.35, 2.1, x+1.35, 11.4, -5, 256, 150, 'NRGUT', CEIL, TRIM)
        g.block(x-1.16, 2.1, x+1.16, 11.4, 0, 256, 226 if i == 6 else 182, LANE, LITE if i == 6 else CEIL, 'WFOAK')
        for dx in (-.65, -.33, 0, .33, .65):
            y = 9.1 + abs(dx)
            g.block(x+dx-.05, y, x+dx+.05, y+.18, 0, 256, 206, 'WFWOOD', CEIL, TRIM)
        if i % 2 == 0 and i != 6:
            # Ball return and settee shared by the pair.
            g.block(x+1.05, 11.8, x+1.95, 12.3, 44, 256, 190, 'WFWOOD', CEIL, 'PKBALLS')
        if i != 6:
            g.block(x-.95, 13.15, x+.95, 13.5, 27, 256, 178, 'ROSOFAT', CEIL, 'ROSOFA')
            g.block(x-.95, 13.5, x+.95, 13.65, 52, 256, 178, 'ROSOFAT', CEIL, 'ROSOFA')
    lamps(-8.5, 3, 30.5, 3.5, 13, 0, 256, LANE, 232, TRIM, size=1.1)
    # The mural hangs over every pin deck. Lane 13's section reaches out to
    # the rack that stays down until the breaker is thrown.
    g.block(-8.906, 2.094, 30.906, 2.7, 0, 192, 206, LANE, LITE, TRIM)
    g.block(9.65, 2.094, 12.35, 5, 0, 192, 240, LANE, LITE, TRIM)
    for a, b, y in ((-8.906, 9.65, 2.7), (9.65, 12.35, 5), (12.35, 30.906, 2.7)):
        kit.sign(*g.p(a, y), *g.p(b, y), 'PKMASK')
    g.block(9.65, 4.5, 12.35, 4.72, 0, 0, 230, LANE, LITE, TRIM, id=POWER)
    kit.doors[POWER] = ('PKGATE', 0)
    for i in range(12):
        x = -7 + 3*i
        if i != 6:
            panel(g, x, 2, 'PKRACK', light=226)
    for row in range(4):
        for j in range(row+1):
            g.put(11 + (j-row*.5)*.36, 4.1-row*.36, PIN)
    finish(g, 11, 2, 'LM18B')
    g.block(9.64, 11.4, 12.36, 13.2, 0, 256, 249, 'HCBOWL', LITE, TRIM)
    # Lane 40's rack is dark. Walk down and lift it.
    g.room(27.5, .35, 30.5, 2, 0, 160, 214, CARP, LITE, PANEL, special=1024)
    g.secret_door('h', 27.5, 2, 3, 'PKRACKX', TRIM, floor=LANE, ceil=LITE)
    cast(g, (29, 1.1, 2013), (28.2, 1.1, SHELL), (29.8, 1.1, 2046))

    # ------------------------------------------------------ lounge, stage
    g.room(-12, 22, 4, 32, 8, 168, 138, CARP, 'LMVELV', PANEL)
    g.gap('v', 4, 25, 3, 8, 144, 176, CARP, LITE, 'LOWOOD')
    steps(-7, 3)
    g.plaque('v', 4, 28.6, 2, 1, 'PKLOUNG', 72, 64, 'LOWOOD', 250, TRIM, TRIM)
    g.block(-7.5, 29.2, .5, 29.7, 50, 168, 190, 'ROGRAN', 'LMVELV', 'LOWOOD')
    g.block(-7, 31.3, 0, 31.9, 104, 168, 214, 'WFWOOD', LITE, 'PKSHOP')
    for x in (-6, -4, -2):
        kit.layer(kit.octagon(*g.p(x, 28.6), 17), 34, 168, 170, 'ROSOFAT', 'LMVELV', 'ROSOFA')
    lamps(-7.2, 28.2, .4, 28.9, 4, 8, 168, CARP, 196, 'LOWOOD', size=.3)
    for x, y in ((-5.6, 26.2), (-1.6, 25.6)):
        g.block(x - .95, y - .62, x + .95, y + .62, 8, 168, 214, CARP, LITE, 'LOWOOD')
        g.block(x - .8, y - .42, x + .8, y + .42, 44, 168, 220, 'WFWOOD', LITE, 'PKPOOL')
        g.block(x - .68, y - .3, x + .68, y + .3, 42, 168, 226, 'HCGREEN', LITE, 'WFOAK')
    picture('v', -12, 23, 2, 1, 'PKLOUNG', 88, 64, 250)
    g.block(-11.906, 22.094, -8.6, 26, 24, 168, 232, 'WFWOOD', LITE, 'LOWOOD')
    trip = dict(special=11, arg0=STAGE, arg1=48, playercross=True)
    kit.sign(*g.p(-8.6, 22.094), *g.p(-8.6, 26), None, trip)
    g.room(-15.6, 26.2, -12, 28.6, 8, 168, 120, CONC, CEIL, TRIM)
    g.shutter('v', -12, 26.7, 1.6, STAGE, 'LOWOOD', h=8, floor=CARP, ceil=CEIL, jamb='LOWOOD')
    g.put(-10.6, 23.8, 5)
    # The panel behind the west end of the bar.
    g.room(-15.8, 29.6, -12, 30.8, 8, 136, 170, 'LMGOLDF', 'LMVELV', 'LOWOOD')
    g.secret_door('v', -12, 29.7, 1, 'PKHINT', 'LOWOOD', h=8, floor=CARP, ceil='LMVELV')
    gx, gy = g.p(-17.5, 30.2)
    gold_room(kit.layer, kit.obj, gx, gy, 8, w=448, h=352, facing=0)
    g.units(gx + 224, gy - 48, gx + 260, gy + 48, 8, 136, 220, 'LMGOLDF', 'LMVELV', 'LMGOLDW')

    # -------------------------------------------- snack bar, west side
    g.room(-21, 15, -13, 22, 32, 192, 204, 'WFTILE', LITE, 'WFBRICK')
    g.gap('v', -13, 17, 3.4, 32, 168, 214, 'WFTILE', LITE, 'LOWOOD')
    g.block(-16.4, 15.094, -15.8, 20, 72, 192, 214, 'ROGRAN', LITE, 'WFOAK')
    for y in (15.9, 18.3):
        picture('v', -21, y, 2, 1, 'PKPIZZA', 32, 128, 240)
    kit.layer(kit.octagon(*g.p(-14.4, 20.9), 40), 66, 192, 212, 'WFOAK', LITE, 'LOWOOD')

    # ------------------------------------------- pro shop and laundry
    g.room(18, 22, 26, 32, 8, 168, 206, 'WFOAK', LITE, PANEL)
    g.gap('v', 18, 25, 3, 8, 144, 206, CARP, LITE, 'LOWOOD')
    g.gap('h', 21, 32, 2, 8, 136, 224, 'ILCURB', LITE, BRICK)
    for x in (18.6, 23.6):
        g.gap('h', x, 32, 1.8, 48, 120, 224, 'WFWOOD', LITE, BRICK)
    for x in (18.7, 22.6):
        picture('h', x, 22, 3, 1, 'PKSHOP', 8, 160, 238)
    g.block(20.4, 26.4, 23.6, 27.2, 64, 168, 222, 'WFWOOD', LITE, 'PKBALLS')
    g.room(26, 22, 35, 32, 8, 168, 212, 'WFTILE', LITE, 'WFBRICK')
    g.gap('v', 26, 28.4, 2.4, 8, 136, 212, 'WFTILE', LITE, 'LOWOOD')
    g.gap('h', 29.5, 32, 2, 8, 136, 224, 'ILCURB', LITE, BRICK)
    for x in (26.8, 32.2):
        g.gap('h', x, 32, 2, 48, 120, 224, 'WFWOOD', LITE, BRICK)
    for x in (28.4, 32):
        g.block(x - .4, 24, x + .4, 28, 76, 168, 212, 'WFWOOD', LITE, 'PKWASH')
    g.block(34.2, 24, 34.906, 28, 100, 168, 206, 'WFWOOD', LITE, 'PKWASH')
    g.door('h', 29, 22, 2, 'LOWOOD', h=32, floor=CARP, ceil=LITE)
    for k, h in enumerate((24, 16)):
        g.block(29, 22.094 + .3*k, 31, 22.394 + .3*k, h, 168, 210, 'WFWOOD', LITE, 'WFOAK')
    g.room(35, 28.8, 38, 31.4, 8, 136, 190, CONC, LITE, 'WFBRICK', special=1024)
    g.secret_door('v', 35, 29.4, 1.5, 'PKWASH', TRIM, h=8, floor='WFTILE', ceil=LITE)
    cast(g, (36.8, 30.1, 2019), (36, 29.4, 2046), (36, 30.8, 2046))

    # ------------------------------------------------------------ arcade
    g.room(35, 15, 43, 22, 32, 256, 157, CARP, CEIL, 'HCGRID', special=1024)
    g.shutter('v', 35, 17.6, 2, ARCADE, 'HCARCADE', h=32, floor=CARP, ceil=CEIL)
    panel(g, 39, 15, 'LM18C', z=32, special=244)
    for x in (36.6, 41.4):
        g.block(x-.45, 16.4, x+.45, 17.9, 128, 256, 211, TRIM, CEIL, 'LMGAME1')
    g.block(37.6, 20.4, 40.4, 21, 124, 256, 211, TRIM, CEIL, 'LMGAME1')

    # -------------------------------------------------------------- cast
    cast(g, (11, 41.6, 1), (9.5, 40.6, SHELL), (12.5, 40.6, ARMOR), (11, 37.6, AMMO),
         # lot
         (14.5, 34.8, BRO), (5, 34.9, LEAD), (-6, 34.6, BRO), (24.4, 34.8, LEAD), (32.6, 35.5, RACER),
         (-11, 34.8, WINE), (28.4, 40.8, SHELL), (-11.8, 41.8, 82), (-10.8, 41.8, SHELL), (33.8, 41.8, MED),
         # lobby
         (7, 28, BRO), (15, 28, BRO), (12.8, 24.8, LEAD), (9, 24.6, COP), (16.6, 24.6, SHELL), (5.2, 24.6, MED),
         # pro shop and laundry
         (19.6, 24.4, WINE), (24.6, 25, LEAD), (22, 28.6, BRO), (24.8, 30.4, NAIL), (19.2, 30.6, AMMO),
         (22, 24.6, AMMO), (27.2, 25, COP), (30.2, 25.8, CART), (33.2, 23.4, SMOKE), (33.4, 29.8, BRO),
         (27.2, 23.2, MED), (30.2, 24, SHELL),
         # concourse
         (-1, 20.4, LEAD), (3, 17, BRO), (6, 16.4, BRO), (11, 18.5, SHELL), (10, 18.5, 2001), (17, 16.6, COP),
         (19.4, 20.4, WINE), (25, 16.8, LEAD), (31, 19, SMOKE), (-7.4, 16.8, RACER), (26, 20.6, CART),
         (12.6, 20.7, MED), (33.8, 20.8, SHELL), (-3, 16.4, AMMO), (15.4, 18.6, CAKE),
         # snack bar
         (-18.6, 17.5, WINE), (-19, 20.4, CART), (-14.4, 16.6, BRO), (-17.4, 15.9, 2002), (-19.8, 21.3, MED),
         (-17.3, 19, CAKE), (-14, 21.4, AMMO),
         # lounge
         (-3.4, 24, WINE), (-7.4, 25, BRO), (2, 23.2, COP), (-4, 30.5, SMOKE), (-9.6, 28.4, RACER),
         (2.8, 30.8, LEAD), (-1, 30.5, SHELL), (3.2, 22.8, MED), (-11.2, 31.2, SHELL), (-9.6, 23, 2018),
         (-13.2, 27.4, CART), (-14.2, 26.9, BRO), (-14.2, 28, BRO), (-15, 27.4, SMOKE),
         # lanes
         (-7, 8, BRO), (-4, 5, COP), (-1, 9, BRO), (2, 4.6, SMOKE), (5, 7, LEAD), (8, 9.8, BRO), (14, 8.4, BRO),
         (17, 5, RACER), (20, 9, LEAD), (23, 4.4, SMOKE), (26, 7.6, COP), (29, 9.4, BRO), (-1, 13, CART),
         (21.5, 13, CART), (-8.3, 14, MED), (30.3, 14, MED), (-4, 3.6, AMMO), (26, 3.6, SHELL), (5, 3.6, SHELL),
         (17, 3.4, 2046), (-7, 3.4, 2003),
         # service halls
         (-11, 11, LEAD), (-10.4, 4, BRO), (-12, 1, COP), (-11, -4.4, RACER), (-12.4, 13.8, SHELL), (-9.8, 7.2, MED),
         (32.2, 11, CART), (33.8, 12.2, CART), (33, 13.4, RACER), (32.4, 3, BRO), (33.6, 1, BRO), (33, -4.4, SMOKE),
         (34.2, 5.4, MED), (32, 6.4, SHELL),
         # pin deck
         (-6, -4.9, BRO), (-2, -2.6, LEAD), (1.8, -4.6, CART), (5.6, -2.4, WINE), (4, -6.2, COP), (8, -6.2, LEAD),
         (15, -6.2, COP), (18.5, -6.2, SMOKE), (11, -3.2, RACER), (17, -2.5, WINE), (20.5, -4.6, CART),
         (23.6, -2.6, LEAD), (28.4, -3.4, RACER), (27.6, -5.6, BRO), (1.4, -2.4, SHELL), (13, -2.3, MED),
         (22, -2.4, SHELL), (12.6, -6.2, 8), (29.6, -1.9, MED), (-7.8, -2.2, AMMO), (9.6, -6.3, MED),
         # arcade
         (39, 18.6, 2013), (36, 21.2, 17), (42, 21.2, 17), (42, 16, MED))
