"""Corporate, Line One. North is up and each plan unit is 128 Doom units.

MAP12 is works.py. Its supervisor's phone is the way into MAP16.
MAP13 is santa.py. MAP14 twin projection booths.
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
    from works import works
    from santa import village
    {12:works,13:village,14:pier,15:corporate,16:hold}[number](City(kit))
