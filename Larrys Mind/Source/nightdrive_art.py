"""Deterministic roadside props, transparent sprites and finishes for the night drives.
Run from Source to regenerate the NR family. Normal builds use the checked-in PNGs.
"""
from pathlib import Path
from math import sin, cos, pi
import random
from PIL import Image, ImageDraw, ImageFont

rng=random.Random(11320)
folder=Path(__file__).resolve().parent/'indexed'


def new(w,h):
    global pic,pen
    pic=Image.new('RGBA',(w,h))
    pen=ImageDraw.Draw(pic)


def save(name,kind='sprites'):
    pic.save(folder/kind/(name+'.png'),optimize=True)


def rect(x,y,w,h,c):
    pen.rectangle((x,y,x+w-1,y+h-1),c)


def label(x,y,s,n,c):
    f=ImageFont.truetype('impact.ttf',n)
    pen.text((x,y),s,fill=c,font=f,anchor='mm')


def metal(x,y,w,h):
    rect(x,y,w,h,'#141524')
    rect(x+1,y+1,w-2,h-2,'#57616d')
    rect(x+2,y+2,w-4,h-4,'#313749')
    rect(x+2,y+1,w-4,2,'#f9e9bc')
    rect(x+3,y+2,2,h-5,'#babec3')
    if h>8:rect(x+w-5,y+4,1,h-8,'#9e8984')


def post():
    metal(55,75,18,81)
    metal(40,146,48,10)
    metal(35,154,58,6)


# Punch clock on a heavy cast-iron stand. Its yellow dial is visible from both
# ramps, even when the bronze trim is down to a single pixel.
new(128,160)
post()
metal(19,13,90,108)
rect(24,17,80,98,'#b95a14')
rect(26,19,76,91,'#ffb219')
rect(31,4,66,10,'#382523')
rect(40,0,48,11,'#ffebba')
rect(43,2,42,2,'#9e4b31')
rect(43,6,31,2,'#9e4b31')
for r,c in [(34,'#5a361e'),(32,'#efcd71'),(30,'#271820'),(28,'#fff5be')]:
    pen.ellipse((64-r,53-r,64+r,53+r),c)
for i in range(12):
    a=i*pi/6
    pen.line((64+22*cos(a),53+22*sin(a),64+26*cos(a),53+26*sin(a)),'#32151a',2)
pen.line((64,33,64,53,51,46),'#150e25',4)
pen.ellipse((60,49,68,57),'#d03719')
rect(29,89,70,22,'#411c19')
label(64,99,'PUNCH',19,'#ffe89e')
for x in (25,102):
    for y in (20,111):
        rect(x,y,3,3,'#fff')
save('NRPCA0')

# A turned maple pin with a hard enamel coating, two red bands and
# a flattened foot. The long axis rotates in the engine on contact.
new(54,144)
profile=[(0,4),(3,10),(8,14),(16,15),(27,12),(35,9),(46,8),(60,10),
         (74,16),(89,22),(104,25),(118,24),(132,19),(142,16),(143,14)]
for (y0,r0),(y1,r1) in zip(profile,profile[1:]):
    for y in range(y0,y1+1):
        radius=int(r0+(r1-r0)*(y-y0)/(y1-y0))
        for x in range(-radius,radius+1):
            d=x/radius
            f=.6+.36*(1-d*d)**.48-.2*d-.28*(y/144)**10
            stripe=40<=y<=46 or 51<=y<=57
            base=(226,27,30) if stripe else (253,247,225)
            shine=max(0,1-abs(d+.39)*7)*(64 if stripe else 47)
            rgb=[int(max(0,min(255,b*f+shine))) for b in base]
            if x==radius or x==-radius:rgb=[45,27,32]
            pen.point((27+x,y),tuple(rgb))
save('NRPNA0')

# Five roadside signals and two street signs.
for k in range(7):
    new(128,160)
    post()
    neon=('#12f5e1' if k in (1,6) else '#ffa212')
    if k in (4,6):
        metal(0,8,128,82)
        rect(5,13,118,72,'#064043' if k==6 else '#622d21')
        pen.rounded_rectangle((6,14,121,83),4,outline=neon,width=2)
        label(64,33,'HOME' if k==6 else 'BONUS',32,'#fff4d0')
        label(64,65,'AHEAD' if k==6 else 'RIGHT  x2',22,neon)
    elif k in (2,3):
        pen.polygon([(64,3),(124,63),(64,123),(4,63)],'#26202b')
        pen.polygon([(64,8),(119,63),(64,118),(9,63)],neon)
        pen.polygon([((x if k==2 else 128-x),y) for x,y in
                     [(29,63),(61,35),(61,50),(96,50),(96,76),(61,76),(61,91)]],'#2b1826')
    else:
        metal(43,64,42,75)
        for y in (83,99,115):
            rect(47,y,34,8,neon)
        for r,c in [(36,'#171220'),(33,'#96824d'),(31,'#171624'),(27,neon),
                    (21,'#bafeed' if k==1 else '#ffe555'),(14,'#fffce6')]:
            pen.ellipse((64-r,48-r,64+r,48+r),c)
        for y in range(27,70,4):
            pen.line((52,y,76,y),(244,211,160,120))
    save('NRLM'+chr(65+k)+'0')

# Retractable toll arm.
new(384,96)
for x in (5,352):
    metal(x,2,27,94)
    rect(x+5,8,17,18,'#aa180f')
    rect(x+7,10,12,11,'#ff5d24')
metal(0,28,384,36)
rect(4,32,376,26,'#eedec4')
for x in range(6,350,36):
    pen.polygon([(x,57),(x+14,32),(x+32,32),(x+18,57)],'#d32715')
metal(130,12,124,67)
rect(135,17,114,56,'#a92212')
label(192,43,'RAM IT',38,'#fff0ca')
save('NRGTA0')

# The dangling phone is visible when Larry bails out; its metallic ring also
# announces an approaching punch clock.
new(88,68)
metal(6,19,76,44)
rect(8,19,72,42,'#80172b')
rect(11,21,65,35,'#c0191e')
rect(21,24,46,28,'#6a1520')
for x in range(25,65,10):
    for y in (27,36,45):
        rect(x,y,7,5,'#fff1ce')
pen.rounded_rectangle((2,2,85,14),5,'#8c1223')
for x in (2,64):
    pen.rounded_rectangle((x,4,x+21,23),5,'#c42220')
rect(9,4,70,3,'#ff8066')
save('NRTLA0')

new(144,132)
for y in range(130):
    r=round(3+y*.53)
    for x in range(-r,r+1):
        opacity=int((1-abs(x/r)**2)*(75+94*(1-y/130)**3))
        pen.point((72+x,y),(201,222,252,opacity))
pen.ellipse((1,116,142,131),(247,234,203,143))
save('NRBMA0')

# Match the existing points badge footprint. This replaces +200 only when a
# car kill also earns the volcano detour multiplier.
new(344,138)
pen.polygon([(0,7),(312,17),(294,39),(343,38),(281,119),(120,112),(28,134),
             (42,101),(5,106),(33,69)],'#190f23')
pen.polygon([(12,19),(308,23),(290,49),(323,47),(266,110),(40,121),(64,92),
             (23,96),(49,68)],'#932031')
pen.polygon([(12,19),(308,23),(290,49),(30,62)],'#ff970d')
for x,y,s,n,c in [(162,41,'BONUS LANE',56,'#fff4ce'),(157,101,'+400',70,'#ffbc20')]:
    pen.text((x,y),s,anchor='mm',font=ImageFont.truetype('impact.ttf',n),
             fill=c,stroke_width=5,stroke_fill='#1e0c20')
save('NR4X','graphics')

# A wide, low badge leaves the center of the windshield clear. The engine
# pulses its scale on the opening fanfare, then fades it with the final toss.
new(624,88)
pen.polygon([(4,6),(84,17),(80,1),(548,1),(540,17),(618,6),(581,43),(612,76),
             (507,70),(480,85),(105,85),(118,73),(4,84),(44,42)],'#1c0b27')
pen.polygon([(18,14),(113,26),(513,17),(602,13),(566,47),(597,71),(28,77),
             (61,44)],'#fa216a')
pen.polygon([(53,8),(586,8),(540,80),(84,80)],'#fdba15')
pen.polygon([(63,13),(575,13),(538,75),(88,75)],'#942146')
pen.polygon([(67,17),(569,17),(562,29),(80,52)],'#ce3059')
for x in (61,555):
    pen.ellipse((x-25,19,x+25,68),'#ff9106',outline='#391528',width=4)
    pen.ellipse((x-18,24,x+18,62),'#ffca25',outline='#fff8ab',width=3)
    label(x,40,'$',32,'#a44116')
    for u,v in ((x-16,26),(x+16,61)):
        pen.polygon([(u,v-15),(u+3,v-3),(u+10,v),(u+3,v+3),(u,v+15),
                     (u-3,v+3),(u-10,v),(u-3,v-3)],'#fff')
for x,s,c in [(242,'GOLD RUSH!','#fff2b6'),(455,'+1000','#ffcd24')]:
    f=ImageFont.truetype('impact.ttf',62)
    pen.text((x,43),s,anchor='mm',font=f,fill='#f68a12',stroke_width=6,stroke_fill='#2b1026')
    pen.text((x,38),s,anchor='mm',font=f,fill=c,stroke_width=3,stroke_fill='#2b1026')
save('NRRAIN','graphics')

for name in ('NRPIER','NRFIN','NRMAPLE','NRGUT','NRLAVA'):
    new(128,128)
    for y in range(128):
        for x in range(128):
            if name=='NRFIN':
                color=(248,229,193) if (x//32+y//32)%2 else (34,29,39)
            elif name=='NRPIER':
                color=(202,124,20) if (x+y)//24%2 else (48,42,43)
                if 35<=y<122:color=(108,109,117)
            elif name=='NRMAPLE':
                wood=(sin(.5*y)+sin(.34*y+.03*x)+sin(.18*y+.01*x))*8
                color=(216+wood,156+wood,88+wood)
                if y%16==0 or (x+y//16*47)%128==0:color=(135,81,40)
            elif name=='NRGUT':
                d=abs(y-64)
                color=(12+d,10+d,30+d)
            else:
                heat=sin(x*.2)+sin(y*.34)+sin(x*.39+y*.21)
                color=(251,97+heat*55,16+heat*10)
            v=rng.randrange(-10,11)
            pen.point((x,y),tuple(max(0,min(255,int(c+v))) for c in color))
    if name=='NRPIER':
        for x in (5,37,69,101):
            for y in (44,115):
                pen.ellipse((x,y,x+4,y+4),'#383140')
                rect(x+1,y,2,1,'#f6d59a')
    save(name,'textures')
