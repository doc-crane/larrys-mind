"""Corporate, Line One. North is up and each plan unit is 128 Doom units.

MAP12 is works.py. Its supervisor's phone is the way into MAP16.
MAP13 is santa.py. MAP14 is strat.py. MAP15 is schaum.py. CityShift saves every latch with the map, including the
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
    from strat import mall
    from schaum import mall as place
    {12:works,13:village,14:mall,15:place,16:hold}[number](City(kit))
