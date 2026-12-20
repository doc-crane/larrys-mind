"""MAP06 Rosemont, Regional Kickoff 2002. The hotel and convention center
across from O'Hare, built from the approved plan drawing
(chapter-2/06-rosemont-kickoff.png): x = 128*tx, y = -128*ty, north up.

Hotel drive and lobby on the west, a skybridge over River Road, then the
convention center: pre-function hall and registration, Expo Hall A with its
booth grid, the loading dock, the Grand Ballroom where the District Manager
runs the keynote, the banquet kitchen and the valet garage where the Tempo
waits. The service elevator behind the lobby bar rides up to Suite 1420,
the after-party, where hitting the giant bong is the secret exit.
"""
from floorplan import Plan, P, T, E, trect
from secret import gold_room, lift, closet
from hazards import wet_ring
import rosemontart as A

Z = 0
SKY = 'F_SKY1'
SUITE = 1536          # floor 14, give or take
REG_LIGHTS = 85       # sector tag: registration lights cut with the badge


def build(kit):
    p = Plan(kit)
    L, sign, obj, doors, octagon = kit.layer, kit.sign, kit.obj, kit.doors, kit.octagon

    # ------------------------------------------------------- hotel drive
    p.room(2, 30, 14, 8, Z, 512, 168, A.CONC, SKY, A.HOTELOUT)
    p.area(2 + E, 34.4, 16 - E, 38 - E, -8, 512, 160, 'ILROAD', SKY, A.HOTELOUT)
    # The porte-cochere: a canopy over the drop-off lane, on two columns.
    p.area(4, 30 + E, 12, 34.2, Z, 176, 200, A.CONC, A.CANOPY, A.HOTELOUT)
    p.area(4, 34.4, 12, 36.0, -8, 176, 196, 'ILROAD', A.CANOPY, A.HOTELOUT)
    for x in (4.3, 11.7):
        p.void(x - .15, 35.6, x + .15, 35.9)
    p.cur = (Z, 176, 235, A.CONC, A.CANOPY)
    p.hanging(7, 31.2, 10, 31.3, A.SIGN_HOTEL, drop=72)
    obj(*P(6, 35.2), 12077, 0)
    obj(*P(9, 34.6), 1, 90)
    # Keep the full 256-unit arrival path open through the brass surround.
    p.opening('h', 7, 30, 3, Z, 144, 220, A.MARBLE, A.CANOPY, 'WFBRASS', margin=64)
    p.tag += 1  # Retain the other doors' existing sector numbers.

    # -------------------------------------------------------- the lobby
    p.room(2, 18, 14, 12, Z, 288, 200, A.MARBLE, A.LOBBYCEIL, A.WALL)
    # The fountain spills over its rim, so the marble round it is slick.
    cx, cy = P(7.5, 24)
    wet_ring(L, obj, octagon, cx, cy, 300, Z, 288, 'LMWETT', [(290, -40), (-290, 40)])
    for r, h, f, w in [(236, 10, A.MARBLE, A.FOUNTAIN), (226, -6, 'FWATER1', A.FOUNTAIN)]:
        L(octagon(cx, cy, r), h, 288, 214, f, A.LOBBYCEIL, w)
    # Secret 2: the planter in the middle is the mezzanine's; a chevron lift
    # in the rim rides up to it.
    L(octagon(cx, cy, 72), 112, 288, 230, 'WFGREEN', A.LOBBYCEIL, A.FOUNTAIN, special=1024)
    obj(cx, cy + 24, 2013)
    lift(L, sign, (cx + 60, cy - 24, cx + 120, cy + 24), (cx + 120, cy - 24, cx + 120, cy + 24),
         112, 288, 71, A.MARBLE, A.LOBBYCEIL)
    L(kit.box(cx + 120, cy - 24, cx + 168, cy + 24), 10, 288, 214, A.MARBLE, A.LOBBYCEIL, A.FOUNTAIN)
    # Front desk along the east wall, lounge chairs, the elevator bank's doors.
    p.cur = (Z, 288, 200, A.MARBLE, A.LOBBYCEIL)
    # A recessed key wall behind the desk leaves the whole bridge entrance clear.
    p.block(14.6, 23.25, 15.4, 28.25, 44, A.DESKTOP, A.DESK, light=224)
    p.face(16 - E, 23.25, 16 - E, 28.25, A.RECEPTION)
    p.hanging(14.35, 24.75, 14.475, 26.75, A.SIGN_FRONTDESK, faces='w', edge='WFBRASS')
    for x, y in [(3.2, 27.5), (11.5, 28.6), (3.2, 20.0)]:
        p.block(x, y, x + .7, y + .7, 24, A.SOFATOP, A.SOFA)
    # East is right on arrival from the drive, left returning from the bar.
    p.hanging(11.25, 22.85, 14.25, 22.95, A.SIGN_SKYBRIDGE, faces='s', edge='WFBRASS')
    p.face(11.25, 22.85, 14.25, 22.85, A.SIGN_SKYBRIDGE_BACK)

    # Lobby bar, with the service elevator behind its east wall.
    p.room(2, 13, 8, 5, Z, 224, 150, A.BARFLOOR, A.LOBBYCEIL, A.BARWALL)
    p.opening('h', 4, 18, 3, Z, 144, 170, A.MARBLE, A.LOBBYCEIL, A.WALL)
    p.cur = (Z, 224, 150, A.BARFLOOR, A.LOBBYCEIL)
    p.block(3, 14.2, 8, 14.8, 44, A.BARTOP, A.BARFRONT)
    p.face(2.5, 13 + E, 9.5, 13 + E, A.BACKBAR)
    # Secret 1: the switch behind the bar opens the service elevator.
    elev = p.remote
    p.remote += 1
    p.face(2 + E, 16.2, 2 + E, 16.7, 'LMSW1', (11, elev, 16))
    p.thing(9.6, 17.4, 2008)
    # Elevator lobby (guest cars are held for the event) and the service car.
    p.room(11, 13, 5, 5, Z, 224, 190, A.MARBLE, A.LOBBYCEIL, A.WALL)
    p.face(11 + E, 13 + E, 16 - E, 13 + E, A.ELEVATOR)
    p.opening('h', 11.5, 18, 3.5, Z, 144, 190, A.MARBLE, A.LOBBYCEIL, A.WALL)
    p.area(10 + E, 14.3, 11 - E, 16.7, Z, 128, 176, A.CARFLOOR, A.CARCEIL, A.CARWALL)
    p.layer(p._gap('v', 10, 14.5, 2, 16, 12), Z, 112, 176, A.CARFLOOR, 'RMPIPE', 'RMPIPE')
    p.layer(p._gap('v', 10, 14.5, 2, 16, 4), Z, Z, 176, A.CARFLOOR, 'RMPIPE', A.SVCDOOR, id=elev)
    doors[elev] = (A.SVCDOOR, 0)
    # The car's button panel: floor 14, the after-party.
    p.face(11 - E, 14.9, 11 - E, 15.3, A.CARPANEL, dict(special=70, arg0=1406, playeruse=True))

    # ---------------------------------------------------- Suite 1420
    p.room(2, 1, 12, 10, SUITE, SUITE + 192, 184, A.SUITEFLOOR, A.SUITECEIL, A.SUITEWALL, special=1024, lightcolor=0xd8a0ff)
    # Floor-to-ceiling windows over Rosemont at night.
    p.area(2 + E, .3, 14 - E, 1 + E, SUITE - 1400, SUITE + 512, 120, A.ROOF, SKY, A.HOTELOUT)
    p.area(2.5, 1, 13.5, 1 + E, SUITE + 32, SUITE + 176, 150, A.SUITEFLOOR, A.SUITECEIL, A.SUITEWALL)
    # Include both ends where the roof extends past the narrow sill.
    p.face(2 + E, 1 + E, 14 - E, 1 + E, None, dict(blocking=True))
    # The service car up here, with a button back down.
    p.area(12.4, 9.0, 14 - E, 11 - E, SUITE, SUITE + 128, 176, A.CARFLOOR, A.CARCEIL, A.CARWALL)
    p.face(14 - E, 9.6, 14 - E, 10.0, A.CARRETURN, dict(special=70, arg0=1407, playeruse=True))
    obj(*P(13.2, 10.5), 14, 90, id=1406)
    obj(*P(10.45, 15.9), 14, 270, id=1407)
    # Hot tub, sunk into a tiled deck.
    tx, ty = P(11.5, 7.5)
    p.area(10, 6, 13, 9, SUITE + 16, SUITE + 192, 170, A.TUBDECK, A.SUITECEIL, A.TUBSIDE)
    p.area(10.4, 6.4, 12.6, 8.6, SUITE - 8, SUITE + 192, 190, 'FWATER1', A.SUITECEIL, A.TUBSIDE)
    # The giant bong: a water chamber on a base, a tall glass tube and a bowl.
    bx, by = P(5, 4.5)
    L(octagon(bx, by, 132), SUITE + 8, SUITE + 192, 170, A.SUITEFLOOR, A.SUITECEIL, A.BONGBASE)
    L(octagon(bx, by, 100), SUITE + 56, SUITE + 192, 200, A.BONGTOP, A.SUITECEIL, A.BONGCHAMBER)
    L(octagon(bx, by, 40), SUITE + 192, SUITE + 192, 220, A.BONGTOP, A.SUITECEIL, A.BONGTUBE)
    take_a_hit = dict(special=244, playeruse=True)
    from math import cos, sin, pi
    for r in (132, 100):
        pts = [(round(bx + r * cos((i + .5) * pi / 4)), round(by + r * sin((i + .5) * pi / 4))) for i in range(8)]
        for a, b in zip(pts, pts[1:] + pts[:1]):
            sign(*a, *b, None, take_a_hit)
    obj(bx + 64, by, 12132)
    p.thing(5, 7.4, 2046)

    # ---------------------------------------------------- valet garage
    p.room(16, 2, 10, 11, Z, 160, 168, 'ILROAD', A.CONC, A.CONC)
    for x in range(17, 26, 2):
        p.area(x, 2 + E, x + .06, 4.6, Z, 160, 150, 'ILWHITE', A.CONC, A.CONC)
    for x, y in [(18, 6.5), (24, 6.5), (18, 10.5), (24, 10.5)]:
        p.void(x - .19, y - .19, x + .19, y + .19)
    p.cur = (Z, 160, 168, 'ILROAD', A.CONC)
    p.hanging(19.5, 11.6, 22.5, 11.7, A.SIGN_VALET)
    # The valet stand by the Tempo is the exit.
    p.area(19.5, 9.1, 20.5, 9.6, Z, 128, 232, A.CONC, A.CONC, A.CONC)
    p.void(19.5, 9.6, 20.5, 10.0)
    p.face(19.75, 9.6, 20.25, 9.6, 'RMEXIT', 243)
    obj(*P(18.6, 8.2), 12077, 180)

    # ------------------------------------------------- the skybridge
    p.room(16, 20, 10, 3, Z, 176, 196, A.BRIDGEFLOOR, A.LOBBYCEIL, A.WALL)
    p.door('v', 16, 20, 3, Z, A.GLASSDOOR, 200, frame=A.WALL, width=256)
    p.door('v', 26, 20, 3, Z, A.GLASSDOOR, 200, frame=A.WALL, width=256)
    # Windows down to River Road on both sides.
    for inside, outside, far in [(20 + E, 19.8, 18.6), (23 - E, 23.2, 24.4)]:
        p.area(16.6, outside, 25.4, far, -320, 512, 150, 'ILROAD', SKY, A.HOTELOUT)
        p.area(16.8, inside, 25.2, outside, 40, 136, 180, A.SILL, A.LOBBYCEIL, A.WALL)
        p.face(16.8, inside, 25.2, inside, None, dict(blocking=True))

    # ----------------------------------------- pre-function and registration
    p.room(26, 12, 8, 22, Z, 288, 200, A.HALLCARPET, A.HALLCEIL, A.HALLWALL, id=REG_LIGHTS)
    p.block(27, 16, 28.2, 24, 44, A.DESKTOP, A.REGDESK)
    p.wallsign(26 + E, 14.5, 26 + E + .125, 16.5, A.SIGN_REG, 'e', wall=A.HALLWALL)
    for y in (18.5, 27.5):
        p.hanging(30, y, 32, y + .1, A.BANNER, drop=96, edge='OHSIGNE')
    p.hanging(32, 21, 32.1, 23, A.SIGN_EXPO, faces='w')
    p.thing(28, 31.5, 2003)
    # Registration office: grabbing the exhibitor badge kills the lights.
    p.room(26, 34, 8, 4, Z, 160, 176, A.CARPET2, A.HALLCEIL, A.OFFICE, id=REG_LIGHTS)
    p.door('h', 29, 34, 2, Z, A.OFFICEDOOR, 190, frame=A.HALLWALL, width=128)
    pad = p.area(31, 35.5, 32, 36.5, 6, 160, 220, A.DESKTOP, A.HALLCEIL, A.DESK)
    p.lines(pad, dict(special=115, arg0=REG_LIGHTS, arg1=176, arg2=24, playercross=True))
    p.thing(31.5, 36, 5)
    # Gold room: the Hospitality Suite behind the gold seams.
    p.secret('v', 26, 27.75, 1.5, Z, A.GOLDHINT, A.HALLWALL)
    p.area(23.75, 28.1, 26 - E, 28.9, Z, 128, 200, 'LMGOLDF', 'LMVELV', 'LMGOLDW')
    gold_room(L, obj, *P(22, 28.5), Z, facing=0, inner='mega', side='W', doors=doors, tag=p.tag)
    p.tag += 1

    # ----------------------------------------------------- Expo Hall A
    p.room(34, 12, 22, 21, Z, 320, 210, A.EXPOFLOOR, A.TRUSS, A.EXPOWALL)
    p.door('v', 34, 20.5, 3, Z, 'ROKEYB', 200, key='blue')
    # Booths in a readable grid: pipe-and-drape back and sides, a carpet
    # square and a counter at the aisle.
    booths = [(36, 15, A.B1), (41, 15, A.B2), (46, 15, A.B3), (36, 20, A.B4), (41, 20, A.B1), (46, 20, A.B2),
              (51, 20, A.B3), (36, 25, A.B4), (41, 25, A.CONTRACTOR), (46, 25, A.B1), (51, 25, A.B2)]
    for bx0, by0, back in booths:
        p.area(bx0, by0, bx0 + 3, by0 + 3, 2, 320, 214, A.BOOTHCARPET, A.TRUSS, A.DRAPE)
        p.cur = (2, 320, 214, A.BOOTHCARPET, A.TRUSS)
        p.block(bx0, by0, bx0 + 3, by0 + .2, 120, A.DRAPETOP, back)
        p.block(bx0, by0 + .2, bx0 + .12, by0 + 1.6, 72, A.DRAPETOP, A.DRAPE)
        p.block(bx0 + 2.88, by0 + .2, bx0 + 3, by0 + 1.6, 72, A.DRAPETOP, A.DRAPE)
        p.block(bx0 + .9, by0 + 2.2, bx0 + 2.1, by0 + 2.6, 40, A.DESKTOP, A.TABLESKIRT)
    p.cur = (Z, 320, 210, A.EXPOFLOOR, A.TRUSS)
    # Secret 3: the "Win a trip to Vegas" booth is a fake wall.
    p.void(51, 15, 54.4, 18.4)
    p.area(51.3, 15.3, 54.1, 18.1, Z, 128, 190, A.BOOTHCARPET, A.TRUSS, A.VEGASIN, special=1024)
    for f in [(51, 15, 51, 18.4), (51, 18.4, 54.4, 18.4), (54.4, 15, 54.4, 18.4), (51, 15, 54.4, 15)]:
        p.face(*f, A.VEGAS)
    tag = p.tag
    p.tag += 1
    from secret import hidden_door
    hidden_door(L, doors, trect(51, 16.1, 51.3, 17.3).bounds, Z, tag, A.VEGASHINT, A.VEGAS, 200)
    p.thing(53.2, 16.4, 2046)
    p.thing(53.2, 17.4, 8)
    p.thing(42.5, 26.4, 12111)
    for y in (13.2, 31.6):
        p.hanging(37, y, 41, y + .1, A.BANNER, drop=96)
    p.hanging(41, 13.0 + E + .3, 44, 13.0 + E + .4, A.SIGN_BALLROOM)
    p.hanging(43, 32.5, 46, 32.6, A.SIGN_DOCK, faces='n')

    # ------------------------------------------------------ loading dock
    p.door('h', 43, 33, 3, Z, 'LMSHUT', 190, frame=A.EXPOWALL, width=256)
    p.room(34, 33, 16, 5, Z, 512, 156, A.DOCKFLOOR, SKY, A.EXPOWALL)
    # Forklift lane along the building, painted off and hatched at each end.
    p.area(34 + E, 33 + E, 50 - E, 34.15, Z, 512, 160, A.LANE, SKY, A.EXPOWALL)
    obj(*P(34.6, 33.55), 12131, 0, arg0=1880)
    # Secret 4: the semi at dock 4. Its doors look shut until you work them.
    p.cur = (Z, 512, 156, A.DOCKFLOOR, SKY)
    p.block(41, 35.6, 47, 37.9, 128, A.TRAILERTOP, A.TRAILER)
    p.area(41.15, 35.75, 46.85, 37.75, 32, 136, 130, A.TRAILERFLOOR, A.TRAILERTOP, A.TRAILERIN, special=1024)
    tag = p.tag
    p.tag += 1
    hidden_door(L, doors, trect(42, 35.6, 44, 35.75).bounds, 32, tag, A.TRAILERDOOR, A.TRAILER, 156)
    p.area(42, 35.2, 44, 35.6, 16, 512, 156, A.DOCKFLOOR, SKY, A.CONC)
    # A low outside frame prevents the trailer door from extending to the sky.
    p.area(42, 35.48, 44, 35.6, 16, 136, 160, A.DOCKFLOOR, SKY, A.TRAILER)
    p.thing(44.5, 36.8, 2019)
    # Dock security office: the yellow staff card.
    p.room(50, 33, 6, 5, Z, 160, 196, A.CARPET2, A.HALLCEIL, A.OFFICE)
    p.door('v', 50, 35, 2, Z, A.OFFICEDOOR, 190, frame=A.OFFICE, width=128)
    p.cur = (Z, 160, 196, A.CARPET2, A.HALLCEIL)
    p.block(53.5, 35.6, 55.6, 36.2, 40, A.DESKTOP, A.DESK)
    p.thing(54.5, 36.8, 6)

    # --------------------------------------------------- Grand Ballroom
    p.room(36, 0, 20, 12, Z, 320, 168, A.BALLCARPET, A.BALLCEIL, A.BALLWALL)
    p.door('h', 41, 12, 3, Z, 'ROKEYY', 190, key='yellow')
    p.cur = (Z, 320, 168, A.BALLCARPET, A.BALLCEIL)
    # Round banquet tables, set for the keynote.
    for tx_ in (39, 43, 47):
        for ty_ in (5, 9):
            L(octagon(*P(tx_, ty_), 92), 30, 320, 168, A.TABLECLOTH, A.BALLCEIL, A.TABLESKIRT)
    # The stage with Regional on the big screen behind it.
    p.area(50, 1.5, 56 - E, 10.5, 32, 320, 196, A.STAGE, A.BALLCEIL, A.STAGEFRONT)
    for i, y in enumerate((5.2, 5.6)):
        p.area(49.4 + .3 * i, 5.2, 49.7 + .3 * i, 6.8, 8 + 12 * i, 320, 190, A.STAGE, A.BALLCEIL, A.STAGEFRONT)
    p.face(56 - E, 4, 56 - E, 8, A.SCREEN)
    for y0, y1 in [(1.5, 4), (8, 10.5)]:
        p.face(56 - E, y0, 56 - E, y1, 'RFCURT')
    p.block(52.8, 5.7, 53.4, 6.3, 80, A.DESKTOP, A.LECTERN)
    p.thing(51.5, 6.0, 12107, 180)
    # Secret 5: the projection booth up at the back, a lift behind the drape.
    p.area(36 + E, 0 + E, 40, 3, 176, 320, 160, A.CARPET2, A.BALLCEIL, A.BALLWALL, special=1024)
    p.area(36.6, 3.0, 40, 3.12, 176 + 40, 320, 160, A.DESKTOP, A.BALLCEIL, A.BALLWALL)
    lift(L, sign, trect(40, .6, 40.5, 1.6).bounds, (*P(40.5, 1.6), *P(40.5, .6)), 176, 320, 72, A.CARPET2, A.BALLCEIL)
    p.thing(39.3, 1.2, 83)
    # Kitchen door on the west wall.
    p.door('v', 36, 5, 2, Z, A.KITCHENDOOR, 190, frame=A.BALLWALL, width=128)

    # ------------------------------------------------- banquet kitchen
    p.room(26, 2, 10, 10, Z, 176, 214, A.QUARRY, A.KITCHENCEIL, A.KITCHENWALL)
    # The griddle line under its hood: flat-tops are a burn floor.
    p.area(28, 4, 34, 6, 24, 176, 236, A.GRIDDLE, A.KITCHENCEIL, A.GRIDDLESIDE,
           damageamount=10, damageinterval=32, hurtmonsters=True, lightcolor=0xffc090)
    p.area(28, 2 + E, 34, 3.2, 44, 104, 200, A.STAINLESS, A.HOOD, A.KITCHENWALL)
    p.cur = (Z, 176, 214, A.QUARRY, A.KITCHENCEIL)
    for x in (27.2, 35.0):
        p.block(x, 8, x + .6, 11, 40, A.STAINLESS, A.STAINSIDE)
    p.door('v', 26, 6, 2, Z, 'ROKEYR', 180, key='red')

    # ------------------------------------------------------------ the cast
    RC, CG, LB, SL, SD, FR, WL = 12100, 12101, 12102, 12001, 12003, 12004, 12005
    g = p.group
    g(13, 33, RC, 2, 90); g(4, 36.3, CG, 1, 0)
    g(12, 25.5, SL, 3, 270); g(4, 28, RC, 2, 0); g(6.5, 16.2, WL, 2, 270)
    g(19, 21.4, LB, 4, 180)
    g(31, 18, LB, 6, 180); g(32.5, 28, SL, 2, 90); g(30, 24.6, RC, 2, 180)
    g(27.5, 35.5, FR, 1, 0); g(32.8, 34.8, LB, 3, 180, ambush=True)
    g(38.5, 18.6, LB, 4, 180); g(49, 23.5, LB, 3, 90); g(55, 29, LB, 3, 180); g(45, 19, SL, 2, 270); g(39.5, 30, SL, 2, 90)
    g(50, 29.5, SD, 1, 180); g(37, 23.5, SD, 1, 0); g(55, 18.5, FR, 2, 180)
    g(38.5, 34.8, CG, 2, 0); g(48.5, 36.6, RC, 2, 90); g(52.5, 35.6, RC, 2, 180)
    g(40, 10.5, SL, 4, 90); g(44, 10.5, LB, 6, 90); g(53, 11, WL, 2, 180)
    g(30, 9, SL, 2, 0); g(34.5, 10, FR, 1, 180)
    g(23, 11, RC, 3, 270); g(24.5, 5, CG, 2, 270)
    g(3.6, 9.5, SD, 2, 0, spacing=200); g(9, 9.5, SD, 2, 180, spacing=180)

    # ---------------------------------------------------------------- items
    for tx_, ty_, t in [(15, 29, 2011), (3, 21, 2049), (32.5, 13, 2012), (33, 33, 2049), (55, 13, 2011),
                        (35, 32, 2046), (36.5, 30.5, 2018), (49, 37, 2012), (55, 1, 2048), (34.5, 2.5, 2011),
                        (25, 12.2, 2049), (17, 12, 2012), (8, 36.5, 2008), (44, 14, 2048), (48, 31.5, 2010),
                        (52, 27.5, 2049)]:
        p.thing(tx_, ty_, t)
    p.flush()
