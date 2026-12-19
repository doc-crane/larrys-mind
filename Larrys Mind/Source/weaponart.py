"""Larry's Mind weapons: first-person frames, pickups, ammo and projectiles.

Run with python -I weaponart.py (Pillow, NumPy, Shapely). Writes straight into
indexed/sprites. Each gun is modelled in weaponkit's little 3D renderer and
posed frame by frame, so the pump slides, the coach gun breaks open and the
hands move with the gun. Pickups are the same models seen from the side.

  python -I weaponart.py            everything
  python -I weaponart.py pump nine  only those groups (keys of VIEWS / PICKUPS / FX)
  PREVIEW=1 python -I weaponart.py  quick half-detail contact sheet in the temp folder
  SHEET=1 ...                       full detail, also writes the contact sheet

Screen placement: frames are rendered on a 640x440 canvas (Doom's 320x200
screen at twice the detail, plus room below for the full-screen HUD). The
weapons draw at WeaponScaleX 0.5 / WeaponScaleY 0.6, and a crop that starts at
canvas (x,y) gets the offset (160-x, 247-y), measured in the engine.
"""
from pathlib import Path
import math,os,sys,tempfile
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
os.chdir(Path(__file__).parent)
sys.path.insert(0,str(Path.cwd()))
from weaponkit import *

OUT=Path('indexed/sprites')
PREVIEW=os.environ.get('PREVIEW')
SS=2 if PREVIEW else 4
FONT='fonts/Anton-Regular.ttf'
CANVAS=(640,440)

# ---------------------------------------------------------------- textures
def t_blued(u,n,c):
    return c*(0.85+0.3*fbm(u,0.35,2,1)[:,None])
def t_wood(dark,light):
    dark=np.asarray(dark)/255;light=np.asarray(light)/255
    def f(u,n,c):
        w=fbm(u*np.array([1,1,0.12]),0.9,3,3)
        ring=0.5+0.5*np.sin((u[:,0]*2.2+u[:,1]*3.1+w*9.0))
        k=np.clip(ring*0.7+fbm(u,2.5,2,5)*0.4,0,1)[:,None]
        return dark*(1-k)+light*k
    return f
def t_skin(u,n,c):
    return c*(0.9+0.2*fbm(u,0.8,3,9)[:,None])
def t_flannel(u,n,c):
    a=np.floor(u[:,2]*0.9)%2
    b=np.floor((u[:,0]+u[:,1])*0.9)%2
    red=np.array([0.62,0.10,0.09]);blk=np.array([0.10,0.08,0.09]);mid=np.array([0.35,0.08,0.08])
    col=np.where((a*b)[:,None]>0,blk,np.where((a+b)[:,None]>0,mid,red))
    return col*(0.85+0.3*fbm(u,3,2,4)[:,None])
def t_ribs(freq,axis=2,depth=0.35,inner=None):
    def f(u,n,c):
        if inner: c=inner(u,n,c)
        r=0.5+0.5*np.sign(np.sin(u[:,axis]*freq))
        return c*(1-depth+depth*r[:,None])
    return f
def t_knurl(u,n,c):
    a=np.arctan2(u[:,1],u[:,0])
    k=(np.sin(a*24+u[:,2]*5)>0)^(np.sin(a*24-u[:,2]*5)>0)
    return c*(0.75+0.35*k[:,None])
def t_holes(u,n,c):
    """Tec-9 barrel shroud: rows of round cooling holes."""
    a=np.arctan2(u[:,1],u[:,0]);z=u[:,2]
    ga=(a/(2*np.pi)*10)%1-0.5;gz=(z/1.6)%1-0.5
    hole=(ga*ga*4+gz*gz*4)<0.32
    return np.where(hole[:,None],c*0.12,c)
def t_tube(u,n,c):
    """Firework mortar wrap: red paper, gold stars, yellow bands, a blue stripe."""
    a=np.arctan2(u[:,1],u[:,0]);z=u[:,2]
    col=np.broadcast_to(np.array([0.70,0.08,0.07]),(len(z),3)).copy()
    band=((z%14)<2.0);col[band]=[0.78,0.55,0.08]
    stripe=((z%14)>5.5)&((z%14)<6.6);col[stripe]=[0.12,0.10,0.10]
    sa=(a/(2*np.pi)*9)%1-0.5;sz=((z+3.5)%7)/7-0.5
    r=np.hypot(sa*1.1,sz);th=np.arctan2(sz,sa)
    star=(r<0.23*(0.55+0.45*np.cos(5*th)))&~band&~stripe
    col[star]=[1.0,0.86,0.30]
    return col*(0.88+0.24*fbm(u,1.5,2,8)[:,None])
def t_paper(u,n,c):
    return c*(0.9+0.2*fbm(u,1.2,2,6)[:,None])

def label(text,size,bg,fg,sub=None,band=None):
    """A printed label as an image for planar decals."""
    W,H=size[0]*16,size[1]*16;im=Image.new('RGB',(W,H),bg);d=ImageDraw.Draw(im)
    if band: d.rectangle((0,int(H*0.70),W,H),fill=band)
    f=ImageFont.truetype(FONT,int(H*(0.46 if sub else 0.62)))
    d.text((W/2,H*(0.38 if sub else 0.5)),text,fill=fg,font=f,anchor='mm')
    if sub:
        f2=ImageFont.truetype(FONT,int(H*0.18))
        d.text((W/2,H*0.85),sub,fill=bg if band else fg,font=f2,anchor='mm')
    return im

# ---------------------------------------------------------------- materials
BLUED=Mat((34,38,48),spec=1.6,shine=30,tex=t_blued,metal=True)
BLUED_HI=Mat((60,66,80),spec=1.8,shine=50,tex=t_blued,metal=True)
PARK=Mat((40,40,42),spec=0.5,shine=14,tex=t_blued,metal=True)
HOLES=Mat((44,44,46),spec=0.6,shine=16,tex=t_holes,metal=True)
POLY=Mat((30,30,32),spec=0.25,shine=12,edge=0.6)
GRIP=Mat((32,30,30),spec=0.2,shine=10,tex=t_ribs(7.0,1,0.25),edge=0.5)
WALNUT=Mat((120,70,38),spec=0.35,shine=18,tex=t_wood((70,36,18),(150,92,48)))
FOREND=Mat((120,70,38),spec=0.3,shine=16,tex=t_ribs(3.0,2,0.3,t_wood((74,38,20),(150,92,48))))
SKIN=Mat((196,132,98),spec=0.15,shine=12,tex=t_skin,shade=(1.0,0.7,0.65),edge=0.3)
FLANNEL=Mat((150,30,26),spec=0.05,shine=6,tex=t_flannel,edge=0.2)
BRASS=Mat((214,170,80),spec=1.0,shine=50,metal=True)
GOLD=Mat((236,184,72),spec=1.4,shine=40,metal=True,tex=lambda u,n,c:c*(0.9+0.2*fbm(u,0.6,2,11)[:,None]))
GOLD_DARK=Mat((170,112,40),spec=1.2,shine=30,metal=True)
RUBY=Mat((200,20,40),spec=1.5,shine=80,emit=0.35)
SHELLRED=Mat((178,28,24),spec=0.5,shine=24,tex=t_ribs(9,2,0.12))
BORE=Mat((8,8,10),spec=0.0,shine=1,edge=0.0)
TUBE=Mat((180,30,24),spec=0.25,shine=14,tex=t_tube,edge=0.4)
GOLDPAPER=Mat((230,190,60),spec=0.6,shine=20)
CAPBLACK=Mat((26,26,28),spec=0.4,shine=20)
TAPE=Mat((120,122,128),spec=0.45,shine=16,metal=True,tex=lambda u,n,c:c*(0.85+0.3*fbm(u,2,2,2)[:,None]))
PVC=Mat((226,224,214),spec=0.5,shine=30,edge=0.5)
LIGHTER=Mat((200,40,30),spec=0.6,shine=30)
ORANGE=Mat((226,112,24),spec=0.45,shine=24)
DRILLGRIP=Mat((34,32,30),spec=0.3,shine=10,tex=t_ribs(6,1,0.2))
REDTRIM=Mat((190,40,30))
CAGE=Mat((24,24,26),spec=0.8,shine=30,metal=True)
COPPER=Mat((200,110,60),spec=1.2,shine=40,metal=True)
ALUM=Mat((26,26,30),spec=1.1,shine=40,tex=t_knurl,metal=True)
ALUM_SMOOTH=Mat((30,30,34),spec=1.3,shine=50,metal=True)
SWITCH=Mat((60,60,64),spec=0.6)
LENS=Mat((255,236,180),emit=0.9,spec=0,rim=0,edge=0)
CARD=Mat((176,132,82),spec=0.1,shine=6,tex=t_paper,edge=0.5)

# ---------------------------------------------------------------- hands
def finger(base,dirs,lens,r,mat=SKIN):
    parts=[];p=np.asarray(base,float)
    for d,l,k in zip(dirs,lens,(1.0,0.9,0.8)):
        q=p+norm(d)*l
        parts+=capsule(p,q,r*k,r*k*0.92,mat,segs=14)
        p=q
    return parts

def hand_under(c,R=np.eye(3),s=1.0,curl=1.0,elbow=(-12,-30,14)):
    """elbow is in the same space as c, where the sleeve runs off screen."""
    """Left hand cupped under a tube, fingers wrapping up the left side, thumb
    along the right. Local axes: +z along the gun, +x right."""
    P=[sphere(1,SKIN,c=(0,-2.6,0),scale=(3.1,1.6,4.0))]
    for i,z in enumerate((-2.6,-0.9,0.8,2.4)):
        L=(1.5,1.3,1.1) if i not in (0,3) else (1.3,1.1,0.9)
        P+=finger((-2.2,-2.4,z),[(-0.6,0.8,0),(0.1,1,0),(0.6,0.8*curl,0)],L,0.72 if i<3 else 0.62)
    P+=finger((2.2,-2.0,-2.8),[(0.5,0.6,0.6),(0.2,0.8,0.6)],(2.0,1.8),0.8)
    e=R.T@((np.asarray(elbow,float)-np.asarray(c,float))/s)
    w=np.array([0.3,-3.6,-4.8]);cuff=w+norm(e-w)*3.2
    P+=capsule((0.3,-3.0,-2.5),w,2.5,2.6,SKIN)+capsule(w,cuff,2.6,2.8,SKIN)+capsule(cuff,e,3.9,4.8,FLANNEL)
    return group(P,R,c,s)

def hand_grip(c,R=np.eye(3),s=1.0,elbow=(7,-25,-7),trigger=True):
    """Right hand round a pistol grip that runs down -y. The back of the hand
    faces the viewer, fingers wrap round the front and the thumb lies along the
    left side pointing forward."""
    P=[sphere(1,SKIN,c=(0.6,-2.5,-1.6),scale=(2.2,3.4,1.6))]
    for i,y in enumerate((-1.2,-3.0,-4.7,-6.2)):
        if i==0 and trigger:
            P+=finger((1.4,y,-0.2),[(0.2,0,1),(-0.5,-0.2,0.8)],(1.9,1.4),0.62)
            continue
        P+=finger((1.6,y,0.0),[(0.1,-0.05,1),(-0.9,-0.05,0.3),(-0.8,0,-0.6)],(2.0,1.6,1.1),0.66 if i<3 else 0.56)
    P+=finger((-1.6,0.2,-1.6),[(-0.2,0.3,1),(0,0.2,1)],(2.4,1.8),0.72)
    e=R.T@((np.asarray(elbow,float)-np.asarray(c,float))/s)
    w=np.array([0.8,-4.6,-3.4]);cuff=w+norm(e-w)*3.2
    P+=capsule((0.8,-3.0,-2.4),w,2.4,2.5,SKIN)+capsule(w,cuff,2.5,2.8,SKIN)+capsule(cuff,e,3.9,4.7,FLANNEL)
    return group(P,R,c,s)

def pose(parts,rx=0,ry=0,rz=0,t=(0,0,0),pivot=(0,0,0)):
    p=np.asarray(pivot,float)
    moved=group(parts if isinstance(parts,list) else [parts],None,-p)
    return group(moved,rot(rx,ry,rz),np.asarray(t,float)+p)

# ---------------------------------------------------------------- guns
# Each gun is built in its own frame: x right, y up, z down the barrel, origin
# at the back of the action. hands=False leaves the hands off for pickups.
def ranch_pump(pump=0.0,hands=True):
    """12-gauge pump with a walnut forend. pump 0..1 racks the forend back."""
    P=[box(4.6,5.8,20,BLUED,c=(0,0,10),bevel=0.5),
       box(1.4,0.6,18,BLUED_HI,c=(0,3.1,10)),
       box(0.3,2.0,6.5,BORE,c=(2.32,0.9,10.5)),
       box(0.9,0.5,1.2,PARK,c=(0,3.2,1.2))]
    if pump>0.3: P+=cylinder(1.0,1.0,3.0,SHELLRED,c=(0.6,1.1,9.0),R=rot(0,90,0))
    P+=cylinder(1.25,1.2,52,BLUED,c=(0,1.4,19))
    P+=cylinder(0.6,0.6,0.3,BORE,c=(0,1.4,70.8))
    P.append(sphere(0.35,BRASS,c=(0,2.75,70)))
    P+=cylinder(1.1,1.1,44,BLUED,c=(0,-1.4,19))
    P+=cylinder(1.3,1.3,1.4,PARK,c=(0,-1.4,62))
    P.append(box(1.6,0.7,30,BLUED,c=(0,0.1,35)))
    z0=28-pump*9
    P+=cylinder(2.5,2.4,17,FOREND,c=(0,-1.2,z0),segs=32)
    P+=cylinder(1.6,1.5,1.0,PARK,c=(0,-1.2,z0+17))
    P.append(box(5.2,5.2,9,WALNUT,c=(0,-2.4,-4),bevel=1.2))
    P.append(box(1.4,4,7,BLUED,c=(0,-4.6,6),bevel=0.4))
    if not hands:   # the pickup gets its full stock
        P.append(extrude([(-6,-5),(-6,0.6),(-36,-1.5),(-36,-9.5),(-24,-8),(-6,-5)],4.4,WALNUT,axis='x'))
        P.append(box(4.8,8.4,1.4,Mat((30,24,22)),c=(0,-5.5,-36.5)))
        return P
    return P+hand_under((0,-0.4,z0+8.5),s=1.3,elbow=(-13,-30,z0+4))

def coach_gun(open_=0.0,loaded=True,hand='forend'):
    """Side-by-side coach gun with outside hammers. open_ is the break angle in
    degrees; hand is 'forend', 'shells' (holding two), 'push' or None."""
    B=[]
    for x in (-1.3,1.3):
        B+=cylinder(1.3,1.22,48,BLUED,c=(x,0,8))
        B+=cylinder(0.95,0.95,0.2,BORE,c=(x,0,55.95))
        B+=cylinder(0.98,0.98,0.2,BORE,c=(x,0,7.9))
        if loaded:
            B+=cylinder(1.1,1.1,0.25,BRASS,c=(x,0,7.75))
            B+=cylinder(0.35,0.35,0.3,BRASS,c=(x,0,7.6))
    B.append(box(0.9,1.0,46,BLUED_HI,c=(0,1.1,31)))
    B.append(sphere(0.32,BRASS,c=(0,1.75,54.5)))
    B+=cylinder(2.7,2.4,16,FOREND,c=(0,-1.6,10),segs=32,start=180,sweep=180)
    B.append(box(5.4,1.0,16,WALNUT,c=(0,-1.6,18)))
    hinge=np.array([0,-2.2,8.0])
    if hand=='forend': B+=hand_under((0,-1.4,18),s=1.3,elbow=(-13,-30,10))
    out=pose(B,rx=open_,pivot=hinge)
    R=[box(5.6,4.6,8.4,BLUED,c=(0,-0.6,3.8),bevel=0.6),
       box(4.0,2.4,6,BLUED,c=(0,-3.8,4),bevel=0.5),
       box(1.2,3.6,6,BLUED,c=(0,-5.6,5),bevel=0.3),
       box(5.6,5.2,9,WALNUT,c=(0,-2.2,-4.5),bevel=1.3)]
    for x in (-1.5,1.5):
        R+=capsule((x,0.6,-0.6),(x*1.15,2.4,-2.2),0.45,0.38,BLUED_HI,segs=10)
        R.append(sphere(0.7,BLUED_HI,c=(x*1.15,2.5,-2.4),scale=(1,0.6,1)))
    if hand is None:
        R.append(extrude([(-8,-5.5),(-8,0.4),(-30,-2.5),(-30,-10),(-20,-8.5)],4.6,WALNUT,axis='x'))
    if hand in ('shells','push'):
        d=3.0 if hand=='shells' else 0.4
        Rm=rot(open_,0,0)
        tip=Rm@(np.array([0,0,7.6])-hinge)+hinge
        S=[]
        for x in (-1.3,1.3):
            S+=cylinder(1.08,1.08,6.5,SHELLRED,c=(x,0,0))
            S+=cylinder(1.12,1.12,1.3,BRASS,c=(x,0,-1.3))
        R+=group(S,Rm,tip+Rm@np.array([0,0,-6.5-d]))
        hc=tip+Rm@np.array([-3.4,-2.2,-5.5-d])
        R+=hand_under(hc,R=Rm@rot(0,30,-55),s=0.95,elbow=(-16,-30,8))
    return out+R

def nine(slide=0.0,hands=True):
    """A worn 9mm service pistol: slide, frame, black grip and the right hand."""
    z=-slide*2.6
    P=[box(2.9,3.1,21,BLUED,c=(0,-1.55,10.5+z),bevel=0.45),
       box(1.6,0.25,15,BORE,c=(0,0.05,12+z)),
       box(0.5,0.8,0.8,BLUED_HI,c=(-0.8,0.3,0.8+z)),box(0.5,0.8,0.8,BLUED_HI,c=(0.8,0.3,0.8+z)),
       box(0.5,0.9,0.7,BLUED_HI,c=(0,0.3,20+z)),
       box(0.3,1.2,3.2,BORE,c=(1.46,-1.0,8+z))]
    P+=cylinder(0.75,0.75,3.0,BLUED_HI,c=(0,-1.2,18.6))
    P+=cylinder(0.42,0.42,0.2,BORE,c=(0,-1.2,21.5))
    P+=[box(2.7,1.9,17,PARK,c=(0,-4.0,10.5),bevel=0.35),
        box(1.0,1.6,1.6,BLUED_HI,c=(0,-0.6,-0.4+z*0.5))]
    P.append(extrude([(0.6,-3.0),(5.4,-3.0),(4.4,-15.5),(-0.6,-15.5),(-1.4,-6.0)],3.1,GRIP,axis='x'))
    P.append(extrude([(5.0,-4.6),(10.2,-4.6),(10.2,-5.3),(9.6,-7.8),(6.0,-7.8),(5.0,-6.2)],1.0,PARK,axis='x'))
    if hands: P+=hand_grip((0.4,-4.2,2.2),s=1.2,elbow=(7,-24,-8))
    return P

def tec9(hands=True):
    """Tec-9: square receiver, perforated barrel shroud, magazine ahead of the
    trigger. The left hand holds the magazine, the right the grip."""
    P=[box(3.0,3.8,16,PARK,c=(0,-1.9,8),bevel=0.35),
       box(2.0,0.5,10,BORE,c=(0,0.02,8)),
       box(0.4,1.3,4,BORE,c=(1.52,-1.2,7))]
    P+=cylinder(0.5,0.5,1.6,BLUED_HI,c=(-1.5,-1.2,4.0),R=rot(0,-90,0))
    P.append(sphere(0.65,BLUED_HI,c=(-3.2,-1.2,4.0)))
    P+=cylinder(1.6,1.6,12,HOLES,c=(0,-1.6,16))
    P+=cylinder(0.7,0.7,2.6,BLUED_HI,c=(0,-1.6,28))
    P+=cylinder(0.4,0.4,0.2,BORE,c=(0,-1.6,30.5))
    P.append(box(0.6,1.2,0.8,BLUED_HI,c=(0,0.4,27)))
    P.append(pose(box(1.7,15,3.2,PARK,c=(0,-7.5,0),bevel=0.3),rx=-8,t=(0,-3.4,12.5)))
    P.append(extrude([(0,-3.2),(4.6,-3.2),(3.6,-14),(-0.8,-14)],2.8,GRIP,axis='x'))
    P.append(extrude([(4.6,-3.4),(9.6,-3.4),(9.6,-4.0),(8.8,-6.4),(5.2,-6.4)],0.9,PARK,axis='x'))
    if hands:
        P+=hand_grip((0.3,-4.4,1.8),s=1.2,elbow=(7,-26,-7))
        P+=hand_under((0,-13.5,13.2),R=rot(84,0,0),s=1.2,elbow=(-10,-32,1))
    return P

def firework_launcher(hands=True):
    """Rotary Fest special: a firework mortar tube duct-taped to a PVC frame,
    with a barbecue lighter for a trigger."""
    P=cylinder(4.2,4.2,56,TUBE,c=(0,0,0),caps=False,segs=36)
    P+=cylinder(4.45,4.45,1.6,CAPBLACK,c=(0,0,-0.8),segs=36)
    P+=cylinder(3.7,3.7,0.2,BORE,c=(0,0,55.9),segs=36)
    P+=cylinder(4.4,4.4,2.0,GOLDPAPER,c=(0,0,54),caps=False,segs=36)
    for z in (6,24,42):
        P+=cylinder(4.38,4.38,3.0,TAPE,c=(0,0,z),caps=False,segs=36)
    P+=cylinder(1.1,1.1,34,PVC,c=(0,-5.4,4))
    P+=capsule((0,-5.4,10),(0,-15,9),1.3,1.3,PVC)
    P+=capsule((0,-5.4,30),(0,-14,31),1.3,1.3,PVC)
    P+=capsule((0,-4.3,8),(0,-5.0,22),0.9,0.9,TAPE)                    # tape wrap to the tube
    P+=cylinder(0.6,0.6,16,LIGHTER,c=(0.0,-4.6,10))
    P.append(box(1.4,2.6,4,LIGHTER,c=(0,-6.8,11.5),bevel=0.3))
    P+=cylinder(0.35,0.2,3,TAPE,c=(0,-4.6,26))
    if hands:
        P+=hand_grip((0.0,-6.4,8.6),s=1.25,elbow=(7,-27,-4))
        P+=hand_under((0,-9.5,31),R=rot(84,0,0),s=1.2,elbow=(-14,-31,14))
    return P

def bug_zapper(glow=1.0,hands=True):
    """A backyard bug zapper bolted onto a cordless drill: orange housing, a
    blue UV tube in a wire cage and two copper prongs at the front."""
    P=[box(4.4,5.0,13,ORANGE,c=(0,-1.5,4),bevel=1.0),
       box(4.6,1.2,10,POLY,c=(0,-4.4,4),bevel=0.3)]
    P.append(extrude([(-1.0,-4.0),(4.0,-4.0),(3.2,-14),(-1.8,-14)],3.4,DRILLGRIP,axis='x'))
    P.append(box(5.8,3.2,7.2,POLY,c=(0,-15.4,1.0),bevel=0.6))
    P.append(box(5.0,0.6,6.0,REDTRIM,c=(0,-13.6,1.0)))
    P+=cylinder(3.8,3.8,1.2,CAGE,c=(0,-1.0,10.4))
    uv=Mat((130,180,255),emit=0.5+0.45*glow,spec=0,rim=0,edge=0)
    P+=cylinder(1.6,1.6,15,uv,c=(0,-1.0,11))
    for i in range(10):
        a=math.radians(i*36+18)
        P+=cylinder(0.2,0.2,15,CAGE,c=(3.8*math.cos(a),-1.0+3.8*math.sin(a),11),caps=False,segs=6)
    for z in (11.2,15,19,22.8,26):
        P+=cylinder(3.95,3.95,0.5,CAGE,c=(0,-1.0,z),caps=False,segs=30)
    P+=cylinder(3.8,1.0,1.8,CAGE,c=(0,-1.0,26))
    for x in (-0.9,0.9):
        P+=capsule((x*0.4,-1.0,27.4),(x,-1.0,31.5),0.28,0.2,COPPER,segs=8)
    if hands:
        P+=hand_grip((0.1,-5.8,1.4),s=1.25,elbow=(8,-25,-7))
        P+=hand_under((0,-3.6,7.5),s=1.15,elbow=(-13,-25,2))
    return P

def maglite():
    """Four-cell black aluminium flashlight, lens lit."""
    P=cylinder(1.75,1.75,26,ALUM,c=(0,0,0),caps=False,segs=28)
    P+=cylinder(1.85,1.85,2.0,ALUM_SMOOTH,c=(0,0,-2.0),segs=28)
    P+=cylinder(1.9,2.9,4.0,ALUM_SMOOTH,c=(0,0,26),caps=False,segs=28)
    P+=cylinder(2.9,2.9,3.4,ALUM_SMOOTH,c=(0,0,30),segs=28)
    P+=cylinder(2.5,2.5,0.3,LENS,c=(0,0,33.3),segs=28)
    P.append(box(0.9,0.4,1.4,SWITCH,c=(0,1.85,22)))
    return P

def gold_cannon(hands=True):
    """The Gold Cannon: a short fat gold barrel with a flared muzzle, ring
    bands, coin studs and a ruby, carried low in both hands."""
    P=cylinder(5.0,4.4,34,GOLD,c=(0,0,0),caps=True,segs=36)
    P+=cylinder(4.4,6.2,5,GOLD,c=(0,0,34),caps=False,segs=36)
    P+=cylinder(6.2,6.2,1.4,GOLD_DARK,c=(0,0,39),segs=36)
    P+=cylinder(3.2,3.2,0.3,BORE,c=(0,0,40.3),segs=36)
    for z in (4,14,26):
        P+=cylinder(5.0-0.6*z/34+0.45,5.0-0.6*z/34+0.45,2.0,GOLD_DARK,c=(0,0,z),segs=36)
    P.append(sphere(1.3,RUBY,c=(0,5.0,9),scale=(1,0.7,1.4)))
    for i in range(8):
        a=math.radians(i*45+22.5)
        P.append(sphere(0.6,GOLD_DARK,c=(4.9*math.cos(a),4.9*math.sin(a),20),scale=(1,1,0.5)))
    P+=cylinder(2.2,2.2,6,GOLD_DARK,c=(0,0,-6))
    P.append(sphere(2.6,GOLD,c=(0,0,-7)))
    if hands:
        P+=hand_grip((3.8,-6,6),s=1.3,elbow=(11,-22,-6),trigger=False)
        P+=hand_under((-1.0,-4.2,22),R=rot(0,0,-30),s=1.3,elbow=(-15,-22,8))
    return P

# ---------------------------------------------------------------- poses
# Each XF maps gun space to camera space for one weapon; k is recoil/kick.
XF={
 'pump':  lambda m,k=0: pose(m,rx=-7-k*8,ry=-6,t=(3.2,-13.0+k*0.8,12.5-k*2.2)),
 'coach': lambda m,k=0: pose(m,rx=-6-k*9,ry=-5,t=(3.0,-12.6+k*0.8,12.0-k*2.2)),
 'coachopen': lambda m,k=0: pose(m,rx=-6-k,ry=-8+k*0.2,t=(3.0+k*0.05,-12.6+k*0.2,12.0+k*0.3)),
 'nine':  lambda m,k=0: pose(m,rx=-4-k*7,ry=-3,t=(1.6,-7.6+k*0.5,11.5-k*1.4)),
 'tec':   lambda m,k=0: pose(m,rx=-4-k*4,ry=-4,t=(2.0,-8.4+k*0.3,13.0-k*0.9)),
 'launcher':lambda m,k=0: pose(m,rx=-4-k*6,ry=-9,t=(9.4,-10.0+k*0.6,11.0-k*3.0)),
 'zapper':lambda m,k=0: pose(m,rx=-5-k*3,ry=-5,t=(3.0,-8.6,10.5-k*1.2)),
 'gold':  lambda m,k=0: pose(m,rx=-5-k*6,ry=-4,t=(2.6,-13.5+k,14-k*2)),
}
MUZZLE={'pump':(0,1.4,72),'coach':(0,0,57),'nine':(0,-1.2,22),'tec':(0,-1.6,31),
        'launcher':(0,0,57),'zapper':(0,-1.0,32),'gold':(0,0,41)}

def look(d,up=(0,1,0)):
    """Rotation whose +z points along d."""
    z=norm(d);x=norm(np.cross(up,z));y=np.cross(z,x)
    return np.stack([x,y,z],axis=1)

MAG_POSES={0:((8.5,-9.5,15),(-0.35,0.55,0.75)),1:((11,-6.5,12),(0.15,0.9,0.35)),
           2:((5,-11.5,23),(-0.5,0.15,0.85)),3:((-1,-14,21),(-0.85,-0.1,0.5))}
def maglite_held(swing=0):
    """The Mag-Lite in the right hand. swing: 0 ready, 1 wound up, 2 strike,
    3 follow-through. Hand positions and pointing directions are in camera space."""
    pos,d=MAG_POSES[swing]
    R=look(d);pos=np.asarray(pos,float)
    elbow=np.array([14,-44,12])
    hand=hand_grip((0,0,6),R=rot(90,0,0),s=1.25,trigger=False,elbow=R.T@(elbow-pos))
    return group(maglite()+hand,R,pos-R@np.array([0,0,6]))

# ---------------------------------------------------------------- 2D effects
def flash_image(kind,size,seed=0):
    """Painted muzzle flash or spark burst on a transparent float RGBA tile."""
    r=np.random.default_rng(seed);W=H=size
    img=np.zeros((H,W,4));yy,xx=np.mgrid[0:H,0:W];cx=cy=(size-1)/2
    d=np.hypot(xx-cx,yy-cy)/(size/2);ang=np.arctan2(yy-cy,xx-cx)
    if kind in ('fire','shotgun'):
        spikes=np.zeros_like(d)
        for k in range(7 if kind=='fire' else 10):
            a=r.uniform(-np.pi,np.pi);w=r.uniform(0.12,0.3);L=r.uniform(0.6,1.0)
            da=np.angle(np.exp(1j*(ang-a)))
            spikes=np.maximum(spikes,np.clip(1-np.abs(da)/w,0,1)*np.clip(1-d/L,0,1))
        core=np.clip(1-d/0.42,0,1)
        v=np.clip(core*1.4+spikes*1.1,0,1)
        col=np.stack([np.ones_like(v),0.55+0.45*v,0.15+0.75*v**2],-1)
    elif kind=='spark':
        v=np.clip(1-d/0.35,0,1)**1.5
        for k in range(30):
            a=r.uniform(-np.pi,np.pi);L=r.uniform(0.35,1.0)
            da=np.angle(np.exp(1j*(ang-a)))
            v=np.maximum(v,np.clip(1-np.abs(da)/0.05,0,1)*np.clip(1-np.abs(d-L*0.8)/0.18,0,1)*r.uniform(0.6,1))
        hue=r.choice([0,1,2])
        tint=[(1.0,0.75,0.35),(1.0,0.5,0.4),(0.8,1.0,0.5)][hue]
        col=np.stack([np.full_like(v,tint[0]),tint[1]+(1-tint[1])*v,tint[2]+(1-tint[2])*v],-1)
    elif kind=='zap':
        v=np.clip(1-d/0.5,0,1)**2
        for k in range(6):
            a=r.uniform(-np.pi,np.pi);pts=[(cx,cy)]
            for s in range(8):
                L=(s+1)/8*size*0.48
                pts.append((cx+np.cos(a)*L+r.normal(0,size*0.04),cy+np.sin(a)*L+r.normal(0,size*0.04)))
            im=Image.new('L',(W,H),0);dr=ImageDraw.Draw(im);dr.line(pts,fill=255,width=max(2,size//40))
            v=np.maximum(v,np.asarray(im.filter(ImageFilter.GaussianBlur(size/90)),float)/255)
        col=np.stack([0.3+0.45*v**2,0.55+0.35*v**1.5,np.ones_like(v)],-1)
    elif kind=='gold':
        v=np.clip(1-d/0.6,0,1)**1.4
        rays=np.clip(np.cos(ang*8)*0.5+0.5,0,1)**6*np.clip(1-d,0,1)
        v=np.clip(v+rays*0.8,0,1)
        col=np.stack([np.ones_like(v),0.82+0.18*v,0.35+0.6*v**2],-1)
    img[...,:3]=col;img[...,3]=np.clip(v*1.6,0,1)
    return img

# ---------------------------------------------------------------- output
CAM=Cam(W=CANVAS[0],H=CANVAS[1],ss=SS);CAM.cy=210*SS
SHEET=[]

def project(p):
    x,y,z=p;return (CAM.cx+CAM.f*x/z)/SS,(CAM.cy-CAM.f*y/z/CAM.aspect)/SS

def view(meshes):
    return crisp(shrink(render(meshes,CAM),SS))

def flash_at(gun,k,kind,size,seed):
    marker=Mesh([MUZZLE[gun]],[(0,1,0)],np.zeros((0,3),int),BORE)
    x,y=project(XF[gun]([marker],k)[0].v[0])
    img=np.zeros((CANVAS[1],CANVAS[0],4));f=flash_image(kind,size,seed)
    x0=int(round(x-size/2));y0=int(round(y-size/2))
    xs=slice(max(x0,0),min(x0+size,CANVAS[0]));ys=slice(max(y0,0),min(y0+size,CANVAS[1]))
    img[ys,xs]=f[ys.start-y0:ys.stop-y0,xs.start-x0:xs.stop-x0]
    return crisp(img,edge=1.0,cut=0.35)

def save_view(img,name):
    im=to_image(img);SHEET.append((name,im,True))
    if PREVIEW: return
    c,bb=crop(im)
    save_sprite(c,OUT/(name+'.png'),(160-bb[0],247-bb[1]))

def save_world(im,name):
    """Pickups: offset at the bottom centre like the other sprites."""
    c,bb=crop(im);SHEET.append((name,c,False))
    if PREVIEW: return
    save_sprite(c,OUT/(name+'.png'),(c.width//2,c.height-2))

def V(gun,k,parts): return lambda: view(XF[gun](parts,k))
def F(gun,k,kind,size,seed): return lambda: flash_at(gun,k,kind,size,seed)

VIEWS={
 'mag':[('LWMLA0',lambda:view(maglite_held(0))),('LWMLB0',lambda:view(maglite_held(1))),
        ('LWMLC0',lambda:view(maglite_held(2))),('LWMLD0',lambda:view(maglite_held(3)))],
 'nine':[('LWNNA0',lambda:view(XF['nine'](nine(0),0))),('LWNNB0',lambda:view(XF['nine'](nine(1),1))),
         ('LWNNC0',lambda:view(XF['nine'](nine(0.5),0.4))),('LWNFA0',F('nine',1,'fire',70,3))],
 'pump':[('LWPUA0',lambda:view(XF['pump'](ranch_pump(0),0))),('LWPUB0',lambda:view(XF['pump'](ranch_pump(0.5),0.35))),
         ('LWPUC0',lambda:view(XF['pump'](ranch_pump(1.0),0.2))),('LWPUD0',lambda:view(XF['pump'](ranch_pump(0.25),0.6))),
         ('LWPFA0',F('pump',0,'shotgun',110,5)),('LWPFB0',F('pump',0,'fire',80,6))],
 'coach':[('LWCGA0',lambda:view(XF['coach'](coach_gun(0),0))),('LWCGB0',lambda:view(XF['coach'](coach_gun(0),1))),
          ('LWCGC0',lambda:view(XF['coachopen'](coach_gun(12),8))),('LWCGD0',lambda:view(XF['coachopen'](coach_gun(34,False),20))),
          ('LWCGE0',lambda:view(XF['coachopen'](coach_gun(34,False,'shells'),22))),
          ('LWCGF0',lambda:view(XF['coachopen'](coach_gun(34,True,'push'),22))),
          ('LWCGG0',lambda:view(XF['coachopen'](coach_gun(14),10))),('LWCGH0',lambda:view(XF['coach'](coach_gun(0),0.15))),
          ('LWCGI0',F('coach',0,'shotgun',130,8)),('LWCGJ0',F('coach',0,'fire',96,9))],
 'tec':[('LWTCA0',lambda:view(XF['tec'](tec9(),0))),('LWTCB0',lambda:view(XF['tec'](tec9(),1))),
        ('LWTFA0',F('tec',1,'fire',72,11)),('LWTFB0',F('tec',0,'fire',64,12))],
 'launcher':[('LWFLA0',lambda:view(XF['launcher'](firework_launcher(),0))),('LWFLB0',lambda:view(XF['launcher'](firework_launcher(),1))),
             ('LWFFA0',F('launcher',1,'spark',120,13)),('LWFFB0',F('launcher',1,'fire',100,14)),
             ('LWFFC0',F('launcher',0.6,'spark',90,15)),('LWFFD0',F('launcher',0.3,'spark',60,16))],
 'zapper':[('LWBZA0',lambda:view(XF['zapper'](bug_zapper(1),0))),('LWBZB0',lambda:view(XF['zapper'](bug_zapper(0.2),1))),
           ('LWBFA0',F('zapper',1,'zap',64,17)),('LWBFB0',F('zapper',1,'zap',56,18))],
 'gold':[('LWGCA0',lambda:view(XF['gold'](gold_cannon(),0))),('LWGCB0',lambda:view(XF['gold'](gold_cannon(),0.3))),
         ('LWGFA0',F('gold',0.3,'gold',150,19)),('LWGFB0',F('gold',0.3,'gold',110,20))],
}


# ---------------------------------------------------------------- pickups
WCAM=Cam(W=360,H=240,ss=SS);WCAM.cy=120*SS
def world(parts,px_per_cm,tilt=-18,spin=90,roll=0):
    """Side view for a pickup lying on the floor: px_per_cm sets its size at the
    sprite's double detail (the actors draw at Scale 0.5)."""
    D=1500.0
    WCAM.f=px_per_cm*D*SS
    obj=pose(pose(parts,ry=spin,rz=roll),rx=tilt)
    vs=np.concatenate([m.v for m in obj]);c=(vs.max(0)+vs.min(0))/2
    obj=group(obj,None,(-c[0],-c[1],D))
    img=render(obj,WCAM,light=(-0.5,0.8,-0.45),edges=SS*0.6)
    return to_image(crisp(shrink(img,SS)))

def clip_mag():
    P=[box(2.4,12,3.4,PARK,c=(0,0,0),bevel=0.35),box(2.6,1.2,3.8,POLY,c=(0,-6.4,0),bevel=0.3)]
    P+=cylinder(0.48,0.48,1.6,BRASS,c=(0,6.3,-0.4))
    P.append(sphere(0.48,BRASS,c=(0,6.3,1.2),scale=(1,1,1.4)))
    return pose(P,rz=-62)

def decal_box(size,mat,front,top=None):
    """Cardboard box with a printed front (and optional top) label image."""
    w,h,d=size
    b=box(w,h,d,mat,bevel=0.25)
    F=Mat(mat.color*255,spec=0.15,shine=8,tex=t_image(front,(-w/2,h/2,-d/2-0.01),(1,0,0),(0,-1,0),(w,h)),edge=0.5)
    P=[b,box(w*0.999,h*0.999,0.05,F,c=(0,0,-d/2-0.03))]
    if top is not None:
        T=Mat(mat.color*255,spec=0.15,tex=t_image(top,(-w/2,h/2+0.02,d/2),(1,0,0),(0,0,-1),(w,d)),edge=0.5)
        P.append(box(w*0.999,0.05,d*0.999,T,c=(0,h/2+0.03,0)))
    return P

def shells(n=4):
    P=[]
    for i in range(n):
        x=(i-(n-1)/2)*2.4
        S=cylinder(1.05,1.05,5.4,SHELLRED,c=(0,0,-2.7))+cylinder(1.1,1.1,1.5,BRASS,c=(0,0,-4.2))
        P+=pose(S,ry=90+(i%2)*14-7,t=(0,0,x*1.05))
    return P

def aerial_shell():
    P=cylinder(3.5,3.5,10,TUBE,c=(0,0,0),segs=32)
    P+=cylinder(3.6,3.6,1.6,GOLDPAPER,c=(0,0,10),segs=32)
    P+=capsule((0,0,11.6),(0.6,0,15),0.35,0.3,Mat((40,150,60)),segs=8)
    return pose(P,rx=-90)

def battery():
    P=cylinder(1.7,1.7,5.0,Mat((20,20,22),spec=0.8,shine=30),c=(0,0,0),segs=24)
    P+=cylinder(1.72,1.72,1.8,Mat((200,130,50),spec=1.2,shine=40,metal=True),c=(0,0,5.0),segs=24)
    P+=cylinder(0.5,0.5,0.4,Mat((200,200,205),spec=1.4,metal=True),c=(0,0,6.8),segs=12)
    return pose(P,rx=-90)

def car_battery():
    lab=label('12V',(20,9),(20,20,22),(230,200,60),sub='HEAVY DUTY',band=(190,30,30))
    P=decal_box((26,17,17),Mat((34,34,36),spec=0.4,shine=14),lab)
    for x,col in ((-8.5,(190,30,30)),(8.5,(40,40,44))):
        P+=cylinder(1.2,1.0,1.6,Mat((170,170,175),spec=1.3,metal=True),c=(x,8.5,-4),R=rot(-90,0,0))
        P+=cylinder(1.6,1.6,0.6,Mat(col),c=(x,8.6,-4),R=rot(-90,0,0))
    P.append(box(14,1.0,3,Mat((40,40,44)),c=(0,8.9,3)))
    return P

def fanny_pack():
    teal=Mat((20,150,150),spec=0.4,shine=14,tex=t_paper)
    P=[sphere(1,teal,scale=(13,6.5,4.2))]
    P.append(sphere(1,Mat((140,40,160),spec=0.4,shine=14),c=(0,-1.4,-2.2),scale=(9,3.6,2.6)))
    P+=capsule((-6,1.8,-4.15),(6,1.8,-4.15),0.35,0.35,Mat((235,235,235),spec=1.2,metal=True),segs=8)
    P+=capsule((-13,0.5,0),(-22,-3,2),1.0,1.0,POLY)+capsule((13,0.5,0),(22,-3,2),1.0,1.0,POLY)
    P.append(box(3.4,2.4,1.2,Mat((240,200,40)),c=(-22.5,-3.2,2)))
    return P

def firework_crate():
    lab=label('FIREWORKS',(30,12),(200,30,30),(255,220,60),sub='ROTARY FEST 2002',band=(25,25,90))
    P=decal_box((30,16,18),CARD,lab)
    for i,(x,z) in enumerate(((-9,-3),(-3,3),(3,-4),(9,2),(-6,5),(6,6))):
        P+=group(aerial_shell(),None,(x,8,z))
    return P

PICKUPS={
 'pump':  [('LWPPA0',lambda:world(ranch_pump(0,hands=False),0.85))],
 'coach': [('LWCPA0',lambda:world(coach_gun(0,hand=None),0.95))],
 'nine':  [('LWNPA0',lambda:world(nine(0,hands=False),1.7))],
 'tec':   [('LWTPA0',lambda:world(tec9(hands=False),1.6))],
 'launcher':[('LWFPA0',lambda:world(firework_launcher(hands=False),1.0))],
 'zapper':[('LWBPA0',lambda:world(bug_zapper(1,hands=False),1.6))],
 'gold':  [('LWGPA0',lambda:world(gold_cannon(hands=False),1.5,tilt=-14))],
 'ammo':  [('LWA1A0',lambda:world(clip_mag(),3.2,spin=70)),
           ('LWA2A0',lambda:world(decal_box((12,7,8),CARD,label('9MM',(12,7),(230,210,170),(150,20,20),sub='50 ROUNDS',band=(150,20,20))),3.0,spin=-25)),
           ('LWA3A0',lambda:world(shells(4),3.0,spin=20)),
           ('LWA4A0',lambda:world(decal_box((15,8,9),Mat((40,90,50),spec=0.15,tex=t_paper),label('12 GA',(15,8),(40,90,50),(250,220,90),sub='BUCKSHOT',band=(230,190,40))),2.8,spin=-25)),
           ('LWA5A0',lambda:world(aerial_shell(),3.2,spin=0)),
           ('LWA6A0',lambda:world(firework_crate(),1.7,spin=-25)),
           ('LWA7A0',lambda:world([m for i,x in enumerate((-5.4,-1.8,1.8,5.4)) for m in group(battery(),None,(x,0,0))],2.8,spin=-20)),
           ('LWA8A0',lambda:world(car_battery(),1.7,spin=-25)),
           ('LWA9A0',lambda:world(fanny_pack(),2.0,spin=-15))],
}

# ---------------------------------------------------------------- projectiles
def fx_image(kind,size,seed,stage=0.0):
    r=np.random.default_rng(seed);H=W=size
    yy,xx=np.mgrid[0:H,0:W];c=(size-1)/2
    d=np.hypot(xx-c,yy-c)/(size/2);ang=np.arctan2(yy-c,xx-c)
    img=np.zeros((H,W,4))
    if kind=='shell':           # the firework shell in flight: hot core, sparks
        v=np.clip(1-d/0.38,0,1)**1.3
        for k in range(18):
            px,py=r.normal(0,0.35,2);rr=np.hypot(xx/(size/2)-1-px,yy/(size/2)-1-py)
            v=np.maximum(v,np.clip(1-rr/0.07,0,1)*r.uniform(0.5,1))
        col=np.stack([np.ones_like(v),0.75+0.25*v,0.35+0.6*v],-1)
    elif kind=='burst':         # starburst: three colours of stars on trails
        v=np.zeros_like(d);col=np.zeros((H,W,3))
        R0=0.35+0.55*stage
        palette=[(1.0,0.25,0.2),(0.35,1.0,0.35),(1.0,0.85,0.3),(0.5,0.6,1.0)]
        for k in range(40):
            a=r.uniform(-np.pi,np.pi);L=R0*r.uniform(0.75,1.0)
            cc=np.array(palette[k%4])
            da=np.angle(np.exp(1j*(ang-a)))
            trail=np.clip(1-np.abs(da)/0.05,0,1)*np.clip(1-np.abs(d-L*0.7)/(L*0.32),0,1)*0.85
            px,py=np.cos(a)*L,np.sin(a)*L
            star=np.clip(1-np.hypot(xx/(size/2)-1-px,yy/(size/2)-1-py)/0.075,0,1)**0.7
            s=np.maximum(trail,star)*(1-stage*0.35)
            col=np.where((s>v)[...,None],cc*(0.6+0.4*s[...,None])+0.3*s[...,None],col);v=np.maximum(v,s)
        core=np.clip(1-d/(0.2*(1-stage)+0.01),0,1)*(1-stage)
        col=np.where((core>v)[...,None],np.array([1,0.95,0.8]),col);v=np.maximum(v,core)
    elif kind=='zapball':
        f=flash_image('zap',size,seed);return f
    elif kind=='zaphit':
        f=flash_image('zap',size,seed);f[...,3]*=(1-stage*0.7);return f
    img[...,:3]=col;img[...,3]=np.clip(v*1.5,0,1)
    return img

FX={
 'fx':[('LWFSA0',lambda:fx_image('shell',48,1)),('LWFSB0',lambda:fx_image('shell',48,2)),
       ('LWFXA0',lambda:fx_image('burst',150,3,0.0)),('LWFXB0',lambda:fx_image('burst',190,3,0.45)),
       ('LWFXC0',lambda:fx_image('burst',220,3,0.85)),
       ('LWBSA0',lambda:fx_image('zapball',60,4)),('LWBSB0',lambda:fx_image('zapball',60,5)),
       ('LWBXA0',lambda:fx_image('zaphit',70,6,0)),('LWBXB0',lambda:fx_image('zaphit',90,7,0.2)),
       ('LWBXC0',lambda:fx_image('zaphit',110,8,0.4)),('LWBXD0',lambda:fx_image('zaphit',120,9,0.6)),
       ('LWBXE0',lambda:fx_image('zaphit',120,10,0.85))],
}

def save_fx(img,name):
    im=to_image(crisp(img,edge=1.0,cut=0.3));c=im
    SHEET.append((name,c,False))
    if PREVIEW: return
    save_sprite(c,OUT/(name+'.png'),(c.width//2,c.height//2))

def contact_sheet():
    bg=Image.new('RGBA',CANVAS,(0,0,0,255))
    g=np.linspace(0,1,CANVAS[1])[:,None,None]
    sky=np.array([200,70,40]);ground=np.array([150,80,45])
    arr=np.where(g<0.48,sky*(0.6+0.4*g/0.48),ground*(0.7+0.3*(g-0.48)))
    bg=Image.fromarray(np.broadcast_to(arr,(CANVAS[1],CANVAS[0],3)).astype(np.uint8)).convert('RGBA')
    cols=4;rows=(len(SHEET)+cols-1)//cols
    sheet=Image.new('RGBA',(CANVAS[0]*cols//2,CANVAS[1]*rows//2))
    for i,(n,im,full) in enumerate(SHEET):
        b=bg.copy()
        if full: b.alpha_composite(im)
        else:
            k=max(1,min(3,int(min(CANVAS[0]*0.8/im.width,CANVAS[1]*0.8/im.height))))
            im=im.resize((im.width*k,im.height*k),Image.NEAREST)
            b.alpha_composite(im,((CANVAS[0]-im.width)//2,(CANVAS[1]-im.height)//2))
        ImageDraw.Draw(b).text((8,8),n,fill=(255,255,255,255))
        sheet.paste(b.resize((CANVAS[0]//2,CANVAS[1]//2)),((i%cols)*CANVAS[0]//2,(i//cols)*CANVAS[1]//2))
    out=Path(tempfile.gettempdir())/'larrys-mind-weapons.png'
    sheet.save(out);print('contact sheet',out)

if __name__=='__main__':
    keys=set(sys.argv[1:])
    for group_name,frames in VIEWS.items():
        if keys and group_name not in keys: continue
        for name,fn in frames:
            save_view(fn(),name);print(name,flush=True)
    for group_name,items in PICKUPS.items():
        if keys and group_name not in keys and 'pickups' not in keys: continue
        for name,fn in items:
            save_world(fn(),name);print(name,flush=True)
    for group_name,items in FX.items():
        if keys and group_name not in keys: continue
        for name,fn in items:
            save_fx(fn(),name);print(name,flush=True)
    if PREVIEW or os.environ.get('SHEET'): contact_sheet()
