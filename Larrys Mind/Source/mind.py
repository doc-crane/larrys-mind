"""MAP10: Inside Larry's Mind, the secret level (Doom's secret-level slot).

Reached only from the giant bong in Suite 1420 on MAP06; the exit wakes you
up in the Medieval Times lot (MAP07). Built from the approved plan drawing
(project files chapter-2/secret-inside-larrys-mind.png, data in
chapter-2/source/map10.py) with gridkit: one drawing square is 128 units.

Chapter 1, remembered on a high: the Smoke Room hub with a bong taller than
you, then three warped memories, each holding a key: the Arizona mine
melting (blue, guarded by the Superintendent's ghost), the Rose Garden cafe
hung upside down (yellow) and the Woodfield fountain court flooded (red).
The north smoke hall's blue, yellow and red doors lead to the Big Head.

Joe D's face is a single animated target on the north wall. His glowing
mouth lines up with autoaim. Three rockets or Gold Cannon shots on separate
openings raise the WAKE UP booth (tag 73), whose switch is the exit.
"""
from gridkit import G
from shapely.geometry import box

SKY = 'F_SKY1'
WAKE_BOOTH = 73
BLUE, YELLOW, RED = 5, 6, 13
STIM, MEDKIT, BLUEARMOR, MEGA, BACKPACK = 2011, 2012, 2019, 83, 8
CLIPS, SHELLS, ROCKETS, CELLS, ROCKET1 = 2048, 2049, 2046, 17, 2010
LAUNCHER = 2003
RC, CG, LB, GU, KN = 12100, 12101, 12102, 12103, 12106
SL, SUPT, SD, FR, WL, VG = 12001, 12113, 12003, 12004, 12005, 12006
JOED, BOSSTARGET = 12110, 87
DANCERS, GOLDPILE, GOLDCANNON, BIGWHEEL, LIGHTS, JET = (12060, 12061, 12062), 12063, 12064, 12041, 12043, 12030

ROUTE = [(25, 23.6), (15, 20), (6, 17.6), (25, 22), (35, 20), (43, 18), (25, 24), (25, 33), (25, 36.6),
         (25, 30), (25, 12.6), (25, 9), (25, 7.6)]


def build(kit):
    g = G(kit)
    g.route = ROUTE
    layer, sign, obj = kit.layer, kit.sign, kit.obj

    # ------------------------------------------------------------ the Smoke Room
    g.room(19, 15, 31, 25, 0, 256, 176, 'LXSMKF', 'LXSMOK', 'LXSMOK')
    for hall, c in [((23, 8, 27, 15), 128), ((23, 25, 27, 31), 192), ((12, 18, 19, 22), 192), ((31, 18, 38, 22), 192)]:
        g.room(*hall, 0, c, 168, 'LXSMKF', 'LXSMOK', 'LXSMOK')
    for o, x, y, c in [('h', 23, 15, 128), ('h', 23, 25, 192), ('v', 19, 18, 192), ('v', 31, 18, 192)]:
        g.gap(o, x, y, 4, 0, c, 172, 'LXSMKF', 'LXSMOK', 'LXSMOK')
    # Thick smoke along the west side of the room: it hangs in the air.
    g.block(19.3, 15.3, 22.3, 24.7, 0, 256, 148, 'LXSMKF', 'LXSMOK', 'LXSMOK', fadecolor=0x6a5078)
    # The giant bong: a glass tube taller than you on a wide base, with its stem.
    cx, cy = g.p(25, 20)
    layer(kit.octagon(cx, cy, 150), 24, 256, 190, 'RMDECK', 'LXSMOK', 'RMPIPE')
    layer(kit.octagon(cx, cy, 60), 256, 256, 200, 'WFMINT', 'WFMINT', 'WFMINT')
    g.units(cx + 60, cy - 14, cx + 140, cy + 14, 72, 256, 196, 'RMPIPE', 'LXSMOK', 'RMPIPE')
    g.units(cx + 116, cy - 24, cx + 156, cy + 24, 96, 256, 210, 'RMPIPE', 'LXSMOK', 'RMPIPE')
    g.plaque('h', 13, 18, 1, 1, 'LXMINE', 96, 48, 'LXSMOK', 190, 'LXSMKF', 'LXSMOK')
    g.plaque('h', 36, 18, 1, 1, 'LXCAFE', 96, 48, 'LXSMOK', 190, 'LXSMKF', 'LXSMOK')
    g.plaque('v', 23, 28.5, 1, 1, 'LXFOUN', 96, 48, 'LXSMOK', 190, 'LXSMKF', 'LXSMOK')

    # ------------------------------------------------------------ Arizona mine, melting
    g.room(2, 10, 12, 28, 0, 192, 168, 'LXSAND', 'LXROCK', 'LXROCK')
    g.door('v', 12, 18, 4, 'LMSHUT', floor='LXSAND', ceil='LXROCK')
    for r in [(4, 14, 10, 15), (4, 19, 10, 20)]:
        g.block(*r, 40, 192, 160, 'LXSAND', 'LXROCK', 'LXROCK')
    g.block(4, 21.3, 10, 23.5, -16, 192, 232, 'LAVA1', 'LXROCK', 'LXROCK',
            damageamount=10, damageinterval=32, hurtmonsters=True, special=65)
    # Secret 1: the mine cart siding behind an off-shade rock panel.
    g.room(2.5, 25, 6.5, 27.6, 0, 128, 180, 'LXSAND', 'LXROCK', 'LXROCK', special=1024)
    g.secret_door('h', 3.5, 25, 2, 'LXHS', 'LXROCK', floor='LXSAND', ceil='LXROCK')
    g.put(5.6, 26.6, BLUEARMOR); g.put(3.6, 26.6, ROCKETS)

    # ------------------------------------------------------------ Rose Garden cafe, upside down
    g.room(38, 10, 48, 28, 0, 224, 196, 'WFCEIL', 'WFCARP', 'LXRGWIN')
    g.door('v', 38, 18, 4, 'LXRGNAM', floor='WFCEIL', ceil='WFCARP')
    g.wall_sign(39, 10, 43, 10, 'LXRGMEN', inset=12)
    for r in [(40, 14, 46, 15.2), (40, 17.6, 42.4, 18.8), (43.6, 17.6, 46, 18.8)]:
        g.block(*r, 0, 168, 190, 'WFCEIL', 'WFWOOD', 'WFOAK')                 # tables on the ceiling
    g.block(40, 22, 46, 23, 40, 224, 200, 'WFWOOD', 'WFCARP', 'WFCAFE')         # the counter
    g.block(39, 25, 43, 27, 0, 224, 210, 'LMWETT', 'WFCARP', 'LXRGWIN',
            frictionfactor=0.97, movefactor=0.022)                             # spilled coffee
    # Secret 2: behind the counter, a nod to MAP02's.
    g.room(43.5, 24.5, 47.5, 27.5, 0, 128, 200, 'WFCEIL', 'WFCARP', 'LXRGWIN', special=1024)
    g.secret_door('v', 43.5, 25.5, 2, 'LXHS2', 'LXRGWIN', floor='WFCEIL', ceil='WFCARP')
    g.put(46.4, 26.4, MEGA); g.put(46.6, 25.2, CELLS)

    # ------------------------------------------------------------ Woodfield fountain, flooded
    g.room(12, 31, 38, 39, 0, 288, 200, 'LXTILE', 'WFGLASS', 'LXPLAZ')
    for x in (16,24,32):
        g.wall_sign(x,39,x+2,39,'LXPLAZ',inset=-12)
    for y in (13,20,25):
        g.wall_sign(48,y,48,y+1.5,'LXRGWIN',inset=-12)
    g.door('h', 23, 31, 4, 'WFMINT', floor='LXTILE', ceil='WFGLASS')
    for r in [(13, 32, 21, 38), (29, 32, 37, 38)]:
        g.block(*r, -24, 288, 186, 'FWATER1', 'WFGLASS', 'WFMINT',
                frictionfactor=0.85, movefactor=0.012, fadecolor=0x203c58)   # deep water: wade slowly
    g.block(22, 33, 28, 36, 8, 288, 214, 'WFGOLD', 'WFGLASS', 'WFPOT')
    # Secret 3: dive the fountain. The coin bed is deep, with a step to climb out.
    g.block(22.3, 33.3, 27.7, 35.7, -40, 288, 220, 'LMGOLDF', 'WFGLASS', 'WFMINT', special=1024)
    g.block(22.3, 35.2, 27.7, 35.7, -16, 288, 220, 'WFGOLD', 'WFGLASS', 'WFMINT')
    g.put(25, 34.4, JET); g.put(24, 34.4, BACKPACK)
    for x in (23, 26, 27):
        g.put(x, 34, GOLDPILE)

    # ------------------------------------------------------------ Rotary Fest: the gold room
    # The fest lot under the night sky, the wheel turning forever, coins pouring.
    g.room(38, 30, 48, 39, 0, 384, 232, 'RFGRASS', SKY, 'LMGOLDW', special=1024)
    g.secret_door('v', 38, 34, 3, 'LXHNT', 'LXPLAZ', floor='LXTILE', ceil='WFGLASS')
    g.block(39.2, 37.6, 40.4, 38.8, 16, 384, 240, 'LMGOLDF', SKY, 'LMGOLDW')
    g.block(39.45, 37.85, 40.15, 38.55, 32, 384, 255, 'LMGOLDF', SKY, 'LMGOLDW')
    g.put(39.8, 38.2, GOLDCANNON, 0)
    g.put(43, 34.2, BIGWHEEL, 180)
    for (x, y), k in zip([(40, 31.3), (46.5, 31.3), (40.5, 36.4), (46.5, 37.8), (44, 37.8), (46.8, 34.5)], (0, 1, 2, 1, 0, 2)):
        g.put(x, y, DANCERS[k], 180)
    for x, y in [(39, 31), (47, 31), (47, 38.4), (41.5, 38.4), (39, 35), (47.2, 33),
                 (41, 32.4), (45, 32.4), (42, 36.8), (45.5, 36.2), (39.6, 33.4), (46.2, 35.6)]:
        g.put(x, y, GOLDPILE)
    for x, y in [(38.6, 30.6), (47.4, 30.6), (47.4, 38.6)]:
        g.put(x, y, LIGHTS)
    g.plaque('v', 48, 33, 1, -1, 'LXFEST', 176, 48, 'LMGOLDW', 232, 'LMGOLDF', 'LMVELV')

    # ------------------------------------------------------------ the north smoke hall
    g.door('h', 23, 14, 4, 'LXBLUE', 130, floor='LXSMKF', ceil='LXSMOK')
    g.door('h', 23, 11.5, 4, 'LXYEL', 131, floor='LXSMKF', ceil='LXSMOK')
    g.door('h', 23, 9, 4, 'LXRED', 129, floor='LXSMKF', ceil='LXSMOK')

    # ------------------------------------------------------------ the Big Head
    g.room(8, 0, 42, 8, 0, 512, 156, 'LXFLSH', 'LXFLSH', 'LXFLSH')
    g.gap('h', 23, 8, 4, 0, 128, 160, 'LXFLSH', 'LXSMOK', 'LXFLSH')
    # Cover: two raised flesh ledges, one step up.
    for r in [(13, 3.5, 17, 5), (33, 3.5, 37, 5)]:
        g.block(*r, 24, 512, 150, 'LXFLSH', 'LXFLSH', 'LXFLSH')
    # Recess the smoke backdrop only. Keep Joe in the room so his mouth
    # is on the firing line even when playing with vertical look disabled.
    fx, fy = g.p(25, 0)
    g.units(fx - 184, fy - 13, fx + 184, fy + 80, 0, 284, 185, 'LXFLSH', 'LXSMOK', 'LXSMOK')
    for offset in (-188, 188):
        g.units(fx + offset - 14, fy - 96, fx + offset + 14, fy - 12,
                296, 512, 204, 'WFGOLD', 'LXFLSH', 'RMPIPE')
    kit.obj(fx, fy - 112, JOED, 270, False, True, special=11, arg0=WAKE_BOOTH, arg1=16)
    # The WAKE UP booth on the north wall, east of the face. Opens when he dies.
    kit.layer(g.r(33.75, -1.4, 35.25, 0, 12), 0, 0, 200, 'LXSMKF', 'LXSMOK', 'LXSMOK')
    kit.layer(g.r(33.75, -1.4, 35.25, 0, -12), 0, 128, 220, 'LXSMKF', 'LXSMOK', 'LXSMOK')
    g.shutter('h', 34, 0, 1, WAKE_BOOTH, floor='LXSMKF', ceil='LXSMOK')
    g.wall_sign(34.25, -1.4, 34.75, -1.4, 'RMEXIT', 243, inset=12)
    g.plaque('h', 35.6, 0, 1, 1, 'LXWAKE', 136, 48, 'LXFLSH', 200, 'LXFLSH', 'LXFLSH')
    for x, y in [(12, 4), (18, 2.5), (25, 4.5), (32, 2.5), (38, 4), (15, 6.6), (35, 6.6), (21, 6.6), (29, 6.6)]:
        g.put(x, y, BOSSTARGET, 270)

    # ------------------------------------------------------------ things
    g.put(25, 23.9, 1, 90)
    g.put(4.5, 12.5, BLUE); g.put(46, 12.5, YELLOW); g.put(25.5, 36.7, RED)
    g.put(8.5, 13.6, SUPT, None, ambush=True)
    g.put(9, 26.2, LAUNCHER)
    g.put(25, 10.2, LAUNCHER)  # spare on the way in if the mine one was missed
    g.put(26, 10.2, ROCKETS)
    for x, y, t, n in [(21, 17, SD, 3), (29, 23.5, SD, 1), (25, 27.5, SD, 2),
                       (15.5, 21.4, VG, 1), (34.5, 21.4, VG, 1),
                       (5, 12, SL, 4), (10, 24.6, FR, 2),
                       (41, 16.4, WL, 3), (46, 20, FR, 2), (39.5, 12, SL, 2),
                       (15, 35.5, RC, 3), (32, 35.5, LB, 5), (19.4, 37.4, CG, 2),
                       (30, 2.5, GU, 3), (13, 5, GU, 3), (11, 2, KN, 2), (39, 2, KN, 2)]:
        g.group(x, y, t, n)
    for x, y, t in [(19.5, 21, STIM), (30, 21, SHELLS), (2.8, 18, MEDKIT), (47, 26.5, CLIPS),
                    (13, 36.5, ROCKETS), (36, 35.5, ROCKETS), (25, 26, MEDKIT),
                    (10, 7, ROCKETS), (40, 7, ROCKETS), (20, 7.2, ROCKETS), (30, 7.2, ROCKETS),
                    (9, 1, CELLS), (41, 1, CELLS), (25, 12.6, MEDKIT), (24, 10.2, ROCKETS)]:
        g.put(x, y, t)
