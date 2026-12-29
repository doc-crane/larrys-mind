"""MAP19, The Last Drive-In: the 53 Drive-In on Hicks Road, Palatine.

It opened in 1960, grew to three screens, ran a flea market by day and horror
marathons until dawn, and closed in 1986. The lots are arranged for the game.
Drawn on the gridkit grid (128 units a square, y grows south).

Route: Hicks Road, ticket booth, main lot. The blue key is in the playground
under the big screen. HomeShow empties the restrooms (73, 74)
once the player has it. The key opens the
projection stairs in the snack bar. Lighting that projector drops the gate to
the Swap-O-Rama lot (71), the one there drops the gate to the marathon lot
(72), and the third opens the big screen (70). HomeTarget.LightUp in home.zs
runs the gates (71 + n) and puts the pictures on the screens (lines 80 + n).
"""
from random import Random
from secret import gold_room

CEIL, LITE, SKY, TRIM = 'OHCEIL', 'LOLITE', 'F_SKY1', 'RMPIPE'
TOP, FACADE = 832, 296          # open sky, and sky stepped down at the snack bar
EXIT, WEST, EAST, MEN, WOMEN, VAN, CANOPY = 70, 71, 72, 73, 74, 90, 91
ROOF = 144
LOT, TAR, BRICK = 'LMGRAVL', 'ILROAD', 'HCTRIM'

FACES = {'DISCR0': (320, 160), 'DITWR': (128, 128), 'DIOFFC': (320, 112), 'DIBOOT': (192, 128), 'DISNAK': (512, 80),
         'DISWAP': (256, 144), 'DIGATE': (256, 104), 'DIMEN': (128, 128), 'DIWOM': (128, 128), 'DIBLUE': (128, 128),
         'DICNTR': (128, 48), 'DIMENU': (384, 160), 'DIREEL': (128, 128), 'DIHINT': (128, 128), 'DIPOLE': (24, 56),
         'DIFLEA': (160, 48), 'DIVAN': (288, 112), 'DIMGR': (128, 24), 'HCTRIM': (192, 128), 'HCFILM': (192, 128),
         'RFCURT': (180, 196)}
LIT = {'DISNAK', 'DIBOOT', 'DIMENU', 'DISCR0'}


def fit_faces(side, here, there, length):
    """Fit whole pictures to signs, trucks, tables and screens."""
    if here.get('id') == VAN:
        side['texturebottom'] = 'C3STEEL'     # inside the parcel truck
        return
    if side.get('texturetop') == 'DIPYLN':
        # The see-through roof sign hangs in the open above the canopy.
        side.update(texturetop='-', texturemiddle='DIPYLN', offsety_mid=ROOF + 22, light=250, lightabsolute=True)
        return
    parts = {'mid': ('texturemiddle', here['heightceiling'] - here['heightfloor'])}
    if there is not None:
        parts = {'bottom': ('texturebottom', there['heightfloor'] - here['heightfloor']),
                 'top': ('texturetop', here['heightceiling'] - there['heightceiling'])}
    for part, (key, rise) in parts.items():
        name = side.get(key)
        if name not in FACES or rise <= 0 or not length:
            continue
        if name == 'DIVAN' and length < 180:
            name = side[key] = 'DIVANB'
        width, height = FACES.get(name, (112, 112))
        if name in ('DISWAP', 'DISNAK', 'DISCR0', 'DIMENU') and length < width * .4:
            side[key] = {'DISCR0': 'DITWR', 'DISWAP': 'WFWOOD'}.get(name, TRIM)
            continue
        if name == 'DITWR':
            continue
        if name in LIT:
            side.update(light=250 if name != 'DISCR0' else 205, lightabsolute=True)
        if name == BRICK:
            # Bulbs keep their spacing on every length of wall.
            side['scaley_' + part] = round(height / rise, 6)
            continue
        side['scalex_' + part] = round(width * max(1, round(length / width * height / rise)) / length, 6)
        side['scaley_' + part] = round(height / rise, 6)


def drivein(g):
    from home import (panel, sign, finish, cast, TARGET, COP, CART, BRO, GULL, KNIGHT, NAIL, LEAD, SMOKE, RACER, WINE,
                      MED, SHELL, AMMO, ARMOR, CAKE, LIGHTS)
    g.route = [(12, 48), (12, 38), (12, 30), (12, 20), (12, 12), (12, 30), (23, 33), (23, 38), (28, 40), (28, 36),
               (0, 28), (-10, 28), (-20, 22), (-10, 28), (12, 15), (33, 15), (44, 22), (33, 15), (12, 8)]
    kit = g.kit
    rng = Random(1960)

    def picture(o, x, y, n, side, tex, z, hgt, light=240):
        g.plaque(o, x, y, n, side, tex, z, hgt, TRIM, light, 'WFWOOD', LITE)

    def lot(x0, y0, x1, y1, light, floor=LOT):
        g.block(x0, y0, x1, y1, 0, TOP, light, floor, SKY, 'LMCEDAR')

    def solid(x0, y0, x1, y1, h, tex, top=TRIM, light=190, **kw):
        g.block(x0, y0, x1, y1, h, TOP, light, top, SKY, tex, **kw)

    def berm(x0, x1, y, light):
        """The ramp that tips each row of cars up at the screen."""
        for k, h in enumerate((6, 12, 18)):
            g.block(x0, y - 1 + .28*k, x1, y + 1.1, h, TOP, light + 4*k, LOT, SKY, LOT)

    def car(x, y, k):
        g.put(x, y, 12121, 90, arg0=k % 4)

    def pole(x, y):
        solid(x - .06, y - .05, x + .06, y + .05, 54, 'DIPOLE', light=210)

    # ------------------------------------------ fields, road and entrance
    g.units(-37*128, -56*128, 62*128, 0, 0, TOP, 150, 'ILGRASS', SKY, 'LMCEDAR')
    lot(-8, 46, 34, 51, 176, TAR)
    lot(8, 33, 16, 46, 186, TAR)
    lot(-6, 10, 30, 34, 172)
    lot(-32, 10, -7, 34, 168)
    lot(31, 10, 57, 34, 150)
    for y in (47.3, 49.7):
        g.block(-7.9, y - .04, 33.9, y + .04, 0, TOP, 190, 'ILWHITE', SKY, TRIM)
    for x in range(-7, 33, 3):
        g.block(x, 48.46, x + 1.3, 48.54, 0, TOP, 196, 'ILYELLOW', SKY, TRIM)
    # Trees stand well back so nothing grows in front of a screen.
    for x in range(-36, 62, 2):
        for y in (54.3, 52.6):
            g.put(x + rng.uniform(-.4, .4), y + rng.uniform(-.4, .4), 12022 if rng.randrange(5) == 0 else 12021)
        if not 5 < x < 19:
            for y in (8.4, 6.2):
                g.put(x + rng.uniform(-.4, .4), y + rng.uniform(-.4, .4), 12021)
    for y in range(11, 34, 2):
        for x in (-33.6, -35.4, 58.4, 60.4):
            g.put(x + rng.uniform(-.3, .3), y + rng.uniform(-.4, .4), 12021)
    for x in (*range(-31, 6, 2), *range(33, 57, 2)):
        for y in (36, 38.6, 42):
            if 2 < x < 8 and y > 36:
                continue                     # the gatehouse stands here
            g.put(x + rng.uniform(-.4, .4), y + rng.uniform(-.4, .4), 12022 if rng.randrange(4) == 0 else 12021)

    # The entrance, after a 1982 photo: a flat canopy over the lanes, two red
    # booths, the gatehouse, and the letter board standing on the roof.
    for a, b in ((8, 9.3), (10.7, 13.3), (14.7, 16)):
        g.block(a + .1, 34.2, a + .16, 38, 0, TOP, 206, 'ILYELLOW', SKY, TRIM)
        g.block(a + .1, 41.6, a + .16, 45.8, 0, TOP, 206, 'ILYELLOW', SKY, TRIM)
    g.block(8, 38.4, 16, 41.4, 0, TOP, 214, TAR, SKY, 'LMCEDAR', id=CANOPY)
    for x in (10, 14):
        g.block(x - .8, 38.8, x + .8, 41.1, 10, TOP, 220, 'ILCURB', SKY, 'ILCURB', id=CANOPY)
        solid(x - .6, 39.2, x + .6, 40.7, ROOF, 'DIBOOT', 'RMDECK', 236)
    lot(3.6, 38.2, 8.1, 42.2, 186, TAR)
    solid(4.4, 38.6, 7.9, 41, 118, 'DIOFFC', 'RMDECK', 214)
    # The canopy is a solid 3D floor. Its model sits out of sight in the void.
    a, b = -40*128, 0
    g.units(a, b, a + 64, b + 64, ROOF, ROOF + 22, 214, LITE, 'RMDECK', 'WFWOOD')
    kit.sign(a, b, a + 64, b, None, dict(special=160, arg0=CANOPY, arg1=1, arg2=0, arg3=255))
    g.block(10.2, 41.2, 13.8, 41.4, 0, TOP, 212, TAR, SKY, 'LMCEDAR', id=CANOPY)
    kit.sign(*g.p(10.2, 41.2), *g.p(13.8, 41.2), 'DIPYLN', dict(dontpegbottom=True))

    # ----------------------------------------------- main lot, screen one
    for y in (17, 21, 25, 29):
        for a, b in ((-5, 9.6), (14.4, 29)):
            berm(a, b, y, 172)
    n = 0
    for y in (17, 21, 25, 29):
        for x in (-4, -1.4, 1.2, 3.8, 6.4, 9, 15.2, 17.8, 20.4, 23, 25.6, 28.2):
            pole(x, y)
            n += 1
            if x not in (9, 28.2) and (n * 7 + y) % 5 not in (0, 3):
                car(x + 1.3, y, n)
    # The tower. The picture hangs over the playground and faces the lot.
    g.block(5, 5, 19, 10, 0, 192, 176, LOT, 'ROTRUSS', 'DITWR')
    kit.sign(*g.p(7, 10), *g.p(17, 10), 'DISCR0', dict(id=80))
    for x in (6.8, 16.9):
        g.block(x, 9.7, x + .3, 10, 192, 192, 176, TRIM, TRIM, 'WFWOOD')
    for x in (5.6, 18.1):
        for y in (6.6, 8.6):
            g.block(x, y, x + .35, y + .35, 192, 192, 176, TRIM, TRIM, 'WFWOOD')
    for x in (8, 12, 16):
        g.block(x - .6, 7.4, x + .6, 7.7, 0, 192, 214, LOT, LITE, TRIM)
    # Playground, sinking a little more every summer.
    g.block(6.4, 6.2, 17.6, 13.6, -10, TOP, 188, 'RFDIRT', SKY, 'BWDECK')
    g.block(6.4, 6.2, 17.6, 10, -10, 192, 184, 'RFDIRT', 'ROTRUSS', 'BWDECK')
    for x in (8, 12, 16):
        g.block(x - .6, 7.4, x + .6, 7.7, -10, 192, 226, 'RFDIRT', LITE, TRIM)
    kit.layer(kit.octagon(*g.p(8.6, 12), 128), -26, TOP, 176, 'RFDIRT', SKY, 'BWDECK')
    kit.layer(kit.octagon(*g.p(8.6, 12), 78), -8, TOP, 206, 'RMDECK', SKY, 'DIMGR')
    kit.layer(kit.octagon(*g.p(8.6, 12), 9), 34, TOP, 214, 'WFGOLD', SKY, 'WFGOLD')
    # Slide: steps up from the west, chute down to the east.
    for k in range(4):
        solid(13.4 + .3*k, 11.6, 13.7 + .3*k, 12.4, 6 + 16*k, 'WFRED', 'RMDECK', 206)
    solid(14.6, 11.6, 15.2, 12.4, 66, 'WFRED', 'C3STEEL', 214)
    for k in range(5):
        solid(15.2 + .3*k, 11.6, 15.5 + .3*k, 12.4, 54 - 12*k, 'WFBLUE', 'C3STEEL', 210)
    g.block(10.6, 6.6, 13.4, 9.4, -26, 192, 206, 'RMSAND', 'ROTRUSS', 'RFTIMB')
    for k in range(6):
        g.block(6.9 + k*.5, 8.6, 7 + k*.5, 8.7, 70, 192, 190, 'WFYELL', 'ROTRUSS', 'WFYELL')
    g.put(12, 7.9, 5)
    # What waits behind the picture.
    g.room(5, 3, 9.8, 5, 0, 160, 120, 'LMCONC', 'ROTRUSS', 'DITWR')
    g.room(14.2, 3, 19, 5, 0, 160, 120, 'LMCONC', 'ROTRUSS', 'DITWR')
    for x in (6, 16):
        g.shutter('h', x, 5, 2, EXIT, 'RFCURT', floor=LOT, ceil='ROTRUSS')
    finish(g, 12, 5, 'RFCURT', 'LM19C')

    # --------------------------------------------- snack bar and projection
    g.block(14.6, 33.6, 16, 34.1, 0, FACADE, 190, TAR, SKY, BRICK)
    g.block(16, 32.6, 30, 34, 8, FACADE, 206, 'ILCURB', SKY, BRICK)
    g.block(14.6, 34, 16, 43, 0, FACADE, 190, TAR, SKY, BRICK)
    g.block(16, 32.3, 30, 32.6, 4, TOP, 196, 'ILCURB', SKY, BRICK)
    g.block(15.906, 33.906, 26.6, 42.094, 0, 0, 160, TRIM, TRIM, BRICK)
    for x0, x1, tex, tag in ((16, 18, 'DIMEN', MEN), (18, 20, 'DIWOM', WOMEN)):
        g.room(x0, 34, x1, 37.4, 8, 152, 170, 'WFTILE', LITE, 'WFTILE')
        g.shutter('h', x0 + .5, 34, 1, tag, tex, h=8, floor='WFTILE', ceil=LITE, jamb='WFTILE')
    g.room(20, 34, 26.5, 42, 8, 184, 214, 'WFTILE', CEIL, BRICK)
    g.gap('h', 22, 34, 2.4, 8, 144, 226, 'ILCURB', LITE, BRICK)
    for x in (20.4, 24.8):
        g.gap('h', x, 34, 1.4, 56, 136, 226, 'WFWOOD', LITE, BRICK)
    g.block(21, 33.4, 25.5, 33.906, 8, 206, 236, 'ILCURB', LITE, 'WFWOOD')
    kit.sign(*g.p(21, 33.4), *g.p(25.5, 33.4), 'DISNAK')
    for x in (21.4, 23.3, 25.2):
        g.block(x - .35, 35, x + .35, 41.6, 8, 184, 232, 'WFTILE', LITE, BRICK)
    g.block(20.4, 39, 25.4, 39.45, 52, 184, 226, 'C3STEEL', CEIL, 'DICNTR')
    g.block(20.4, 39.45, 20.8, 40.4, 52, 184, 226, 'C3STEEL', CEIL, 'DICNTR')
    picture('h', 21.4, 42, 3, -1, 'DIMENU', 8, 160, 248)
    picture('v', 20, 35.4, 1.5, 1, 'HCFILM', 40, 112)
    g.block(25.6, 34.6, 26.4, 36, 104, 184, 220, TRIM, CEIL, 'LMGAME1')
    kit.layer(kit.octagon(*g.p(21.6, 36.9), 44), 38, 184, 220, 'WFGOLD', CEIL, 'WFRED')
    # Stairs, then the booth with its window on the big screen.
    g.room(26.5, 38, 30, 42, 8, 288, 176, 'LMCONC', 'ROTRUSS', 'WFBRICK')
    g.door('v', 26.5, 39.2, 1.6, 'DIBLUE', 130, h=8, light=226, floor='WFTILE', ceil=LITE)
    for k in range(9):
        g.block(27 + .21*k, 38.094, 29.906, 41.906, 8 + 16*(k+1), 288, 178 + 5*k, 'RMDECK', 'ROTRUSS', 'C3STEEL')
    g.room(26.5, 34, 30, 38, 152, 288, 206, 'WFCARP', CEIL, 'WFBRICK')
    g.gap('h', 28.7, 38, 1.1, 152, 264, 206, 'RMDECK', LITE, TRIM)
    g.gap('h', 27, 34, 2.5, 192, 272, 214, 'WFWOOD', LITE, BRICK)
    kit.layer(kit.octagon(*g.p(28.2, 35.6), 74), 156, 288, 226, 'HCREEL', LITE, 'ILCURB', id=111,
              xpanningfloor=(128 - round(28.2*128)) % 256, ypanningfloor=(128 - round(35.6*128)) % 256)
    g.put(28.2, 35.6, TARGET, arg0=0)
    picture('v', 26.5, 35.2, 1.6, 1, 'DIREEL', 160, 112)
    picture('v', 30, 35.2, 1.6, -1, 'DIREEL', 160, 112)
    # A poster frame that is not screwed down, beside the counter.
    g.secret_door('h', 25.3, 42, .8, 'DIHINT', BRICK, h=8, floor='WFTILE', ceil=LITE)
    gx, gy = round(25.7*128), -round(44.5*128)
    g.units(gx - 232, gy - 184, gx + 232, -42*128 - 12, 0, 0, 160, TRIM, TRIM, 'LMGOLDW')
    g.units(gx - 48, gy + 176, gx + 48, -42*128 - 12, 8, 136, 220, 'LMGOLDF', 'LMVELV', 'LMGOLDW')
    gold_room(kit.layer, kit.obj, gx, gy, 8, w=448, h=352, facing=90)
    # The manager's office, by a panel on the ticket lane.
    g.room(16, 38.4, 19.4, 42, 0, 136, 214, 'WFCARP', LITE, 'LOWOOD', special=1024)
    g.block(15.3, 39.3, 16, 41.1, 0, 148, 214, TAR, LITE, BRICK)
    g.secret_door('v', 16, 39.6, 1.2, 'DIHINT', BRICK, h=0, floor=TAR, ceil=LITE)
    g.block(17.6, 41.1, 19.2, 41.8, 38, 136, 220, 'WFWOOD', LITE, 'WFOAK')
    cast(g, (18.4, 40.2, 2013), (17, 38.9, SHELL), (18.8, 38.9, 2046), (18.4, 41.4, 2003))

    # ------------------------------------------ west lot, the Swap-O-Rama
    def closed(x, y0, y1, tag):
        """A gate between lots. It drops when its projector is lit."""
        g.block(x, y0, x + 1, y1, 0, TOP, 190, LOT, SKY, 'ILCURB')
        g.block(x + .4, y0, x + .6, y1, 104, TOP, 214, TRIM, SKY, 'DIGATE', id=tag)

    closed(-7, 26.5, 29.5, WEST)
    solid(-31, 18, -30.4, 28, 80, 'DITWR', TRIM, 176)
    solid(-31, 19, -30.6, 27, 592, 'DISCR0', TRIM, 176)
    kit.sign(*g.p(-30.6, 19), *g.p(-30.6, 27), None, dict(id=81))
    solid(-11.6, 24.4, -11.45, 26.4, 144, 'DISWAP', 'WFWOOD', 220)
    for j, y in enumerate((12.6, 16.2, 28.6, 32)):
        for i, x in enumerate((-27, -23.4, -19.8, -13.6, -10)):
            if (i, j) in ((2, 1), (4, 2), (0, 3)):
                continue
            solid(x - 1.2, y - .3, x + 1.2, y + .3, 46, 'DIFLEA', 'WFOAK', 200)
            # Striped awning on poles at every other stall.
            if (i + j) % 2 == 0:
                for dx in (-1.1, 1.02):
                    solid(x + dx, y + .5, x + dx + .08, y + .58, 116, 'RFTIMB', light=190)
    for x, y in ((-26, 14.4), (-12, 14.4), (-22, 30.2), (-15.6, 30.4)):
        solid(x - 1.1, y - .45, x + 1.1, y + .45, 112, 'DIVAN', 'WFWOOD', 184)
    # Projector two stands on a steel deck, stairs on the side by the gate.
    solid(-20, 20, -16, 24, 64, 'C3STEEL', 'RMDECK', 200)
    for k in range(3):
        solid(-16 + .4*k, 21.2, -15.6 + .4*k, 22.8, 48 - 16*k, 'C3STEEL', 'RMDECK', 206)
    kit.layer(kit.octagon(*g.p(-18.2, 22), 117), 72, TOP, 212, 'HCREEL', SKY, 'ILCURB', id=112,
              xpanningfloor=(128 - round(-18.2*128)) % 256, ypanningfloor=(128 - 22*128) % 256)
    g.put(-18.2, 22, TARGET, arg0=1)
    for x, y in ((-20, 19.7), (-16, 24.4)):
        g.put(x, y, LIGHTS)
    # Behind screen two.
    g.block(-31.9, 21, -31, 25, 0, TOP, 150, 'ILCURB', SKY, 'ILCURB', special=1024)
    cast(g, (-31.5, 22, 2046), (-31.5, 23, 83), (-31.5, 24, 2046))

    # ------------------------------------------- east lot, dusk to dawn
    closed(30, 13.5, 16.5, EAST)
    solid(55.4, 18, 56, 28, 80, 'DITWR', TRIM, 160)
    solid(55.6, 19, 56, 27, 592, 'DISCR0', TRIM, 160)
    kit.sign(*g.p(55.6, 19), *g.p(55.6, 27), None, dict(id=82))
    m = 0
    for x in (36, 40.6, 50):
        for y in (12.2, 14.8, 20, 22.4, 24.8, 28.6, 31.2):
            m += 1
            pole(x, y + 1.3)
            if (m * 5) % 7 not in (0, 3, 4):
                g.put(x, y, 12121, 0, arg0=m % 4)
    for x in (45,):
        solid(x - 2, 20, x + 2, 24, 64, 'C3STEEL', 'RMDECK', 190)
    for k in range(3):
        solid(47 + .4*k, 21.2, 47.4 + .4*k, 22.8, 48 - 16*k, 'C3STEEL', 'RMDECK', 196)
    kit.layer(kit.octagon(*g.p(44.8, 22), 117), 72, TOP, 206, 'HCREEL', SKY, 'ILCURB', id=113,
              xpanningfloor=(128 - round(44.8*128)) % 256, ypanningfloor=(128 - 22*128) % 256)
    g.put(44.8, 22, TARGET, arg0=2)
    for x, y in ((38.4, 17.6), (38.4, 26.6), (52, 17), (52, 29.6), (46, 31.4), (46, 12.4)):
        kit.layer(kit.octagon(*g.p(x, y), 240), 0, TOP, 176, LOT, SKY, TRIM)
        g.put(x, y, 2035)
        g.put(x + .5, y + .3, 2035)
    # Parcel trucks, a year early. The back doors of one still work.
    for y in (11.6, 13.2):
        solid(54, y - .45, 56.2, y + .45, 112, 'DIVAN', 'WFWOOD', 170)
    solid(53.6, 30.55, 56, 31.45, 112, 'DIVAN', 'WFWOOD', 170)
    g.block(53.6, 30.6, 54.9, 31.4, 112, TOP, 214, 'WFWOOD', SKY, 'DIVAN', id=VAN, special=1024)
    kit.sign(*g.p(53.6, 30.6), *g.p(53.6, 31.4), None, dict(special=21, arg0=VAN, arg1=48, playeruse=True))
    cast(g, (54.4, 31, 8), (54.1, 30.9, 2046), (54.65, 30.9, 2046))

    # -------------------------------------------------------------- cast
    # The restroom lines. HomeShow wakes them, so they are not set to ambush.
    for x, y, what in ((16.7, 35.2, BRO), (17.4, 36.4, COP), (16.7, 36.9, LEAD),
                       (18.7, 35.2, BRO), (19.3, 36.4, COP), (18.7, 36.9, SMOKE)):
        g.put(x, y, what, 90)
    cast(g, (12, 49.6, 1), (10.6, 48.2, SHELL), (13.4, 48.2, ARMOR), (12, 45, AMMO),
         # road and ticket lanes
         (2, 47.6, BRO), (24, 48, BRO), (30, 49.2, LEAD), (-6, 48.4, MED), (32.6, 48.4, SHELL),
         (10.4, 38, LEAD), (13.8, 37.4, BRO), (9, 35.6, BRO), (15, 41.8, MED), (12, 37.9, 2001),
         # main lot
         (12, 31, COP), (8, 27, BRO), (17, 27, BRO), (3, 23, LEAD), (21, 23, LEAD), (27, 31, WINE), (-3, 31.4, RACER),
         (12.6, 23, BRO), (-3, 19, SMOKE), (26, 19, COP), (6, 19.2, BRO), (18, 19, CART), (0, 14, GULL), (24, 13.4, GULL),
         (28, 12, COP), (-4.6, 12, LEAD), (10, 15, BRO), (15, 15, BRO),
         (-5, 32.6, SHELL), (29, 23, MED), (-5, 23, AMMO), (12, 25, SHELL), (28.8, 27, 2002), (-4.8, 14.8, MED), (22, 11, SHELL),
         # playground
         (9.1, 11.8, CART), (15.6, 8, WINE), (7.4, 7.4, SMOKE), (12, 9.8, BRO), (16.8, 13, MED), (14.9, 12, 2018), (17, 7, SHELL),
         # snack bar, stairs, booth
         (21, 35.4, BRO), (24.4, 37.6, CART), (22, 40.6, WINE), (24.4, 40.6, LEAD), (25.6, 38.4, COP), (21.6, 36.9, CAKE),
         (24, 41.4, SHELL), (20.6, 41.4, MED), (22.4, 41.4, AMMO), (26.9, 38.6, AMMO), (29.3, 37, COP), (27, 37.2, LEAD),
         (27.1, 34.6, SHELL), (29.4, 34.6, MED), (29.4, 40.2, BRO),
         # Swap-O-Rama
         (-9.4, 21.4, BRO), (-13, 27, LEAD), (-10, 31, WINE), (-16.8, 27, BRO), (-21.6, 26.6, COP), (-24, 21, RACER),
         (-27.6, 23, KNIGHT), (-25, 11.2, SMOKE), (-18, 14.4, BRO), (-13.6, 11.2, CART), (-9, 14, LEAD), (-21.6, 14.4, BRO),
         (-25.4, 33.2, CART), (-28.6, 30.4, WINE), (-20, 33.4, BRO), (-19.4, 20.6, COP), (-19.4, 23.4, LEAD),
         (-22, 18, GULL), (-14, 18, GULL), (-12, 18.6, RACER),
         (-8, 33, SHELL), (-8, 11, MED), (-31, 11, SHELL), (-31, 33, MED), (-17.8, 11.2, 2003), (-24.6, 26, SHELL),
         (-13.4, 22, AMMO), (-27, 18, 2046), (-16.4, 33, MED), (-19.6, 22, NAIL),
         # dusk to dawn
         (33, 19, BRO), (33, 24, BRO), (34, 28.4, LEAD), (33.4, 11.4, COP), (38.4, 13.6, RACER), (43, 13, WINE),
         (43, 17.4, KNIGHT), (43, 27, KNIGHT), (48, 13.6, COP), (47.6, 18, SMOKE), (47.4, 27.4, SMOKE), (52.8, 23, KNIGHT),
         (53, 20, BRO), (53, 26, BRO), (43.4, 31, CART), (38, 32.6, CART), (34, 32.4, WINE), (48.6, 32, RACER),
         (46.4, 23.4, COP), (43.4, 20.6, LEAD), (40, 18.6, GULL), (49, 25, GULL), (52, 13.8, LEAD),
         (32, 32.8, SHELL), (32, 11, MED), (56.4, 16, 2046), (56.4, 29.6, SHELL), (43, 23.6, MED), (47, 11, MED),
         (41.8, 33, SHELL), (52.4, 32.8, MED), (34, 22, AMMO), (48.6, 22, SHELL), (56.6, 23, 17),
         # behind the picture
         (6.4, 4, KNIGHT), (8.6, 4, COP), (15.6, 4, COP), (17.6, 4, KNIGHT))
