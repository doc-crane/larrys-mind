"""MAP09: Regional Office, Schaumburg. Monday, 6 AM, a glass tower off Golf Road.

Built from the approved plan drawing (project files chapter-2/09-regional-office.png,
data in chapter-2/source/map09.py) with gridkit: one drawing square is 128 units.
The three floors are drawn side by side, and so are they here. The elevators
between them are Doom teleports behind a button panel in each car:

  ground floor + garage (x 0-22)  ->  lobby car (blue badge)  ->  floor 12 (x 24-60, y 0-21)
  floor 12 freight car (yellow exec card)  ->  floor 30 + roof (x 24-60, y 23-44)

The lobby elevators only go to 12 without an exec card, as the plan says.

The fight with Regional (12109, mod/scripts/chapter2.zs) is set up here:
  * he waits behind his desk in the corner office,
  * phase 2 opens the office's east window (shutter tag 71) and jumps him to
    MapSpot TID 901 on the roof just outside it,
  * phase 3 floats him over MapSpot TID 902 on the helipad with the helicopter,
  * his death special opens the roof access kiosk (tag 72), whose switch ends
    the chapter (MAPINFO: EndSequence LMEnding2).
"""
from gridkit import G
from secret import gold_room, lift

SKY = 'F_SKY1'
EXEC_WINDOW, ROOF_KIOSK = 71, 72
# Doom things
BLUE, YELLOW, RED = 5, 6, 13
STIM, MEDKIT, BONUS, GREEN, BLUEARMOR, SOUL, MEGA, BACKPACK = 2011, 2012, 2014, 2018, 2019, 2013, 83, 8
CLIPS, SHELLS, ROCKETS, CELLS = 2048, 2049, 2046, 17
SHOTGUN, CHAINGUN, LAUNCHER, PLASMA, SSG = 2001, 2002, 2003, 2004, 82
NAILGUN, LANCE = 12111, 12112
RC, CG, LB, GU, KN = 12100, 12101, 12102, 12103, 12106
SL, SD, FR, WL = 12001, 12003, 12004, 12005
REGIONAL, MAPSPOT, TELEDEST, TEMPO = 12109, 9001, 14, 12077
TELEPORT = 71    # Teleport_NoFog(tid, useangle, tag)

ROUTE = [(4.5, 31), (10, 27), (10, 20), (6, 14), (5, 8.5), (4, 4.5), (11, 10.6),
         (27.25, 9.6), (27.25, 16), (29, 18.5), (40, 18.5), (40, 10), (49.5, 10), (49.5, 16), (55, 17.5),
         (30, 9.5), (27.25, 4.5), (27, 27), (34.75, 29.5), (40, 29), (46, 30), (44, 33.5), (43, 35.5),
         (39, 37), (49, 39.5), (55, 37)]


def build(kit):
    g = G(kit)
    g.route = ROUTE
    layer, sign, obj = kit.layer, kit.sign, kit.obj

    def plaque(o, x, y, n, side, tex, z=72, hgt=48, wall='LOWALL', light=200, floor='LOWOOD', special=0):
        g.plaque(o, x, y, n, side, tex, z, hgt, wall, light, floor, 'LOWOOD', special)

    def windows(o, x, y, n, side):
        """Curtain-wall glass along an outside wall of a room."""
        if o == 'h':
            g.wall_sign(x, y, x + n, y, 'LOGLASS', inset=12 * side)
        else:
            g.wall_sign(x, y, x, y + n, 'LOGLASS', inset=12 * side)

    def desk(x0, y0, x1, y1, h=36, c=128, light=192):
        g.block(x0, y0, x1, y1, h, c, light, 'WFWOOD', 'LOCEIL', 'WFOAK')

    def car_button(x, y, o, side, tex, tid):
        """Elevator button panel, 64 wide, centred on (x, y) on a car wall."""
        start = (x if o == 'h' else y) - .25
        plaque(o, start if o == 'h' else x, y if o == 'h' else start, .5, side, tex, 16, 64,
               'LOELEV', 200, 'RMDECK', (TELEPORT, tid, 1, 0))

    # ================================================================ GROUND
    # Parking garage P1. Low concrete deck, the Tempo just parked.
    g.room(.5, 26, 21.5, 43.5, 0, 112, 178, 'LMCONC', 'LMCONC', 'LODECK')
    for gx in (8, 12, 16):
        for gy in (30, 36):
            g.block(gx, gy, gx + 2.4, gy + 4, 8, 112, 150, 'LMCONC', 'LMCONC', 'ILCURB')
            g.block(gx + .95, gy + 1.75, gx + 1.45, gy + 2.25, 0, 0, 150, 'LMCONC', 'LMCONC', 'LMCONC')
    # Entry ramp from Golf Road: the valet carts come barrelling down it.
    for i in range(8):
        x0 = .5 + .75 * i
        g.block(x0, 33.8, x0 + .75, 36.2, 8 * (8 - i), 112, 150 + 4 * i, 'LMCONC', 'LMCONC', 'ILYELLOW')
    g.wall_sign(.5, 33.8, .5, 36.2, 'LMSHUT', inset=12)
    # The amber chevrons point north toward the bright lobby.
    g.wall_sign(.5, 27, .5, 33, 'LOBIAS', inset=12)
    # Storage cage (secret 1): one panel in the cage wall is loose.
    g.room(16, 37.5, 21, 42.5, 0, 112, 170, 'LMCONC', 'LMCONC', 'LMCONC', special=1024)
    g.secret_door('v', 16, 39, 2, 'LMHS3', 'LMCONC', floor='LMCONC', ceil='LMCONC')
    g.put(17, 42, GREEN); g.put(20, 42, ROCKETS); g.put(18.5, 40.5, ROCKETS)

    # Lobby: marble, two storeys tall, glass on both outside walls.
    g.room(.5, 8, 21.5, 26, 0, 256, 208, 'LOMARB', 'LOCEIL', 'LOWALL')
    windows('v', .5, 8, 18, 1); windows('v', 21.5, 8, 18, -1)
    g.gap('h', 6, 26, 5, 0, 112, 176, 'LMCONC', 'LMCONC', 'LMCONC')
    plaque('h', 12, 26, 1, -1, 'LOPARK', 72)
    desk(4, 14, 10, 15.4, 40, 256)
    # Security office (badge on the monitor desk) and the mail room.
    g.room(.5, 1, 10, 8, 0, 128, 192, 'LOCARP', 'LOLITE', 'LOWALL')
    plaque('h', 1, 8, 2, 1, 'LOLOBY', 160, 64)
    g.door('h', 4, 8, 2)
    plaque('h', 6.5, 8, 1, 1, 'LOSECU')
    desk(5.8, 2, 9.6, 3.2)
    g.room(12, 1, 21.5, 8, 0, 128, 192, 'WFTILE', 'LOLITE', 'LOWALL')
    g.door('h', 15, 8, 2, floor='WFTILE')
    plaque('h', 17.5, 8, 1, 1, 'LOMAIL')
    g.block(12.6, 5.6, 17, 6.2, 72, 128, 180, 'WFWOOD', 'LOCEIL', 'LOPOST')
    # Mail chute (secret 2) behind the sorting shelves.
    g.room(18, 1.2, 21.3, 3.8, 0, 128, 150, 'WFTILE', 'LOCEIL', 'LOWALL', special=1024)
    g.secret_door('h', 19, 3.8, 1.5, 'LOHS4', 'LOWALL', floor='WFTILE')
    g.put(20.6, 1.8, BACKPACK); g.put(19.4, 2.4, SHELLS)
    # Lobby elevators: badge turnstiles, the car only knows floor 12.
    g.room(8, 8, 14, 12, 0, 128, 200, 'LOMARB', 'LOLITE', 'LOCAB')
    g.door('h', 10, 12, 2, 'LOBLUE', 130, floor='LOMARB')
    g.units(9.5 * 128, -12.5 * 128, 12.5 * 128, -12 * 128 - 12, 0, 128, 200, 'LOMARB', 'LOCEIL', 'LOWALL')   # turnstile soffit
    car_button(11, 8, 'h', 1, 'LOBT12', 11)
    g.put(11, 10.6, TELEDEST, 270, id=12)

    # ================================================================ FLOOR 12
    g.room(24.5, 1, 30, 7, 0, 128, 200, 'RMDECK', 'LOLITE', 'LOFRT')          # freight car
    car_button(27.25, 1, 'h', 1, 'LOBT30', 30)
    g.put(27.25, 4.5, TELEDEST, 270, id=31)
    g.room(24.5, 7, 30, 13, 0, 128, 196, 'LOCARP', 'LOLITE', 'LOWALL')        # elevator lobby
    # Cut the yellow door after both the freight car and lobby walls exist.
    g.door('h', 25.5, 7, 3.5, 'LOYEL', 131)
    car_button(24.5, 10, 'v', 1, 'LOBTL', 12)
    g.put(27.25, 9.6, TELEDEST, 0, id=11)
    plaque('v', 24.5, 7.6, 2, 1, 'LOFL12', 80)
    g.room(24.5, 13, 30, 20.5, 0, 128, 176, 'LOCARP', 'LOCEIL', 'LOWALL')     # conference room B
    windows('v', 24.5, 13, 7.5, 1)
    desk(25.3, 14.4, 28, 16.8, 32)
    g.door('h', 26, 13, 2)
    # The cubicle farm.
    g.room(30, 1, 50, 20.5, 0, 128, 176, 'LOCARP', 'LOCEIL', 'LOWALL')
    windows('h', 30, 1, 20, 1); windows('h', 30, 20.5, 20, -1)
    g.door('v', 30, 8.5, 3)
    g.door('v', 30, 17.5, 2)
    for ty in (2, 6.55, 11.05, 15.3, 19.55):
        for tx in range(30, 50, 2):
            g.block(tx + .75, ty - .25, tx + 1.25, ty + .25, 0, 128, 214, 'LOCARP', 'LOLITE', 'LOWALL')
    for cx in range(31, 49, 4):
        for cy in (3, 7.5, 12, 16):
            pod(g, cx, cy)
    plaque('v', 50, 13.2, 1, -1, 'LOSERV')
    # Secret 3: a chevron access column in the aisle; ride it into the plenum.
    tag = g.next_tag()
    a, b = g.p(42.25, 10.8)
    # The plenum floor is higher than the aisle ceiling. Leave a full-height
    # landing so the player can simply walk west off the raised platform.
    g.units(a - 96, b, a, b + 64, 0, 200, 190, 'LOCARP', 'LOLITE', 'LOWALL')
    lift(layer, sign, (a, b, a + 64, b + 64), (a, b, a, b + 64), 136, 200, tag, 'RMDECK', 'LOCEIL')
    g.units(a + 64, b, a + 256, b + 64, 136, 200, 150, 'RMDECK', 'LOCEIL', 'LOWALL', special=1024)
    g.put(43.6, 10.55, SOUL)
    # Break room, copy room, server room.
    g.room(50, 1, 59.5, 7, 0, 128, 192, 'WFTILE', 'LOLITE', 'LOWALL')
    windows('h', 50, 1, 9.5, 1); windows('v', 59.5, 1, 6, -1)
    g.door('v', 50, 3, 2)
    g.block(51.5, 2, 57.5, 3.4, 40, 128, 192, 'WFWOOD', 'LOCEIL', 'WFOAK')
    g.room(50, 7, 59.5, 12, 0, 128, 192, 'WFTILE', 'LOLITE', 'LOWALL')
    g.door('v', 50, 8.5, 2)
    g.block(51, 10.5, 55, 11.4, 0, 128, 255, 'LOHOT', 'LOCEIL', 'LOWALL',
            damageamount=5, damageinterval=32, hurtmonsters=True, special=65)    # overheating copier
    g.block(51, 8, 55, 10.4, 56, 128, 192, 'LOCOPY', 'LOCEIL', 'LOCOPY')
    g.room(50, 12, 59.5, 20.5, 16, 128, 120, 'RMDECK', 'LOCEIL', 'LOWALL')
    g.door('v', 50, 15, 2, floor='RMDECK')
    for r in [(50.4, 13.6, 59.1, 14.2), (52.5, 19, 58.5, 19.8)]:                 # live floor cables
        g.block(*r, 16, 128, 200, 'RMPIPE', 'LOCEIL', 'LOWALL',
                damageamount=10, damageinterval=32, hurtmonsters=True, special=65)
    for rx in (51, 54, 57):
        g.block(rx, 14.4, rx + 1.4, 18.8, 128, 128, 120, 'LORACK', 'LORACK', 'LORACK')
    # Secret 4: the IT closet behind an off-shade panel, under the raised floor.
    g.room(59.5, 16, 61, 18.6, 16, 112, 150, 'RMDECK', 'LOCEIL', 'LOWALL', special=1024)
    g.secret_door('v', 59.5, 16.6, 1.4, 'LOHS4', 'LOWALL', h=16, floor='RMDECK')
    g.put(60.25, 17.3, MEGA)

    # ================================================================ FLOOR 30
    # The roof terrace first, so the boardroom and washroom carve into it.
    g.room(50, 30, 59.5, 43.5, 0, 512, 224, 'LOPAD', SKY, 'LMCONC')
    for r in [(59.5 * 128 - 28, -43.5 * 128 + 12, 59.5 * 128 - 12, -30 * 128 - 12),
              (50 * 128 + 12, -43.5 * 128 + 12, 59.5 * 128 - 12, -43.5 * 128 + 28)]:
        g.units(*r, 44, 512, 224, 'LMCONC', SKY, 'LMCONC')                    # parapet
    for r in [(59.5 * 128 - 12, -43.5 * 128 + 4, 59.5 * 128 - 4, -30 * 128 - 12),
              (50 * 128 + 12, -43.5 * 128 + 4, 59.5 * 128 - 4, -43.5 * 128 + 12)]:
        g.units(*r, 44, 44, 224, 'LMCONC', SKY, 'LMCONC')                     # sky rim
    g.block(52, 33, 58, 39, 8, 512, 232, 'LOPAD', SKY, 'ILYELLOW')
    g.units(6912, -4864, 7168, -4608, 8, 512, 240, 'LOPADH', SKY, 'ILYELLOW')
    # Roof access kiosk: its shutter rolls up when Regional dies. The shell is a
    # zero-height sky sector (the Chapter 1 rim trick) so its roofline meets open sky.
    g.units(54.5 * 128 - 12, -43.5 * 128 + 28, 57.5 * 128 + 12, -40.8 * 128 + 12, 128, 128, 224, 'RFROOF', SKY, 'LMCONC')
    g.room(54.5, 40.8, 57.5, 43.2, 0, 128, 220, 'LMCONC', 'RFROOF', 'LMCONC', walls=False)
    g.shutter('h', 55.25, 40.8, 1.5, ROOF_KIOSK, floor='LMCONC', ceil='RFROOF')
    # A solid back wall faces the player inside the kiosk. A two-sided
    # line against the sky shell can only be used from the wrong side.
    g.units(6990, -5530, 7346, -5518, 0, 0, 220, 'LMCONC', 'RFROOF', 'LMCONC')
    g.wall_sign(55.75, 43.2, 56.25, 43.2, 'RMEXIT', 243, inset=-12)
    # An open-air step in front of the shutter keeps the sky over the kiosk roof.
    g.units(55.25 * 128, -40.8 * 128 + 12, 56.75 * 128, -40.8 * 128 + 28, 0, 128, 224, 'LMCONC', SKY, 'LMCONC')

    g.room(24.5, 23.5, 29.5, 29.5, 0, 128, 200, 'RMDECK', 'LOLITE', 'LOFRT')  # freight arrival
    car_button(24.5, 26.5, 'v', 1, 'LOBT12', 31)
    g.put(27, 26.5, TELEDEST, 0, id=30)
    g.room(29.5, 23.5, 40, 32, 0, 160, 200, 'LOCARPR', 'LOLITE', 'LOWALL')    # reception
    windows('h', 29.5, 23.5, 10.5, 1)
    g.door('v', 29.5, 25, 3, floor='LOCARPR')
    plaque('h', 31, 23.5, 2, 1, 'LOFL30', 88)
    desk(31, 26, 37, 27.4, 36, 160)
    g.room(40, 23.5, 52, 32, 0, 160, 192, 'LOCARPR', 'LOLITE', 'LOWOOD')      # boardroom
    windows('h', 40, 23.5, 10.5, 1)
    g.door('v', 40, 28, 2, floor='LOCARPR')
    plaque('v', 40, 26.4, 1, -1, 'LOBRD', 80)
    desk(42, 26, 50, 29.5, 36, 160)
    # Secret 5: the liquor cabinet swings open. Medkits and the good scotch.
    g.room(50.5, 23.5, 51.9, 25, 0, 112, 170, 'LOCARPR', 'LOWOOD', 'LOWOOD', special=1024)
    g.secret_door('h', 50.6, 25, 1.2, 'LOHS5', 'LOWOOD', floor='LOCARPR')
    g.put(51.2, 24.2, MEDKIT); g.put(50.9, 24.6, BONUS); g.put(51.5, 24.6, BONUS); g.put(51.2, 24.9, BONUS)
    # The executive washroom is this map's gold room: gold urinals, Gold Cannon.
    kit.layer(g.r(52, 23.5, 59.5, 30, 12), 0, 0, 200, 'LMGOLDF', 'LMVELV', 'LMGOLDW')
    gold_room(layer, obj, 7136, -3424, 0, 936, 808, facing=180)
    g.secret_door('v', 52, 26, 2, 'LOHNT5', 'LOWOOD', floor='LOCARPR')
    plaque('h', 53.6, 23.5, 2, 1, 'LOURIN', 0, 128, 'LMGOLDW', 232, 'LMGOLDF')
    plaque('h', 56.4, 23.5, 2, 1, 'LOURIN', 0, 128, 'LMGOLDW', 232, 'LMGOLDF')
    # Executive hall, the assistants' pool and Regional's corner office.
    g.room(24.5, 32, 48, 35, 0, 128, 196, 'LOCARPR', 'LOLITE', 'LOWALL')
    g.door('h', 33, 32, 3, floor='LOCARPR')
    g.room(24.5, 35, 36, 43.5, 0, 128, 190, 'LOCARP', 'LOLITE', 'LOWALL')
    windows('v', 24.5, 35, 8.5, 1); windows('h', 24.5, 43.5, 11.5, -1)
    g.door('h', 28, 35, 3)
    for dx, dy in [(26, 37), (30, 37), (26, 40), (30, 40)]:
        desk(dx, dy, dx + 2.5, dy + 2)
    g.room(36, 35, 50, 43.5, 0, 160, 184, 'LOCARPR', 'LOLITE', 'LOWOOD')
    windows('h', 36, 43.5, 14, -1); windows('v', 50, 35, 3, -1); windows('v', 50, 41, 2.5, -1)
    g.door('h', 42, 35, 2, 'LORED', 129, floor='LOCARPR')
    g.units(41.5 * 128, -35.5 * 128, 44.5 * 128, -35 * 128 - 12, 0, 128, 184, 'LOCARPR', 'LOLITE', 'LOWOOD')
    plaque('h', 39.6, 35, 1, -1, 'LOSUITE', 64, 48, 'LOWALL')
    desk(41, 37, 46, 39, 40, 160)
    g.shutter('v', 50, 38, 3, EXEC_WINDOW, 'LOGLASS', floor='LOCARPR', ceil='LOLITE')

    # ================================================================ THINGS
    g.wall_sign(11.5, 26, 13.25, 26, 'LOP1', inset=12)
    g.put(5, 32.2, 1, 62)
    g.put(3.2, 30.6, TEMPO, 180)
    # The blue badge must be within reach from the front of the monitor desk.
    g.put(7, 3.16, BLUE); g.put(56.2, 18.2, YELLOW); g.put(46.5, 29.8, RED)
    # The boss and his marks.
    g.put(43.5, 40.4, REGIONAL, 90, ambush=True, special=11, arg0=ROOF_KIOSK, arg1=16)
    g.put(51.2, 39.5, MAPSPOT, 0, id=901)
    g.put(55, 37, MAPSPOT, 180, id=902)
    # Confiscated in the security office, for Level Select starts.
    for i, w in enumerate((SHOTGUN, SSG, CHAINGUN, PLASMA, NAILGUN, LANCE)):
        g.put(1.4 + i * .7, 6.8, w, 90)
    g.put(35, 37.6, LAUNCHER); g.put(34.4, 38.3, ROCKETS); g.put(35.6, 38.3, ROCKETS)

    # Enemies, as drawn (normal skill; skill_pass makes easy and hard).
    for x, y, t, n in [(2, 35, CG, 3), (14, 28.5, RC, 3), (19, 33, SL, 2),
                       (3, 17, RC, 4), (15, 17, LB, 3), (2.5, 4.5, RC, 2), (15, 5, LB, 3),
                       (27.25, 11, RC, 2), (26, 17.5, FR, 2), (28.5, 19, LB, 4),
                       (34.5, 6.55, LB, 4), (42.5, 15.3, LB, 3), (46.5, 6.55, LB, 3),
                       (38.5, 6.55, SL, 3), (46.5, 15.3, SL, 3), (38.5, 19.4, FR, 2), (34.5, 11.05, SD, 1),
                       (53, 4.8, WL, 3), (57.5, 9.6, SL, 2), (56.2, 16, RC, 3),
                       (37.5, 29.5, RC, 3), (31.5, 29.8, LB, 4), (44, 31, SL, 4), (38, 33.5, FR, 2),
                       (28, 39.5, WL, 3), (33.5, 39.5, LB, 4), (57.5, 31.5, GU, 4), (51.2, 31.2, RC, 2)]:
        g.group(x, y, t, n)

    # Supplies.
    ammo = [SHELLS, CLIPS, CELLS, SHELLS, ROCKETS]
    k = 0
    for x, y, t in [(20, 28, STIM), (1.5, 42.5, 'AM'), (20, 10, MEDKIT), (1.5, 22, 'AM'), (9, 5.5, GREEN),
                    (29, 19.6, 'AM'), (49, 2, MEDKIT), (49, 19.6, STIM), (31, 2, 'AM'), (25.5, 27.5, MEDKIT),
                    (38.5, 30.8, 'AM'), (25.5, 33.5, STIM), (48.5, 41.5, MEDKIT), (59, 42.5, 'AM'),
                    (58.8, 33, CELLS), (58.8, 40, SHELLS), (48.6, 36, BLUEARMOR)]:
        if t == 'AM':
            t = ammo[k % len(ammo)]; k += 1
        g.put(x, y, t)


def pod(g, cx, cy):
    """A four-desk cubicle pod: 48-high fabric partitions round the outside
    with a way in at each end, and a spine down the middle."""
    x0, y0, x1, y1 = cx, cy, cx + 3, cy + 2.6
    t = 1 / 16

    def wall(a, b, c, d):
        g.block(a, b, c, d, 48, 128, 170, 'LOCUBE', 'LOCEIL', 'LOCUBE')
    wall(x0, y0, x0 + 1.1, y0 + t); wall(x1 - 1.1, y0, x1, y0 + t)
    wall(x0, y1 - t, x0 + 1.1, y1); wall(x1 - 1.1, y1 - t, x1, y1)
    wall(x0, y0 + t, x0 + t, y1 - t); wall(x1 - t, y0 + t, x1, y1 - t)
    wall(x0 + t, (y0 + y1) / 2 - t / 2, x0 + 1.2, (y0 + y1) / 2 + t / 2)
    wall(x1 - 1.2, (y0 + y1) / 2 - t / 2, x1 - t, (y0 + y1) / 2 + t / 2)
    # Desks along the end walls.
    for a, c in [(x0 + t, x0 + .55), (x1 - .55, x1 - t)]:
        for b, d in [(y0 + t, y0 + .9), (y1 - .9, y1 - t)]:
            g.block(a, b, c, d, 30, 128, 176, 'WFWOOD', 'LOCEIL', 'WFOAK')
