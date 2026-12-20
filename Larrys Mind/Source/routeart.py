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
def grove_materials():
    # The cove lift has a 128-wide end and 234-wide returns. Recess the
    # seasoned planks behind forged straps, with through bolts at each join.
    import math
    rng=Random(421)
    def bolt(x,y):
        pen.ellipse((x-3,y-2,x+3,y+4),'#190f0e')
        pen.ellipse((x-2,y-2,x+2,y+2),'#695340')
        pen.line((x-1,y-2,x+1,y-2),'#f8d299')
        pen.point((x-2,y-1),'#fff7d4')
    begin(128,108)
    for row in range(6):
        y=row*18
        base=rng.randrange(102,147)
        for j in range(17):
            for x in range(128):
                grain=j+1.5*math.sin(x*.098)+2*math.sin(.049*x+j*.19)
                v=base+11*math.sin(grain*2)+7*math.sin(grain*4.6)+rng.randrange(-9,10)
                v=int(v*(1.43 if j==0 else .48 if j==16 else 1-j*.012))
                image.putpixel((x,y+j),(v,int(v*.59),int(v*.34),255))
        for _ in range(8):
            x=rng.randrange(128);j=y+rng.randrange(3,15)
            pen.line((x,j,x+rng.randint(2,24),j-1),'#503023')
        x=rng.randrange(26,98)
        pen.ellipse((x-6,y+6,x+6,y+11),outline='#653720')
        pen.ellipse((x-3,y+7,x+3,y+9),'#412415')
    for x in (12,116):
        for dx,color in enumerate(['#1a1212','#b59b79','#665345','#423b36','#323030','#20212a','#161821']):
            pen.rectangle((x-8+dx,0,x+8-dx,107),color)
        for y in range(9,108,18):bolt(x,y)
    save('LMPLANK')
    # Repeating steel girder beneath the freight span. No wrapping text.
    begin(96,72,'#202532')
    for y in (0,59):
        for j,c in enumerate(['#f5bf61','#b76b21','#77431d','#4a2a18','#100f15']):
            pen.rectangle((0,y+j,95,y+12-j),c)
        for x in range(-12,96,24):pen.polygon([(x,y+10),(x+7,y+2),(x+18,y+2),(x+11,y+10)],'#e79d34')
    for pts in [(0,55,48,16),(48,16,96,55),(0,15,0,58),(96,15,96,58)]:
        for width,c in [(13,'#0d0f17'),(10,'#978777'),(8,'#4a4950'),(4,'#272732')]:pen.line(pts,c,width)
    for x,y in [(7,51),(48,17),(89,51)]:bolt(x,y)
    save('LMRAMP')
    # Adapt the village monument for a long lintel using our own elk sprite.
    begin(224,48,'#17151a')
    for y in range(3,45):
        v=60-y//2
        pen.line((3,y,220,y),(v,v-4,v-3))
    pen.rectangle((3,3,220,44),outline='#cbb898')
    pen.line((0,0,223,0),'#877468')
    pen.line((4,43,219,43),'#897760')
    elk=Image.open(ROOT/'indexed/sprites/LMILA0.png').convert('RGBA').transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    mask=elk.getchannel('A').resize((37,38),Image.Resampling.LANCZOS)
    image.paste('#161015',(12,6,49,44),mask)
    image.paste('#edbf73',(11,5,48,43),mask)
    for title,y,size in [('ELK GROVE VILLAGE',15,15),('BUSINESS PARK',33,16)]:
        font=ImageFont.truetype('arialbd.ttf',size)
        pen.text((134,y+2),title,font=font,anchor='mm',fill='#141017')
        pen.text((133,y),title,font=font,anchor='mm',fill='#fff7df')
    save('ILPORT')

grove_materials()
if __name__=='__main__' and '--grove' in __import__('sys').argv:
    raise SystemExit
# The delivery door, range, chock, ride controls and Woodfield arcade are
# authored indexed artwork. The older arcade signs below belong to later maps.
sign('LMBOATS',134,42,'BOAT HOUSE')
sign('LMARCADE',128,54,'ARCADE','#f778dd')
sign('LMVINYL',128,44,'VINYL','#ff8c98')
begin(64,64,'#0e161c')
for y in range(-8,68,8):
    for x in range(-8,68,8):
        pen.line((x,y,x+6,y+6),'#9ca8a7',3);pen.line((x+1,y+6,x+7,y),'#526971',2)
for x in [0,31,61]:pen.rectangle((x,0,x+2,63),'#47515b')
save('LMGRATE')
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
begin(128,112,'#578b9e')
for x in range(-128,180,59):
    for j in (0,5,8):
        pen.line((x+j,111,x+j+62,0),'#d2fbff',3 if j==0 else 1)
pen.rectangle((0,0,127,111),outline='#163147',width=4)
pen.rectangle((4,4,123,107),outline='#cff9ff',width=2)
pen.line((64,0,64,112),'#1f3440',3)
pen.line((65,0,65,112),'#ecf9fa',1)
save('LMGLAZE')
