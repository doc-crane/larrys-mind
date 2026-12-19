"""Environmental hazards, one set per map. They follow Doom's rules: they hurt
or shove anything that walks into them, players and enemies alike, and each
one gives itself away before it bites (glow, sparks, signs, a bell).

The map scripts call these after building their own geometry. Line specials
that have to exist at map load (floor scrollers) go in `statics`, and the
compiler in level.py hangs each one on a free line. `risers` maps a sector tag
to the wall scroller the compiler puts on every step riser inside that tag.
The actors live at the end of mod/ZSCRIPT under "Hazards".
"""
from shapely.geometry import box

statics=[]
risers={}

def scroll_floor(tag,dx=0.0,dy=0.0,carry=True):
    """Boom conveyor: scroll the floor and (optionally) carry things on it.
    Speeds are map units per tic; the engine packs them as 128 + 32*speed."""
    statics.append(dict(special=223,arg0=tag,arg1=0,arg2=2 if carry else 0,
                        arg3=128+round(32*dx),arg4=128+round(32*dy)))

# ---------------------------------------------------------------- Woodfield
ESC_UP,ESC_DOWN,RAIL_UP,RAIL_DOWN=90,91,92,93
BELT=2.0   # units per tic, the speed of the old push in ShiftRadio
def escalators(obj):
    """The Center Court pair climbs east from x=400 to x=784, 8 units per
    24-unit step. Treads and handrails move with the belt, the risers rise
    on the up lane and sink on the down lane, and real entry lights stand at
    both ends of each lane: a green arrow where you get on, a red bar where
    you must not."""
    scroll_floor(ESC_UP,BELT);scroll_floor(ESC_DOWN,-BELT)
    scroll_floor(RAIL_UP,BELT,carry=False);scroll_floor(RAIL_DOWN,-BELT,carry=False)
    rise=round(64*BELT*8/24)
    risers[ESC_UP]=dict(special=102,arg0=rise,arg1=4)     # Scroll_Texture_Up
    risers[ESC_DOWN]=dict(special=103,arg0=rise,arg1=4)   # Scroll_Texture_Down
    for x,ang in [(380,0),(800,180)]:
        obj(x,146,12070 if x<500 else 12071,ang)
        obj(x,-146,12071 if x<500 else 12070,ang)

def wet_ring(layer,obj,octagon,x,y,r,z,c,floor,signs):
    """Mopped tile round a fountain: the spray keeps it slick (low friction,
    like Boom ice but milder). Janitor signs stand at the edge. Call before
    the pool itself so the basin draws over the middle."""
    layer(octagon(x,y,r),z,c,239,floor,'WFGLASS','WFPLAZA',frictionfactor=0.97,movefactor=0.022)
    for sx,sy in signs:obj(x+sx,y+sy,12074,270)

# ---------------------------------------------------------------- Arizona
def arizona(layer,obj):
    """Copper country: a slag pour pit between the refinery's north pillars,
    glowing and flickering, deep enough to stand in and burn. The medkit
    against the north wall sits in it."""
    from shapely.geometry import box as _box
    layer(_box(1012,396,1164,512),-16,160,232,'LAVA1','RMDECK','RMPIPE',
          damageamount=10,damageinterval=32,hurtmonsters=True,special=81)
    for x,y in [(1050,430),(1130,490)]:obj(x,y,12076)

# ---------------------------------------------------------------- Elk Grove
def village(layer,obj,sign):
    """Warehouse road: last night's storm dropped a service line into a puddle,
    and the puddle is live. At dock 01 the cardboard baler is cycling with
    the shells still inside it."""
    from shapely.geometry import box as _box
    from shapely.geometry import Polygon
    from math import cos,sin,pi
    rim=[(1640+r*cos(2*pi*i/12),660+0.85*r*sin(2*pi*i/12)) for i,r in
         enumerate([78,64,72,58,70,82,66,74,60,76,68,80])]
    layer(Polygon([(round(x),round(y)) for x,y in rim]),0,640,206,'FWATER1','F_SKY1','ILBRICK',
          damageamount=8,damageinterval=16,hurtmonsters=True,special=65,lightfloor=-56)
    obj(1574,690,12072,0)
    # Baler chamber inside the dock bay: a crusher ceiling on tag 70.
    layer(_box(1600,860,1710,924),0,128,190,'RMDECK','LMBALR','LMBALR',id=70)
    sign(1600,924,1710,924,'LMBALS')
    obj(1655,868,12075,90,arg0=70,arg1=12,arg2=10)

# ---------------------------------------------------------------- Rotary Fest
def fest(obj,xy):
    """Three bumper cars run loose in the arena. The swing ride needs no
    placement: TiltRide in mod/ZSCRIPT is the hazard."""
    for p in [(270,170),(270,60),(225,130)]:obj(*xy(*p),12073,0)
