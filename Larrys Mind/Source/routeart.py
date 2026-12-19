"""Procedural trim, signs and interactive props for the Chapter 1 routes.
Run only when changing the designs. The game builds from checked-in indexed art.
"""
from pathlib import Path
from random import Random
from PIL import Image, ImageDraw, ImageFont

ROOT=Path(__file__).resolve().parent
INK='#0c111b'
GOLD='#ffb938'
WHITE='#fff9d7'
MINT='#60ffe4'

def begin(w,h,paint=INK):
    global image,pen
    image=Image.new('RGBA',(w,h),paint)
    pen=ImageDraw.Draw(image)
def save(name,sprite=False):
    if not sprite:
        rng=Random(918)
        for y in range(image.height):
            for x in range(image.width):
                r,g,b,a=image.getpixel((x,y))
                grain=rng.randrange(-8,9)-(6 if y%2 else 0)
                image.putpixel((x,y),(max(0,min(255,r+grain)),max(0,min(255,g+grain)),max(0,min(255,b+grain)),a))
        image.convert('RGB').quantize(colors=192).save(ROOT/'indexed/textures'/(name+'.png'))
    else:image.save(ROOT/'indexed/sprites'/(name+'.png'))
def lettering(s,x,y,w,size,ink):
    while True:
        f=ImageFont.truetype(str(ROOT/'fonts/Anton-Regular.ttf'),size)
        if pen.textlength(s,font=f)<=w:break
        size-=1
    pen.text((x+1,y+2),s,font=f,fill=INK,anchor='mm')
    pen.text((x,y),s,font=f,fill=ink,anchor='mm')
def panel(w,h,c):
    begin(w,h,'#232736')
    for y in range(0,h,8):
        pen.rectangle((0,y,w,y+6),'#38434c')
        pen.line((0,y,w,y),'#646f76')
    for y in (2,h-7):
        for x in range(-4,w,13):pen.polygon([(x,y+4),(x+4,y),(x+10,y),(x+6,y+4)],c)
    for x in (3,w-6):
        for y in (9,h-12):pen.rectangle((x,y,x+2,y+2),WHITE)
def sign(tex,w,h,s,c=GOLD):
    panel(w,h,c)
    pen.rectangle((6,8,w-7,h-9),INK)
    lettering(s,w//2,h//2-1,w-18,h-21,c)
    save(tex)
sign('LMBOATS',134,42,'BOAT HOUSE')
sign('LMPLANK',112,80,'PIER   02',MINT)
sign('LMRAMP',172,80,'DEPOT   >>')
sign('LMDELIV',124,128,'DELIVERY',MINT)
sign('LMSTAFF',112,100,'STAFF ONLY')
sign('LMARCADE',128,54,'ARCADE','#f778dd')
sign('LMVINYL',128,44,'VINYL','#ff8c98')
sign('LMFOOD',184,48,'FOOD COURT',MINT)
sign('LMREVR',160,64,'REVERSE',GOLD)
sign('LMDRUM',128,64,'FUEL',GOLD)
begin(64,64,'#0e161c')
for y in range(-8,68,8):
    for x in range(-8,68,8):
        pen.line((x,y,x+6,y+6),'#9ca8a7',3);pen.line((x+1,y+6,x+7,y),'#526971',2)
for x in [0,31,61]:pen.rectangle((x,0,x+2,63),'#47515b')
save('LMGRATE')
panel(64,48,WHITE)
pen.rectangle((4,4,59,41),'#849097')
pen.rectangle((8,14,55,38),INK);pen.rectangle((11,17,52,34),'#37414d')
for x in (11,23,35,47):pen.ellipse((x,6,x+5,11),INK,outline=WHITE)
pen.line((13,27,50,27),'#e9753b',2)
save('LMSTOVE')
begin(24,24,'#444350')
for r in range(11,1,-2):pen.ellipse((12-r,12-r,11+r,11+r),'#170f1b','#fc7733')
save('LMCOIL')
for i,c in enumerate(['#fb6fad','#59ebf4','#c4f56c']):
    panel(64,96,c)
    pen.rectangle((3,4,60,91),'#292236',INK,2)
    pen.rectangle((5,6,58,19),INK)
    lettering(['ORBIT','RUSH','BLAST'][i],32,12,50,12,c)
    pen.rounded_rectangle((8,21,55,60),6,INK,c,2)
    rng=Random(61+i)
    for _ in range(32):pen.point((rng.randint(12,51),rng.randint(27,51)),WHITE)
    for x in range(15,49,10):
        pen.rectangle((x,31,x+5,34),c);pen.point((x+2,33),INK)
    pen.polygon([(29,53),(33,45),(37,53)],GOLD)
    pen.line((6,67,58,67),c,3);pen.ellipse((16,61,21,67),'#e43927')
    for x in [38,45,52]:pen.ellipse((x,62,x+3,65),GOLD)
    pen.rectangle((24,73,40,85),INK);pen.line((27,79,37,79),'#ff6923',2)
    save('LMGAME'+str(i))
begin(64,96,'#132539')
for y in range(96):
    for x in range(64):
        t=(x+y//2)%64;v=94+int((96-y)*.5)+(38 if t<6 or 10<=t<12 else 0)
        pen.point((x,y),(v-49,v,v+44))
pen.rectangle((0,0,63,95),outline='#ded6b5',width=3)
pen.rectangle((3,3,60,92),outline='#293646',width=2)
save('LMMIRROR')
for a,c in [('A','#ff361f'),('B','#00f7ba'),('C','#ffe34b')]:
    begin(22,44,(0,0,0,0))
    pen.rectangle((8,16,13,43),'#313643',INK)
    pen.rectangle((10,21,11,41),'#9eafae');pen.rounded_rectangle((1,1,20,23),4,INK,'#9ba7a1')
    for r in range(8,0,-1):pen.ellipse((11-r,12-r,11+r,12+r),c if r>3 else WHITE)
    pen.line((5,8,16,8),WHITE);save('LMLP'+a+'0',True)
begin(54,30,(0,0,0,0))
pen.polygon([(1,28),(2,22),(30,2),(50,2),(52,28)],GOLD,INK,2)
for x in [8,23,38]:pen.polygon([(x,27),(x+6,17),(x+12,17),(x+6,27)],INK)
pen.rectangle((31,5,48,13),INK)
pen.line((34,9,45,9),'#ff4226',3)
save('LMCHA0',True)
begin(128,112,'#578b9e')
for x in range(-128,180,59):
    for j in (0,5,8):
        pen.line((x+j,111,x+j+62,0),'#d2fbff',3 if j==0 else 1)
pen.rectangle((0,0,127,111),outline='#163147',width=4)
pen.rectangle((4,4,123,107),outline='#cff9ff',width=2)
pen.line((64,0,64,112),'#1f3440',3)
pen.line((65,0,65,112),'#ecf9fa',1)
save('LMGLAZE')
