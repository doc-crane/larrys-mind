"""Chapter 1 static enemy-radius and normal-skill pickup audit. Run from Source: python combat_audit.py."""
import inspect
import runpy
import sys
import os
from unittest.mock import patch
from pathlib import Path
from collections import Counter
sys.path.append(str(Path(__file__).resolve().parents[2]/'.build'/'deps'))
from shapely import STRtree
from shapely.geometry import Point, box

root = Path(sys.argv[1]).resolve() if len(sys.argv)>1 else Path(__file__).resolve().parent
sys.path.insert(0,str(root))
os.chdir(root)
sys.dont_write_bytecode=True
bounds={1:(16,56),12001:(20,66),12002:(34,112),12007:(34,112),12084:(32,108),12003:(21,66),12004:(17,65),12005:(16,64),12006:(16,60),2035:(10,42)}
checked=[]
progress=[]
def check(number,faces,attrs,things,threat):
    solids=[]
    tree=STRtree([g for g,i in faces])
    issues=[]
    for t in things:
        x,y,typ=t['x'],t['y'],t['type']
        r,h=bounds.get(typ,(0,0))
        if not r:continue
        def issue(reason):
            issues.append((typ, x, y, reason))
        pt=Point(x,y)
        a=next((attrs[faces[j][1]][0] for j in tree.query(pt,predicate="intersects")),None)
        if not a:
            issue("Outside level")
            continue
        z=a['heightfloor']
        shape=box(x-r+.01,y-r+.01,x+r-.01,y+r-.01)
        adj=[faces[j] for j in tree.query(shape,predicate="intersects")]
        if shape.area-sum(g.intersection(shape).area for g,i in adj)>.01:
            issue("Intersects void or single-sided wall")
        for g,i in adj:
            b,w=attrs[i]
            if b['heightfloor']-z>24 or b['heightceiling']-z<h or w in ('-','RFMESH'):
                issue(f"Intersects {w}: floor {b['heightfloor']}, ceiling {b['heightceiling']}, spawn z {z}")
        if a['texturefloor'] in ('WFWOOD','WFRAIL','RFTIMB') and z>=32:
            issue(f"Check elevated spawn at z={z} on {a['texturefloor']}")
        for xx,yy,rr,tt,zz,hh in solids:
            if abs(xx-x)<r+rr and abs(yy-y)<r+rr and z<zz+hh and zz<z+h:
                issue(f"Overlaps {tt} at ({xx},{yy})")
        solids.append((x,y,r,typ,z,h))
    print(f'MAP{number:02}: {len(solids)} solid starts including hard, {len(issues)} findings')
    for row in issues: print(' ',*row)
    print('  Normal pickups:',dict(sorted(Counter(t['type'] for t in things if t['skill3'] and (5<=t['type']<=2049 or t['type']==12040)).items())))
    checked.append(len(issues))
    # Smoke Dude creates a Vibe Girl at runtime. Count that as a second actor.
    for skill in (1,3,4):
        counts=Counter(t['type'] for t in things if t['skill'+str(skill)] and (12001<=t['type']<=12006 or t['type'] in (12007,12084)))
        effective=sum(counts.values())+counts[12003]
        assert counts[12007 if number==4 else 12002]==1, (number,skill,'missing or duplicate boss')
        if number==4:assert counts[12084]==1, (number,skill,'missing or duplicate arena encounter')
        print(f'  Skill {skill}: {effective} expected opponents (includes Smoke Dude partners)')
        # The driving section adds several easy roadkills before the village.
        # Compare the tuned combat budget, while still reporting actual counts.
        if skill==3:progress.append(threat(things,skill,number))
    # Each chapter's new weapon must remain available on the main map.
    weapon={1:2002,2:82,3:2003,4:2004}[number]
    assert any(t['type']==weapon and t['skill3'] for t in things), (number,'missing chapter weapon')

def examine(path,data):
    scope=inspect.currentframe().f_back.f_locals
    if scope['number']>4:return len(data)
    check(scope['number'],scope['faces'],scope['attrs'],inspect.currentframe().f_back.f_globals['things'],inspect.currentframe().f_back.f_globals['threat'])
    return len(data)

with patch.object(Path,'write_bytes',examine):
    runpy.run_path(str(root/'level.py'))
assert len(checked)==4, checked
assert progress==sorted(progress), ('normal threat regression',progress)
sys.exit(1 if any(checked) else 0)
