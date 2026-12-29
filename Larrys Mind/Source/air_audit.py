"""Run after build.py. Check Dead Air spawns, routes and controls in the WADs.

Static checks use Doom's square bounds and the compiled linedefs. Trigger timing
and combat still need an engine pass.
"""
from collections import Counter
from itertools import combinations
from pathlib import Path
import re

from shapely import LineString, Point, box
from barrier_audit import read_map
from walk_audit import ENEMIES, position, walk_regions


MOD = Path(__file__).resolve().parent / 'mod'
RADII = {1:16, 12001:20, 12003:21, 12004:17, 12005:16, 12006:16,
         12100:18, 12101:24, 12102:16, 12104:17, 12106:24, 12206:23, 12501:30,
         **dict.fromkeys(range(12060,12063),13), 12065:13, 12066:13}
SWITCHES = {23:{810:['DNBELA']},
            24:{810:['ORDJA']},
            25:{810:['TXMIX'],811:['TXMIX']},
            26:{810:['TXLIVE'],811:['TXMUTE','TXMUTE'],812:['WXMAIA']}}
REWARDS = {5,82,83,2002,2012,2018,2047,2048,2049,12040,12063,12064,17}


def endpoints(data, line):
    return [(data['vertex'][line[k]]['x'],data['vertex'][line[k]]['y']) for k in ('v1','v2')]


def approach(data, line):
    # Stand 36 units from the middle of the panel on its usable (front) side.
    (x,y),(u,v) = endpoints(data,line)
    scale = 36/((u-x)**2+(v-y)**2)**.5
    return Point((x+u)/2+(v-y)*scale, (y+v)/2-(u-x)*scale)


def clearance(data):
    solids = [t for t in data['thing'] if t['type'] in RADII]
    for a,b in combinations(solids,2):
        distance = max(abs(a['x']-b['x']),abs(a['y']-b['y']))
        if distance < RADII[a['type']]+RADII[b['type']] and any(
                a['skill%d'%k] and b['skill%d'%k] for k in range(1,6)):
            yield f"{a['type']} at {position(a)} overlaps {b['type']} at {position(b)}"
    # Check the starting footprint against walls, closed shutters and ledges.
    for line in data['linedef']:
        if line.get('twosided') and not line.get('blocking'):
            sides = [data['sector'][data['sidedef'][line[k]]['sector']] for k in ('sidefront','sideback')]
            floors = [s['heightfloor'] for s in sides]
            if max(floors)-min(floors)<=24 and min(s['heightceiling'] for s in sides)-max(floors)>=72:
                continue
        (x,y),(u,v) = endpoints(data,line)
        for t in solids:
            r = RADII[t['type']]-.01
            if not (min(x,u)-r<t['x']<max(x,u)+r and min(y,v)-r<t['y']<max(y,v)+r):
                continue
            if LineString([(x,y),(u,v)]).intersects(box(t['x']-r,t['y']-r,t['x']+r,t['y']+r)):
                yield f"{t['type']} at {position(t)} touches solid edge {(x,y)} to {(u,v)}"


def show_doors(data, start, exit_point):
    # Each numbered door has to work by itself. Treat the two unchosen
    # sectors as untagged solid walls for the duration of each check.
    doors = [l for l in data['linedef'] if l.get('special')==11 and not l.get('secret')]
    for choice in (1,2,3):
        faces = [l for l in doors if l.get('arg0')==choice and l.get('playeruse')
                 and data['sidedef'][l['sidefront']].get('texturetop')==f'TXDATE{choice}']
        if len(faces)!=2:
            yield f'contestant door {choice} needs two usable faces'
        others = {1,2,3}-{choice}
        sectors = [dict(s,id=0) if s.get('id') in others else s for s in data['sector']]
        test = dict(data,sector=sectors)
        for closed in (choice,None):
            area = next(a for a in walk_regions(test,closed) if a.contains(start))
            if area.contains(exit_point)!=(closed is None):
                yield f'contestant door {choice} bypassed or blocked'
            if closed and not any(area.contains(approach(data,l)) for l in faces):
                yield f'cannot use contestant door {choice} from the lobby'


def audit(n, data, info):
    things, lines = data['thing'], data['linedef']
    yield from clearance(data)
    start, = [position(t) for t in things if t['type']==1]

    def route(closed=None):
        return next(area for area in walk_regions(data, closed) if area.contains(start))

    full = route()
    for t in things:
        kind = t['type']
        if kind in ENEMIES or kind==12501:
            if kind not in RADII:
                yield f'unknown enemy radius for {kind}'
            if not full.contains(position(t)):
                yield f'enemy {kind} unreachable at {position(t)}'
        if kind in REWARDS and full.distance(position(t))>32:
            yield f'unreachable pickup {kind} at {position(t)}'

    # Treat only the tested lock as closed. Check both sides of the progression.
    gate = {23:1,24:1,25:1,26:1}.get(n)
    locked = route(gate) if gate else None
    if n in (23,24,25,26):
        # Blue key and door, red key and door, then the switch that opens the gate.
        for key,tag,lock,name in ((5,1,130,'blue'),(13,2,129,'red')):
            cards = [t for t in things if t['type']==key]
            if not cards or not all(route(tag).contains(position(t)) for t in cards):
                yield f'{name} key missing or behind its own door'
            if not any(l.get('special')==13 and l.get('arg0')==tag and l.get('arg3')==lock
                       and l.get('playeruse') for l in lines):
                yield f'{name} door lost its lock'
        if any(locked.contains(position(t)) for t in things if t['type']==13):
            yield 'red key reachable without the blue one'
        gate = {23:70,24:70,25:70,26:72}[n]
        locked = route(gate)
    controls = [l for l in lines if l.get('special') in (130,243,244)]
    expected = [(243,0,'DNEXIT' if n==23 else 'TXEXIT')]
    if n==24:
        expected.append((244,0,'TXPLAY'))
    for tag, names in SWITCHES.get(n,{}).items():
        expected.extend((130,tag,name) for name in names)
        relays = [t for t in things if t['type']==12500 and t.get('id')==tag]
        if len(relays)!=1 or relays[0].get('arg0',0)!=tag-810 or not all(
                relays[0]['skill%d'%k] for k in range(1,6)):
            yield f'missing or incorrect relay {tag}'
    def label(l):
        if not l.get('twosided'):
            return data['sidedef'][l['sidefront']].get('texturemiddle')
        faces = [data['sidedef'][l[k]].get('texturebottom') for k in ('sidefront','sideback')]
        return next((f for f in faces if f in ('DNBELA','WXMAIA')), None)
    actual = [(l['special'],l.get('arg0',0),label(l)) for l in controls]
    if Counter(expected)!=Counter(actual):
        yield f'incorrect controls {actual}'
    studio = route(70) if n==26 else None
    for line in controls:
        p = approach(data,line)
        if line.get('twosided') and line.get('playeruseback') and not full.contains(p):
            p = approach(data,dict(line,v1=line['v2'],v2=line['v1']))
        if (line.get('twosided') and not line.get('playeruseback')) or not line.get('playeruse') or not full.contains(p):
            yield f'control unreachable at {p}'
        if line['special'] in (243,244):
            if locked is not None and locked.contains(p) and (n,line['special'])!=(24,244):
                yield f'exit bypasses shutter {gate}'
            if n==27:
                yield from show_doors(data,start,p)
        elif n==26:
            want = {810:(True,True),811:(False,True),812:(False,False)}[line['arg0']]
            if (studio.contains(p),route(71).contains(p))!=want or not locked.contains(p):
                yield f'studio controls on wrong side of gate at {p}'
        elif not locked.contains(p):
            yield f'switch behind its own gate at {p}'
    if n==26:
        bosses = [t for t in things if t['type']==12501]
        if len(bosses)!=1 or studio.contains(position(bosses[0])) or not route(71).contains(position(bosses[0])):
            yield 'DJ is missing or in the wrong room'

    block = re.search(rf'\bmap MAP{n}\b[^{{]*\{{([^}}]*)\}}',info)
    target = {26:'EndSequence, "LMEnding5"',27:'"MAP25"'}.get(n,f'"MAP{n+1}"')
    if not block or not re.search(r'\bnext\s*=\s*'+re.escape(target),block[1]):
        yield f'missing exit to {target}'
    if n==24 and (not block or not re.search(r'secretnext\s*=\s*"MAP27"',block[1])):
        yield 'missing secret route to Tracking Error'


if __name__=='__main__':
    info = (MOD/'MAPINFO').read_text(encoding='utf8')
    errors = []
    for n in range(23,28):
        data = read_map(MOD/'maps'/f'MAP{n}.wad')
        errors.extend(f'MAP{n} {error}' for error in audit(n,data,info))
    if errors:
        raise SystemExit('\n'.join(errors))
    print('Dead Air passed spawn clearance, pickup, switch, gate and exit checks.')
