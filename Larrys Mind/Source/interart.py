"""Intermission road maps: where the Tempo drives between levels.

Run from Source with `python -I interart.py`. It needs Pillow and Shapely.

After each level's shift report (the stats screen), LMStatusScreen in
mod/scripts/intermission.zs shows a road map with the route to the next stop
drawing itself in red while a small Tempo drives it:

  LMIMAP1  Phoenix, AZ to Elk Grove Village, IL on I-17, I-40, I-44 and I-55
  LMIMAP2  the Northwest suburbs: Elk Grove, Busse Woods, Woodfield, Lions Park
  LMIMAP3  Chapter 2: O'Hare, Rosemont, Medieval Times, Busse Woods, Golf Road

The maps are painted at twice the 480x270 virtual screen (800x352 for a 400x176
panel) in the dark steel and blood-red look of the menus. The routes, stop
markers and labels that animate are drawn by the ZScript, so this script also
rewrites the generated block between ROUTES BEGIN and ROUTES END in
intermission.zs. Run it again after changing a route here.

usmap.json is a cut of Natural Earth's 1:50m states, countries and lakes
(public domain, naturalearthdata.com), simplified to about 4 km.
The suburb map is a squeezed, hand-placed version of the real roads.
"""
from pathlib import Path
from PIL import Image, ImageDraw
import json, math, os, random, re

from shapely.geometry import Polygon

os.chdir(Path(__file__).resolve().parent)
IDX = Path('indexed')
W, H = 800, 352                 # 2x of the 400x176 map panel
PANEL_X, PANEL_Y = 40, 38       # panel top left on the 480x270 virtual screen
rng = random.Random(20021506)


def save(im, name):
    p = im.convert('RGB').quantize(255, dither=Image.Dither.NONE)
    p.save(IDX / 'graphics' / (name + '.png'), optimize=True)


def hexc(s):
    s = s.lstrip('#')
    return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))


# ------------------------------------------------------------ pixel lettering
# The game's own small font (indexed/fonts/smallfont, 6x7 with a dark outline),
# tinted and drawn at 2x so labels baked into the map match the ZScript text.
GLYPHS = {}
for f in (IDX / 'fonts' / 'smallfont').glob('*.png'):
    GLYPHS[chr(int(f.stem, 16))] = Image.open(f).convert('RGBA')


def text_width(s, scale=2):
    w = 0
    for ch in s:
        w += (4 if ch == ' ' else GLYPHS[ch].width + 1) * scale
    return w - scale


def text(im, s, x, y, color, scale=2, center=False):
    color = hexc(color)
    if center:
        x -= text_width(s, scale) // 2
    for ch in s:
        if ch == ' ':
            x += 4 * scale
            continue
        g = GLYPHS[ch]
        px = g.load()
        tint = Image.new('RGBA', g.size)
        tp = tint.load()
        for j in range(g.height):
            for i in range(g.width):
                r, gg, b, a = px[i, j]
                if a:
                    tp[i, j] = (r * color[0] // 255, gg * color[1] // 255, b * color[2] // 255, a)
        tint = tint.resize((g.width * scale, g.height * scale), Image.NEAREST)
        im.alpha_composite(tint, (int(x), int(y)))
        x += (g.width + 1) * scale


# ------------------------------------------------------------ shared painting
def grain(im, amount=7, seed=1):
    """Ordered speckle so flat fills read as printed paper, not vector art."""
    r = random.Random(seed)
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            p = px[x, y]
            n = r.randint(-amount, amount) + (3 if (x ^ y) & 4 else 0)
            px[x, y] = (max(0, min(255, p[0] + n)), max(0, min(255, p[1] + n)),
                        max(0, min(255, p[2] + n)), p[3])


def dither_fill(d, poly, a, b, step=2):
    """Fill a polygon with a 50% checker of two colours (classic pixel shading)."""
    d.polygon(poly, fill=a)
    xs = [p[0] for p in poly]
    ys = [p[1] for p in poly]
    mask = Image.new('L', (W, H))
    ImageDraw.Draw(mask).polygon(poly, fill=255)
    m = mask.load()
    for y in range(max(0, int(min(ys))), min(H, int(max(ys)) + 1)):
        for x in range(max(0, int(min(xs))), min(W, int(max(xs)) + 1)):
            if m[x, y] and ((x // step + y // step) & 1):
                d.point((x, y), fill=b)


def frame(im):
    """Thin steel rule round the map, like the menu plates."""
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W - 1, H - 1), outline=hexc('#9e9a94'))
    d.rectangle((1, 1, W - 2, H - 2), outline=hexc('#1a1817'))
    d.rectangle((2, 2, W - 3, H - 3), outline=hexc('#625e5a'))


def shield(im, label, cx, cy):
    """Interstate shield: red crown, blue body, white rim, number in the game font."""
    w = max(30, text_width(label) + 12)
    h = 30
    x0, y0 = cx - w // 2, cy - h // 2
    d = ImageDraw.Draw(im)
    outline = [(x0, y0 + 3), (x0 + w // 4, y0), (cx, y0 + 4), (x0 + 3 * w // 4, y0),
               (x0 + w, y0 + 3), (x0 + w, y0 + 15), (cx, y0 + h), (x0, y0 + 15)]
    d.polygon(outline, fill=hexc('#f2efe8'))
    inner = [(x + (2 if x < cx else -2 if x > cx else 0), y + (2 if y < cy else -2)) for x, y in outline]
    d.polygon(inner, fill=hexc('#1d3f8a'))
    d.rectangle((x0 + 3, y0 + 5, x0 + w - 3, y0 + 8), fill=hexc('#b3202a'))
    text(im, label, cx, y0 + 11, '#ffffff', center=True)


def route_marks(path, color='#d7d2c8', width=3):
    return dict(path=path, color=color, width=width)


# ================================================================ US road map
LAT0 = 37.0
K = W / (35.0 * math.cos(math.radians(LAT0)))   # px per projected degree
LON_W, LAT_N = -117.5, 44.6


def us(lon, lat):
    return ((lon - LON_W) * math.cos(math.radians(LAT0)) * K, (LAT_N - lat) * K)


US_ROUTE = [  # Phoenix to Elk Grove Village: I-17, I-40, I-44, I-55, I-355
    ('PHOENIX', 33.45, -112.07), ('', 34.55, -112.07), ('FLAGSTAFF', 35.20, -111.65),
    ('', 35.25, -110.70), ('', 35.53, -108.74), ('ALBUQUERQUE', 35.08, -106.65),
    ('', 35.17, -103.72), ('AMARILLO', 35.22, -101.83), ('OKLAHOMA CITY', 35.47, -97.52),
    ('TULSA', 36.15, -95.99), ('', 37.08, -94.51), ('', 37.21, -93.29),
    ('', 37.95, -91.77), ('ST. LOUIS', 38.63, -90.20), ('SPRINGFIELD', 39.80, -89.65),
    ('', 40.48, -88.99), ('', 41.53, -88.08), ('', 41.86, -88.04), ('ELK GROVE', 42.00, -87.97),
]
MISSISSIPPI = [(45.0, -93.2), (44.5, -92.3), (43.4, -91.2), (42.5, -90.6), (41.6, -90.4), (40.6, -91.1),
               (39.7, -91.3), (38.9, -90.3), (38.3, -90.3), (37.6, -89.6), (37.0, -89.2), (36.4, -89.5),
               (35.1, -90.1), (34.0, -90.9), (33.0, -91.1), (31.5, -91.5)]
MISSOURI = [(38.82, -90.12), (38.7, -91.4), (38.6, -92.2), (38.9, -92.9), (39.2, -93.8), (39.1, -94.6),
            (40.0, -95.2), (41.3, -95.9), (42.5, -96.4), (42.8, -97.6), (42.9, -99.0), (44.4, -100.3),
            (45.5, -100.6)]
DESERT = {'AZ': '#3b2a22', 'NM': '#382a23', 'NV': '#352a25', 'UT': '#352924', 'TX': '#322824'}


def us_map():
    data = json.loads(Path('usmap.json').read_text())
    im = Image.new('RGBA', (W, H), hexc('#0c141e') + (255,))
    d = ImageDraw.Draw(im)
    # ocean swell lines
    for y in range(0, H, 6):
        for x in range((y // 6) % 2 * 3, W, 12):
            d.point((x, y), fill=hexc('#101a26'))
    for poly in data['land']:
        pts = [us(*p) for p in poly]
        dither_fill(d, pts, hexc('#1b1918'), hexc('#1f1c1b'))
    for code, polys in sorted(data['states'].items()):
        base = hexc(DESERT.get(code, '#2a2624'))
        if code in ('IL',):
            base = hexc('#2b2a27')
        shade = tuple(min(255, c + 6) for c in base)
        for poly in polys:
            dither_fill(d, [us(*p) for p in poly], base, shade)
    for poly in data['lakes']:
        d.polygon([us(*p) for p in poly], fill=hexc('#0e1824'))
    # the Rockies as rows of little peaks
    for lat in [x / 4 for x in range(142, 178)]:
        for lon in [x / 3 for x in range(-330, -312)]:
            jlat, jlon = lat + rng.uniform(-.12, .12), lon + rng.uniform(-.15, .15)
            edge = abs(jlon + 106.3) / 3.2 + abs(jlat - 39.6) / 6.0
            if rng.random() > edge:
                x, y = us(jlon, jlat)
                d.line((x - 3, y + 2, x, y - 2, x + 3, y + 2), fill=hexc('#76675a'))
                d.line((x, y - 2, x + 3, y + 2), fill=hexc('#1c1816'))
    grain(im, 4, 7)
    d = ImageDraw.Draw(im)
    # the Mississippi and the Missouri
    for river in (MISSISSIPPI, MISSOURI):
        d.line([us(lon, lat) for lat, lon in river], fill=hexc('#2a4a6a'), width=2, joint='curve')
    # borders: states thin, the national edge a brighter rule
    for code, polys in data['states'].items():
        for poly in polys:
            d.line([us(*p) for p in poly] + [us(*poly[0])], fill=hexc('#48423d'), width=1)
    for poly in data['land']:
        d.line([us(*p) for p in poly] + [us(*poly[0])], fill=hexc('#3a3532'), width=1)
    for poly in data['lakes']:
        d.line([us(*p) for p in poly] + [us(*poly[0])], fill=hexc('#2a3f55'), width=1)
    # state codes, very quiet
    for code, polys in data['states'].items():
        if code in ('DC', 'RI', 'WV', 'IN', 'KY', 'OH', 'DE', 'CT', 'NJ', 'MD', 'VT', 'NH', 'MA'):
            continue
        big = max((Polygon(p) for p in polys), key=lambda p: p.area)
        c = big.representative_point()
        x, y = us(c.x, c.y)
        if 20 < x < W - 20 and 12 < y < H - 16 and code not in ('MI', 'IL', 'AZ'):
            text(im, code, x, y - 7, '#5e5751', center=True)
    # the interstates the Tempo takes, silver under the red route
    path = [us(lon, lat) for _, lat, lon in US_ROUTE]
    d.line(path, fill=hexc('#121010'), width=5, joint='curve')
    d.line(path, fill=hexc('#a8a39b'), width=3, joint='curve')
    # towns along the way
    # label offsets in px from the town dot (left edge or centre, top)
    place = {'FLAGSTAFF': (8, -20, False), 'ALBUQUERQUE': (0, 10, True), 'AMARILLO': (0, -24, True),
             'OKLAHOMA CITY': (0, 10, True), 'TULSA': (-8, -24, True), 'ST. LOUIS': (8, 4, False),
             'SPRINGFIELD': (10, -8, False)}
    for name, lat, lon in US_ROUTE[1:-1]:
        if not name:
            continue
        x, y = us(lon, lat)
        d.rectangle((x - 2, y - 2, x + 2, y + 2), fill=hexc('#e2ddd4'), outline=hexc('#100606'))
        dx, dy, centre = place[name]
        text(im, name, x + dx, y + dy, '#b9b3aa', center=centre)
    shield(im, '17', *us(-113.4, 34.4))
    shield(im, '40', *us(-104.9, 36.4))
    shield(im, '44', *us(-94.0, 38.1))
    shield(im, '55', *us(-91.0, 40.9))
    text(im, 'CHICAGO', *us(-87.5, 41.75), '#8c867d')
    frame(im)
    save(im, 'LMIMAP1')
    return [p for p in path]


# ========================================================== the NW suburbs map
PX_MI = 60.0


def sub(x, y):
    """Miles east/north of Higgins and Arlington Heights Road to map pixels."""
    return ((x + 8.3) * PX_MI, (3.73 - y) * PX_MI)


HIGGINS = [(5.4, -0.95), (2.2, -0.35), (0.0, 0.0), (-2.0, 0.45), (-3.5, 0.75), (-6.0, 1.2), (-8.6, 1.65)]
ROADS = [  # (name, points, kind)
    ('GOLF RD', [(-8.6, 3.0), (5.4, 3.0)], 'arterial'),
    ('HIGGINS RD', HIGGINS, 'arterial'),
    ('ARLINGTON HTS RD', [(0.0, -2.4), (0.0, 4.0)], 'arterial'),
    ('', [(-5.6, -2.4), (-5.6, 4.0)], 'street'),                     # Meacham
    ('BUSSE RD', [(2.2, -2.4), (2.2, 4.0)], 'street'),
    ('BIESTERFIELD RD', [(-3.5, -0.85), (2.2, -0.85)], 'street'),
    ('ELK GROVE BLVD', [(-2.6, -1.5), (2.2, -1.5)], 'street'),
    ('', [(-6.6, 1.95), (-3.5, 1.95)], 'street'),                    # Woodfield Rd
    ('', [(-3.5, -2.4), (-3.5, 4.0)], 'freeway'),                    # IL-53 / I-290
]
BUSSE_WOODS = [(-3.38, 0.92), (-2.0, 0.62), (-0.12, 0.2), (-0.12, 2.86), (-3.38, 2.86)]
LAKE = [[(-2.9, 1.3), (-2.4, 1.05), (-1.9, 1.2), (-1.7, 1.6), (-2.2, 1.75), (-2.7, 1.65)],
        [(-1.6, 1.9), (-1.0, 1.7), (-0.6, 1.95), (-0.8, 2.35), (-1.3, 2.45), (-1.7, 2.2)],
        [(-2.6, 2.0), (-2.1, 1.95), (-1.95, 2.25), (-2.45, 2.45)]]
STOPS = {'ELK GROVE': (0.0, 0.0), 'WOODFIELD': (-4.6, 2.62), 'LIONS PARK': (-0.5, -1.32)}
ROUTE_2_3 = [(0.0, 0.0), (-2.0, 0.45), (-3.5, 0.75), (-3.5, 3.0), (-4.6, 3.0), (-4.6, 2.62)]
ROUTE_3_4 = [(-4.6, 2.62), (-4.6, 3.0), (0.0, 3.0), (0.0, -1.5), (-0.5, -1.5), (-0.5, -1.32)]


def suburbs_map():
    im = Image.new('RGBA', (W, H), hexc('#1c1a19') + (255,))
    d = ImageDraw.Draw(im)
    # neighbourhood street grid everywhere, houses as dots
    for gy in range(-3, 5):
        for gx in range(-9, 6):
            for sx in range(4):
                for sy in range(4):
                    x0, y0 = sub(gx + sx * 0.25, gy + sy * 0.25)
                    d.rectangle((x0 + 2, y0 + 2, x0 + 13, y0 + 13), fill=hexc('#22201e'))
                    for hx in range(0, 10, 4):
                        if rng.random() < 0.8:
                            d.rectangle((x0 + 3 + hx, y0 + 3, x0 + 4 + hx, y0 + 4), fill=hexc('#2c2926'))
                        if rng.random() < 0.8:
                            d.rectangle((x0 + 3 + hx, y0 + 11, x0 + 4 + hx, y0 + 12), fill=hexc('#2c2926'))
    # Elk Grove business park: big low roofs east of Busse Road
    for gx in range(0, 6):
        for gy in range(0, 7):
            x0, y0 = sub(2.35 + gx * 0.5, -0.6 - gy * 0.32)
            w = rng.randint(14, 26)
            d.rectangle((x0, y0, x0 + w, y0 + 12), fill=hexc('#34312e'), outline=hexc('#26231f'))
            d.line((x0 + 1, y0 + 1, x0 + w - 1, y0 + 1), fill=hexc('#45413c'))
    # Busse Woods and the lake
    dither_fill(d, [sub(*p) for p in BUSSE_WOODS], hexc('#1d2e1d'), hexc('#24381f'))
    for _ in range(900):
        x = rng.uniform(-3.35, -0.15)
        y = rng.uniform(0.25, 2.84)
        if Polygon(BUSSE_WOODS).contains(Polygon([(x, y), (x + .01, y), (x, y + .01)])):
            px, py = sub(x, y)
            d.ellipse((px - 2, py - 2, px + 2, py + 1), fill=hexc(rng.choice(['#2c4626', '#26401f', '#335230'])))
    # Busse Lake: overlapping blobs with a soft shore line
    from PIL import ImageFilter
    mask = Image.new('L', (W, H))
    md = ImageDraw.Draw(mask)
    for lake in LAKE:
        pts = [sub(*p) for p in lake]
        cx = sum(p[0] for p in pts) / len(pts)
        cy = sum(p[1] for p in pts) / len(pts)
        for x, y in pts:
            r = rng.uniform(9, 14)
            md.ellipse(((x + cx) / 2 - r, (y + cy) / 2 - r * .7, (x + cx) / 2 + r, (y + cy) / 2 + r * .7), fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(3)).point(lambda v: 255 if v > 110 else 0)
    shore = mask.filter(ImageFilter.MaxFilter(3))
    im.paste(hexc('#2a4560') + (255,), mask=shore)
    im.paste(hexc('#13253a') + (255,), mask=mask)
    ripple = Image.new('RGBA', (W, H))
    rd = ImageDraw.Draw(ripple)
    for y in range(0, H, 5):
        for x in range((y // 5) % 2 * 4, W, 9):
            rd.line((x, y, x + 2, y), fill=hexc('#1c3450') + (255,))
    im.paste(ripple, mask=Image.composite(ripple.getchannel('A'), Image.new('L', (W, H)), mask))
    # Lions Park: lawn, the pool and Elk Grove High School next door
    x0, y0 = sub(-1.05, -1.05)
    x1, y1 = sub(0.0, -1.46)
    dither_fill(d, [(x0, y0), (x1 - 3, y0), (x1 - 3, y1), (x0, y1)], hexc('#22381f'), hexc('#2a4326'))
    px, py = sub(-0.72, -1.15)
    d.rectangle((px, py, px + 10, py + 6), fill=hexc('#2f6d8e'), outline=hexc('#cfd8d8'))
    hx, hy = sub(-1.0, -1.6)
    d.rectangle((hx, hy, hx + 30, hy + 14), fill=hexc('#4a2f28'), outline=hexc('#1a1210'))
    d.rectangle((hx + 4, hy + 4, hx + 26, hy + 6), fill=hexc('#6a4538'))
    # Woodfield: the cross-shaped mall in a sea of parking
    mx, my = sub(-4.6, 2.45)
    d.rectangle((mx - 64, my - 26, mx + 64, my + 28), fill=hexc('#27272a'))
    for sx in range(int(mx - 60), int(mx + 60), 6):
        d.line((sx, my - 22, sx, my + 24), fill=hexc('#2f2f33'))
    roof, edge = hexc('#6c675f'), hexc('#3b3834')
    for box in ((mx - 46, my - 5, mx + 46, my + 5), (mx - 5, my - 20, mx + 5, my + 20),
                (mx - 28, my - 14, mx - 18, my + 14)):
        d.rectangle(box, fill=roof, outline=edge)
    for ax, ay in ((-52, -8), (40, -8), (-11, -24), (-11, 16), (-34, 10)):  # anchor stores
        d.rectangle((mx + ax, my + ay, mx + ax + 16, my + ay + 13), fill=hexc('#7d776d'), outline=edge)
    grain(im, 4, 11)
    d = ImageDraw.Draw(im)
    # roads, widest last so the freeway sits on top
    style = {'street': (3, '#5a5550', None), 'arterial': (5, '#8f8a82', '#3a3633'),
             'freeway': (9, '#b5b0a7', '#2b2826')}
    for kind in ('street', 'arterial', 'freeway'):
        width, fill, case = style[kind]
        for name, pts, k in ROADS:
            if k != kind:
                continue
            path = [sub(*p) for p in pts]
            if case:
                d.line(path, fill=hexc(case), width=width + 2, joint='curve')
            d.line(path, fill=hexc(fill), width=width, joint='curve')
            if kind == 'freeway':
                d.line(path, fill=hexc('#2b2826'), width=1)
    # road names
    text(im, 'GOLF RD', *sub(-7.6, 3.32), '#bab4aa')
    text(im, 'GOLF RD', *sub(1.0, 3.32), '#bab4aa')
    text(im, 'HIGGINS RD', *sub(-7.8, 1.32), '#bab4aa')
    text(im, 'BIESTERFIELD', *sub(0.25, -0.6), '#8c867d')
    text(im, 'ELK GROVE BLVD', *sub(0.25, -1.58), '#8c867d')
    text(im, 'BUSSE', *sub(2.32, 0.5), '#8c867d')
    text(im, 'MEACHAM', *sub(-7.45, -1.85), '#8c867d')
    text(im, 'ARLINGTON', *sub(0.14, 2.45), '#8c867d')
    text(im, 'HTS RD', *sub(0.14, 2.17), '#8c867d')
    text(im, 'BUSSE WOODS', *sub(-2.95, 2.75), '#5f8c57')
    text(im, 'SCHAUMBURG', *sub(-7.6, 0.2), '#6a645d')
    shield(im, '290', *sub(-3.5, -0.2))
    state = sub(-3.5, 1.45)
    d.rectangle((state[0] - 18, state[1] - 10, state[0] + 18, state[1] + 10), fill=hexc('#f2efe8'),
                outline=hexc('#1a1817'))
    text(im, '53', state[0], state[1] - 7, '#141414', center=True)
    frame(im)
    save(im, 'LMIMAP2')


# ======================================================= the Chapter 2 map
# Regional's weekend: O'Hare, Rosemont, Medieval Times, Busse Woods and Golf Road.
# Same squeezed street plan as LMIMAP2 (Higgins and Arlington Heights Road at 0,0,
# Golf Road at 3.0), zoomed out and carried east to O'Hare and Rosemont. Busse Woods
# runs from Higgins up to Golf between Route 53 and Arlington Heights Road, with the
# elk pasture on Arlington Heights Road just north of Higgins, as the forest preserve
# lists its entrances.
PX2 = 44.0


def reg(x, y):
    return ((x + 8.6) * PX2, (4.6 - y) * PX2)


I90 = [(-8.6, 3.75), (-3.5, 3.62), (0.0, 3.55), (2.2, 3.4), (3.6, 2.2), (5.5, 0.4), (7.4, -0.8), (8.4, -1.2), (9.6, -1.3)]
I190 = [(8.4, -1.2), (7.4, -1.45), (6.2, -1.7), (5.6, -1.9)]
I294 = [(7.6, 4.6), (7.6, -3.4)]
OHARE = [(3.6, -0.6), (7.3, -0.6), (7.3, -3.4), (3.6, -3.4)]
RUNWAYS = [((3.9, -0.9), (6.9, -1.0)), ((4.0, -2.6), (7.0, -2.7)), ((4.2, -1.2), (6.4, -3.2)), ((4.5, -3.3), (6.8, -1.1))]
STOPS2 = {'O\'HARE': (5.6, -1.9), 'ROSEMONT': (8.3, -1.6), 'MEDIEVAL TIMES': (-7.6, 3.4),
          'BUSSE WOODS': (-1.4, 1.5), 'REGIONAL OFFICE': (-5.9, 3.25)}
ROUTE_5_6 = [(5.6, -1.9), (6.2, -1.7), (7.4, -1.45), (8.3, -1.25), (8.3, -1.6)]
ROUTE_6_7 = [(8.3, -1.6), (8.3, -1.25), (8.4, -1.2), (7.4, -0.8), (5.5, 0.4), (3.6, 2.2), (2.2, 3.4),
             (0.0, 3.55), (-3.5, 3.62), (-7.6, 3.73), (-7.6, 3.4)]
ROUTE_7_8 = [(-7.6, 3.4), (-7.6, 3.0), (-3.5, 3.0), (-3.5, 0.75), (-2.0, 0.45), (-1.4, 0.33), (-1.4, 1.5)]
ROUTE_8_9 = [(-1.4, 1.5), (-2.4, 2.2), (-2.4, 3.0), (-5.9, 3.0), (-5.9, 3.25)]


def regional_map():
    im = Image.new('RGBA', (W, H), hexc('#1c1a19') + (255,))
    d = ImageDraw.Draw(im)
    q = PX2 / 4    # a quarter-mile block
    # neighbourhood blocks with houses as dots
    for gy in range(-4, 5):
        for gx in range(-9, 10):
            for sx in range(4):
                for sy in range(4):
                    x0, y0 = reg(gx + sx * .25, gy + sy * .25)
                    d.rectangle((x0 + 1, y0 + 1, x0 + q - 1, y0 + q - 1), fill=hexc('#22201e'))
                    if rng.random() < .7:
                        d.rectangle((x0 + 3, y0 + 3, x0 + 4, y0 + 4), fill=hexc('#2c2926'))
                    if rng.random() < .7:
                        d.rectangle((x0 + q - 4, y0 + q - 4, x0 + q - 3, y0 + q - 3), fill=hexc('#2c2926'))
    # Elk Grove business park, Schaumburg and Rosemont office blocks
    for (ax, ay, nx, ny) in ((2.35, -0.7, 3, 5), (-8.2, 4.4, 4, 2), (7.9, -0.9, 2, 3)):
        for gx in range(nx):
            for gy in range(ny):
                x0, y0 = reg(ax + gx * .45, ay - gy * .4)
                w = rng.randint(10, 17)
                d.rectangle((x0, y0, x0 + w, y0 + 8), fill=hexc('#34312e'), outline=hexc('#26231f'))
                d.line((x0 + 1, y0 + 1, x0 + w - 1, y0 + 1), fill=hexc('#45413c'))
    # O'Hare: the airfield, runways with their numbers' worth of stripes, the terminal core
    dither_fill(d, [reg(*p) for p in OHARE], hexc('#262624'), hexc('#2a2a27'))
    for a, b in RUNWAYS:
        d.line([reg(*a), reg(*b)], fill=hexc('#55524c'), width=6)
        d.line([reg(*a), reg(*b)], fill=hexc('#7a766e'), width=1)
    cx, cy = reg(5.9, -1.95)
    for ang in range(0, 360, 60):
        r = math.radians(ang)
        d.line((cx, cy, cx + 18 * math.cos(r), cy + 18 * math.sin(r)), fill=hexc('#8a857c'), width=3)
    d.ellipse((cx - 8, cy - 8, cx + 8, cy + 8), fill=hexc('#a29c92'), outline=hexc('#3a3632'))
    tx, ty = reg(5.0, -2.4)
    d.rectangle((tx - 2, ty - 8, tx + 2, ty), fill=hexc('#a29c92'))
    d.rectangle((tx - 4, ty - 11, tx + 4, ty - 8), fill=hexc('#c8c2b8'))
    # Busse Woods and Busse Lake, Route 53 to Arlington Heights Road, Higgins to Golf
    woods = [(-3.38, 0.92), (-2.0, 0.62), (-0.12, 0.2), (-0.12, 2.86), (-3.38, 2.86)]
    dither_fill(d, [reg(*p) for p in woods], hexc('#1d2e1d'), hexc('#24381f'))
    for _ in range(700):
        x, y = rng.uniform(-3.35, -0.15), rng.uniform(0.25, 2.84)
        if Polygon(woods).contains(Polygon([(x, y), (x + .01, y), (x, y + .01)])):
            px, py = reg(x, y)
            d.ellipse((px - 2, py - 2, px + 2, py + 1), fill=hexc(rng.choice(['#2c4626', '#26401f', '#335230'])))
    from PIL import ImageFilter
    mask = Image.new('L', (W, H))
    md = ImageDraw.Draw(mask)
    for lake in LAKE:
        pts = [reg(*p) for p in lake]
        lx = sum(p[0] for p in pts) / len(pts)
        ly = sum(p[1] for p in pts) / len(pts)
        for x, y in pts:
            r = rng.uniform(7, 10)
            md.ellipse(((x + lx) / 2 - r, (y + ly) / 2 - r * .7, (x + lx) / 2 + r, (y + ly) / 2 + r * .7), fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(2)).point(lambda v: 255 if v > 110 else 0)
    im.paste(hexc('#2a4560') + (255,), mask=mask.filter(ImageFilter.MaxFilter(3)))
    im.paste(hexc('#13253a') + (255,), mask=mask)
    ex, ey = reg(-0.5, 0.45)          # elk pasture fence
    d.rectangle((ex - 7, ey - 5, ex + 7, ey + 5), outline=hexc('#8a7a5a'))
    # Woodfield and Lions Park from Chapter 1, quiet
    mx, my = reg(-4.6, 2.45)
    d.rectangle((mx - 40, my - 16, mx + 40, my + 18), fill=hexc('#27272a'))
    for box in ((mx - 30, my - 3, mx + 30, my + 3), (mx - 3, my - 12, mx + 3, my + 12)):
        d.rectangle(box, fill=hexc('#5c5850'), outline=hexc('#3b3834'))
    lx, ly = reg(-1.05, -1.05)
    dither_fill(d, [(lx, ly), (lx + 40, ly), (lx + 40, ly + 18), (lx, ly + 18)], hexc('#22381f'), hexc('#2a4326'))
    # Rosemont: the convention center's long roof and the hotel tower
    rx, ry = reg(8.3, -1.6)
    d.rectangle((rx - 26, ry + 6, rx + 12, ry + 20), fill=hexc('#7d776d'), outline=hexc('#3b3834'))
    d.rectangle((rx + 16, ry - 8, rx + 26, ry + 20), fill=hexc('#8a857c'), outline=hexc('#3b3834'))
    # Medieval Times: a little castle by the tollway at Roselle Road
    kx, ky = reg(-7.6, 3.4)
    d.rectangle((kx - 14, ky - 2, kx + 14, ky + 12), fill=hexc('#a89a7c'), outline=hexc('#3a3226'))
    for t in (-14, -2, 10):
        d.rectangle((kx + t, ky - 8, kx + t + 4, ky - 2), fill=hexc('#a89a7c'), outline=hexc('#3a3226'))
    d.line((kx - 2, ky - 8, kx - 2, ky - 16), fill=hexc('#3a3226'))
    d.polygon([(kx - 2, ky - 16), (kx + 6, ky - 13), (kx - 2, ky - 11)], fill=hexc('#c22237'))
    # Regional's tower off Golf Road
    ox_, oy_ = reg(-5.9, 3.25)
    d.rectangle((ox_ - 6, oy_ - 26, ox_ + 6, oy_), fill=hexc('#3a5070'), outline=hexc('#14202e'))
    for yy in range(int(oy_ - 24), int(oy_), 3):
        d.line((ox_ - 5, yy, ox_ + 5, yy), fill=hexc('#5a7aa0'))
    grain(im, 4, 13)
    d = ImageDraw.Draw(im)
    roads = [('street', [(-7.6, -3.4), (-7.6, 4.6)]), ('street', [(-5.6, -3.4), (-5.6, 4.6)]),
             ('street', [(2.2, -3.4), (2.2, 4.6)]), ('street', [(3.2, -0.6), (3.2, 4.6)]),
             ('street', [(-3.5, -0.85), (2.2, -0.85)]), ('street', [(8.3, -3.4), (8.3, 4.6)]),
             ('arterial', [(-8.6, 3.0), (3.2, 3.0)]), ('arterial', HIGGINS + [(7.3, -1.25)]),
             ('arterial', [(0.0, -3.4), (0.0, 4.6)]),
             ('freeway', [(-3.5, -3.4), (-3.5, 4.6)]), ('freeway', I90), ('freeway', I190), ('freeway', I294)]
    style = {'street': (2, '#5a5550', None), 'arterial': (4, '#8f8a82', '#3a3633'),
             'freeway': (7, '#b5b0a7', '#2b2826')}
    for kind in ('street', 'arterial', 'freeway'):
        width, fill, case = style[kind]
        for k, pts in roads:
            if k != kind:
                continue
            path = [reg(*p) for p in pts]
            if case:
                d.line(path, fill=hexc(case), width=width + 2, joint='curve')
            d.line(path, fill=hexc(fill), width=width, joint='curve')
            if kind == 'freeway':
                d.line(path, fill=hexc('#2b2826'), width=1)
    text(im, 'GOLF RD', *reg(-4.9, 3.36), '#bab4aa')
    text(im, 'HIGGINS RD', *reg(-8.4, 1.55), '#bab4aa')
    text(im, 'ROSELLE', *reg(-7.45, 2.2), '#8c867d')
    text(im, 'ARLINGTON HTS RD', *reg(0.14, -2.4), '#8c867d')
    text(im, 'BUSSE WOODS', *reg(-3.1, 2.6), '#5f8c57')
    text(im, "O'HARE INTL", *reg(4.0, -2.95), '#8c867d')
    text(im, 'SCHAUMBURG', *reg(-8.4, 0.6), '#6a645d')
    text(im, 'ELK GROVE VILLAGE', *reg(0.3, -0.55), '#6a645d')
    shield(im, '90', *reg(-1.2, 3.95))
    shield(im, '290', *reg(-3.5, -1.9))
    shield(im, '294', *reg(7.6, 2.6))
    shield(im, '190', *reg(6.0, -1.25))
    frame(im)
    save(im, 'LMIMAP3')


# ============================================================ ZScript routes
def virt(p):
    return (round(PANEL_X + p[0] / 2, 1), round(PANEL_Y + p[1] / 2, 1))


def zs_block(us_path):
    out = []

    def emit(beat, mapname, path, stops):
        out.append('  if(beat==%d) {' % beat)
        out.append('   mapTex="%s";' % mapname)
        for p in path:
            out.append('   AddPoint(%s,%s);' % virt(p))
        for label, p, state, side in stops:
            x, y = virt(p)
            out.append('   AddStop(%s,%s,"%s",%d,%d);' % (x, y, label, state, side))
        out.append('  }')

    # stop states: 0 visited, 1 leaving, 2 destination. side: 0 right, 1 left, 2 above, 3 below
    emit(1, 'LMIMAP1', us_path,
         [('PHOENIX, AZ', us_path[0], 1, 0), ('ELK GROVE VILLAGE, IL', us_path[-1], 2, 2)])
    emit(2, 'LMIMAP2', [sub(*p) for p in ROUTE_2_3],
         [('ELK GROVE VILLAGE', sub(*STOPS['ELK GROVE']), 1, 3),
          ('WOODFIELD MALL', sub(*STOPS['WOODFIELD']), 2, 2)])
    emit(3, 'LMIMAP2', [sub(*p) for p in ROUTE_3_4],
         [('ELK GROVE VILLAGE', sub(*STOPS['ELK GROVE']), 0, 0),
          ('WOODFIELD MALL', sub(*STOPS['WOODFIELD']), 1, 1),
          ('ROTARY FEST / LIONS PARK', sub(*STOPS['LIONS PARK']), 2, 1)])
    # Chapter 2. Beat 10 is the drive nobody remembers: out of the secret level
    # (MAP10) and back to Medieval Times.
    R = lambda name: reg(*STOPS2[name])
    emit(5, 'LMIMAP3', [reg(*p) for p in ROUTE_5_6],
         [("O'HARE TERMINAL 1", R("O'HARE"), 1, 3), ('ROSEMONT', R('ROSEMONT'), 2, 1)])
    emit(6, 'LMIMAP3', [reg(*p) for p in ROUTE_6_7],
         [("O'HARE", R("O'HARE"), 0, 3), ('ROSEMONT', R('ROSEMONT'), 1, 3),
          ('MEDIEVAL TIMES', R('MEDIEVAL TIMES'), 2, 3)])
    emit(7, 'LMIMAP3', [reg(*p) for p in ROUTE_7_8],
         [('ROSEMONT', R('ROSEMONT'), 0, 3), ('MEDIEVAL TIMES', R('MEDIEVAL TIMES'), 1, 3),
          ('BUSSE WOODS', R('BUSSE WOODS'), 2, 0)])
    emit(8, 'LMIMAP3', [reg(*p) for p in ROUTE_8_9],
         [('BUSSE WOODS', R('BUSSE WOODS'), 1, 0), ('REGIONAL OFFICE', R('REGIONAL OFFICE'), 2, 2)])
    emit(10, 'LMIMAP3', [reg(*p) for p in ROUTE_6_7],
         [('ROSEMONT', R('ROSEMONT'), 1, 3), ('MEDIEVAL TIMES', R('MEDIEVAL TIMES'), 2, 3)])
    zs = Path('mod/scripts/intermission.zs')
    src = zs.read_text(encoding='utf-8')
    block = '\n'.join(out)
    src = re.sub(r'(// ROUTES BEGIN[^\n]*\n).*?( *// ROUTES END)', lambda m: m.group(1) + block + '\n' + m.group(2),
                 src, flags=re.S)
    zs.write_text(src, encoding='utf-8', newline='\n')


if __name__ == '__main__':
    path = us_map()
    suburbs_map()
    regional_map()
    zs_block(path)
    print('LMIMAP1, LMIMAP2, LMIMAP3 and the intermission routes written')
