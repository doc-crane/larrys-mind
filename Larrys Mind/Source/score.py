"""General MIDI score. 96 ticks/quarter, no sampled recordings or external files."""
from pathlib import Path
import struct,random
folder=Path(__file__).resolve().parent/'mod/music'
folder.mkdir(exist_ok=True)
def vlq(v):
    buf=[v&127]
    while v>127:
        v>>=7
        buf.insert(0,(v&127)|128)
    return bytes(buf)
def song(name,bpm,voices):
    global events
    events=[(0,b'\xff\x51\x03'+round(60000000/bpm).to_bytes(3,'big'))]
    for ch,(prog,vol,pan) in enumerate(voices):
        events.extend([(0,bytes([192+ch,prog])),(0,bytes([176+ch,7,vol])),(0,bytes([176+ch,10,pan]))])
    title=name.encode('ascii')
    events.append((0,b'\xff\x03'+vlq(len(title))+title))
def note(ch,t,n,dur,v):
    events.extend([(round(t*24),bytes([144+ch,n,v])),(round((t+dur)*24),bytes([128+ch,n,0]))])
def finish(tag,steps):
    track=b'';prev=0
    for t,data in sorted(events):
        track+=vlq(t-prev)+data;prev=t
    track+=vlq(steps*24-prev)+b'\xff\x2f\x00'
    (folder/(tag+'.mid')).write_bytes(b'MThd'+struct.pack('>IHHH',6,0,1,96)+b'MTrk'+struct.pack('>I',len(track))+track)

def intro():
    # Two slow bars at half time. A small instrumental nod to Tha Crossroads.
    song('Tha Crossroads - Tempo radio',72,[(4,98,62),(48,64,47),(33,101,64),(10,64,78),(52,60,76)])
    for t,n in enumerate([30,32,33,33,30,32,33,33]):
        note(2,t*4,n,3.85,105)
        for pitch in {30:[54,57,61],32:[56,59,63],33:[57,61,64]}[n]:
            note(1,t*4,pitch,3.9,66)
    for n in [68,71]:note(4,0,n,30,52)
    for t,n,du in [(0,76,2.8),(3,75,1),(4,76,2),(6,78,1.9),(8,80,5.5),(14,76,1),(16,68,5),(22,73,1.7),(24,71,4),(29,66,1),(30,68,1.8)]:
        note(0,t,n,du,103);note(3,t+.15,n-12,du*.8,63)
    for t in range(0,32,2):note(9,t,42,.7,48 if t%4 else 75)
    for t in (0,7,10,16,18,23,26):note(9,t,36,1,102)
    for t in (4,12,20,28):note(9,t,38,.8,86);note(9,t+.08,39,.6,74)
    finish('LMTEMPO',32)

def battle(i,title,bpm,base,roots,pattern,hook):
    rng=random.Random(472+i)
    song(title,bpm,[(30,100,24),(29,85,101),(34,116,64),(81 if i==2 else 30,84,60),
                    (14 if i==4 else 48,55,85),(38,82,64),(62,52,42)])
    # Verse, turnaround, high melody, breakdown, variation and double-time coda.
    for bar in range(48):
        t=bar*16;part=bar//8
        root=base+roots[(bar+part*2)%8]
        half=part==3 or (part==0 and i==2)
        kick=[0,3,6,10,14] if half else [0,2,6,7,10,14]
        if part==5:kick=[0,1,2,3,6,7,8,9,10,11,14,15]
        for x in kick:note(9,t+x,36,.8,115 if x%2==0 else 98)
        for x in ([8] if half else [4,12]):
            note(9,t+x,38,1,118)
            if i==2 or half:note(9,t+x+.08,39,.7,91)
        for x in range(0,16,2):
            note(9,t+x,51 if part in (2,5) else (46 if x==14 else 42),1.4,92 if x%4==0 else 61+rng.randint(0,11))
        if bar%4==0:note(9,t,49,3,105)
        if bar%8==7:
            for j,n in enumerate((38,48,47,45,43,41)):note(9,t+10+j,n,.76,114)
        hits=[(0,0),(6,0),(10,7),(13,1)] if half else pattern
        for j,(x,delta) in enumerate(hits):
            n=root+delta
            span=(hits[j+1][0] if j+1<len(hits) else 16)-x
            length=min(span-.12,3.7 if half or delta or part in (2,4) else 1.25)
            note(2,t+x,n-12,span-.12,112)
            if i==2 or half:note(5,t+x,n-12,span-.18,82)
            if i==2 and part==0 and bar<4:continue
            for ch in [0,1]:
                offset=.09*ch
                note(ch,t+x+offset,n,length,109 if delta else 94)
                note(ch,t+x+offset,n+7,length,91)
                if x==0:note(ch,t+x+offset,n+12,length,82)
        if part in (1,2,4,5) or i==4 or (i==2 and half):
            for k,s in enumerate(hook):
                if s is None:continue
                at=t+k*2
                pitch=base+24+s+(0 if bar%2==0 else roots[bar%8])
                chan=4 if part in (0,3) or (i==4 and part==1) else 3
                note(chan,at,pitch,1.8,90 if k%2==0 else 74)
                if part==4:note(6,at,pitch-12,1.6,82)
    finish('LMRUN'+str(i),48*16)

intro()
battle(1,'Kiln Teeth',164,40,[0,0,3,1,0,0,6,5],[(0,0),(2,0),(3,0),(5,7),(8,0),(10,0),(11,0),(14,3)],[12,None,10,7,6,7,3,None])
battle(2,'Higgins After Dark',142,38,[0,0,-2,-2,3,0,1,0],[(0,0),(3,0),(6,12),(8,0),(11,7),(14,1)],[7,10,None,7,5,None,3,0])
battle(3,'Closing Time',178,39,[0,1,0,6,0,1,3,1],[(0,0),(1,0),(4,3),(6,0),(8,0),(9,0),(12,6),(14,5)],[0,7,12,13,12,7,10,6])
battle(4,'Last Ride at Lions Park',172,38,[0,0,5,3,0,7,6,1],[(0,0),(2,7),(4,0),(5,0),(7,1),(9,0),(12,6),(14,3)],[12,7,3,7,12,13,10,7])
