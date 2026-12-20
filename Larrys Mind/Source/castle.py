"""MAP07 Medieval Times, Schaumburg. Built from the approved plan drawing
07-medieval-times.png (chapter-2/source/map07.py in the project files).

Dinner and tournament on Roselle Road; Regional booked the whole castle. The
Tempo parks in the lot, the portcullis lifts as you walk up, and the route
runs Hall of Arms, Dungeon (yellow crown), the seating tiers, the stables
(Bug Zapper, blue tack key), the one-way back door into the kitchen, back to
the Dungeon and the Armory (the Lance and the arena gate lever), down the
Knights' Tunnel onto the sand for the Red Knight, then up the seats through
the red door to the throne room and out the back.

The seats step down toward the arena the way a real dinner theatre does: the
concourse is level with the hall, each row is 24 lower, and a waist-high rail
keeps everyone out of the ring until the gate opens. When the Red Knight
falls, LMRelay things (castle_busse.zs) open the stairs up out of the ring
and the trapdoor in the sand.
"""
from c2rooms import Plan, R, T, U, rect, HALF
from secret import gold_room, hidden_door, closet, lift
from shapely.geometry import box

SKY = 'F_SKY1'
STONE, FLAG, BEAM = 'MTSTONE', 'MTFLAG', 'MTBEAM'
DUNG, DFLR = 'MTDUNG', 'MTDFLR'
WOOD, STRAW, STALL = 'WFOAK', 'MTSTRAW', 'RFTIMB'
ARENA, SEATS = -128, (0, -24, -48)      # sand, then concourse and two rows
RAIL = -16                               # rail cap, 32 above the front row
CEIL = 256


def build(kit):
    p = Plan(kit, gull=12105)
    layer, obj, sign, doors = kit.layer, kit.obj, kit.sign, kit.doors
    p.route = [T(*q) for q in [(28, 38.6), (28, 35), (28, 31), (24, 25.5), (11.5, 24.5), (9, 24.5), (6, 20.5), (6, 16),
                               (14, 25), (28, 21), (28, 19.0), (38, 18.6), (38, 12), (42, 12), (47, 13), (51, 17),
                               (49.5, 19.5), (49.5, 23), (36, 25.5), (5.5, 15), (5.5, 11), (5, 6), (8, 8.5),
                               (15, 8.5), (22, 9.7), (28, 12), (28.5, 5.5), (28.5, 2.6), (37.6, 1.6)]]

    # ------------------------------------------------------------ parking lot
    # Night on Roselle Road. The castle front closes the north side; tree lines
    # and a low curb close the rest.
    layer(R(2, 33, 52, 7), 0, 384, 168, 'ILROAD', SKY, 'MTCASTL')
    for r in [R(2, 39.75, 52, .25), R(2, 33, .25, 7), R(53.75, 33, .25, 7)]:
        layer(r, 4, 384, 160, 'ILGRASS', SKY, 'BWTREES')
    # Lamp pools and parking stripes.
    for tx in (12, 24, 36, 46):
        layer(R(tx - .75, 36.1, 1.5, 1.4), 0, 384, 196, 'ILROAD', SKY, 'MTCASTL')
    for row in (34.4, 37.8):
        for k in range(13):
            tx = 17 + k * 2.6
            layer(R(tx, row, .06, 1.2), 0, 384, 168, 'ILWHITE', SKY, 'MTCASTL')
    # Marquee over the castle doors and the drive-up curb.
    sign(U * 26, -U * 33 - HALF - 24, U * 30, -U * 33 - HALF - 24, 'MTENTRY')
    for x in (24, 30):
        # Light the two heraldic piers beside the one working entrance.
        layer(R(x, 33, 2, .65), 0, 384, 220, 'ILROAD', SKY, 'MTCASTL')
        sign(U*x, -U*33, U*(x+2), -U*33, 'MTLION')
    layer(R(26, 33, 4, 1.5), 0, 384, 231, 'ILROAD', SKY, 'MTCASTL')
    # Parked cars of the dinner crowd, nose to the castle.
    for tx, ty in [(20, 35), (30, 35), (40, 35), (48, 35)]:
        for k in range(3):
            obj(U * (tx + .5 + k * 1.0), -U * (ty + .9), 12121, 90 if k % 2 else 270, arg0=(tx + k) % 4)
    obj(*T(25.7, 38.0), 12077, 90)            # the Tempo, parked
    obj(*T(28, 38.6), 1, 90)                # face the lit gate instead of the west wall

    # ----------------------------------------------------------- gatehouse
    p.room(22, 29, 12, 4, 0, 256, 150, FLAG, BEAM, STONE)
    p.room(34, 29, 6, 4, 0, 192, 140, 'RFDIRT', BEAM, STONE)          # falconry mews
    for tx in (24.5, 31.5):                                           # torches on the gate piers
        obj(*T(tx, 32.6), 12124, 90)

    # ------------------------------------------------------- hall of arms
    p.room(10, 20, 36, 9, 0, 288, 176, FLAG, BEAM, STONE)
    for tx, ty in [(21.6, 22.4), (34.4, 22.4), (21.6, 26.6), (34.4, 26.6)]:
        p.void(R(tx - .3, ty - .3, .6, .6))                           # stone pillars
        obj(*T(tx, ty + .45), 12124, 270)
    # Gift shop, open to the hall through a wide shop front.
    p.room(10, 20, 8, 9, 0, 160, 196, 'WFTILE', BEAM, STONE)
    p.arch('v', 18, 22, 5, 0, 160, 196, 'WFTILE', BEAM, STONE)
    layer(R(11, 23, 5, 1.2), 56, 160, 180, 'WFOAK', BEAM, 'MTGIFTS')
    layer(R(11, 26.4, 1.2, .3), 56, 160, 180, 'WFOAK', BEAM, 'MTGIFTS')
    # Hall bar, open to the hall.
    p.room(38, 20, 8, 9, 0, 176, 150, 'WFOAK', BEAM, STONE)
    p.arch('v', 38, 22.5, 4.5, 0, 176, 150, 'WFOAK', BEAM, STONE)
    layer(R(39, 23, 6, 1), 44, 176, 150, 'WFOAK', BEAM, 'ROBARF')
    sign(*T(40, 20 + HALF/U), *T(44, 20 + HALF/U), 'MTBAR')
    # Castle kitchen with the rotisserie pit and the serving line.
    p.room(46, 20, 8, 9, 0, 144, 196, 'WFTILE', 'WFCEIL', 'WFTILE')
    layer(R(47, 21.6, 3, 2), -8, 144, 236, 'MTCOALS', 'WFCEIL', 'MTSPIT',
          damageamount=10, damageinterval=32, hurtmonsters=True, lightfloor=24)
    layer(R(47, 25, 6, 1), 40, 144, 196, 'RMDECK', 'WFCEIL', 'RMPIPE')  # serving line
    p.door('v', 46, 22.5, 2, 3, 'MTDOOR', 0, light=170)

    # Gatehouse doors: the portcullis lifts as you walk up (tag 60), the hall
    # doors and the mews are use doors.
    p.door('h', 26, 33, 4, 60, 'MTIRON', 0, jamb=STONE, light=231)
    p.trigger(U * 25, -U * 35.4, U * 31, -U * 35.4, dict(special=11, arg0=60, arg1=12, playercross=True),
              0, 384, 168, 'ILROAD', SKY, 'MTCASTL')
    p.door('h', 26, 29, 4, 1, 'MTDOOR', 0, jamb=STONE)
    p.door('v', 34, 30.5, 2, 2, 'MTDOOR', 0, jamb=STONE)

    # ---------------------------------------------------------- the dungeon
    p.room(2, 12, 8, 17, -64, 96, 136, DFLR, DUNG, DUNG)
    # Steps down from the gift shop door.
    for k, tx in enumerate((9.5, 9.0, 8.5)):
        layer(R(tx, 22.6, .5 + HALF / U, 3.8), -16 * (k + 1), 96, 140, DFLR, DUNG, DUNG)
    p.door('v', 10, 23, 3, 4, 'MTDOOR', 0, jamb=DUNG)
    # The cages along the north wall: real bars, see-through, the crown just outside.
    for k in range(17):
        x = U * 3.0 + k * 24
        layer(box(x, -U * 14.2 - 4, x + 6, -U * 14.2 + 2), -64, -64, 110, DFLR, DUNG, 'MTBARS')
    # Spike pit with a ledge at the west end to climb out.
    layer(R(4, 19, 4, 2), -104, 96, 104, 'MTSPIK', DUNG, 'MTSPIK',
          damageamount=10, damageinterval=32, hurtmonsters=True)
    layer(R(4, 19, .5, 2), -84, 96, 104, DFLR, DUNG, 'MTSPIK')
    # Secret 1: the iron maiden. Step inside and its back wall swings open.
    layer(R(2.1, 24.6, .7, 1.6), -64, 48, 104, DFLR, DUNG, 'MTMAIDN')
    p.trigger(U * 2.68, -U * 24.62, U * 2.68, -U * 26.18, dict(special=11, arg0=65, arg1=24, playercross=True),
              -64, 48, 104, DFLR, DUNG, 'MTMAIDN')
    closet(layer, obj, doors, (U * 2.1 - 16, -U * 26.0, U * 2.1, -U * 24.8), (U * .6, -U * 27, U * 2.1 - 16, -U * 23.8),
           -64, 65, 'MTMAIDN', DUNG, [(U * 1.3, -U * 25.3, 2018), (U * 1.3, -U * 26.4, 2019)],
           floor=DFLR, roof=DUNG, c=80, light=150)
    # Torches.
    for tx, ty in [(3, 21.5), (9, 21.5), (3, 27.5), (9, 16.5), (3, 16.5)]:
        obj(*T(tx, ty), 12124, 0)

    # ----------------------------------------------------------- the armory
    p.room(2, 2, 8, 10, -64, 96, 160, DFLR, BEAM, STONE)
    layer(R(3, 3.6, 4, 1), -64, 96, 160, DFLR, BEAM, 'MTRACK', )
    p.void(R(3, 2.0, 4, 1.6))                                         # racks on the wall
    sign(U * 3, -U * 3.6, U * 7, -U * 3.6, 'MTRACK')
    p.door('h', 4, 12, 3, 5, 'MTKEYB', -64, key=130, jamb=DUNG)
    # The lever beside the tunnel door lifts the arena gate (tag 61).
    # Match the compiler's integer wall cuts exactly. Fractional endpoints
    # missed the wall span and silently omitted the arena switch.
    sign(U * 10 - HALF, round(-U * 10.6), U * 10 - HALF, round(-U * 10.1), 'LMSW1', (11, 61, 16))

    # ------------------------------------------------------ knights' tunnel
    p.void(R(16, 7.375, 4, 2.25))
    layer(R(10, 7.5, 10, 2, 0), -64, 48, 96, 'RFDIRT', DUNG, DUNG)
    for k, tx in enumerate((12, 12.5, 13, 13.5)):
        layer(R(tx, 7.5, .5, 2), -80 - 16 * k, 48, 96 + 8 * k, 'RFDIRT', DUNG, DUNG)
    layer(R(14, 7.5, 6, 2), ARENA, 48, 132, 'MTSAND', DUNG, DUNG)
    p.door('v', 10, 7.5, 2, 6, 'MTDOOR', -64, jamb=DUNG)

    # ----------------------------------------------- seating tiers and arena
    tiers = R(16, 4, 24, 16)
    ring = R(20, 7, 16, 10)
    p.void(tiers)
    inner = R(16, 4, 24, 16, HALF)
    layer(inner, SEATS[0], CEIL, 150, 'MTSEATF', BEAM, 'MTBAN0')
    for d, z in [(256, SEATS[1]), (128, SEATS[2])]:
        layer(ring.buffer(d, join_style=2).intersection(inner), z, CEIL, 150 + (256 - d) // 16, 'MTSEATF', BEAM, 'MTSEAT')
    layer(ring.buffer(HALF * 2, join_style=2), RAIL, CEIL, 176, 'WFOAK', BEAM, 'MTRAIL')
    layer(ring, ARENA, CEIL, 212, 'MTSAND', BEAM, 'MTRAIL')
    for ty in (9, 13.8):                                              # horse charge lanes
        layer(R(20.5, ty, 15, 1), ARENA, CEIL, 220, 'MTLANE', BEAM, 'MTRAIL')
    # Knight colour sections: a banner for each over the concourse.
    for x0, x1, n in [(16.06, 19.5, 1), (19.5, 23, 2), (23, 26, 3), (30, 33, 4), (33, 36.5, 5), (36.5, 39.94, 6)]:
        sign(U * x0, -U * 20 + HALF, U * x1, -U * 20 + HALF, 'MTBAN%d' % n)
        sign(U * x0, -U * 4 - HALF, U * x1, -U * 4 - HALF, 'MTBAN%d' % n)
    # Tunnel through the west seats, gate onto the sand.
    p.void(R(16, 7.375, 4, 2.25))
    layer(R(16, 7.5, 4, 2), ARENA, 48, 132, 'MTSAND', DUNG, DUNG)
    # Carry the 48-high tunnel ceiling through both sides of the frame.
    # The default height above the -128 floor would put it at the void plane.
    p.door('v', 20, 7.5, 2, 61, 'MTPORT', ARENA, jamb=STONE, height=48-ARENA)
    # Stairs out of the ring to the north front row, behind a gate the
    # Champion's fall opens (tag 62).
    for x in (26.5 - 2 * HALF / U, 29.5):
        layer(R(x, 6.85, 2 * HALF / U, 1.79), 0, 0, 0, 'RMDECK', 'RMDECK', 'RMPIPE')
    layer(R(26.5, 6.85, 3, .15), SEATS[2], 40, 176, 'MTSEATF', BEAM, STONE)
    for k, ty in enumerate((7.0, 7.5, 8.0)):
        layer(R(26.5, ty, 3, .5), -68 - 20 * k, 40, 190, 'MTFLAG', BEAM, 'MTSTEP')
    layer(R(26.5, 8.5, 3, .125), ARENA, ARENA, 200, 'MTSAND', BEAM, STONE, id=62)
    doors[62] = ('MTPORT', 0)
    # Secret 4: trapdoor in the sand, drops when the Champion falls.
    layer(R(34, 15.2, 1.2, 1.1), ARENA, CEIL, 212, 'MTTRAP', BEAM, 'MTSPIK', id=66, special=1024)
    layer(R(34, 15.2, .35, 1.1), ARENA, CEIL, 212, 'MTTRAP', BEAM, 'MTSPIK', id=67)
    obj(*T(34.8, 15.75), 8)
    for t, args in [(13, (62, 16, 0)), (20, (66, 8, 48)), (20, (67, 8, 24))]:
        obj(*T(28, 12), 12123, 0, id=70, special=t, **{'arg%d' % i: v for i, v in enumerate(args)})

    p.door('h', 26, 20, 4, 7, 'MTKEYY', 0, key=131, jamb=STONE)
    # Arena lights.
    for tx, ty in [(20.6, 7.6), (35.4, 7.6), (20.6, 16.4), (35.4, 16.4)]:
        obj(*T(tx, ty), 12124, 45)

    # ---------------------------------------------------------- the stables
    p.room(40, 4, 14, 16, 0, 224, 168, STRAW, BEAM, STONE)
    # Cut the shared opening after both rooms. room() seals its whole
    # footprint first, including the stable half of the doorway.
    p.door('v', 40, 10.5, 3, 8, 'MTDOOR', 0, jamb=STONE)
    # Only occupied stalls have horses. Recess each portrait in the
    # back wall between the real timber dividers.
    for tx in (42.625, 48.875):
        layer(R(tx, 4.03125, 1, .03125), 28, 156, 192, WOOD, BEAM, STALL)
        sign(*T(tx, 4.03125), *T(tx+1, 4.03125), 'MTSTALL')
    for r in [R(42, 15, 4, .4), R(42, 6, 9, .4)]:
        layer(r, 56, 224, 160, 'WFOAK', BEAM, STALL)                    # stall partitions
    for tx in (42, 44.25, 46, 48.25, 51):
        layer(R(tx, 4.1, .2, 1.9), 56, 224, 160, 'WFOAK', BEAM, STALL)
    layer(R(43.2, 16.5, 4, 2.6), 0, 224, 156, 'MTMANU', BEAM, STALL, frictionfactor=0.86, movefactor=0.012)
    # Secret 2: the hay loft over the north stalls, up a chevron lift.
    layer(R(41.5, 9, 3, 3), 96, 224, 190, STRAW, BEAM, 'MTHAYB', special=1024)
    lift(layer, sign, rect(R(42.5, 11.5, 1.5, .5)), (U * 42.5, -U * 12, U * 44, -U * 12), 96, 224, 30, STRAW, BEAM)
    # Tack room, its door, and the one-way back door into the kitchen (tag 63)
    # that only the tack room side can open.
    p.room(48, 14, 6, 6, 0, 144, 180, 'WFWOOD', BEAM, STALL)
    p.door('h', 50, 14, 2, 9, 'MTDOOR', 0, jamb=STALL)
    p.door('h', 49, 20, 2, 63, 'MTDOOR', 0, jamb=STALL)
    p.trigger(U * 48.2, -U * 19.3, U * 51.8, -U * 19.3, dict(special=11, arg0=63, arg1=24, playercross=True),
              0, 144, 180, 'WFWOOD', BEAM, STALL)
    for tx, ty in [(41, 7), (53, 7), (41, 19), (47, 12)]:
        obj(*T(tx, ty), 12124, 0)

    # ------------------------------------------------------ the throne room
    p.room(18, 0, 22, 4, 0, CEIL, 200, FLAG, BEAM, STONE)
    layer(R(27, .25, 3, 3.75, ), 0, CEIL, 206, 'MTRUG', BEAM, STONE)
    # Cut through the carpet too, keeping the frame on both sides.
    p.door('h', 27, 4, 3, 10, 'MTKEYR', 0, key=129, jamb=STONE, floor='MTRUG')
    layer(R(26.5, .25, 4, 1.4), 24, CEIL, 220, 'MTRUG', BEAM, 'MTSTEP')   # dais
    p.void(R(27.75, .06, 1.5, .5))
    sign(U * 27.75, -U * .56, U * 29.25, -U * .56, 'MTTHRON')
    # Exit: the back door of the King's Box.
    layer(R(37, -.25, 1.5, .38), 0, 128, 200, FLAG, BEAM, STONE)
    sign(U * 37.25, -U * -.25 + 0, U * 37.75, -U * -.25, 'RMEXIT', 243)
    # Gold seams in the east wall: the King's Treasury.
    hidden_door(layer, doors, rect(R(40, 1, 0, 2).buffer(HALF, join_style=2, cap_style=2)), 0, 20, 'MTHNT', STONE)
    gold_room(layer, obj, U * 40 + HALF + 504, -U * 2, 0, w=1008, h=448, facing=180, inner='mega', side='N', doors=doors, tag=21)
    for tx in (22, 34):
        obj(*T(tx, 3.4), 12124, 90)

    # ------------------------------------------- secrets 3 and 5, the closets
    # 3: walk-in freezer behind the kitchen, off-shade panel by the serving line.
    closet(layer, obj, doors, rect(p.gap('h', 51, 29, 2)), rect(R(50, 29, 4, 3, HALF)), 0, 22, 'MTHS2', 'RMDECK',
           [(U * 50.9, -U * 31.1, 2012), (U * 52.2, -U * 31.2, 2046), (U * 53.4, -U * 31.2, 2012)], light=230, c=112)
    # 5: the sword in the stone in the gift shop. Pull it and the display case
    # in the south wall slides away (tag 64).
    layer(R(12.2, 27.3, .6, .6), 8, 160, 210, 'MTSTEP', BEAM, 'MTSTEP')
    obj(*T(12.5, 27.6), 12122, 90)
    for face in [(12.2, 27.3, 12.8, 27.3), (12.2, 27.9, 12.8, 27.9), (12.2, 27.3, 12.2, 27.9), (12.8, 27.3, 12.8, 27.9)]:
        sign(U * face[0], -U * face[1], U * face[2], -U * face[3], None, (11, 64, 16))
    layer(p.gap('h', 14.5, 29, 1.5), 0, 0, 180, 'WFTILE', BEAM, STONE, id=64, special=1024)
    doors[64] = ('MTCASE', 0)
    layer(R(14, 29, 2.5, 1.2, HALF), 0, 128, 180, 'WFTILE', BEAM, STONE, special=1024)
    obj(*T(15.2, 29.6), 2046)

    # ---------------------------------------------------------------- things
    put = p.put
    obj(*T(6, 15.9), 6)                                  # yellow: the crown
    obj(*T(51.3, 17.6), 5)                               # blue: tack key
    obj(*T(28.5, 11.8), 12108, 180, special=130, arg0=70)  # the Red Knight
    obj(*T(5, 5.4), 12112)                               # the Lance
    obj(*T(44, 18.5), 2004)                              # Bug Zapper
    for code, tx, ty, n in [
        ('RC', 16, 36, 2), ('RC', 25, 34, 2), ('RC', 46, 37, 2),
        ('WN', 20, 24.5, 4), ('SL', 32, 22, 3), ('WL', 41, 25.5, 2), ('FR', 14, 26.8, 1),
        ('KN', 8.5, 21.5, 1), ('SD', 3.5, 17.5, 1),
        ('WN', 18.5, 12, 3), ('WN', 37.5, 15, 3), ('GU', 23, 5.5, 2), ('GU', 34, 5.5, 2), ('SL', 18.5, 5.8, 3),
        ('RC', 46, 9.5, 2), ('FR', 51, 8, 2), ('GU', 52, 11.5, 2), ('RC', 52.5, 18.6, 2),
        ('WN', 51, 27.4, 4), ('GU', 37, 31.2, 5),
        ('WN', 4, 9.8, 3), ('RC', 12.5, 9.2, 1),
        ('KN', 23, 11.5, 1),
        ('WN', 19.5, 1.4, 3), ('WN', 31.5, 2.9, 2)]:
        put(code, tx, ty, n)
    for code, tx, ty in [('H', 24, 32), ('AM', 31.5, 32), ('MK', 17, 21.5), ('AM', 44.5, 27.5), ('H', 9, 13),
                         ('A', 3, 28), ('AM', 17, 18.6), ('H', 39, 5), ('AM', 53, 5), ('MK', 53, 23),
                         ('AM', 9, 3), ('MK', 35, 8), ('H', 19, 3), ('AM', 28, 31), ('AM', 7, 9)]:
        put(code, tx, ty)
    # Vibe Girl comes with the Smoke Dude by herself.
