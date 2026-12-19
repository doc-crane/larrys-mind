"""Original low-resolution surface, prop and sign generators for Chapter 1."""
from pathlib import Path
import random,math,os
from PIL import Image,ImageDraw,ImageFont
os.chdir(Path(__file__).parent)
R=random.Random(98)
def new(w,h,color=None):
    global im,d,W,H
    W,H=w,h
    im=Image.new('RGBA',(w,h),color)
    d=ImageDraw.Draw(im)
def rect(x,y,w,h,c):d.rectangle((x,y,x+w-1,y+h-1),fill=c)
def line(x,y,u,v,c,w=1):d.line((x,y,u,v),c,w)
def dot(x,y,r,c):d.ellipse((x-r,y-r,x+r,y+r),c)
def grad(x,y,w,h,a,b):
    for i in range(h):
        rect(x,y+i,w,1,tuple(round(s+(e-s)*i/max(1,h-1)) for s,e in zip(bytes.fromhex(a),bytes.fromhex(b))))
def text(x,y,s,size,col='#fff3c9',font='impact',limit=0):
    while True:
        face=ImageFont.truetype('C:/Windows/Fonts/'+font+'.ttf',size)
        if not limit or face.getlength(s)<=limit or size<=7:break
        size-=1
    d.text((x+1,y+2),s,font=face,fill='#251322',anchor='mm')
    d.text((x,y),s,font=face,fill=col,anchor='mm')
def save(n,kind='textures'):
    p=Path('indexed')/kind/(n+'.png')
    if kind=='textures':
        # Composite subtle glints into an opaque surface before palette conversion.
        base=Image.new('RGB',im.size,(181,117,73) if n=='WFOAK' else im.getpixel((4,4))[:3])
        base.paste(im,mask=im.getchannel('A'))
        base.quantize(96,dither=Image.Dither.NONE).save(p,optimize=True)
        return
    im.quantize(128,method=Image.Quantize.FASTOCTREE).save(p,optimize=True)
gold='#f8c06b'; cream='#ffffd8'; pink='#ff7396'; ink='#201627'
def trim(y):
    for i,c in enumerate([ink,'#734232',cream,gold,'#b06839','#623331',ink]):rect(0,y+i,W,1,c)
for name,color,edge in [('TILE','#d7b897','#a87c62'),('ROSE','#bf826d','#8d493d'),('MINT','#41817b','#275055'),('CEIL','#fff2ce','#cda28b'),('CARP','#903342','#793340'),('TOYFL','#59729e','#273572'),('EBFL','#413858','#241c42'),('GLASS','#82cadd','#32627d'),('CAFE','#dbc5a9','#b89d7b')]:
    new(64,64,color)
    for i in range(168):
        x,y=R.randrange(64),R.randrange(64)
        rect(x,y,1,1,R.choice([edge+'32','#ffffff20']))
    for i in [0,32]:
        rect(i,0,1,64,edge);rect(0,i,64,1,edge)
        if name=='GLASS':
            for j in [0,32]:
                grad(i+2,j+2,28,28,'64aff1','fffaeb')
                line(i,j,i+32,j+32,cream,2)
        if name=='CEIL':
            for j in [0,32]:dot(i+16,j+16,4,'#d69c69');dot(i+16,j+16,3,cream)
        if name=='TILE':
            for j in [0,32]:d.polygon([(i,j-4),(i+4,j),(i,j+4),(i-4,j)],'#6b4142')
    save('WF'+name)
for name,a,b in [('WOOD','bc6534','512020'),('BRASS','ffd18a','76402d'),('GOLD','fff699','b45d20'),('GREEN','7f9652','253e2e'),('POT','c48153','66382f'),('RAIL','152332','374555'),('STEP','7a8490','272b37'),('RISE','20222c','646875'),('FALL','56cadb','e5ffff'),('OAK','ffda9f','b06b37'),('BOOTH','872c41','431e31')]:
    new(64,64)
    for x in range(0,64,8 if name=='STEP' else 32):
        grad(x,0,8 if name=='STEP' else 32,64,a,b)
        rect(x,0,1,64,ink)
    if name in ('FALL','WOOD','GREEN','OAK','POT'):
        for _ in range(330):
            x,y=R.randrange(64),R.randrange(64)
            rect(x,y,1,R.randrange(2,19) if name=='FALL' else 2,R.choice(['#ffffff69','#34162842']))
    if name=='BOOTH':
        for y in range(0,64,12):
            for x in range(0,64,12):
                line(x,y,x+12,y+12,'#b85452');line(x,y+12,x+12,y,'#b85452');dot(x,y,1,gold)
    if name=='RISE':rect(0,0,64,2,gold)
    if name in ('POT','BRASS','BOOTH'):trim(0)
    if name in ('STEP','RAIL'):rect(0,0,64,2,gold)
    save('WF'+name)
def cases(y,h,style):
    grad(0,y,W,h,'382537','875957')
    for x in range(0,W,32):
        if style=='fashion':
            dot(x+14,y+17,6,'#f1c699')
            c=R.choice([cream,'#a92740','#307e82','#764c8c'])
            d.polygon([(x+5,y+24),(x+23,y+24),(x+28,y+43),(x+23,y+44),(x+20,y+32),(x+26,y+58),(x+4,y+58),(x+9,y+32),(x+2,y+44)],c)
            for dx in [10,18]:rect(x+dx,y+58,4,14,'#e5b387')
        else:
            for j in range(y+6,y+h-10,18):
                for k in range(0,30,6):
                    c=R.choice(['#ee4058','#fbb54a','#3c97b4','#6472d3','#f1dfbd','#994270'])
                    rect(x+k,j,5,15,c);rect(x+k,j+2,5,4,ink);rect(x+k,j+9,3,2,cream)
                rect(x,j+15,32,2,gold)
        rect(x,y,2,h,'#2f1823')
        line(x+2,y+h-5,x+32,y+4,'#ffebce52',4)
        line(x+8,y+h-6,x+38,y+3,'#fff4c938',2)
    trim(y+h-6)
def window(y,title,tone):
    rect(0,y,W,35,tone)
    text(W//2,y+16,title,24,cream,'georgiab',W-10)
    cases(y+35,81,'fashion')
    trim(y)
new(256,272,'#dbb894')
window(14,'B O U T I Q U E','#424758')
window(150,'Collection   98','#663049')
for x in range(0,W,10):rect(x,88,3,29,'#59424a')
trim(86);trim(112);trim(134)
for x in [0,240]:grad(x,0,16,272,'ffe3ac','b7663f')
save('WFPLAZA')
for key,h,kind in [('CASE',64,'stock'),('SHELF',142,'stock'),('BOX',142,'stock'),('DRESS',176,'fashion'),('CRT',78,'screen')]:
    new(128,h,'#68343d')
    if kind=='screen':
        for x in [0,64]:
            rect(x,0,62,51,'#ac9a90');grad(x+5,6,52,36,'0d1358','d74a70')
            for i in range(6):rect(x+5,24+i*3,52,1,pink)
            text(x+30,20,'PLAY',15);dot(x+55,47,2,'#59dc60')
        trim(50)
    else:
        cases(0,h,kind)
        if kind=='fashion':cases(82,89,kind)
        if key=='BOX':rect(0,0,128,17,'#201645');text(64,8,'PC   /   CD-ROM',12)
        if key=='SHELF':rect(0,0,128,17,'#b61634');text(64,8,'HOT TOYS    $9.99',14)
    save('WF'+key)
for n,w,h,s,bg,fg,font in [
 ('SEARS',456,272,'S E A R S','#163f79',cream,'arialbd'),
 ('JCP',456,272,'JCPenney','#931934',cream,'arialbd'),
 ('FIELD',512,216,"Marshall Field’s",'#094333',cream,'georgiai'),
 ('NORD',528,144,'N O R D S T R O M','#291d34',cream,'georgia'),
 ('LORD2',624,176,'Lord & Taylor','#463340',cream,'georgiai')]:
    new(w,h,'#c98763')
    for i in range(0,w,18):grad(i,0,14,h,'f6ddc3','875446')
    rect(0,h-144,w,62,bg);trim(h-144);trim(h-85)
    text(w//2,h-113,s,44,fg,font,w-20)
    cases(h-78,78,'fashion')
    for x in range(0,w,96):rect(x,h-78,8,78,gold)
    save('WF'+n)
for n,w,h,s,bg,fg,font in [
 ('KB',544,130,'K B   TOYS','#ac1029','#fff23e','arialbd'),
 ('EB',628,130,'ELECTRONICS  BOUTIQUE','#201d37','#72eaff','impact'),
 ('TOYS',456,60,'SEARS    /    KB TOYS','#103e58',gold,'impact'),
 ('GAME',456,60,'JCPENNEY    /    EB','#103e58','#81eaff','impact'),
 ('ARCH',416,50,'WOODFIELD   /   1998','#115650',cream,'georgiab'),
 ('LORD',208,48,'Lord & Taylor','#4a2344',cream,'georgiai'),
 ('ENT',208,128,'ENTRANCE   1','#144048',cream,'impact'),
 ('PARK',208,128,'PARKING   >','#5d1632',cream,'impact'),
 ('YELL',128,128,'KB   /   YELLOW','#372740','#ffd014','impact'),
 ('BLUE',128,128,'EB   /   BLUE','#271e30','#5fcbff','impact'),
 ('RED',128,128,'RED   /   EXIT','#3c2538','#ff4531','impact')]:
    new(w,h,bg)
    trim(0);trim(h-7)
    if h==128:
        for i in range(7,h-7,6):rect(0,i,w,1,'#867182')
        for x in [2,w-9]:rect(x,7,7,114,fg)
        rect(10,37,w-20,46,ink)
    if n in ('KB','EB'):
        for x in range(9,w-9,14):
            for y in [14,115]:dot(x,y,3,cream)
    text(w//2,h//2+(20 if n in ('KB','EB') else -2),s,int(h*(.38 if n in ('KB','EB') else .58)),fg,font,w-24)
    save('WF'+n)
new(128,115,'#263d4b')
for r,c in [(51,ink),(49,gold),(46,'#98694d'),(44,'#193047'),(41,'#058099')]:dot(64,56,r,c)
for i in range(12):
    x,y=R.randrange(40,89),R.randrange(30,79)
    d.ellipse((x-6,y-3,x+5,y+3),R.choice([cream,gold,pink]))
    d.polygon([(x-5,y),(x-11,y-4),(x-11,y+4)],gold);dot(x+3,y,1,ink)
save('WFPORT')
for i,letter in enumerate('ABCD'):
    new(160,144)
    for x in range(-66,67,4):
        high=126-abs(x)*1.35+R.randrange(-8,9)
        for a in range(0,100,2):
            u=a/100
            px=80+int(x*u)
            py=137-int(high*(1-(u*1.7-0.7)**2))
            if a<62 or (i+a+x)%8<5:
                dot(px,py,R.choice([1,2]),R.choice(['#78dcff','#b0f8ff','#ffffff','#52afd6']))
    for j in range(170):
        dot(R.randrange(22,138),R.randrange(124,140),2,cream)
    save('WFJT'+letter+'0','sprites')
new(168,176)
for i in range(125):
    x=int(78+6*math.sin(i/46))
    rect(x,49+i,10,1,['#74433b','#976044','#6a3f28','#563321'][i//4%4])
for i in range(29):
    xx=R.randrange(-82,83);yy=R.randrange(-38,53)
    for j in range(36):
        a=j/36
        x=83+xx*a;y=57+yy*a-28*math.sin(math.pi*a)
        line(x,y,x+a*8,y+14*(1-a)+3,['#1b492b','#377737','#72a438','#96bc4d'][i%4],2)
save('WFPMA0','sprites')
new(132,148)
rect(54,99,24,49,'#7b5340');rect(0,1,132,119,gold);rect(3,4,126,113,'#12383f')
text(66,16,'WOODFIELD',19,cream,'georgiab',118)
text(66,31,'SCHAUMBURG   /   1998',10,gold)
for x,y,u,v in [(34,50,34,94),(13,69,97,69),(95,69,110,57),(95,69,114,88)]:line(x,y,u,v,cream,4)
for x,y,s in [(34,48,'SEARS'),(34,95,'JCP'),(14,69,'MF'),(110,56,'L&T'),(110,88,'N')]:
    rect(x-12,y-7,24,14,'#bd5861');text(x,y,s,9)
dot(34,69,4,gold);text(66,109,'CENTER COURT',10)
save('WFDIA0','sprites')
for n,w,h,txt,sz in [('M_NGAME',132,17,'LEVEL SELECT',16),('M_EPISOD',214,22,'CHAPTER 1    /    LEVEL SELECT',18)]:
    new(w,h);text(w//2,h//2-2,txt,sz,gold,'impact',w-4)
    save(n,'graphics')

# Rose Garden Cafe, Higgins Road. All wall art is drawn as game textures.
def rose(x,y):
    for dx in [-9,9]:dot(x+dx,y+4,6,'#437642')
    for dx,dy,r,c in [(-4,0,7,'#8e1037'),(4,2,7,'#b41544'),(0,-4,7,'#e7334a'),(0,1,5,'#ac1533'),(2,-1,3,'#ff785c')]:
        dot(x+dx,y+dy,r,c)
new(320,92,'#f6e0b7')
for i in range(0,92,8):rect(0,i,320,1,'#c9ac89')
rect(0,8,320,72,'#3d302b')
text(160,32,'ROSE GARDEN',34,cream,'georgiab',260)
text(160,65,'C A F E    /    800  E. HIGGINS',17,'#ffb598')
for x in [19,301]:rose(x,35)
trim(0);trim(82)
save('RGNAME')
new(192,188,'#ecdeb9')
for x in range(0,192,8):
    rect(x,0,3,188,'#855340')
for x in [9,96]:
    grad(x,43,85,120,'31506b','ebbd8f')
    for dx in [0,42,82]:rect(x+dx,43,4,120,ink)
    for y in [43,69,160]:rect(x,y,84,4,ink)
    line(x+3,134,x+40,73,'#c5d9e6',3)
    for i in range(22):
        dot(x+R.randrange(0,80),R.randrange(150,176),7,'#3f6331')
text(96,25,'R G',32,'#fff5ab','georgiab')
text(70,94,'OPEN',20,pink)
for x in range(8,188,25):rose(x,161+R.randrange(-4,4))
rect(0,176,192,12,'#834c31')
save('RGWINDOW')
new(192,142,'#fbdfa6')
for x in range(0,192,16):rect(x,0,3,142,'#e0b276')
rect(0,16,192,76,'#412e28')
text(96,30,'ROSE GARDEN',17,gold,'georgiab')
for j,s in enumerate(['OMELETS    /    PANCAKES','GREEK CHICKEN    /    GYROS','SKILLETS    /    COFFEE']):
    text(96,49+j*13,s,11)
trim(92)
for x in range(8,192,24):
    rect(x,103,16,10,cream);dot(x+8,104,6,'#a74b34')
rect(0,112,192,30,'#9b6237');trim(111)
save('RGMENU')
new(384,142,'#573e34')
for i in range(0,384,12):rect(i,0,6,142,'#6e4737')
text(192,32,"I never imagined I’d own",23,'#ffc0cb','georgiai')
text(192,68,'a rose garden',32,'#ff89a8','georgiai')
for x in [40,344]:rose(x,62)
trim(98)
save('RGNEON')
new(128,144)
for i in range(10):
    a=math.pi*i/5
    x,y=64+int(34*math.cos(a)),33+int(19*math.sin(a))
    line(64,32,x,y,'#312620',3);dot(x,y,6,gold);dot(x,y,4,cream)
rect(62,0,4,34,ink);dot(64,33,7,gold)
save('RGLTA0','sprites')
new(64,32)
rect(6,4,18,26,'#583629');rect(8,6,14,22,cream);rose(15,17)
rect(31,17,9,14,'#c22a30');rect(34,11,4,8,'#cf2332');rect(34,8,4,5,cream);rect(31,20,9,6,cream)
rect(45,23,13,8,cream);dot(57,26,4,cream);rect(46,22,11,3,'#633724')
save('RGSTA0','sprites')
new(96,80)
for i in range(32):
    x=R.randint(13,83); y=R.randint(15,65)
    line(x,y,46,75,'#437238',3);dot(x,y,9,'#255333')
for i in range(9):rose(R.randint(18,77),R.randint(15,53))
save('RGRSA0','sprites')
# Additional shop windows for the long wing and the opposite sides of the court.
for key,w,title,bg,fg in [('JUNGLE',500,'RAINFOREST CAFE','#17352a','#ffdb57'),('BKS',348,'Waldenbooks','#4a151d',cream),('RADIO',260,'RadioShack','#81172c',cream),('CD',176,'CD   /   TAPES','#253364','#72ebff')]:
    new(w,144,bg)
    cases(53,91,'stock')
    if key=='JUNGLE':
        grad(0,52,w,92,'162832','145869')
        for i in range(580):
            x,y=R.randrange(w),R.randrange(52,144)
            if x%98<23 or y<68:dot(x,y,R.randint(2,8),R.choice(['#264726','#81a02f','#3d7633','#12301b']))
        for x in range(46,500,98):
            dot(x,102,25,'#402922');dot(x,102,20,'#be853c');dot(x,102,17,'#0d8fa2')
            d.ellipse((x-10,97,x+9,106),gold)
            d.polygon([(x-8,102),(x-14,95),(x-14,108)],pink);dot(x+5,100,1,ink)
    text(w//2,26,title,32,fg,'georgiab',w-12)
    trim(0);trim(46)
    save('WF'+key)
