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

FS=4;FW=192;FK=FW/144
def solid(m,col):
    im=Image.new('RGBA',m.size,col);im.putalpha(m);return im

def part(canvas,draw,pal,sh=7,hl=5,soft=3):
    """Draw one body part as a mask, then light it from the upper left."""
    m=Image.new('L',canvas.size,0);draw(ImageDraw.Draw(m))
    base,dark,light=pal
    out=solid(m,base)
    shadow=ImageChops.subtract(m,ImageChops.offset(m,-sh,-sh)).filter(ImageFilter.GaussianBlur(soft))
    shadow=ImageChops.multiply(shadow,m)
    deep=ImageChops.subtract(m,ImageChops.offset(m,-sh//2,-sh//2))
    hi=ImageChops.subtract(m,ImageChops.offset(m,hl,hl)).filter(ImageFilter.GaussianBlur(soft))
    hi=ImageChops.multiply(hi,m)
    out.alpha_composite(solid(shadow.point(lambda v:v*3//4),dark))
    out.alpha_composite(solid(ImageChops.multiply(deep,m).point(lambda v:v//3),dark))
    out.alpha_composite(solid(hi.point(lambda v:v*2//3),light))
    canvas.alpha_composite(out)
    return m

def cap(d,a,b,ra,rb):capsule(d,a,b,ra,rb,255)

def figure(pose,look):
    boy=look.get('boy',False)
    skin=[hexc(c) for c in look['skin']];suit=[hexc(c) for c in look['suit']];hair=[hexc(c) for c in look['hair']]
    skin=(skin[1],skin[0],skin[2]);suitp=(suit[1],suit[0],suit[2]);hairp=(hair[1],hair[0],hair[2])
    k=FK*FS
    im=Image.new('RGBA',(FW*FS,FW*FS),(0,0,0,0))
    P={key:(v[0]*k+(FW-144*FK)/2*FS,v[1]*k+(FW-144*FK)*FS) for key,v in pose.items() if isinstance(v,tuple)}
    sw=pose['sway']
    hx,hy=P['head'];u=k  # one source pixel
    # Hair behind the head and shoulders.
    long=look.get('long',True)
    def back_hair(d):
        if long:d.polygon([(hx-10*u,hy-6*u),(hx+10*u,hy-6*u),(hx+13*u+sw*u,hy+(24 if not boy else 14)*u),(hx+2*u,hy+(29 if not boy else 17)*u),(hx-12*u+sw*u,hy+(26 if not boy else 15)*u)],fill=255)
        d.ellipse((hx-10.5*u,hy-12*u,hx+10.5*u,hy+8*u),fill=255)
    part(im,back_hair,hairp)
    back='r' if pose['back']=='r' else 'l'
    armr=(4.0,3.2,2.4) if not boy else (4.3,3.5,2.6)
    def arm(side):
        def f(d):cap(d,P['sh'+side],P['el'+side],armr[0]*u,armr[1]*u);cap(d,P['el'+side],P['ha'+side],armr[1]*u,armr[2]*u)
        part(im,f,skin)
        x,y=P['ha'+side];part(im,lambda d:d.ellipse((x-3*u,y-3.2*u,x+3*u,y+3.2*u),fill=255),skin,4,3,2)
    arm(back)
    legr=(6.6,4.4,2.8) if not boy else (6.0,4.2,2.8)
    for side in ('l','r'):
        part(im,lambda d,s=side:(cap(d,P['hp'+s],P['kn'+s],legr[0]*u,legr[1]*u),cap(d,P['kn'+s],P['an'+s],legr[1]*u,legr[2]*u)),skin)
        ax,ay=P['an'+side]
        if boy:
            # Thigh-high socks with two stripes at the cuff.
            kx,ky=P['kn'+side];hxp,hyp=P['hp'+side]
            tx,ty=kx+(hxp-kx)*.45,ky+(hyp-ky)*.45
            sock=part(im,lambda d:(cap(d,(tx,ty),(kx,ky),legr[1]*1.12*u,legr[1]*1.02*u),cap(d,(kx,ky),(ax,ay),legr[1]*1.02*u,legr[2]*1.08*u)),[hexc(c) for c in look['sock']])
            sd=ImageDraw.Draw(im)
            for j in (3.5,7):
                yy=ty+j*u
                band=Image.new('L',im.size,0);ImageDraw.Draw(band).rectangle((0,yy-1.3*u,im.width,yy+1.3*u),fill=255)
                im.alpha_composite(solid(ImageChops.multiply(band,sock),hexc(look['stripe'])))
        part(im,lambda d:d.polygon([(ax-3.4*u,ay-1.5*u),(ax+3.2*u,ay-1.5*u),(ax+4.6*u,ay+4.2*u),(ax-2.6*u,ay+5*u)],fill=255),
             [hexc(c) for c in look.get('shoe',look['suit'])],4,3,2)
    # Torso.
    shl,shr,hpl,hpr=P['shl'],P['shr'],P['hpl'],P['hpr']
    wx=(hpl[0]+hpr[0]+shl[0]+shr[0])/4+sw*u*.4;wy=(shl[1]+hpl[1])/2+4*u
    waist=7.6 if boy else 8.2;hip=3.6 if boy else 5.6;shx=2.2 if boy else 0.6
    torso=[(shl[0]-shx*u,shl[1]),(shr[0]+shx*u,shr[1]),(wx+waist*u,wy),(hpr[0]+hip*u,hpr[1]),(hpr[0]+2.5*u,hpr[1]+7*u),
           (hpl[0]-2.5*u,hpl[1]+7*u),(hpl[0]-hip*u,hpl[1]),(wx-waist*u,wy)]
    part(im,lambda d:(d.polygon(torso,fill=255),d.ellipse((shl[0]-4*u,shl[1]-3.5*u,shl[0]+4*u,shl[1]+4*u),fill=255),d.ellipse((shr[0]-4*u,shr[1]-3.5*u,shr[0]+4*u,shr[1]+4*u),fill=255)),skin,10,6,5)
    d=ImageDraw.Draw(im)
    bx=(shl[0]+shr[0])/2+sw*u*.15;by=(shl[1]+shr[1])/2
    # Collarbones, navel and a hint of ribs or abs.
    for sx in (-1,1):d.line((bx+sx*1.5*u,by+2.6*u,bx+sx*8*u,by+1.2*u),fill=skin[1],width=max(1,int(u*.7)))
    nx=wx;ny=wy+3*u;d.ellipse((nx-.9*u,ny-1.2*u,nx+.9*u,ny+1.2*u),fill=skin[1])
    if boy:
        for sx in (-1,1):d.arc((bx+sx*4.5*u-5*u,by+4*u,bx+sx*4.5*u+5*u,by+12*u),20 if sx>0 else 100,80 if sx>0 else 160,fill=skin[1],width=max(1,int(u*.6)))
    # Swimsuit.
    cx=(hpl[0]+hpr[0])/2
    part(im,lambda d:d.polygon([(hpl[0]-(hip+.6)*u,hpl[1]-.5*u),(hpr[0]+(hip+.6)*u,hpr[1]-.5*u),(cx+3.6*u,hpl[1]+9.5*u),(cx-3.6*u,hpl[1]+9.5*u)],fill=255),suitp,5,4,2)
    d.line((hpl[0]-(hip+.6)*u,hpl[1]-.5*u,hpl[0]-(hip+2.6)*u,hpl[1]+3*u),fill=suit[0],width=int(u))
    d.line((hpr[0]+(hip+.6)*u,hpr[1]-.5*u,hpr[0]+(hip+2.6)*u,hpr[1]+3*u),fill=suit[0],width=int(u))
    cy=by+(7.5 if not boy else 6.5)*u
    for dx in (-1,1):
        c=bx+dx*(5 if not boy else 4.6)*u
        if boy:pts=[(c-3.6*u,cy+2.4*u),(c+3.6*u,cy+2.4*u),(c+dx*.6*u,cy-3.4*u)]
        else:pts=[(c-4.8*u,cy+3.2*u),(c+4.8*u,cy+3.2*u),(c+3.6*u,cy-1.4*u),(c-dx*1.2*u,cy-4.6*u),(c-3.6*u,cy-1.4*u)]
        part(im,lambda d,pts=pts:d.polygon(pts,fill=255),suitp,4,3,2)
        d.line((pts[-1][0] if not boy else pts[2][0],pts[-1][1] if not boy else pts[2][1],(shl if dx<0 else shr)[0],(shl if dx<0 else shr)[1]+1*u),fill=suit[0],width=int(u*.8))
    d.line((bx-10*u,cy+2.6*u,bx+10*u,cy+2.6*u),fill=suit[0],width=int(u*.9))
    # Neck, head, ears and face.
    nkx,nky=P['neck']
    part(im,lambda d:cap(d,(nkx,nky+2*u),(hx,hy),(3.0 if boy else 2.7)*u,2.8*u),skin,6,4,3)
    if boy:d.rectangle((nkx-3.2*u,nky-.4*u,nkx+3.2*u,nky+1.3*u),fill=hexc(look['choker']))
    else:d.arc((nkx-6*u,nky-4*u,nkx+6*u,nky+5*u),20,160,fill=(255,214,94),width=int(u*.8))
    part(im,lambda d:(d.ellipse((hx-8*u,hy-9.8*u,hx+8*u,hy+9.4*u),fill=255),d.ellipse((hx-9.4*u,hy-1.8*u,hx-6.4*u,hy+2.4*u),fill=255),d.ellipse((hx+6.4*u,hy-1.8*u,hx+9.4*u,hy+2.4*u),fill=255)),skin,8,5,4)
    lk=pose.get('look',0)*u
    for ex in (-3.2,3.0):
        ex=hx+ex*u+lk;ey=hy+.3*u
        d.ellipse((ex-1.9*u,ey-1.3*u,ex+1.9*u,ey+1.3*u),fill=(250,246,240))
        d.ellipse((ex-1.1*u,ey-1.3*u,ex+1.1*u,ey+1.3*u),fill=hexc(look['eyes']))
        d.ellipse((ex-.5*u,ey-.6*u,ex+.5*u,ey+.6*u),fill=(20,12,16))
        d.point((ex-.5*u,ey-.6*u),fill=(255,255,255))
        d.line((ex-2.2*u,ey-1.5*u,ex+2.2*u,ey-1.7*u),fill=(40,22,26),width=int(u*.8))
        d.line((ex-2*u,ey-3.4*u,ex+1.8*u,ey-3.8*u),fill=hair[0],width=int(u*.7))
        d.ellipse((ex-2*u,ey+2.2*u,ex+1.4*u,ey+3.6*u),fill=(255,150,150,90))
    d.line((hx+lk+.4*u,hy+1.5*u,hx+lk+1*u,hy+3.6*u),fill=skin[1],width=int(u*.6))
    d.chord((hx+lk-2.4*u,hy+4.4*u,hx+lk+2.4*u,hy+7*u),0,180,fill=hexc(look['lips']))
    d.line((hx+lk-2.2*u,hy+5.4*u,hx+lk+2.2*u,hy+5.4*u),fill=(120,40,50),width=int(u*.5))
    # Bangs and front strands.
    def bangs(d):
        d.chord((hx-9.6*u,hy-12.4*u,hx+9.6*u,hy+2*u),180,360,fill=255)
        for j,(ox,ln) in enumerate([(-7,5),(-3.5,4),(0,4.6),(3.5,3.6),(7,5)]):
            d.polygon([(hx+(ox-2.4)*u,hy-5*u),(hx+(ox+2.4)*u,hy-5*u),(hx+(ox+.6+sw*.1)*u,hy+(-5+ln)*u)],fill=255)
        if long:
            for sx in (-1,1):d.polygon([(hx+sx*9.8*u,hy-6*u),(hx+sx*7*u,hy-6*u),(hx+sx*(9.2+sw*.3)*u,hy+(15 if not boy else 8)*u)],fill=255)
    part(im,bangs,hairp,6,4,2)
    for j in range(5):
        x0=hx+(-6+3*j)*u;d.line((x0,hy-10.5*u,x0+1.5*u,hy-5.5*u),fill=hair[2],width=int(u*.5))
    if look.get('bow'):
        bxx,byy=hx+7*u,hy-10*u
        part(im,lambda d:(d.polygon([(bxx,byy),(bxx-4*u,byy-3*u),(bxx-4*u,byy+3*u)],fill=255),d.polygon([(bxx,byy),(bxx+4*u,byy-3*u),(bxx+4*u,byy+3*u)],fill=255)),[hexc(c) for c in look['sock']],3,2,1)
    arm('l' if back=='r' else 'r')
    for side in pose.get('coins',''):
        x,y=P['ha'+side]
        for ox,oy in [(-3,-6),(2,-9),(5,-4),(-1,-13),(-5,-11)][:pose.get('n',3)]:
            coin(d,x+ox*u,y+oy*u,2.8*u,.8)
    return outline(im.resize((FW,FW),Image.LANCZOS))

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
    # Gold room dancers.
    'LMDA':{'boy':True,'skin':['b07050','eaae86','ffd8b8'],'suit':['7a1040','e0307a','ff9cc8'],'hair':['6e4a1a','d8a848','fff0a8'],'lips':'d86a7a','eyes':'4a8ad8',
            'sock':['d8d8e8','ffffff','b0b0c8'],'stripe':'e0307a','choker':'1a1020','shoe':['30202a','5a3a48','8a6070'],'bow':True},
    'LMDB':{'boy':True,'skin':['865236','c68a62','ecb48c'],'suit':['202030','3a3a58','7a7aa8'],'hair':['140c10','2e2028','604a58'],'lips':'b8606a','eyes':'6a4a2a',
            'sock':['20202c','3a3a4e','6a6a84'],'stripe':'b8a0ff','choker':'d8b040','shoe':['20141c','40303a','70606a']},
    'LMDC':{'boy':True,'skin':['c08060','f2c09a','ffe4c8'],'suit':['0c5a64','18b4c4','a4f4ff'],'hair':['a06cb0','e0a8f0','fff0ff'],'lips':'e07a8a','eyes':'b060d0',
            'sock':['e8e8f0','ffffff','c0c0d0'],'stripe':'18b4c4','choker':'18b4c4','shoe':['e0e0ea','ffffff','a8a8b8'],'long':False},
    # VIP room dancers.
    'LMDV':{'skin':['b87553','e9ae84','ffd6b4'],'suit':['7d0f1c','d8243a','ff8c96'],'hair':['8a5a1c','e0b050','fff0a0'],'lips':'c8283c','eyes':'3a7ac8'},
    'LMDW':{'skin':['8d5638','c98b62','eab08a'],'suit':['8a5a10','f0b838','fff0a0'],'hair':['1c1012','3a2228','6a4650'],'lips':'a8203a','eyes':'5a3a1a'},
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
    for name,look in LOOKS.items():
        for k,p in enumerate(frames()):
            save_sprite(figure(p,look),name+'ABCD'[k]+'0',128)
    spin_coins();coin_pile()
    print('gold art written')

if __name__=='__main__':main()
