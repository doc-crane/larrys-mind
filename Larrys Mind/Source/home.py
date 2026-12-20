"""Off the Clock. Four regular locations and the Channel 3 detour.

Drawn on the gridkit grid. North is toward decreasing y. HomeShow in home.zs
stores progress and releases the north shutter (tag 70) on each map.
"""
from gridkit import G

TARGET, PIN, ECHO = 12300, 12301, 12302
COP, CART, BRO, GULL, KNIGHT, NAIL = 12100, 12101, 12102, 12103, 12106, 12111
LEAD, SMOKE, RACER, WINE = 12001, 12003, 12004, 12005
MED, SHELL, AMMO, ARMOR, CAKE, PALM, LIGHTS = 2012, 2049, 2048, 2018, 12040, 12031, 12043
WOOD, DARK, TRIM, SKY = 'WFWOOD', 'LMVELV', 'RMPIPE', 'F_SKY1'


def cast(g, *spots):
    for x,y,what in spots:
        g.put(x,y,what,90 if what==1 else None,ambush=(what in (COP, BRO, LEAD, CART, RACER, WINE, SMOKE, KNIGHT)))


def panel(g, x, y, texture, face='n', z=0, height=192, light=234, special=0):
    """Framed recess. x,y is the midpoint of the wall at floor level."""
    axis = 'v' if face in 'we' else 'h'
    side = 1 if face in 'nw' else -1
    g.plaque(axis, x-1.5*(axis=='h'), y-1.5*(axis=='v'), 3, side, texture,
             z,height,TRIM,light,'WFGOLD',TRIM,special)


def sign(g,x,y,tex='HCEXIT',face='n',special=0,z=56):
    axis = 'v' if face in 'we' else 'h'
    side = 1 if face in 'nw' else -1
    g.plaque(axis,x-.5*(axis=='h'),y-.5*(axis=='v'),1,side,tex,
             z,48,TRIM,248,TRIM,TRIM,special)


def finish(g,x,y,texture='HCGATE',end=None,ceiling=192):
    # Recess the exit far enough that it can't be pressed through the shutter.
    g.room(x-2,y-2,x+2,y,0,ceiling,220,'LOMARB','LOLITE',TRIM)
    g.shutter('h',x-1.5,y,3,70,texture,floor='WFGOLD',ceil='LOLITE')
    if end:
        panel(g,x,y-2,end,special=243)
    else:
        sign(g,x,y-2,special=243,z=26)
    for side in (-1,1):
        g.put(x+side*1.67,y+.32,12080,arg0=9)


def reunion(g):
    """The scoreboard is dead. Sink two shots to pull back both bleachers."""
    g.route=[(11,19),(7,13),(15,13),(11,8)]
    g.room(4,13,18,21,0,224,196,'WFTILE','WFCEIL','HCLOCK')
    g.room(0,2,22,13,0,288,198,WOOD,'ROTRUSS','HCGYM')
    panel(g,11,13,'LM17A')
    panel(g,4,17,'LM17B','w',16)
    panel(g,18,17,'LM17B','e',16)
    for x in (7,15):
        g.gap('h',x-1,13,2,0,160,230,'WFGOLD','LOLITE','LOWOOD')
        # Registration desks with wood fronts. The center aisle stays clear.
        g.block(x-1.35,16.9,x+1.35,17.42,36,224,209,WOOD,'WFCEIL','WFWOOD')
        g.block(x-1.35,16.9,x+1.35,16.99,39,224,228,'WFGOLD','WFCEIL','WFOAK')
        g.put(x,17.1,2011)
    for x in (9,13):
        g.put(x,14.15,PALM)
        g.put(x,18.3,12033)
    # Rare ammo and a hidden invitation to the staff lounge.
    g.room(7,21,15,24,0,144,180,'LOCARPR','LOCEIL','LOWOOD',special=1024)
    g.secret_door('h',10,21,2,'LXHS','ILBRICK',floor='WFTILE')
    cast(g,(11,22.6,82),(9,22.3,SHELL),(13,22.3,CAKE))
    # Court, key, center circle and painted free-throw lines.
    g.block(2.4,3.5,19.6,11.5,0,288,224,'HCGOLD','ROTRUSS','WFGOLD')
    g.block(2.5,3.6,19.5,11.4,0,288,214,WOOD,'ROTRUSS','WFOAK')
    g.block(10.965,3.6,11.035,11.4,0,288,222,'HCGREEN','ROTRUSS',TRIM)
    for r,t in ((177,'HCGREEN'),(161,'HCGOLD'),(127,'HCGREEN')):
        g.kit.layer(g.kit.octagon(*g.p(11,7.5),r),0,288,218,t,'ROTRUSS',TRIM)
    for i,(x,side) in enumerate([(0,'w'),(22,'e')]):
        panel(g,x,7.5,'LM17C',side,62)
        dx=1 if not i else -1
        a,b=sorted([x+2.5*dx,x+5*dx])
        g.block(a,6,b,9,0,288,218,'HCGREEN','ROTRUSS',TRIM)
        g.block(a+.1,6.1,b-.1,8.9,0,288,224,'HCGOLD','ROTRUSS',TRIM)
        g.put(x+.68*dx,7.5,TARGET,arg0=i)
        for j in range(4):
            a,b=sorted([x+dx*(.2+.43*j),x+dx*(.63+.43*j)])
            for y in (2.22,9.4):
                g.block(a,y,b,y+3.35,64-16*j,288,188,'MTSEATF','ROTRUSS','MTSEAT',id=101+i)
        for y in (4.85,10.15):
            g.put(x+dx*2.6,y,LIGHTS)
        g.put(x+dx*6.1,3.5,MED)
        g.put(x+dx*5.8,11,SHELL)
    finish(g,11,2)
    cast(g,(11,19.5,1),(10,18.5,ARMOR),(12,18.5,SHELL),
         (5.2,14,BRO),(16.6,15,WINE),(6,10,COP),(7.5,9.8,BRO),
         (15,8,RACER),(18,5,LEAD),(16,4,BRO),(9,4,SMOKE),(13,3.6,CART),
         (9.1,11,NAIL),(12.8,11,AMMO),(11,7.5,CAKE))


def lanes(g):
    """Lane 13 is a ball cannon. Each simulated pin gets its own impulse."""
    g.route=[(11,20),(7,15),(15,15),(11,11)]
    g.room(4,15,18,22,0,224,178,'ROBCARP','OHCEIL','HCLNGE')
    g.room(3,2,19,15,0,192,170,'ROBCARP','OHCEIL','HCLANE')
    panel(g,11,15,'LM18A')
    for x in (7,15):
        g.gap('h',x-1.5,15,3,0,160,215,'ROBCARP','OHNEONC','OHNEON')
        g.put(x,15.65,LIGHTS)
        g.block(x-1.7,18.3,x+1.7,18.95,36,224,198,'ROGRAN','OHCEIL','HCCTR')
        for dx in (-1,0,1):
            g.block(x+dx-.25,19.48,x+dx+.25,19.98,24,224,192,'ROSOFAT','OHCEIL','ROSOFA')
    for i in range(5):
        x=5+i*3
        # The centre lane is lit and playable. The others have a fixed rack.
        g.block(x-1.35,2.1,x+1.35,11.4,-5,192,166,'NRGUT','OHCEIL',TRIM)
        g.block(x-1.16,2.1,x+1.16,11.4,0,192,228 if i==2 else 175,
                WOOD,'LOLITE' if i==2 else 'OHCEIL','WFOAK')
        for dx in (-.65,-.33,0,.33,.65):
            y=9.1+abs(dx)
            g.block(x+dx-.05,y,x+dx+.05,y+.18,0,192,210,TRIM,'OHCEIL',TRIM)
        if i!=2:
            panel(g,x,2,'LM18B',light=166)
            g.block(x-.95,12.95,x+.95,13.6,27,192,175,'ROSOFAT','OHCEIL','ROSOFA')
            g.block(x-.95,13.5,x+.95,13.65,52,192,175,'ROSOFAT','OHCEIL','ROSOFA')
            continue
        for row in range(4):
            for j in range(row+1):
                g.put(x+(j-row*.5)*.36,4.1-row*.36,PIN)
    finish(g,11,2,'LM18B')
    g.block(9.64,11.4,12.36,13.2,0,192,249,'HCBOWL','LOLITE',TRIM)
    # The token powers the cabinet, so the detour is available after the strike.
    g.room(19,8,25,15,0,224,157,'ROBCARP','OHCEIL','HCGRID',special=1024)
    g.shutter('v',19,11,2,71,'HCARCADE',floor='ROBCARP',ceil='OHCEIL')
    panel(g,22,8,'LM18C',special=244)
    for x in (20,24):
        g.block(x-.45,9.65,x+.45,11.15,92,224,211,TRIM,'OHCEIL','LMGAME1')
    for x,y in ((4,16.7),(18,16.7)):
        sign(g,x,y,'HCBAR','w' if x==4 else 'e')
    cast(g,(11,20.2,1),(10,19.4,SHELL),(12,19.4,ARMOR),(17,17,AMMO),
         (5,16.4,CART),(7.4,17,BRO),(14.6,17,WINE),(8,12,COP),
         (14,10.3,LEAD),(5,7.4,BRO),(14,6,SMOKE),(16.6,8,RACER),
         (8,5.6,CART),(6.1,3.2,NAIL),(15,4,AMMO),(17.7,12,MED),
         (3.8,12,MED),(22,10.7,CAKE),(23,13.8,12064),(21,13.8,17))


def cinema(g):
    """Three projectionists' lamps change what is behind the screen."""
    g.route=[(12,24),(7,18),(17,18),(12,12),(12,7)]
    # A second row of trees stands beyond the parking fence. Keep the
    # original playable inset and ticket lanes, including their collision.
    from random import Random
    rng = Random(1919)
    g.units(-520,-2676,3600,260,0,448,154,'ILGRASS',SKY,'LMCEDAR')
    for depth in (112,310):
        for y in range(-2570,-270,162):
            for x in (-depth,3072+depth):
                g.kit.obj(x+rng.randint(-28,28),y+rng.randint(-36,36),
                          12022 if rng.randrange(5)==0 else 12021)
        for x in range(-170,3390,167):
            # Keep the same random sequence on both sides of the exit.
            y = -256 + depth + rng.randint(-34,34)
            px = x + rng.randint(-29,29)
            tree = 12022 if rng.randrange(6)==0 else 12021
            if depth == 112 and 1050 < px < 2000:
                continue
            g.kit.obj(px,y,tree)
    g.room(5,21,19,26,0,224,193,'ILROAD',SKY,'HCTRIM')
    g.room(0,2,24,21,0,448,174,'ILROAD',SKY,'HCTRIM',walls=False)
    # Step the sky down at the two low roofs. Leave the outdoor screen
    # and the trees at full height beyond these strips of asphalt.
    g.units(12,-2676,3060,-2660,0,224,174,'ILROAD',SKY,'HCTRIM')
    g.units(12,-1692,604,-1124,0,192,174,'ILROAD',SKY,'HCTRIM')
    panel(g,12,21,'LM19A')
    for x in (8,16):
        g.gap('h',x-1.65,21,3.3,0,188,203,'ILROAD','LOLITE',TRIM)
        g.block(x-.08,21.1,x+.08,25.8,0,224,212,'ILYELLOW',SKY,TRIM)
    # Open-air screen with its own steel frame and lit catwalk.
    g.room(8,2,16,5,0,192,209,'ILROAD','LOCEIL','HCTRIM')
    g.gap('h',9,5,6,0,192,207,'ILROAD','LOCEIL',TRIM)
    # Project the feature onto the fascia above the walk-through screen.
    g.kit.sign(9*128,-5*128-12,15*128,-5*128-12,'LM19B')
    for x in (9.4,14.6):
        g.block(x-.17,5.1,x+.17,5.44,242,448,218,'WFGOLD',SKY,TRIM)
        g.put(x,5.65,12049)
    finish(g,12,2,'RFCURT','LM19C')
    for i,(x,y) in enumerate([(5,16),(19,16),(12,9)]):
        # Red reel projectors and light towers. Either use or shoot the lens.
        g.kit.layer(g.kit.octagon(*g.p(x,y),117),8,448,212,'HCREEL',SKY,'ILCURB',
                    id=111+i,xpanningfloor=(128-x*128)%256,ypanningfloor=(128-y*128)%256)
        g.put(x,y,TARGET,arg0=i)
        if y == 16:
            # The strand includes both posts. Stand them on the asphalt
            # behind the projector, clear of its raised pad.
            g.put(x,y-1,LIGHTS)
    for i,y in enumerate((7,11,14,18.4)):
        for j,x in enumerate((3.25,7.35,16.65,20.75)):
            if i==1 and j==0: continue
            g.block(x-1.4,y+.78,x+1.4,y+.84,0,448,191,'ILWHITE',SKY,TRIM)
            g.put(x,y,12121,90,arg0=(i+j)%4)
    for x in (1.35,22.65):
        for y in (5,8,14,19):
            g.put(x,y,12022)
    for y in (6,9,12,15,18):
        g.block(10.3,y,10.42,y+1.35,0,448,198,'ILYELLOW',SKY,TRIM)
        g.block(13.58,y,13.7,y+1.35,0,448,198,'ILYELLOW',SKY,TRIM)
    # A concession shack with a queue opening, counter and hidden stash.
    g.room(0,9,4.5,13,0,160,200,'WFTILE','LOCEIL','HCTRIM')
    panel(g,0,11,'HCSNACK','w',0,160,224)
    g.gap('v',4.5,9.6,2.8,0,130,211,'WFTILE','LOLITE','RFSTRP')
    g.block(2.75,10.6,3.45,12.85,36,160,215,'WFOAK','LOCEIL','WFOAK')
    cast(g,(12,24.8,1),(11,23,82),(13,23,SHELL),(18.2,23,ARMOR),
         (6.1,23,MED),(17,19.2,LEAD),(10,19,RACER),(6,17.5,BRO),
         (7,15.2,GULL),(16,15.3,GULL),(19,14,SMOKE),(20,12,BRO),
         (13.5,11.5,LEAD),(8.6,8,CART),(15,8,KNIGHT),(5,5,COP),
         (17,4,WINE),(21,5,SHELL),(1.95,11,CAKE),(3.1,11.4,SHELL),
         (12,15,MED),(14.8,12,SHELL),(18.5,16.75,MED),(2,5,NAIL),
         (5,12.3,AMMO),(12,6.6,MED))


def basement(g):
    """Punch out. His answer to each shot can break his own sound system."""
    g.route=[(11,18),(11,12)]
    g.room(4,12,18,20,0,218,173,'ROSUITF','ROCEIL','LOWOOD')
    g.room(3,0,19,12,0,216,159,'LOCARPR','ROCEIL',DARK)
    panel(g,11,12,'LM21A')
    for x in (7,15):
        g.gap('h',x-1.15,12,2.3,0,164,197,'ROSUITF','ROCEIL','LOWOOD')
        g.put(x,15.8,12033)
        g.put(x,16.4,MED)
        panel(g,4 if x==7 else 18,15.8,'LM21B','w' if x==7 else 'e',12,light=147)
    # Miniature pitch and bars, flanked by the red and teal pools of light.
    for x,c in ((8.35,0xff5344),(13.65,0x3fffd5)):
        g.kit.layer(g.kit.octagon(*g.p(x,15.8),157),0,218,235,
                    'ROSUITF','ROCEIL','LOWOOD',lightcolor=c)
    g.block(9.5,15,12.5,16.4,37,218,178,'WFOAK','ROCEIL','LOWOOD')
    g.block(9.6,15.1,12.4,16.3,38,218,205,'HCGREEN','ROCEIL','WFOAK')
    for k in range(8):
        x=9.75+k*.35
        g.block(x,14.94,x+.032,16.46,46,218,213,TRIM,'ROCEIL',TRIM)
        for y in (15.25,15.74,16.13):
            t='LOCARPR' if k%2 else 'OHCARP'
            g.block(x-.04,y,x+.075,y+.07,51,218,238,t,'ROCEIL',t)
    # The map is deliberately open between the double and the three amps.
    finish(g,11,0,'HCGATE','LM21C')
    for i,(x,y) in enumerate(((5,5.6),(11,10),(17,5.6))):
        g.kit.layer(g.kit.octagon(*g.p(x,y),151),0,216,229,'HCAMP','ROCEIL',TRIM,
                    id=111+i,xpanningfloor=(160-x*128)%320,ypanningfloor=(160-y*128)%320)
        g.put(x,y,TARGET,arg0=i)
    for x,face in ((3,'w'),(19,'e')):
        panel(g,x,5.6,'LM21B',face,18,light=183)
        g.put(x+(2 if x==3 else -2),2.5,MED)
        g.put(x+(3 if x==3 else -3),9.8,SHELL)
    for x in (7.5,14.5):
        g.put(x,1.5,12049)
    for r,t in ((143,'WFGOLD'),(122,'LMVELV'),(98,'HCRECORD')):
        g.kit.layer(g.kit.octagon(*g.p(11,4.5),r),12,216,207,t,'LOLITE',TRIM,
                    **({'ypanningfloor':64} if t=='HCRECORD' else {}))
    g.put(11,4.5,ECHO)
    cast(g,(11,18.4,1),(9,17.6,ARMOR),(13,17.6,SHELL),(7,14,BRO),(15,14,LEAD),
         (4.3,10,SHELL),(17.6,10,MED),(11,7,CAKE),(8,4,SHELL),(14,4,MED))


def video(g):
    """Channel 3. A travelling tracking line runs between the rental aisles."""
    g.route=[(8,19),(4,14),(14,12),(13,6),(8,5)]
    g.room(0,12,17,21,0,208,170,'OHCARP','ROCEIL','HCSTORE')
    g.room(0,3,17,12,0,208,155,'OHCARP','ROCEIL','HCTVW')
    panel(g,8.5,12,'LM22A')
    panel(g,0,16.5,'LM22B','w')
    panel(g,17,16.5,'LM22B','e')
    panel(g,17,6,'LM22C','e')
    g.gap('h',2,12,3,0,170,186,'OHCARP','ROCEIL','HCTVW')
    g.gap('h',12,12,3,0,170,186,'OHCARP','ROCEIL','HCTVW')
    # The real tape winds around the long side of the shelves.
    for x in (3,6,11,14):
        g.block(x-.36,15,x+.36,18.3,83,208,177,'WFOAK','ROCEIL','HCVHS')
        g.block(x-.36,15,x+.36,15.4,88,208,186,'LOCARPR','ROCEIL','WFOAK')
    for x in (3.7,7.7,11.7):
        g.block(x,7.3,x+1.2,10.6,128,208,159,'WFOAK','ROCEIL','HCCRT')
    for i in range(22):
        if i<5: a,b,c,d=8.5+i,18.8,9.5+i,19.06
        elif i<19: a,b,c,d=13.5,22.8-i,13.76,23.8-i
        elif i==19: a,b,c,d=13.76,5,14,5.26
        elif i==20: a,b,c,d=14,5,14.25,5.26
        else: a,b,c,d=14.25,4.3,15.85,5.85
        g.block(a,b,c,d,0,208,160,'HCTAPE','ROCEIL',TRIM,id=140+i)
    g.put(15,5.1,TARGET,arg0=0)
    finish(g,8.5,3,'HCGATE','LM22C')
    cast(g,(8.5,19.45,1),(7,19.35,MED),(10,19.35,SHELL),
         (8.5,14,LEAD),(12.3,14,BRO),(3.1,14.2,BRO),(2,18.7,WINE),
         (14.75,9,RACER),(10,9,CART),(7.4,5.4,COP),(3,6.1,SMOKE),
         (2,10,12064),(5.8,9.1,17),(9.4,9.7,MED),(15.7,7.6,ARMOR),
         (11.8,4.3,CAKE))


def build(kit,number):
    g=G(kit)
    {17:reunion,18:lanes,19:cinema,21:basement,22:video}[number](g)
