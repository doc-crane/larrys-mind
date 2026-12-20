"""Dead Air: club sound check (25) and the video dating detour (27).

Each grid unit is 128 map units, north toward smaller y. The club uses
two independent mixer relays. The dating show works entirely on use doors.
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


def empty_bottle(g):
    g.route = [(11,20.5), (8,16), (14,16), (8,11), (14,11),
               (11,7), (3.5,5), (18.5,5), (11,3)]
    # Both sidewalk entrances lead through the bar. Keep the stage shutter
    # completely beyond the two public lanes, including at the ceiling.
    g.room(5,17,17,22,0,320,186,'ILROAD',SKY,BRICK)
    g.room(3,11,19,17,0,224,182,WOOD,'ROCEIL',BRICK)
    g.room(1,2,21,11,0,288,175,'ROSTGF',TRUSS,BRICK)
    g.room(8,-1,14,2,48,224,206,'RMDECK',TRUSS,STEEL)
    panel(g,11,17,'LM25A',light=239)
    g.block(5.1,17.1,16.9,18.42,8,320,213,'ILCURB',SKY,'ILCURB')
    for x in (8,14):
        g.gap('h',x-1,17,2,8,152,229,'ILCURB','LOLITE',BRICK)
        g.gap('h',x-1.25,11,2.5,0,176,208,'ROSTGF','LOLITE',STEEL)
        for dx in (-.65,.65):
            g.block(x+dx-.12,18.42,x+dx+.12,20.35,0,320,215,'ILWHITE',SKY,'ILCURB')
    # Ticket sentries and the alley dumpsters. The gun is on the first
    # stride so a fresh start has the same options as a continuous run.
    g.put(11,20.5,1,90)
    for x in (6.35,15.65):
        g.block(x-.76,19.45,x+.76,20.2,64,320,163,STEEL,SKY,'LMYARD')
        g.block(x-.74,19.48,x+.74,20.16,68,320,171,'RMDECK',SKY,STEEL)
    crowd(g,(6.3,18,COP),(15.65,18,BRO),(13.5,18.85,LEAD))
    pickups(g,(11,19.85,SHOTGUN),(10.47,19.85,SHELLS),(11.53,19.85,ARMOR),
            (6.4,21,KIT),(15.6,21,AMMO))

    # Long bar west, two upholstered booths east. The island in the middle
    # breaks the firing line from the sidewalk to the pit.
    panel(g,3,14,'LM25B','w',12)
    panel(g,19,14,'LM25B','e',12)
    g.block(4.12,12.38,4.8,15.62,43,224,197,'WFOAK','ROCEIL','RFTIMB')
    for y in (12.56,13.52,14.48,15.44):
        g.kit.layer(g.kit.octagon(*g.p(5.15,y),26),22,224,192,VELVET,'ROCEIL',STEEL)
        g.put(4.45,y,LAMP)
    for y in (12.75,15.25):
        g.block(16.6,y-.56,18.65,y+.56,18,224,166,VELVET,'ROCEIL','WFBOOTH')
        g.block(16.6,y-.16,18.1,y+.16,36,224,210,'WFOAK','ROCEIL','RFTIMB')
        g.put(17.32,y,LAMP)
    g.block(9.85,13.33,12.15,14.67,104,224,158,STEEL,'ROCEIL','WFCD')
    for x in (9.73,12.27):
        g.block(x-.13,13.25,x+.13,14.75,0,0,188,STEEL,TRUSS,STEEL)
    panel(g,11,11,'LM25C',z=10,light=205)
    crowd(g,(3.64,14,WINE),(5.95,15,BRO),(7,12.8,LEAD),(10.12,12.57,COP),
          (13.5,14.7,BRO),(15.5,12.5,RACER),(16.2,14,WINE),(17.55,16.33,BRO))
    pickups(g,(6.2,13.9,KIT),(8.3,14.3,CHAINGUN),(13.9,13,AMMO),
            (15.8,15.8,CAKE),(11,15.6,SHELLS),(11,11.68,KIT))

    # The monitor stack and rear towers shield each entrance from the other
    # half of the pit. The cross aisle and both gold strips stay clear.
    for x in (6.2,15.8):
        g.block(x-.5,9.18,x+.5,10.18,128,288,190,'ROSTGF',TRUSS,'RFAMP')
    g.block(10,7.84,12,8.41,102,288,180,STEEL,TRUSS,'LORACK')
    g.block(10.14,7.9,11.86,8.35,110,288,222,'OHNEONC',TRUSS,STEEL)
    # A three-sided colored runner leads from the bar through the pit up
    # each wing. Keep an open cross aisle behind the cabinets on stage.
    g.block(1+INSET,2+INSET,21-INSET,4.25,48,288,210,WOOD,TRUSS,'ROSTAGE')
    for x, color in ((3.5,0xff9b8f),(11,0xffdc9a),(18.5,0x88dfff)):
        width = 1.5 if x == 11 else 1.15
        for j in range(3):
            y = 4.25+.3125*j
            g.block(x-width,y,x+width,y+.3125,36-12*j,288,210+j*11,
                    WOOD,TRUSS,TRIM,lightcolor=color)
    g.shutter('h',9.75,2,2.5,70,'TXSTAGE',48,200,TRIM,TRUSS)
    marquee(g,11,-1,48)
    for i, (x, lane, tint) in enumerate(((3.5,8,0xff9b8f),(18.5,14,0x88dfff))):
        tag = 810+i
        marquee(g,x,2,48,'TXMIX',(130,tag))
        g.put(x,2.226,12500,270,id=tag,arg0=i)
        g.block(x-.9,2+INSET,x+.9,4.25,48,288,253,TRIM,'LOLITE',TRIM,lightcolor=tint)
        # Gold guide strips terminate on a walkable stair, never on the riser.
        g.block(x-.12,5.1875,x+.12,8.58,0,288,249,TRIM,TRUSS,STEEL,lightcolor=tint)
        g.block(min(x,lane)-.12,8.58,max(x,lane)+.12,8.82,0,288,249,
                TRIM,TRUSS,STEEL,lightcolor=tint)
        g.block(lane-.12,8.82,lane+.12,10.9,0,288,249,TRIM,TRUSS,STEEL,lightcolor=tint)
        for dx in (-.76,.76):
            g.put(x+dx,3.15,GOLD)
        g.put(x,3.45,RIG,height=68)
        g.put(x,9.95,LIGHTS)
        deck=7.5 if i==0 else 14.5
        panel(g,deck,2,'LM25C',z=48)
        # Speaker stacks flank the steps. A solid back and front supply
        # genuine cover rather than an invisible blocking line.
        for dx in (-1.75,1.75):
            sx=deck+dx
            g.block(sx-.5,3.42,sx+.5,4.25,176,288,204,'ROSTGF',TRUSS,'RFAMP')
        g.put(deck,2.75,BAND)
        g.block(deck-.58,5.83,deck+.58,6.64,84,288,172,STEEL,TRUSS,'ILCARGO')
        g.block(deck-.56,5.85,deck+.56,6.62,89,288,174,STEEL,TRUSS,STEEL)
        for x0 in (x-.85,x+.85):
            g.block(x0-.16,6.5,x0+.16,6.82,0,0,165,STEEL,TRUSS,STEEL)
    crowd(g,(2.1,8.5,SMOKE),(5,9.8,BRO),(6,7.8,COP),(4.86,5.7,RACER),
          (10,9.4,LEAD),(11.6,7.3,WINE),(13,8.5,BRO),(16.95,8,CART),
          (18.8,9.6,BRO),(19.8,7.4,LEAD),(16.5,5.7,COP),
          (2.2,3.2,LEAD),(8.23,3.78,BRO),(13.82,3.8,RACER),(19.75,3.3,WINE),
          (9,0,COP),(13,.5,BRO))
    pickups(g,(2,5,SHELLS),(20,5,AMMO),(5.6,6.25,KIT),(16.4,6.25,KIT),
            (11,9.8,SHELLS),(11,5.55,ARMOR),(8.8,1.25,KIT),(13,1.5,SHELLS))

    # The singer's dressing room is accessible only through the gold seam.
    g.secret_door('v',1,7.3,1.25,'LXHS',BRICK)
    gold_room(g.kit.layer,g.kit.obj,128-WALL-224,-1014,facing=0)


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
    {25:empty_bottle,27:tracking_error}[number](G(kit))
