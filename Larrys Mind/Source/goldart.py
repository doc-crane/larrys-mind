"""Art for the level expansions and the gold rooms: coin walls and floor, the
tossed coins, coin piles, the lever switch, shutters, rail yard
ground, concrete, wayfinding signs and the hint panels that give away each
hidden door. Writes straight into indexed/. Run with python -I goldart.py.
Dancers are imported separately by import_dancers.cjs.
"""
from pathlib import Path
import math,os,random
from PIL import Image,ImageDraw,ImageFilter,ImageChops
os.chdir(Path(__file__).parent)
R=random.Random(77)
OUT=Path('indexed')
INK=(29,18,32,255)

def hexc(s,a=255):
    s=s.lstrip('#');return tuple(int(s[i:i+2],16) for i in (0,2,4))+(a,)

def save_texture(im,name,colors=96):
    rgb=Image.new('RGB',im.size,im.getpixel((0,0))[:3])
    rgb.paste(im,mask=im.getchannel('A'))
    rgb.quantize(colors,dither=Image.Dither.NONE).save(OUT/'textures'/(name+'.png'))

def save_sprite(im,name,colors=96):
    # Index 255 is transparent, the rest is the sprite's own palette.
    alpha=im.getchannel('A').point(lambda v:255 if v>=128 else 0)
    rgb=Image.new('RGB',im.size,(0,0,0));rgb.paste(im,mask=alpha)
    q=rgb.quantize(colors,dither=Image.Dither.NONE)
    pal=(q.getpalette()+[0]*768)[:colors*3]+[255,0,255]*(256-colors)
    q.putpalette(pal)
    px=q.load();a=alpha.load()
    for y in range(im.height):
        for x in range(im.width):
            if not a[x,y]:px[x,y]=255
    q.save(OUT/'sprites'/(name+'.png'),transparency=255)

def outline(im,color=INK):
    a=im.getchannel('A').point(lambda v:255 if v>=128 else 0)
    ring=ImageChops.subtract(a.filter(ImageFilter.MaxFilter(3)),a)
    base=Image.new('RGBA',im.size,color);base.putalpha(ring)
    out=Image.new('RGBA',im.size,(0,0,0,0))
    solid=im.copy();solid.putalpha(a)
    out.alpha_composite(base);out.alpha_composite(solid)
    return out

# ---------------------------------------------------------------- surfaces
def coin(d,x,y,r,tilt=0.62,rim=(122,64,16),face=(236,178,52),hi=(255,240,160)):
    d.ellipse((x-r,y-r*tilt,x+r,y+r*tilt),fill=rim)
    d.ellipse((x-r+1,y-r*tilt,x+r-1,y+r*tilt-1.4),fill=face)
    d.ellipse((x-r*.55,y-r*tilt*.75,x+r*.35,y+r*tilt*.1),fill=(255,214,94))
    d.point((x-r*.35,y-r*tilt*.5),fill=hi)

def coin_floor():
    im=Image.new('RGBA',(128,128),(138,82,22,255));d=ImageDraw.Draw(im)
    for _ in range(520):
        x,y,r=R.uniform(0,128),R.uniform(0,128),R.choice([4,4.5,5,5.5,6])
        shade=R.uniform(.8,1.08)
        face=tuple(min(255,int(c*shade)) for c in (236,178,52))
        for ox in (-128,0,128):
            for oy in (-128,0,128):
                coin(d,x+ox,y+oy,r,R.uniform(.45,.9),face=face)
    for _ in range(40):
        x,y=R.randrange(128),R.randrange(128)
        d.point((x,y),fill=(255,255,220))
    return im

def gold_wall():
    im=Image.new('RGBA',(128,128),(52,24,10,255));d=ImageDraw.Draw(im)
    for row in range(8):
        y=row*16;off=0 if row%2 else 16
        for x in range(-32+off,128,32):
            d.polygon([(x+2,y+14),(x+30,y+14),(x+27,y+3),(x+5,y+3)],fill=(150,88,20))
            d.polygon([(x+5,y+3),(x+27,y+3),(x+25,y+6),(x+7,y+6)],fill=(255,232,140))
            d.rectangle((x+6,y+7,x+26,y+12),fill=(226,160,40))
            d.line((x+8,y+8,x+22,y+8),fill=(255,214,94))
            d.line((x+2,y+14,x+30,y+14),fill=(96,50,12))
    for x in (0,):
        pass
    # Top and bottom trims so stacked courses read as a vault wall.
    for y,c in [(0,(255,236,150)),(1,(200,130,30)),(126,(120,60,14)),(127,(60,26,10))]:
        d.line((0,y,127,y),fill=c)
    return im

def velvet():
    im=Image.new('RGBA',(64,64),(92,10,28,255));d=ImageDraw.Draw(im)
    for y in range(64):
        v=int(18*math.sin(y/64*math.pi*4))
        d.line((0,y,63,y),fill=(110+v,14,34+v//2))
    for x,y in [(0,0),(32,32),(0,64),(64,0),(64,64),(32,-32+64)]:
        d.ellipse((x-3,y-3,x+3,y+3),fill=(190,120,30));d.ellipse((x-2,y-2,x+1,y+1),fill=(255,224,120))
    for i in range(0,64,32):
        d.line((i,0,i+32,32),fill=(70,6,20));d.line((i+32,32,i,64),fill=(70,6,20))
    return im

def switch(on):
    im=Image.new('RGBA',(64,128),(78,84,94,255));d=ImageDraw.Draw(im)
    for y in range(128):d.line((0,y,63,y),fill=(70+y//8,76+y//8,88+y//8))
    d.rectangle((0,0,63,3),fill=(40,44,52));d.rectangle((0,124,63,127),fill=(40,44,52))
    for x,y in [(5,8),(58,8),(5,118),(58,118)]:
        d.ellipse((x-2,y-2,x+2,y+2),fill=(40,44,52));d.point((x-1,y-1),fill=(190,196,206))
    # Hazard plate and lever housing.
    for i in range(-2,12):
        d.polygon([(i*8,24),(i*8+4,24),(i*8-4,32),(i*8-8,32)],fill=(240,190,30))
    d.rectangle((0,24,63,32),outline=(30,30,30))
    d.rectangle((14,44,50,104),fill=(34,36,44));d.rectangle((16,46,48,102),fill=(56,60,70))
    d.rectangle((29,52,35,96),fill=(20,20,24))
    knob=(16,200,60) if on else (220,40,30)
    y=86 if on else 58
    d.rectangle((27,min(74,y),37,max(74,y)),fill=(150,156,166))
    d.ellipse((24,y-7,40,y+7),fill=knob);d.ellipse((27,y-5,33,y-1),fill=(255,255,255))
    d.rectangle((20,110,44,116),fill=(16,200,60) if on else (90,20,18))
    return im

def shutter():
    rr=random.Random(51)
    im=Image.new('RGBA',(128,128),(90,96,104,255));px=im.load()
    # Rib profiles are rendered per pixel, so the shutter reads as corrugated
    # steel rather than repeated flat stripes. Dirt is heavier at the foot.
    shades=(44,119,151,124,100,79,54,32)
    for y in range(104):
        for x in range(128):
            v=shades[y%8]+round(10*math.sin(x*math.tau/128))-y//13+rr.randint(-6,6)
            px[x,y]=(max(0,v),max(0,v+3),max(0,v+8),255)
    d=ImageDraw.Draw(im)
    for x in (3,124):
        d.rectangle((x,0,x+2,103),fill=(49,50,55));d.line((x+1,0,x+1,103),fill=(130,134,139))
    for i in range(-2,20):
        d.polygon([(i*16,104),(i*16+8,104),(i*16-4,124),(i*16-12,124)],fill=(240,190,30))
    d.rectangle((0,104,127,124),outline=(24,24,28));d.rectangle((0,125,127,127),fill=(24,24,28))
    for x in (8,120):
        for y in range(4,100,16):
            d.ellipse((x-1,y-1,x+1,y+1),fill=(42,43,47));d.point((x-1,y-1),fill=(206,208,211))
    for _ in range(180):
        x,y=rr.randrange(128),rr.randrange(108,124)
        if rr.random()<.55:d.point((x,y),fill=(99,79,40))
    return im

def gravel(rails):
    rr=random.Random(11 if rails else 12)
    im=Image.new('RGBA',(64,64),(104,96,88,255));d=ImageDraw.Draw(im)
    for _ in range(900):
        x,y=rr.randrange(64),rr.randrange(64);v=rr.randint(-34,30)
        d.point((x,y),fill=(104+v,96+v,88+v))
    for _ in range(60):
        x,y=rr.randrange(64),rr.randrange(64);d.rectangle((x,y,x+1,y+1),fill=(150,140,128))
    if rails:
        # Ties run across the track; the two rails run along map x.
        for x in range(4,64,16):
            d.rectangle((x,6,x+9,57),fill=(86,58,38));d.line((x,6,x,57),fill=(120,84,56));d.line((x+9,6,x+9,57),fill=(52,34,24))
        for y in (16,44):
            d.rectangle((0,y-2,63,y+2),fill=(70,66,64));d.line((0,y-2,63,y-2),fill=(200,200,196));d.line((0,y+2,63,y+2),fill=(30,28,28))
    return im

def concrete():
    """Seamless, pitted parking-deck concrete with aggregate and formwork."""
    rr=random.Random(13)
    im=Image.new('RGBA',(64,64));px=im.load()
    # Tileable bands and low-frequency mottling; coarse aggregate carries the
    # same warm-grey palette as the previous slab for reliable secret hints.
    for y in range(64):
        for x in range(64):
            cloud=7*math.sin(x*math.tau/64+y*math.tau/64)+5*math.sin((x*2-y*3)*math.tau/64)
            v=round(123+cloud+rr.randrange(-10,11))
            px[x,y]=(v+3,v+1,v-5,255)
    d=ImageDraw.Draw(im)
    for _ in range(125):
        x,y=rr.randrange(64),rr.randrange(64)
        v=rr.randint(74,114)
        d.point((x,y),fill=(v,v-2,v-6))
        d.point(((x+1)%64,(y+1)%64),fill=(155,151,139))
    for x in (14,46):
        for y in (15,47):
            d.ellipse((x-2,y-2,x+2,y+2),fill=(80,78,74))
            d.line((x-1,y+2,x+1,y+2),fill=(151,147,139))
    d.line([(6,28),(9,32),(8,37),(11,40)],fill=(81,79,73))
    d.line([(7,28),(10,32),(9,37)],fill=(150,146,137))
    d.line((0,0,63,0),fill=(148,145,137));d.line((0,63,63,63),fill=(76,73,69))
    d.line((0,1,0,62),fill=(139,135,128));d.line((63,1,63,62),fill=(94,91,85))
    return im

def hint(base,name,seed):
    """Copy a wall texture and lace a few gold seams through it."""
    src=Image.open(OUT/'textures'/(base+'.png')).convert('RGBA')
    d=ImageDraw.Draw(src);rr=random.Random(seed)
    w,h=src.size
    for k in range(5):
        x,y=rr.uniform(w*.15,w*.85),rr.uniform(h*.05,h*.6)
        pts=[(x,y)]
        for _ in range(7):
            x+=rr.uniform(-w*.06,w*.06);y+=rr.uniform(h*.02,h*.07);pts.append((x,y))
        d.line(pts,fill=(120,70,10),width=4)
        d.line(pts,fill=(255,206,70),width=2)
        for p in pts[1::2]:d.point(p,fill=(255,255,210))
    save_texture(src,name)

S=4

def spin_coins():
    for k,w in enumerate([1.0,.62,.18,.62]):
        im=Image.new('RGBA',(14*S,14*S),(0,0,0,0));d=ImageDraw.Draw(im)
        r=5.5*S;cx=cy=7*S
        d.ellipse((cx-r*w-.6*S,cy-r,cx+r*w+.6*S,cy+r),fill=(120,62,14))
        if w>.3:
            d.ellipse((cx-r*w+.4*S,cy-r+.6*S,cx+r*w-.6*S,cy+r-.8*S),fill=(244,186,56))
            d.ellipse((cx-r*w*.6,cy-r*.6,cx+r*w*.2,cy),fill=(255,236,150))
        else:
            d.rectangle((cx-.8*S,cy-r+.5*S,cx+.4*S,cy+r-.5*S),fill=(255,214,94))
        save_sprite(outline(im.resize((14,14),Image.LANCZOS)),'LMCN'+'ABCD'[k]+'0',32)

def coin_pile():
    im=Image.new('RGBA',(48*S,28*S),(0,0,0,0));d=ImageDraw.Draw(im)
    rr=random.Random(5)
    for i in range(70):
        t=i/70
        x=min(40,max(8,rr.gauss(24,7.5)))*S;base=26*S
        hgt=max(0,(1-((x/S-24)/18)**2))*16*S
        y=base-rr.uniform(0,hgt)*(.4+.6*t)
        coin(d,x,y,rr.choice([2.6,3,3.4])*S,rr.uniform(.45,.75))
    save_sprite(outline(im.resize((48,28),Image.LANCZOS)),'LMGPA0',48)

def pass_door(name,text,accent,width=128):
    tile=shutter();im=Image.new('RGBA',(width,128))
    for x in range(0,width,128):im.paste(tile,(x,0))
    band=Image.new('RGBA',(width,48),(0,0,0,0))
    header('_tmp',text,accent,band)
    im.alpha_composite(band,(0,36))
    save_texture(im,name,64)

def ruby_wall():
    im=gold_wall();d=ImageDraw.Draw(im)
    d.rectangle((40,40,88,88),fill=(80,40,8));d.rectangle((44,44,84,84),fill=(200,140,40))
    d.polygon([(64,48),(80,64),(64,80),(48,64)],fill=(120,0,20))
    d.polygon([(64,50),(77,64),(64,64),(51,64)],fill=(230,30,60))
    d.polygon([(60,55),(64,52),(66,58)],fill=(255,190,200))
    return im

def doom_hint(base,name):
    """Doom's tell: one panel a shade off from the wall around it, with a scuff."""
    src=Image.open(OUT/'textures'/(base+'.png')).convert('RGBA')
    w,h=src.size
    lift=Image.new('RGBA',src.size,(255,255,255,0));ld=ImageDraw.Draw(lift)
    ld.rectangle((w//8,h//8,w-w//8,h-h//8),fill=(255,248,220,34))
    src.alpha_composite(lift);d=ImageDraw.Draw(src)
    d.rectangle((w//8,h//8,w-w//8,h-h//8),outline=(30,24,20))
    for k in range(4):d.line((w*.3+k*3,h*.62,w*.55+k*3,h*.7),fill=(40,32,28))
    save_texture(src,name)

def lift_face():
    im=Image.new('RGBA',(64,128),(54,58,66,255));d=ImageDraw.Draw(im)
    for y in range(0,128,4):d.line((0,y,63,y),fill=(62+(y%8),66,74))
    for y in range(12,120,28):
        d.polygon([(10,y+14),(32,y),(54,y+14),(54,y+22),(32,y+8),(10,y+22)],fill=(240,190,30))
    d.rectangle((0,0,63,3),fill=(240,190,30));d.rectangle((0,124,63,127),fill=(240,190,30))
    return im

def banner():
    """Pink neon sign for the VIP room: WE LOVE YOU JEFF between two hearts."""
    for k,glow in enumerate([(255,90,180),(255,170,220)]):
        im=Image.new('RGBA',(380,70),(0,0,0,0))
        band=Image.new('RGBA',(320,48),(0,0,0,0))
        header('_tmp','WE LOVE YOU JEFF','ff5ab4' if k==0 else 'ffaadc',band)
        im.paste(band,(30,11))
        d=ImageDraw.Draw(im)
        for hx in (16,364):
            d.ellipse((hx-12,22,hx,34),fill=glow);d.ellipse((hx,22,hx+12,34),fill=glow)
            d.polygon([(hx-12,30),(hx+12,30),(hx,48)],fill=glow)
        d.rectangle((0,0,379,69),outline=glow,width=3)
        save_sprite(im,'LMJF'+'AB'[k]+'0',64)

def fireworks():
    """Rotary Fest bursts. The big one draws exactly what Jeff asked for."""
    rr=random.Random(21)
    shape=[]
    for t in range(40):  # shaft
        y=-60+t*2.6;shape+=[(-11,y),(11,y)]
    for t in range(26):  # rounded tip
        a=math.pi*t/25;shape.append((-12*math.cos(a)*1.05,-60-12*math.sin(a)*1.15))
    for cx in (-17,17):  # the pair
        for t in range(22):
            a=2*math.pi*t/22;shape.append((cx+15*math.cos(a),48+13*math.sin(a)))
    shape+=[(0,-74+t*2) for t in range(4)]
    for i in range(8):
        im=Image.new('RGBA',(224,328),(0,0,0,0));d=ImageDraw.Draw(im)
        t=(i+1)/8;grow=min(1,t*1.6);fade=1 if t<.75 else (1-t)/.25+.15
        cx,cy=112,150
        for (x,y) in shape:
            px,py=cx+x*grow*1.25,cy+y*grow*1.25+t*t*10
            for tr in range(3):
                q=1-tr*.3;c=(int(255*fade),int((200-tr*40)*fade),int((120+tr*40)*fade))
                d.ellipse((px-2*q-x*grow*.06*tr,py-2*q-y*grow*.06*tr,px+2*q-x*grow*.06*tr,py+2*q-y*grow*.06*tr),fill=c+(255,))
        for k in range(30):
            a=rr.uniform(0,2*math.pi);r=rr.uniform(10,80)*grow
            x,y=cx-60+math.cos(a)*r*.6,cy+110+math.sin(a)*r*.6
            d.point((x,y),fill=(int(120*fade),int(220*fade),255,255))
        save_sprite(im,'RFFX'+'ABCDEFGH'[i]+'0',64)

def header(name,text,accent,into=None):
    """Wayfinding band in the Art.ps1 style, lettered with the game's own big font."""
    glyphs={}
    for ch in set(text):
        if ch!=' ':glyphs[ch]=Image.open(OUT/'fonts'/'bigupper'/('%04X.png'%ord(ch))).convert('RGBA')
    tw=sum(glyphs[c].width*2+2 if c!=' ' else 12 for c in text)
    w=into.width if into else max(128,(tw+40+7)//8*8)
    im=Image.new('RGBA',(w,48),(8,8,10,255));d=ImageDraw.Draw(im)
    ac=hexc(accent)
    for y in (0,42):
        d.rectangle((0,y+1,w,y+4),fill=ac)
        for x in range(2,w,8):d.rectangle((x,y+2,x+3,y+3),fill=(8,8,10))
    x=(w-tw)//2
    for c in text:
        if c==' ':x+=12;continue
        g=glyphs[c];big=g.resize((g.width*2,g.height*2),Image.NEAREST)
        lum=big.convert('L');a=big.getchannel('A')
        tint=Image.merge('RGBA',[lum.point(lambda v,k=k:min(255,int(v/255*ac[k]*1.15))) for k in range(3)]+[a])
        shadow=Image.new('RGBA',big.size,(0,0,0,255));shadow.putalpha(a)
        im.alpha_composite(shadow,(x+2,10+2));im.alpha_composite(tint,(x,10))
        x+=big.width+2
    if into:into.paste(im);return
    save_texture(im,name,48)

def main():
    for name,text,accent in [('LMPUMP','PUMP STATION','f8c84a'),('LMRAIL','RAIL YARD','8fd0f0'),
                             ('LMDECK','PARKING DECK','f0c060'),('LMPOOL','LIONS POOL','7fe0e0')]:
        header(name,text,accent)
    save_texture(coin_floor(),'LMGOLDF')
    save_texture(gold_wall(),'LMGOLDW')
    save_texture(velvet(),'LMVELV',48)
    save_texture(shutter(),'LMSHUT',96)
    pass_door('LMYPASS','YELLOW PASS','f8d040',448)
    pass_door('LMBPASS','BLUE','80b0ff',136)
    header('LMSIGNL','SIGNALS','8fd0f0')
    save_texture(ruby_wall(),'LMGOLDX')
    save_texture(lift_face(),'LMLIFTF',48)
    for base,name in [('RMPIPE','LMHS1'),('ILBRICK','LMHS2')]:doom_hint(base,name)
    banner();fireworks()
    save_texture(gravel(False),'LMGRAVL',48)
    save_texture(concrete(),'LMCONC',96)
    doom_hint('LMCONC','LMHS3')
    save_texture(gravel(True),'LMRAILS',48)
    save_texture(switch(False),'LMSW1',48)
    save_texture(switch(True),'LMSW2',48)
    for base,name,seed in [('RMROCK','LMHNT1',1),('ILCARGO','LMHNT2',2),('LMCONC','LMHNT3',3),('RFSTRP','LMHNT4',4)]:
        hint(base,name,seed)
    spin_coins();coin_pile()
    print('gold art written')

if __name__=='__main__':main()
