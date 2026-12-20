"""The gold room. Every map hides one: a vault of coins with dancers throwing
gold in the air and the Gold Cannon (the superweapon) on a pedestal.
"""
from shapely.geometry import box

# Door tags that open a hidden panel. Their lines are flagged secret so the
# automap does not give them away.
HIDDEN=set()
# Sectors with these wall textures paint every face from their own side.
OWN_WALLS={'LMGOLDW'}
GOLD,FLOOR,ROOF='LMGOLDW','LMGOLDF','LMVELV'

def hidden_door(layer,doors,rect,z,tag,hint,wall,light=160,*,floor=FLOOR,roof=ROOF):
    """A zero-height panel that opens on use. Only the gold seams give it away."""
    layer(box(*rect),z,z,light,floor,roof,wall,id=tag)
    doors[tag]=(hint,0)
    HIDDEN.add(tag)

def closet(layer,obj,doors,door,room,z,tag,hint,wall,items,floor='RMDECK',roof='RMDECK',c=128,light=200,*,match_door=False):
    """A Doom-style secret closet: an off-shade panel, a small room, a reward."""
    hidden_door(layer,doors,door,z,tag,hint,wall,light,
                floor=floor if match_door else FLOOR,roof=roof if match_door else ROOF)
    layer(box(*room),z,z+c,light,floor,roof,wall,special=1024)
    for x,y,t in items:obj(x,y,t)

def lift(layer,sign,rect,face,z,c,tag,floor,roof,light=200):
    """A use-activated lift: the hazard chevrons give it away."""
    layer(box(*rect),z,c,light,floor,roof,'LMLIFTF',id=tag)
    sign(*face,None,(62,tag,32,70))

def beyond(side,a,b,X,Y,cx,cy,depth,half):
    if side=='W':return (a-depth,cy-half,a,cy+half)
    if side=='E':return (X,cy-half,X+depth,cy+half)
    if side=='S':return (cx-half,b-depth,cx+half,b)
    return (cx-half,Y,cx+half,Y+depth)

def gold_room(layer,obj,x,y,z=0,w=448,h=352,facing=90,inner=None,side='W',doors=None,tag=0):
    """Room centred on (x,y). The entrance tunnel must butt onto one wall.
    inner: a second secret behind a ruby panel on the given side, either a
    megasphere vault ('mega') or the VIP room ('vip')."""
    a,b,X,Y=x-w//2,y-h//2,x+w//2,y+h//2
    if inner:
        door=beyond(side,a,b,X,Y,x,y,16,32)
        hidden_door(layer,doors,door,z,tag,'LMGOLDX',GOLD,240)
        da,db,dX,dY=door
        if inner=='mega':
            r=beyond(side,da,db,dX,dY,(da+dX)/2,(db+dY)/2,176,88)
            layer(box(*r),z,z+160,255,FLOOR,ROOF,GOLD,special=1024)
            mx,my=(r[0]+r[2])/2,(r[1]+r[3])/2
            layer(box(mx-32,my-32,mx+32,my+32),z+24,z+160,255,FLOOR,ROOF,GOLD)
            obj(mx,my,83)
            for dx,dy in [(-56,-56),(56,-56),(-56,56),(56,56)]:obj(mx+dx,my+dy,12063)
        else:
            vip(layer,obj,side,door,z)
    def part(r,f,c,l=236,**kw):layer(box(*r),f,c,l,FLOOR,ROOF,GOLD,**kw)
    part((a,b,X,Y),z,z+208,232,special=1024)
    # Coin drifts along the walls and a stepped pedestal for the cannon.
    for r in [(a,b,a+80,b+64),(X-80,b,X,b+64),(a,Y-64,a+80,Y),(X-80,Y-64,X,Y)]:
        part(r,z+16,z+208,224)
    part((x-72,y-72,x+72,y+72),z+16,z+208,248)
    part((x-44,y-44,x+44,y+44),z+32,z+208,255)
    obj(x,y,12064,facing)
    for dx,dy in [(-28,-58),(28,-58)]:obj(x+dx,y+dy,2047,facing)
    # Dancers between the drifts and the pedestal.
    kinds=[12060,12061,12062,12061,12060,12062]
    spots=[(-w//2+120,-h//2+110),(w//2-120,-h//2+110),(-w//2+120,h//2-110),(w//2-120,h//2-110),
           (-w//2+64,0),(w//2-64,0)]
    for (dx,dy),k in zip(spots,kinds):obj(x+dx,y+dy,k,facing)
    for dx,dy in [(-w//2+40,-h//2+32),(w//2-40,-h//2+32),(-w//2+40,h//2-32),(w//2-40,h//2-32),
                  (-104,-96),(104,-96),(-104,96),(104,96),(0,-112),(0,112),(-160,40),(160,-40),
                  (-160,-40),(160,40),(-48,-120),(48,120)]:
        obj(x+dx,y+dy,12063,facing)


def vip(layer,obj,side,door,z):
    """Behind the ruby panel: the dancers throw coins at you and chant."""
    da,db,dX,dY=door
    r=beyond(side,da,db,dX,dY,(da+dX)/2,(db+dY)/2,384,256)
    a,b,X,Y=r;cx,cy=(a+X)/2,(b+Y)/2
    layer(box(*r),z,z+224,255,FLOOR,ROOF,GOLD,special=1024)
    # Raised stage at the far end, facing the door.
    dx,dy={'W':(-1,0),'E':(1,0),'S':(0,-1),'N':(0,1)}[side]
    sx,sy=cx+dx*120,cy+dy*120
    if dx:stage=(sx-56,cy-216,sx+56,cy+216)
    else:stage=(cx-216,sy-56,cx+216,sy+56)
    layer(box(*stage),z+24,z+224,255,FLOOR,ROOF,GOLD)
    face={'W':0,'E':180,'S':90,'N':270}[side]
    for k,t in enumerate([-160,-96,-32,32,96,160]):
        px,py=(sx,cy+t) if dx else (cx+t,sy)
        obj(px,py,12065+(k%2),face)
    bx,by=cx+dx*176,cy+dy*176
    obj(bx,by,12067,face,height=118)
    obj(cx,cy,12068,face)
    obj(cx-dx*80,cy-dy*80,83,face)
    for t in (-200,-120,120,200):
        for u in (-60,40):
            px,py=(cx+u*dx*-1+0,cy+t) if dx else (cx+t,cy+u*dy*-1)
            obj(px,py,12063,face)
