"""Extra groups for the standard campaign after the skill pass.

Each entry is (x, y, facing). With no override, the first skill takes
alternate light guards and all supplies. The other skills get whole groups.
The optional fourth value is the first skill that gets that actor. The early
maps and highways use world coordinates. The remaining maps use their usual
128-unit planning grid, with Y increasing south.
"""
from math import atan2, degrees, hypot

from shapely import STRtree
from shapely.geometry import LineString, box


LEAD, RACER, WINE = 12001, 12004, 12005
COP, BRO, WENCH = 12100, 12102, 12104
SHELLS, MED = 2008, 2011
# Placed opponents include special bosses, even those omitted from the
# intermission kill tally. The guide helicopter and scripted spawns don't count.
ENEMIES = {*range(12001, 12008), 12084, *range(12100, 12111), 12113,
           12202, 12203, 12206, 12302, 12501}

# All positions are individual. A support group never inherits a key drop,
# boss trigger, or hidden-room special from the actor it backs up.
CAST = {
    # Crossfire behind cover in the quarry, the refinery and the pump yard.
    1: {
        LEAD: [(-1074, 778, 295), (-806, 1178, 204), (1070, 354, 224),
               (1348, -731, 206), (1609, -860, 166), (2310, 342, 195)],
        RACER: [(-288, 881, 150), (1688, 533, 225, 3)],
        SHELLS: [(-989, 682, 0), (1404, -864, 0)]
    },
    # Arlington Heights, Higgins, the Cove, then the freight yard.
    2: {
        LEAD: [(714, -2770, 255), (29, -1330, 270), (-246, 253, 324),
               (345, 460, 190), (575, -185, 15, 3), (-201, 1084, 310),
               (398, 1324, 208), (1115, 370, 150), (2138, 1267, 255),
               (1655, 1746, 333), (2816, 610, 225)],
        RACER: [(1652, 181, 165), (2610, 1490, 170, 3)],
        WINE: [(2980, 226, 122)],
        SHELLS: [(248, 435, 0), (1107, 437, 0), (2451, 1293, 0)],
        MED: [(2040, 506, 0)]
    },
    # Two mall wings, food court, department store and loading side.
    3: {
        LEAD: [(-133, 983, 319), (426, 891, 232), (731, -669, 230),
               (-247, -1105, 87), (-532, -1272, 43), (1120, 46, 161),
               (1622, 825, 237), (2740, 764, 303), (4252, 945, 187),
               (5064, 768, 205), (5962, 501, 130)],
        RACER: [(1739, 466, 205, 3), (4294, 1334, 276, 3)],
        SHELLS: [(-75, 603, 0), (1312, 61, 0), (3895, 952, 0)],
        MED: [(5290, 631, 0)]
    },
    # Fair stalls, pool perimeter, ball diamond, midway and bumper cars.
    4: {
        LEAD: [(-499, 423, 329), (811, 737, 190), (-358, 934, 285),
               (-1388, 1080, 216), (-2265, 82, 50, 3),
               (433, 1656, 230), (486, 2062, 206), (-628, 2275, 330),
               (-2020, 2265, 42), (-1592, 2570, 22), (-186, 2807, 168),
               (-1876, 3356, 280)],
        RACER: [(116, 1326, 244, 3), (-512, 3458, 157, 3)],
        SHELLS: [(152, 899, 0), (-1460, 640, 0), (-765, 2528, 0)],
        MED: [(-1956, 2604, 0)]
    },
    # O'Hare. Keep the security arch, conveyors and the narrow jet bridge
    # clear. Push small groups to the edges of wider spaces on both floors.
    5: {
        BRO: [(22.5, 36.9, 180), (6.25, 21.6, 350), (18.5, 17.9, 180),
              (34, 17, 275), (36.8, 4.5, 256), (53.7, 8.5, 191),
              (50.2, 22.9, 69), (55.25, 34.1, 90), (34.8, 35, 150)],
        COP: [(29.8, 10, 292, 3), (52.6, 25.3, 113, 3)],
        SHELLS: [(12.5, 18.5, 0), (34.4, 14.3, 0), (52, 17, 0)],
        MED: [(34.7, 11.65, 0), (50.7, 24.6, 0)]
    },
    # Rosemont lobby, skybridge, convention aisles, ballroom and exit.
    6: {
        BRO: [(13, 20, 240), (5.5, 23, 309), (22, 21.7, 180), (29, 14, 284),
              (32.5, 21, 198), (36, 30, 120), (41, 24, 178), (51.5, 21, 198),
              (47.5, 14, 263), (43.3, 35, 191), (37, 8, 343), (20, 9, 15)],
        COP: [(31, 30.5, 76, 3), (39.5, 14, 330, 3), (48.5, 7.6, 192, 3)],
        SHELLS: [(16.7, 21.3, 0), (36.6, 26.3, 0), (47, 33.8, 0)],
        MED: [(42, 19, 0), (31, 7, 0)]
    },
    # Castle galleries. Keep the center of the tournament clear.
    7: {
        BRO: [(36, 37, 180), (21, 22.5, 211), (13, 21.4, 264), (5, 24, 10),
              (8, 15, 245), (6, 5, 255), (16, 8.6, 184), (24.5, 17.6, 180),
              (35.75, 15, 285), (39.5, 12, 0), (49, 10, 180), (45.6, 23, 250)],
        WENCH: [(31, 26, 164, 3), (7, 18.1, 211, 3)],
        SHELLS: [(29, 28, 0), (9, 23, 0), (37.7, 16.5, 0)],
        MED: [(9, 10, 0), (43, 18, 0)]
    },
    # Forest paths, island edge and dam. Keep the pontoon berths clear.
    8: {
        BRO: [(9, 30, 261), (16, 27.5, 33), (6.2, 23.8, 334),
              (12, 22.8, 67), (19, 18, 219), (30.7, 21, 41),
              (37, 19.5, 214), (45, 19.2, 219), (54, 24, 176),
              (55, 20.4, 199), (52, 9.6, 195),
              (36.2, 2, 330), (19, 2.8, 5), (8, 5.2, 241)],
        COP: [(18, 22, 54, 3), (50, 5, 259, 3), (52.25, 40.5, 101, 3)],
        SHELLS: [(10, 28, 0), (31.5, 21, 0), (48, 20.3, 0), (39, 2.5, 0)],
        MED: [(16.3, 24, 0), (54, 6.2, 0)]
    },
    # Garage, lobby and cubicle cross aisles. Keep the lift cars empty.
    9: {
        BRO: [(12.5, 29.5, 193), (8, 37, 315), (15, 36, 5), (7.8, 22.2, 60),
              (17.3, 19, 17), (10, 11, 262), (3, 10.8, 317),
              (35.25, 10.4, 176), (39, 10.6, 176), (46, 10.4, 173),
              (44, 6.5, 213), (33, 15.3, 89), (48.6, 19.4, 152),
              (49, 29.8, 163), (43, 34.2, 184)],
        COP: [(13, 21, 78, 3), (53, 13.3, 244, 3), (29.5, 33.7, 244, 3)],
        SHELLS: [(10, 28.3, 0), (10, 16.8, 0), (36, 10.6, 0), (42, 33, 0)],
        MED: [(36.75, 6, 0), (53.75, 18.75, 0)]
    },
    # The three memories, clear of Joe D and his summoning targets.
    10: {
        BRO: [(11, 21, 355), (4, 17, 317), (8.6, 11, 178),
              (39, 21.6, 144), (45, 18, 149), (44, 12, 262),
              (22, 32, 29), (28.75, 37.6, 105)],
        COP: [(10, 15.8, 252, 3), (47, 15, 216, 3)],
        SHELLS: [(14, 20, 0), (36, 21.1, 0), (25.6, 31.8, 0)],
        MED: [(21, 23, 0)]
    },
    # Fill the gaps between packs on the long approaches, away from clocks.
    11: {
        BRO: [(2860, -58, 180), (3250, 59, 0), (4310, 382, 210),
              (4490, 546, 210), (5800, 1185, 210), (7880, 1268, 180),
              (9410, 1118, 156), (9760, 985, 156), (11000, 413, 156),
              (12720, 42, 180)]
    },
    12: {
        BRO: [(-4.8, 5.9, 345), (4, 1.7, 254), (9.1, 6.2, 138),
              (10.7, 1, 244), (7, -2.7, 307), (4.5, -5.7, 305),
              (-.8, -2, 14)],
        COP: [(12.5, -2, 209, 3), (8.2, 3.2, 180, 3)],
        SHELLS: [(7.3, 4.3, 0), (8.3, -1.5, 0)]
    },
    13: {
        BRO: [(-1.5, 1, 280), (7, 6.5, 348), (5.3, 1.2, 306),
              (9.6, -1.6, 202), (10.7, -6, 255), (13.4, -6, 117),
              (18.6, -8.3, 186)],
        COP: [(7, -.65, 253, 3), (9.3, -8.4, 297, 3)],
        SHELLS: [(4.9, 5.3, 0), (11, -4.25, 0)]
    },
    14: {
        BRO: [(-4.1, 7.3, 311), (4.1, 8.5, 29), (6.1, 3.6, 160),
              (-9.7, 4.4, 28), (-9.8, -3.6, 0), (5.5, -3.8, 315),
              (-2.6, -2.3, 310), (2.7, -8.7, 243)],
        COP: [(-4.6, 1.4, 313, 3), (10, -3.6, 228, 3)],
        SHELLS: [(0, 4.2, 0), (-1.5, -3, 0)]
    },
    15: {
        BRO: [(-5.1, 6.2, 346), (5, 6.2, 200), (-2.5, 1.7, 92),
              (6, -2.8, 222), (-7.2, -4.6, 315), (-2.9, -9, 255),
              (4.2, -9.6, 289)],
        COP: [(-2.1, -5, 293, 3), (2, -2, 244, 3)],
        SHELLS: [(-6, -3, 0), (5, -3, 0)]
    },
    # No additional copies or monsters beyond the toner strip.
    16: {
        BRO: [(5.8, 5.1, 210), (-5.8, 5.1, 309), (4.9, 3, 202),
              (-5, 2.9, 340), (6, -.9, 231), (-6, -.9, 308)],
        SHELLS: [(0, 6.5, 0)]
    },
    # Registration queue and both sidelines stay clear of the baskets.
    17: {
        BRO: [(6, 16, 300), (14.3, 15.6, 33), (3, 4.2, 65), (8, 6, 225),
              (18.8, 10.4, 164), (14, 6.8, 307), (20.2, 7, 29)],
        COP: [(5.5, 11.9, 113), (16.4, 9.7, 60, 3)],
        LEAD: [(10.5, 4, 239, 3)],
        SHELLS: [(10, 15.5, 0), (13, 5.5, 0)]
    },
    # Lane thirteen stays open for the ball. Rivals flank the return lanes.
    18: {
        BRO: [(13, 16.4, 226), (5.2, 10.5, 309), (8.1, 7.4, 275),
              (5.4, 3.2, 291), (13.2, 12.1, 229), (16.8, 4.2, 241)],
        COP: [(9.2, 16.4, 324, 3), (14, 3, 249, 3)],
        LEAD: [(17.4, 9.8, 81)],
        SHELLS: [(11.8, 16.3, 0), (14, 7, 0)]
    },
    # Drive-in rows, snack bar and backstage ramp.
    19: {
        BRO: [(8.4, 19, 289), (4, 15.1, 348), (1.6, 10, 326),
              (6, 9.7, 309), (10, 13, 225), (20, 17, 175), (18, 9, 215),
              (12, 3.5, 237)],
        COP: [(21, 8.7, 197, 3), (5, 7.7, 275, 3)],
        LEAD: [(9, 4, 300)],
        SHELLS: [(16, 20, 0), (7.6, 12.7, 0)]
    },
    # Keep pin racks and the final Gold Rush stretch clear on both routes.
    20: {
        BRO: [(1440, 31, 0), (2450, -39, 0), (3790, 40, 0),
              (5800, 28, 0), (6950, -31, 0), (7230, 20, 0),
              (9190, 20, 0), (10550, 24, 0), (11940, -45, 0),
              (5430, -1575, 135), (8080, -1910, 0), (9650, -1888, 0)]
    },
    # Warm-up at the table. Leave the amp puzzle and its sightlines alone.
    21: {
        BRO: [(5.5, 13.1, 322), (16.6, 13.6, 28), (10.1, 12.8, 213),
              (4.9, 17, 5), (17.15, 17.2, 170), (4.6, 9, 335), (17.4, 9, 205)],
        SHELLS: [(8.8, 16.6, 0), (13.7, 14.3, 0)],
        COP: [(12.8, 13.3, 308, 3)]
    },
    22: {
        BRO: [(4.5, 16.2, 333), (15.4, 16.2, 207), (1.5, 13, 305),
              (6.1, 10, 219), (10, 6.3, 225), (2.4, 4.7, 291)],
        COP: [(6.4, 5.3, 318), (15.4, 4, 213, 3)],
        SHELLS: [(10.2, 14, 0), (6.1, 8.5, 0)]
    },
    # Midnight Grill. Parking lot, booth aisle, kitchen and truck yard.
    23: {
        BRO: [(15.4, 22.1, 170), (3, 18.8, 345), (16.8, 13.6, 175),
              (5.5, 8.1, 350), (2.9, 5.2, 5), (13.4, 1.8, 250)],
        SHELLS: [(11.1, 14.4, 0), (9.8, 5.1, 0)]
    },
    # Keep a clear approach to the two return slots.
    24: {
        BRO: [(1.15, 10, 6), (6.6, 6.3, 270), (12.6, 13.5, 320),
              (18.7, 9.75, 175), (17.9, 4.9, 265), (7.9, 2.7, 0)],
        SHELLS: [(9, 13.55, 0), (10.5, 5.5, 0)]
    },
    # Bottle. Bar flank, wings, and both sides of the pit.
    25: {
        BRO: [(8.7, 12.3, 275), (18.1, 14.1, 189), (2.4, 7.6, 330),
              (9.2, 6.34, 280), (14.8, 7.6, 253), (16, 2.7, 278)],
        SHELLS: [(14.5, 14.5, 0), (10, 6.5, 0)]
    },
    # Radio station. Booths and outer equipment lanes, away from the DJ.
    26: {
        BRO: [(14.2, 19.8, 180), (5.15, 17.2, 280), (2, 14, 20),
              (13.5, 10.7, 260), (1.6, 7.5, 310), (16.9, 3, 195)],
        SHELLS: [(8, 14.2, 0), (11.9, 8.7, 0)]
    },
    # Game show. Leave all three doors and the center prize accessible.
    27: {
        BRO: [(4.7, 14.8, 0), (13.4, 15, 180), (4.5, 4.5, 290), (12.8, 7, 250)],
        SHELLS: [(9.6, 12.25, 0)]
    }
}


def add_groups(number, things, faces, attrs, obj):
    if number not in CAST:
        return
    # Check the largest supported actor (20 radius) with room to turn.
    index = STRtree([g for g, _ in faces])
    use_grid = number > 4 and number not in (11, 20)
    for kind, group in CAST[number].items():
        for i, (x, y, angle, *minimum) in enumerate(group):
            if use_grid:
                x, y = round(128*x), round(-128*y)
            enemy = kind in ENEMIES
            check_spot(number, x, y, enemy, index, faces, attrs, things)
            obj(x, y, kind, angle, ambush=enemy)
            light = kind in (LEAD, BRO) and i % 2 == 0
            first = minimum[0] if minimum else (1 if light or not enemy else 2)
            for skill in range(1, first):
                things[-1]['skill%d' % skill] = False


# Regular staff who can be posted with their backs to the door. Bosses, key
# holders, drivers' targets and the birds keep their own placement.
STAFF = {LEAD, 12003, RACER, WINE, COP, 12101, BRO, WENCH, 12206}
SIGHT_RANGE = 2600
OPENING_RANGE = 1500
OPENING_GUARDS = 3


def quiet_start(number, things, faces, attrs):
    """Let the player take the first shot, the way Doom's openings do.

    Guards who can see the start have their backs to it. They turn around
    when somebody fires or gets close. On the two easiest skills only the
    farthest few of them are on duty. Chapter 1 is tuned by hand and the
    driving levels start in the car.
    """
    if number <= 4 or number in (11, 20):
        return
    start = next(t for t in things if t['type'] == 1)
    index = STRtree([g for g, _ in faces])

    def sees(t):
        # Eye level is 41. Doors, tall cover and low ceilings break the view.
        line = LineString([(start['x'], start['y']), (t['x'], t['y'])])
        seen = 0
        for i in index.query(line, predicate='intersects'):
            geom, sector = faces[i]
            room = attrs[sector][0]
            if room['heightceiling'] > 48 and room['heightfloor'] < 44:
                seen += geom.intersection(line).length
        return seen > line.length - 1

    watch = []
    for t in things:
        away = hypot(t['x'] - start['x'], t['y'] - start['y'])
        if t['type'] in STAFF and 0 < away < SIGHT_RANGE and sees(t):
            t['angle'] = round(degrees(atan2(t['y'] - start['y'], t['x'] - start['x']))) % 360
            if away < OPENING_RANGE:
                watch.append((away, t))
    watch.sort(key=lambda pair: -pair[0])
    for skill in (1, 2):
        on_duty = [t for _, t in watch if t['skill%d' % skill]]
        for t in on_duty[OPENING_GUARDS:]:
            t['skill%d' % skill] = False


def check_spot(number, x, y, enemy, index, faces, attrs, things):
    # Reject positions that would place a guard on a wall, prop or hazard.
    label = f'MAP{number:02} support at ({x}, {y})'
    square = box(x-26, y-26, x+26, y+26)
    near = [faces[i] for i in index.query(square, predicate='intersects')]
    if sum(g.intersection(square).area for g, _ in near) < square.area - .01:
        raise ValueError(label+' overlaps a wall')
    floors = []
    for _, i in near:
        sector, wall = attrs[i]
        floors.append(sector['heightfloor'])
        if (sector['heightceiling'] - sector['heightfloor'] < 78 or
                wall in ('-', 'RFMESH') or sector.get('damageamount') or
                sector.get('special') == 1024 or
                sector['texturefloor'] in ('FWATER1', 'OH737T', 'OHBLST')):
            raise ValueError(label+' intersects closed or unsafe ground')
    if max(floors) - min(floors) > 24:
        raise ValueError(label+' straddles a ledge')
    for other in things:
        what = other['type']
        clearance = 48
        if what == 1:
            clearance = 476 if enemy else 96
        elif what in (12021, 12022, 12121, 12041, 12023, 12024):
            clearance = 120
        elif what in (12300, 12401, 12400):
            clearance = 105
        if max(abs(x - other['x']), abs(y - other['y'])) < clearance:
            raise ValueError(label+f' too close to thing {what}')
