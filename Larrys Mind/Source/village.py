"""MAP02 - a compressed Elk Grove Village, Illinois. North is up."""
from shapely.geometry import box
from secret import gold_room,hidden_door,closet,lift
import hazards
def make_village(layer,slab,sign,obj,foe,smoker,runner,wine,doors):
    grass,road,brick,sky='ILGRASS','ILROAD','ILBRICK','F_SKY1'
    curb,wood,metal='ILCURB','ILPLANK','RMDECK'
    def out(a,b,x,y,h=0,f=grass,w=brick,light=196,c=640,**kw):
        layer(box(a,b,x,y),h,c,light,f,sky,w,**kw)
    def deco(x,y,i):obj(x,y,12020+i)
    def block(a,b,x,y,h=94,w="ILCARGO"):
        out(a,b,x,y,h,metal,w,175)
    def overhead(x,y,width,name):
        out(x-20,y,x,y+width,0,road,brick,212,176)
        sign(x,y,x,y+width,name)
    def locked(x,y,tag,tex,key,trim=0):
        slab(x-48,y,x+80,y+224,0,128,182)
        slab(x-18,y-trim,x+50,y+48,0,0)
        slab(x-18,y+176,x+50,y+224+trim,0,0)
        slab(x,y+48,x+32,y+176,0,0,195,id=tag)
        doors[tag]=(tex,key)
    for i,(x,y) in enumerate([(-950,-160),(-1140,490),(-860,850),(-1020,1340),
                               (-830,1850),(595,2220),(802,1890),(1330,2150),
                               (2170,2400),(2910,2320),(3780,1800),(3890,620),(3650,-490)]):
        deco(x,y,1+i%2)
    # Higgins Road & Arlington Heights Road. Pasture west of the road.
    out(-685,-245,490,1000,4)
    out(-109,-245,109,1000,0,road)
    out(-5,-245,5,292,0,'ILYELLOW')
    out(-5,522,5,984,0,'ILYELLOW')
    for x in [-105,101]:out(x,-245,x+4,1000,0,'ILWHITE')
    out(-685,292,890,522,0,road)
    for a,b in [(-685,-113),(113,878)]:out(a,402,b,412,0,'ILYELLOW')
    for x in range(-100,100,25):
        for y in [252,530]:out(x,y,x+14,y+34,0,'ILWHITE')
    out(490,243,878,292,5,curb)
    out(490,522,878,571,5,curb)
    out(-505,545,-155,919,9)
    # Timber rails with posts enclose the noncombatant elk.
    for a,b,x,y in [(-518,549,-147,555),(-518,914,-147,920),(-518,550,-512,920),(-153,550,-147,920)]:
        out(a,b,x,y,35,wood,wood,178)
    for y in [552,917]:
        for x in [-515,-392,-270,-150]:out(x-5,y-5,x+5,y+5,48,wood,wood)
    for y in (673,795):out(-155,y-5,-145,y+5,48,wood,wood)
    for x,y in [(-260,635),(-418,814),(-325,853)]:deco(x,y,0)
    # Water tower, street blades and the welcome sign.
    deco(169,797,3);block(137,765,201,830,40,brick)
    deco(-134,251,6);deco(161,249,5);out(130,259,200,284,32,grass,brick)
    for x,y,k in [(-310,133,2),(-420,-156,1),(360,150,1),(322,23,2),
                  (-615,610,1),(-564,921,2),(-230,962,1),(405,599,2),(389,857,1),
                  (-182,-133,1),(196,-152,1),(-602,-115,1),(-633,32,2)]:deco(x,y,k)
    # A Busse Woods shelter and concealed supply stop.
    slab(-685,88,-456,275,4,108,142)
    out(-645,275,-485,290,4,grass,brick,208,156)
    out(-456,88,-446,275,4,grass,brick,187,156)
    out(-685,78,-456,88,4,grass,brick,187,156)
    sign(-645,275,-485,275,'ILWOOD')
    for x in (-683,-481):slab(x,244,x+24,275,0,0)
    out(-665,108,-498,203,4,wood,wood,165,108,special=1024)
    obj(-570,144,2013);obj(-537,161,2008)
    obj(-48,-52,2011);obj(88,153,2008);obj(-83,162,2015)
    wine(-62,472,268);foe(110,709,273);foe(-449,407,330);smoker(520,445,180)
    # Return from the boardwalk to an opened maintenance bay on Higgins.
    slab(563,522,730,690,0,130,168)
    # The sidewalk extends past the shutter. Close both returns so the
    # guards have no firing slit beside the door before the ship trigger.
    for x in (551,730):slab(x,522,x+12,690,0,0)
    slab(563,522,730,550,0,0,195,id=62)
    doors[62]=('ILCARGO',0)
    obj(619,626,12004,230,False,True);foe(705,586,214)
    obj(677,651,2008)
    obj(-211,465,2035);obj(-255,482,2035);obj(227,328,2008);obj(365,394,2011)
    # Pirates' Cove. A boardwalk crosses a shallow boating pond.
    out(-421,965,452,1920,4)
    out(-355,1120,369,1850,-13,"FWATER1",brick,184)
    out(-96,945,96,1120,4,wood,wood,212,167)
    slab(-96,1015,96,1081,4,119,176)
    sign(-96,1015,96,1015,'ILCOVE')
    for x in [-117,96]:block(x,1014,x+21,1082,165,wood)
    out(-68,1110,68,1420,4,wood,wood)
    out(-242,1380,242,1560,8,wood,wood)
    out(-109,1474,109,1680,18,wood,wood)
    out(-83,1524,83,1610,27,wood,wood,242)
    out(-125,1660,125,1778,40,wood,wood)
    deco(0,1719,4)
    for x in [-74,74]:
        for y in [1135,1240,1340]:out(x-6,y-6,x+6,y+6,42,wood,wood)
    for x,y,k in [(-330,1010,2),(213,1052,1),(-389,1241,1),(411,1620,2),(-388,1797,2),(410,1806,1),(-190,1881,1),(198,1881,2)]:deco(x,y,k)
    obj(0,1562,5);obj(0,1189,82);obj(-186,1428,2049);obj(201,1462,2011)
    smoker(-226,1612,300);runner(180,1431,225);wine(-299,1259,335);foe(308,1645,235)
    # The blue card drops the hinged section 108 units onto the ship's east
    # deck. Solid edges keep the pond from becoming a way around the lock.
    out(242,1396,476,1524,116,wood,'LMPLANK',224,id=101)
    out(476,1396,710,1524,8,wood,wood,207)
    out(576,1328,710,1396,8,wood,wood,207)
    for r in [(244,1382,576,1396),(244,1524,724,1538),(710,1328,724,1524),
              (562,1328,576,1396)]:
        out(*r,48,wood,wood,192)
    for x in (252,464,698):
        for y in (1391,1528):
            if y==1391 and x==698:continue
            out(x-6,y-6,x+6,y+6,62,wood,wood,225)
    # A roofed shed and a short loading chute open into the *existing* ambush bay.
    layer(box(466,1008,812,1328),8,160,166,wood,metal,brick)
    layer(box(576,1280,710,1328),8,118,225,wood,metal,wood)
    out(576,1328,710,1344,8,wood,wood,207,160)
    sign(576,1328,710,1328,'LMBOATS')
    for x in (476,720):
        for y in (1020,1218):
            layer(box(x,y,x+80,y+90),60,160,160,wood,metal,'ILCARGO')
    for y in (1074,1240):
        layer(box(587,y,697,y+16),8,154,231,wood,'RMLAMP',metal)
    obj(536,1156,2008);obj(757,1162,2011)
    out(580,690,708,1008,4,wood,wood,210)
    for x in (568,708):out(x,690,x+12,1008,46,wood,wood,181)
    # Blue gate spans the full road. Dock truss and covered freight hall.
    slab(878,292,1380,522,0,128,150)
    overhead(878,295,224,'ILPARK')
    locked(960,295,11,'ILBLUE',130,trim=3)
    for x in (1072,1162,1260,1343):slab(x,292,x+24,522,0,122,219)
    for x in (1086,1218):
        slab(x,292,x+43,342,0,0);slab(x,480,x+43,522,0,0)
    foe(1213,390,180);obj(1178,461,2012);obj(1286,373,2002);obj(1315,378,2048)
    # Warehouse district. Loop round two loading buildings to the freight yard.
    out(1380,-146,2310,959,0,road,brick,185)
    out(1380,294,1400,518,0,road,brick,199,176)
    sign(1380,294,1380,518,'ILPORT')
    for y in (48,722):
        out(1404,y,2280,y+7,0,'ILYELLOW')
        for x in range(1430,2270,113):out(x,y-65,x+4,y,0,'ILWHITE')
    for x,y in [(1535,102),(1840,-53)]:
        deco(x,y,7);out(x-52,y-22,x+56,y+20,0,road,'-')
    for a,b,x,y in [(1550,227,1810,315),(1640,487,1880,572),(1932,113,2034,357),(2093,480,2187,717)]:
        block(a,b,x,y,112)
    block(1660,230,1800,310,197)
    block(1486,635,1562,725,66,brick)
    block(1804,726,1878,835,77,brick)
    out(1575,829,1735,845,0,road,brick,200,170)
    slab(1575,845,1735,959,0,128,154)
    slab(1575,924,1735,959,0,0)
    sign(1575,845,1735,845,'ILDOCK')
    obj(1650,886,2018);obj(1614,904,2008)
    obj(1582,410,2048);obj(1634,403,2008);obj(2109,98,2008);obj(1752,748,2012)
    obj(2263,603,2012);obj(2234,537,2011);obj(2045,444,2008)
    for x,y in [(1630,333),(1902,593),(2074,53)]:obj(x,y,2035)
    wine(1707,424,180);foe(1520,568,210);runner(1857,142,135);smoker(2038,414,183)
    wine(2232,842,225);obj(2176,180,12004,150,True,True);foe(1936,812,240,True)
    # Rail yard north of the warehouses. The depot gate stays down until the
    # signal house switch is thrown, so the yard is part of the main route.
    # Brick gatehouse with a lit, covered passage so the way north reads clearly.
    out(2008,959,2040,1043,176,road,brick,200,176)
    out(2232,959,2264,1043,176,road,brick,200,176)
    out(2040,959,2232,979,0,road,brick,230,176)
    layer(box(2040,979,2232,1043),0,128,232,road,'RMDECK',brick)
    sign(2040,979,2232,979,'LMRAIL')
    out(2040,1043,2232,1088,0,road,brick,200)
    out(1400,1088,3000,1900,0,'LMGRAVL',brick,190)
    out(1400,1088,1488,1900,24,metal,'ILCURB',196)
    for y in (1216,1408,1600):out(1488,y-30,3000,y+30,1,'LMRAILS','LMRAILS',190)
    for a,b,y,h in [(1560,1840,1216,112),(2280,2620,1216,112),(1880,2200,1408,112),(2680,2960,1408,112),(1600,1960,1600,112),(2380,2560,1600,112)]:
        block(a,y-36,b,y+36,h)
    # Signal house in the north east corner.
    out(2700,1580,3000,1900,170,'RMDECK',brick,170,170)
    layer(box(2764,1604,2976,1876),0,144,176,'ILPLANK','RMDECK','ILBRICK')
    layer(box(2766,1576,2934,1604),0,112,214,'ILPLANK','RMDECK','ILBRICK')
    out(2766,1556,2934,1576,0,'LMGRAVL',brick,226,160)
    sign(2770,1576,2930,1576,'LMSIGNL')
    layer(box(2820,1876,2884,1896),0,144,240,'ILPLANK','RMDECK','ILBRICK')
    out(2820,1896,2884,1912,c=0)
    sign(2820,1896,2884,1896,'LMSW1',(11,66,16))
    foe(2100,1040,270);foe(2180,1060,250,True)
    smoker(1785,1290,300);foe(1840,1300,290,True)
    wine(2420,1500,230);runner(2300,1510,210)
    foe(2000,1700,250);foe(2780,1300,200);foe(1560,1760,330,True)
    smoker(2850,1740,270);foe(2800,1650,300,True);foe(2920,1820,250)
    obj(2160,1500,12004,200,True,True);obj(1700,1500,12004,330,True,True);foe(2600,1760,240,True)
    obj(1440,1160,2049);obj(1440,1820,2012);obj(2700,1150,2008);obj(2950,1640,2011);obj(2940,1840,2018);obj(2060,1160,2008)
    # One cargo box against the north fence hides the gold room.
    block(2380,1824,2520,1900,112)
    hidden_door(layer,doors,(2420,1812,2480,1832),0,13,'LMHNT2',"ILCARGO")
    layer(box(2420,1832,2480,2004),0,112,140,'ILPLANK','RMDECK','ILCARGO')
    gold_room(layer,obj,2450,2180,0,facing=270,inner='mega',side='N',doors=doors,tag=14)
    # Signal house: a brick panel a shade off on the west wall.
    closet(layer,obj,doors,(2756,1716,2764,1764),(2708,1690,2756,1790),0,17,'LMHS2','ILBRICK',
           [(2732,1710,2019),(2732,1740,2049),(2732,1770,2012)],'ILPLANK','RMDECK',112,190)
    # A freight lift at the end of one boxcar; a soulsphere waits on the roof.
    out(1880,1372,2200,1444,112,metal,'ILCARGO',190,special=1024)
    lift(layer,sign,(2200,1380,2256,1436),(2256,1380,2256,1436),112,640,67,metal,sky)
    obj(2100,1408,2013)
    # Final cargo depot. The Superintendent carries the red key.
    slab(2310,295,2550,519,0,128,151)
    overhead(2310,295,224,'ILPORT')
    slab(2370,295,2412,519,0,123,218)
    slab(2490,295,2522,519,0,123,218)
    slab(2440,295,2468,519,0,0,170,id=66)
    doors[66]=('LMSHUT',0)
    out(2550,10,3480,834,0,road,brick,192)
    for x in (2690,3220):
        for y in (130,548):block(x,y,x+92,y+160,110)
    for y in (322,489):out(2550,y,3460,y+6,0,'ILYELLOW')
    out(2850,305,3134,519,10,metal,'ILCARGO')
    out(2882,337,3102,487,22,metal,'ILCARGO',224)
    # The original signal switch still opens the west gate. An east shutter
    # on the same circuit opens onto a freight span which lowers into place.
    layer(box(2976,1648,3016,1776),0,144,201,metal,metal,brick)
    for y in (1636,1776):slab(2976,y,3016,y+12,0,0)
    layer(box(2980,1648,3008,1776),0,0,209,metal,metal,brick,id=66)
    for i in range(4):
        out(3016+i*24,1648,3040+i*24,1776,12*(i+1),metal,'ILCARGO',198+i*9)
    out(3112,1624,3232,1776,48,metal,'ILCARGO',213)
    out(3060,1568,3232,1648,48,metal,'ILCARGO',208)
    out(3060,994,3232,1568,192,'LMGRATE','LMRAMP',209,id=102)
    for x in (3048,3232):
        out(x,834,x+12,1648,88,metal,'ILCARGO',195)
    for y in range(992,1570,96):
        for x in (3048,3232):out(x,y-7,x+12,y+7,104,'ILYELLOW',metal,246)
    for i in range(4):
        out(3060,834+i*40,3232,874+i*40,12*i,metal,'ILCARGO',200+i*9)
    for x in (3080,3200):obj(x,1604,12080,270,arg0=2)
    obj(3020,410,12002,180,False,True)
    wine(3150,703,205);smoker(3074,119,132)
    foe(3353,439,180)
    obj(2621,531,2012);obj(2660,433,2008);obj(2864,762,2049);obj(2883,58,2011)
    slab(3480,295,3820,519,0,128,188)
    overhead(3480,295,224,'ILHOME')
    locked(3540,295,12,'RMLIFT',129)
    slab(3770,375,3820,439,0,0);sign(3770,375,3770,439,'RMEXIT',243)
    slab(3715,375,3770,439,0,110,240)

    # Walk-in Rose Garden Cafe south of Higgins. Recessed entry and garden terrace.
    out(432,138,1128,292,4,'WFCAFE')
    # Return the patio planter into the blue gate facade, closing the sidewalk bypass.
    out(936,266,1128,292,64,'WFGREEN',brick)
    for x in (964,1020,1080):obj(x,278,12035)
    out(620,138,940,156,4,'WFCAFE',brick,232,188)
    def cafe(a,b,x,y,h=4,c=146,f='WFCAFE',w='WFOAK',l=215,**kw):
        layer(box(a,b,x,y),h,c,l,f,'WFCEIL',w,**kw)
    cafe(428,-490,1132,108)
    # Solid exterior walls isolate the dining room from the open sky.
    for rec in [(408,-508,428,138),(1132,-508,1152,138),(428,-508,1132,-490),
                (428,108,700,138),(860,108,1132,138)]:
        slab(*rec,0,0)
    cafe(700,88,860,138,4,96,'WFMINT')
    for x in [428,940]:
        out(x,138,x+192,156,4,'WFCAFE',brick,218,188)
        sign(x,138,x+192,138,'RGWINDOW')
    # Side panels over the lintel share one continuous sign.
    for x in (620,860):cafe(x,108,x+80,138,4,96,'WFMINT')
    for x in (620,860):slab(x,106,x+80,110,0,0)
    sign(620,138,940,138,'RGNAME')
    # Single menu boards between booths. Leave the side exits and range
    # hood on wood instead of cutting through another copy of the menu.
    for x in (428,1132):sign(x,-173,x,19,'RGMENU')
    sign(428,-490,812,-490,'RGNEON')
    sign(920,-490,1112,-490,'RGMENU')
    for x in [552,1008]:
        for y in [-68,-307]:
            for sy in [y-68,y+68]:
                cafe(x-69,sy-12,x+69,sy+12,54,146,'WFBOOTH','WFBOOTH')
                cy=sy+(24 if sy<y else -24)
                cafe(x-69,cy-12,x+69,cy+12,22,146,'WFBOOTH','WFBOOTH')
            cafe(x-61,y-25,x+61,y+25,36,146,'WFOAK')
            obj(x,y,12034);obj(x,y,12033)
    cafe(650,-490,895,-419,16,146)
    cafe(650,-419,895,-362,41,146,'WFOAK','WFBOOTH')
    for x in [744,795]:obj(x,-390,12034)
    for x in (565,992):
        out(x-40,194,x+40,234,36,'WFOAK','WFOAK')
        obj(x,215,12034)
    for x in [454,672,889,1102]:
        out(x-22,164,x+22,212,27,'WFGREEN',brick)
        obj(x,187,12035)
    obj(776,-455,2023);obj(837,-455,2008)
    # Keep both members of the counter cast in place on every skill.
    obj(694,-455,12005,90,False,True,counter_cast=True)
    obj(851,-455,12006,90,False,True,counter_cast=True)
    obj(1079,-179,12004,180,True,True)
    # Open the original wall behind the counter. The kitchen's only outside
    # door needs the same blue card as the gate on Higgins Road.
    cafe(1132,-476,1168,-392,4,102,'WFSTEP')
    cafe(1152,-480,1376,-72,4,146,'WFTILE','RMPIPE',191)
    for r in [(1160,-310,1206,-122),(1292,-458,1366,-304),(1216,-118,1366,-80)]:
        cafe(*r,48,146,'RMDECK','LMSTOVE',206)
    for x in (1300,1336):
        for y in (-440,-394,-348):
            cafe(x,y,x+22,y+24,51,146,'LMCOIL','WFBRASS',239,
                  xpanningfloor=(-x)%22,ypanningfloor=y%24)
    obj(1250,-155,12033);obj(1326,-266,2008)
    cafe(1320,-270,1536,-146,4,132,'RMDECK','ILBRICK',201)
    cafe(1376,-270,1404,-146,4,4,'RMDECK','ILBRICK',214,id=18)
    doors[18]=('LMDELIV',130)
    # A solid north jamb keeps the locked side separate from the parking lot.
    slab(1376,-146,1404,-122,0,0)
    slab(1376,-282,1404,-270,0,0)
    out(1404,-146,1536,-96,0,road,brick,208,164)
    hazards.village(layer,obj,sign)
    # The level opens with the drive in on Arlington Hts Rd (drive.py).
    from drive import make_drive
    make_drive(layer,obj,sign)
