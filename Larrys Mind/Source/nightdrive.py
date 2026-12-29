"""The drive home on Arlington Heights Road, MAP20. MAP11 is tollway.py. East always advances the stage.
No keys or timers. Both finish lines work for pedestrians and the car.
"""
from shapely.geometry import Polygon, box

ROAD, WHITE, GOLD, STONE, SKY = 'ILROAD', 'ILWHITE', 'ILYELLOW', 'LMCONC', 'F_SKY1'
# MAP11's lanes. The chopper in nightdrive.zs follows these same two ramps.
LOWER = [(0, 0), (3456, 0), (6016, 1280), (9216, 1280), (11776, 0), (15360, 0)]
LONG = [(3840, 0), (5760, -1920), (10496, -1920), (12416, 0)]


def strip(points, low, high):
    return Polygon([(x, y + low) for x, y in points] + [(x, y + high) for x, y in reversed(points)])


def build(kit, number):
    add, thing, sign = kit.layer, kit.obj, kit.sign
    roof, wall = SKY, 'BWTREES'
    # Park ahead of the player rather than on top of the player start.
    # TempoDrive seats them when the arrival card clears.
    thing(112, 0, 1, 0)
    thing(224, 0, 12077, 0, arg0=1)
    thing(110, -88, 2001)
    thing(110, -144, 2049)

    def pavement(poly, floor, light, top=roof, h=0, c=192, side=wall, **kw):
        add(poly, h, c, light, floor, top, side, **kw)

    def road(points, color, light, width=168, paint=WHITE):
        pavement(strip(points, -width, width), ROAD, light)
        for side in (-1, 1):
            band = side * (width - 12)
            pavement(strip(points, band - 3, band + 3), paint, light + 12)
        for (a, b), (x, y) in zip(points, points[1:]):
            for u in range(a + 64, x - 128, 256):
                v = round(b + (u-a)*(y-b)/(x-a))
                z = round(b + (u+112-a)*(y-b)/(x-a))
                pavement(strip([(u, v), (u+112, z)], -4, 4), color, light+12)

    def wing(x, y, texture):
        # Square to the motorist. Full art height on a raised face.
        add(box(x, y - 192, x + 40, y + 192), 192, 192, 222, STONE, roof, texture)

    def lamp(x, y, mode=0):
        thing(x, y, 12402, 180, arg0=mode)

    def group(x, y, types):
        # A straight line through the pack will catch several but not everyone.
        for i, typ in enumerate(types):
            thing(x + 74*i, y + (0, -48, 62, 25, -15)[i], typ, 180, False, True)

    def finish(x, room, half, floor, top, ceiling, light):
        # The exit line crosses the entire garage, even along its very edges.
        pavement(box(x, -half, x+room, half), floor, light, top, c=ceiling, side=STONE)
        pavement(box(x+room-256, -half, x+room, half), 'NRFIN', light+20, top, c=ceiling, side=STONE)
        sign(x+room-256, -half, x+room-256, half, None, dict(special=243, playercross=True))
        sign(x+room, -half, x+room, half, 'LM20C')

    # The lanes briefly continue as painted stripes on Arlington Heights Road.
    # A straight shot through the pins is the short route all the way home.
    pavement(box(2816,-480,15360,480), 'ILGRASS', 181)
    road([(2688,0),(15360,0)], GOLD, 205)
    pavement(box(0,-384,2816,384),'ROBCARP',185,'OHCEIL',side='LM20A')
    for s in (-1,1):
        for k,name in enumerate(('LM18C','LM20A','LM18B','LM18C','LM20A','LM18B')):
            sign(384*k,s*384,384*(k+1),s*384,name)
        pavement(box(0,s*230-72,2816,s*230+72),'NRMAPLE',202,'OHCEIL')
        pavement(box(0,s*144-14,2816,s*144+14),'NRGUT',198,'OHCEIL')
        for x in range(256,2760,320):
            lamp(x,s*174,1)
    pavement(box(0,-130,2816,130),'NRMAPLE',225,'OHCEIL')
    for x in (504,1136,2024):
        pavement(box(x,-129,x+10,129),'NRGUT',211,'OHCEIL')
    for x in (640,1496):
        for i in range(-3,4):
            u, v = x-abs(i)*28, i*32
            pavement([(u,v-9),(u+28,v),(u,v+9)],'WFOAK',176,'OHCEIL')
    for s in (-1,1):
        wing(2552, s*376, 'LM20A')
    # Broad lawn below the junction. A chain of landscaped island sectors
    # separates a playable bonus loop from the direct lane on its north rim.
    pavement(Polygon([(3456,-480),(5376,-2400),(10880,-2400),(12800,-480)]),
             'ILGRASS',184,side='BWTREES')
    road(LONG, WHITE, 207, 176, GOLD)
    island = [(4576,-344),(5760,-1528),(10496,-1528),(11680,-344)]
    pavement(island,'BWIVY',192,h=44,side='ILCURB')
    for x in (6320,6790,9360,9800):
        thing(x,-1130,12031)
    # Lit tiered volcano with a lava pool and a plume, visible on both routes.
    for radius,h in ((608,80),(504,128),(406,184),(320,256),(226,320),(144,336)):
        hill = kit.octagon(8096,-936,radius)
        pavement(hill,'RMROCK' if radius>144 else 'NRLAVA',190 if radius>144 else 250,
                 c=520,h=h,side='RMROCK' if radius>144 else 'NRLAVA')
    thing(8096,-936,12402,0,arg0=5)
    for offset in (-1,1):
        for x in (5568,8256,10944):
            if offset == 1:
                sign(x,480,x+384,480,'LM20B')
            elif 5760 <= x <= 10496:
                sign(x,-2400,x+384,-2400,'LM20B')
    wing(5440,-768,'LM20B')
    wing(5824,-2290,'LM20B')
    # The blue-green markers always lead straight through to Larry's street.
    for x in range(2944,15104,448):
        lamp(x,208,1)
        if x<3520 or x>4760 and x<11400 or x>12900:
            lamp(x,-208,1)
    for (a,b),(x,y) in zip(LONG,LONG[1:]):
        for u in range(a+192,x,392):
            v=round(b+(u-a)*(y-b)/(x-a))
            lamp(u,v-214,3 if y<b else 2 if y>b else 0)
    lamp(3560,-192,4)
    lamp(3352,232,6)
    for x in (3440,4272,6312,7400,9248,10016,12064,13280,14496):
        thing(x,342,12021 if x%3 else 12022)
    for x in (5520,7488,8512,10112,12352,13376):
        thing(x,204,2012)
        thing(x+56,204,2049)
    for x in (6320,8340,9912):
        thing(x,-2176,2012)
        thing(x+56,-2176,2049)

    # Every rack is a true ten-pin triangle. The head pin can sweep its own
    # neighbours, or you can turn back to pick up a spare.
    # Four regular racks give drivers 10 misses to spare for the gold rush.
    # Taking the bonus branch doubles pin points and brings the party forward.
    for rack,(x,y) in enumerate([(888,0),(1864,0),(6072,-1920),(8544,-1920),(10112,-1920),
                                 (13824,0),(6720,0)]):
        for row in range(4):
            for col in range(row+1):
                thing(x+row*38,y+(2*col-row)*23,12401,180,arg0=rack,arg1=row)
    group(3056,0,(12004,12004))
    group(5032,0,(12001,12004,12004))
    group(8192,0,(12004,12004))
    group(11136,0,(12001,12004,12004))
    group(6456,-1920,(12001,12001,12004))
    group(7408,-1920,(12004,12001,12004,12001))
    group(9040,-1920,(12001,12004,12004,12001,12004))
    group(12992,0,(12004,12001,12004))

    # Drive between a final pair of teal lamps into the actual open garage.
    for s in (-1,1):
        wing(15040,s*384,'BWTREES')
        for x in (14560,14880,15008,15296):
            lamp(x,s*160,1)
    pavement(box(14848,-148,15360,148),STONE,221)
    finish(15360,576,192,STONE,'ROCEIL',192,205)
