"""Art and sounds for the per-level hazards (hazards.py).

Textures: the moving escalator treads, risers and handrails (LMESC, LMESCR,
LMHAND), and the cardboard baler at the Elk Grove docks (LMBALR, LMBALS).
Sprites: escalator entry lights (LMES), the swing ride at full spin (RFTL E-H,
stretched out of the resting frames A-D), the downed power line (LMPW), the
WET FLOOR sign (LMWF) and the sparks it throws (LMZP).
Sounds: arc (power line), bell (swing ride), bump (bumper car), sizzle (slag).

Run after propart.py and goldart.py:   python -I hazardart.py
Needs NumPy, Pillow and FFmpeg with Vorbis.
"""
from pathlib import Path
import os,math,random,subprocess,tempfile,wave
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
os.chdir(Path(__file__).parent)
import sys
sys.path.insert(0,str(Path(__file__).parent))
import surfaceart as sa
from goldart import save_sprite,outline,hexc
R=random.Random(2002)
FONT='fonts/Anton-Regular.ttf'

# ---------------------------------------------------------------- escalator
def tread():
    """Aluminium cleats running with the belt and a yellow demarcation edge
    every 32 units, the part you watch go by."""
    w=h=64
    y=np.arange(h)[:,None].repeat(w,1); x=np.arange(w)[None,:].repeat(h,0)
    prof=np.array([.2,.62,.9,.5])[y%4]
    n=sa.noise(w,h,4,301,4)
    col=sa.ramp(prof*.78+n*.22,sa.STEEL)
    edge=x%32
    yellow=sa.ramp(.55+.35*(y%4==2)+0*x,['3a2a00','8a6400','d8a800','ffd430','fff09a'])
    col=np.where((edge<4)[...,None],yellow,col)
    col=np.where((edge==4)[...,None],col*.35,col)      # the gap to the next step
    col=np.where((edge==31)[...,None],col*.55,col)
    col=col*sa.grime(w,h,302,.25)[...,None]
    sa.save('LMESC',sa.dither_tex(col,303,5))

def riser_face():
    """Cleated riser: vertical ribs, a dark seam every 32 units that rises or
    sinks with the steps."""
    w=h=64
    y=np.arange(h)[:,None].repeat(w,1); x=np.arange(w)[None,:].repeat(h,0)
    prof=np.array([.25,.7,.85,.4])[x%4]
    n=sa.noise(w,h,(8,2),311,4)
    col=sa.ramp(prof*.7+n*.3,sa.STEEL)
    col=np.where((y%32<3)[...,None],sa.ramp(.6+0*x,['3a2a00','8a6400','d8a800','ffd430']),col)
    col=np.where((y%32==3)[...,None],col*.3,col)
    sa.save('LMESCR',sa.dither_tex(col,312,5))

def handrail():
    """Black rubber handrail with a sheen and a pale join every 32 units."""
    w=h=64
    y=np.arange(h)[:,None].repeat(w,1); x=np.arange(w)[None,:].repeat(h,0)
    n=sa.noise(w,h,4,321,3)
    t=.18+.25*np.exp(-((y%16-5)/2.5)**2)+n*.12
    col=sa.ramp(t,['020203','0c0d10','1c1e24','3a3e48','8a90a0'])
    col=np.where((x%32<2)[...,None],sa.ramp(.8+0*y,sa.STEEL),col)
    sa.save('LMHAND',sa.dither_tex(col,322,4))

def entry_light(go):
    """Stainless newel post with the lane light: green arrow or red bar."""
    im=Image.new('RGBA',(22,60),(0,0,0,0));d=ImageDraw.Draw(im)
    for i in range(6,16):
        v=int(120+90*math.sin((i-6)/9*math.pi))
        d.line([(i,20),(i,59)],fill=(v,v+4,v+10,255))
    d.rectangle([1,0,20,21],fill=(18,20,24,255),outline=(150,156,164,255))
    d.rectangle([3,2,18,19],fill=(4,6,8,255))
    if go:
        c=(70,255,110,255);d.polygon([(10.5,3),(17,11),(13,11),(13,18),(8,18),(8,11),(4,11)],fill=c)
    else:
        c=(255,50,40,255);d.rectangle([4,9,17,13],fill=c)
    glow=im.filter(ImageFilter.GaussianBlur(1))
    out=Image.alpha_composite(glow,im)
    save_sprite(outline(out),'LMES'+('A' if go else 'B')+'0',48)

def wet_tile():
    """WFROSE as it looks with fountain spray on it: darker, glossy, with
    standing water catching the skylight."""
    base=np.asarray(Image.open('indexed/textures/WFROSE.png').convert('RGB'),float)
    h,w=base.shape[:2]
    n=sa.noise(w,h,4,501,4)
    pool=np.clip((n-.52)*5,0,1)
    gloss=sa.noise(w,h,(2,8),502,3)
    col=base*(.78-.18*pool)[...,None]
    col=col+(np.clip((gloss-.62)*4,0,1)*pool*90)[...,None]*np.array([.75,.9,1.0])
    sa.save('LMWETT',sa.dither_tex(col,503,4))

# ---------------------------------------------------------------- swing ride
def swing_spin():
    """Frames E-H: the chairs flung outward at full speed. The canopy and the
    pole stay put. Each chair is lifted out whole, moved out and up the way
    the centrifugal swing does, and hung again from a straight taut chain."""
    for src,dst in zip('ABCD','EFGH'):
        im=Image.open(f'indexed/sprites/RFTL{src}0.png').convert('RGBA')
        w,h=im.size
        top=int(h*.43)
        cx=w/2
        W=int(w*1.9)//2*2;ox=(W-w)//2
        a=np.asarray(im.getchannel('A'))>127
        # chairs = solid blobs that survive an erosion that removes the chains
        solid=np.asarray(im.getchannel('A').point(lambda v:255 if v>127 else 0).filter(ImageFilter.MinFilter(5)))>0
        solid[:top]=False
        pole=np.zeros_like(a);pole[top:,int(cx-9):int(cx+9)]=True
        solid&=~pole
        seen=np.zeros_like(solid);blobs=[]
        for y0,x0 in zip(*np.nonzero(solid)):
            if seen[y0,x0]:continue
            stack=[(y0,x0)];seen[y0,x0]=True;pts=[]
            while stack:
                y,x=stack.pop();pts.append((y,x))
                for yy,xx in ((y+1,x),(y-1,x),(y,x+1),(y,x-1)):
                    if 0<=yy<h and 0<=xx<w and solid[yy,xx] and not seen[yy,xx]:
                        seen[yy,xx]=True;stack.append((yy,xx))
            if len(pts)>20:
                ys,xs=zip(*pts);blobs.append((min(xs)-3,min(ys)-3,max(xs)+4,max(ys)+4))
        out=Image.new('RGBA',(W,h),(0,0,0,0))
        out.alpha_composite(im.crop((0,0,w,top)),(ox,0))
        out.alpha_composite(im.crop((int(cx-9),top,int(cx+9),h)),(ox+int(cx-9),top))
        d=ImageDraw.Draw(out)
        for x0,y0,x1,y1 in sorted(blobs,key=lambda b:-abs((b[0]+b[2])/2-cx)):
            bx=(x0+x1)/2;off=bx-cx
            k=abs(off)/(w/2)
            nx=cx+off*1.85+(4 if off>0 else -4)
            ny=max(top+8,y0-int(30*k))
            if abs(off)<14:   # front and back chairs: flung toward or away from you
                nx=bx;ny=y0-14
            anchor=(ox+cx+off*.95,top-2)
            chair=im.crop((x0,y0,x1,y1))
            # keep only the chair pixels, not crossing chains
            m=Image.fromarray(np.uint8(solid[y0:y1,x0:x1]*255) if y1<=h and x1<=w else None)
            m=m.filter(ImageFilter.MaxFilter(5));m.paste(0,(0,0,m.width,4))
            c2=Image.new('RGBA',chair.size,(0,0,0,0));c2.paste(chair,mask=m)
            px=int(ox+nx-(x1-x0)/2);py=int(ny)
            for dx in (3,x1-x0-4):
                d.line([anchor,(px+dx,py+2)],fill=(46,40,44,255),width=1)
            out.alpha_composite(c2,(px,py))
        save_sprite(out,f'RFTL{dst}0',128)

# ---------------------------------------------------------------- power line
def power_pole(frame):
    """A storm-snapped service drop: creosote pole, crossarm, insulators and
    one wire hanging down into the puddle, arcing where it touches."""
    W,H=120,200
    im=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(im)
    for i in range(14):
        v=60+int(40*math.sin(i/13*math.pi))
        d.line([(23+i,8),(23+i,H-1)],fill=(v,int(v*.72),int(v*.5),255))
    for y in range(12,H,9):d.line([(24,y),(36,y+2)],fill=(40,28,18,255))
    d.rectangle([4,22,58,29],fill=(92,66,40,255),outline=(40,28,18,255))
    for x in (8,48):
        d.rectangle([x,14,x+6,22],fill=(120,190,170,255),outline=(30,60,50,255))
    d.line([(4,16),(0,14)],fill=(20,20,20,255),width=2)
    # the broken drop: a sagging curve from the crossarm to the ground
    pts=[]
    for i in range(31):
        t=i/30;x=51+t*58;y=18+t*(H-22)+math.sin(t*math.pi)*-18
        pts.append((x+R.uniform(-.4,.4),y))
    d.line(pts,fill=(14,14,16,255),width=2)
    tip=pts[-1]
    rnd=random.Random(frame*7+1)
    for k in range(5+frame*2):
        a=rnd.uniform(math.pi*1.05,math.pi*1.95);r=rnd.uniform(5,16+frame*3)
        x2,y2=tip[0]+math.cos(a)*r,tip[1]+math.sin(a)*r
        d.line([tip,((tip[0]+x2)/2+rnd.uniform(-3,3),(tip[1]+y2)/2),(x2,y2)],fill=(220,240,255,255),width=1)
    d.ellipse([tip[0]-4,tip[1]-4,tip[0]+4,tip[1]+4],fill=(255,255,255,255))
    glow=Image.new('RGBA',(W,H),(0,0,0,0));g=ImageDraw.Draw(glow)
    g.ellipse([tip[0]-14,tip[1]-14,tip[0]+14,tip[1]+14],fill=(120,190,255,160))
    glow=glow.filter(ImageFilter.GaussianBlur(4))
    out=Image.alpha_composite(glow,im)
    # Centre the pole on the sprite's anchor so the actor stands where the pole is.
    pad=Image.new('RGBA',(2*(W-30),H),(0,0,0,0));pad.alpha_composite(out,(W-30-30,0))
    save_sprite(outline(pad),'LMPW'+'ABC'[frame]+'0',96)

def spark(frame):
    im=Image.new('RGBA',(24,24),(0,0,0,0));d=ImageDraw.Draw(im)
    rnd=random.Random(frame+40)
    for k in range(7):
        a=rnd.uniform(0,6.28);r=rnd.uniform(4,11-frame*2)
        d.line([(12,12),(12+math.cos(a)*r,12+math.sin(a)*r)],fill=(200+rnd.randint(0,55),230,255,255))
    d.ellipse([9,9,15,15],fill=(255,255,255,255))
    save_sprite(im,'LMZP'+'ABC'[frame]+'0',32)

def wet_floor():
    """Yellow A-frame caution sign, the kind mall janitors leave by a fountain."""
    W,H=46,66
    im=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(im)
    d.polygon([(13,0),(33,0),(44,H-1),(2,H-1)],fill=(250,204,20,255),outline=(90,66,0,255))
    d.polygon([(14,1),(32,1),(35,8),(11,8)],fill=(255,232,110,255))
    d.polygon([(23,10),(31,24),(15,24)],fill=(20,20,20,255))
    d.line([(23,15),(23,20)],fill=(250,204,20,255),width=2);d.point((23,22),fill=(250,204,20,255))
    d.text((23,36),'CAUTION',fill=(20,20,20,255),anchor='mm',font=ImageFont.truetype(FONT,10))
    d.text((23,47),'WET',fill=(20,20,20,255),anchor='mm',font=ImageFont.truetype(FONT,10))
    d.text((23,57),'FLOOR',fill=(20,20,20,255),anchor='mm',font=ImageFont.truetype(FONT,10))
    save_sprite(outline(im),'LMWFA0',48)

def wet_tile():
    """WFROSE as it looks with fountain spray on it: darker, glossy, with
    standing water catching the skylight."""
    base=np.asarray(Image.open('indexed/textures/WFROSE.png').convert('RGB'),float)
    h,w=base.shape[:2]
    n=sa.noise(w,h,4,501,4)
    pool=np.clip((n-.52)*5,0,1)
    gloss=sa.noise(w,h,(2,8),502,3)
    col=base*(.78-.18*pool)[...,None]
    col=col+(np.clip((gloss-.62)*4,0,1)*pool*90)[...,None]*np.array([.75,.9,1.0])
    sa.save('LMWETT',sa.dither_tex(col,503,4))

# ---------------------------------------------------------------- swing ride
def swing_spin():
    """Frames E-H: the chairs flung outward at full speed. The canopy and the
    pole stay put. Each chair is lifted out whole, moved out and up the way
    the centrifugal swing does, and hung again from a straight taut chain."""
    for src,dst in zip('ABCD','EFGH'):
        im=Image.open(f'indexed/sprites/RFTL{src}0.png').convert('RGBA')
        w,h=im.size
        top=int(h*.43)
        cx=w/2
        W=int(w*1.9)//2*2;ox=(W-w)//2
        a=np.asarray(im.getchannel('A'))>127
        # chairs = solid blobs that survive an erosion that removes the chains
        solid=np.asarray(im.getchannel('A').point(lambda v:255 if v>127 else 0).filter(ImageFilter.MinFilter(5)))>0
        solid[:top]=False
        pole=np.zeros_like(a);pole[top:,int(cx-9):int(cx+9)]=True
        solid&=~pole
        seen=np.zeros_like(solid);blobs=[]
        for y0,x0 in zip(*np.nonzero(solid)):
            if seen[y0,x0]:continue
            stack=[(y0,x0)];seen[y0,x0]=True;pts=[]
            while stack:
                y,x=stack.pop();pts.append((y,x))
                for yy,xx in ((y+1,x),(y-1,x),(y,x+1),(y,x-1)):
                    if 0<=yy<h and 0<=xx<w and solid[yy,xx] and not seen[yy,xx]:
                        seen[yy,xx]=True;stack.append((yy,xx))
            if len(pts)>20:
                ys,xs=zip(*pts);blobs.append((min(xs)-3,min(ys)-3,max(xs)+4,max(ys)+4))
        out=Image.new('RGBA',(W,h),(0,0,0,0))
        out.alpha_composite(im.crop((0,0,w,top)),(ox,0))
        out.alpha_composite(im.crop((int(cx-9),top,int(cx+9),h)),(ox+int(cx-9),top))
        d=ImageDraw.Draw(out)
        for x0,y0,x1,y1 in sorted(blobs,key=lambda b:-abs((b[0]+b[2])/2-cx)):
            bx=(x0+x1)/2;off=bx-cx
            k=abs(off)/(w/2)
            nx=cx+off*1.85+(4 if off>0 else -4)
            ny=max(top+8,y0-int(30*k))
            if abs(off)<14:   # front and back chairs: flung toward or away from you
                nx=bx;ny=y0-14
            anchor=(ox+cx+off*.95,top-2)
            chair=im.crop((x0,y0,x1,y1))
            # keep only the chair pixels, not crossing chains
            m=Image.fromarray(np.uint8(solid[y0:y1,x0:x1]*255) if y1<=h and x1<=w else None)
            m=m.filter(ImageFilter.MaxFilter(5));m.paste(0,(0,0,m.width,4))
            c2=Image.new('RGBA',chair.size,(0,0,0,0));c2.paste(chair,mask=m)
            px=int(ox+nx-(x1-x0)/2);py=int(ny)
            for dx in (3,x1-x0-4):
                d.line([anchor,(px+dx,py+2)],fill=(46,40,44,255),width=1)
            out.alpha_composite(c2,(px,py))
        save_sprite(out,f'RFTL{dst}0',128)

# ---------------------------------------------------------------- power line
def power_pole(frame):
    """A storm-snapped service drop: creosote pole, crossarm, insulators and
    one wire hanging down into the puddle, arcing where it touches."""
    W,H=120,200
    im=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(im)
    for i in range(14):
        v=60+int(40*math.sin(i/13*math.pi))
        d.line([(23+i,8),(23+i,H-1)],fill=(v,int(v*.72),int(v*.5),255))
    for y in range(12,H,9):d.line([(24,y),(36,y+2)],fill=(40,28,18,255))
    d.rectangle([4,22,58,29],fill=(92,66,40,255),outline=(40,28,18,255))
    for x in (8,48):
        d.rectangle([x,14,x+6,22],fill=(120,190,170,255),outline=(30,60,50,255))
    d.line([(4,16),(0,14)],fill=(20,20,20,255),width=2)
    # the broken drop: a sagging curve from the crossarm to the ground
    pts=[]
    for i in range(31):
        t=i/30;x=51+t*58;y=18+t*(H-22)+math.sin(t*math.pi)*-18
        pts.append((x+R.uniform(-.4,.4),y))
    d.line(pts,fill=(14,14,16,255),width=2)
    tip=pts[-1]
    rnd=random.Random(frame*7+1)
    for k in range(5+frame*2):
        a=rnd.uniform(math.pi*1.05,math.pi*1.95);r=rnd.uniform(5,16+frame*3)
        x2,y2=tip[0]+math.cos(a)*r,tip[1]+math.sin(a)*r
        d.line([tip,((tip[0]+x2)/2+rnd.uniform(-3,3),(tip[1]+y2)/2),(x2,y2)],fill=(220,240,255,255),width=1)
    d.ellipse([tip[0]-4,tip[1]-4,tip[0]+4,tip[1]+4],fill=(255,255,255,255))
    glow=Image.new('RGBA',(W,H),(0,0,0,0));g=ImageDraw.Draw(glow)
    g.ellipse([tip[0]-14,tip[1]-14,tip[0]+14,tip[1]+14],fill=(120,190,255,160))
    glow=glow.filter(ImageFilter.GaussianBlur(4))
    out=Image.alpha_composite(glow,im)
    # Centre the pole on the sprite's anchor so the actor stands where the pole is.
    pad=Image.new('RGBA',(2*(W-30),H),(0,0,0,0));pad.alpha_composite(out,(W-30-30,0))
    save_sprite(outline(pad),'LMPW'+'ABC'[frame]+'0',96)

def spark(frame):
    im=Image.new('RGBA',(24,24),(0,0,0,0));d=ImageDraw.Draw(im)
    rnd=random.Random(frame+40)
    for k in range(7):
        a=rnd.uniform(0,6.28);r=rnd.uniform(4,11-frame*2)
        d.line([(12,12),(12+math.cos(a)*r,12+math.sin(a)*r)],fill=(200+rnd.randint(0,55),230,255,255))
    d.ellipse([9,9,15,15],fill=(255,255,255,255))
    save_sprite(im,'LMZP'+'ABC'[frame]+'0',32)

def wet_floor():
    """Yellow A-frame caution sign, the kind mall janitors leave by a fountain."""
    im=Image.new('RGBA',(36,52),(0,0,0,0));d=ImageDraw.Draw(im)
    d.polygon([(10,0),(26,0),(34,51),(2,51)],fill=(250,204,20,255),outline=(90,66,0,255))
    d.polygon([(11,1),(25,1),(28,20),(8,20)],fill=(255,226,80,255))
    d.polygon([(18,8),(25,21),(11,21)],fill=(20,20,20,255))
    d.text((17,15),'!',fill=(250,204,20,255),anchor='mm',font=ImageFont.truetype(FONT,8))
    f=ImageFont.truetype(FONT,8)
    d.text((18,30),'CAUTION',fill=(20,20,20,255),anchor='mm',font=f)
    d.text((18,40),'WET FLOOR',fill=(20,20,20,255),anchor='mm',font=ImageFont.truetype(FONT,7))
    d.line([(5,50),(31,50)],fill=(60,44,0,255))
    save_sprite(outline(im),'LMWFA0',48)

# ---------------------------------------------------------------- baler
def baler_wall():
    """Painted steel of a downstroke cardboard baler with hazard banding."""
    w,h=64,128
    y=np.arange(h)[:,None].repeat(w,1); x=np.arange(w)[None,:].repeat(h,0)
    n=sa.noise(w,h,4,401,4)
    col=sa.ramp(.35+n*.4,['10161e','24323e','3a5262','5c7a8a','9ab4be'])
    band=(y>=h-20)|(y<12)
    stripe=((x+y)//10)%2==0
    haz=np.where(stripe[...,None],sa.ramp(.6+0*x,['3a2a00','8a6400','e0b000','ffd84a']),np.array([14,14,16.]))
    col=np.where(band[...,None],haz,col)
    col=np.where(((x%32)<2)[...,None]&~band[...,None],col*.55,col)
    col=col*sa.light(sa.blur(n,2),.5)[...,None]*sa.grime(w,h,402,.3,bottom=.35)[...,None]
    sa.save('LMBALR',sa.dither_tex(col,403,6))

def baler_sign():
    """Back wall of the baler chamber, floor to ceiling: the warning plate up
    top, the steel bale door below with a hazard band at the floor."""
    w,h=128,128
    im=Image.new('RGB',(w,h),(16,16,18));d=ImageDraw.Draw(im)
    steel=np.asarray(Image.open('indexed/textures/LMBALR.png').convert('RGB'))
    im.paste(Image.fromarray(np.concatenate([steel,steel],1)[:,:w]),(0,0))
    d.rectangle([6,10,w-7,58],fill=(16,16,18),outline=(226,176,0),width=2)
    d.text((w//2,28),'BALER',fill=(255,214,60),anchor='mm',font=ImageFont.truetype(FONT,18))
    d.text((w//2,47),'KEEP CLEAR WHEN RUNNING',fill=(240,236,226),anchor='mm',font=ImageFont.truetype(FONT,8))
    d.rectangle([20,66,w-21,104],outline=(10,12,14),width=2)
    for x in (24,w-28):d.rectangle([x,80,x+4,90],fill=(150,156,160))
    arr=np.asarray(im,float)*sa.grime(w,h,411,.25)[...,None]
    sa.save('LMBALS',sa.dither_tex(arr,412,6))

# ---------------------------------------------------------------- sounds
RATE=22050
def write_ogg(name,sig):
    sig=np.clip(sig/ max(1e-6,np.abs(sig).max())*.9,-1,1)
    with tempfile.TemporaryDirectory() as tmp:
        wav=Path(tmp)/'s.wav'
        with wave.open(str(wav),'wb') as f:
            f.setnchannels(1);f.setsampwidth(2);f.setframerate(RATE)
            f.writeframes((sig*32767).astype('<i2').tobytes())
        subprocess.run(['ffmpeg','-y','-loglevel','error','-i',str(wav),'-c:a','libvorbis','-q:a','3',
                        f'mod/sounds/{name}.ogg'],check=True)

def sounds():
    rng=np.random.default_rng(5)
    t=np.arange(int(RATE*.7))/RATE
    # Arc: 60 Hz hum chopped into crackles.
    crack=(rng.random(t.size)<.04).astype(float)
    crack=np.convolve(crack,np.exp(-np.arange(200)/25),'same')*rng.normal(0,1,t.size)
    hum=np.sign(np.sin(2*np.pi*120*t))*.25*np.exp(-t*2)
    write_ogg('arc',(crack+hum)*np.minimum(1,(.7-t)*8))
    # Ride bell: a hand bell, two strikes.
    t=np.arange(int(RATE*1.2))/RATE
    bell=sum(a*np.sin(2*np.pi*f*t) for f,a in [(1320,1),(2640*1.19,.5),(3960*1.33,.25)])
    env=np.exp(-t*7)+np.where(t>.32,np.exp(-(t-.32)*7),0)
    write_ogg('bell',bell*env)
    # Bumper car: rubber thump plus the pole's spark.
    t=np.arange(int(RATE*.45))/RATE
    thump=np.sin(2*np.pi*(90-60*t)*t)*np.exp(-t*14)
    zz=rng.normal(0,.3,t.size)*np.exp(-t*25)
    write_ogg('bump',thump+zz)
    # Slag: a hiss with bubbles.
    t=np.arange(int(RATE*.9))/RATE
    hiss=np.convolve(rng.normal(0,1,t.size),[1,-.9],'same')*.3
    pops=(rng.random(t.size)<.003).astype(float)
    pops=np.convolve(pops,np.sin(np.arange(300)/6)*np.exp(-np.arange(300)/60),'same')
    write_ogg('sizzle',(hiss+pops)*np.minimum(1,np.minimum(t*10,(.9-t)*6)))

def main():
    tread();riser_face();handrail()
    entry_light(True);entry_light(False)
    swing_spin()
    for f in range(3):power_pole(f);spark(f)
    wet_floor();wet_tile()
    baler_wall();baler_sign()
    sounds()
    print('hazard art written')

if __name__=='__main__':main()
