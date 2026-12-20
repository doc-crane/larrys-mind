"""Lions Park, June 2002. Coordinates follow the revised 829 x 727 drawing.
Y decreases on the walk up the page. Only xy() converts into map space.
"""
from math import sin,cos,pi
from shapely.geometry import LineString,Point,Polygon,box
from secret import gold_room,hidden_door,closet,lift
import hazards
from finale import make_finale

def xy(x,y): return round(6*(x-610)),round(6*(650-y))

def make_fest(layer,sign,obj,doors):
    sky,grass,road='F_SKY1','ILGRASS','ILROAD'
    def shape(points,z=0,f=grass,w='RFEDGE',l=185,c=768,t=sky,**kw):
        layer(Polygon([xy(*p) for p in points]),z,c,l,f,t,w,**kw)
    def area(a,b,x,y,*args,**kw):
        shape([(a,b),(x,b),(x,y),(a,y)],*args,**kw)
    def put(x,y,n,angle=270,hard=False):
        obj(*xy(x,y),n,angle,hard,12001<=n<=12005)
    def label(x,y,X,Y,name,s=0): sign(*xy(x,y),*xy(X,Y),name,s)
    def inside(a,b,x,y,z=0,c=152,w='RFHAUNT',f='WFEBFL',l=185,**kw):
        area(a,b,x,y,z,f,w,l,c,'RFROOF',**kw)
    def trim(a,b,x,y,z=12,w='RFTIMB'): area(a,b,x,y,z,'WFWOOD',w)
    def tent(a,b,x,y,z=0,w='RFSTRP',f=grass,l=210):
        for left,right,slope in [(a,min(x,611),55/354),(max(a,611),x,-55/360)]:
            if left>=right:continue
            area(left,b,right,y,z,f,w,l,184,'RFCAN',ceilingplane_a=slope,
                 ceilingplane_b=0.,ceilingplane_c=-1.,ceilingplane_d=239-6*slope)
    def table(x,y,roof=False):
        def top(a,b,u,v,z):
            if roof:tent(a,b,u,v,z,'RFTIMB','WFOAK')
            else:area(a,b,u,v,z,'WFOAK','RFTIMB',208)
        top(x-13,y-3,x+13,y+3,36)
        for j in [-7,7]:top(x-12,y+j-1,x+12,y+j+1,17)
    def gate(x,y,tag,key,tex):
        inside(x-18,y-9,x+18,y+9,0,130,'WFBRASS','WFSTEP',208)
        for j in [-18,11]:inside(x+j,y-4,x+j+7,y+4,0,0)
        inside(x-11,y-3,x+11,y+3,0,0,tex,id=tag)
        doors[tag]=(tex,key)

    for j,(x,y) in enumerate([(180,220),(195,305),(201,391),(175,436),(407,480),
                               (404,604),(435,685),(455,742),(556,766),(673,771),
                               (754,705),(780,585),(824,500),(788,340),(826,230)]):
        put(x,y,12021+j%2)
    # Continuous grass shoulders keep the left fence and right outfield in view.
    area(431,239,746,413)
    area(555,205,614,296)
    area(558,240,762,296)
    # South end. The front of the beer tent opens onto the oval picnic lawn.
    shape([(417,474),(426,445),(466,411),(508,393),(558,383),(647,384),
           (702,406),(751,463),(759,506),(744,557),(705,594),(650,609),
           (535,613),(488,596),(448,576),(424,551)])
    # A peaked canvas roof with a walkable grass apron on all four sides.
    # The compiler sets each plane so counters and stage share the same canopy.
    shape([(510,578),(703,573),(724,658),(696,725),(523,725),(495,669)])
    tent(552,606,671,696)
    tent(554,608,603,641,28,'RFTIMB','WFWOOD')
    tent(562,608,595,641,40,'RFTIMB','WFWOOD')
    put(580,624,12047)
    for x in [558,599]:tent(x-3,631,x+3,639,95,'RFSOUND','WFRAIL')
    tent(657,612,666,673,34,'RFSTRP','WFOAK')
    # The tall, lighted vendor front sits behind the low counter.
    tent(666,615,670,670,188,'FSBEER','WFOAK',225)
    table(577,668,True)
    for x in [553,670]:
        for y in (607,650,695):
            area(x-1,y-1,x+1,y+1,184,'WFBRASS','RFPOLE',218,184,'RFCAN')
    for y in [607,695]:
        area(610,y-1,612,y+1,239,'WFBRASS','RFPOLE',217,239,'RFCAN')
    for x,y in [(511,655),(521,699),(706,654),(679,711),(539,619),(709,630)]:
        put(x,y,12021)
    put(681,687,12048)
    put(613,684,1,90);put(616,684,2015);put(631,663,2008)
    put(647,665,12040);put(589,686,2012)
    put(638,610,12043)
    put(581,610,12043)
    put(580,634,12049)
    # Concession counters ring the lawn and leave a winding central lane.
    for x,y,tex in [(484,560,'RFBEEF'),(462,479,'RFWIN'),(545,420,'RFCAKE'),
                    (655,431,'RFBEEF'),(708,487,'RFLEMO'),(683,563,'RFCAKE')]:
        area(x-21,y-10,x+21,y+10,117,'RFCAN',tex,233)
        put(x,y+12,12043)
    for x,y in [(553,566),(572,509),(510,480),(643,534),(618,472),(685,521),(485,522)]:
        table(x,y)
    for x,y in [(683,584),(541,442),(493,500)]:put(x,y,12040)
    put(536,540,12005,304);put(663,503,12003,241)
    put(486,449,12004,328);put(604,415,12001)
    put(720,464,12004,207);put(451,543,12001,0)
    put(522,458,12001,300);put(690,470,12001,220)
    put(600,480,12003,240,True);put(460,520,12004,320,True)
    put(596,557,82);put(592,541,2008);put(609,448,2008)
    put(716,536,2011);put(733,519,2002);put(736,529,2048)
    for x,y in [(448,559),(435,501),(522,600),(727,548),(663,407),(480,428)]:put(x,y,12021)

    # Right of the path. The open playing field separates food row and school.
    area(562,256,762,403)
    shape([(558,373),(610,368),(703,385),(738,432),(705,418),(664,399),(566,392)])
    for x in range(580,748,28):area(x,259,x+14,382,0,'RFGRASS')
    def stripe(p,q,width=1,tex='ILWHITE'):
        layer(LineString([xy(*p),xy(*q)]).buffer(width*3,cap_style=2),1,768,232,tex,sky,tex)
    # Dirt infield, grass cutout, chalk baselines, mound, plates and dugouts.
    diamond=[(640,365),(596,321),(640,277),(684,321)]
    shape([(640,377),(580,318),(591,290),(616,272),(640,266),(664,272),(689,290),(700,318)],1,'RFDIRT')
    shape([(640,356),(605,321),(640,286),(675,321)],1,'RFGRASS')
    for j,p in enumerate(diamond):
        stripe(p,diamond[(j+1)%4])
        area(p[0]-2,p[1]-2,p[0]+2,p[1]+2,3,'ILWHITE')
    stripe((684,321),(741,264));stripe((596,321),(584,309))
    layer(Point(*xy(640,321)).buffer(48,quad_segs=4),5,768,204,'RFDIRT',sky,'RFDIRT')
    area(638,320,642,322,6,'ILWHITE')
    for x,y in [(596,362),(693,358)]:
        for i in range(3):trim(x-12,y+3*i,x+12,y+3*i+3,12+12*i)
    area(626,377,654,379,14,'WFGREEN','RFMESH')
    area(706,298,731,301,126,'WFRAIL','RFSCORE',224)
    put(714,316,2019);put(722,327,2049)
    # The school is a background landmark across the outfield.
    area(606,29,774,251,226,'WFRAIL','RFSCHOOL',213)
    area(634,244,722,254,213,'WFRAIL','RFSCHOOL',222)
    label(634,254,722,254,'RFENTRY')
    for x in [608,738,752]:put(x,265,12021)
    # Tennis courts are on the left when going up from the beer tent.
    area(237,262,504,371,0,'RFCOURT')
    for x in (240,306,372,438):
        area(x+4,267,x+60,366,1,'RFTENN')
        for xx in [x+8,x+14,x+50,x+56]:area(xx,272,xx+1,361,2,'ILWHITE')
        for y in [272,292,340,360]:area(x+8,y,x+57,y+1,2,'ILWHITE')
        area(x+32,292,x+33,341,2,'ILWHITE')
        area(x+4,315,x+60,317,32,'ILWHITE','RFNET')
    for rect in [(237,260,505,262),(237,371,505,373),(237,262,239,371),(503,262,505,371)]:
        area(*rect,14,'WFGREEN','RFMESH')
    # S-bend follows the fence, then turns left around its north end.
    # The court corner is cut back where the sketch overlaps the walking path.
    pts=[(491,413),(516,381),(521,364),(520,333),(507,310),(472,279),
         (442,259),(439,240),(503,239),(521,268),(555,293),(572,318),
         (577,367),(568,394),(557,415)]
    shape(pts,0,'ILCURB','RFTIMB',196)
    for x,y in [(549,390),(540,317)]:put(x,y,12043)
    put(542,351,12004,280);put(527,307,2008);put(561,387,2011)
    put(620,336,12005,198);put(556,330,12003,250)
    put(585,300,12001,230);put(600,378,12004,200,True)
    # North parking lot. White bays, prize booths and rides on the asphalt.
    shape([(213,28),(567,28),(571,102),(589,163),(578,218),(566,256),
           (552,268),(500,266),(424,258),(340,244),(216,244)],0,road,'RFEDGE',175)
    for x in range(232,550,30):
        area(x,173,x+1,211,0,'ILWHITE')
    for x,y in [(344,148),(526,150),(533,68)]:put(x,y,12045)
    put(480,237,12044)
    area(511,80,564,128,43,'WFSTEP','RFSTRP',209);put(538,107,12041)
    area(375,167,418,207,37,'WFSTEP','RFSTRP',211);put(397,187,12042)
    area(502,171,544,187,117,'RFCAN','RFSTRP',227)
    for y in (171,187):label(502,y,544,y,'RFTIX')
    area(502,187,544,190,6,'WFSTEP','WFBRASS',235)
    area(326,199,368,216,117,'RFCAN','RFWIN',215)
    put(441,208,12001,315);put(545,201,12004,213)
    put(355,166,12003,325);put(542,151,12005,220)
    put(470,190,12004,280);put(430,150,12001,300)
    put(500,143,2049);put(388,223,12040);put(462,149,2012)
    put(535,232,2004);put(549,232,17)
    # House of Mirrors. Reflections face across the two routes to the pass.
    area(331,31,502,138,184,'RFROOF','RFSTRP',220,184)
    # Solid backing for the one-sided glass, inside the striped shell.
    inside(334,34,499,135,0,0)
    inside(335,35,498,134,0,146)
    inside(398,132,472,138,0,104)
    area(398,138,472,148,0,'WFSTEP','RFSTRP',242,188)
    label(398,132,472,132,'RFOUT')
    label(398,138,472,138,'RFGHOST')
    inside(379,68,458,105,0,0)
    # Separate the mirrors with bulb-lined mullions. Stagger reflected
    # surfaces so pairs never face each other directly across the path.
    for x,y,X,Y in [(335,50,335,75),(335,92,335,118),(498,61,498,84),
                    (498,98,498,124),(357,35,383,35),(432,35,460,35),
                    (382,105,405,105),(430,105,455,105),(392,68,420,68),
                    (379,76,379,90),(458,85,458,98)]:
        label(x,y,X,Y,'RFMIRROR',182)
    for x,y in [(350,74),(364,114),(471,74),(484,114),(393,48),(447,117)]:
        inside(x-2,y-3,x+2,y+3,0,0)
        label(x-2,y-3,x-2,y+3,'WFBRASS')
        label(x+2,y-3,x+2,y+3,'WFBRASS')
    for y in (44,120):inside(352,y,482,y+3,1,146,'WFBRASS','WFGOLD',234)
    inside(401,40,433,61,12,146,'RFHAUNT','WFMINT',239)
    put(417,51,5);put(370,103,12004,342);put(488,55,12005,229)
    put(378,50,12003,359);put(451,54,12001,180)
    put(400,112,12004,90,True);put(470,95,12005,200,True)
    put(350,62,2011);put(484,108,2008)
    inside(397,72,438,100,0,126,'RFHAUNT','WFEBFL',217,special=1024)
    inside(407,100,428,105,0,0,'RFMIRROR',id=52)
    doors[52]=('RFMIRROR',0)
    put(416,81,2013);put(431,91,2046)
    # The House of Mirrors now needs the yellow pass from the Rainbow Falls.
    inside(398,133,472,137,0,0,'LMYPASS',id=55)
    doors[55]=('LMYPASS',131)
    # Bumper-car arena in the western end of the lot. Only one entrance.
    area(213,28,331,237,232,'RFROOF','RFSTRP',210,232)
    inside(213,237,326,244,0,0)
    # Tall outer walls carry the pavilion's painted sides.
    area(214,29,326,195,0,'WFSTEP','RFSTRP',199,226,'RFROOF')
    inside(214,195,326,242,0,148,'RFSTRP','WFSTEP',218)
    area(322,192,333,232,128,'RFROOF','RFSTRP',233,128)
    inside(322,155,335,199,0,142,'RFAMP','WFSTEP',220)
    inside(324,155,330,166,0,0)
    inside(324,188,330,199,0,0)
    inside(324,166,330,188,0,0,'LMBPASS',id=51)
    doors[51]=('LMBPASS',130)
    # Light the door itself. The old sign wrapped behind the prize booth
    # and repeated up both edges of the striped pavilion.
    area(335,155,341,199,0,road,'RFSTRP',228,230)
    label(335,155,335,199,'RFBLUE')
    for x,y in [(239,165),(298,80)]:
        area(x-8,y-5,x+8,y+5,22,'WFRAIL','RFRAIL',228,226,'RFROOF')
        put(x,y,12046)
    for x in [232,305]:area(x-4,110,x+4,119,226,'WFRAIL','RFAMP',202,226,'RFROOF')
    # The foreman drops the pass when he retreats to the Giant Wheel.
    obj(-2040,3372,12084,270,ambush=True)
    put(262,118,12004,270);put(225,80,12005,290)
    put(267,205,12003,38);put(300,75,12004,222)
    put(250,150,12001,300);put(290,150,12001,240,True);put(240,130,12004,300)
    put(307,212,2047);put(294,212,2046);put(235,198,12040);put(244,67,2049)
    # Exit kiosk by the north fence, sealed to the sides of the red gate.
    inside(214,28,326,61,0,0)
    inside(252,30,288,63,0,130,'RFSTRP','WFRAIL')
    gate(270,54,54,129,'RFEXIT')
    # The red gate opens the lane north to the Giant Wheel lot (finale.py).

    # Rainbow Falls, west of the beer tent lawn. The yellow pass is in the
    # bath house; a pump shed on the south deck hides the gold room.
    def box_(r,z,c,l,f,w,t=sky,**kw):layer(box(*r),z,c,l,f,t,w,**kw)
    box_((-1330,700,-1060,920),0,768,196,'ILCURB','RFEDGE')
    box_((-2520,-220,-1320,1320),0,768,200,'LMCONC','WFBRASS')
    for r in [(-2520,-220,-2512,1320),(-2520,-220,-1320,-212),(-2520,1312,-1320,1320),
              (-1328,-220,-1320,700),(-1328,920,-1320,1320)]:
        box_(r,14,768,200,'WFGREEN','RFMESH')
    box_((-2240,160,-1600,880),-48,768,214,'FWATER1','WFTILE')
    box_((-1660,200,-1600,840),-24,768,214,'WFTILE','WFTILE')
    for x in (-2080,-1920,-1760):box_((x-3,170,x+3,870),-47,768,220,'ILWHITE','WFTILE')
    box_((-2330,500,-2180,540),20,768,206,'WFWOOD','WFWOOD')
    obj(-2232,316,12502,height=48)
    # Lifeguard tower with a lift beside it and a soulsphere on top.
    box_((-1920,896,-1856,960),64,768,200,'WFWOOD','WFWOOD',special=1024)
    lift(layer,sign,(-1984,896,-1920,960),(-1984,896,-1984,960),64,768,69,'WFWOOD',sky)
    obj(-1888,928,2013)
    # Stay on the grass outside the pool fence, clear of the bath house and deck.
    for x,y in [(-2600,40),(-1230,60),(-2610,840),(-1210,1190),(-1500,-310)]:obj(x,y,12021)
    # Bath house shell and interior.
    box_((-2500,980,-1680,1320),160,160,180,'RFROOF','ILBRICK')
    box_((-2440,1000,-1700,1300),0,128,166,'WFEBFL','ILBRICK','RFROOF')
    closet(layer,obj,doors,(-2448,1060,-2440,1124),(-2496,1040,-2448,1140),0,58,'LMHS2','ILBRICK',
           [(-2472,1070,2019),(-2472,1110,2046)],'WFEBFL','RFROOF',112,180)
    box_((-2194,980,-1986,1000),0,112,176,'WFEBFL','ILBRICK','RFROOF')
    box_((-2194,960,-1986,980),0,160,200,'LMCONC','ILBRICK')
    sign(-2194,980,-1986,980,'RFPOOL')
    for x in range(-2440,-2240,48):box_((x,1250,x+40,1300),72,128,150,'WFSTEP','WFCASE','RFROOF')
    for x in range(-1940,-1740,48):box_((x,1250,x+40,1300),72,128,150,'WFSTEP','WFCASE','RFROOF')
    box_((-2140,1160,-2040,1220),40,128,190,'WFOAK','WFBOOTH','RFROOF')
    obj(-2090,1130,6)
    box_((-1700,1020,-1696,1244),0,0,192,'WFSTEP','ILBRICK')
    sign(-1700,1020,-1700,1244,'FSROSE')
    # Pump shed with the gold seams.
    box_((-2000,-200,-1800,-60),128,128,190,'RFROOF','RFSTRP')
    # A short outdoor apron caps the visible secret panel at roof height.
    box_((-1952,-60,-1848,-36),0,128,200,'LMCONC','RFSTRP')
    hidden_door(layer,doors,(-1932,-76,-1868,-56),0,56,'LMHNT4','RFSTRP')
    box_((-1932,-384,-1868,-76),0,112,150,'LMCONC','LMCONC','LMCONC')
    gold_room(layer,obj,-1900,-560,0,facing=90,inner='vip',side='W',doors=doors,tag=57)
    def mob(x,y,n,a=0,hard=False):obj(x,y,n,a,hard,True)
    mob(-1500,780,12001,180);mob(-1500,880,12001,200,True)
    mob(-1620,940,12003,240);mob(-2400,900,12005,320);mob(-2400,300,12004,30)
    mob(-1460,300,12001,150);mob(-1460,-60,12003,120);mob(-2000,40,12004,90,True)
    mob(-2380,-120,12001,45);mob(-1700,60,12005,100)
    mob(-2300,1080,12001,330);mob(-1800,1100,12004,220);mob(-2400,1200,12003,0);mob(-1780,1200,12005,240)
    mob(-1560,1240,12004,200,True);mob(-2440,600,12003,0,True);mob(-1900,1150,12001,270,True)
    obj(-1400,1000,2003) # visible rocket launcher on the pool approach
    for x,y,n in [(-1400,1260,2046),(-2460,-160,2012),(-1400,-160,2049),(-2420,1060,2012),(-1720,1060,2046),(-2200,-150,2019),(-1680,120,2011)]:obj(x,y,n)
    # Shortcut through the back of the bath house. Punch two real openings
    # through the court mesh; the original midway path stays open.
    box_((-2066,1240,-1954,1350),0,104,224,'WFEBFL','ILBRICK','RFROOF')
    for x in [-2076,-1954]:box_((x,1280,x+10,1320),0,0,190,'WFSTEP','ILBRICK')
    # Use the surrounding masonry on the jambs exposed by the raised gate.
    box_((-2066,1290,-1954,1314),0,0,212,'WFSTEP','ILBRICK','RFROOF',id=53)
    doors[53]=('LMSTAFF',131)
    path=LineString([(-2010,1340),(-2010,1380),(-2096,1460),(-2096,1740)])
    layer(path.buffer(64,join_style=2,cap_style=2),0,768,210,'ILCURB',sky,'RFEDGE')
    box_((-1534,2280,-1406,2488),0,768,210,'ILCURB','RFEDGE')
    # Mark the yellow shortcut at its two approaches.
    for y in (1262,1334):obj(-2050,y,12080,arg0=6)
    obj(-2080,1792,2008);obj(-1460,2230,2011)
    mob(-1680,2170,12001,200)

    # Keep the east aisle and ambush shutter. The mirror-lined walls now
    # supply the reflections, with no opaque panels across their fronts.
    def partition(r):
        box_(r,0,0,164,'RFHAUNT','LMMIRROR','RFROOF')
    for r in [(-1650,3500,-1500,3520),(-1650,3656,-1500,3690),
              (-1650,3520,-1638,3656),(-912,3440,-896,3492),(-688,3440,-672,3492)]:partition(r)
    box_((-1638,3520,-1524,3656),0,146,104,'RFSKUL','LMMIRROR','RFROOF')
    for r in [(-1524,3520,-1500,3656),(-896,3458,-688,3486)]:
        box_(r,0,0,200,'RFHAUNT','LMMIRROR','RFROOF',id=108)
    doors[108]=('LMMIRROR',0)
    obj(-1580,3586,12004,0,ambush=True)
    obj(-858,3506,12080,arg0=7)

    # The console is a use-switch, facing north. Its shutter reveals the
    # security monitors and doubles as a persistent flag for the lane cars.
    for x in (-2012,-1840):box_((x,2448,x+12,2552),0,0,192,'WFSTEP','RFAMP')
    box_((-2000,2448,-1840,2464),0,0,192,'WFSTEP','RFAMP')
    box_((-2000,2464,-1840,2530),0,72,226,'WFSTEP','RFAMP','RFROOF')
    box_((-1992,2464,-1848,2468),0,0,192,'WFSTEP','RFAMP')
    sign(-1992,2468,-1848,2468,'FSTV')
    box_((-2000,2530,-1840,2552),0,0,228,'WFSTEP','RFAMP','RFROOF',id=109)
    box_((-2000,2552,-1840,2566),0,64,232,'WFSTEP','RFAMP','RFROOF')
    doors[109]=('LMREVR',0)
    sign(-2000,2552,-1840,2552,None,(11,109,24))
    for lane,y in enumerate((3078,3294),4):
        box_((-2270,y-32,-1810,y+32),1,226,164,'LMGRATE','RFAMP','RFROOF',id=110+lane)
        for dy in (-36,36):box_((-2270,y+dy-4,-1810,y+dy+4),1,226,222,'ILWHITE','RFAMP','RFROOF')
        for x in (-2260,-1820):obj(x,y,12080,arg0=lane)
        obj(-2224 if lane==4 else -1856,y,12083,arg0=lane)
    hazards.fest(obj,xy)
    make_finale(layer,sign,obj,doors)
