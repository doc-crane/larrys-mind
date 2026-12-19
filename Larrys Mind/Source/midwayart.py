"""Original MAP04 pixel assets and the four road sequences. Run only to refresh art."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import math,os,random
from math import sin,cos,pi
os.chdir(Path(__file__).resolve().parent)
rng=random.Random(20020615)
pick=rng.choice
ink='#161226';dark='#281530';cream='#ffefc2';gold='#ffbb3e';orange='#ed5f23'
red='#c22237';pink='#ff4379';aqua='#44f6fc';violet='#7733b8';teal='#17736f'
lights=[pink,cream,gold,aqua]
def new(w,h,c=None):
    global W,H,im,d
    W,H=w,h
    im=Image.new('RGBA',(W,H),c)
    d=ImageDraw.Draw(im)
def r(x,y,w,h,c):d.rectangle((x,y,x+w-1,y+h-1),fill=c)
def l(x,y,u,v,c,w=1):d.line((x,y,u,v),c,w)
def poly(pts,c):d.polygon(pts,c)
def dot(x,y,radius,c):d.ellipse((x-radius,y-radius,x+radius,y+radius),c)
def oval(x,y,rx,ry,c):d.ellipse((x-rx,y-ry,x+rx,y+ry),c)
def grad(x,y,w,h,a,b):
    a,b=bytes.fromhex(a),bytes.fromhex(b)
    for j in range(h):r(x,y+j,w,1,tuple(round(v+(q-v)*j/h) for v,q in zip(a,b)))
def tx(x,y,s,sz,c=cream,lim=None,face='impact'):
    while True:
        font=ImageFont.truetype('C:/Windows/Fonts/'+face+'.ttf',sz)
        if font.getlength(s)<=(lim or W-6) or sz<6:break
        sz-=1
    d.text((x+1,y+2),s,anchor='mm',font=font,fill=ink)
    d.text((x,y),s,anchor='mm',font=font,fill=c)
def bulb(x,y,c,sz=2):
    dot(x,y,sz+1,ink);dot(x,y,sz,c);dot(x,y,sz*.45,cream)
def bulbs(y,sep=11):
    for x in range(5,W,sep):bulb(x,y,lights[(x//sep)%4])
def save(name,folder='textures'):
    # Use a hard transparent index so masked fences and tiny lamps survive.
    alpha=im.getchannel('A')
    p=im.convert('RGB').quantize(127,dither=Image.Dither.NONE)
    if alpha.getextrema()[0]<255:
        p.paste(127,mask=alpha.point(lambda a:255 if a<110 else 0))
        p.putpalette((p.getpalette()[:381]+[0]*381)[:381]+[0,255,0])
        p.info['transparency']=127
    p.save(Path('indexed')/folder/(name+'.png'),optimize=True)
def spr(n):save(n,'sprites')
def gfx(n):save(n,'graphics')
def sky(w,h):
    grad(0,0,w,h,'14102f','823168')
    grad(0,int(.66*h),w,h-int(.66*h),'823168','ff9048')
    for i in range(w//2):
        x=rng.randrange(w);y=rng.randrange(int(h*.8))
        dot(x,y,pick([0,0,1]),pick(['#9786a2','#ffe7ce','#845789']))
    for i in range(105):
        x=rng.randrange(w);y=rng.randrange(h//2,h)
        r(x,y,rng.randrange(6,52),1,'#ffa570' if y>h*.88 else '#973663')
def burst(x,y,rad,phase,c):
    for j in range(30):
        a=j*2*pi/30
        dist=rad*(.7+.3*sin(j*32))*phase
        for q in range(5):
            u=dist*(1-.042*q)
            dot(x+cos(a)*u,y+sin(a)*u+.29*phase*u,1 if q==0 else 0,cream if q==0 and phase<.8 else c)
new(1024,256)
sky(1024,211);r(0,211,1024,45,ink)
for x in range(0,1024,6):dot(x,211,rng.randrange(6,20),'#16162a')
save('RFSKY')
for name,c,hi,lo in [('RFCOURT','#26514a','#496455','#254347'),('RFTENN','#40816d','#529579','#2e6856'),('RFDIRT','#ba6341','#da8157','#873e31'),('RFGRASS','#44663d','#628044','#375636')]:
    new(64,64,c)
    for i in range(514):r(rng.randrange(64),rng.randrange(64),2,1,pick([hi,lo]))
    save(name)
new(64,120)
for x in range(-128,180,12):
    l(x,0,x+90,120,'#445560');l(x+90,0,x,120,'#778482')
r(0,0,4,120,'#22323e');r(0,0,64,5,'#475769');r(1,0,1,120,'#a6a59a');save('RFCHAIN')
new(64,32,'#183e42')
for x in range(0,64,4):l(x,0,x,31,'#071c25');l(0,x,63,x,ink)
r(0,0,64,4,cream);save('RFNET')
for key,c in [('RFEDGE','#1d3426'),('RFMESH','#253934'),('RFTIMB','#874432')]:
    new(64,64,c)
    for j in range(120):r(rng.randrange(64),rng.randrange(64),8,1,pick(['#4b3f31','#2c2627']))
    r(0,0,64,2,'#c49560');save(key)
for key,base in [('RFROOF','#241d43'),('RFCAN','#fff4c7'),('RFSTRP','#ffdd97')]:
    new(64,64,base)
    for x in [0,32]:
        grad(x,0,15,64,'d32b39' if key!='RFROOF' else '25305b','77183a' if key!='RFROOF' else '2c1838')
        r(x,0,2,64,'#61203a')
    r(0,1,64,3,ink);bulbs(5,12);save(key)
new(128,128,'#242535')
for i in [31,94]:
    for rad,c in [(31,ink),(28,'#76636c'),(25,'#111222'),(20,'#39374a'),(12,ink),(5,'#554351')]:dot(64,i,rad,c)
for x in [4,119]:r(x,0,4,128,'#5e5457')
save('RFAMP')
for key,title,col in [('RFCAKE','FUNNEL CAKES',pink),('RFBEEF','ITALIAN BEEF',gold),('RFLEMO','LEMONADE',aqua),('RFTIX','RIDE TICKETS',gold),('RFWIN','WIN A PRIZE',pink)]:
    new(252,117,'#a42038')
    grad(0,4,252,46,'501c48','240f28')
    for x in range(0,252,18):
        r(x,47,9,70,cream);dot(x+5,51,5,cream)
    r(8,52,236,38,ink);r(0,85,252,6,'#fab568')
    for x in range(12,240,17):
        c=pick(lights)
        r(x,68,11,17,c);r(x,65,11,4,'#f9eaba');r(x+3,72,5,7,red)
        if key=='RFWIN':dot(x+6,67,8,c);dot(x+2,63,2,ink);dot(x+8,63,2,ink)
    tx(126,23,title,31,col);bulbs(4);bulbs(44)
    r(85,94,82,22,red);tx(126,103,'$ 3.00',17)
    save(key)
new(200,196,'#32152a')
for y in [0,98]:
    r(0,y,200,96,'#311c25');r(0,y+62,200,34,'#864231')
    for x in range(4,198,11):
        r(x,y+53,7,13,pick(['#c25827','#206950',gold]));r(x+2,y+46,3,9,gold)
    tx(100,y+24,'BEER GARDEN',27,gold);bulbs(y+5)
save('RFBEER')
new(180,196)
for x in range(0,180,15):grad(x,0,15,196,'a51b44','370c2e');r(x,0,5,196,'#590e29')
bulbs(8);save('RFCURT')
new(150,126,'#194945')
tx(75,24,'GRENADIERS',22,gold)
for x,t,v in [(40,'HOME','02'),(110,'GUEST','00')]:
    tx(x,49,t,15);r(x-24,60,48,41,ink);tx(x,79,v,33,orange)
tx(75,111,'ELK GROVE',13);save('RFSCORE')
def brick():
    for y in range(0,H,7):
        for x in range(-(y//7%2)*10,W,20):r(x,y,19,6,pick(['#944938','#955343','#9f5945','#763c39']))
def glass(x,y,w,h):
    grad(x,y,w,h,'183246','886374')
    for j in range(x,x+w,19):
        l(j+2,y+h-5,min(x+w,j+16),y+2,'#a8897a',2);r(j,y,3,h,'#ccccab')
    r(x,y,w,3,ink);r(x,y+h-4,w,4,'#e2d0ac')
new(216,226,'#423333');brick()
for y in (31,136):glass(8,y,200,52)
r(0,1,216,7,'#e5d0a7');save('RFSCHOOL')
new(528,213,'#52363a');brick()
glass(98,8,332,46);glass(115,105,298,103)
r(0,56,528,46,'#143e38');tx(264,77,'ELK GROVE HIGH SCHOOL',32,gold)
for x in [14,445]:tx(x+32,143,'500',29,cream)
for x in range(158,370,42):glass(x,130,40,77);r(x,164,40,3,cream)
save('RFENTRY')
def skull(x,y,sz):
    dot(x,y,sz,cream);r(x-sz*.58,y,sz*1.2,sz*1.3,cream)
    for dx in [-.42,.42]:dot(x+dx*sz,y,sz*.28,ink)
    for j in [-1,0,1]:r(x+sz*j*.26,y+sz*.91,sz*.12,sz*.36,ink)
for key in ['RFHAUNT','RFSKUL']:
    new(126,146,'#1f163b');brick()
    for x in [0,117]:r(x,0,9,146,ink);r(x+2,0,2,146,violet)
    oval(63,72,49,69,'#1a0d2f');oval(63,74,39,56,'#441668')
    skull(63,65,28)
    for x in [51,75]:dot(x,65,4,aqua if key=='RFSKUL' else pink)
    bulbs(6);save(key)
new(444,84,ink);tx(222,39,'GHOST TRAIN',54,'#9aff7c')
for x in (41,403):skull(x,38,22)
bulbs(6);bulbs(76);save('RFGHOST')
new(198,128,ink);tx(99,37,'BUMPER CARS',28,aqua);tx(99,83,'BLUE PASS',24,cream);bulbs(8);bulbs(111);save('RFBLUE')
for v,key in enumerate(['RFRAIL','RFTRACK']):
    new(54,54,'#17122a')
    for i in [5,32]:
        if v:r(i,0,9,54,'#83453a')
        else:r(0,i,54,9,'#83453a')
    for j in [6,44]:
        if v:r(0,j,54,4,aqua)
        else:r(j,0,4,54,aqua)
    save(key)
# Golden fried batter and sugar on a red paper basket.
for i in range(2):
    new(72,54)
    oval(36,43,35,9,ink);oval(36,37,35,10,red);oval(36,33,35,9,cream)
    rng.seed(2002)
    for j in range(52):
        a=rng.random()*2*pi;u=rng.random()
        x=36+cos(a)*25*u;y=25+sin(a)*10*u
        oval(x,y,9,6,'#9e4719');oval(x,y-1,8,5,'#ffc052');oval(x,y-2,5,3,'#ae5219')
    for j in range(78):dot(36+rng.randrange(-24,24),rng.randrange(17,33),1,cream)
    x=10+48*i;l(x,2,x,15,cream,2);l(x-6,9,x+6,9,cream)
    spr('RFCK'+'AB'[i]+'0')
def wheel(cx,cy,size,f):
    for x in [-1,1]:
        l(cx,cy,cx+size*.58*x,cy+size*1.15,ink,max(2,int(size*.09)))
        l(cx,cy,cx+size*.58*x,cy+size*1.15,orange,max(1,int(size*.047)))
    for j in range(16):
        a=pi*(j+f)/8;b=a+pi/8
        x=cx+cos(a)*size;y=cy+sin(a)*size
        u=cx+cos(b)*size;v=cy+sin(b)*size
        l(cx,cy,x,y,lights[j%4],2);l(x,y,u,v,pink,3)
        l(cx+.8*(x-cx),cy+.8*(y-cy),cx+.8*(u-cx),cy+.8*(v-cy),gold,2)
    for j in range(16):
        a=pi*(j+f)/8;x=cx+cos(a)*size;y=cy+sin(a)*size
        q=max(3,int(size*.09))
        r(x-q,y,q*2,q*2,ink);r(x-q,y,q*2,2,cream);r(x-q,y+q,q*2,q,lights[j%4]);bulb(x,y,cream,1)
    dot(cx,cy,size*.17,red);dot(cx,cy,size*.1,gold)
for i in range(8):
    new(256,272);wheel(128,126,116,i/8);spr('RFWL'+'ABCDEFGH'[i]+'0')
    new(224,328)
    for x,y,v,c in [(77,74,67,gold),(155,117,51,aqua),(117,52,34,pink)]:burst(x,y,v,(i+1)/8,c)
    spr('RFFX'+'ABCDEFGH'[i]+'0')
for i in range(4):
    new(192,135)
    r(87,19,18,117,'#9a3857');poly([(6,49),(96,2),(186,49)],red)
    for x in range(6,175,26):poly([(96,3),(x,49),(x+13,49)],cream)
    for j in range(14):
        x=6+13*j;bulb(x,51,lights[(i+j)%4],4)
    for j in sorted(range(8),key=lambda k:sin((k+i/4)*pi/4)):
        a=(j+i/4)*pi/4;x=96+80*cos(a);y=88+19*sin(a)
        l(96+65*cos(a),54,x,y,cream,1);oval(x,y,13,10,ink);oval(x,y+3,13,7,lights[j%4])
    spr('RFTL'+'ABCD'[i]+'0')
new(120,88)
oval(60,77,58,10,ink);r(18,44,82,29,red);oval(60,55,50,16,orange)
r(30,12,55,32,ink);r(36,16,45,24,'#ad2933');r(60,41,43,8,gold)
for x in [19,99]:bulb(x,59,cream,5)
spr('RFBCA0')
for i in range(2):
    new(252,172)
    for x in (4,246):r(x,6,4,166,'#40282c');r(x,6,1,166,gold)
    for x in range(6,249,2):
        y=10+int(28*sin((x-6)*pi/242))
        r(x,y,2,2,ink)
        if x%16==6:bulb(x,y+6,lights[(x//16+i)%4],3)
    spr('RFST'+'AB'[i]+'0')
new(366,204)
for x in [3,354]:r(x,9,8,195,ink);r(x+2,9,3,195,gold)
r(3,3,360,76,red);r(7,7,352,68,ink)
tx(183,30,'ROTARY FEST',38,gold);tx(183,58,'LIONS PARK    /    MIDWAY    /    2002',14,aqua)
bulbs(8);bulbs(73);spr('RFBNA0')
# Ford Tempo GL. The wheel sprites use the axle positions in ShiftRadio.Tempo.
new(264,86)
oval(131,75,128,8,'#15101e')
poly([(4,41),(9,34),(46,29),(77,6),(95,3),(152,4),(165,8),(203,31),
      (246,38),(259,43),(262,63),(251,72),(12,71),(2,61)],ink)
poly([(6,40),(11,35),(47,30),(80,7),(96,5),(152,6),(164,10),(202,33),
      (245,39),(257,44),(258,60),(249,67),(10,66)],'#d4dce4')
poly([(9,37),(48,32),(81,8),(154,7),(166,11),(202,34),(244,39),(251,43),(7,43)],'#fffbee')
poly([(57,33),(85,9),(151,9),(161,12),(197,34)],'#1b1c2b')
poly([(66,31),(86,12),(116,12),(119,31)],'#596076')
poly([(125,12),(150,12),(158,15),(187,32),(126,32)],'#535c71')
for x in [88,102,133,141]:l(x,13,x-14,30,'#98a0ac' if x!=133 else '#687889',2)
dot(148,22,7,ink);r(140,26,17,7,ink);l(154,28,167,31,ink,3)
l(88,11,83,32,ink,2);l(124,12,125,32,ink,3)
l(6,44,257,44,cream,2);r(6,55,251,6,'#292332');r(7,55,249,1,'#7a8288')
r(15,62,234,5,'#9697a2')
for x in [76,126,188]:
    l(x,36,x+1,66,'#6a676f');l(x+1,36,x+2,66,'#fef3dc')
for x in [82,133]:
    r(x,40,12,4,'#242539');r(x+2,40,8,1,'#928fa3')
r(178,31,12,6,ink);r(179,31,9,2,'#f9eed8')
r(5,40,15,10,'#ae1c32');r(5,42,12,4,'#ff5032');r(243,42,15,8,gold);r(248,42,10,6,cream)
r(232,46,9,3,'#354469');r(2,55,23,9,'#4a4650');r(234,55,28,9,'#4a4650')
for x in [50,208]:
    dot(x,68,19,'#9893a0');dot(x,69,18,ink);r(x-19,74,39,12,(0,0,0,0))
gfx('LMCAR')
for frame in range(4):
    new(32,32)
    for radius,c in [(15,ink),(12,'#33313e'),(10,'#c5c0be'),(8,'#77788d')]:dot(16,16,radius,c)
    for i in range(6):
        a=(i+frame/4)*pi/3
        l(16,16,16+9*cos(a),16+9*sin(a),'#efeee0',3)
    dot(16,16,4,ink);dot(16,16,2,'#a3adbd')
    gfx('LMTIRE'+str(frame))
for j,(title,where) in enumerate([('VISITING ARIZONA','RED MESA  /  AZ'),('ELK GROVE VILLAGE','HIGGINS ROAD  /  IL'),('WOODFIELD MALL','SCHAUMBURG  /  1998'),('ROTARY FEST','LIONS PARK  /  JUNE 2002')],1):
    new(512,270,ink)
    sky(W,169)
    if j==1:
        grad(0,0,W,167,'481237','ff9639')
        dot(392,102,36,'#ffdb71')
        for i in range(20):
            x=rng.randrange(0,504);y=rng.randint(66,130)
            poly([(x-39,169),(x-9,y+30),(x-6,y),(x+15,y),(x+18,y+32),(x+68,168)],pick(['#982f35','#672233','#9c3731']))
        for x in (55,106,435,477):
            y=rng.randrange(90,121)
            for dx,dy in [(0,0),(-10,22),(11,14)]:
                l(x+dx,y+dy,x+dx,y+dy+13,ink,6);l(x+dx,y+dy+13,x,y+dy+17,ink,6)
            l(x,y,x,174,ink,7)
    else:
        for x in range(0,512,9):dot(x,rng.randrange(144,173),19,'#141426')
        if j==2:
            for x in (94,423):
                l(x-13,111,x-24,172,ink,4);l(x+13,111,x+24,172,ink,4)
                oval(x,100,36,21,'#dde1cc');oval(x,111,29,11,'#9b937e');tx(x,99,'ELK GROVE',10,ink,61)
            for x in (193,305):
                r(x,86,4,94,ink);r(x-16,88,35,3,ink);l(x,91,x+130,98,ink)
        if j==3:
            r(26,106,460,74,'#833e30');r(26,109,460,3,gold)
            for x in range(33,485,18):r(x,136,13,29,pick([gold,ink,'#502731']))
            r(110,89,290,54,'#d2b592');r(118,91,274,43,'#135454')
            tx(255,111,'WOODFIELD',27,cream,249,'georgiab')
        if j==4:
            wheel(399,110,57,.23);burst(136,84,46,.8,pink);burst(279,77,39,.8,gold)
            for x in (50,156,253):
                r(x-14,143,91,37,red);poly([(x-14,143),(x+31,104),(x+76,143)],cream)
                for a in range(4):poly([(x+31,104),(x-14+a*22,143),(x-4+a*22,143)],red)
            for x in range(0,511,7):bulb(x,149,lights[x%4],1)
    r(0,170,512,16,'#261a28');r(0,182,512,3,'#885041')
    grad(0,185,512,85,'463648','171222')
    for _ in range(550):r(rng.randrange(512),rng.randrange(188,250),rng.randrange(1,7),1,pick(['#292535','#604457']))
    for x in range(0,512,103):r(x,231,62,3,'#f2ae55')
    gfx('LMROAD'+str(j))
    new(480,270)
    r(0,0,480,28,ink);r(0,242,480,28,ink)
    tx(240,13,'CHAPTER  1      /      0%d      /      '%j+where,13,gold)
    tx(240,49,title,29,cream)
    tx(98,255,'FM   /   THA CROSSROADS',12,gold)
    tx(411,255,'[ E ]   SKIP',12)
    gfx('LMTAG'+str(j))
# Poles, strings of warm bulbs and the beer stand at the open marquee.
new(12,128,'#a09a89')
for x,c in enumerate([ink,'#665949','#988270','#b9ab98',cream,cream,'#afa08f','#a29588','#716359','#54483c','#302832',ink]):
    r(x,0,1,128,c)
save('RFPOLE')
new(120,144)
r(56,35,8,109,'#604539');r(58,35,2,109,cream)
r(0,0,120,63,gold);r(3,3,114,57,'#112836')
tx(60,21,'BEER',28,gold);tx(60,46,'TENT   /   02',16);spr('RFBRA0')
new(245,146)
for x in [27,90,154,218]:
    r(x-11,2,22,9,ink);oval(x,11,10,5,'#ffdc99');oval(x,11,8,4,'#fff9e2')
spr('RFSPA0')
new(96,44,'#623326')
for x in range(0,96,9):r(x,0,1,44,'#33151b')
r(0,0,96,3,gold);tx(48,20,'COLD BEER',14,cream);save('RFBEER')
new(128,128,'#eee0b7')
for x in range(0,128,8):
    r(x,0,1,128,'#d0b88e')
for i in range(0,128,64):
    r(i,0,2,128,'#ac7950');r(i+2,0,2,128,cream)
r(0,0,128,3,'#60412e');r(0,3,128,2,'#bf824b')
save('RFCAN')
# Compile the four transparent performance frames from the supplied-reference atlas.
import subprocess
for index,frame in enumerate('ABCD'):
    chain=(f'crop=768:512:{index%2*768}:{index//2*512},scale=246:164:flags=lanczos,'
           'split[a][b];[a]palettegen=reserve_transparent=1:stats_mode=single[p];'
           '[b][p]paletteuse=dither=none:alpha_threshold=118')
    subprocess.run(['ffmpeg','-loglevel','error','-y','-i','band.png','-filter_complex',chain,
                    '-frames:v','1','-compression_level','9','indexed/sprites/RFBG'+frame+'0.png'],check=True)
