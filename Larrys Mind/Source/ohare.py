"""MAP05 O'Hare, Terminal 1. Night, summer 2002. Built from the approved plan
drawing (chapter-2/05-ohare-terminal-1.png): one plan square is 128 units,
x = 128*tx, y = -128*ty, north up.

Two levels, like the real terminal: the lower level (z 0) has the arrivals
curb under the departures roadway, baggage claim, baggage sorting, the service
lane and the ramp; the upper level (z 128) has ticketing, security and the B
and C concourses joined by the neon tunnel. Escalators climb out of baggage
claim, and the jet bridge stairs at Gate C17 come back down to the ramp.
"""
from floorplan import Plan, P, T, E, trect
from secret import gold_room, lift, OWN_WALLS
from hazards import scroll_floor, risers
import ohareart as A

LOW, UP = 0, 128
SKY = 'F_SKY1'


def build(kit):
    p = Plan(kit)
    L, sign, obj, doors = kit.layer, kit.sign, kit.obj, kit.doors

    # ------------------------------------------------------------ outside
    # Lower Level Arrivals: a covered drive under the departures roadway,
    # with the roadway's columns along the curb.
    p.room(2, 33, 26, 5, LOW, 232, 150, A.WALK, A.DECK, A.CONC)
    p.area(2 + E, 34.7, 28 - E, 38 - E, -8, 232, 146, 'ILROAD', A.DECK, A.CONC)
    for x in range(4, 28, 3):
        p.area(x, 36.25, x + 1.2, 36.35, -8, 232, 146, 'ILWHITE', A.DECK, A.CONC)
    for x in (5.5, 14, 22.5):
        p.void(x - .19, 34.25, x + .19, 34.63)
    p.cur = (LOW, 232, 150, A.WALK, A.DECK)
    for x in (9.5, 19.5):
        p.hanging(x, 33.6, x + 2, 33.7, A.SIGN_CLAIM)
    p.hanging(24.5, 36.9, 26.5, 37.0, A.SIGN_ARRIVALS)
    # Barriers close the far end of the curb: the Tempo got moved behind them.
    p.area(28 - E, 33 + E, 28, 38 - E, 36, 232, 150, A.CONC, A.DECK, 'LMBARR')

    # The service lane and the ramp are open to the sky. A wall keeps the
    # terminal above them; jersey barriers split the lane from the ramp.
    p.area(28, 31 + E, 36, 38 - E, LOW, 512, 168, 'ILROAD', SKY, A.CONC)
    p.area(36, 31 + E, 56 - E, 38 - E, LOW, 512, 172, A.APRON, SKY, A.CONC)
    p.area(36, 31 + E, 36 + E, 38 - E, 36, 512, 172, A.CONC, SKY, 'LMBARR')
    p.area(36 + E, 37.25, 56 - E, 37.35, LOW, 512, 172, 'ILYELLOW', SKY, A.CONC)
    # Jet blast behind the engines (Ch2Hazards in mod/zscript/chapter2.zs, tag 80).
    p.area(37.2, 31.6, 47.3, 37.05, LOW, 512, 176, A.BLAST, SKY, A.CONC, id=80)
    p.cur = (LOW, 512, 176, A.APRON, SKY)
    # The 737 on stand C17, nose east: fuselage, tail cone, engines.
    p.block(44.2, 33.4, 54.0, 35.6, 136, A.JETTOP, A.JET, light=182)
    p.block(54.0, 33.8, 54.6, 35.2, 112, A.JETTOP, A.JETNOSE, light=182)
    p.block(43.4, 33.9, 44.2, 35.1, 120, A.JETTOP, A.JETTAIL, light=182)
    for y0, y1 in [(32.3, 33.1), (35.9, 36.7)]:
        p.block(47.4, y0, 49.0, y1, 56, A.JETTOP, A.ENGINE, light=176)
        p.thing(47.25, (y0 + y1) / 2, 12130, 180)
    # Secret 4: up the airstairs at the nose and through the forward door.
    for i, y in enumerate((31.6, 31.95, 32.3, 32.65)):
        p.area(52.0, y, 53.0, y + .35, 18 * (i + 1), 512, 176, A.STEP, SKY, A.AIRSTAIR)
    for x0, x1 in [(51.85, 52.0), (53.0, 53.15)]:
        p.area(x0, 31.6, x1, 33.0, 104, 512, 176, A.STEP, SKY, A.AIRSTAIR)
    p.area(52.0, 33.0, 53.0, 33.4, 72, 136, 150, A.CABINF, A.CABIN, A.JET)
    OWN_WALLS.add(A.COCKPIT)
    p.area(51.0, 33.4, 53.8, 35.4, 72, 136, 150, A.CABINF, A.CABIN, A.COCKPIT, special=1024)
    p.thing(52.6, 34.6, 2019)
    # Tug and bag carts by the nose. The Tec-9 lies beside the tug.
    p.block(45.6, 36.35, 46.5, 36.85, 40, A.TUGTOP, A.TUGEND)
    for y in (36.35, 36.85):
        p.face(45.6, y, 46.5, y, A.TUG)
    for x in (43.1, 44.2):
        p.block(x, 36.4, x + .9, 36.8, 44, A.CARTTOP, A.CAROUSEL)
        for y in (36.4, 36.8):
            p.face(x, y, x + .9, y, A.CART)
    p.thing(46.6, 36.0, 2002)

    # ------------------------------------------------------ baggage claim
    p.rooms([(6, 24, 18, 9), (2, 27, 4, 6)], LOW, 232, 194, A.TERRAZZO, A.CEIL, A.WALL)
    p.hanging(10.15, 24.35, 13.15, 24.45, A.SIGN_TICKET_UP, faces='s')
    # Doors 1 and 2 from the curb.
    p.door('h', 9, 33, 3, LOW, A.GLASS, 190, frame=A.WALL, width=256)
    p.door('h', 19, 33, 3, LOW, A.GLASS, 190, frame=A.WALL, width=256)
    # Three carousels: a stainless hub inside a moving ring. The ring is four
    # conveyor strips running clockwise, so it carries bags, players and
    # anything else round the loop.
    belts = 100
    p.cur = (LOW, 232, 194, A.TERRAZZO, A.CEIL)
    for x0, x1 in [(7, 11), (13, 17), (19, 22)]:
        y0, y1 = 26.2, 29.8
        p.block(x0 + .45, y0 + .45, x1 - .45, y1 - .45, 40, A.HUB, A.CAROUSEL)
        for strip, (dx, dy) in [((x0, y0, x1 - .45, y0 + .45), (1, 0)), ((x1 - .45, y0, x1, y1 - .45), (0, -1)),
                                ((x0 + .45, y1 - .45, x1, y1), (-1, 0)), ((x0, y0 + .45, x0 + .45, y1), (0, 1))]:
            p.area(*strip, 16, 232, 200, A.BELT, A.CEIL, A.CAROUSEL, id=belts)
            scroll_floor(belts, dx * 1.25, dy * 1.25)
            belts += 1
    # The feed belt comes out of the flaps on the back wall into Carousel 1.
    p.area(2.6, 27 + E, 3.5, 29.8, 16, 232, 196, A.BELT, A.CEIL, A.CAROUSEL, id=belts)
    scroll_floor(belts, 0, -1.0)
    p.area(3.5, 29.1, 7.0, 29.8, 16, 232, 196, A.BELT, A.CEIL, A.CAROUSEL, id=belts + 1)
    scroll_floor(belts + 1, 1.0, 0)
    # Secret 5: behind the flaps.
    p.room(2, 24, 4, 3, LOW, 128, 150, A.CONC, A.CONC, A.CONC, special=1024)
    p.area(2.6, 26.4, 3.5, 27 - E, 16, 128, 150, A.BELT, A.CONC, A.CAROUSEL)
    p.secret('h', 2.5, 27, 1.1, 16, A.FLAPS, A.WALL, head=80, margin=0)
    p.thing(4.4, 25.0, 2012)
    p.thing(5.2, 25.6, 2049)
    # Secret 1: Lost & Found, through the off-shade panel by the claim office.
    p.room(24, 28, 4, 5, LOW, 128, 168, A.CARPET2, A.CEIL, A.WALL2, special=1024)
    p.secret('v', 24, 29, 2, LOW, A.HINT, A.WALL, head=112)
    p.thing(26.0, 31.5, 2018)
    p.thing(26.8, 29.3, 2049)
    p.thing(25.2, 29.0, 2008)
    # Retain the solid wall between the office and the later boss room.

    # The ticketing hall upstairs (furnished below); the escalators cut into it.
    p.room(2, 13, 22, 10, UP, 416, 200, A.TERRAZZO, A.CEIL, A.WALL)
    # Escalators to ticketing: the west lane runs up, the east lane down.
    # Treads, risers and handrails move with the belt (like Woodfield's).
    ESC_UP, ESC_DN, RAIL_UP, RAIL_DN = 90, 91, 92, 93
    top, bottom, n = 21.0, 24.2, 16
    step = (bottom - top) / n
    for i in range(n):
        y1 = bottom - i * step
        y0 = y1 - step
        z = 8 * (i + 1)
        p.area(10.4, y0, 12.9, y1, z, 416, 206, 'LMESC', A.CEIL, 'LMESCR', id=ESC_UP)
        p.area(13.1, y0, 15.6, y1, z, 416, 206, 'LMESC', A.CEIL, 'LMESCR', id=ESC_DN)
        for a, b, tag in [(10.15, 10.4, RAIL_UP), (12.9, 13.0, RAIL_UP), (13.0, 13.1, RAIL_DN), (15.6, 15.85, RAIL_DN)]:
            p.area(a, y0, b, y1, z + 34, 416, 180, 'LMHAND', A.CEIL, 'WFRAIL', id=tag)
    scroll_floor(ESC_UP, 0, 2.0)
    scroll_floor(ESC_DN, 0, -2.0)
    scroll_floor(RAIL_UP, 0, 2.0, carry=False)
    scroll_floor(RAIL_DN, 0, -2.0, carry=False)
    rise = round(64 * 2.0 * 8 / (step * T))
    risers[ESC_UP] = dict(special=102, arg0=rise, arg1=4)
    risers[ESC_DN] = dict(special=103, arg0=rise, arg1=4)
    for x, ang, up in [(11.65, 90, True), (14.35, 270, False)]:
        obj(*P(x, 24.45), 12070 if up else 12071, ang)
        obj(*P(x, 20.75), 12071 if up else 12070, ang)

    # ---------------------------------------------------------- ticketing
    # Glass balustrade round the escalator well.
    p.area(9.9, top, 10.15, 23 - E, UP + 44, 416, 190, 'LMHAND', A.CEIL, 'WFRAIL')
    p.area(15.85, top, 16.1, 23 - E, UP + 44, 416, 190, 'LMHAND', A.CEIL, 'WFRAIL')
    # Agents' aisle, counters with bag scales, the departures board.
    p.area(2 + E, 13 + E, 20.0, 14.0, UP, 416, 188, A.CARPET2, A.CEIL, A.WALL)
    p.block(4, 14, 18, 14.6, UP + 44, A.COUNTERTOP, A.CAROUSEL, light=200)
    # Continue the same counter across the linedefs split by the bag scales.
    p.face(4, 14.6, 18, 14.6, A.SCALES)
    for x in range(5, 18, 3):
        p.block(x, 14.6, x + .5, 14.95, UP + 12, A.SCALETOP, A.SCALE, light=196)
    p.wallsign(2 + E, 16, 2 + E + .125, 18, A.SIGN_TICKET, 'e', wall=A.WALL)
    p.hanging(21, 17, 21.1, 19, A.SIGN_SECURITY, faces='w')
    p.hanging(12.85, 20.5, 15.85, 20.6, A.SIGN_CLAIM_DN, faces='n')
    # The pass opens both offices. Their exits flank the departures board
    # and its lift so that the 120-unit catwalk can't seal the ambush inside.
    amb = p.remote
    p.remote += 1
    west_office, east_office = 2, 21
    for x in (west_office, east_office):
        p.area(x, 11.0, x + 2, 12.75, UP, UP + 128, 150, A.CARPET2, A.CEIL, A.WALL2)
        p.area(x + .25, 12.75, x + 1.75, 13 + E, UP, UP + 112, 170, A.CARPET2, 'RMPIPE', 'RMPIPE')
        p.area(x + .25, 12.85, x + 1.75, 12.975, UP, UP, 170, A.CARPET2, 'RMPIPE', A.OFFICEDOOR, id=amb)
    doors[amb] = (A.OFFICEDOOR, 0)
    # The blue boarding pass on the lit counter end, west of the counters.
    pad = p.area(2.4, 13.6, 3.6, 14.5, UP + 8, 416, 240, A.LITPAD, A.CEIL, A.CAROUSEL)
    p.lines(pad, dict(special=11, arg0=amb, arg1=16, playercross=True))
    p.thing(3.0, 14.05, 5)
    # Secret 2: catwalk along the departures board, chevron lift at the east end.
    p.area(4.0, 13 + E, 20.0, 13.55, UP + 120, 416, 214, A.GRATE, A.CEIL, A.AGENTS, special=1024)
    lift(L, sign, trect(20.0, 13 + E, 20.6, 13.55).bounds, (*P(20.6, 13.55), *P(20.6, 13 + E)),
         UP + 120, 416, 70, A.GRATE, A.CEIL)
    # Single departures board between the ticket windows and travel posters.
    for x, bay in [(4, A.CHECKIN), (8, A.POSTERS), (12, A.BOARD), (16, A.CHECKIN)]:
        p.face(x, 13 + E, x + 4, 13 + E, bay)
    p.thing(4.6, 13.3, 2013)

    # ----------------------------------------------------------- security
    p.room(24, 13, 8, 10, UP, 352, 206, A.TERRAZZO, A.CEIL, A.WALL)
    p.door('v', 24, 16, 3, UP, 'OHKEYB', 200, key='blue')
    # Run the belts parallel to the passenger flow. Previously, four belts
    # cut across both doors and the only route ended in a 39-unit squeeze.
    for y in (14.8, 16.4, 18.0, 19.6):
        p.block(26, y, 30, y + .6, UP + 40, A.BELT, A.XRAY)
        if y < 19.6:
            p.area(27.8, y + .6, 28.2, y + 1.6, UP, UP + 96, 230, A.TERRAZZO, A.ARCHTOP, A.ARCH)
    p.hanging(31.25, 16.5, 31.35, 18.5, A.SIGN_GATES, faces='w')

    # -------------------------------------------------------- Concourse B
    p.room(32, 2, 6, 21, UP, 352, 196, A.CARPET, A.CEIL, A.WALL)
    p.door('v', 32, 16, 3, UP, A.GLASS, 200, frame=A.WALL, width=256)
    p.hanging(33, 14.5, 37, 14.6, A.SIGN_B)
    p.hanging(37.5, 10.5, 37.6, 12.5, A.SIGN_TUNNEL, faces='w')
    p.thing(33.5, 4.6, 82)
    for y in (6.5, 16.5):
        p.block(34.6, y, 35.4, y + 2.2, UP + 32, A.SEAT, A.SEATS)
    # Duty Free and its stockroom (secret 3).
    p.room(28, 8, 4, 5, UP, 288, 214, A.TILE, A.CEIL, A.SHELF)
    p.block(28 + E, 10.6, 30.4, 11.0, UP + 44, A.COUNTERTOP, A.CAROUSEL)
    p.opening('v', 32, 9, 2, UP, 128, 214, A.TILE, A.CEIL, A.WALL)
    p.cur = (UP, 352, 196, A.CARPET, A.CEIL)
    p.hanging(33.0, 8.5, 33.1, 10.5, A.SIGN_DUTYFREE)
    p.room(28, 4, 4, 4, UP, 240, 150, A.CONC, A.CONC, A.SHELF, special=1024)
    p.secret('h', 29, 8, 2, UP, A.SHELFHINT, A.SHELF)
    p.thing(30.0, 5.2, 8)
    p.thing(30.8, 6.7, 2048)
    p.thing(29.2, 6.7, 2049)
    # Concourse bar and smoking lounge.
    p.room(38, 4, 4, 5, UP, 256, 150, A.WOOD, A.CEIL, A.BARWALL)
    p.block(38 + E, 4 + E, 42 - E, 4.6, UP + 44, A.COUNTERTOP, A.BARFRONT)
    p.opening('v', 38, 5.5, 2, UP, 128, 170, A.WOOD, A.CEIL, A.WALL)
    p.room(38, 14, 4, 5, UP, 256, 136, A.CARPET2, A.CEIL, A.SMOKEWALL)
    p.opening('v', 38, 15.5, 2, UP, 128, 160, A.CARPET2, A.CEIL, A.WALL)

    # ------------------------------------------------------ the neon tunnel
    p.room(38, 10, 11, 3, UP, UP + 160, 120, A.TUNNELF, A.NEONCEIL, A.NEON)
    p.opening('v', 38, 10, 3, UP, 140, 150, A.TUNNELF, A.NEONCEIL, A.WALL)
    p.opening('v', 49, 10, 3, UP, 140, 150, A.TUNNELF, A.NEONCEIL, A.WALL)
    # Neon bays along both walls, alternating pink and blue light.
    for i, x in enumerate(range(39, 48)):
        col = 0xff50c8 if i % 2 else 0x50d8ff
        p.area(x, 10 + E, x + 1, 10.25, UP, UP + 160, 176, A.TUNNELF, A.NEONCEIL, A.NEON, lightcolor=col)
        p.area(x, 12.75, x + 1, 13 - E, UP, UP + 160, 176, A.TUNNELF, A.NEONCEIL, A.NEON,
               lightcolor=0x50d8ff if i % 2 else 0xff50c8)
    # Two moving walkways: the north lane runs east, the south lane west.
    p.area(38.6, 10.45, 48.4, 11.35, UP + 6, UP + 160, 132, A.WALKWAY, A.NEONCEIL, A.WALKSIDE, id=94)
    p.area(38.6, 11.65, 48.4, 12.55, UP + 6, UP + 160, 132, A.WALKWAY, A.NEONCEIL, A.WALKSIDE, id=95)
    scroll_floor(94, 2.5, 0)
    scroll_floor(95, -2.5, 0)

    # -------------------------------------------------------- Concourse C
    p.room(49, 2, 6, 26, UP, 352, 196, A.CARPET, A.CEIL, A.WALL)
    p.hanging(50, 13.5, 54, 13.6, A.SIGN_C)
    # West is right approaching from the tunnel, left on the return.
    p.hanging(50, 24.95, 54, 25.05, A.SIGN_C17, faces='n')
    p.face(50, 25.05, 54, 25.05, A.SIGN_BACK)
    p.hanging(49.2, 24, 49.3, 26, A.SIGN_ROOM, faces='e')
    for y in (4.5, 18.5):
        p.block(51.6, y, 52.4, y + 2.2, UP + 32, A.SEAT, A.SEATS)
    # Gold room: the Red Carpet Club behind the gold seams.
    p.secret('v', 49, 16.75, 1.5, UP, A.GOLDHINT, A.WALL)
    p.area(47.25, 17.1, 49 - E, 17.9, UP, UP + 128, 200, 'LMGOLDF', 'LMVELV', 'LMGOLDW')
    gold_room(L, obj, *P(45.5, 17.5), UP, facing=0, inner='mega', side='W', doors=doors, tag=p.tag)
    p.tag += 1

    # ------------------------------------------- Gate C17 and the stairs
    p.room(43, 22, 6, 6, UP, 320, 200, A.CARPET, A.CEIL, A.WINDOW)
    p.opening('v', 49, 24, 2, UP, 128, 200, A.CARPET, A.CEIL, A.WALL)
    for y in (23.0, 24.6):
        p.block(43.6, y, 46.2, y + .6, UP + 32, A.SEAT, A.SEATS)
    p.block(46.6, 26.2, 47.6, 26.8, UP + 44, A.COUNTERTOP, A.CAROUSEL, light=220)
    p.face(46.6, 26.2, 47.6, 26.2, A.PODIUM)
    # Keep the card on a walkable pad, like the blue pass at ticketing.
    p.area(46.6, 25.3, 47.6, 26.2, UP + 8, 320, 240, A.LITPAD, A.CEIL, A.CAROUSEL)
    p.thing(47.1, 25.75, 6)
    p.door('h', 45, 28, 2, UP, A.JETDOOR, 200, frame=A.WALL, width=128)
    p.room(45, 28, 2, 3, LOW, 320, 160, A.STEP, A.CONC, A.AIRSTAIR)
    for i in range(16):
        y0 = 28 + E + i * ((3 - 2 * E) / 16)
        p.area(45 + E, y0, 47 - E, y0 + (3 - 2 * E) / 16, UP - 8 * i, 320, 168 - i, A.STEP, A.CONC, A.AIRSTAIR)
    p.door('h', 45, 31, 2, LOW, 'OHKEYY', 180, key='yellow')

    # ---------------------------------------------------- Baggage Sorting
    p.room(28, 23, 10, 8, LOW, 192, 160, A.CONC, A.CONC, A.MAKEUP)
    # Make both sorting belts traversable, including if the red key drops
    # on one during the fight. The player's maximum step is 24 units.
    for y in (26.0, 28.5):
        p.block(29.5, y, 36.0, y + .8, 20, A.BELT, A.CAROUSEL, light=170)
    p.wallsign(28 + E, 23.6, 28 + E + .125, 25.6, A.SIGN_MAKEUP, 'e', wall=A.MAKEUP)
    # Backlit awning above the belt so it reads as the way into Baggage
    # Sorting from the ramp. Keep the painted lane outside the engine blast.
    p.area(36.125, 31 + E, 38.125, 31.56, LOW, 144, 218, A.APRON, A.CONC, A.CONC)
    p.cur = (LOW, 144, 232, A.APRON, A.CONC)
    p.hanging(36.125, 31.19, 38.125, 31.28, A.SIGN_MAKEUP)
    p.area(38.125, 31.28, 46.1, 31.40, LOW, 512, 215, 'ILYELLOW', SKY, A.CONC)
    # The ramp belt comes in through a low opening in the south wall.
    p.area(36.2, 28.2, 37.8, 31 - E, 24, 120, 170, A.BELT, A.CONC, A.CAROUSEL, id=96)
    scroll_floor(96, 0, 1.0)
    p.layer(p._gap('h', 36, 31, 2, 26, 12), 24, 96, 170, A.BELT, A.CONC, A.CONC)
    p.door('h', 30, 31, 3, LOW, 'OHKEYR', 176, key='red')
    # Service lane exit: the valet stand by the moved Tempo.
    # Lit recess with a solid back for the full-height exit switch.
    p.area(33, 37, 34, 37.6, LOW, 128, 232, A.CONC, A.CONC, A.CONC)
    p.void(33, 37.6, 34, 38 - E)
    p.face(33.25, 37.6, 33.75, 37.6, 'RMEXIT', 243)
    obj(*P(32, 36.6), 12077, 0)
    obj(*P(11.5, 36.3), 12077, 0)
    obj(*P(10.5, 34.35), 1, 90)

    # ----------------------------------------------------------- the cast
    RC, CG, GU, SL, SD, FR, WL, DM = 12100, 12101, 12103, 12001, 12003, 12004, 12005, 12107
    g = p.group
    g(13, 36.6, CG, 1, 180); g(24, 35.5, CG, 1, 180); g(19, 36.6, RC, 2, 180)
    g(5, 31, RC, 2, 90); g(18, 31.2, SL, 2, 90); g(21, 25.2, CG, 1, 270)
    g(9, 18.5, RC, 2, 90); g(15, 19, SL, 1, 90)
    g(west_office + 1, 11.9, SL, 1, 270)
    g(east_office + 1.3, 11.9, SL, 1, 270); g(east_office + .7, 11.9, FR, 1, 270)
    g(21, 16.5, FR, 1, 180)
    g(30.5, 14.3, RC, 3, 270); g(30.5, 20.8, RC, 2, 90)
    g(33.5, 8, SL, 2, 270); g(36.5, 19, RC, 2, 90); g(40, 7.6, WL, 2, 270)
    g(40, 17.5, SD, 1, 180)
    g(41, 11.5, FR, 2, 180); g(47, 11.5, SL, 1, 180)
    g(50.75, 6, RC, 2, 270); g(53.5, 15, SL, 2, 180); g(51, 20.5, CG, 1, 90)
    g(44.5, 23.9, SL, 3, 0); g(47.8, 27.3, FR, 1, 90)
    g(39, 33.5, GU, 4, 0, spacing=72); g(51, 32, GU, 2, 180, spacing=72); g(41.5, 31.9, CG, 2, 0); g(55, 32.2, RC, 2, 180)
    g(30, 24.6, CG, 1, 0); g(37, 29.4, SL, 2, 180); g(30, 36.5, RC, 2, 90)
    p.thing(33.5, 27.6, DM, 270, arg0=1)

    # -------------------------------------------------------------- items
    # Face the boss with a health reserve. This also lights the way into
    # the low conveyor entrance behind the jet.
    p.thing(37, 30.2, 2013)
    for tx, ty, t in [(3, 32, 2011), (22, 32, 2008), (22.5, 14.5, 2018), (30, 22, 2012), (36, 21.5, 2048),
                      (37, 8, 2011), (54, 9, 2048), (54, 26, 2012), (48.5, 22.5, 2049), (55.4, 35.6, 2011),
                      (37, 31.8, 2049), (29, 30.2, 2012), (3.5, 22, 2008), (15.5, 31.5, 2011), (54, 4.5, 2007),
              (9.0, 29.6, 2001), (11.8, 30.5, 2018), (5.5, 17.5, 2049), (22, 17.5, 2012),
              (50.5, 14, 2012), (47.1, 25.2, 2049), (46, 27.3, 2018), (39.6, 31.35, 2012)]:
        p.thing(tx, ty, t)
    p.flush()
