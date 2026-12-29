"""Dead Air. Grid squares are 128 units. MAP23 is diner.py and MAP26 is station.py. The club and game show live in backstage.py."""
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


def build(kit,number):
    from diner import build as diner
    from station import build as station
    {23:diner,24:video,26:station}[number](G(kit))
