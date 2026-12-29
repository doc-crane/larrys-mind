"""Dead Air: the video dating detour (27). The club (25) is club.py.

Each grid unit is 128 map units, north toward smaller y. The dating show
works entirely on use doors.
"""
from gridkit import G, S, WALL
from home import panel
from secret import gold_room

LEAD, SMOKE, RACER, WINE = 12001, 12003, 12004, 12005
COP, CART, BRO, WENCH = 12100, 12101, 12102, 12104
SHOTGUN, CHAINGUN, SHELLS, AMMO = 82, 2002, 2049, 2048
KIT, ARMOR, CAKE, GOLD = 2012, 2018, 12040, 12063
LAMP, LIGHTS, RIG, BAND = 12033, 12043, 12049, 12047
BRICK, STEEL, TRUSS, WOOD = 'ILBRICK', 'RMPIPE', 'ROTRUSS', 'WFWOOD'
VELVET, TRIM, SKY = 'LMVELV', 'WFGOLD', 'F_SKY1'
INSET = WALL/S   # meet the door seam exactly, including raised thresholds


def crowd(g, *spots):
    for x, y, kind in spots:
        g.put(x, y, kind, ambush=True)


def pickups(g, *spots):
    for x, y, kind in spots:
        g.put(x, y, kind)


def marquee(g, x, y, base, texture='TXEXIT', special=243):
    g.plaque('h', x-.5, y, 1, 1, texture, base+26, 64, STEEL, 255, TRIM, TRIM, special)


def tracking_error(g):
    g.route=[(9,15), (3,10), (9,10), (15,10), (9,5)]
    g.room(0,9,18,17,0,288,166,'OHCARP','OHNEONC','LMVELV')
    g.room(0,1,18,9,36,288,179,'ROSTGF',TRUSS,'LMVELV')
    g.put(9,15,1,90)
    # Show the three choices across the lobby. Door colors continue into
    # the studio. Every selection leads to the prize, even on a pistol start.
    panel(g,0,13,'LM27A','w',light=245)
    panel(g,18,13,'LM27A','e',light=245)
    panel(g,9,17,'LM27B','s',light=210)
    for x in (6,12):
        panel(g,x,9,'LM27C',light=225)
        # Dressing-room dividers mask the two flanks on arrival.
        g.block(x-.38,11.68,x+.38,14.42,134,288,178,STEEL,'OHNEONC','OHNEON')
        g.block(x-.35,11.7,x+.35,14.4,140,288,248,TRIM,'OHNEONC',TRIM)
    for i,(x,tint) in enumerate(((3,0xff77b7),(9,0x64efff),(15,0xffdf66))):
        g.door('h',x-1,9,2,'TXDATE%d'%(i+1),light=255,floor=TRIM,ceil='LOLITE')
        for dx in (-.91,.91):
            g.block(x+dx-.06,9.1,x+dx+.06,15.72,0,288,255,'WFTILE','OHNEONC',TRIM,lightcolor=tint)
        for j in range(5):
            g.put(x,10.1+j*.68,GOLD)
        g.block(x-1.2,8.5,x+1.2,9-INSET,0,288,230,'ROSTGF',TRUSS,STEEL,lightcolor=tint)
        for j in range(2):
            y=8.5-j*.37
            g.block(x-1.2,y-.37,x+1.2,y,12+12*j,288,234,'WFTILE',TRUSS,TRIM,lightcolor=tint)
        g.put(x,6.95,RIG,height=65)
        if i!=1:
            panel(g,x,1,'LM27C',z=36,light=223)
    # A crown of gold surrounds the camera platform. The center path runs
    # up both tiers past the cannon, straight to the glowing exit plaque.
    for r,z,floor in ((274,48,TRIM),(248,48,VELVET),(125,60,'LMGOLDF')):
        g.kit.layer(g.kit.octagon(*g.p(9,4.6),r),z,288,239,floor,TRUSS,TRIM)
    g.put(9,4.6,12064)
    marquee(g,9,1,36)
    for side in (-1,1):
        x=9+side*3.4
        g.block(x-.51,3.7,x+.51,5.5,156,288,169,STEEL,TRUSS,'HCCRT')
        g.put(9+side*1.54,4.6,12065+(side==1))
        g.put(9+side*.54,4.6,17)
        g.put(9+side*2.23,1.65,LIGHTS)
        for dy in (-1.35,1.35):
            g.put(9+side*1.25,4.6+dy,GOLD)
    # A missing screen on the side of the set hides the best door prize.
    g.room(18,3,21,6,36,224,238,'LMGOLDF','LOLITE','LMGOLDW',special=1024)
    g.secret_door('v',18,4,1,'LMGOLDX',VELVET,h=36,light=232)
    pickups(g,(9,14.45,SHOTGUN),(8.48,14.45,SHELLS),(9.52,14.45,ARMOR),
            (3,12.6,CHAINGUN),(15,12.6,CAKE),(9,9.85,SHELLS),
            (1.44,10,AMMO),(16.55,10,KIT),(2,2,CAKE),(16,2,KIT),
            (19.45,4.5,83),(19.45,3.5,GOLD),(19.45,5.5,GOLD))
    crowd(g,(2.15,13.4,BRO),(4.25,11.4,WINE),(8.36,11.1,COP),(10,10.2,LEAD),
          (16.45,12.8,BRO),(14.5,11.1,WENCH),(3.7,6,BRO),(2,3.5,COP),
          (6.2,7.1,WINE),(7.5,2.72,LEAD),(10.25,6.8,RACER),(12.4,2.4,BRO),
          (14.5,6,WENCH),(16.9,5.8,SMOKE),(15.24,2.8,LEAD))


def build(kit,number):
    from club import build as club
    {25:club,27:tracking_error}[number](G(kit))
