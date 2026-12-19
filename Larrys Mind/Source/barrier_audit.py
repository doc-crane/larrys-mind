"""Check compiled map barriers without rebuilding. Run python barrier_audit.py after level.py."""
import json
import re
import struct
from pathlib import Path


def read_map(path):
    # level.py emits flat UDMF records with JSON scalar values.
    raw = path.read_bytes()
    magic, count, directory = struct.unpack_from('<4sII', raw)
    if magic != b'PWAD':
        raise ValueError(f'{path} is not a PWAD')
    for i in range(count):
        start, size, name = struct.unpack_from('<II8s', raw, directory + 16*i)
        if name.rstrip(b'\0') == b'TEXTMAP':
            text = raw[start:start+size].decode()
            break
    else:
        raise ValueError(f'{path} has no TEXTMAP')
    data = {key: [] for key in ('vertex', 'sidedef', 'sector', 'linedef', 'thing')}
    for kind, body in re.findall(r'(\w+)\{([^}]+)\}', text):
        if kind in data:
            attrs = re.findall(r'(\w+)=([^;]+);', body)
            data[kind].append({k: json.loads(v) for k, v in attrs})
    if not all(data.values()):
        raise ValueError(f'{path} has incomplete map geometry')
    return data


def obstacles(data):
    """Yield segments stopping both sight and fire at street-level eye height."""
    for line in data['linedef']:
        if line.get('twosided') and not (line.get('blockeverything') and line.get('blocksight')):
            sectors = [data['sector'][data['sidedef'][line[k]]['sector']]
                       for k in ('sidefront', 'sideback')]
            if all(s['heightfloor'] < 40 < s['heightceiling'] for s in sectors):
                continue
        a, b = (data['vertex'][line[k]] for k in ('v1', 'v2'))
        yield a['x'], a['y'], b['x'], b['y']


def intercepted(walls, start, end):
    # Segment intersection. The player and shooter are away from the walls.
    x, y = start
    dx, dy = end[0]-x, end[1]-y
    for x1, y1, x2, y2 in walls:
        wx, wy = x2-x1, y2-y1
        det = dx*wy - dy*wx
        if det:
            t = ((x1-x)*wy - (y1-y)*wx) / det
            u = ((x1-x)*dy - (y1-y)*dx) / det
            if 0 < t < 1 and 0 <= u <= 1:
                return True
    return False


def elk_grove(data):
    walls = list(obstacles(data))
    for start, end in [((440, 580), (705, 586)), ((440, 820), (520, 445))]:
        if not intercepted(walls, start, end):
            yield f'unobstructed shot across scenery from {end} to {start}'
    if intercepted(walls, (440, 445), (520, 445)):
        yield 'the open Higgins Road approach is blocked'
    # The truck and walking routes meet here. A car is 60 units wide and a
    # player is 32. Require a little steering room for each of the six gaps.
    posts = sorted((min(x, xx), max(x, xx)) for x, y, xx, yy in walls
                   if y == yy == -640 and x != xx and min(x, xx) >= -267 and max(x, xx) <= 267)
    gaps = [b - a for (_, a), (b, _) in zip(posts, posts[1:]) if b > a]
    if len(gaps) != 6 or not all(48 <= w < 60 for w in gaps):
        yield f'bad pedestrian gaps at ROAD CLOSED {gaps}'

    # Closed doors and jambs should cover the entire corridor. Check intervals
    # on the vertical faces, including slits too narrow for the player to enter.
    for label, left, right, bottom, top in [
        ('bay 62 west', 530, 575, 550, 571),
        ('bay 62 east', 710, 760, 550, 571),
        ('blue gate 11', 910, 1040, 292, 522),
        ('depot shutter 66', 2420, 2480, 295, 519),
        ('red gate 12', 3490, 3620, 295, 519),
    ]:
        spans = sorted((min(y, yy), max(y, yy)) for x, y, xx, yy in walls
                       if x == xx and left <= x <= right)
        cursor = bottom
        for lo, hi in spans:
            if lo > cursor:
                break
            cursor = max(cursor, hi)
        if cursor < top:
            yield f'{label} has a gap beginning at y={cursor:g}'


def main():
    maps = sorted(Path(__file__).with_name('mod').joinpath('maps').glob('*.wad'))
    missing = {f'MAP{i:02d}' for i in range(1, 28)} - {p.stem for p in maps}
    errors = [f'{name} missing' for name in sorted(missing)]
    checked = 0
    for path in maps:
        data = read_map(path)
        bad = []
        for i, line in enumerate(data['linedef']):
            if line.get('twosided') and line.get('blocking') and line.get('special') != 49:
                checked += 1
                if not (line.get('blockeverything') and line.get('blocksight')):
                    bad.append(i)
        if bad:
            errors.append(f'{path.stem} has {len(bad)} permanent barriers missing '
                          f'blockeverything or blocksight, including lines {bad[:5]}')
        if path.stem == 'MAP02':
            errors.extend(f'MAP02 {issue}' for issue in elk_grove(data))
        if path.stem == 'MAP03':
            glass = {l.get('id') for l in data['linedef'] if l.get('special') == 49
                     and l.get('impact') and l.get('blockeverything') and not l.get('blocksight')}
            if glass != {181, 182}:
                errors.append('MAP03 record shop glass cannot break cleanly')
        if path.stem == 'MAP04':
            walls = list(obstacles(data))
            if not intercepted(walls, (-1252, 578), (-1480, 578)):
                errors.append('MAP04 Rotaryfest shots can cross the pool fence')
            if intercepted(walls, (-1252, 812), (-1480, 812)):
                errors.append('MAP04 Rotaryfest pool entrance blocked')
    print(f'Checked {len(maps)} maps and {checked} permanent two-sided barriers.')
    if errors:
        raise SystemExit('\n'.join(errors))
    print('Barrier flags, Elk Grove sight lines and closed door coverage passed.')


if __name__ == '__main__':
    main()
