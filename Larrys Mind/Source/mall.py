"""Woodfield, 1998. Axes follow the published directory, not compass bearings."""
from shapely.geometry import box
from secret import gold_room,hidden_door,closet,lift
from hazards import ESC_UP,ESC_DOWN,RAIL_UP,RAIL_DOWN,escalators,wet_ring

def make_mall(layer,sign,obj,doors,octagon):
    def space(a,b,x,y,h=0,c=272,f='WFTILE',w='WFPLAZA',l=201,t='WFCEIL',**kw):
        layer(box(a,b,x,y),h,c,l,f,t,w,**kw)
    def cover(x,y,w,d,h=54,z=0,c=272,face='WFCASE',top='WFWOOD'):
        space(x-w//2,y-d//2,x+w//2,y+d//2,z+h,c,top,face,188)
    def planter(x,y,z=0,c=272):
        cover(x,y,72,72,29,z,c,'WFPOT','WFGREEN')
        obj(x,y,12031)
    def skylight(a,b,x,y,z=0,c=272):
        space(a,b,x,y,z,c+16,'WFROSE','WFGOLD',239,'WFGLASS')
    def enemy(x,y,n,angle=180,hard=False):
        obj(x,y,12000+n,angle,hard,True)
    def pool(x,y,r,z=0,c=272):
        k=r+64 if z==0 else r+56
        wet_ring(layer,obj,octagon,x,y,k,z,c,'LMWETT',[(k-14,-30),(-k+14,30)])
        # Woodfield court: stepped Roman brick, brass coping, a broad pool
        # and separate illuminated sprays instead of one tall solid cone.
        for size,h,f,w in [(r+18,5,'WFTILE','WFBRICK'),(r+8,10,'WFBRICK','WFBRICK'),
                           (r,20,'WFBRICK','WFBRICK'),(r-7,22,'WFGOLD','WFGOLD'),
                           (r-10,14,'FWATER1','WFBRICK'),(r//4,23,'WFMINT','WFFALL')]:
            layer(octagon(x,y,size),z+h,c,239,f,'WFGLASS',w)
        obj(x,y,12030)
        if z==0:
            for dx,dy in ((0,85),(0,-85),(85,0),(-85,0)):obj(x+dx,y+dy,12036)
    def gate(x,y,tag,tex,key):
        # A low lintel controls the open height. Blocking jambs leave no bypass.
        space(x-32,y-104,x+64,y+104,128,256,'WFMINT','WFBRASS',216)
        for a in [y-104,y+64]:space(x-8,a,x+40,a+40,0,0)
        space(x,y-64,x+32,y+64,128,128,'WFMINT',tex,218,id=tag)
        doors[tag]=(tex,key)

    # Center Court. An actual walkable mezzanine wraps the open well.
    space(-512,-512,512,512)
    space(-3000,0,-2936,64,112,128,'WFCEIL','WFBRASS',206,'WFTILE')
    for a,b,x,y in [(-512,-512,512,-336),(-512,336,512,512),(-512,-336,-336,336),
                    (336,156,512,336),(336,-336,512,-156)]:
        space(a,b,x,y,id=88)
    skylight(-332,-332,332,332)
    pool(0,0,143,c=288)
    for x in [-295,295]:
        for y in [-292,292]:
            planter(x,y,0,288)
    # Short, stepped intermediate entrance to Marshall Field's.
    space(-930,-256,-512,256,48,264,'WFMINT','WFPLAZA',199)
    for i in range(6):
        space(-536-24*i,-256,-512-24*i,256,8*(i+1),264,'WFTILE','WFGOLD',193+i*5)
    sign(-930,-256,-930,256,'WSFIELD')
    obj(-402,0,1,0)
    obj(-404,44,2018)
    obj(-452,-46,2049)
    obj(-820,0,2012)
    obj(-840,104,2002)
    obj(-816,129,2048)
    obj(-134,255,12032)
    obj(114,-289,12032)
    enemy(-105,-206,5,160,True)
    enemy(174,267,1,215)
    enemy(326,-198,3,145)
    enemy(-78,359,4,230)
    enemy(120,420,5,200,True)
    # Paired escalators. The left lane (north) runs up, the right lane down.
    # Treads, risers and handrails scroll with the belt and carry whatever
    # stands on them (hazards.py), so the direction reads at a glance.
    space(336,-156,1216,156,128,272,'WFMINT','WFPLAZA')
    space(336,-156,400,156)
    for i in range(16):
        x=400+i*24
        for a,b,tag in [(-136,-8,ESC_DOWN),(8,136,ESC_UP)]:
            space(x,a,x+24,b,8*(i+1),272,'LMESC','LMESCR',208,id=tag)
        for a,b,tag in [(-156,-136,RAIL_DOWN),(-8,0,RAIL_DOWN),(0,8,RAIL_UP),(136,156,RAIL_UP)]:
            space(x,a,x+24,b,8*(i+1)+34,272,'LMHAND','WFRAIL',180,id=tag)
    escalators(obj)
    for a,b in [(-336,-156),(156,336)]:
        space(512,a,784,b,128,272,'WFTILE','WFBRASS')
    space(784,-336,1216,336,128,272,'WFTILE','WFPLAZA')
    space(1088,-208,1240,208,128,264,'WFROSE','WFGOLD')

    # Hanging sign at the top of the escalators.
    space(870,-336,918,336,128,222,'WFMINT','WFBRASS',218)
    sign(870,-208,870,208,'WFARCH')
    for a,b in [(-336,-208),(208,336)]:
        space(870,a,918,b,128,272,'WFTILE','WFPLAZA')
    # Offset wings. Borrowed light, contrasting floors and an address on each lintel.
    space(-164,512,292,1520)
    space(-292,-1776,164,-512)
    for x,y,way,anchor,header in [(64,512,1,'WSSEARS','WSTOYS'),(-64,-512,-1,'WSJCP','WSGAME')]:
        end=1520 if way>0 else -1776
        sign(x-228,end,x+228,end,anchor)
        a,b=sorted((y,y+way*48))
        space(x-228,a,x+228,b,0,212,'WFMINT','WFBRASS',223)
        sign(x-228,y,x+228,y,header)
        skylight(x-88,min(y,end)+190,x+88,max(y,end)-174)
        planter(x+way*138,y+way*175)
        cover(x-26*way,y+way*398,112,160,55,0,288)
        obj(x+62*way,y+way*359,2008)
        obj(x-145*way,end-way*88,2012)
        obj(x+155*way,end-way*78,2049)
        enemy(x-112*way,y+way*236,4,270 if way>0 else 90)
        enemy(x-101*way,end-way*150,3 if way>0 else 5,270 if way>0 else 90)
        enemy(x+72*way,end-way*188,1,270 if way>0 else 90)
        enemy(x+20*way,end-way*230,1,270 if way>0 else 90,True)
    # KB Toys. Two entrances and parallel shelving for a flanking route.
    space(292,816,950,1360,0,142,'WFTOYFL','WFSHELF',212)
    sign(292,816,292,1360,'WSKB')
    sign(292,1360,950,1360,'WSKBEND')
    for y in (816,1328):
        space(300,y,332,y+32,0,0)
        space(332,y,510,y+32,52,142,'WFWOOD','WFSHELF',229)
    for y in (930,1088,1246):
        cover(694,y,228,52,69,0,142,'WFSHELF')
    cover(354,1088,124,162,63,0,142,'WFSHELF')
    space(848,1024,950,1152,12,154,'WFGOLD','WFSHELF',247,'WFGLASS')
    obj(892,1088,6)
    obj(491,1014,82)
    obj(508,1048,2008)
    enemy(872,903,5,180)
    enemy(520,1256,1,230)
    enemy(863,1203,4,185)
    enemy(700,1032,3,200)
    enemy(620,997,1,160,True)
    # EB. Game wall, console displays and a concealed aquarium passage.
    space(-869,-1490,-292,-862,0,142,'WFEBFL','WFBOX',188)
    sign(-292,-1490,-292,-862,'WSEB')
    sign(-869,-1490,-292,-1490,'WSEBEND')
    for y in (-1490,-894):
        space(-332,y,-300,y+32,0,0)
        space(-510,y,-332,y+32,52,142,'WFWOOD','WFCRT',220)
    for y in (-1350,-995):
        cover(-568,y,146,74,78,0,142,'WFCRT')
    cover(-398,-1174,62,172,40,0,142,'WFBOX')
    space(-869,-1240,-770,-1112,12,154,'WFMINT','WFBOX',245,'WFGLASS')
    obj(-816,-1176,5)
    obj(-697,-1172,2002)
    obj(-693,-1132,2048)
    enemy(-664,-909,1,345)
    enemy(-600,-912,5,330)
    enemy(-712,-1414,4,40)
    space(-1010,-1440,-869,-1312,0,115,'WFEBFL','WFWOOD',133)
    space(-1234,-1440,-987,-700,0,115,'WFEBFL','WFWOOD',151,special=1024)
    for y in (-1320,-1060,-800):
        sign(-1234,y-64,-1234,y+64,'WFPORT')
    sign(-1174,-700,-1046,-700,'WFPORT')
    space(-903,-1440,-869,-1312,0,0,'WFEBFL','WFBRASS',184,id=45)
    doors[45]=('WFPORT',0)
    obj(-1108,-816,2013)
    obj(-1108,-952,2003)
    obj(-1108,-1020,2046)
    # Lateral service shutters in the opposite wall of each shopping wing.
    # The kiosk shields the player from the returning sentry at the storefront.
    for x,y,tag,typ,ang in [(-164,1026,63,4,0),(164,-1610,64,3,180)]:
        way=-1 if x<0 else 1
        a,b=sorted((x,x+way*190))
        space(a,y-72,b,y+72,0,136,'WFEBFL','WFBRASS',158)
        a,b=sorted((x,x+way*24))
        space(a,y-72,b,y+72,0,0,'WFEBFL','WFBRASS',167,id=tag)
        doors[tag]=('LMSHUT',0)
        enemy(x+way*112,y,typ,ang)
        obj(x+way*151,y+42,2008)
    # Long upper concourse, crossing at the side entrance with a second fountain.
    space(1216,-208,2392,208,128,272,'WFTILE','WFPLAZA',198)
    space(1360,-332,1860,332,128,272,'WFTILE','WFPLAZA')
    skylight(1408,-216,1812,216,128)
    pool(1610,0,92,128,288)
    space(1506,-624,1714,-332,128,256,'WFROSE','WFBRASS')
    sign(1506,-624,1714,-624,'WFENT')
    obj(1608,-536,2003)
    planter(1324,130,128)
    planter(1950,-137,128)
    obj(1030,0,2008)
    obj(1200,146,2011)
    enemy(1493,158,3)
    enemy(1696,-229,4)
    enemy(1873,74,1)
    enemy(1990,20,5,180)
    enemy(1600,122,1,200,True)
    enemy(1800,-120,4,160,True)
    enemy(1750,120,3,180,True)
    # The wing has distinct storefronts to keep the fork easy to recognize.
    sign(1612,862,2066,862,'WSCAFE')
    sign(1216,-208,1360,-208,'WFCD')
    sign(1860,208,2120,208,'WSRADIO')
    sign(336,512,512,512,'WFCD')
    # Shops under the balcony. End the ceiling flush with the underside
    # of the mezzanine and keep the 2nd-floor sign above the slab.
    for side,header,stock,mat in [(1,'WFRAD2','WFCRT','WFEBFL'),(-1,'WFBKS','WMSPINE','WFCARP')]:
        # RadioShack faces EB farther south. Its previous bay is now the
        # record store's second window. Waldenbooks keeps the original bay.
        def place(x,y):
            return (y-348,-968-x) if side==1 else (-x,y)
        def shop(a,b,u,v,h=0,wall=stock,light=200):
            space(*place(a,b),*place(u,v),h,112,mat if not h else 'WFWOOD',wall,light)
        shop(164,512,512,822,wall=stock if side==1 else 'WMBOOK')
        sign(*place(164,512),*place(512,512),header)
        for a in (172,464):
            shop(a,521,a+40,570,112,'WFBRASS')
            shop(a,582,a+40,796,68)
        shop(275,625,395,663,42,stock if side==1 else "WMCOVER",225)
        shop(229,776,444,822,52)
        if side==1:sign(*place(229,822),*place(444,822),'WFRADIN')
        obj(*place(330,725),2008 if side==1 else 2011)
    sign(-292,-862,-292,-512,'WFCD2')
    # Pinch point, then the diagonal split to the two 1995 anchors.
    space(2120,-208,2250,208,0,0)
    space(2112,-104,2260,104,128,256,'WFMINT','WFBRASS')
    gate(2160,0,41,'WFYELL',131)
    space(2320,-330,2700,330,128,272,'WFROSE','WFPLAZA',221)
    layer([(2496,-144),(2696,56),(3240,-488),(3040,-688)],128,272,207,'WFTILE','WFCEIL','WFPLAZA')
    space(2896,-960,3616,-460,128,272,'WFROSE','WFPLAZA',208)
    sign(2992,-960,3520,-960,'WSNORD')
    # Optional detour: armor and rocket ammunition to prepare for Lord & Taylor.
    obj(3410,-752,2019)
    obj(3362,-726,2046)
    obj(3310,-780,2008)
    obj(3024,-824,2012)
    cover(3212,-688,128,92,52,128,272,'WFCASE')
    enemy(3430,-638,3,145)
    enemy(3078,-852,4,90)
    # Upper branch. Framed opening into the department store and perfume islands.
    space(2472,210,2680,560,128,256,'WFMINT','WFBRASS')
    # Vertical version of the same keyed shutter.
    for a in (2472,2640):space(a,376,a+40,424,0,0)
    space(2512,384,2640,416,128,128,'WFMINT','WFBLUE',210,id=42)
    doors[42]=('WFBLUE',130)
    space(2336,560,3552,1496,128,304,'WFCARP','WFPLAZA',201)
    # Frame individual eveningwear displays in the glass perimeter.
    for y in (792,1264):
        sign(2336,y-64,2336,y+64,'WFDRESS')
    for x in (2484,3404):
        sign(x-64,1496,x+64,1496,'WFDRESS')
    sign(3000,560,3128,560,'WFDRESS')
    sign(2472,560,2680,560,'WSLORDH')
    sign(2632,1496,3256,1496,'WSLORD')
    skylight(2696,782,3192,1324,128,304)
    for x in [2560,3328]:
        for y in [892,1236]:
            cover(x,y,128,126,67,128,304,'WFCASE')
            cover(x,y,44,44,176,128,304,'WFBRASS')
    cover(2944,1052,204,142,14,128,320,'WFGOLD','WFROSE')
    obj(2944,1052,12002,215,False,True)
    enemy(2760,1380,5,250)
    enemy(3422,792,3,160)
    enemy(3130,1368,4,225)
    obj(2401,660,2012)
    obj(2442,691,2049)
    obj(2904,679,2003)
    obj(2956,701,2046)
    obj(3442,1376,2012)
    obj(2430,1392,2049)
    space(3552,920,3984,1128,128,256,'WFMINT','WFBRASS',208)
    gate(3656,1024,43,'WFRED',129)
    # Parking deck. Clear the top level, take the ramp down and leave from the
    # far end of the lower level.
    def deck(a,b,x,y,z,c,l=168,f='ILROAD',**kw):space(a,b,x,y,z,c,f,'LMCONC',l,'LMCONC',**kw)
    deck(3984,560,4880,1500,128,240)
    for x in range(4096,4880,96):
        for y in (600,1380):deck(x,y-40,x+6,y+40,128,240,170,'ILWHITE')
    for x in (4240,4496,4752):
        # Leave a clean line of sight to the car and its chock.
        for y in ((1336,) if x==4752 else (744,1336)):space(x-20,y-20,x+20,y+20,0,0)
    deck(4650,644,4870,736,128,240,212)
    deck(4200,560,4224,1500,128,192,176)
    sign(4200,920,4200,1160,'WMDECK')
    # Light the turn towards the ramp. Fixtures follow the 128 x 32 ceiling grid.
    for x,y in [(4352,992),(4608,768)]:
        space(x,y,x+128,y+32,128,240,'ILROAD','LMCONC',223,'WMLIGHT')
    for i in range(16):
        deck(4880+32*i,560,4912+32*i,800,120-8*i,240,168-3*i)
    deck(5392,200,6200,1500,0,128,150)
    for x in range(5480,6200,96):
        for y in (260,1440):deck(x,y-40,x+6,y+40,0,128,152,'ILWHITE')
    for x in (5600,5856,6112):
        for y in (600,1100):space(x-20,y-20,x+20,y+20,0,0)
    deck(6100,800,6200,864,0,128,200)
    space(6200,800,6232,864,0,0)
    sign(6200,800,6200,864,'RMEXIT',243)
    for x,y in [(5504,768),(5760,800)]:
        space(x,y,x+128,y+32,0,128,'ILROAD','LMCONC',215,'WMLIGHT')
    enemy(4400,1000,1,180);enemy(4600,800,3,160);enemy(4600,1300,5,200);enemy(4750,1050,4,180)
    enemy(4350,700,1,150,True);enemy(4640,600,1,180,True)
    enemy(5200,680,4,180)
    enemy(5600,698,4,180);enemy(5750,420,3,135);enemy(5900,1250,5,200);enemy(6000,900,1,180)
    enemy(5800,1050,1,170,True);enemy(6050,600,4,160,True);enemy(5500,1300,3,220,True)
    obj(4100,1450,2046);obj(4100,620,2012);obj(4820,1440,2049);obj(5450,260,2011);obj(5450,1440,2011);obj(6120,1440,2046);obj(5980,260,2019)
    # Maintenance panel with gold seams on the lower level's south wall.
    hidden_door(layer,doors,(5700,176,5764,200),0,46,'LMHNT3','LMCONC')
    space(5700,-40,5764,176,0,112,'ILROAD','LMCONC',140,'LMCONC')
    gold_room(layer,obj,5732,-220,0,facing=270,inner='mega',side='S',doors=doors,tag=47)
    # Upper deck: one stained concrete panel in the north wall.
    closet(layer,obj,doors,(4600,1500,4664,1516),(4580,1516,4690,1620),128,48,'LMHS3','LMCONC',
           [(4620,1580,2046),(4660,1580,2019)],'ILROAD','LMCONC',112,180)
    # Lower deck: a loading platform with a lift on its west end.
    space(5900,1300,6100,1440,64,128,'ILROAD','LMCONC',190,'LMCONC',special=1024)
    lift(layer,sign,(5840,1340,5900,1400),(5840,1340,5840,1400),64,128,68,'ILROAD','LMCONC')
    obj(6000,1370,2013)
    sign(3728,1128,3936,1128,'WFPARK')

    # A side route from the KB Toys yellow card to the upper concourse.
    # Both store keys are still required for Lord & Taylor.
    space(950,1024,1014,1152,0,142,'WFSTEP','WFBRASS',211)
    space(966,1024,990,1152,0,0,'WFSTEP','WFBRASS',212,id=44)
    doors[44]=('WFYELL',131)
    space(1014,866,1412,1328,0,164,'WFEBFL','WFBRASS',158)
    space(1014,1024,1050,1152,0,110,'WFEBFL','WFBRASS',208)
    sign(1014,1024,1014,1152,'WMARCADE')
    for i in range(5):
        x=1038+i*72
        for y in (934,1246):
            # The raised cabinet faces, bright screens and overhanging valance
            # sit above solid kick plates, with an open aisle down the middle.
            space(x,y-31,x+64,y+31,96,164,'WFBRASS','WMCAB'+str((i+int(y>1000))%3),231)
    space(1086,1042,1340,1134,0,170,'WFCARP','WFBRASS',208,'WFGLASS')
    obj(1100,1170,2011);obj(1280,1012,2008)
    enemy(1328,1160,1,195)
    # Glass lift. The lower call is automatic on approach, with a repeatable
    # Use control on its face in case the player misses the first trip.
    space(1412,886,1612,1196,128,300,'WFMINT','LMGLAZE',238,'WFGLASS',id=105)
    sign(1412,1024,1412,1152,None,(62,105,40,105))
    space(1612,924,1692,1196,128,300,'WFBRASS','WFBRASS',180,'WFGLASS')
    space(1692,924,1730,1196,128,300,'WFGREEN','WFCASE',180,'WFGLASS')
    # The food court is on the same floor as the second fountain. Leave a
    # full-width clear strip between the two rows of dining booths.
    space(1266,434,2066,862,128,284,'WFCAFE','WMCAFE',223)
    space(1412,858,1612,886,128,284,'WFBRASS','WFBRASS',212)
    space(1524,332,1708,466,128,256,'WFMINT','WFBRASS',211)
    # The north passage extends past the room boundary. Mount the sign on
    # the visible concourse lintel and keep 96 units of headroom below it.
    space(1524,332,1708,348,128,224,'WFMINT','WFBRASS',221)
    sign(1524,332,1708,332,'LMFOOD')
    for x in (1400,1820):
        for y in (556,744):
            layer(octagon(x,y,47),164,284,225,'WFOAK','WFBOOTH', 'WFBOOTH')
            for dy in (-67,67):
                cover(x,y+dy,84,26,22,128,284,'WFBOOTH','WFBOOTH')
            obj(x,y,12034);obj(x,y,12033)
    cover(1992,642,82,352,44,128,284,'WFWOOD','WFWOOD')
    obj(1314,500,2012);obj(1910,802,2008)
    enemy(1306,698,5,30);enemy(1880,514,1,150)
    # Vinyl shop. A shutter on the existing EB trap circuit covers the west
    # pane until the blue platform is reached. Both panes break on impact.
    space(206,-1086,810,-621,0,152,'WFCARP','WFWOOD',191)
    space(164,-1024,230,-896,0,112,'WFSTEP','WFBRASS',221)
    space(166,-1024,182,-896,0,0,'WFSTEP','WFBRASS',195,id=64)
    space(192,-1024,208,-896,0,112,'WFSTEP','WFBRASS',222)
    space(208,-650,336,-512,0,112,'WFSTEP','WFBRASS',223)
    space(208,-562,336,-536,0,112,'WFSTEP','WFBRASS',222)
    # Hang the sign beneath the mezzanine, just in front of the glass.
    space(208,-534,336,-520,0,80,'WFSTEP','WFBRASS',216)
    sign(208,-520,336,-520,'WMVINYL')
    for x,y in [(303,-798),(670,-936),(666,-736)]:
        cover(x,y,152,72,42,0,152,'WFCD','WFOAK')
    for x in (334,444,554,664):
        layer(octagon(x,-1044,29),9,152,225,'WFSTEP','WFCEIL','WFBRASS')
        layer(octagon(x,-1044,9),10,152,232,'WFROSE','WFCEIL','WFBRASS')
    obj(450,-1002,2049);obj(727,-831,2011)
    enemy(510,-714,1,232);enemy(748,-868,4,188)

    # The chock is shootable. Its car waits for the warning before rolling.
    obj(4734,672,12081,0)
    obj(4794,688,12082,0)
    # One warning at each entrance to the rolling car's path.
    for x,y in ((4896,780),(5412,780)):obj(x,y,12080,180,arg0=3)

