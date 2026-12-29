"""Corporate, Line One. North is up and each plan unit is 128 Doom units.

MAP12 is works.py. Its supervisor's phone is the way into MAP16.
MAP13 is santa.py. MAP14 is strat.py. MAP15 is schaum.py. MAP16 is callcenter.py. CityShift saves every latch with the map, including the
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


def build(kit, number):
    from works import works
    from santa import village
    from strat import mall
    from schaum import mall as place
    from callcenter import floor
    {12:works,13:village,14:mall,15:place,16:floor}[number](City(kit))
