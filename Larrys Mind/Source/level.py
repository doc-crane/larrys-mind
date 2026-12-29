"""Larry's Mind / Visiting Arizona. UDMF layer compiler and map. Positive Y is north."""
from shapely.geometry import box, Polygon,Point,LineString
from shapely.ops import unary_union, polygonize
from shapely import union_all
from pathlib import Path
from struct import pack
from math import pi,cos,sin
import random
from secret import HIDDEN,OWN_WALLS,gold_room,hidden_door,closet,lift
rng=random.Random(49)
layers=[]; things=[]; signs=[]; doors={}
# Map-load line specials (floor scrollers) ride on any line without an action.
# risers maps a sector tag to the wall scroller for the steps inside it.
from hazards import statics,risers
from floorplan import terminal_fit
from encounters import ENEMIES,add_groups,quiet_start
SAND,ROCK,STEEL,PIPE,SKY='RMSAND','RMROCK','RMDECK','RMPIPE','F_SKY1'
def fit_scenery(number,side,here,there,a,b):
    # One working face per fixture. Wrap only materials designed to tile.
    length = abs(a[0]-b[0])+abs(a[1]-b[1])
    def fit(part, width, height, rise, bays=1):
        if rise > 0 and length:
            side['scalex_'+part] = round(width*bays/length,6)
            side['scaley_'+part] = round(height/rise,6)
    if there is None:
        name = side['texturemiddle']
        rise = here['heightceiling']-here['heightfloor']
        if name == 'HCLOCK':
            # Put trophies on either side of registration, with the lockers
            # along the two side walls and at the back of the hall.
            if a[1]==b[1]==-1676 and length>=224:
                side['texturemiddle']='HCCASE'
            fit('mid',192,128,rise)
        elif name == 'HCGYM':
            if length<100: side['texturemiddle']='LOWOOD'
            else: fit('mid',192,128,rise,max(1,round(length/420)))
        elif name == 'HCTRIM':
            if a[0]==b[0] and length==616:
                side['texturemiddle']='HCFILM'
                fit('mid',192,128,rise)
            else:
                # Uniform bulb spacing even on the short returns.
                side['scaley_mid']=round(128/rise,6)
        elif name == 'HCSNACK':
            fit('mid',192,128,rise)
        elif name in ('LOCAB','LOFRT'):
            fit('mid',224,128,rise,max(1,round(length/256)))
        elif name in ('BWJOHN','BWJOHND'):
            fit('mid',96,144,rise)
        elif name == 'BWGATE':
            fit('mid',192,128,rise,5)
        elif name == 'BWTREES' and number == 8:
            # The ticket shack and VIP tent have real walls facing the path.
            if a[0]==b[0]==2560 or a[1]==b[1]==-2560:
                side['texturemiddle']='BWSIDING'
            elif a[1]==b[1]==-512:
                side['texturemiddle']='RFSTRP'
        elif name == 'BWSHAK':
            fit('mid',160,128,rise)
        elif name == 'BWBARN':
            fit('mid',128,128,rise)
        elif name == 'BWPLYW':
            fit('mid',128,72,rise,max(1,round(length/160)))
        elif name == 'HCSTORE' and length >= 350:
            fit('mid',712,208,rise,max(1,round(length/712)))
        return
    top = side.get('texturetop')
    rise = here['heightceiling']-max(here['heightfloor'],there['heightceiling'])
    panels = {'BWHNT':(64,128), 'BWLOGX':(128,112), 'BWPLYX':(152,144),
              'BWJOHND':(96,144), 'BWGATE':(192,128), 'MTDOOR':(192,128)}
    if top=='RFCURT':
        fit('top',180,196,rise,2)
    elif top=='LMCEDAR' and number==8:
        fit('top',144,72,rise)
    elif top in panels and rise>0:
        if length < 32:
            side['texturetop'] = 'BWJOHN' if top=='BWJOHND' else 'RFTIMB'
        else:
            fit('top',*panels[top],rise,4 if top=='BWGATE' else 1)
            side['offsetx_top'] = -side.get('offsetx',0)
    name = side.get('texturebottom')
    rise = there['heightfloor']-here['heightfloor']
    if name == 'BWNET' and rise>=100:
        fit('bottom',192,128,rise,max(1,round(length/208)))
    if name == 'LOPOST':
        if length<100: side['texturebottom']='WFWOOD'
        else: fit('bottom',112,72,rise,5)
    if name == 'HCCRT' and rise>0:
        if a[1]==b[1]:
            side['texturebottom']='WFBRASS'
        elif (b[1]<a[1]) != (number in (24,27) and a[0]>(1280 if number==24 else 1152)):
            side['texturebottom']='HCBACK'
            fit('bottom',152,128,rise,max(1,round(length/152)))
        else:
            fit('bottom',304,64,rise/2)

def layer(poly,h=0,c=512,light=202,f=SAND,t=SKY,wall=ROCK,**extras):
 if isinstance(poly,list): poly=Polygon(poly)
 assert poly.is_valid,poly
 # ILPLANK is the upright picket fence, including foliage along its base.
 # Use the matching weathered deck on horizontal surfaces only.
 if f=='ILPLANK':f='BWDECK'
 layers.append((poly,dict(heightfloor=h,heightceiling=c,lightlevel=light,texturefloor=f,textureceiling=t,**extras),wall))
def slab(a,b,x,y,h=0,c=128,l=160,**kw):
 layer(box(a,b,x,y),h,c,l,STEEL,STEEL,PIPE,**kw)
def rock(x,y,rx,ry,h=116,light=184,n=8):
 pts=[]
 for i in range(n):
  t=2*pi*(i+.2)/n
  pts.append((round(x+rx*rng.uniform(.8,1.15)*cos(t)),round(y+ry*rng.uniform(.8,1.15)*sin(t))))
 layer(pts,h,512,light,ROCK)
def obj(x,y,typ,angle=270,hard=False,ambush=False,**extra):
 things.append(dict(x=float(x),y=float(y),type=typ,angle=angle,skill1=not hard,skill2=not hard,skill3=not hard,skill4=True,skill5=True,single=True,coop=True,dm=True,ambush=ambush,**extra))
def foe(x,y,ang=270,hard=False,sentry=True):obj(x,y,12001,ang,hard,sentry)
def plant(x,y,n=0):obj(x,y,12010+n)
# Most signs hang on lintels. These sit on raised scenery facing the player.
BOTTOM_SIGNS={'LMSTORE','EGGAS','LMCLOSD','RFENTRY','RFTIX','RMLAMP',
              'DNBELA','WXMAIA','OHCHECK','OHTUG','OHPOD','OHCART'}
def sign(x,y,X,Y,texture,special=0):
 signs.append((box(min(x,X)-0.1,min(y,Y)-0.1,max(x,X)+.1,max(y,Y)+.1),texture,special))
# Initial overlook. The thin sky sectors at the rim open a view into Monument Valley.
layer([(-216,-136),(-116,-224),(114,-220),(204,-127),(190,53),(332,98),(420,192),(516,192),(516,448),(382,448),(260,616),(111,674),(-156,674),(-365,572),(-475,436),(-588,426),(-588,148),(-363,102),(-174,40)])
layer([(-156,674),(111,674),(260,616),(272,649),(112,712),(-165,712),(-383,602),(-365,572)],8,8,200,ROCK)
layer([(-365,572),(-156,674),(-165,712),(-383,602)],8,8,200,ROCK)
rock(-236,110,102,76,137);rock(-220,98,65,58,226)
rock(241,76,95,85,88);rock(261,69,66,65,156)
rock(198,465,63,61,82);rock(215,482,44,39,149)
rock(-300,438,76,76,52); rock(-324,484,59,65,125)
rock(36,-191,86,51,72)
obj(0,0,1,90)
for x,y,n in [(-116,155,0),(156,212,1),(-84,130,2),(-94,98,3),(89,111,3),(-150,480,1),(40,589,0),(163,406,2),(212,336,3),(-264,384,3),(-114,-97,2),(-176,194,3),(-420,185,1),(346,155,2),(333,428,0)]:plant(x,y,n)
def smoker(x,y,ang):obj(x,y,12003,ang,False,True)
def runner(x,y,ang):obj(x,y,12004,ang,False,True)
def wine(x,y,ang):obj(x,y,12005,ang,False,True)
# Open with a readable single shot; covered flanks reveal additional midrange
# opponents only after the player moves. Save the runner for the mine stairs.
foe(105,373,248,True);foe(-38,291,270,False,False);foe(-328,176,22);foe(293,197,138,True)
foe(-441,351,330,True);foe(365,306,185,True)
obj(0,-15,2015);obj(-68,-79,2011);obj(-92,-62,2008);obj(294,231,2011)
obj(-259,242,2035);obj(-279,276,2035);obj(88,532,2008)
# West adit, a dogleg under a low roof with alternating light bands.
slab(-908,180,-514,404,0,128,132)
layer(box(-595,122,-514,180),176,512,200,STEEL,SKY,PIPE)
layer(box(-595,404,-514,462),176,512,200,STEEL,SKY,PIPE)
sign(-514,122,-514,180,'RMLAMP');sign(-514,404,-514,462,'RMLAMP')
slab(-756,180,-628,204,0,0,180)
sign(-756,204,-628,204,'RMMINE')
for x in [-858,-756,-632,-548]:
 slab(x,180,x+24,404,0,116,202)
for x in [-820,-608]:
 slab(x,180,x+42,221,0,0)
 slab(x,363,x+42,404,0,0)
foe(-719,329,0);obj(-690,247,2008)
# Mine is carved out to the north. Ascend steps to an open quarry.
slab(-1088,214,-864,652,0,136,144)
slab(-864,406,-832,534,0,0,135)
sign(-864,406,-864,534,'RMAZ')
for i in range(5): slab(-1088,462+i*38,-864,500+i*38,8*(i+1),152,142+i*14)
runner(-978,428,270);obj(-1048,272,2011);obj(-1010,274,2008)
layer([(-1088,652),(-1360,661),(-1514,816),(-1512,1150),(-1356,1296),(-774,1296),(-568,1130),(-565,826),(-721,686),(-864,652)],40,512,200)
layer([(-1356,1296),(-774,1296),(-568,1130),(-555,1158),(-765,1326),(-1378,1326)],57,57,184,ROCK)
rock(-1308,922,96,103,134);rock(-1316,906,70,68,215)
rock(-798,868,78,72,95);rock(-809,850,54,53,175)
rock(-1450,1142,80,60,125)
# Key dais with two steps
layer(box(-1152,976,-896,1200),52,512,198,STEEL,SKY,PIPE)
layer(box(-1128,1000,-920,1176),64,512,227,STEEL,SKY,PIPE)
layer(box(-1104,1024,-944,1152),76,512,240,STEEL,SKY,PIPE)
obj(-1024,1090,6);obj(-1024,949,8);obj(-997,933,2008)
foe(-1221,797,317,True);foe(-705,1110,214,True);foe(-991,1214,270)
# The lift shutters at the bend open as the yellow platform is approached.
slab(-864,542,-674,642,40,152,157)
slab(-864,542,-840,642,40,40,163,id=61)
doors[61]=(PIPE,0)
foe(-774,589,180);foe(-703,609,180,True)
for x,y in [(-1386,1038)]:foe(x,y,300 if x<-1000 else 226)
wine(-663,849,168);foe(-1096,1145,270,True)
for x,y,n in [(-1145,744,1),(-1190,768,3),(-1412,853,0),(-1390,832,2),(-878,1130,1),(-900,1100,2),(-715,962,3),(-632,928,1),(-1164,1219,2),(-764,758,3)]:plant(x,y,n)
obj(-1230,1084,2035);obj(-1210,1040,2035);obj(-663,1011,2012);obj(-1272,1187,2002);obj(-1250,1223,2048)
# Yellow-key return: a short tunnel through the east quarry wall, then a
# descending sight line to the east gate and a one-way drop to the overlook.
# Nest the portal between two stepped sandstone shoulders. The short sky
# aprons expose just the steel lintel, not a shaft all the way to the sky.
layer([(-628,904),(-632,878),(-622,835),(-581,802),(-511,835),(-479,904)],153,512,179,ROCK)
layer([(-611,904),(-621,868),(-563,846),(-530,856),(-514,904)],224,512,193,ROCK)
layer([(-642,1032),(-656,1076),(-634,1121),(-581,1143),(-520,1107),(-470,1032)],168,512,182,ROCK)
layer([(-615,1032),(-623,1063),(-585,1098),(-541,1087),(-507,1032)],249,512,195,ROCK)
layer(box(-626,904,-598,1032),40,200,200,SAND,SKY,ROCK)
slab(-598,904,-450,1032,40,168,196)
for y in (888,1032):slab(-562,y,-486,y+16,0,0)
slab(-548,904,-520,1032,40,40,223,id=18)
doors[18]=('RMGATE',131)
for i in range(3):
 layer(box(-450+26*i,904,-424+26*i,1032),56+i*16,200 if i==0 else 512,202+i*8,STEEL,SKY,PIPE)
layer([(-373,1032),(-280,953),(-96,872),(12,713),(12,570),(-166,570),
       (-216,728),(-375,805),(-396,904),(-373,904)],88,512,217,SAND,SKY,ROCK)
# Back the ledge with rock so the sky rim cannot show through below it.
layer([(-218,727),(-165,565),(-157,568),(-208,734)],143,512,175,ROCK)
layer([(10,568),(10,711),(26,716),(26,568)],134,512,179,ROCK)
layer(box(-162,570,8,612),89,512,229,'LMGRATE',SKY,PIPE)
for x,y in [(-350,990),(-219,902),(-88,842),(-32,733)]:
 layer(box(x-7,y-7,x+7,y+7),128,512,214,STEEL,SKY,PIPE)
obj(-144,690,2008);obj(-112,662,2011)
# Hidden supply room behind a panel marked B-07.
slab(-1280,270,-1088,382,0,128,215,special=1024)
slab(-1112,294,-1088,358,0,0,140,id=8)
slab(-1112,270,-1088,294,0,0)
slab(-1112,358,-1088,382,0,0)
doors[8]=('RMCACHE',0)
obj(-1204,324,2013);obj(-1252,324,2018);obj(-1246,364,2048)
# East security gate and refinery
def gate(x,y,tag,tex,key):
 slab(x-48,y-44,x+84,y+172,0,128,196)
 slab(x-48,y-44,x+84,y,0,0)
 slab(x-48,y+128,x+84,y+172,0,0)
 slab(x,y,x+32,y+128,0,0,180,id=tag)
 doors[tag]=(tex,key)
slab(464,192,864,448,0,128,175)
gate(546,256,1,"RMGATE",131)
slab(630,192,758,216,0,0)
sign(630,216,758,216,'RMYARD')
slab(664,216,696,448,0,124,232)
obj(723,258,2011);obj(778,258,2008);wine(773,381,190)
slab(864,128,1320,512,0,160,144)
for x in [940,1172]:
 for y in [184,392]:slab(x,y,x+64,y+64,0,0)
slab(864,298,1320,342,0,144,208)
foe(1004,158,128);smoker(1266,326,185);foe(1284,460,185,True)
obj(1082,195,2049);obj(1096,479,2012)
obj(1153,364,2035);obj(1123,375,2035)
# One refinery pillar is hollow. Its south panel is a shade off.
closet(layer,obj,doors,(1188,392,1220,400),(1180,400,1228,448),0,15,'LMHS1',PIPE,[(1204,424,2023)],c=96,light=220)
slab(1192,512,1320,528,0,0)
sign(1192,512,1320,512,'RMWARN')
slab(1320,244,1544,396,0,144,178)
for x in (1336,1424,1512):slab(x,244,x+22,396,0,128,236)
# Final yard. Broken rock cover and sunken central fighting ring.
layer([(1544,244),(1516,44),(1690,-137),(1902,-194),(2230,-134),(2490,40),(2558,222),(2558,438),(2420,639),(2168,753),(1783,708),(1580,601),(1544,396)],0,512,203)
layer([(1580,601),(1783,708),(2168,753),(2420,639),(2440,665),(2172,789),(1775,736),(1556,632)],13,13,200,ROCK)
rock(1764,132,90,92,123);rock(1743,161,57,63,187)
rock(1810,517,90,86,72);rock(1808,556,76,51,136)
rock(2260,78,92,68,119);rock(2291,71,68,54,205)
rock(2310,496,65,83,108);rock(2334,516,55,56,158)
def octagon(x,y,r):
 return [(round(x+r*cos((i+.5)*pi/4)),round(y+r*sin((i+.5)*pi/4))) for i in range(8)]
for r,h in [(213,-12),(179,-24),(136,-36)]:layer(octagon(2056,302,r),h,512,193,STEEL,SKY,PIPE)
obj(2122,323,12002,180,False,True)
foe(1950,625,219,True);foe(1886,-54,135);obj(2430,315,12005,180,True,True)
for x,y,n in [(1600,205,1),(1658,471,0),(1698,435,3),(1894,172,2),(2088,657,0),(2121,645,3),(2312,170,2),(2360,395,3),(2190,88,1),(1894,-114,0),(1870,-105,2)]:plant(x,y,n)
for x,y,t in [(1610,380,2049),(1598,351,2048),(2072,559,2012),(2100,549,2008),(2012,10,2011),(2170,5,2008),(2404,209,2011)]:obj(x,y,t)
# The booth is enclosed. A lower sky sector touching the booth used
# to expose rock below the roof and crop the time clock to an 18px sliver.
slab(2496,182,2860,462,0,0)
slab(2496,194,2848,450,0,128,180)
gate(2576,256,2,'RMLIFT',129)
slab(2792,290,2848,354,0,0)
sign(2792,290,2792,354,'RMEXIT',243)
slab(2744,290,2792,354,0,112,248)
sign(2688,450,2816,450,'RMBOSS')

# Pump Station. The yard is shuttered until its switch is thrown, so the
# refinery sends the player south through a slot canyon first.
from shapely.geometry import LineString
canyon=LineString([(1096,-96),(1096,-300),(1000,-480),(1060,-700),(1300,-800),(1600,-800)])
layer(canyon.buffer(150,join_style=2),240,512,176,ROCK)
layer(canyon.buffer(108,join_style=2),0,512,188)
for x,y,rx,ry,h in [(1046,-360,44,38,58),(1110,-560,52,44,82),(1210,-780,50,36,44),(984,-640,40,48,96)]:rock(x,y,rx,ry,h)
slab(948,-96,1244,128,0,0)
slab(972,-96,1220,128,0,128,150)
slab(972,96,1220,104,0,104,214)
for x,y,n in [(1000,-410,1),(1150,-640,3),(1340,-860,0),(1060,-180,2),(1240,-720,2)]:plant(x,y,n)
foe(1060,-250,90);runner(1000,-560,60);foe(1150,-720,140);foe(1300,-840,160,True)
obj(1120,-430,2008);obj(1012,-700,2011);obj(1180,-200,2015);obj(1080,-150,2025)
# The station: sludge pits either side of a catwalk, pumps and a raised control room.
slab(1536,-1104,2264,-520,0,0)
slab(1560,-1080,2240,-544,0,192,150)
slab(1520,-860,1572,-740,0,144,170)
for r in [(1720,-1000,2040,-838),(1720,-782,2040,-620)]:
 layer(box(*r),-24,192,168,'NUKAGE1',STEEL,PIPE,damageamount=5,damageinterval=32,hurtmonsters=True,id=103)
# The switch drains the two basins, shuts off damage and raises this strip.
# Shallow steps at the ends keep the empty basins escapable.
for y in (-1000,-782):
 for x in (1720,1996):
  layer(box(x,y+60,x+44,y+102),-18,192,185,STEEL,STEEL,PIPE)
layer(box(1900,-782,1980,-620),-24,192,168,'NUKAGE1',STEEL,PIPE,
      damageamount=5,damageinterval=32,hurtmonsters=True,id=104)
for x in (1760,1880,2000):
 for y in (-950,-670):slab(x-20,y-20,x+20,y+20,-24,0)
for x,y in [(1640,-1020),(1640,-600),(1990,-1050),(2012,-574)]:slab(x-28,y-22,x+28,y+22,0,72,140)
# Control room on the east end, three steps up, switch in an alcove.
slab(2064,-1000,2240,-620,48,160,188)
for i,x in enumerate((2040,2052)):slab(x,-860,x+12,-760,16*(i+1),192,175)
slab(2064,-860,2076,-760,48,160,188)
slab(2240,-896,2264,-832,0,0)
sign(2240,-896,2240,-832,'LMSW1',(11,65,16))
# North service road to the yard, behind the same shutter as the refinery.
slab(1880,-544,2000,-150,0,128,164)
slab(1880,-400,2000,-372,0,0,170,id=65)
slab(1460,244,1488,396,0,0,170,id=65)
doors[65]=('LMSHUT',0)
# One pair on the pump side of the shutter. Both report circuit 65.
for x in (1896,1984):obj(x,-424,12080,90,arg0=1)
# Optional stepped firing platform on the right side of the service entrance.
for i in range(8):
 layer(box(1980+i*32,-111,2012+i*32,-7),8*(i+1),512,185+i*6,STEEL,SKY,PIPE)
layer([(2236,-111),(2376,-111),(2492,8),(2492,284),(2344,284),
       (2344,32),(2306,-7),(2236,-7)],64,512,211,'LMGRATE',SKY,PIPE)
for y in range(28,274,80):
 layer(box(2478,y,2492,y+10),107,512,227,'ILYELLOW',SKY,PIPE)
layer(box(2174,266,2278,340),40,512,233,STEEL,SKY,'LMDRUM')
for x,y in [(2190,316),(2226,298),(2262,280)]:obj(x,y,2035)
obj(2420,100,2008)

foe(1700,-700,0);foe(1700,-900,0,True);smoker(1940,-960,180);foe(2150,-700,200);foe(2150,-940,160,True)
wine(2120,-820,180);foe(1940,-600,270,True);foe(1800,-1040,90,True)
foe(1940,-250,270,True);obj(1940,-300,12004,270,False,True)
obj(1620,-660,2007);obj(1620,-960,2012);obj(2200,-660,2049);obj(2200,-980,2018);obj(1940,-470,2011)
obj(1600,-1050,2035);obj(2210,-580,2035)
# Gold seams in the canyon's west wall hide the way to the gold room.
hidden_door(layer,doors,(870,-520,930,-440),0,9,'LMHNT1',ROCK)
layer(box(690,-520,870,-440),0,112,150,SAND,ROCK,ROCK)
gold_room(layer,obj,470,-480,0,facing=0,inner='mega',side='W',doors=doors,tag=10)
# Supply closet behind the station's south wall.
closet(layer,obj,doors,(1840,-1104,1904,-1080),(1808,-1232,1936,-1104),0,16,'LMHS1',PIPE,[(1872,-1170,2019),(1830,-1210,8),(1914,-1210,2048)],c=112,light=190)

from hazards import arizona
arizona(layer,obj)

# Sky parapets and wayfinding above the four approaches
def header(rect,face,label,ceiling,base=0):
 layer(box(*rect),base,ceiling+48,200,SAND,SKY,ROCK)
 sign(*face,label)
header((-514,180,-494,404),(-514,180,-514,404),'RMHEAD',128)
header((436,192,464,448),(464,192,464,448),'RMEAST',128)
header((2476,194,2496,450),(2496,194,2496,450),'RMOUT',128)
header((-1088,652,-864,676),(-1088,652,-864,652),'RMRETN',152,40)
header((1544,244,1564,396),(1544,244,1544,396),'RMSEC',144)
header((972,128,1220,148),(972,128,1220,128),'LMPUMP',128)
# Difficulty. Normal is the hand-tuned curve that gets harder map by map. The
# other skills scale each map from it, so the curve holds on every setting:
# easy (skills 1-2) keeps about 60% of normal's threat, hard (skills 4-5)
# brings about 150%. Threat is health times average hit, summed; a Smoke Dude
# counts his Vibe Girl too. The Superintendent is the same on every skill, so
# the shares apply to everyone else; he still counts in each map's total, and
# that total climbs map by map on every skill.
THREAT={12001:60*13.5,12003:89*40.5+75*9,12004:120*21,12005:70*13.5,12006:75*9}
BOSS={n:(400+150*n)*54 for n in range(1,5)}
# Chapter 2 regulars (see CHAPTER2.md). Health times average hit, same as above.
THREAT.update({12100:50*9,12101:110*18,12102:25*6,12103:30*8,12104:80*12,12105:30*14,12106:260*30})
# Chapter 2 bosses: the District Manager on 05/06/08, the Red Knight on 07,
# Regional on 09 and Joe D's head on the secret level 10.
BOSS.update({5:800*40,6:1000*45,7:1400*50,8:1200*50,9:3500*60,10:2500*40})
BOSS.update(dict.fromkeys(range(11,28),0))
BOSS[26]=1150*20
BOSS.update({13:550*15,15:1250*28,21:900*22})
EASY_SHARE,HARD_SHARE=0.6,1.5
CHAPTER2=[(5,'ohare'),(6,'rosemont'),(7,'castle'),(8,'busse'),(9,'office'),(10,'mind')]
def threat(things,skill,number):
 return BOSS[number]+sum(THREAT.get(t['type'],0) for t in things if t.get('skill%d'%skill))
def skill_pass(number,things,faces,attrs):
 rng=random.Random(700+number)
 foes=[t for t in things if t['type'] in THREAT]
 normal=threat(things,3,number)-BOSS[number]
 # Easy: thin out crowds first. Drop the enemy with the most company nearby,
 # from whichever kind still has the most of its normal count, and never empty
 # a fight (a lone enemy stays) or lose the last of a kind on a map.
 base={k:sum(1 for t in foes if t['type']==k and t['skill3']) for k in THREAT}
 def left(k):return sum(1 for t in foes if t['type']==k and t['skill1'])
 def company(t):
  return sum(1 for o in foes if o is not t and o['skill1'] and (o['x']-t['x'])**2+(o['y']-t['y'])**2<448**2)
 while threat(things,1,number)-BOSS[number]>EASY_SHARE*normal:
  pool=[t for t in foes if not t.get("counter_cast") and t['skill1'] and company(t)>0 and left(t['type'])>1]
  if not pool:break
  t=max(pool,key=lambda t:(company(t),left(t['type'])/max(1,base[t['type']]),THREAT[t['type']],-t['x'],-t['y']))
  t.update(skill1=False,skill2=False)
 # Hard: the hand-placed hard-only enemies stay. Top up with extra Shift Leads,
 # Foot Racers and Wine Ladies standing next to normal enemies, Doom style,
 # in the same room and on the same floor, never inside anything.
 rooms={}
 for g,i in faces:rooms.setdefault(i,[]).append(g)
 rooms={i:unary_union(g) for i,g in rooms.items()}
 def room_of(x,y):
  pt=Point(x,y)
  for g,i in faces:
   if g.covers(pt):
    a=attrs[i][0]
    if a['heightceiling']-a['heightfloor']<72 or a.get('id') is not None:return None
    r=rooms[i]
    return next((p for p in getattr(r,'geoms',[r]) if p.covers(pt)),None)
  return None
 sources=[t for t in foes if not t.get("counter_cast") and t['skill3'] and t['type']!=12003]
 rng.shuffle(sources)
 offsets=[(c*r,s*r) for r in (56,80) for c,s in [(1,0),(-1,0),(0,1),(0,-1),(.7,.7),(-.7,.7),(.7,-.7),(-.7,-.7)]]
 made=0
 while threat(things,4,number)-BOSS[number]<HARD_SHARE*normal and sources:
  t=sources.pop(0)
  room=room_of(t['x'],t['y'])
  if room is None:continue
  for dx,dy in offsets:
   x,y=round(t['x']+dx),round(t['y']+dy)
   if not room.contains(Point(x,y).buffer(28)):continue
   if not room.contains(LineString([(t['x'],t['y']),(x,y)]).buffer(20)):continue
   # Doom uses axis-aligned actor bounds, including on diagonals.
   if any(max(abs(o['x']-x),abs(o['y']-y))<44 for o in things):continue
   things.append(dict(t,x=float(x),y=float(y),skill1=False,skill2=False,skill3=False,skill4=True,skill5=True))
   made+=1
   break
 # Place support groups after scaling to keep their own difficulty settings
 # and prevent hard-mode duplication at the new flanking positions.
 add_groups(number,things,faces,attrs,obj)
 quiet_start(number,things,faces,attrs)
 return made
def compile_map(number):
 mapname='MAP%02d'%number
 # Cut all polygon boundaries into a planar graph. Assign each face its topmost material.
 from shapely.geometry.polygon import orient
 import json
 sections=[]; sides=[]; lines=[]; points={}; edges={}; attrs=[]; faces=[]
 def emit(tag,attrs):
  def lit(v):return json.dumps(v,separators=(',',':'))
  return tag+'{'+''.join(str(k)+'='+lit(v)+';' for k,v in attrs.items())+'}\n'
 def vertex(xy):
  if xy not in points:points[xy]=len(points)
  return points[xy]
 def addface(geom,idx):
  face=orient(geom,sign=-1)
  for ring in [face.exterior,*face.interiors]:
   for a,b in zip(ring.coords,list(ring.coords)[1:]):
    if a==b: continue
    # A long wall can hold several storefronts. Split both sides identically.
    cuts={a,b}
    for x,y in marks:
     if (x==a[0]==b[0] and min(a[1],b[1])<y<max(a[1],b[1])) or (y==a[1]==b[1] and min(a[0],b[0])<x<max(a[0],b[0])):
      cuts.add((x,y))
    chain=sorted(cuts,reverse=a>b)
    for edge in zip(chain,chain[1:]):
     assert edge not in edges
     edges[edge]=idx
  faces.append((geom,idx))
 def align(name):
  return number>=3 or name in BOTTOM_SIGNS or name in {"LMGASS","LMBPSIDE","ILPARK","ILPORT","LMRAIL","LMSIGNL","LMBOATS","RMYARD","RMAZ"} or (name or "").startswith("RG")
 marks=set()
 unused_actions={shape for shape,_,action in signs if action}
 for shape,name,_ in signs:
  if align(name):
   x,y,X,Y=map(round,shape.bounds)
   marks.update([(x,y),(X,Y)])
 if number==1:layer(box(-2100,-1500,3330,1800),110,110,202,ROCK)
 # Distant land beyond the playable boundary. Never drop the sky to eye
 # height at bends. The outer one-sided lines extend the floor to infinity.
 elif number==2:layer(box(-3200,-6000,5100,4000),0,640,168,"ILGRASS",SKY,"ILBRICK")
 if number==4:layer(box(-3800,-1800,2300,6600),0,768,160,'ILGRASS',SKY,'RFEDGE')
 if number==8:
  # Keep the northern chase separate. Leave real space between the
  # trail railings and the trees so the canopy can break the skyline.
  from busse import treeline
  treeline(layers,obj)
  layer(box(-450,-6100,8300,750),0,384,180,'ILGRASS',SKY,'BWBANK')
 if number in (1,2,4,8):layers.insert(0,layers.pop())
 boundaries=[p.boundary for p,_,_ in layers]
 # A sky-to-indoor wall runs up to the outdoor ceiling. Give the village
 # roofs a narrow sky apron so exposed jambs end at the local roofline.
 # Keep the tall sky over the drive, trees, playable roofs and open yards.
 if number in (2,8):
  roofs=unary_union([p for p,att,w in layers if att['textureceiling']!=SKY
                     and (number==2 or p.bounds[1]<0)])
  apron=roofs.buffer(8,join_style='mitre')
  boundaries.append(apron.boundary)
  yard=layers[0][1]
  low_yard=dict(yard,heightceiling=176)
  log_yard=dict(yard,heightceiling=100)
 # Snap intersections before tracing edges. Separate subpixel intersections on
 # the infield chalk used to round to the same UDMF vertex at export.
 graph=union_all(boundaries,grid_size=.01) if number==4 else unary_union(boundaries)
 for shape in polygonize(graph):
  pt=shape.representative_point()
  item=next(((att,w) for p,att,w in reversed(layers) if p.contains(pt)),None)
  if item and not (item[0]["heightceiling"]==0 and "id" not in item[0]):
   if number in (2,8) and apron.contains(pt):
    att,w=item
    if att['textureceiling']==SKY and att['heightceiling']==yard['heightceiling'] and att['heightfloor']<=165 and 'id' not in att:
     if number==8 and att is yard and 1520<pt.x<1810 and -1280<pt.y<-1100:
      item=(log_yard,w)
     else:
      item=(low_yard if att is yard else dict(att,heightceiling=max(176,att['heightfloor']+64)),w)
   if item not in attrs:attrs.append(item)
   addface(shape,attrs.index(item))
 def glazing(a,b):
  # The two record shop panes each occupy one complete linedef. The glass
  # beside the lift door and along the back of the cab is permanent.
  if number!=3:return 0
  (x,y),(X,Y)=sorted((a,b))
  if (x,y,X,Y)==(192,-1024,192,-896):return 1
  if (x,y,X,Y)==(208,-536,336,-536):return 2
  if x==X==1612 and y>=924 and Y<=1196:return 3
  if x==X==1412 and y>=886 and Y<=1196 and (Y<=1024 or y>=1152):return 3
  return 0
 def scenery(idx):
  if idx is None or number not in (2,4,8,18,19,21):return False
  att,w=attrs[idx]
  if number in (18,19,21):return att['texturefloor']=='ILGRASS'
  if number==8:return att is yard or att is low_yard or att is log_yard
  # The drive has its own grass backdrop. A '-' on asphalt is a parked
  # truck instead, already represented by a sprite.
  return att is layers[0][1] or (number==2 and (att is low_yard or (w=='-' and att['texturefloor']=='ILGRASS')))
 def boundary(front,back,a,b):
  if back is None or scenery(front)==scenery(back):return None
  att,w=attrs[back if scenery(front) else front]
  if number==19 and att['heightfloor']>=32 or number==21 and att['heightfloor']>=160:return None
  if number in (18,19,21):return ('LMCEDAR',False)
  if number==8:
   if att['textureceiling']!=SKY:return (w if w in ('BWSIDING','RFSTRP','RFTIMB','BWBARK') else 'ILBRICK',True)
   if att['heightfloor']>=32:return None
   return ('BWNET' if w=='BWNET' else 'BWFENC',False)
  # Roofed rooms need a complete wall. Outside, leave the skyline above
  # the fence and don't put a second fence atop existing rails or buildings.
  if att['textureceiling']!=SKY:
   return (w if w in OWN_WALLS else 'ILBRICK',True)
  if att['heightfloor']>=32 or w=='RFMESH':return None
  industrial=number==2 and min(a[0],b[0])>=870
  return ('LMYARD' if industrial else 'LMCEDAR',False)
 def attach(idx,other,a,b):
  att,w=attrs[idx]
  kw={'sector':idx}
  if other is None:
   kw["texturemiddle"]=w if number>=3 else ("ILBRICK" if number==2 else PIPE) if att["textureceiling"]!=SKY else w
  else:
   oa,ow=attrs[other]
   if border:
    kw['texturemiddle']=border[0]
    # Continue the grain across segments split by road paint and curbs.
    kw['offsetx']=round(a[0] if b[0]>a[0] else -a[0]) if a[1]==b[1] else round(a[1] if b[1]>a[1] else -a[1])
   if number==4 and ow=='RFMESH' and w!='RFMESH':
    kw.update(texturemiddle='RFCHAIN')
   if glazing(a,b):kw.update(texturemiddle='LMGLAZE')
   kw.update(texturebottom=ow,texturetop=ow)
   if number==2 and ow=='LMPUMPF':
    # The two pump faces are 26 x 56. Keep the short returns plain.
    if a[0]==b[0]:kw['texturebottom']='RMDECK'
    else:kw.update(scalex_bottom=round(64/26,6),scaley_bottom=round(64/56,6))
   if number==4 and ow=='RFSCORE':
    if a[0]==b[0]:kw['texturebottom']='WFBRASS'
    else:kw['offsetx']=round(a[0]-576 if b[0]>a[0] else 726-a[0])
   if number==4 and ow=='RFSOUND':
    if a[0]==b[0]:kw['texturebottom']='RMDECK'
    else:kw['scaley_bottom']=round(55/67,6)
   if number==3 and ow=='WMCOVER':
    if a[0]==b[0]:kw['texturebottom']='WFWOOD'
    else:kw['scalex_bottom']=round(178/120,6)
   if number==3 and ow.startswith('WMCAB'):
    # CRTs face the aisle. The ends get the game's wrap and backs stay quiet.
    if a[0]==b[0]:kw['texturebottom']='WMSIDE'+ow[-1]
    elif a[1] not in (965,1215):kw['texturebottom']='WFWOOD'
   if number in (2,3) and ow=='LMSTOVE':
    # Fit an integer number of ovens to each run. Short sides are steel.
    length=abs(a[0]-b[0])+abs(a[1]-b[1])
    if length<85:kw['texturebottom']='RMDECK'
    else:kw['scalex_bottom']=round(64*round(length/64)/length,6)
   if number==2 and ow in ('LMPLANK','LMRAMP'):
    # Continuous timber and steel along the spans, including split rail faces.
    kw['offsetx']=round(a[0] if b[0]>a[0] else -a[0]) if a[1]==b[1] else round(a[1] if b[1]>a[1] else -a[1])
    if ow=='LMPLANK' and a[0]==b[0]:
     kw['offsetx']=round(a[1]-1396 if b[1]>a[1] else 1524-a[1])
   if ow=='LMDRUM':
    # The stepped pit splits the long pallet faces. Centre the flame on
    # each end and keep a continuous 104-unit fascia across each side.
    kw['offsetx']=round((a[0]-2174 if b[0]>a[0] else 2278-a[0]) if a[1]==b[1] else 15)
   if number==4 and ow in ('RFBEEF','RFCAKE','RFLEMO','RFWIN','RFTIX'):
    # Use the long sides for each booth's marquee. Prize cases wrap the ends
    # instead of repeating half a title around the corner.
    length=round(abs(a[0]-b[0])+abs(a[1]-b[1]))
    if a[1]==b[1] and a[1] in (2778,2874,2604,2706):
     # Parking stripes cut the ticket and prize fronts into many small lines.
     left=-648 if ow=='RFTIX' else -1704
     kw.update(texturebottom='FS'+ow[2:],offsetx=round(a[0]-left if b[0]>a[0] else left+252-a[0]))
    elif length==252:kw['texturebottom']='FS'+ow[2:]
    elif length==132:kw['texturebottom']='FT'+ow[2:]
    elif length==120:
     case={'RFBEEF':'FSGAME','RFCAKE':'FSTOY','RFLEMO':'FSCD','RFWIN':'FSSHELF'}
     kw['texturebottom']=case.get(ow,'RFSTRP')
    elif ow!='RFTIX' or length>70:kw['texturebottom']='RFSTRP'
   if number==4 and ow=='RFSTRP' and a[1]==b[1]==3072 and abs(b[0]-a[0])==402:
    kw['texturebottom']='RFTRAIN'
   if number==4 and ow=='RFENTRY' and a[1]==b[1]==2376:
    kw['offsetx']=round(a[0]-144 if b[0]>a[0] else 672-a[0])
   if number==4 and ow=='FSBEER':
    if a[0]!=336 or b[0]!=336:kw['texturebottom']='RFSTRP'
    else:kw['offsetx']=round(a[1]+120 if b[1]>a[1] else 210-a[1])
   if oa.get('id') in doors:
    kw['texturetop']=doors[oa['id']][0]
    rise=att['heightceiling']-oa['heightceiling']
    if rise>0 and number==3 and kw['texturetop']=='WFPORT':
     kw['scaley_top']=round(115/rise,6)
    if rise>0 and number==4 and kw['texturetop']=='LMHNT4':
     kw['scaley_top']=round(64/rise,6)
   if number==3 and ow=='WFPLAZA' and att['heightceiling']>oa['heightceiling']:
    kw['texturetop']='WFBRASS'
   # Painted road markings and the shoreline split the gate faces.
   # Use the distance from the jamb on the reader's side of the gate.
   if number==8 and kw['texturetop']=='BWKEYR' and a[0]==b[0]:
    kw['offsetx']=round(a[1]+512 if b[1]>a[1] else -128-a[1])
   if number==8 and kw['texturetop']=='BWKEYB':
    if a[1]==b[1]:
     kw['offsetx']=round(a[0]-2688 if b[0]>a[0] else 2944-a[0])
    else:kw['texturetop']='BWSIDING'
   if number==8 and ow=='BWTREES' and att['heightfloor']<0:
    kw['texturebottom']='BWBANK'
   if att['textureceiling']==SKY and oa['textureceiling']!=SKY and not (number>=5 and oa.get('id') in doors):kw['texturetop']=ow if number in (4,7,8,11,12,13,14,15,16,18,23,24,25,26,19,21,22) else PIPE
   if number==2 and att['textureceiling']==SKY and oa['textureceiling']!=SKY and oa.get('id') not in doors:
    kw['texturetop']='ILBRICK'
  if number==3 and other is None and w in ('WFPLAZA','WMCAFE','WMBOOK'):
   # Reserve full displays for selected bays. Fit complete panels between
   # corners, avoiding partial mannequins on the narrow window returns.
   length=((a[0]-b[0])**2+(a[1]-b[1])**2)**.5
   height=att['heightceiling']-att['heightfloor']
   if length<60:kw['texturemiddle']='WFBRASS'
   else:
    if w=='WFPLAZA' and a[1]==b[1] and (a[1],min(a[0],b[0])) in ((332,1708),(-512,-512),(-332,1360)):
     width,high=256,136
     if height<200:kw['offsety']=136
    else:
     if w=='WFPLAZA':kw['texturemiddle']='WMGLASS'
     width,high={'WFPLAZA':(178,136),'WMCAFE':(196,156),'WMBOOK':(124,112)}[w]
    kw.update(scalex_mid=round(width*max(1,round(length/width))/length,6),
              scaley_mid=round(high*max(1,round(height/high))/height,6))
  if number==3 and other is None and w=='LMCONC' and a[0]>=4200:
   # Only the 40-square island supports, never the ramp or secret panels.
   for xs,ys,tex in [((4240,4496,4752),(744,1336),'WMCOLU'),((5600,5856,6112),(600,1100),'WMCOLL')]:
    if any(abs(a[0]-x)==abs(b[0]-x)==20 and abs(a[1]-y)==abs(b[1]-y)==20 for x in xs for y in ys):
     kw['texturemiddle']=tex
  # Align each section of the roadside panorama even when posts and turns
  # split it into short linedefs. Distance along the road is the UV origin.
  if number==8 and other is None and w=='BWSUBUR':
   from chase import LINE
   da,db=LINE.project(Point(a)),LINE.project(Point(b))
   kw["texturemiddle"]='BWHSHOP' if (da+db)/2<5900 else ('BWGMOTEL' if (da+db)/2<12520 else 'BWTOWER')
   kw["offsetx"]=round(da if db>da else -da)%1152
  if w in OWN_WALLS:
   kw.update(texturemiddle=w) if other is None else kw.update(texturetop=w,texturebottom=w)
  if other is not None and attrs[other][0].get('id') in HIDDEN:kw['texturetop']=doors[attrs[other][0]['id']][0]
  for shape,name,special in signs:
   if shape.covers(Point(a)) and shape.covers(Point(b)):
    if special:unused_actions.discard(shape)
    if name=='RMEXIT' and special==243:
     assert other is None, (mapname, 'Exit switch needs a solid wall facing the player', a, b)
    if name:
     key='texturemiddle' if other is None else 'texturetop'
     if name in BOTTOM_SIGNS:key='texturebottom'
     if name in ('OSPANE','OSPANT','DNPANE','WXTOWR') or name[:4] in ('TWGA','TWBI'):key='texturemiddle'  # fixed windows
     if border and name in ('BWGROVE','BWROAD'):key='texturemiddle'
     if key=='texturemiddle' and 'scalex_mid' in kw:
      kw.pop('scalex_mid');kw.pop('scaley_mid');kw.pop('offsety',None)
     kw[key]=name
    if align(name):
     lo,bot,hi,top=shape.bounds
     if a[0]==b[0]:kw["offsetx"]=round(a[1]-bot if b[1]>a[1] else top-a[1])
     else:kw["offsetx"]=round(a[0]-lo if b[0]>a[0] else hi-a[0])
    # Only 100 of this sign's 128 pixels are exposed: centre the lettering on them.
    if number==1 and name=="RMMINE":kw["offsetx"]=14
    if number==1 and name=="RMWARN":kw["scaley_mid"]=.8
    # The middle of the yard sign hangs under a lower ceiling; lift it to match its neighbours.
    if number==1 and name=="RMYARD" and att["heightceiling"]<128:kw["offsety"]=128-att["heightceiling"]
    if name=="RMAZ":kw["offsety"]=152-att["heightceiling"]
    if isinstance(special,dict):action.update(special)
    elif isinstance(special,tuple):
     action.update(special=special[0],playeruse=True,**{'arg%d'%i:v for i,v in enumerate(special[1:])})
     if special[0] in (62,71):action['repeatspecial']=True
    elif special==182:
     assert other is None, ("Mirrors require a solid wall",a,b)
     action.update(special=182)
    elif special:action.update(special=special,playeruse=True)
  if number in (5,6):terminal_fit(kw,att,attrs[other][0] if other is not None else None,a,b)
  if number==10:
   if kw.get('texturebottom')=='LXPLAZ':kw['texturebottom']='WFMINT'
   if other is None and kw['texturemiddle'] in ('LXPLAZ','LXRGWIN'):
    length=abs(b[0]-a[0])+abs(b[1]-a[1])
    if length<100:kw['texturemiddle']='WFBRASS'
    else:
     if kw['texturemiddle']=='LXPLAZ':
      if length==256:width,height=256,272
      else:
       kw['texturemiddle']='WMGLASS'
       width,height=178,272
     else:
      if length>600 or att['heightceiling']==128:
       kw['texturemiddle']='WMGLASS'
       width,height=178,136
      else:width,height=192,188
     kw.update(scalex_mid=round(width*max(1,round(length/width))/length,6),
               scaley_mid=round(height/att['heightceiling'],6))
   if kw.get('texturetop') in ('LXRGNAM','LXHNT','LXHS2') and oa['heightceiling']==0:
    width,height={'LXRGNAM':(320,92),'LXHNT':(256,272),'LXHS2':(192,188)}[kw['texturetop']]
    kw.update(scalex_top=round(width/(abs(b[0]-a[0])+abs(b[1]-a[1])),6),
              scaley_top=round(height/att['heightceiling'],6))
  if number in (11,13,14,15,16,23,24,25,26):
   from importlib import import_module
   fit_faces=import_module({23:'diner',24:'rink',25:'club',26:'station',11:'tollway',16:'callcenter',13:'santa',14:'strat',15:'schaum'}[number]).fit_faces
   fit_faces(kw,att,attrs[other][0] if other is not None else None,abs(b[0]-a[0])+abs(b[1]-a[1]),a,b)
  if number in (12,18,19,21,22):
   from importlib import import_module
   fit_faces=import_module({12:'works',18:'bowl',19:'drivein',21:'house',22:'video'}[number]).fit_faces
   fit_faces(kw,att,attrs[other][0] if other is not None else None,abs(b[0]-a[0])+abs(b[1]-a[1]))
  if number in (7,8,9,17,22,24,27):
   fit_scenery(number,kw,att,attrs[other][0] if other is not None else None,a,b)
  sides.append(emit('sidedef',kw))
  return len(sides)-1
 for (a,b),front in edges.items():
  back=edges.get((b,a))
  if back==front:continue
  if back!=None:
   isDoor=attrs[front][0].get('id') in doors
   if isDoor or (attrs[back][0].get('id') not in doors and back<front):continue
  action={}
  # Escalator risers scroll from the lower step's side, so face the line that way.
  riser=None
  if back is not None:
   fa,ba=attrs[front][0],attrs[back][0]
   if fa.get('id') in risers and fa.get('id')==ba.get('id') and fa['heightfloor']!=ba['heightfloor']:
    riser=risers[fa['id']]
    if fa['heightfloor']>ba['heightfloor']:a,b,front,back=b,a,back,front
  border=boundary(front,back,a,b)
  m=dict(v1=vertex(a),v2=vertex(b),sidefront=attach(front,back,a,b))
  if back is not None:
   m.update(sideback=attach(back,front,b,a),twosided=True)
   if border:
    m['dontpegbottom']=True
    if border[1]:m['wrapmidtex']=True
   tag=attrs[back][0].get('id')
   if tag in HIDDEN:m['secret']=True
   # Busse's reward grove opens from within after the teleport.
   return_side = number==8 and tag==43 and attrs[front][0].get('special')!=1024
   if tag in doors and tag<60 and not return_side and attrs[front][0]['heightceiling']>0:
    tex,key=doors[tag]
    action.update(special=13 if key else 11,arg0=tag,arg1=24,playeruse=True,repeatspecial=True)
    if key:action['arg3']=key
  else:m['blocking']=True
  if number==8 and back is not None and any(
    attrs[idx][1]=='BWNET' and attrs[idx][0]['heightfloor']==112 for idx in (front,back)):
   m['blocking']=True
  if scenery(front) or scenery(back):
   m['blocking']=True
   if back is None:action.update(special=9)  # Line_Horizon
  if number==3 and a==(-3000,0) and b==(-3000,64):
   action.update(special=160,arg0=88,arg1=1,arg3=255)
  # Walk-over releases are spatial traps. They open real rooms, never spawn
  # an attacker on top of the player. The shutters remain open for the return.
  if back is not None and not action:
   heights={attrs[i][0]['heightfloor'] for i in (front,back)}
   trap=None
   if number==1 and heights=={64,76}:trap=61
   if number==2 and 27 in heights and min(a[1],b[1])>=1524:trap=62
   if number==3 and heights=={0,12}:trap=63 if a[0]>0 else 64
   if trap:action.update(special=11,arg0=trap,arg1=16,playercross=True)
  # Parked vehicles: a floor-level footprint with impassable edges.
  if back!=None and '-' in (attrs[front][1],attrs[back][1]):m['blocking']=True
  if number==4 and back!=None and 'RFMESH' in (attrs[front][1],attrs[back][1]):
   m.update(dontpegbottom=True,blocking=True)
  pane=glazing(a,b)
  if pane and back!=None:
   m.update(blocking=True,alpha=.52,wrapmidtex=True)
   if pane<3:
    m.update(blockeverything=True,impact=True,id=180+pane)
    action.update(special=49,arg0=0) # GlassBreak
  # A map can mark a fixed window on an existing edge with Plan.face.
  if action.pop('blocking',False):m['blocking']=True
  # Use works from the front. A change to the landing can change polygon
  # order, so always put the callable face of a lift on the approach side.
  if action.get('special')==62 and back is not None and attrs[front][0].get('id')==action['arg0']:
   m['v1'],m['v2']=m['v2'],m['v1']
   m['sidefront'],m['sideback']=m['sideback'],m['sidefront']
  # A movement-only line still allows sight, bullets and missiles. Apply
  # this to permanent blockers in every chapter, including vehicle hulls,
  # fixed glass and chain link. GlassBreak must clear its own pane completely.
  if back is not None and m.get('blocking') and action.get('special')!=49:
   m.update(blockeverything=True,blocksight=True)
  if riser and not action:action.update(riser)
  elif statics and not action and not m.get('blocking'):action.update(statics.pop())
  lines.append(emit('linedef',dict(m,**action)))
 sections=[emit('sector',att) for att,w in attrs]
 rounded=[(round(x,5),round(y,5)) for x,y in points]
 if len(set(rounded))!=len(points):
  raise ValueError(mapname+' has duplicate vertices after rounding')
 verts=[emit('vertex',{'x':x,'y':y}) for x,y in rounded]
 # Keep routes, bosses and keys identical. Thin out supporting enemies on easy.
 support={5:set(),6:set(),7:set(),8:set(),9:set(),10:set(),1:{(-663,849),(1886,-54),(773,381),(-774,589)},2:{(180,1431),(1520,568),(2176,180),(3074,119)},3:{(-105,-206),(520,1256),(-664,-909),(1696,-229),(3422,792)},4:{((a-610)*6,(650-b)*6) for a,b in [(486,449),(545,201),(488,55),(225,80),(542,351)]}}.get(number,())
 for t in things:
  if (t["x"],t["y"]) in support and 12001<=t["type"]<=12005:t.update(skill1=False,skill2=False)
 hard_extras=skill_pass(number,things,faces,attrs)
 # Funnel Cake Break keeps the quick, low-health targets of the last
 # chapter. Mom's Driving still gets the full accessibility reduction.
 if number>=23:
  for t in things:
   if t['type'] in (12102,12001) and t['skill3']:t['skill2']=True
 print(mapname,'threat easy/normal/hard %d/%d/%d'%(threat(things,2,number),threat(things,3,number),threat(things,4,number)),
  'enemies',[sum(1 for t in things if t['type'] in ENEMIES and t['skill%d'%k]) for k in (2,3,4)],'hard extras',hard_extras)
 for t in things:t.pop("counter_cast",None)
 for t in things:
  xy=Point(t['x'],t['y'])
  a=next((attrs[i][0] for g,i in faces if g.covers(xy)),None)
  if not a or a['heightceiling']-a['heightfloor']<56:print('Outside',t)
 assert not unused_actions, (mapname, "No line for control", [(name,special,s.bounds) for s,name,special in signs if s in unused_actions])
 assert not statics,'No free line left for '+str(statics)
 risers.clear()
 text='namespace="ZDoom";\n'+''.join(verts+sections+sides+lines+[emit('thing',t) for t in things])
 assert 'special=243;' in text
 lumps=[(mapname.encode(),b''),(b'TEXTMAP',text.encode()),(b'ENDMAP',b'')]
 body=b'';directory=b''
 for name,data in lumps:
  directory+=pack('<II8s',len(body)+12,len(data),name)
  body+=data
 Path('mod/maps/'+mapname+'.wad').write_bytes(pack('<4sII',b'PWAD',len(lumps),len(body)+12)+body+directory)
 print(mapname,len(lines),'lines,',len(sections),'sectors,',len(things),'things')

compile_map(1)
layers.clear()
things.clear()
signs.clear()
doors.clear()
from village import make_village
make_village(layer,slab,sign,obj,foe,smoker,runner,wine,doors)
compile_map(2)
layers.clear()
things.clear()
signs.clear()
doors.clear()
from mall import make_mall
make_mall(layer,sign,obj,doors,octagon)
compile_map(3)
layers.clear()
things.clear()
signs.clear()
doors.clear()
from fest import make_fest
make_fest(layer,sign,obj,doors)
compile_map(4)

# Chapter 2. Each map is its own module with build(kit); a map whose module
# isn't there yet is skipped, so the maps can land one at a time.
import importlib.util,types
kit=types.SimpleNamespace(layer=layer,slab=slab,sign=sign,obj=obj,doors=doors,octagon=octagon,rock=rock,box=box,Polygon=Polygon)
for number,module in CHAPTER2:
 if not Path(module+'.py').exists():continue
 layers.clear();things.clear();signs.clear();doors.clear();HIDDEN.clear()
 importlib.import_module(module).build(kit)
 for t in things:
  if 12060<=t["type"]<=12062:t["type"]+=12114-12060
 compile_map(number)

# The late chapters share kits and actors within each set of venues.
for number in range(11,28):
 if number>=23:module='backstage' if number in (25,27) else 'deadair'
 else:module='tollway' if number==11 else 'nightdrive' if number==20 else 'city' if number<17 else 'home'
 layers.clear();things.clear();signs.clear();doors.clear();HIDDEN.clear()
 importlib.import_module(module).build(kit,number)
 compile_map(number)
