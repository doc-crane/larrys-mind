"""Run from Source with python scenery_check.py to inspect trees without writing WADs."""
import inspect
import os
import runpy
import sys
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent
sys.path.append(str(ROOT.parents[1] / '.build' / 'deps'))
from shapely import STRtree
from shapely.geometry import Point


def check_trees(name, things, faces, attrs):
    # Oak and maple sprites span about 60 map units at their roots. The
    # smaller indoor potted palms intentionally stand on raised planters.
    # MAP27's Busse Woods is a studio set, so its prop oaks only need headroom.
    trees = [t for t in things if t['type'] in (12021, 12022)]
    if not trees:
        return []
    index = STRtree([shape for shape, _ in faces])
    errors = []
    for tree in trees:
        x, y = tree['x'], tree['y']
        roots = Point(x, y).buffer(30)
        nearby = [faces[j] for j in index.query(roots, predicate='intersects')]
        sectors = [attrs[i][0] for _, i in nearby]
        label = f'{name} tree at ({x:g}, {y:g})'
        if roots.area - sum(g.intersection(roots).area for g, _ in nearby) > .01:
            errors.append(f'{label} hangs off the map')
        if any(s['texturefloor'] == 'FWATER1' or s['textureceiling'] != 'F_SKY1' and
               not (name == 'MAP27' and s['heightceiling']-s['heightfloor'] >= 288) for s in sectors):
            errors.append(f'{label} intersects a roof or water')
        heights = [s['heightfloor'] for s in sectors]
        if heights and max(heights) - min(heights) > 8:
            errors.append(f'{label} straddles a ledge or pedestal')
        for obj in things:
            if obj is not tree and max(abs(x - obj['x']), abs(y - obj['y'])) < 44:
                errors.append(f"{label} overlaps thing {obj['type']} at ({obj['x']:g}, {obj['y']:g})")
    print(f'{name}: {len(trees)} outdoor trees, {len(errors)} findings')
    return errors


if __name__ == '__main__':
    os.chdir(ROOT)
    errors = []

    def examine(path, data):
        # As in combat_audit.py, inspect the final compiled faces including
        # later layers, plus the complete set of spawns across skill levels.
        frame = inspect.currentframe().f_back
        scope = frame.f_locals
        errors.extend(check_trees(path.stem, frame.f_globals['things'], scope['faces'], scope['attrs']))
        return len(data)

    with patch.object(Path, 'write_bytes', examine):
        runpy.run_path('level.py')
    if errors:
        sys.exit('\n'.join(errors))
