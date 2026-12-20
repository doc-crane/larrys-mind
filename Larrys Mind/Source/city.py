"""Corporate, Line One. North is up and each plan unit is 128 Doom units.

MAP12 loading dock -> sale -> freight or optional copier -> MAP16 -> MAP13.
MAP13 two emergency stops and one ticket check. MAP14 twin projection booths.
MAP15 switchboard. CityShift saves every latch with the map, including the
unplugged lines. Exit switches, not boss deaths, take the player onward.
"""
from gridkit import G

COP, CART, BRO, GULL = 12100, 12101, 12102, 12103
LEAD, SMOKE, RACER, WINE = 12001, 12003, 12004, 12005
GUN, SAFE, FARE, HR, CONTROL, STRAP, BOT = range(12200, 12207)
ARMOR, AID, CLIPS, SHELLS, DOUBLE, PACK, MEGA = 2018, 2012, 2048, 2049, 82, 8, 83
DECK, PIPE, SKY = 'RMDECK', 'RMPIPE', 'F_SKY1'


class City(G):
    def panel(self, x, y, tex, edge='n'):
        # A recessed, framed mural. Center and orientation are relative to the room.
        self.plate(x, y, tex, edge, 384, 192, 0, 228)

    def plate(self, x, y, tex, edge='n', width=128, height=80, z=12, light=255, special=0):
        flat = edge in 'ns'
        self.plaque('h' if flat else 'v', x-width/256 if flat else x,
                    y if flat else y-width/256, width/128, 1 if edge in 'nw' else -1,
                    tex, z, height, 'WFBRASS', light, DECK, DECK, special)

    def button(self, x, y, tex, edge, n):
        # Thing_Activate -> CityControl.Activate. A single lamp group per control.
        self.plate(x, y, tex, edge, special=(130, 400+n))
        self.put(0, 5, CONTROL, 0, id=400+n, arg0=n)
        for i in [-.62, .62]:
            dx,dy = {'n':(i,.24),'s':(i,-.24),'w':(.24,i),'e':(-.24,i)}[edge]
            self.put(x+dx, y+dy, 12080, arg0=n)

    def cast(self, *things):
        for x, y, typ in things:
            self.put(x, y, typ, ambush=True)

    def start(self, x, y, angle=90):
        self.put(x, y, 1, angle)

    def bin(self, x, y, w=.9, h=.9, top=68, c=224, tex=None):
        face = tex or ('C3CRATE' if top == 92 else 'C3SKID')
        self.block(x-w/2,y-h/2,x+w/2,y+h/2,top,c,186,'C3LID',DECK,face)


def freight(g):
    g.route = [(0,6),(0,2),(5,4),(7,4),(9.5,4),(9.5,-2),(2,-2)]
    g.room(-6,0,6,8,0,224,175,'LMCONC',DECK,'ILBRICK')
    g.room(6,0,14,8,0,224,202,'LMCONC',DECK,'ILCARGO')
    g.room(6,-7,14,0,0,224,196,'LOMARB','LOCEIL','LOWALL')
    g.room(-2,-7,6,0,0,224,178,'LOCARP','LOCEIL','LOGLASS')
    g.room(-5,-5,-2,-2,0,144,241,'LMGOLDF','LOCEIL','LMGOLDW',special=1024)
    g.gap('v',6,3,2,c=160,floor=DECK,ceil=DECK)
    g.gap('v',6,-4.5,2,c=160)
    g.shutter('h',9,0,2,72,'C3DOCK',floor=DECK,ceil=DECK)
    g.shutter('v',-2,-4.25,1.5,73,'C3OFFICE')
    g.panel(0,0,'LM12A')
    g.panel(2,-7,'LM12B')
    g.panel(10,-7,'LM12C')
    g.plate(6,2,'C3SALE','e')
    g.plate(2.48,0,'C3SALE')
    g.plate(12,0,'C3SAFE','n',128,72,141)
    g.plate(14,-3.5,'C3LIFT','e',special=243)
    g.plate(-5,-3.5,'C3COPY','w',special=244)
    g.button(2,0,'C3PLUG','s',1)
    g.plate(12,0,'C3BOTH','s',128,72,141)
    # Skids of stock make cover lanes. A trail of yellow tape bends through
    # the open east bay and ends at the air gun.
    for x,y in [(-4.8,1.2),(-3.7,1.2),(-2.6,1.2),(-4.4,4.7),(-3.3,4.7),
                (2.7,5.8),(2.7,6.8),(4.8,1.4),(4.8,2.4),
                (7.3,1.1),(7.3,2.1),(8,6.7),(12.7,5.7),(12.7,6.7)]:
        g.bin(x,y,1,1,92 if y<2 else 60)
    for i in range(10):
        g.block(i+.1,3.91,i+.72,4.09,0,224,244,'ILYELLOW',DECK,PIPE)
    for x in [-3.6,0,3.6,8,12]:
        g.block(x-1,2.95,x+1,3.1,0,215,242,'LMCONC','LOLITE',PIPE)
    # Hazard tape and a steel canopy frame the path through the pallet rows.
    for x in [-1.6,1.6]:
        g.block(x-.07,1.1,x+.07,6.9,0,182,185,'LMCONC','OHGRATE',PIPE)
        for y in [1.25,5.36]:
            g.block(x-.16,y-.16,x+.16,y+.16,31,182,193,DECK,DECK,'OHBLST')
            g.block(x-.12,y-.12,x+.12,y+.12,182,182,193,DECK,DECK,'ROTRUSS')
    for x in [7,10,13]:
        g.block(x-.11,5,x+.11,6.2,0,212,202,'LMCONC','LOLITE',PIPE)
    g.block(8.3,1.42,11.7,2.55,0,224,216,'OHBELT',DECK,PIPE)
    g.block(11.5,-5,12,-1.6,36,224,199,'LOWOOD','LOCEIL','RODESK')
    for x in [0,3.5]:
        g.block(x-.4,-4.9,x+.4,-4.1,55,224,187,'LOCEIL','LOCEIL','LOCOPY')
    g.start(0,6.6)
    # Replace one charger. Five full squares of warning and cover on both sides.
    g.put(0,1.6,BOT,270,ambush=True)
    g.cast((-1,6,ARMOR),(1,6,SHELLS),(-4,6,PACK),(-5,2.7,CLIPS),(-2.4,3.2,AID),
           (9.4,4,GUN),(10.3,4,CLIPS),(10,2,SAFE),(12,1,AID),(13,6.5,SHELLS),
           (7.5,-5,AID),(12.6,-5.8,DOUBLE),(-.8,-5.7,2013),
           (-2.2,2.4,BRO),(4,4.9,COP),(-4.2,3.2,BRO),(-3.9,6.8,LEAD),
           (7.9,5.3,CART),(11.6,6,BRO),(12.6,3.5,COP),(8.3,1,BRO),(12.7,1,LEAD),
           (10,-3.5,WINE),(8,-4.8,BRO),(12.6,-4,BRO),(1.2,-4,SMOKE),(3.5,-2,COP))


def train(g):
    g.route = [(0,5),(2,5),(6,5),(6,-1),(10,-1),(10,-7),(16,-7),(16,-12)]
    g.room(-4,0,4,8,0,224,182,'OHGRATE','OHCEIL','ILBRICK')
    g.panel(0,0,'LM13A')
    g.plate(2.62,0,'C3BRD')
    for x in [-2.7,2.7]:
        g.block(x-.17,1.8,x+.17,7.8,0,213,237,'OHGRATE','LOLITE',PIPE)
        for y in [2.8,7.2]:
            g.block(x-.14,y-.14,x+.14,y+.14,224,224,185,DECK,DECK,'ROTRUSS')
    for y in [1.65,5.35]:
        g.block(-3.8,y-.78,-3.2,y+.78,36,224,180,'OHCARP','OHCEIL','OHSEAT')
    for i in range(6):
        g.block(3.5,1.25+i,3.75,1.8+i,0,224,240,'ILYELLOW','OHCEIL',PIPE)
    # Each pair of red straps faces the end of its moving carriage. The
    # tracking lamps and passing window strips stop when the brake is pulled.
    for n,(x,y) in enumerate([(4,-3),(8,-10)],1):
        g.room(x,y,x+4,y+11,0,208,186,'C3TREAD','C3VENT','C3STEEL')
        # Re-cut the entry where the second room was painted over its outline.
        if n==1:
            g.plate(4,3.49,'C3LOOP','e')
            g.gap('v',4,4,2,c=144,floor='ILYELLOW',ceil=DECK,wall='C3STEEL')
        g.button(x+2,y,'C3PULL','n',n)
        g.plate(x+.82,y,'C3CLRK' if n==1 else 'C3LAKE','n',128,56,65)
        # Keep the moving windows clear of the boarding gap and shutters.
        # West entry spans units 7..9 or 8..10, east exit spans 1..3.
        for loc in (1.95,5.15):
            g.panel(x,y+loc,'LM13B','w')
        for side in (x+.43,x+3.57):
            for k in (3.4,5.25,8.7):
                # Rear entry into each carriage is beside the last bench.
                if side==x+.43 and k==8.7: continue
                g.block(side-.24,y+k-.74,side+.24,y+k+.74,31,208,188,'C3CUSH','C3VENT','C3BASE')
        for k in (2.7,6.2):
            g.block(x+1,y+k-.08,x+3,y+k+.08,0,201,244,'C3TREAD','LOLITE',PIPE,id=80+n)
            g.put(x+2,y+k,STRAP,arg0=n,arg1=90 if k<3 else 270)
    g.room(12,-18,20,-5,0,224,199,'C3TREAD','C3VENT','C3STEEL')
    # Cut recesses after both adjoining walls have been laid out.
    for x,y in [(8,-3),(12,-10)]:
        for loc in (4.8,8.85):
            g.panel(x,y+loc,'LM13B','e')
    g.shutter('v',8,-2,2,71,'C3CAR',floor='ILYELLOW')
    g.shutter('v',12,-9,2,72,'C3CAR',floor='ILYELLOW')
    # Solid partition between the conductor's cab and the fight.
    g.block(12,-15.09375,20,-14.90625,0,0,199,DECK,DECK,PIPE)
    g.shutter('h',15,-15,2,74,'C3CAR',floor='C3TREAD',ceil='C3VENT')
    g.panel(16,-18,'LM13C')
    g.plate(19,-18,'C3PIER',special=243)
    for x,edge in [(12,'w'),(20,'e')]:
        g.panel(x,-12.5,'LM13B',edge)
        for y in (-10.5,-7):
            px=x+.44 if edge=='w' else x-.44
            g.block(px-.25,y-.55,px+.25,y+.55,35,224,180,'C3CUSH','C3VENT','C3BASE')
    for x in [14.35,17.65]:
        for y in [-12.35,-9]:
            g.block(x-.13,y-.13,x+.13,y+.13,224,224,230,DECK,DECK,'WFBRASS')
    g.start(0,5)
    g.cast((-1,5,PACK),(1,5,GUN),(2.1,5,CLIPS),(-2,1,DOUBLE),(1.5,6,ARMOR),
           (6,6.8,AID),(6,.7,SHELLS),(10,-.2,AID),(9.6,-5.7,CLIPS),(16,-6,SHELLS),
           (14,-6,AID),(18,-6,AID),(16,-8,GUN),(18.9,-10,CLIPS),
           (-2.1,2,COP),(.8,2,BRO),(2.7,1.1,LEAD),(6,3,CART),(5.5,-1,COP),
           (6.5,-1.5,BRO),(10,-2.8,RACER),(10,-5,COP),(10,-7.2,LEAD),(11.2,-8,BRO),
           (16,-13.6,FARE),(13.4,-11,BRO),(18.8,-11,BRO))


def pier(g):
    g.route=[(0,10),(0,3),(-7,3),(7,3),(-7,-3),(7,-3),(0,-5)]
    g.room(-5,6,5,14,0,448,176,'ILPLANK',SKY,'ILBRICK')
    # A side court visible to the left as you arrive. Only the gold star
    # gives the moving panel away. Return spot faces the wheel clear of props.
    g.room(-14,6,-5,14,0,640,188,'ILPLANK',SKY,'ILBRICK')
    g.room(-19,7.5,-14,12.5,0,192,173,'LXVELV','LXSMOK','LXSMOK',special=1024)
    g.gap('v',-5,6.5,6.7,c=448,floor='ILPLANK',ceil=SKY)
    g.block(-13.90625,9.25,-13.55,10.75,0,192,179,'ILPLANK',DECK,'ILBRICK')
    g.secret_door('v',-14,9.5,1,'C3STAR','ILBRICK',light=211)
    g.put(-16.5,10,12240,0)
    g.put(-10,12,9001,90,id=1420)
    g.block(-11.8,7.1,-8.2,8.9,30,640,226,'WFSTEP',SKY,'RFSTRP')
    g.put(-10,8,12041)
    g.put(-10,7,12045)
    g.put(-12.5,12.8,12043)
    g.put(-7,8,12043)
    g.room(-11,0,11,6,0,448,180,'ILPLANK',SKY,'ILBRICK')
    g.room(-4,-10,4,0,0,448,173,'ILPLANK',SKY,'ILBRICK')
    g.plate(-7.3,6,'C3WHEEL')
    g.gap('h',-2,6,4,c=448,floor='ILPLANK',ceil=SKY)
    # The service gate sits in a low timber kiosk. Short sky-edged curbs
    # around the wheel and the open lake keep the horizon visible at eye level.
    g.block(-1.6,.09375,1.6,.62,0,148,198,DECK,DECK,'RFSTRP')
    g.shutter('h',-1,0,2,74,'C3KIOSK',floor=DECK,ceil=DECK)
    for x1,y1,x2,y2 in [(-13.90625,6.09375,-8.4,6.17),(-13.90625,6.1,-13.84,9.2),
                          (-13.90625,10.8,-13.84,13.90625),(-13.9,13.84,-5.12,13.90625),
                          (-4.90625,13.84,4.90625,13.90625),(4.84,6.1,4.90625,13.84),
                          (-10.90625,.1,-10.84,5.9),(10.84,.1,10.90625,5.9),
                          (-3.90625,-9.9,-3.83,-.1),(3.83,-9.9,3.90625,-8)]:
        g.block(x1,y1,x2,y2,43,43,203,'ILPLANK',SKY,'RFSTRP')
    g.block(-1.75,5.7,1.75,5.90625,0,448,219,'ILYELLOW',SKY,'RFSTRP')
    g.panel(-3.4,6,'LM14A')
    g.panel(3.4,6,'LM14B')
    g.panel(-1.9,-10,'LM14B')
    g.button(.7,-10,'C3FOCUS','n',3)
    g.room(4,-8,7,-5,0,144,229,'OHGRATE','ROCEIL',PIPE)
    g.shutter('v',4,-7.5,2,75,'C3KIOSK')
    g.plate(7,-6.5,'C3HR','e',special=243)
    g.put(-3.2,8,12045)
    g.put(3,2,12045)
    g.put(-2,-6,12045)
    for x in [-9,9]:
        g.put(x,3,12043)
        g.put(x,.85,12036)
    for x in (-3,3):
        g.put(x,11,12031)
        g.put(x,8.6,12031)
        g.put(x,-7,12031)
        g.bin(x,3,1.6,.8,48,448,'RFSTRP')
    # North-lit booths and silver paths across the boardwalk. All water
    # troughs are shallow enough to step back out.
    for n,x in enumerate((-7.5,7.5),1):
        g.room(x-3,-5,x+3,0,0,224,153,'OHGRATE','ROCEIL','ILBRICK',id=131+n)
        g.gap('h',x-1,0,2,c=152,floor=DECK)
        g.panel(x,-5,'LM14C')
        g.button(x+2.15,-5,'C3KILL','n',n)
        g.block(x-2.3,-2.8,x+.4,-2.3,40,224,168,'LOWOOD','ROCEIL','LOCUBE')
        g.block(x-.5,.15,x+.5,4.7,0,448,236,'OHGRATE',SKY,PIPE)
        g.block(x-2.5,4.85,x+2.5,5.7,-12,448,161,'LMPOOL',SKY,'ILPLANK')
        g.cast((x-1.9,2.2,LEAD),(x+1.2,1.7,COP),(x,3.8,GULL),(x+2.1,-1.7,CART),
               (x-1.5,-1.5,BRO),(x-1.6,-4.1,AID),(x+.5,-4,SHELLS))
    g.start(0,11.8)
    g.cast((0,10,DOUBLE),(1.3,10,ARMOR),(-1.3,10,SHELLS),(-3,12.8,PACK),
           (0,7.6,CLIPS),(2,4,AID),(-2,4,AID),(-1,-2,2002),(1,-2,CLIPS),
           (-1.5,8,SMOKE),(1.5,8,CART),(-2,2.4,GULL),(2,2.3,GULL),(0,1.3,RACER),
           (-4.7,3.6,WINE),(4.7,3.6,BRO),(-1,-5,COP),(1,-5,BRO),(0,-8,LEAD),(2.3,-4,GULL))


def corporate(g):
    g.route=[(0,10),(0,4),(0,0),(-5,-4),(5,-4),(0,-8)]
    g.room(-6,4,6,13,0,240,189,'LOMARB','LOCEIL','LOWOOD')
    g.room(-9,-11,9,4,0,256,180,'LOCARPR','ROCEIL','LOWALLB')
    g.gap('h',-1,4,2,c=168,floor='LMGOLDF')
    g.panel(-3.6,4,'LM15A')
    g.panel(3.6,4,'LM15B')
    g.panel(-4.6,-11,'LM15C')
    g.panel(-9,-2,'LM15B','w')
    g.panel(9,-2,'LM15B','e')
    g.room(-2,-15,2,-11,0,176,235,'LMGOLDF','LOCEIL','LOWOOD')
    # A separate pickup bay on the back wall keeps the giant phone visible.
    g.shutter('h',-.75,-11,1.5,75,'C3OFFICE',floor='LMGOLDF')
    g.plate(0,-15,'C3SLAM',special=243)
    g.button(-9,-7,'C3LINE1','w',1)
    g.button(9,-7,'C3LINE2','e',2)
    g.button(4.6,-11,'C3LINE3','n',3)
    for x in (-4,4):
        g.put(x,9,12031)
        g.block(x-1,7.25,x+1,7.8,38,240,204,'LOMARB','LOCEIL','RODESK')
        for y in (-5.5,-1):
            g.block(x-1.3,y-.37,x+1.3,y+.37,61,256,183,'LOWOOD','ROCEIL','LOCUBE')
            g.block(x-.27,y-.4,x+.27,y+.4,256,256,193,DECK,DECK,'WFBRASS')
    for x in (-7.5,7.5):
        g.block(x-.06,-9,x+.06,2,0,256,225,'ILYELLOW','LOLITE',PIPE)
    # Low circular dais, with cover and a flanking lane to the third line.
    for size,h in [(2.35,10),(1.78,20)]:
        pts=[g.p(size*dx,-7.8+size*dy) for dx,dy in ((-.5,1),(.5,1),(1,.5),(1,-.5),(.5,-1),(-.5,-1),(-1,-.5),(-1,.5))]
        g.kit.layer(pts,h,256,218,'LMGOLDF','ROCEIL','WFBRASS')
    g.start(0,11)
    g.cast((0,10,PACK),(0,9,GUN),(-1.5,9,DOUBLE),(1.5,9,2019),
           (1.5,7,CLIPS),(-1.5,7,SHELLS),(-4.8,5.3,AID),(4.8,5.3,AID),
           (-5,2,CLIPS),(5,2,SHELLS),(0,1,2003),(0,.3,2046),
           (-6,-9,AID),(6,-9,AID),(-7,-3,CLIPS),(7,-3,2046),(0,-4,2013),
           (-2,6,LEAD),(2,6,COP),(0,5,BRO),(-6,1,SMOKE),(6,1,WINE),
           (-6.3,-6,BOT),(7,-5,BRO),(-2,-3,CART),(2,-3,CART),(-4.5,-8,LEAD),
           (6.5,-7.8,COP),(0,-7.8,HR))


def hold(g):
    g.route=[(0,9),(0,4),(-3,0),(3,0),(0,-4)]
    g.room(-7,4,7,12,0,224,221,'WFTILE','LOCEIL','LOWALL')
    g.room(-7,-7,7,4,0,224,150,'LOCARP','LOCEIL','LOWALL')
    g.gap('h',-1,4,2,c=164)
    g.panel(-3.6,4,'LM16A')
    g.panel(3.6,4,'LM16B')
    g.panel(0,-7,'LM16C')
    for x in (-2.6,2.6):
        g.block(x-.27,5.25,x+.27,11,0,207,243,'WFTILE','LOLITE','ROTRUSS')
        g.block(x-.13,5.65,x+.13,5.91,224,224,202,DECK,DECK,'LOGLASS')
    g.button(2.4,-7,'C3GOLD','n',1)
    g.room(7,-6,10,-3,0,144,248,'LMGOLDF','LOCEIL','LMGOLDW')
    g.shutter('v',7,-5.5,2,72,'C3LOBBY')
    g.plate(10,-4.5,'C3TRAIN','e',special=243)
    for x in (-4,4):
        g.block(x-.6,7,x+.6,8,72,224,191,'LOCEIL','LOCEIL','LOCOPY')
        g.put(x,6,CLIPS)
        for y in (-.5,2):
            g.block(x-1.6,y-.22,x+1.6,y+.22,62,224,183,'LOCUBE','LOCEIL','LOCUBE')
            g.block(x-.1,y-.25,x+.1,y+1.1,62,224,186,'LOCUBE','LOCEIL','LOCUBE')
        g.plate(x,-7,'C3BUSY','n')
    # The black toner strips the copies' ink. Only players can cross north.
    g.kit.sign(-896,224,896,224,None,dict(blockmonsters=True))
    g.block(-6.9,-3.25,6.9,-1.75,-12,224,170,'C3TONER','LOCEIL',PIPE)
    g.block(-6.9,-6.9,6.9,-3.25,0,224,213,'LOCARP','LOLITE',PIPE)
    g.start(0,10.5)
    g.cast((0,9,2002),(1,9,ARMOR),(-1,9,CLIPS),(5.5,9,AID),(-5.5,9,AID),
           (0,2.8,CLIPS),(-3,-4.5,MEGA),(3,-4.5,AID),(8.7,-4.5,12064))
    g.put(0,5.5,BOT,270,ambush=True)
    for x,y in [(-3,6),(3,6),(-1.8,8),(1.8,8),(-5,10),(5,10),
                (0,1),(2,1),(-2,1),(5.5,1),(-5.5,1),(3,-1.2),(-3,-1.2)]:
        g.put(x,y,LEAD,ambush=True)


def build(kit, number):
    {12:freight,13:train,14:pier,15:corporate,16:hold}[number](City(kit))
