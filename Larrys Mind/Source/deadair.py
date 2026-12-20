"""Dead Air. Grid squares are 128 units. The club and game show live in backstage.py."""
from gridkit import G, WALL
from home import panel

COP,CART,BRO,LEAD,SMOKE,RACE,WINE = 12100,12101,12102,12001,12003,12004,12005
ARMOR,MED,SHELL,CLIP,CAKE=2018,2012,2049,2048,12040
TRIM,SKY,LAMP='RMPIPE','F_SKY1','LOLITE'
TILE,RED,BLUE,BRICK='WFTILE','LOCARPR','WFMINT','ILBRICK'


def put(g,kind,*spots):
    for x,y in spots:g.put(x,y,kind,90 if kind==1 else None,ambush=kind in (COP,CART,BRO,LEAD,SMOKE,RACE,WINE,12206,12501))


def placard(g,x,y,tex,face='n',special=0,z=30):
    horizontal=face in 'ns'
    g.plaque('h' if horizontal else 'v',x-.5*horizontal,y-.5*(not horizontal),1,
             1 if face in 'nw' else -1,tex,z,64,TRIM,251,'WFGOLD',TRIM,special)


def opening(g,x,y,width=2):
    g.gap('h',x-width/2,y,width,0,168,236,'WFGOLD',LAMP,TRIM)


def booth(g,x,y,ceil):
    # Cushions, chrome table, two tall red backrests and a ceiling light.
    for k in (-1,1):
        b=y+k*.76
        g.block(x-.7,b-.18,x+.7,b+.18,20,ceil,189,'WFBOOTH','WFCEIL',RED)
        b+=k*.2
        g.block(x-.7,b-.07,x+.7,b+.07,52,ceil,183,RED,'WFCEIL','WFBOOTH')
    g.block(x-.62,y-.31,x+.62,y+.31,36,ceil,231,'WFMINT',LAMP,'C3STEEL')
    g.put(x,y,12033)


def diner(g):
    # The front doors frame two views into the dining room. Take the blue
    # ticket to the kitchen. Two alleys lead around the reefer out back.
    g.route=[(10,21),(7,16),(13,16),(10,12),(10,8),(6,6),(14,6),(10,3)]
    g.room(2,17,18,23,0,360,165,'ILROAD',SKY,'ILBRICK')
    g.room(2,10,18,17,0,212,205,'TXCHECK','WFCEIL','WFBRICK')
    g.room(5,6,15,10,0,160,194,TILE,'WFCEIL','WFTILE')
    g.room(1,1,19,6,0,360,178,'LMGRAVL',SKY,BRICK)
    for x in (4,6,14,16):
        g.block(x,19,x+.05,22.85,0,360,197,'ILYELLOW',SKY,TRIM)
    for x in (7,13):
        opening(g,x,17,2)
        g.put(x,17.3,12080,arg0=9)
    panel(g,10,17,'LM23A')
    panel(g,2,20,'LM26C','w',18)
    panel(g,18,20,'TXFLY','e')
    for x in (3.8,16.2):
        for y in (11.85,15.1):booth(g,x,y,212)
    for x in (6.7,13.3):
        g.block(x-1.3,11.52,x+1.3,12,40,212,228,'WFCAFE',LAMP,RED)
        for j in (-.95,0,.95):
            g.kit.layer(g.kit.octagon(*g.p(x+j,12.45),21),23,212,195,RED,'WFCEIL','C3STEEL')
    panel(g,6.7,10,'LM23B')
    panel(g,13.3,10,'LM23C')
    panel(g,10,17,'LM23C','s')
    g.door('h',9,10,2,'TXBLUE',130,floor='WFGOLD',ceil=LAMP)
    # The ticket is on an eight-unit illuminated pad in the middle of the aisle.
    g.block(9.48,12.7,10.52,13.74,8,212,255,'WFGOLD',LAMP,'WFGOLD')
    put(g,5,(10,13.25))
    g.room(18,11,21,16,0,128,202,'LMGOLDF',LAMP,'LMGOLDW',special=1024)
    g.secret_door('v',18,13,1,'LMHS2','WFBRICK')
    put(g,83,(19.5,13.5))
    put(g,12063,(19,12),(20,12),(19,15),(20,15))
    for x in (8.5,11.5):
        g.block(x-.36,7,x+.36,9,51,160,194,'RMDECK',LAMP,'LMSTOVE')
    panel(g,10,6,'LM23B',height=150)
    for x in (6.8,13.2):opening(g,x,6,1.6)
    for x,y in ((5.1,3.4),(12,4.45),(15,2.6)):
        g.block(x-1,y-.45,x+1,y+.45,108,360,175,'RMDECK',SKY,'ILCARGO')
    placard(g,10,1,'TXEXIT',special=243)
    for x in (9.18,10.82):g.put(x,1.4,12080,arg0=9)
    panel(g,5,1,'LM24A')
    panel(g,15,1,'LM26C')
    put(g,1,(10,21.6))
    put(g,82,(10,20.8))
    put(g,ARMOR,(10.6,20.6))
    put(g,2002,(10,14.65))
    put(g,CLIP,(10,14.1),(9,8),(13.1,5.1))
    put(g,MED,(4,18),(5.45,10.6),(14,9.3),(8,1.8))
    put(g,SHELL,(9.45,20.6),(7,15),(13,15),(10,7.2),(6.8,5.15))
    put(g,CAKE,(6.3,10.6),(13.8,10.6))
    put(g,BRO,(6,18.8),(14,18.1),(4.1,21.6),(5.4,13.35),(14.6,14.7),(8,14),(6.3,8.9),(10.5,6.75),(11,1.7),(18,4))
    put(g,COP,(15.8,20.3),(12.2,13.7),(7.5,10.6),(13,7),(3,2),(16.4,4))
    put(g,LEAD,(7.9,16.25),(8.4,12.6),(6,7.2),(8,2.3),(17.6,1.9))
    put(g,CART,(10.05,11),(7,4.1))
    put(g,SMOKE,(11.9,15.9))
    put(g,RACE,(10,8.35),(14.4,4.2))
    put(g,WINE,(3,13.5),(9.35,3.65))


def video(g):
    # Two independent returns. The shelves run crosswise with three clear
    # aisles. A shortcut through the center opens only after both returns.
    g.route=[(10,18),(10,12),(4,11),(16,11),(4,6),(16,6),(10,5),(10,2)]
    g.room(4,15,16,20,0,224,185,'OHCARP','LOCEIL','WFBRICK')
    g.room(0,4,20,15,0,208,182,'LOCARP','WFCEIL','LMVELV')
    g.room(6,0,14,4,0,200,188,'LMGRATE','ROTRUSS','TXDECK')
    panel(g,10,15,'LM24A')
    for x in (6.7,13.3):
        opening(g,x,15)
        g.put(x,14.5,12080,arg0=9)
    panel(g,4,17.5,'TXFLY','w')
    panel(g,16,17.5,'TXDECK','e')
    for x,tex,floor in [(4,'LM24B','LOCARPR'),(16,'LM24C','WFMINT')]:
        g.block(x-1.6,4.25,x+1.6,14.75,0,208,206,floor,LAMP,TRIM)
        for y in (8.3,11.8):
            for dx in (-2.15,2.15):
                g.block(x+dx-1.35,y-.23,x+dx+1.35,y+.23,80,208,186,TRIM,'WFCEIL','HCVHS')
        panel(g,0 if x==4 else 20,6.2,tex,'w' if x==4 else 'e')
        panel(g,0 if x==4 else 20,13,tex,'w' if x==4 else 'e')
        panel(g,x,15,tex,'s')
        # No invisible switch volumes. Trigger and animated indicator are on the same wall.
        placard(g,x,4,'TXHOR' if x==4 else 'TXSCI',special=(130,810+(x==16)))
        g.put(x,4.3,12500,id=810+(x==16),arg0=int(x==16))
        for offset in (-.75,.75):g.put(x+offset,4.44,12080,arg0=9)
    for x in (8.3,11.7):
        g.block(x-.29,6.6,x+.29,9.9,112,208,170,TRIM,'LOCEIL','HCCRT')
    # Green return slot unlocks the stockroom, including a secret rental.
    g.shutter('h',9,4,2,70,'TXSTORE',floor='WFGOLD',ceil=LAMP)
    placard(g,10,0,'TXEXIT',special=243)
    panel(g,6,2,'TXDECK','w')
    panel(g,12.2,0,'TXFLY')
    g.room(14,1,17,3,0,134,200,'WFMINT',LAMP,'LMVELV',special=1024)
    g.secret_door('v',14,1.5,1,'LXHS','TXDECK')
    placard(g,17,2,'TXPLAY','e',244)
    put(g,1,(10,18.7))
    put(g,2002,(10,17.8))
    put(g,82,(9.32,17.8))
    put(g,ARMOR,(10.7,17.8))
    put(g,CLIP,(10,17.25),(6,10),(14,10),(10,6))
    put(g,SHELL,(10.5,16.8),(4,9),(16,9),(9,2.6))
    put(g,MED,(2,14),(18,14),(1,5),(19,5),(12.5,3))
    put(g,CAKE,(15,2))
    put(g,BRO,(5.35,16.25),(14.5,17),(4,12.5),(6,13.8),(16.55,11.6),(1.4,9.6),(7.25,9),(10,8.15),(17,10.5),(13,6.3),(7.1,1.5),(13,1.8))
    put(g,COP,(1,13.7),(18.6,12.6),(4,6),(17,5.6),(10.4,5.9),(11.5,2.3))
    put(g,LEAD,(12,12),(2.5,6.7),(15,6.3),(8.1,2))
    put(g,CART,(4.45,9.7),(16,9.35),(9,11.7))
    put(g,WINE,(8,5.35),(7.1,3.1))
    put(g,RACE,(10,13.45),(16,13.9))
    put(g,12206,(12,5.6))


def station(g):
    # The producer's booth separates the lobby and studio. The record light
    # is a real switch. Cover in the studio is taller than the DJ's muzzle.
    g.route=[(9,20),(9,16),(5,13),(13,13),(9,12),(9,7),(9,3)]
    g.room(3,16,15,22,0,256,190,'LOMARB','LOCEIL','LOWALL')
    g.room(1,10,17,16,0,198,170,'LOCARPR','ROTRUSS','LMVELV')
    g.room(0,0,18,10,0,280,179,'ROSTGF','ROTRUSS','WFOAK')
    panel(g,9,16,'LM26A')
    for x in (5.7,12.3):
        opening(g,x,16)
        g.put(x,16.45,12080,arg0=9)
    for x,f in [(3,'w'),(15,'e')]:
        panel(g,x,19,'LM26C',f)
    for x in (4.5,13.5):
        g.block(x-.55,11.8,x+.55,14,86,198,177,'RMDECK','ROTRUSS','TXDECK')
        panel(g,x,10,'LM26B')
    placard(g,9,10,'TXLIVE',special=(130,810))
    g.put(9,10.3,12500,id=810,arg0=0)
    for x in (6.8,11.2):
        g.shutter('h',x-1,10,2,70,'TXLOCK',floor='WFGOLD',ceil=LAMP)
        # Two lobby lighting bays split the facing lines. Keep a continuous
        # door across each opening instead of restarting at the light seam.
        a,b = g.p(x-1,10)
        g.kit.sign(a,b-WALL,a+256,b-WALL,'TXLOCK')
    for x in (3.5,14.5):
        panel(g,x,0,'LM26C')
        for y in (3.2,7.5):
            g.block(x-.65,y-.6,x+.65,y+.6,128,280,184,'RMDECK','ROTRUSS','LORACK')
    for x,f in [(0,'w'),(18,'e')]:
        panel(g,x,5,'LM26B',f)
        placard(g,x,8,'TXMUTE',f,(130,811))
    g.put(.27,8,12500,id=811,arg0=1)
    # A low octagonal stage with a pair of climbable 12-unit steps.
    for r,h in ((362,12),(300,24)):
        g.kit.layer(g.kit.octagon(*g.p(9,4),r),h,280,201+h,'WFWOOD','LOLITE','WFGOLD')
    g.room(7,-2,11,0,0,160,215,'WFGOLD',LAMP,TRIM)
    g.shutter('h',8,0,2,71,'TXLOCK',floor='WFGOLD',ceil=LAMP)
    placard(g,9,-2,'TXEXIT',special=243)
    for x in (7.6,10.4):g.put(x,.5,12080,arg0=9)
    g.put(9,4,12501,270,ambush=True)
    put(g,1,(9,20.6))
    put(g,2002,(9,19.9))
    put(g,82,(8.3,19.9))
    put(g,ARMOR,(9.7,19.9))
    put(g,SHELL,(8.3,19.25),(2,13),(16,13),(9,11.5),(9,8.6),(9,1),(1,5),(17,5))
    put(g,CLIP,(9,19.3),(6,12),(12,12),(8,11.4),(10,11.4),(5.6,4),(12.4,4))
    put(g,MED,(3.85,17.5),(15.8,10.8),(2,2),(16,2),(5,9),(13,9))
    put(g,CAKE,(9,6.6))
    put(g,BRO,(5.1,18),(12.5,17.6),(4.2,20),(6.9,13),(3.4,11.3),(14.65,14.2),(10,14),(8,7.3),(10.5,7.5),(13,1.1))
    put(g,LEAD,(12.1,20.7),(4.4,14.85),(11.5,11.6),(1.2,5),(16.7,5))
    put(g,COP,(6,17),(15.3,11.6),(7.1,14.5),(5.1,6),(12.8,5.2))
    put(g,CART,(2.65,13),(12.1,14.6),(8,12))
    put(g,RACE,(9,15.1),(12.5,2))
    put(g,WINE,(14,18.7),(6.5,2.2))
    put(g,12206,(9.5,12.65))


def build(kit,number):
    {23:diner,24:video,26:station}[number](G(kit))
