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

def hidden_door(layer,doors,rect,z,tag,hint,wall,light=160):
    """A zero-height panel that opens on use. Only the gold seams give it away."""
    layer(box(*rect),z,z,light,FLOOR,ROOF,wall,id=tag)
    doors[tag]=(hint,0)
    HIDDEN.add(tag)

def gold_room(layer,obj,x,y,z=0,w=448,h=352,facing=90):
    """Room centred on (x,y). The entrance tunnel must butt onto one wall."""
    a,b,X,Y=x-w//2,y-h//2,x+w//2,y+h//2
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
