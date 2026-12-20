"""The Chapter 1 finale: the Giant Wheel lot behind Rotary Fest's red gate.

The red pass from Bumper Cars opens the gate kiosk at the north fence. A short
lane leads out into the back lot, where the fest's headline ride, a Big Eli
Giant Wheel, turns beyond the northwest fence. The Superintendent waits in the middle
of the lot. He stays on the ground for the whole fight.
At 2000 HP he calls four Shift Leads. At 1000 HP he calls two more, moves
faster and fires a ring of fireballs. The wheel stays in motion as scenery.

His death triggers the fireworks and opens the booth on the north side.
The exit switch there ends Chapter 1 and leads to O'Hare.

Coordinates here are map units, not the sketch units fest.py uses.
"""
from shapely.geometry import Polygon, box
from math import cos, sin, pi

CX, CY = -2040, 4720          # arena centre
APOTHEM = 760                 # octagon: flat sides face the compass points
WHEEL = (CX - 960, CY + 1140)        # Giant Wheel hub (GiantWheel actor, 12069)
BOSS = (CX, CY + 6)          # open asphalt
EXIT_TAG = 70                 # exit booth shutter, raised by FinaleBoss
SKY = 'F_SKY1'


def octagon(r):
    R = r / cos(pi / 8)
    return Polygon([(CX + R * cos(pi / 8 + k * pi / 4), CY + R * sin(pi / 8 + k * pi / 4)) for k in range(8)])


def make_finale(layer, sign, obj, doors):
    def put(r, z, c, light, floor, ceil, wall, **kw):
        layer(box(*r), z, c, light, floor, ceil, wall, **kw)

    def mob(x, y, n, a=270, hard=False):
        obj(x, y, n, a, hard, True)

    # Staff lane from the gate kiosk out to the back lot. Low roof, strip lights.
    put((CX - 48, 3720, CX + 48, 3960), 0, 112, 176, 'ILROAD', 'RFROOF', 'RFSTRP')
    for y in (3780, 3880):
        put((CX - 48, y, CX + 48, y + 16), 0, 104, 224, 'ILROAD', 'RFROOF', 'RFSTRP')
    obj(CX, 3800, 2012); obj(CX, 3860, 2046); obj(CX - 30, 3920, 2049); obj(CX + 30, 3920, 2049)

    # The lot: trampled grass ring, asphalt in the middle, open night sky.
    layer(octagon(APOTHEM), 0, 768, 196, 'ILGRASS', SKY, 'RFEDGE')
    layer(octagon(560), 0, 768, 204, 'ILROAD', SKY, 'RFEDGE')
    # The wheel is on the non-playable grass beyond the northwest boundary.
    # Keep a straight, open sightline from the entrance to the north shutter.

    # Cover: food trailers and generators, the kind of thing parked behind a midway.
    for x, y, w, h, tex in [(CX - 480, CY - 200, 132, 60, 'RFBEEF'), (CX + 480, CY - 200, 132, 60, 'RFLEMO'),
                            (CX - 560, CY + 260, 60, 132, 'RFCAKE'), (CX + 560, CY + 260, 60, 132, 'RFWIN')]:
        put((x - w / 2, y - h / 2, x + w / 2, y + h / 2), 104, 768, 228, 'RFCAN', SKY, tex)
    for x, y in [(CX - 230, CY - 430), (CX + 230, CY - 430), (CX - 330, CY + 40), (CX + 330, CY + 40)]:
        put((x - 32, y - 24, x + 32, y + 24), 56, 768, 196, 'WFRAIL', SKY, 'RMPIPE')
    # Staff trailers in the back corners. The reinforcements come out of these.
    for x in (CX - 470, CX + 470):
        put((x - 96, CY + 560, x + 96, CY + 620), 112, 768, 200, 'RFROOF', SKY, 'RFSTRP')

    # Exit booth on the north side. Its shutter stays down until he is dead.
    # Match the sky above the approach to the booth fascia. Otherwise the
    # shutter texture repeats from the lintel to the top of the outdoor sky.
    put((CX - 80, CY + APOTHEM - 32, CX + 80, CY + APOTHEM), 0, 144, 220, 'WFSTEP', SKY, 'RFSTRP')
    put((CX - 80, CY + APOTHEM, CX + 80, CY + APOTHEM + 144), 0, 128, 224, 'WFSTEP', 'RFROOF', 'RFSTRP')
    # Seal the full booth. A player fits exactly through a 32-unit side gap.
    put((CX - 80, CY + APOTHEM - 16, CX + 80, CY + APOTHEM), 0, 0, 200, 'WFSTEP', 'RFROOF', 'LMSHUT', id=EXIT_TAG)
    doors[EXIT_TAG] = ('LMSHUT', 0)
    put((CX - 80, CY + APOTHEM + 144, CX + 80, CY + APOTHEM + 160), 0, 0, 200, 'WFSTEP', 'RFROOF', 'RFSTRP')
    sign(CX - 30, CY + APOTHEM + 144, CX + 30, CY + APOTHEM + 144, 'RMEXIT', 243)

    # The fight.
    obj(*WHEEL, 12069, 310)
    obj(*BOSS, 12007, 270)
    # Supplies: Doom puts a lot of ammo in a boss arena.
    for x, y, n in [(CX - 640, CY - 120, 17), (CX + 640, CY - 120, 17), (CX - 400, CY + 640, 17), (CX + 400, CY + 640, 17),
                    (CX - 420, CY - 300, 2046), (CX + 420, CY - 300, 2046), (CX - 620, CY + 120, 2049),
                    (CX - 600, CY - 380, 2012), (CX + 600, CY - 380, 2012), (CX - 640, CY + 420, 2012), (CX + 640, CY + 420, 2012),
                    (CX - 120, CY - 560, 2011), (CX + 120, CY - 560, 2011), (CX + 620, CY + 120, 2049),
                    (CX, CY + 640, 2013), (CX, CY - 640, 2018)]:
        obj(x, y, n)
    # String lights and trees along the fence for the midway look.
    for x, y in [(CX - 360, CY - 600), (CX + 360, CY - 600), (CX - 680, CY - 260), (CX + 680, CY - 260),
                 (CX - 600, CY + 420), (CX + 600, CY + 420)]:
        obj(x, y, 12043)
    for x, y in [(CX - 520, CY - 520), (CX + 520, CY - 520), (CX - 280, CY + 700), (CX + 280, CY + 700),
                 (CX - 720, CY + 40), (CX + 720, CY + 40)]:
        obj(x, y, 12021)
