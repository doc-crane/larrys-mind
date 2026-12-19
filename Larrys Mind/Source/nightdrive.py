"""The two late-shift Tempo runs. East always advances the stage.
No keys or timers. Both finish lines work for pedestrians and the car.
"""
from shapely.geometry import Polygon, box

ROAD, WHITE, GOLD, STONE, SKY = 'ILROAD', 'ILWHITE', 'ILYELLOW', 'LMCONC', 'F_SKY1'
# The chopper in nightdrive.zs follows these same two ramps.
LOWER = [(0, 0), (3456, 0), (6016, 1280), (9216, 1280), (11776, 0), (15360, 0)]
LONG = [(3840, 0), (5760, -1920), (10496, -1920), (12416, 0)]


def strip(points, low, high):
    return Polygon([(x, y + low) for x, y in points] + [(x, y + high) for x, y in reversed(points)])


def build(kit, number):
    add, thing, sign = kit.layer, kit.obj, kit.sign
    wacker = number == 11
    roof = 'OHCEIL' if wacker else SKY
    wall = STONE if wacker else 'BWTREES'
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
        sign(x+room, -half, x+room, half, 'LM11B' if wacker else 'LM20C')

    if wacker:
        # Amber concrete viaduct. Steady urban lights between the pillars and
        # a second row of reflective markers make the switchbacks visible.
        pavement(strip(LOWER, -288, 288), STONE, 163, h=6)
        road(LOWER, GOLD, 202, 192)
        thing(920, 0, 12403, 180)
        thing(128, 0, 12405, 0)
        for (a, b), (x, y) in zip(LOWER, LOWER[1:]):
            for u in range(a + 384, x - 64, 768):
                v = round(b + (u-a)*(y-b)/(x-a))
                for side in (-1, 1):
                    off = v + side*244
                    add(box(u-24, off-22, u+24, off+22), 192, 192, 195, STONE, STONE, 'NRPIER')
                    lamp(u-34, off, 2 if b < y else 3 if b > y else 0)
            if b == y:
                for i, u in enumerate(range(a, x-383, 384)):
                    for side in (-288, 288):
                        if a == 0 and i in (0, 1, 4):
                            sign(u, b+side, u+384, b+side, 'LM11A')
                        elif i%2:
                            sign(u, b+side, u+384, b+side, 'LM11B')
                        elif i and a == 11776:
                            sign(u, b+side, u+384, b+side, 'LM11C')
            else:
                for u in range(a+128, x-128, 384):
                    v = round(b + (u-a)*(y-b)/(x-a))
                    lamp(u, v + (202 if b>y else -202), 2 if b<y else 3)

        # Lower the light pool under the supports and break up the ceiling.
        for x, y in [(960,0),(2496,0),(6336,1280),(8128,1280),(12352,0),(13952,0)]:
            pavement(box(x,-191+y,x+80,191+y), ROAD, 156, STONE, c=160, side='NRPIER')
        for x, y in [(1780,0), (7488,1280), (12992,0)]:
            thing(x,y,12400,180)
            for s in (-1,1):
                pavement(box(x-52,y+72*s-5,x+52,y+72*s+5), GOLD,240)
        for x, y in [(3136,0),(7168,1280),(10368,704),(13312,0)]:
            thing(x,y-212,2012)
            thing(x+54,y-212,2049)
        group(2230, 0, (12102,12102,12101,12102))
        group(6550, 1280, (12101,12102,12102))
        group(8370, 1280, (12100,12102,12100))
        group(12000, 0, (12102,12101,12102))
        group(13500, 0, (12100,12102,12102,12100))
        for x,y,mode in [(3096,-198,2),(5760,1320,3),(8912,1480,3),(11520,-72,2)]:
            lamp(x,y,mode)

        # Toll plaza. The strip across the lane flies away as soon as it is
        # struck, and is never a physical lock for a player without the car.
        pavement(box(14208,-640,15360,640), ROAD,210,side='LM11C')
        for s in (-1,1):
            wing(14848,s*384,'LM11C')
            for x in range(14240,15040,128):
                lamp(x,s*176)
        thing(14848,0,12404,180)
        finish(15360,640,192,ROAD,'OHCEIL',192,210)
        return

    # The lanes briefly continue as painted stripes on Arlington Heights Road.
    # A straight shot through the pins is the short route all the way home.
    pavement(box(2816,-480,15360,480), 'ILGRASS', 181)
    road([(2688,0),(15360,0)], GOLD, 205)
    pavement(box(0,-384,2816,384),'ROCARP',185,'OHCEIL',side='LM20A')
    for s in (-1,1):
        for k,name in enumerate(('LM18C','LM20A','LM18B','LM18C','LM20A','LM18B')):
            sign(384*k,s*384,384*(k+1),s*384,name)
        pavement(box(0,s*230-72,2816,s*230+72),'NRMAPLE',202,'OHCEIL')
        pavement(box(0,s*144-14,2816,s*144+14),'NRGUT',198,'OHCEIL')
        for x in range(256,2760,320):
            lamp(x,s*174,1)
    pavement(box(0,-130,2816,130),'NRMAPLE',225,'OHCEIL')
    for x in (504,1136,2024):
        pavement(box(x,-129,x+10,129),'ILBLUE',211,'OHCEIL')
    for x in (640,1496):
        for i in range(-3,4):
            u, v = x-abs(i)*28, i*32
            pavement([(u,v-9),(u+28,v),(u,v+9)],'ILWOOD',176,'OHCEIL')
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
