"""MAP27, Tracking Error: the dating show somebody taped over the movie.

Drawn on the gridkit grid (128 units a square, y grows south).

Three numbered doors, any order: a candlelight dinner (1, west), the lot at
Busse Woods (2, north) and the bucket game (3, east). Each date ends at a heart
button that opens that set's closets. The third heart raises the curtain (70)
and the front rows rush the stage (77 and 78).
"""
from facade import Facades
from secret import gold_room

LITE, STEEL, VELVET, TRIM, TRUSS = 'LOLITE', 'IPSTEL', 'LMVELV', 'WFGOLD', 'ROTRUSS'
RUG, WOOD, CEIL = 'OHCARP', 'NRMAPLE', 'ROCEIL'
CAR, OAK, SWITCH, GOLD, LIGHTS, RIG = 12121, 12021, 12500, 12063, 12043, 12049

_RUNS = ('GSDINR', 'GSWOOD', 'GSTENT', 'GSFLAT', 'WXCONS', 'GSAUDI')
SKIN = Facades({'GSDINR': (512, 256), 'GSWOOD': (512, 256), 'GSAUDI': (256, 128), 'GSBKTS': (256, 128), 'GSAPPL': (128, 64), 'TXEXIT': (128, 64), 'LM27A': (384, 192), 'LM27B': (384, 192), 'WXCONS': (128, 40), 'HCCRT': (304, 64),
                **{f'TXDATE{k}': (256, 288) for k in (1, 2, 3)}, **{s: (128, 128) for s in ('GSTENT', 'GSFLAT', 'GSHNTA', 'GSHNTB', 'GSHNTC', 'GSBTNA')}},
               _RUNS, _RUNS, {'GSDINR': 206, 'GSWOOD': 212, 'GSAUDI': 196, 'GSBKTS': 236, 'GSAPPL': 252, 'TXEXIT': 252, 'LM27A': 244, 'LM27B': 226, 'GSBTNA': 246, 'GSHNTB': 226, 'TXDATE1': 250, 'TXDATE2': 250, 'TXDATE3': 250},
               {}, {'GSDINR': 224, 'GSWOOD': 288, 'GSTENT': 240, 'GSFLAT': 128, 'GSAUDI': 128}, {})
fit_faces = SKIN.fit


def build(g):
    from home import cast, COP, CART, BRO, KNIGHT, LEAD, SMOKE, RACER, WINE, MED, SHELL, AMMO, ARMOR, CAKE
    kit, late_calls = g.kit, []
    g.route = [(0, 13.5), (0, 5), (-9, 4), (-18, 3.5), (-12, -4), (-9, -8), (0, 5), (7, 1.4), (13, -8), (13, -16.5), (7, 1.4), (12, 4), (24, 6), (0, 5), (0, -5), (0, -10)]

    def show(o, x, y, n, side, tex, z, h, light=224, special=0):
        late_calls.append((o, x, y, n, side, tex, z, h, STEEL, light, TRIM, TRIM, special))

    def spot(x, y, r, z, c, floor, tint):
        kit.layer(kit.octagon(*g.p(x, y), r), z, c, 248, floor, LITE, STEEL, lightcolor=tint)

    # ----------------------------------------------------------- the rooms
    g.room(-10, 0, 10, 15, 0, 288, 172, RUG, TRUSS, VELVET)
    g.room(-26, -2, -10, 10, 0, 224, 176, 'WFTILE', TRUSS, 'GSDINR')
    g.room(5.5, -18, 22, 0, 0, 288, 164, 'RFGRASS', TRUSS, 'GSWOOD')
    g.room(10, 0, 26, 12, 0, 240, 196, WOOD, TRUSS, 'GSTENT')
    g.room(-20, -16, -5.5, -2, 0, 200, 160, 'LMCONC', TRUSS, 'GSFLAT')
    g.room(-5.5, -12, 5.5, 0, 24, 288, 190, WOOD, TRUSS, VELVET)
    # Closets, a pair to a date and two behind the audience.
    for box_, wall in (((-22, 10, -18, 13), 'GSFLAT'), ((-29, 5.6, -26, 9), 'GSFLAT'), ((22, -14, 25, -10), 'GSFLAT'), ((1.5, -17.4, 5.5, -13.4), 'GSFLAT'),
                       ((26, .6, 29, 4), 'GSFLAT'), ((15, 12, 19, 15), 'GSFLAT'), ((-9, 15, -5, 18), 'GSFLAT'), ((5, 15, 9, 18), 'GSFLAT')):
        g.room(*box_, 0, 128, 136, 'LMCONC', CEIL, wall)
    g.room(-14.6, 10, -11.2, 12.8, 0, 128, 176, 'WFTILE', LITE, 'WFOAK', special=1024)
    g.room(26, 7.4, 29, 10.4, 0, 128, 190, WOOD, LITE, 'GSTENT', special=1024)

    # The studio: risers with a crowd on both sides, stage, camera platform.
    for s in (-1, 1):
        for k, x in enumerate((6.4, 7.6, 8.8)):
            a, b = sorted((s * x, s * 9.90625)); g.block(a, 7, b, 14, 24 + 24 * k, 288, 176, RUG, TRUSS, 'LOWOOD')
        show('v', 10 * s, 7.4, 5.8, -s, 'GSAUDI', 72, 160, 196)
        a, b = sorted((s * 3.1, s * 3.6)); g.block(a, 8, b, 14.4, 0, 288, 226, RUG, LITE, STEEL)
        g.put(s * 4.4, .6, LIGHTS)
    for k in range(2): g.block(-5 + k * .3, .09375, 5 - k * .3, 4.4 - k * .3, 12 + 12 * k, 288, 214, WOOD, TRUSS, 'LOWOOD')
    spot(0, 2.2, 190, 24, 288, WOOD, 0xff7ac0); g.put(0, 7, RIG)
    for x in (-5.4, 2.4): show('h', x, 0, 3, 1, 'LM27A', 64, 176, 244)
    show('h', -4, 15, 3, -1, 'LM27B', 32, 184, 226); show('h', 1, 15, 3, -1, 'LM27B', 32, 184, 226)
    # Date 1: tables for two, a bar, one spotlight.
    for x, y in ((-23, .6), (-23, 7.6), (-19, 1), (-19, 6.6), (-15, .8), (-14.6, 7.4)):
        kit.layer(kit.octagon(*g.p(x, y), 56), 34, 224, 226, 'TXCHECK', TRUSS, 'LOWOOD')
        for dx in (-.75, .75): kit.layer(kit.octagon(*g.p(x + dx, y), 18), 20, 224, 186, 'WFBOOTH', TRUSS, 'LOWOOD')
    for x0, x1, tint in ((-24.6, -23.8, 0xffb060), (-17.4, -16.6, 0xffb060), (-12.4, -11.6, 0xffb060)): g.block(x0, -1.6, x1, 9.6, 0, 224, 226, 'WFTILE', LITE, 'GSDINR', lightcolor=tint)
    spot(-21, 3.8, 130, 0, 224, 'LMVELV', 0xff6a8a)
    # Date 2: gravel lot, parked cars, a fake hill, plywood trees.
    g.block(8, -16, 20, -3, 0, 288, 176, 'ILROAD', TRUSS, 'LOWOOD')
    for x in (9.4, 11.8, 14.2, 16.6, 19): g.block(x - .03125, -13.4, x + .03125, -11.4, 0, 288, 196, 'ILWHITE', TRUSS, STEEL)
    for x, a in ((10.6, 0), (15.4, 2), (17.8, 3)): g.put(x, -12.4, CAR, 90, arg0=a)
    for x, y in ((7, -4.4), (6.8, -9), (21, -7.4), (20.9, -16), (11, -17), (17.4, -1.5), (12.6, -1.6)): g.put(x, y, OAK)
    for x, y, r in ((13, -7.4, 170), (18.4, -5, 110)): spot(x, y, r, 0, 288, 'ILROAD', 0x9ab4ff)
    for x, y in ((9, -8), (16.4, -8.6)): g.block(x, y, x + 1.4, y + .7, 44, 288, 170, 'RFGRASS', TRUSS, 'LMPLANK')
    # Date 3: six steel buckets in a row, a ring, a bandstand.
    for k in range(6): kit.layer(kit.octagon(*g.p(14 + k * 1.7, 3), 30), 30 + 4 * k, 240, 232, 'LMGOLDF' if k == 5 else 'RMDECK', LITE, STEEL)
    kit.layer(kit.octagon(*g.p(18.4, 7.4), 300), 12, 240, 214, 'LOCARPR', TRUSS, 'LOWOOD'); spot(18.4, 7.4, 230, 0, 240, WOOD, 0xfff0a0)
    show('h', 16.4, 0, 4, 1, 'GSBKTS', 8, 216, 240)
    for x, y in ((12, 8.6), (23.4, 9.6)): g.block(x, y, x + 1.2, y + 1.2, 48, 240, 210, 'LOCARPR', TRUSS, 'GSTENT')
    for x in (11.4, 24.6): g.block(x - .25, 1, x + .25, 11.4, 0, 240, 230, WOOD, LITE, 'GSTENT')
    # Backstage: desks, racks, crates, a window on the prize.
    g.block(-9.4, -10, -8.6, -5.6, 40, 200, 214, 'LOWOOD', LITE, 'WXCONS')
    for x, y in ((-18, -5), (-16.4, -13), (-13, -13.6)): g.block(x, y, x + 1.4, y + 1.2, 56, 200, 172, 'LMPLANK', TRUSS, 'LMPLANK')
    for y in (-12, -6): g.block(-14.6, y, -12.2, y + .3, 128, 200, 156, STEEL, TRUSS, 'GSFLAT')
    g.block(-19.6, -9.6, -10, -9.1, 0, 200, 222, 'LMCONC', LITE, 'GSFLAT')
    # The prize: gold steps up to the way out.
    for k, r in enumerate((300, 250, 200)): kit.layer(kit.octagon(*g.p(0, -6), r), 36 + 12 * k, 288, 240, ('LMGOLDF', VELVET, 'LMGOLDF')[k], TRUSS, TRIM)
    for x in (-4.8, 4.2): g.block(x, -11.8, x + .6, -.2, 24, 288, 234, WOOD, LITE, TRIM)

    # ------------------------------------------------------------ openings
    for k, (o, x, y, ceil) in enumerate((('v', -10, 3, 0), ('h', 6.4, 0, 0), ('v', 10, 3, 0))): g.door(o, x, y, 2, f'TXDATE{k + 1}', 0, 0, 240, TRIM, LITE, STEEL)
    g.gap('h', -14, -2, 2, 0, 144, 200, 'LMCONC', LITE, STEEL)
    g.units(round(-5.5 * 128) - 12, 6 * 128, round(-5.5 * 128) + 12, 9 * 128, 48, 144, 200, STEEL, LITE, STEEL)
    for k in range(2): kit.sign(round(-5.5 * 128) - 12, 768 + 192 * k, round(-5.5 * 128) - 12, 960 + 192 * k, 'DNPANE', dict(blocking=True))
    g.shutter('h', -2, 0, 4, 70, VELVET, h=24, floor=WOOD, ceil=LITE, jamb=TRIM)
    for o, x, y, tag in (('h', -21, 10, 71), ('v', -26, 6.4, 72), ('v', 22, -13, 73), ('v', 5.5, -16.4, 74), ('v', 26, 1.4, 75), ('h', 16, 12, 76), ('h', -8, 15, 77), ('h', 6, 15, 78)):
        g.shutter(o, x, y, 2, tag, 'SQDOOR', floor='LMCONC', ceil=LITE, jamb=STEEL)
    for k, (o, x, y, side, px, py) in enumerate((('v', -26, 3.4, 1, -25.6, 3.9), ('h', 13, -18, 1, 13.5, -17.6), ('v', 26, 5.6, -1, 25.6, 6.1))):
        show(o, x, y, 1, side, 'GSBTNA', 16, 112, 246, (130, 810 + k)); g.put(px, py, SWITCH, id=810 + k, arg0=k)
    show('h', -.5, -12, 1, 1, 'TXEXIT', 48, 64, 252, 243)
    # Secrets.
    g.secret_door('v', -20, -8, 1, 'GSHNTA', 'GSFLAT', 0, floor='LMCONC', ceil=LITE)
    gx, gy = -20 * 128 - 28 - 224, round(7.5 * 128)
    g.units(gx - 236, gy - 190, -20 * 128 - 12, gy + 190, 0, 0, 160, 'GSFLAT', 'GSFLAT', 'LMGOLDW')
    g.units(gx + 220, gy - 60, -20 * 128 - 12, gy + 60, 0, 128, 220, 'LMGOLDF', LITE, 'LMGOLDW')
    gold_room(kit.layer, kit.obj, gx, gy, 0, w=448, h=352, facing=0)
    g.secret_door('h', -13.4, 10, 1, 'GSHNTB', 'GSDINR', 0, floor='WFTILE', ceil=LITE)
    g.secret_door('v', 26, 8.4, 1, 'GSHNTC', 'GSTENT', 0, floor=WOOD, ceil=LITE)
    for args in late_calls: g.plaque(*args)

    # ---------------------------------------------------------------- cast
    g.put(0, 13.5, 1, 90)
    for x, y, what in ((-21, 11.8, BRO), (-20, 12.2, COP), (-19, 11.8, BRO), (-28, 6.6, LEAD), (-28, 7.8, BRO), (24, -13, RACER), (24, -11.6, KNIGHT), (3, -16.4, BRO), (3, -14.8, COP),
                       (28, 1.6, LEAD), (28, 3, COP), (16, 13.8, BRO), (17, 13.4, RACER), (18, 13.8, BRO), (-8, 16.8, KNIGHT), (-6.6, 16.6, BRO), (6.6, 16.6, BRO), (8, 16.8, KNIGHT)):
        g.put(x, y, what)
    cast(g, (-1, 13, 82), (1, 13, SHELL), (-2, 11, AMMO), (2, 11, 2018), (-4.6, 12.6, MED), (4.6, 12.6, SHELL),
         (-3, 5.6, BRO), (3, 5.6, BRO), (0, 1.6, SMOKE), (-7, 9, COP), (7, 10, BRO), (4.4, 7, 2048),
         (-13, 3.6, BRO), (-17, 3, COP), (-21, 1.6, WINE), (-24.6, 5, LEAD), (-17, 8.6, BRO), (-20.8, 8.4, BRO), (-13, -.8, SMOKE), (-11, 9, MED), (-25.2, -1.2, SHELL), (-25.2, 1.6, 2002), (-11, -1.2, AMMO),
         (7, -3, BRO), (11.6, -5.4, COP), (15.8, -5.4, BRO), (13, -10, LEAD), (9.4, -15, BRO), (18.6, -14.4, COP), (19, -9.4, RACER), (13.6, -15, WINE), (21, -1.2, MED), (6.6, -16.8, SHELL), (21, -4.6, AMMO), (13, -7.4, CAKE), (6.4, -6.6, 2046),
         (13, 5.4, BRO), (15.6, 8.6, COP), (18.4, 7.4, CART), (21.6, 6, BRO), (22, 10.8, LEAD), (18.4, 1.6, WINE), (11, 11.2, MED), (11, 1, SHELL), (25, 11.2, AMMO), (22.5, 4.4, 2048), (25.2, .9, 2047),
         (-12, -4, BRO), (-17, -8, COP), (-11, -11.6, KNIGHT), (-7, -14.6, LEAD), (-7, -4, BRO), (-19.2, -15.2, SHELL), (-6.4, -8, MED), (-19.2, -3, ARMOR), (-14, -15.2, 2046),
         (-3.4, -10, KNIGHT), (3.4, -10, KNIGHT), (0, -6, 83), (-3, -2, SHELL), (3, -2, MED),
         *((x, y, GOLD) for x in (-1.2, 1.2) for y in (-7.4, -4.6)),
         (-13, 11.8, 2013), (-14, 11.8, SHELL), (-12, 11.8, CAKE), (27.6, 8, 2023), (27.6, 9.8, 2047))
