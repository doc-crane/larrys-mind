"""Check campaign spawns and gates in compiled maps. Run python walk_audit.py.

This static test models a 16-radius, 56-high walker taking steps of up to 24.
It treats tagged shutters as open unless testing a specific lock. Scripted rides,
teleports and their activation timing need separate in-game checks.
"""
from pathlib import Path

from shapely import MultiPoint, Point, box, union_all

from barrier_audit import read_map


from encounters import ENEMIES


def position(thing):
    return Point(thing['x'], thing['y'])


def walk_regions(data, closed=None):
    # Doom uses square actor bounds. Expand each obstacle by half the
    # player width, then identify connected regions of valid player centers.
    r = 15.99  # Keep exactly 32-unit passages open despite floating-point noise.
    obstacles = []
    for line in data['linedef']:
        # Both breakable vinyl shop panes are passable after impact.
        if line.get('twosided') and (not line.get('blocking') or line.get('special') == 49):
            sectors = [data['sector'][data['sidedef'][line[key]]['sector']]
                       for key in ('sidefront', 'sideback')]
            floors = [data['drops'][s['id']] if s.get('id') in data.get('drops', ()) and s['id'] != closed
                      else s['heightfloor'] for s in sectors]
            ceilings = [s['heightceiling'] + (128 if s.get('id') and s['id'] != closed
                        and s['heightceiling'] == s['heightfloor'] else 0) for s in sectors]
            if max(floors) - min(floors) <= 24 and min(ceilings) - max(floors) >= 56:
                continue
        ends = [data['vertex'][line[k]] for k in ('v1', 'v2')]
        corners = [(v['x']+dx, v['y']+dy) for v in ends for dx in (-r, r) for dy in (-r, r)]
        obstacles.append(MultiPoint(corners).convex_hull)
    walls = union_all(obstacles)
    # The outer component is void, never a valid spawn region.
    bounds = box(*walls.bounds).buffer(64)
    return [area for area in bounds.difference(walls).geoms if not area.intersects(bounds.boundary)]


def check_map(path):
    data = read_map(path)
    if path.stem == 'MAP14':
        data['drops'] = {90: 0}  # The escalator barrier sinks when the breaker is thrown.
    if path.stem == 'MAP19':
        data['drops'] = {71: 0, 72: 0}  # Chain link gates sink when a projector is lit.
    if path.stem == 'MAP21':
        data['drops'] = {75: 128}  # The backyard fence sinks when the key is taken.
    regions = walk_regions(data)
    lines = data['linedef']
    things = data['thing']
    # Doors on the far side of a wall and backward-facing lifts can appear
    # reachable when all moving sectors are treated as open.
    openings = {n: 0 for n, s in enumerate(data['sector'])
                if s.get('id') and s['heightceiling'] == s['heightfloor']}
    lifts = set()
    for line in lines:
        if not line.get('twosided') or line.get('blocking'):
            continue
        a, b = (data['sidedef'][line[side]]['sector'] for side in ('sidefront', 'sideback'))
        for edge, other in ((a, b), (b, a)):
            room = data['sector'][other]
            if edge in openings and room['heightceiling'] - room['heightfloor'] >= 56:
                openings[edge] += 1
        if line.get('special') == 62:
            tag = line['arg0']
            lifts.add(tag)
            if (data['sector'][b].get('id') != tag or not line.get('playeruse')
                    or not line.get('repeatspecial')):
                yield f'lift {tag} needs a repeatable control facing the approach'
    for index, count in openings.items():
        if count < 2:
            yield f"shutter {data['sector'][index]['id']} has fewer than two open edges"
    expected = {2: {67}, 3: {68, 105}, 4: {69}, 5: {70}, 6: {71, 72}, 7: {30}, 8: {30}, 9: {10}}
    if lifts != expected.get(int(path.stem[3:]), set()):
        yield f'unexpected lift controls {sorted(lifts)}'
    destinations = {line.get('arg0') for line in lines if line.get('special') in (70, 71)}
    starts = [position(t) for t in things if t['type'] == 1 or
              (t['type'] == 14 and t.get('id') in destinations)]
    if path.stem == 'MAP08':
        starts.append(Point(3800, -2630))  # Pontoon landing on the island.
        starts.extend(position(t) for t in things if t['type'] == 12126)  # Chase cut.
        for tag, shore in [(853, (3790, -2624)), (856, (5556, -2880))]:
            stop = next((t for t in things if t.get('id') == tag and t['type'] == 9001), None)
            if (not stop or stop.get('arg0') != 1 or position(stop).distance(Point(shore)) > 150
                    or not any(area.contains(Point(shore)) for area in regions)):
                yield f'pontoon stop {tag} missing or separated from landing {shore}'
    if path.stem == 'MAP09':
        # A one-way drop cannot be represented by the symmetric step test.
        # Check clearance while the player still straddles the raised edge.
        for line in lines:
            if line.get('special') == 62 and line.get('arg0') == 10 and line.get('twosided'):
                aisle, lift = (data['sector'][data['sidedef'][line[k]]['sector']]
                               for k in ('sidefront', 'sideback'))
                if min(aisle['heightceiling'], lift['heightceiling']) - lift['heightfloor'] < 56:
                    yield 'secret lift has no headroom to step off into the aisle'
    reachable = union_all([area for area in regions if any(area.contains(p) for p in starts)])
    for point in starts:
        if not reachable.contains(point):
            yield f'invalid route entry {point}'
    for t in things:
        if t['type'] in ENEMIES and not reachable.contains(position(t)):
            yield f'enemy {t["type"]} outside walkable areas at {position(t)}'
        # A key can be on a counter if Larry can touch it from the aisle.
        if t['type'] in (5, 6, 13) and reachable.distance(position(t)) > 32:
            yield f'key {t["type"]} out of reach at {position(t)}'

    if path.stem == 'MAP07':
        # The kitchen return is opened from inside the tack room. The arena
        # stairs cannot be used until the Red Knight is dead.
        for closed, start, kind in [(63, (4930, -1536), 5), (62, (1800, -1088), 12108)]:
            region = next((a for a in walk_regions(data, closed) if a.contains(Point(start))), None)
            if region is None or not any(t['type'] == kind and region.covers(position(t)) for t in things):
                yield f'cannot reach {kind} before opening return gate {closed}'
    if path.stem == 'MAP05':
        if not any(line.get('playercross') and line.get('special') == 11
                   and line.get('arg0') == 60 for line in lines):
            yield 'missing boarding pass trigger for the ticket offices'
    if path.stem == 'MAP08':
        switch = any(line.get('playeruse') and line.get('special') == 130
                     and line.get('arg0') == 80 for line in lines)
        relay = any(t['type'] == 12123 and t.get('id') == 80 and t.get('special') == 11
                    and t.get('arg0') == 61 for t in things)
        if not (switch and relay):
            yield 'missing winch switch or relay to the VIP gate'
        if not any(line.get('playercross') and line.get('special') == 70
                   and line.get('arg0') == 60 for line in lines) or not any(
                   t['type'] == 14 and t.get('id') == 60 for t in things):
            yield 'missing stall teleport or grove destination'
        gate = [line for line in lines if line.get('playeruse') and
                line.get('special') == 11 and line.get('arg0') == 43]
        fronts = {data['sidedef'][line['sidefront']]['sector'] for line in gate}
        if len(fronts) != 1 or data['sector'][next(iter(fronts))].get('special') != 1024:
            yield 'grove gate must open only from the secret sector'

    # Each pair must be connected after its own gate opens, and separated
    # with that gate alone closed. This catches bypasses and overwritten doors.
    gates = {
        'MAP04': [(70, (-2040, 5390), (-2040, 5580))],
        'MAP05': [(60, (384, -1910), (384, -1523)), (60, (384, -1910), (2816, -1523)),
                  (5, (3025, -2240), (4288, -1024)), (11, (6029, -3336), (4288, -3533))],
        'MAP08': [(61, (6336, -3170), (6528, -1350)),
                  (41, (1440, -1190), (1740, -1190)),  # hollow log
                  (5, (4877, -4740), (4877, -4550)),   # teleport stall
                  (43, (4352, -5018), (5050, -4800)),  # return from grove
                  (44, (7000, -4454), (7232, -4454))], # paintball bunker
        'MAP12': [(2, (2500, -2300), (2500, -2000)),         # blue door to assembly
                  (6, (2816, 400), (2816, 640)),             # red door to the table
                  (72, (-120, -2700), (-120, -3000)),        # trailer
                  (76, (1700, 1790), (1300, 1790)),          # table closets
                  (77, (4000, 1790), (4300, 1790)),
                  (70, (3840, 2950), (3840, 3200))],         # exit
        'MAP14': [(3, (-300, -1450), (-600, -1450)),         # blue door to the mall office
                  (6, (700, 1200), (700, 2200)),             # red door to Theatre 1
                  (90, (0, 700), (1220, 384)),               # escalator barrier
                  (71, (-1830, -100), (-1830, 500)),         # shops that open behind you
                  (73, (2388, 0), (2388, -600)),
                  (78, (0, -2100), (700, -2100)),
                  (76, (4360, 900), (4360, 1500)),           # Ward's stock rooms
                  (77, (4360, -900), (4360, -1300)),
                  (74, (700, 3500), (-300, 3500)),           # theater side doors
                  (75, (700, 3500), (1700, 3500)),
                  (70, (1200, 3750), (1200, 4100))],         # fire exit
        'MAP15': [(1, (2816, -8704), (2816, -9200)),         # blue door out of Phar-Mor
                  (5, (1664, -448), (1664, 60)),             # red door to Venus
                  (71, (2016, -8800), (2016, -9100)),        # Phar-Mor stock rooms
                  (72, (2480, -8800), (2480, -9100)),
                  (73, (-1504, -4200), (-1504, -3900)),      # next theater
                  (74, (-640, -4700), (-640, -5000)),        # manager's office
                  (76, (2000, -2944), (1800, -2944)),        # Child World
                  (77, (400, 1600), (100, 1600)),            # behind the three pay phones
                  (79, (3000, 1580), (3250, 1580)),
                  (80, (2800, 1800), (2800, 2040)),
                  (70, (1568, 1800), (1568, 2100))],         # north garage
        'MAP13': [(8, (4040, -1720), (4040, -1300)),         # blue door to the toy factory
                  (71, (2048, -1180), (2048, -900)),         # Polar Dome
                  (72, (1100, -3950), (700, -3950)),         # puppet stage
                  (73, (2176, -4190), (1700, -4190)),        # ticket rooms
                  (74, (-300, -2700), (-300, -2300)),        # behind the fireplace
                  (75, (2176, -4190), (2650, -4190)),
                  (70, (2048, 1500), (2048, 1850))],         # train depot
        'MAP18': [(70, (1408, -330), (1408, -128)),          # strike shutter
                  (71, (4400, -2368), (4900, -2368))],        # arcade
        'MAP19': [(71, (0, -3584), (-1280, -3584)),          # Swap-O-Rama gate
                  (72, (3700, -1920), (4224, -1920)),         # dusk to dawn gate
                  (70, (1536, -704), (1536, -500))],          # behind the big screen
        'MAP21': [(6, (1408, -3480), (1408, -3240)),         # basement stairs
                  (75, (-2200, -3500), (-2480, -3500)),      # backyard fence
                  (70, (1408, -128), (1408, 128))],          # radio
        'MAP22': [(6, (2496, -2720), (2496, -2400)),    # stockroom
                  (72, (1408, -1562), (1700, -1562)),        # lockup
                  (70, (512, 1150), (512, 1400))],           # exit
        'MAP09': [(5, (896, -430), (1408, -1357)), (6, (3488, -1229), (3488, -176))],
    }
    cards = {('MAP15', 1): 5, ('MAP15', 5): 13, ('MAP14', 3): 5, ('MAP14', 6): 13, ('MAP13', 8): 5, ('MAP12', 2): 5, ('MAP12', 6): 13, ('MAP22', 6): 5, ('MAP21', 6): 5, ('MAP05', 5): 5, ('MAP05', 11): 6, ('MAP09', 5): 5, ('MAP09', 6): 6}
    for tag, a, b in gates.get(path.stem, []):
        before = next((area for area in walk_regions(data, tag) if area.contains(Point(a))), None)
        after = next((area for area in regions if area.contains(Point(a))), None)
        if before is None or before.contains(Point(b)) or after is None or not after.contains(Point(b)):
            yield f'gate {tag} does not control the path from {a} to {b}'
            continue
        card = cards.get((path.stem, tag))
        if card:
            lock = {5: 130, 6: 131, 13: 129}[card]
            if not any(line.get('playeruse') and line.get('special') == 13 and
                       line.get('arg0') == tag and line.get('arg3') == lock for line in lines):
                yield f'gate {tag} missing key lock {lock}'
            if not any(t['type'] == card and before.distance(position(t)) <= 32 for t in things):
                yield f'key {card} unavailable before gate {tag}'


if __name__ == '__main__':
    maps = Path(__file__).resolve().parent / 'mod' / 'maps'
    errors = []
    for number in range(1, 28):
        path = maps / f'MAP{number:02}.wad'
        errors.extend(f'{path.stem} {issue}' for issue in check_map(path))
    if errors:
        raise SystemExit('\n'.join(errors))
    print('MAP01-27 passed spawn, pickup and gate checks.')
