"""Art for the level expansions and the gold rooms: coin walls and floor, the
dancers, tossed coins, coin piles, the lever switch, shutters, rail yard
ground, concrete, wayfinding signs and the hint panels that give away each
hidden door. Writes straight into indexed/. Run with python -I goldart.py.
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
    pal=q.getpalette()[:colors*3]+[255,0,255]*(256-colors)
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
    im=Image.new('RGBA',(128,128),(90,96,104,255));d=ImageDraw.Draw(im)
    for y in range(0,104,8):
        d.rectangle((0,y,127,y+7),fill=(112,118,126));d.line((0,y,127,y),fill=(150,156,164))
        d.line((0,y+6,127,y+6),fill=(58,62,70));d.line((0,y+7,127,y+7),fill=(36,38,44))
    for i in range(-2,20):
        d.polygon([(i*16,104),(i*16+8,104),(i*16-4,124),(i*16-12,124)],fill=(240,190,30))
    d.rectangle((0,104,127,124),outline=(24,24,28));d.rectangle((0,125,127,127),fill=(24,24,28))
    for x in (8,120):
        for y in range(4,100,16):d.point((x,y),fill=(200,204,210))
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
    rr=random.Random(13)
    im=Image.new('RGBA',(64,64),(128,126,120,255));d=ImageDraw.Draw(im)
    for _ in range(700):
        x,y=rr.randrange(64),rr.randrange(64);v=rr.randint(-18,14)
        d.point((x,y),fill=(128+v,126+v,120+v))
    for _ in range(5):
        x=rr.randrange(64)
        for y in range(rr.randrange(20),64):
            if rr.random()<.7:d.point((x+rr.randint(-1,1),y),fill=(96,92,86))
    d.line((0,63,63,63),fill=(84,82,78));d.line((63,0,63,63),fill=(96,94,90))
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

# ---------------------------------------------------------------- figures
S=4
def capsule(d,a,b,ra,rb,fill):
    (x1,y1),(x2,y2)=a,b
    dx,dy=x2-x1,y2-y1;L=math.hypot(dx,dy) or 1
    nx,ny=-dy/L,dx/L
    d.polygon([(x1+nx*ra,y1+ny*ra),(x2+nx*rb,y2+ny*rb),(x2-nx*rb,y2-ny*rb),(x1-nx*ra,y1-ny*ra)],fill=fill)
    d.ellipse((x1-ra,y1-ra,x1+ra,y1+ra),fill=fill);d.ellipse((x2-rb,y2-rb,x2+rb,y2+rb),fill=fill)

def shaded_limb(d,a,b,ra,rb,pal):
    sh,base,hi=pal
    capsule(d,a,b,ra,rb,sh)
    o=-0.9*S
    capsule(d,(a[0]+o,a[1]+o*.5),(b[0]+o,b[1]+o*.5),ra*.72,rb*.72,base)
    o=-1.6*S
    capsule(d,(a[0]+o,a[1]+o*.4),(b[0]+o,b[1]+o*.4),ra*.25,rb*.25,hi)

def poly_shaded(d,pts,pal):
    sh,base,hi=pal
    d.polygon(pts,fill=sh)
    cx=sum(p[0] for p in pts)/len(pts);cy=sum(p[1] for p in pts)/len(pts)
    d.polygon([(cx+(x-cx)*.84-1.2*S,cy+(y-cy)*.9-.6*S) for x,y in pts],fill=base)
    d.polygon([(cx+(x-cx)*.34-2.6*S,cy+(y-cy)*.7-.8*S) for x,y in pts],fill=hi)

def dancer(pose,look):
    skin=[hexc(c) for c in look['skin']]
    suit=[hexc(c) for c in look['suit']]
    hair=[hexc(c) for c in look['hair']]
    im=Image.new('RGBA',(144*S,144*S),(0,0,0,0));d=ImageDraw.Draw(im)
    P=lambda p:(p[0]*S,p[1]*S)
    j={k:P(v) for k,v in pose.items() if isinstance(v,tuple)}
    sway=pose['sway']
    # Hair falls behind the shoulders.
    hx,hy=j['head']
    d.polygon([(hx-9*S,hy-4*S),(hx+9*S,hy-4*S),(hx+12*S+sway*S,hy+24*S),(hx+2*S,hy+28*S),(hx-11*S+sway*S,hy+25*S)],fill=hair[0])
    d.polygon([(hx-6*S,hy-2*S),(hx+6*S,hy-2*S),(hx+7*S+sway*S,hy+19*S),(hx-6*S+sway*S,hy+20*S)],fill=hair[1])
    # Far limbs first.
    for side in ('r','l'):
        if pose['back']==side:
            shaded_limb(d,j['sh'+side],j['el'+side],4.1*S,3.4*S,skin)
            shaded_limb(d,j['el'+side],j['ha'+side],3.4*S,2.5*S,skin)
    back_leg='l' if pose['back']=='l' else 'r'
    front_leg='r' if back_leg=='l' else 'l'
    for side in (back_leg,front_leg):
        shaded_limb(d,j['hp'+side],j['kn'+side],7.0*S,4.6*S,skin)
        shaded_limb(d,j['kn'+side],j['an'+side],4.6*S,2.8*S,skin)
    # Torso with an hourglass silhouette.
    shl,shr,hpl,hpr=j['shl'],j['shr'],j['hpl'],j['hpr']
    wx=(hpl[0]+hpr[0]+shl[0]+shr[0])/4+sway*S*.4;wy=(shl[1]+hpl[1])/2+4*S
    torso=[(shl[0]-1*S,shl[1]),(shr[0]+1*S,shr[1]),(wx+8.5*S,wy),(hpr[0]+5*S,hpr[1]),(hpr[0]+3*S,hpr[1]+7*S),
           (hpl[0]-3*S,hpl[1]+7*S),(hpl[0]-5*S,hpl[1]),(wx-8.5*S,wy)]
    poly_shaded(d,torso,skin)
    for side in ('l','r'):
        ax,ay=j['an'+side]
        d.polygon([(ax-3*S,ay-1*S),(ax+3*S,ay-1*S),(ax+4*S,ay+4*S),(ax-2*S,ay+5*S)],fill=suit[0])
        d.line((ax-2*S,ay+4*S,ax-2*S,ay+7*S),fill=suit[0],width=S)
    # Swimsuit: bottom then top, with string ties.
    cx=(hpl[0]+hpr[0])/2
    bottom=[(hpl[0]-4.5*S,hpl[1]),(hpr[0]+4.5*S,hpr[1]),(cx+3.5*S,hpl[1]+9*S),(cx-3.5*S,hpl[1]+9*S)]
    poly_shaded(d,bottom,suit)
    by=(shl[1]+shr[1])/2+7*S;bx=(shl[0]+shr[0])/2+sway*S*.15
    for dx in (-4.8,4.8):
        c=bx+dx*S;tip=c-(1.2 if dx<0 else -1.2)*S
        poly_shaded(d,[(c-4.6*S,by+3*S),(c+4.6*S,by+3*S),(c+3.4*S,by-1.5*S),(tip,by-4.4*S),(c-3.4*S,by-1.5*S)],suit)
    d.line((bx-9*S,by+2.6*S,bx+9*S,by+2.6*S),fill=suit[0],width=S)
    d.line((bx-8*S,by-1*S,shl[0],shl[1]+1*S),fill=suit[0],width=S)
    d.line((bx+8*S,by-1*S,shr[0],shr[1]+1*S),fill=suit[0],width=S)
    # Neck and head.
    nx,ny=j['neck']
    capsule(d,(nx,ny),(hx,hy),2.6*S,2.6*S,skin[0])
    capsule(d,(nx-.7*S,ny),(hx-.7*S,hy),1.8*S,1.8*S,skin[1])
    d.ellipse((hx-7.8*S,hy-9.6*S,hx+7.8*S,hy+9*S),fill=skin[0])
    d.ellipse((hx-7.3*S,hy-9.2*S,hx+6.4*S,hy+8*S),fill=skin[1])
    d.ellipse((hx-4*S,hy-6*S,hx+1*S,hy-1*S),fill=skin[2])
    lk=pose.get('look',0)*S
    for ex in (-2.6,2.4):
        d.ellipse((hx+ex*S+lk-1*S,hy-1.2*S,hx+ex*S+lk+1*S,hy+.8*S),fill=(40,24,30))
    d.ellipse((hx+lk-2*S,hy+3*S,hx+lk+2*S,hy+4.8*S),fill=hexc(look['lips']))
    # Bangs and crown over the forehead.
    d.chord((hx-8.6*S,hy-11*S,hx+8.6*S,hy+1*S),180,360,fill=hair[0])
    d.chord((hx-7.8*S,hy-10.4*S,hx+7.2*S,hy-1*S),190,350,fill=hair[1])
    d.line((hx-4*S,hy-7*S,hx+2*S,hy-8*S),fill=hair[2],width=S)
    d.polygon([(hx-8.8*S,hy-5*S),(hx-6.4*S,hy-5*S),(hx-8.4*S+sway*S*.3,hy+14*S)],fill=hair[0])
    d.polygon([(hx+8.8*S,hy-5*S),(hx+6.4*S,hy-5*S),(hx+8.4*S+sway*S*.3,hy+14*S)],fill=hair[0])
    # Near arm over the body.
    for side in ('l','r'):
        if pose['back']!=side:
            shaded_limb(d,j['sh'+side],j['el'+side],4.1*S,3.4*S,skin)
            shaded_limb(d,j['el'+side],j['ha'+side],3.4*S,2.5*S,skin)
    for side in ('l','r'):
        x,y=j['ha'+side];d.ellipse((x-2.6*S,y-2.6*S,x+2.6*S,y+2.6*S),fill=skin[1])
    for side in pose.get('coins',''):
        x,y=j['ha'+side]
        for k,(ox,oy) in enumerate([(-3,-6),(2,-9),(5,-4),(-1,-13),(-5,-11)][:pose.get('n',3)]):
            coin(d,x+ox*S,y+oy*S,2.6*S,.8)
    small=im.resize((144,144),Image.LANCZOS)
    return outline(small)

def pose(sway,back,arms,legs,coins='',n=3,look=0):
    p={'sway':sway,'back':back,'coins':coins,'n':n,'look':look}
    hx=72+sway
    p['head']=(hx-sway*.3,27);p['neck']=(hx-sway*.2,39)
    p['shl']=(hx-12,46);p['shr']=(hx+12,46)
    p['hpl']=(72+sway*1.4-8,82);p['hpr']=(72+sway*1.4+8,82)
    for k,v in arms.items():p[k]=v
    for k,v in legs.items():p[k]=v
    return p

def frames():
    legs_a={'knl':(60,107),'anl':(62,131),'knr':(86,107),'anr':(82,131)}
    legs_b={'knl':(58,107),'anl':(63,131),'knr':(81,107),'anr':(86,131)}
    legs_c={'knl':(56,98),'anl':(65,107),'knr':(81,107),'anr':(80,131)}
    legs_d={'knl':(62,107),'anl':(58,131),'knr':(88,107),'anr':(88,131)}
    return [
        pose(3,'r',{'ell':(54,34),'hal':(61,16),'elr':(92,34),'har':(85,16)},legs_a,'lr',2),
        pose(-3,'l',{'ell':(50,56),'hal':(45,42),'elr':(90,32),'har':(94,14)},legs_b,'r',3,-1),
        pose(2,'r',{'ell':(50,36),'hal':(43,20),'elr':(97,36),'har':(103,20)},legs_c,'',0,1),
        pose(-2,'l',{'ell':(54,62),'hal':(61,74),'elr':(92,28),'har':(90,8)},legs_d,'r',5),
    ]

LOOKS={
    'LMDA':{'skin':['b87553','e9ae84','ffd6b4'],'suit':['7d0f1c','d8243a','ff8c96'],'hair':['8a5a1c','e0b050','fff0a0'],'lips':'c8283c'},
    'LMDB':{'skin':['8d5638','c98b62','eab08a'],'suit':['8a5a10','f0b838','fff0a0'],'hair':['1c1012','3a2228','6a4650'],'lips':'a8203a'},
    'LMDC':{'skin':['c27f5c','f0bc94','ffe2c4'],'suit':['0d5e6a','16b8c8','a0f4ff'],'hair':['6a1c10','b8401c','f09060'],'lips':'d0304a'},
}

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

def pass_door(name,text,accent):
    im=shutter();d=ImageDraw.Draw(im)
    band=Image.new('RGBA',(128,48),(0,0,0,0))
    header('_tmp',text,accent,band)
    im.alpha_composite(band,(0,36))
    save_texture(im,name,64)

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
    save_texture(shutter(),'LMSHUT',48)
    pass_door('LMYPASS','YELLOW','f8d040')
    save_texture(gravel(False),'LMGRAVL',48)
    save_texture(concrete(),'LMCONC',48)
    save_texture(gravel(True),'LMRAILS',48)
    save_texture(switch(False),'LMSW1',48)
    save_texture(switch(True),'LMSW2',48)
    for base,name,seed in [('RMROCK','LMHNT1',1),('ILCARGO','LMHNT2',2),('LMCONC','LMHNT3',3),('RFSTRP','LMHNT4',4)]:
        hint(base,name,seed)
    for name,look in LOOKS.items():
        for k,p in enumerate(frames()):
            save_sprite(dancer(p,look),name+'ABCD'[k]+'0')
    spin_coins();coin_pile()
    print('gold art written')

if __name__=='__main__':main()
