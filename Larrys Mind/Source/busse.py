"""MAP08 Busse Woods, company picnic. Built from the approved plan drawing
08-busse-woods.png (chapter-2/source/map08.py in the project files).

Sunday at Ned Brown Forest Preserve, Elk Grove Village. The woods are the
walls: every clearing is closed by a tree line, so the open map still reads
as a route. Grove 23 lot, the picnic grove, the boat rental (blue pontoon
key), the dock and the pontoon (it runs a fixed loop: dock, island, dam), the
island (yellow ranger badge in the wrecked ranger boat), the dam gatehouse
(the winch closes the floodgates, stops the spillway current and lifts the
maintenance gate), up the drained spillway to Regional's VIP tent (District
Manager, red key), then the red gate on the Forest Road where Regional's limo
is pulling away.

Crossing to the limo cuts to the chase: the hero is back in the Tempo on
Higgins Road with the limo ahead, the way MAP02 opens behind the wheel. The
chase road is its own strip north of the park (chase.py) and ends at
Regional's office garage, which is the exit.

LakeWater slows swimming without switching weapons. Swim back to the west
ramp or use the pontoon from the water to climb aboard. Step east at the
island and dam landings.
"""
from c2rooms import Plan, R, T, U, rect, HALF
from secret import gold_room, hidden_door, closet, lift
from shapely.geometry import box
import chase

SKY = 'F_SKY1'
GRASS, ROAD, CONC, DIRT, PLANK = 'ILGRASS', 'ILROAD', 'LMCONC', 'RFDIRT', 'BWDECK'
TREES = 'BWTREES'
WATER = 'FWATER1'
TOP = 384
LAKE, SPILL = 50, 62           # sector tags the controllers watch


def treeline(layers, obj):
    """Stagger the tree crowns beyond the old solid perimeter, away from the chase."""
    from random import Random
    from shapely import Point, union_all
    rng = Random(802)
    park = union_all([g for g, _, _ in layers if g.bounds[1] < 0])
    for y in range(-5900, 560, 168):
        for x in range(-260, 8040, 155):
            px, py = x + rng.randint(-46, 46), y + rng.randint(-46, 46)
            if 100 < park.distance(Point(px, py)) < 500:
                obj(px, py, 12022 if rng.randrange(7) == 0 else 12021)


def build(kit):
    p = Plan(kit, gull=12103)
    layer, obj, sign, doors = kit.layer, kit.obj, kit.sign, kit.doors
    p.route = [T(*q) for q in [(8, 38), (9, 31), (14, 21), (17, 17), (19, 21), (21.5, 25), (24.5, 25), (30, 21.5),
                               (34, 20.5), (38, 20), (43.5, 22), (45, 23), (50, 24.5), (51, 19), (51, 11), (52, 9.5),
                               (49, 3.5), (40, 2.6), (22, 2.6), (17.5, 2.7)]]

    def open_(r, f=0, floor=GRASS, wall=TREES, light=200, c=TOP, ceil=SKY, **kw):
        layer(r, f, c, light, floor, ceil, wall, **kw)

    def faces(r, tex):
        """Retexture the four outer faces of a solid block."""
        x0, y0, x1, y1 = r.bounds
        for f in [(x0, y0, x1, y0), (x0, y1, x1, y1), (x0, y0, x0, y1), (x1, y0, x1, y1)]:
            sign(*f, tex)

    # ---------------------------------------------------------------- roads
    open_(R(14, 1, 44, 3), floor=ROAD, light=208)
    for tx in range(16, 58, 4):                                        # centre line
        open_(R(tx, 2.47, 1.6, .06), floor='ILYELLOW', light=208)
    open_(R(2, 34, 12, 8), floor=ROAD, light=200)                       # Grove 23 lot
    for k in range(8):
        open_(R(3 + k * 1.4, 34.6, .05, 1.2), floor='ILWHITE')
        open_(R(3 + k * 1.4, 40.2, .05, 1.2), floor='ILWHITE')
    sign(U * 4, -U * 42, U * 6, -U * 42, 'BWGROVE')

    # ----------------------------------------------------- picnic grove
    open_(R(2, 20, 18, 14), light=210)
    open_(R(9.5, 11, 2, 9), floor=DIRT, light=196)                     # trail to the overlook
    # Pavilion: concrete slab, timber roof on four posts.
    layer(R(6, 24, 6, 4), 4, 136, 176, CONC, 'RFTIMB', 'RFTIMB')
    sign(*T(6, 28), *T(12, 28), 'BWPICNIC')
    for tx, ty in [(6.1, 24.1), (11.75, 24.1), (6.1, 27.75), (11.75, 27.75)]:
        p.void(R(tx, ty, .15, .15))
    for tx, ty in [(7, 25.2), (9.5, 25.2), (7, 26.6), (9.5, 26.6)]:     # tables under the roof
        layer(R(tx, ty, 1.4, .35), 28, 136, 170, 'WFOAK', 'RFTIMB', 'WFOAK')
    for tx, ty in [(4, 29), (5.6, 29.6), (9, 29), (10.6, 29.6), (14, 29), (15.6, 29.6), (14, 25), (15.6, 25.6)]:
        layer(R(tx, ty, 1.4, .35), 28, TOP, 208, 'WFOAK', SKY, 'WFOAK')
    # Grills: spilled coals round three kettle grills.
    open_(R(13, 22.5, 3, 2), floor='BWGRILL', light=236, damageamount=5, damageinterval=32, hurtmonsters=True)
    for tx in (13.4, 14.3, 15.2):
        layer(R(tx, 23.3, .3, .3), 36, TOP, 230, 'BWGRILL', SKY, 'BWSTOVE')

    # ------------------------------------------- overlook, elk and the log
    open_(R(2, 2, 10, 9), 8, light=214)
    open_(R(3, 4.5, 8, .2), 48, floor='WFOAK', wall='BWFENC')           # elk fence
    for tx, ty in [(4, 3), (6.5, 3.4), (9.3, 2.8)]:
        obj(*T(tx, ty), 12020, 270)
    open_(R(12, 6.5, 2, 1.5), 4, floor=DIRT)                            # path off the trail
    open_(R(14, 6, 6, 3), 0, floor='BWIVY', light=200, damageamount=2, damageinterval=32, hurtmonsters=True)
    obj(*T(18.6, 7.4), 2011)
    # The sky descends to the top of the hollow trunk here. Leave the
    # existing 64-unit passage underneath and a clear view over its bark.
    open_(R(11.75, 8.6, .25, 1.3), 8, c=100, light=214)
    # Secret 1: crawl into the hollow log at the east edge of the overlook.
    # Leave a bark end cap before the patch of poison ivy at x=14.
    closet(layer, obj, doors, rect(p.gap('v', 12, 8.8, 1.0)), rect(R(12 + HALF/U, 8.8, 2 - 2*HALF/U, 1)), 8, 41, 'BWLOGX', 'BWBARK',
           [(U * 13.6, -U * 9.3, 2018), (U * 12.8, -U * 9.3, 2011)], floor=DIRT, roof='BWBARK', c=64, light=150, match_door=True)
    # Hint: a fallen-log shape beside it in the overlook grass.
    layer(R(11.0, 9.9, .9, .25), 24, TOP, 200, 'BWBARK', SKY, 'BWBARK')

    # ------------------------------------------- Elk Shelter (gold room)
    for f in [(3.5, 19.6, 1.75, .4), (5.75, 19.6, 1.75, .4)]:
        r = R(*f)
        p.void(r)
        faces(r, 'BWBARN')
    layer(R(5.25, 16.3, .5, 3.7), 0, 128, 220, 'LMGOLDF', 'LMVELV', 'BWBARN')
    hidden_door(layer, doors, rect(R(5.25, 19.6, .5, .4)), 0, 40, 'BWHNT', 'BWBARN')
    gold_room(layer, obj, U * 5.5, -U * 15, 0, facing=270, inner='mega', side='W', doors=doors, tag=42)
    for tx in (4.4, 6.6):                                              # elk watching the dancers
        obj(*T(tx, 16.1), 12020, 90)

    # -------------------------------------------------- boat rental, shore
    p.room(14, 14, 6, 6, 0, 128, 190, PLANK, 'RFTIMB', 'BWSIDING')
    sign(*T(15, 14 + HALF/U), *T(17, 14 + HALF/U), 'BWTACKLE')
    sign(*T(14 + HALF/U, 16), *T(14 + HALF/U, 18), 'BWSHAK')
    layer(R(14.3, 14.3, 3, .5), 36, 128, 190, 'WFOAK', 'RFTIMB', 'WFOAK')   # rental counter
    open_(R(20, 10, 2, 22), floor=DIRT, light=206)                       # west shore
    p.door('h', 16, 20, 2, 1, 'BWRENT', 0, jamb='BWSIDING', floor=PLANK)
    p.door('v', 20, 16, 2, 2, 'BWRENT', 0, jamb='BWSIDING', floor=PLANK)
    # The boat ramp: the one place you can wade out of the lake.
    for k, z in enumerate((-8, -16, -24)):
        open_(R(21.25 + k * .25, 22.5, .25, 2.5), z, floor=DIRT, wall=DIRT, light=200)
    # Lay water first. The dock and blue gate must sit on top of it.
    open_(R(22, 10, 22, 22), -32, floor=WATER, wall='BWBANK', light=212, id=LAKE)
    # Stop the dock just short of the floating deck.
    # Dock with a railing, the blue gate on its north side.
    open_(R(20, 26, 4.25, 4), 8, floor=PLANK, wall='BWFLOAT', light=210)
    for r in [R(20, 29.85, 5, .15), R(24.85, 28.6, .15, 1.4)]:
        open_(r, 48, floor='WFOAK', wall='BWFENC')
    open_(R(20, 25.85, 1, .15), 48, floor='WFOAK', wall='BWFENC')
    open_(R(23, 25.85, 2, .15), 48, floor='WFOAK', wall='BWFENC')
    # Continue the deck under the gate. Sky on both sides of a closed
    # door renders a hole through the boat instead of the upper texture.
    # Lower the surrounding sky to the top of a short lintel and carry
    # it on timber posts, so opening the gate leaves no floating wall.
    open_(p.gap('h', 21, 25.92, 2, HALF + 32), 8, floor=PLANK, wall='BWFLOAT', c=168)
    for tx in (20.75, 23):
        open_(p.gap('h', tx, 25.92, .25, HALF + 32), 160, floor=PLANK, wall='BWSIDING', c=168)
    p.door('h', 21, 25.92, 2, 3, 'BWKEYB', 8, key=130, jamb='BWSIDING',
           light=206, floor=PLANK)
    # Secret 2: swim under the dock's south end to an air pocket.
    # A solid 3D floor leaves the original 56 units of headroom below
    # the timber deck, with open air and the distant bank visible above.
    layer(box(-3000, 0, -2936, 64), 24, 40, 120, PLANK, PLANK, 'BWFLOAT')
    sign(-3000, 0, -3000, 64, None, dict(special=160, arg0=88, arg1=1, arg3=255))
    open_(R(20.2, 30.15, 2.6, 1.6), -32, floor=WATER, wall='BWBANK',
          light=204, special=1024, id=LAKE, moreids='88')
    # Short piles meet the underside of the deck, clear of the swim lane.
    for tx in (20.32, 22.53):
        for ty in (30.23, 31.18):
            open_(R(tx, ty, .15, .15), 24, floor=PLANK, wall='BWPILE',
                  light=156, moreids='88')
    obj(*T(21, 31), 2012)

    # ------------------------------------------------------------ the lake
    open_(R(30, 16, 8, 8), 0, wall='BWBANK', light=216)                 # island
    open_(R(29.2, 20, .8, 1.1), 0, floor=PLANK, wall=PLANK)             # island landing
    open_(R(33.6, 22.6, 2.6, 1), 20, floor=PLANK, wall='BWHULL')        # the wrecked ranger boat
    open_(R(33.9, 22.8, 1.8, .6), 4, floor=WATER, wall='BWHULL')
    for tx, ty in [(31, 17), (36.8, 17.2), (33, 23.3), (36.5, 18.5)]:
        obj(*T(tx, ty), 12021 + (int(tx) % 2), 270)

    # --------------------------------------------- dam, spillway, gatehouse
    open_(R(44, 10, 2, 22), 16, floor=CONC, wall=CONC, light=210)
    open_(R(43, 21.5, 1, 2), 0, floor=CONC, wall=CONC)                  # pontoon landing
    open_(R(42.9, 23.2, 1.1, .3), 8, floor=CONC, wall=CONC)
    # Secret 3: chevron steps up the dam face to the crest.
    open_(R(44.25, 26.4, 1.5, 1.1), 112, floor=CONC, wall=CONC, light=230, special=1024)
    lift(layer, sign, rect(R(44.5, 27.5, 1.0, .5)), (U * 44.5, -U * 28, U * 45.5, -U * 28), 112, TOP, 30, CONC, SKY, 230)
    obj(*T(45, 26.9), 2013)
    p.room(46, 11, 10, 9, -16, 164, 206, WATER, SKY, CONC, id=SPILL)
    # The spillway faces the lake across the walkway. Show the same
    # machinery here as on the opposite bank of the moving gate.
    sign(*T(46, 11), *T(46, 20), 'BWGATE')
    open_(R(46.1, 11.06, 9.8, .44), -8, floor=CONC, wall=CONC, c=164)
    p.room(46, 20, 10, 6, 0, 160, 178, CONC, 'RMDECK', 'ILBRICK')
    # Windows face the lake on either side of the ranger gate.
    for y, length in [(20, 2), (24, 2)]:
        sign(*T(46, y), *T(46, y + length), 'BWDAM')
    p.arch('h', 49, 20, 4, -8, 160, 190, CONC, 'RMDECK', CONC)
    layer(R(48, 23, 3, 1.5), 40, 160, 178, 'RMDECK', 'RMDECK', 'BWWINCH')   # gate winch
    # Give the switch its own wall. The rim of the low drum only
    # exposes the bottom texture, hiding the lever above it.
    p.void(R(49.25, 24.25, .5, .25))
    sign(U * 49.25, -U * 24.5, U * 49.75, -U * 24.5, 'LMSW1', (130, 80))
    open_(R(45.6, 21.5, .4, 3), 16, floor=CONC, wall=CONC)              # step down to the door
    p.door('v', 46, 22, 2, 4, 'BWKEYY', 16, key=131, jamb=CONC)
    obj(*T(51, 15), 12127, 0, id=80, arg0=SPILL)                         # spillway current
    obj(*T(30, 12), 12128, 0, arg0=LAKE)                                 # lake rules
    obj(*T(51, 21), 12123, 0, id=80, special=11, arg0=61, arg1=16)       # winch opens the gate

    # ------------------------------------------------------ VIP tent
    p.room(46, 4, 12, 7, 0, 168, 214, GRASS, 'RFCAN', 'RFSTRP')
    # Cut the winch-operated gate through both the tent and spillway walls.
    p.door('h', 47, 11, 8, 61, 'BWGATE', 0, jamb=CONC)
    p.arch('h', 47, 4, 3, 0, 168, 214, GRASS, 'RFCAN', 'RFSTRP')
    layer(R(48, 6.5, 4, 1.4), 36, 168, 220, 'BWGRILL', 'RFCAN', 'RFBEEF')   # grill buffet
    layer(R(53, 6.5, 4, 1.4), 44, 168, 220, 'WFOAK', 'RFCAN', 'RFWIN')     # open bar

    # ----------------------------------------------- trail, johns, paintball
    open_(R(20, 32, 20, 3), floor=CONC, light=206)
    open_(R(32, 35, 8, 3.2), floor=DIRT, light=206)
    for k in range(4):
        r = R(32.4 + k * 1.3, 35.2, 1.0, .9)
        p.void(r)
        faces(r, 'BWJOHN')
        x0, y0, x1, _ = r.bounds
        sign(x0, y0, x1, y0, 'BWJOHND')
    # Secret 4: the last port-a-john is a teleporter to a sunny nook behind them.
    # Give the working stall real walls and join the door to its interior.
    shell = R(37.6, 35.2, 1, .9)
    p.void(shell)
    faces(shell, 'BWJOHN')
    layer(R(37.6, 35.2, 1, .9, HALF), 0, 112, 190, 'BWJOHNF', 'BWJOHNF', 'BWJOHN')
    layer(p.gap('h', 37.75, 36.1, .7), 0, 0, 190, DIRT, 'BWJOHNF', 'BWJOHN', id=5)
    doors[5] = ('BWJOHND', 0)
    p.trigger(U * 37.7, -U * 35.55, U * 38.5, -U * 35.55, dict(special=70, arg0=60, playercross=True),
              0, 112, 190, 'BWJOHNF', 'BWJOHNF', 'BWJOHN')
    # Use the gate height throughout so the sky apron doesn't split
    # the grove into two separately counted secret sectors.
    open_(R(33, 38.6, 6, 1.2), floor=GRASS, c=104, light=236, special=1024)
    obj(*T(34, 39.2), 14, 0, id=60)
    obj(*T(36, 39.2), 83)
    # Gate 43 leads out of the reward grove. Continue the path north to
    # the trail rather than ending it a strip of grass short of the fence.
    hidden_door(layer, doors, rect(p.gap('v', 39, 38.8, .8)), 0, 43, 'LMCEDAR', 'RFTIMB',
                floor=DIRT, roof='RFTIMB')
    open_(R(39 + HALF/U, 38.2, .8, 1.6), floor=DIRT, c=104, light=210)
    # Paintball field inside its netting, plywood bunkers.
    # Let the treetops and sky show over a 112-unit net. The solid rim
    # occupies the existing wall footprint, including the edge on the lake.
    open_(R(40, 32, 18, 10), 112, floor='WFOAK', wall='BWNET')
    open_(R(40, 32, 18, 10, HALF), 0, light=210, wall='BWNET')
    for tx, ty in [(40.6, 32.5), (41.7, 32.7), (43.2, 32.4), (47.3, 32.6),
                   (49.2, 32.4), (50.1, 32.7), (53.7, 32.5), (56.1, 32.6)]:
        obj(*T(tx, ty), 12022 if tx in (41.7, 49.2) else 12021)
    p.arch('v', 40, 33, 2, 0, TOP, 206, CONC, SKY, 'BWNET')
    p.arch('h', 44, 32, 2, 8, TOP, 206, CONC, SKY, 'BWNET')
    for tx, ty in [(43, 34), (47, 37), (51, 34), (54, 38), (44, 39), (50, 39.5)]:
        open_(R(tx, ty, 2, 1.5), 72, floor='BWPLYW', wall='BWPLYW')
    # Secret 5: a loose plywood wall on the east bunker.
    p.void(R(55.5, 33.5, 2, 3))
    faces(R(55.5, 33.5, 2, 3), 'BWPLYW')
    closet(layer, obj, doors, rect(p.gap('v', 55.5, 34.2, 1.2, 16)), rect(R(55.5, 33.5, 2, 3, 16)), 0, 44, 'BWPLYX', 'BWPLYW',
           [(U * 56.5, -U * 34.6, 2046), (U * 56.5, -U * 35.6, 2046)], floor=GRASS, roof=SKY, c=TOP, light=210)

    # ------------------------------------------------ red gate and the limo
    p.door('v', 20, 1, 3, 10, 'BWKEYR', 0, key=129, jamb='RFTIMB')
    p.trigger(U * 18.6, -U * 1.06, U * 18.6, -U * 3.94, dict(special=130, arg0=90, playercross=True),
              0, TOP, 208, ROAD, SKY, TREES)
    obj(*T(16, 2.6), 12120, 180, id=95, arg0=96, arg1=2, arg2=1)
    for k, tx in enumerate((14.6, 14.15)):
        obj(*T(tx, 2.6), 9001, 180, id=96 + k)
    sign(U * 14, -U * 1, U * 14, -U * 4, 'BWROAD')

    # --------------------------------------------------------- the pontoon
    stops = [(24.7, 27.6, 1), (27, 26.4, 0), (28.7, 24, 0), (28.7, 20.5, 1), (28.7, 25.4, 0), (41, 25.4, 0),
             (42.5, 22.5, 1), (41, 25.6, 0), (27, 26.6, 0)]
    for k, (tx, ty, stop) in enumerate(stops):
        obj(*T(tx, ty), 9001, 0, id=850 + k, arg0=stop)
    obj(*T(24.7, 27.6), 12125, 0, arg0=850, arg1=len(stops))

    # -------------------------------------------------------- the Tempo
    obj(*T(16.2, 1.5), 12117, 0, arg0=4)
    obj(*T(7, 37.4), 12077, 90, id=94)
    obj(*T(8, 38.6), 1, 90)

    # ------------------------------------------------- trees in the clearings
    for tx, ty, k in [(2.6, 21, 1), (19.4, 21.5, 2), (2.6, 33.2, 2), (13.4, 35, 1), (2.6, 41.3, 1), (13.4, 41.3, 2),
                      (2.6, 10.4, 1), (11.5, 2.6, 2), (10.6, 12.5, 1), (20.6, 10.6, 2), (19.35, 30.6, 1),
                      (40.6, 41.4, 2), (57.4, 41.4, 1), (57.4, 32.6, 2), (39.4, 37.8, 1), (32.4, 37.8, 2),
                      (21.8, 3.7, 1), (57.4, 1.4, 2), (35, 1.4, 1), (26, 3.6, 2), (16.4, 8.6, 1)]:
        obj(*T(tx, ty), 12020 + k, 270)

    # ---------------------------------------------------------- things
    obj(*T(17, 18.6), 5)                                  # blue: pontoon key
    obj(*T(35, 22.3), 6)                                  # yellow: ranger badge
    obj(*T(51.5, 8.6), 12107, 270)                        # District Manager, round 3
    for code, tx, ty, n in [
        ('RC', 5, 36, 2), ('CG', 12, 39, 1),
        ('SL', 4, 22, 3), ('SL', 17, 31.5, 2), ('WL', 9, 27, 3), ('SD', 3.5, 31.5, 1), ('SD', 18, 23, 1),
        ('FR', 12, 21, 2), ('LB', 15.5, 15.5, 3),
        ('GU', 21, 31.5, 3), ('GU', 28, 14, 2), ('GU', 39, 14, 2),
        ('SL', 32, 18, 3), ('FR', 36.5, 18, 2), ('GU', 31.5, 23, 3),
        ('RC', 45, 15, 2), ('RC', 53, 22, 3), ('FR', 48.5, 16, 2), ('CG', 54, 14.5, 2),
        ('LB', 47, 9.5, 6), ('WL', 56, 9.5, 2), ('SL', 55, 5.5, 3),
        ('LB', 46, 36, 4), ('LB', 53, 36.5, 4), ('RC', 56, 40, 3),
        ('SD', 8, 8, 1),
        ('CG', 28, 2.6, 3), ('RC', 44, 2.6, 2),
        ('GU', 26, 34, 2),
        ('FR', 36, 33.5, 2), ('CG', 26, 33.5, 2), ('SL', 49.5, 38, 2), ('FR', 52, 8.5, 1)]:
        p.put(code, tx, ty, n)
    for code, tx, ty in [('H', 13, 36), ('AM', 2.8, 26), ('MK', 19, 33), ('AM', 15.8, 19.3), ('A', 36, 23.2),
                         ('AM', 44.8, 12), ('MK', 55, 24.8), ('AM', 47, 13), ('H', 55, 17.5), ('MK', 46.5, 33),
                         ('AM', 57, 33), ('AM', 25, 2.6), ('H', 5, 9.5), ('MA', 55.3, 23.6)]:
        p.put(code, tx, ty)

    chase.build(kit, p)
