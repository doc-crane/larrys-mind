"""A tiny software renderer for the first-person weapons and their pickups.

Every weapon is built from simple 3D parts (boxes, cylinders, extruded side
profiles, spheres for knuckles) and rendered with a z-buffer, smooth normals,
a warm key light from the upper left and a cool rim from the right, at four
times the final size. The result is shrunk, cut to a hard alpha edge and
reduced to its own 256-colour palette, the same way the digitized Doom guns
were made. weaponart.py describes the guns; this file only knows how to draw.
"""
import math,struct,zlib
import numpy as np
from PIL import Image
import shapely
from shapely.geometry import Polygon

# ---------------------------------------------------------------- vectors
def norm(v):
    v=np.asarray(v,float);n=np.linalg.norm(v,axis=-1,keepdims=True)
    return v/np.maximum(n,1e-9)

def rot(rx=0,ry=0,rz=0):
    """Rotation matrix, degrees. X pitches the muzzle up, Y yaws it right, Z rolls."""
    a,b,c=map(math.radians,(rx,ry,rz))
    X=np.array([[1,0,0],[0,math.cos(a),-math.sin(a)],[0,math.sin(a),math.cos(a)]])
    Y=np.array([[math.cos(b),0,math.sin(b)],[0,1,0],[-math.sin(b),0,math.cos(b)]])
    Z=np.array([[math.cos(c),-math.sin(c),0],[math.sin(c),math.cos(c),0],[0,0,1]])
    return Y@X@Z

# ---------------------------------------------------------------- meshes
class Mesh:
    """Triangles with per-vertex normals and the object-space position that
    textures are painted from, so wood grain stays put when the gun moves."""
    def __init__(s,v,n,f,mat,uvw=None):
        s.v=np.asarray(v,float);s.n=norm(n);s.f=np.asarray(f,int);s.mat=mat
        s.uvw=s.v.copy() if uvw is None else np.asarray(uvw,float)
    def moved(s,R=None,t=(0,0,0),scale=1.0):
        R=np.eye(3) if R is None else R
        m=Mesh(s.v*scale@R.T+np.asarray(t,float),s.n@R.T,s.f,s.mat,s.uvw)
        return m
    def __add__(s,o):
        return [s,o] if isinstance(o,Mesh) else [s]+o

def group(parts,R=None,t=(0,0,0),scale=1.0):
    out=[]
    for p in parts:
        out.extend(group(p,R,t,scale) if isinstance(p,list) else [p.moved(R,t,scale)])
    return out

def flat(v,f,mat):
    """Split faces so every triangle gets its own flat normal (hard edges)."""
    v=np.asarray(v,float);f=np.asarray(f,int)
    tri=v[f];nrm=norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]))
    return Mesh(tri.reshape(-1,3),np.repeat(nrm,3,axis=0),np.arange(len(f)*3).reshape(-1,3),mat)

def box(sx,sy,sz,mat,c=(0,0,0),bevel=0.0):
    """Axis box centred on c. A small bevel catches the light on its edges."""
    if bevel>0:
        prof=[(-sx/2+bevel,-sy/2),(sx/2-bevel,-sy/2),(sx/2,-sy/2+bevel),(sx/2,sy/2-bevel),
              (sx/2-bevel,sy/2),(-sx/2+bevel,sy/2),(-sx/2,sy/2-bevel),(-sx/2,-sy/2+bevel)]
        return extrude(prof,sz,mat,axis='z').moved(t=(c[0],c[1],c[2]-sz/2))
    x,y,z=sx/2,sy/2,sz/2
    v=[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)]
    f=[(0,2,1),(0,3,2),(4,5,6),(4,6,7),(0,1,5),(0,5,4),(3,7,6),(3,6,2),(0,4,7),(0,7,3),(1,2,6),(1,6,5)]
    return flat(v,f,mat).moved(t=c)

def extrude(prof,depth,mat,axis='x'):
    """Extrude a 2D outline. axis='x': outline is (z,y) and depth runs across x,
    centred (a side profile of a gun); axis='z': outline is (x,y) and depth runs
    along +z from 0."""
    poly=shapely.geometry.polygon.orient(Polygon(prof).buffer(0),1.0)
    tris=shapely.constrained_delaunay_triangles(poly)
    pts=list(poly.exterior.coords)[:-1]
    d0,d1=(-depth/2,depth/2) if axis=='x' else (0,depth)
    def P(a,b,d): return (d,b,a) if axis=='x' else (a,b,d)
    def Nn(a,b,d): return (d,b,a) if axis=='x' else (a,b,d)
    V=[];N=[];F=[]
    for t in tris.geoms:
        c=list(t.exterior.coords)[:3]
        for d,s in ((d0,-1),(d1,1)):
            i=len(V);V+=[P(*c[0],d),P(*c[1],d),P(*c[2],d)];N+=[Nn(0,0,s)]*3;F.append((i,i+1,i+2))
    for k in range(len(pts)):
        a,b=pts[k],pts[(k+1)%len(pts)]
        ea,eb=b[0]-a[0],b[1]-a[1];l=math.hypot(ea,eb) or 1
        on=(eb/l,-ea/l)   # outward for a counter-clockwise outline
        i=len(V);V+=[P(*a,d0),P(*b,d0),P(*b,d1),P(*a,d1)];N+=[Nn(*on,0)]*4;F+=[(i,i+1,i+2),(i,i+2,i+3)]
    return Mesh(V,N,F,mat)

def cylinder(r0,r1,length,mat,segs=28,caps=True,c=(0,0,0),R=None,smooth=True,start=0,sweep=360):
    """Truncated cone along +z from c, radius r0 at the start and r1 at the end."""
    V=[];N=[];F=[];U=[]
    slope=(r0-r1)/max(length,1e-6)
    for i in range(segs+1):
        a=math.radians(start+sweep*i/segs);ca,sa=math.cos(a),math.sin(a)
        for z,r in ((0,r0),(length,r1)):
            V.append((r*ca,r*sa,z));N.append((ca,sa,slope));U.append((a,0,z))
    for i in range(segs):
        a,b=2*i,2*i+2
        F+=[(a,b,b+1),(a,b+1,a+1)]
    m=Mesh(V,N,F,mat,uvw=[(math.cos(u[0])*1.0,math.sin(u[0])*1.0,u[2]) for u in U])
    parts=[m]
    if caps:
        for z,r,s in ((0,r0,-1),(length,r1,1)):
            if r<=0: continue
            cv=[(0,0,z)]+[(r*math.cos(math.radians(start+sweep*i/segs)),r*math.sin(math.radians(start+sweep*i/segs)),z) for i in range(segs+1)]
            cf=[(0,i+1,i+2) if s>0 else (0,i+2,i+1) for i in range(segs)]
            parts.append(Mesh(cv,[(0,0,s)]*len(cv),cf,mat))
    return group(parts,R,c)

def sphere(r,mat,c=(0,0,0),segs=20,rings=12,scale=(1,1,1),R=None):
    V=[];F=[]
    for j in range(rings+1):
        th=math.pi*j/rings
        for i in range(segs+1):
            ph=2*math.pi*i/segs
            V.append((math.sin(th)*math.cos(ph),math.cos(th),math.sin(th)*math.sin(ph)))
    for j in range(rings):
        for i in range(segs):
            a=j*(segs+1)+i;b=a+segs+1
            F+=[(a,a+1,b+1),(a,b+1,b)]
    V=np.asarray(V);sc=np.asarray(scale)*r
    m=Mesh(V*sc,V/np.asarray(scale),F,mat,uvw=V*sc)
    return m.moved(R,c)

def capsule(p0,p1,r0,r1,mat,segs=20):
    """A finger or a limb: a cone between two points with round ends."""
    p0=np.asarray(p0,float);p1=np.asarray(p1,float);d=p1-p0;L=np.linalg.norm(d)
    z=d/L;x=norm(np.cross([0,1,0.0001],z));y=np.cross(z,x)
    R=np.stack([x,y,z],axis=1)
    return [*cylinder(r0,r1,L,mat,segs=segs,caps=False,R=R,c=p0),
            sphere(r0,mat,c=p0,segs=segs,rings=10),sphere(r1,mat,c=p1,segs=segs,rings=10)]

# ---------------------------------------------------------------- materials
def vnoise(p,scale,seed=0):
    """Smooth value noise on 3D points."""
    q=np.asarray(p,float)*scale+seed*17.17
    i=np.floor(q);f=q-i;f=f*f*(3-2*f)
    def h(o):
        k=i+o
        return (np.sin(k[...,0]*127.1+k[...,1]*311.7+k[...,2]*74.7)*43758.5453)%1.0
    out=0
    for dx in (0,1):
        for dy in (0,1):
            for dz in (0,1):
                w=(f[...,0] if dx else 1-f[...,0])*(f[...,1] if dy else 1-f[...,1])*(f[...,2] if dz else 1-f[...,2])
                out=out+w*h(np.array([dx,dy,dz]))
    return out

def fbm(p,scale,oct=3,seed=0):
    s=0;a=0.5;tot=0
    for o in range(oct):
        s=s+a*vnoise(p,scale*2**o,seed+o);tot+=a;a*=0.5
    return s/tot

def t_image(img,origin,du,dv,size):
    """Planar decal: object point origin+du*a+dv*b maps to image (a,b) in 0..1."""
    arr=np.asarray(img.convert('RGB'),float)/255;H,W=arr.shape[:2]
    o=np.asarray(origin,float);du=np.asarray(du,float);dv=np.asarray(dv,float)
    def f(u,n,c):
        q=u-o;a=(q@du)/(du@du)/size[0];b=(q@dv)/(dv@dv)/size[1]
        x=np.clip((a*W).astype(int),0,W-1);y=np.clip((b*H).astype(int),0,H-1)
        inside=((a>=0)&(a<1)&(b>=0)&(b<1))[:,None]
        return np.where(inside,arr[y,x],c)
    return f

class Mat:
    def __init__(s,color,spec=0.2,shine=20,tex=None,emit=0.0,rim=1.0,metal=False,shade=(0.75,0.8,1.0),edge=1.0):
        s.color=np.asarray(color,float)/255;s.spec=spec;s.shine=shine;s.tex=tex;s.emit=emit;s.rim=rim;s.metal=metal
        s.shade=np.asarray(shade,float);s.edge=edge

# ---------------------------------------------------------------- renderer
class Cam:
    """Doom's view: 90 degrees across 320 columns. The engine stretches weapon
    sprites 1.2x tall, so the projection squashes y by the same amount."""
    def __init__(s,W=640,H=400,ss=4,fov=90,aspect=1.2):
        s.W,s.H,s.ss=W,H,ss
        s.f=(W/2)/math.tan(math.radians(fov/2))*ss
        s.cx=W*ss/2;s.cy=H*ss/2;s.aspect=aspect

def render(meshes,cam,light=(-0.55,0.75,-0.55),key=(1.0,0.93,0.82),rimc=(0.45,0.55,0.75),amb=0.28,fill=0.18,edges=None):
    if edges is None: edges=cam.ss*0.75
    W,H=cam.W*cam.ss,cam.H*cam.ss
    zb=np.full((H,W),np.inf);nb=np.zeros((H,W,3));ub=np.zeros((H,W,3));mb=np.full((H,W),-1,int);pb=np.zeros((H,W,3))
    mats=[]
    for m in meshes:
        if m.mat not in mats: mats.append(m.mat)
        mid=mats.index(m.mat)
        v=m.v;z=v[:,2]
        sx=cam.cx+cam.f*v[:,0]/z;sy=cam.cy-cam.f*v[:,1]/z/cam.aspect
        for tri in m.f:
            a,b,c=tri
            if z[a]<=1 or z[b]<=1 or z[c]<=1: continue
            xs=np.array([sx[a],sx[b],sx[c]]);ys=np.array([sy[a],sy[b],sy[c]])
            x0=max(int(math.floor(xs.min())),0);x1=min(int(math.ceil(xs.max())),W-1)
            y0=max(int(math.floor(ys.min())),0);y1=min(int(math.ceil(ys.max())),H-1)
            if x0>x1 or y0>y1: continue
            den=(ys[1]-ys[2])*(xs[0]-xs[2])+(xs[2]-xs[1])*(ys[0]-ys[2])
            if abs(den)<1e-9: continue
            gx,gy=np.meshgrid(np.arange(x0,x1+1)+0.5,np.arange(y0,y1+1)+0.5)
            w0=((ys[1]-ys[2])*(gx-xs[2])+(xs[2]-xs[1])*(gy-ys[2]))/den
            w1=((ys[2]-ys[0])*(gx-xs[2])+(xs[0]-xs[2])*(gy-ys[2]))/den
            w2=1-w0-w1
            inside=(w0>=-1e-6)&(w1>=-1e-6)&(w2>=-1e-6)
            if not inside.any(): continue
            # perspective-correct interpolation
            iz=np.array([1/z[a],1/z[b],1/z[c]])
            wz=w0*iz[0]+w1*iz[1]+w2*iz[2]
            zz=1/wz
            sub=zb[y0:y1+1,x0:x1+1]
            ok=inside&(zz<sub)
            if not ok.any(): continue
            k0=w0*iz[0]*zz;k1=w1*iz[1]*zz;k2=w2*iz[2]*zz
            sub[ok]=zz[ok]
            n=(k0[...,None]*m.n[a]+k1[...,None]*m.n[b]+k2[...,None]*m.n[c])
            u=(k0[...,None]*m.uvw[a]+k1[...,None]*m.uvw[b]+k2[...,None]*m.uvw[c])
            p=(k0[...,None]*v[a]+k1[...,None]*v[b]+k2[...,None]*v[c])
            nb[y0:y1+1,x0:x1+1][ok]=n[ok];ub[y0:y1+1,x0:x1+1][ok]=u[ok]
            pb[y0:y1+1,x0:x1+1][ok]=p[ok];mb[y0:y1+1,x0:x1+1][ok]=mid
    img=np.zeros((H,W,4));eb=np.zeros((H,W))
    L=norm(light)
    for mid,mat in enumerate(mats):
        sel=mb==mid
        if not sel.any(): continue
        n=norm(nb[sel]);p=pb[sel];u=ub[sel]
        vdir=norm(-p)
        # two-sided: flip normals that face away from the viewer
        back=np.einsum('ij,ij->i',n,vdir)<0;n[back]*=-1
        col=np.broadcast_to(mat.color,(len(n),3)).copy()
        if mat.tex is not None: col=mat.tex(u,n,col)
        dif=np.clip(n@L,0,1)[:,None]
        fl=np.clip(n@norm((0.7,-0.1,-0.7)),0,1)[:,None]
        hv=norm(L+vdir);sp=np.clip(np.einsum('ij,ij->i',n,hv),0,1)**mat.shine
        rim=(1-np.clip(np.einsum('ij,ij->i',n,vdir),0,1))**3*np.clip(n@norm((1,0.2,0)),0,1)
        lit=col*(amb*mat.shade+dif*np.asarray(key)+fl*fill*np.asarray(rimc))
        spc=(np.asarray(key)*(col if mat.metal else 1.0))*(mat.spec*sp)[:,None]
        out=lit+spc+rim[:,None]*np.asarray(rimc)*0.55*mat.rim
        if mat.metal:
            # a simple desert-sunset environment reflected in metal: dark ground,
            # a hot horizon band, a dusky sky
            r=-vdir+2*np.einsum('ij,ij->i',n,vdir)[:,None]*n
            ry=r[:,1]
            env=np.where(ry[:,None]<-0.02,np.array([0.16,0.11,0.09])*(1+ry[:,None]*0.6),
                np.where(ry[:,None]<0.22,np.array([1.0,0.72,0.45]),np.array([0.42,0.40,0.52])+0.3*(1-ry[:,None])))
            out=out+env*col*mat.spec*0.9
        out=np.where(out<0.78,out,0.78+0.22*(1-np.exp(-(out-0.78)*4)))
        out=out*(1-mat.emit)+col*mat.emit
        img[sel,:3]=out;img[sel,3]=1
        eb[sel]=mat.edge
    # crisp edges: where the surface normal turns sharply, the side facing the
    # light gets a bright bevel line and the other side a dark one
    if edges:
        nn=norm(np.where(mb[...,None]>=0,nb,0))
        w=max(1,int(edges))
        for dx,dy in ((w,0),(0,w)):
            sh=np.roll(np.roll(nn,dy,0),dx,1)
            crease=(np.einsum('ijk,ijk->ij',nn,sh)<0.8)&(mb>=0)&(np.roll(np.roll(mb,dy,0),dx,1)>=0)
            lum=np.clip(nn@L,0,1)
            img[...,:3]+=(crease*(lum-0.45)*0.5*eb)[...,None]
    # contact shading: darken pixels whose neighbour is much nearer (crevices)
    zz=np.where(np.isinf(zb),1e9,zb)
    for dx,dy in ((3,0),(-3,0),(0,3),(0,-3)):
        sh=np.roll(np.roll(zz,dy,0),dx,1)
        occ=np.clip((zz-sh)/18.0,0,1)*(img[...,3]>0)
        img[...,:3]*=1-0.10*occ[...,None]
    return np.clip(img,0,1)

def shrink(img,ss):
    """Box-filter down by ss with premultiplied alpha."""
    H,W=img.shape[0]//ss,img.shape[1]//ss
    a=img[...,3:4];pm=img[...,:3]*a
    pm=pm[:H*ss,:W*ss].reshape(H,ss,W,ss,3).mean(axis=(1,3))
    aa=a[:H*ss,:W*ss].reshape(H,ss,W,ss,1).mean(axis=(1,3))
    rgb=pm/np.maximum(aa,1e-6)
    return np.concatenate([rgb,aa],axis=2)

def crisp(img,edge=0.62,cut=0.5):
    """Hard alpha at the cut, and the outermost ring darkened like a hand-cleaned sprite."""
    a=img[...,3]>=cut
    out=img.copy();out[...,3]=a.astype(float)
    inner=a.copy()
    for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
        inner&=np.roll(np.roll(a,dy,0),dx,1)
    ring=a&~inner
    out[ring,:3]*=edge
    return out

def to_image(img):
    return Image.fromarray((np.clip(img,0,1)*255+0.5).astype(np.uint8),'RGBA')

def add_glow(img,color,center,radius,strength=1.0):
    """Additive light (muzzle flash, zapper glow) on a float RGBA image."""
    H,W=img.shape[:2];yy,xx=np.mgrid[0:H,0:W]
    d=np.hypot(xx-center[0],yy-center[1])/radius
    g=np.clip(1-d,0,1)**2*strength
    img[...,:3]=np.clip(img[...,:3]+g[...,None]*np.asarray(color)/255,0,1)
    img[...,3]=np.maximum(img[...,3],np.clip(g*1.4,0,1))
    return img

def save_sprite(im,path,offset,colors=255):
    """Paletted PNG (index 255 = transparent) with a grAb offset chunk."""
    alpha=im.getchannel('A').point(lambda v:255 if v>=128 else 0)
    rgb=Image.new('RGB',im.size,(0,0,0));rgb.paste(im.convert('RGB'),mask=alpha)
    q=rgb.quantize(colors,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE)
    pal=(q.getpalette()+[0]*768)[:colors*3]+[255,0,255]*(256-colors)
    q.putpalette(pal)
    arr=np.array(q);arr[np.array(alpha)==0]=255
    q=Image.fromarray(arr.astype(np.uint8),'P');q.putpalette(pal)
    q.save(path,transparency=255)
    data=path.read_bytes()
    chunk=b'grAb'+struct.pack('>ii',*offset)
    data=data[:33]+struct.pack('>I',8)+chunk+struct.pack('>I',zlib.crc32(chunk))+data[33:]
    path.write_bytes(data)

def crop(im):
    bb=im.getchannel('A').point(lambda v:255 if v>=128 else 0).getbbox()
    return im.crop(bb),bb
