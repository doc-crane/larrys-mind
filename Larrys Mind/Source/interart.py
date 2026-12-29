"""Intermission road maps: where the Tempo drives between levels.

Run from Source with `python -I interart.py`. It needs Pillow and Shapely.

After each level's shift report (the stats screen), LMStatusScreen in
mod/scripts/intermission.zs shows a road map with the route to the next stop
drawing itself in red while a small Tempo drives it:

  LMIMAP1  Phoenix, AZ to Elk Grove Village, IL on I-17, I-40, I-44 and I-55
  LMIMAP2  the Northwest suburbs: Elk Grove, Busse Woods, Woodfield, Lions Park
  LMIMAP3  Chapter 2: O'Hare, Rosemont, Medieval Times, Busse Woods, Golf Road
  LMIMAP4  Chapter 3: Elk Grove's industrial park, Dundee, Bloomingdale, Schaumburg
  LMIMAP5  Chapter 5: Higgins Road, Palatine, Golf Road in Schaumburg, Arlington Heights

The maps are painted at twice the 480x270 virtual screen (800x352 for a 400x176
panel) in the midnight blue and gold palette of the menus. The routes, stop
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
PANEL_X, PANEL_Y = 14, 42       # panel top left on the 480x270 virtual screen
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
def us_map():
    data = json.loads(Path('usmap.json').read_text())
    im = Image.new('RGBA', (W, H), '#080e28')
    d = ImageDraw.Draw(im)
    for poly in data['land']:
        d.polygon([us(*p) for p in poly], fill='#131734')
    for i, (code, polys) in enumerate(sorted(data['states'].items())):
        color = {'AZ':'#803e35', 'IL':'#2a5380', 'NM':'#543343',
                 'OK':'#392a42', 'MO':'#2d2c4b'}.get(code, ('#191e3d','#1d2143','#161c3b')[i%3])
        for poly in polys:
            d.polygon([us(*p) for p in poly], fill=color, outline='#4b527e')
    for poly in data['lakes']:
        d.polygon([us(*p) for p in poly], fill='#090f2a', outline='#30385f')
    stripes = ImageDraw.Draw(im)
    for y in range(1, H, 3):
        for x in range(W):
            r,g,b,_ = im.getpixel((x,y))
            stripes.point((x,y),(r-6,g-6,b-6))
    save(im, 'LMIMAP1')
    return [us(lon, lat) for _, lat, lon in US_ROUTE]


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
    im = Image.new('RGBA', (W, H), hexc('#141932') + (255,))
    d = ImageDraw.Draw(im)
    # neighbourhood street grid everywhere, houses as dots
    for gy in range(-3, 5):
        for gx in range(-9, 6):
            for sx in range(4):
                for sy in range(4):
                    x0, y0 = sub(gx + sx * 0.25, gy + sy * 0.25)
                    d.rectangle((x0 + 2, y0 + 2, x0 + 13, y0 + 13), fill=hexc('#191f40'))
                    for hx in range(0, 10, 4):
                        if rng.random() < 0.8:
                            d.rectangle((x0 + 3 + hx, y0 + 3, x0 + 4 + hx, y0 + 4), fill=hexc('#22294d'))
                        if rng.random() < 0.8:
                            d.rectangle((x0 + 3 + hx, y0 + 11, x0 + 4 + hx, y0 + 12), fill=hexc('#22294d'))
    # Elk Grove business park: big low roofs east of Busse Road
    for gx in range(0, 6):
        for gy in range(0, 7):
            x0, y0 = sub(2.35 + gx * 0.5, -0.6 - gy * 0.32)
            w = rng.randint(14, 26)
            d.rectangle((x0, y0, x0 + w, y0 + 12), fill=hexc('#303865'), outline=hexc('#26231f'))
            d.line((x0 + 1, y0 + 1, x0 + w - 1, y0 + 1), fill=hexc('#464e7b'))
    # Busse Woods and the lake
    dither_fill(d, [sub(*p) for p in BUSSE_WOODS], hexc('#123432'), hexc('#183e40'))
    for _ in range(900):
        x = rng.uniform(-3.35, -0.15)
        y = rng.uniform(0.25, 2.84)
        if Polygon(BUSSE_WOODS).contains(Polygon([(x, y), (x + .01, y), (x, y + .01)])):
            px, py = sub(x, y)
            d.ellipse((px - 2, py - 2, px + 2, py + 1), fill=hexc(rng.choice(['#195047', '#184640', '#255a50'])))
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
    im.paste(hexc('#14265a') + (255,), mask=mask)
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
    text(im, 'GOLF RD', *sub(-7.6, 3.32), '#a3b6df')
    text(im, 'GOLF RD', *sub(1.0, 3.32), '#a3b6df')
    text(im, 'HIGGINS RD', *sub(-7.8, 1.32), '#a3b6df')
    text(im, 'BIESTERFIELD', *sub(0.25, -0.6), '#8099c7')
    text(im, 'ELK GROVE BLVD', *sub(0.25, -1.58), '#8099c7')
    text(im, 'BUSSE', *sub(2.32, 0.5), '#8099c7')
    text(im, 'MEACHAM', *sub(-7.45, -1.85), '#8099c7')
    text(im, 'ARLINGTON', *sub(0.14, 2.45), '#8099c7')
    text(im, 'HTS RD', *sub(0.14, 2.17), '#8099c7')
    text(im, 'BUSSE WOODS', *sub(-2.95, 2.75), '#77b7a5')
    text(im, 'SCHAUMBURG', *sub(-7.6, 0.2), '#6e83b5')
    shield(im, '290', *sub(-3.5, -0.2))
    state = sub(-3.5, 1.45)
    d.rectangle((state[0] - 18, state[1] - 10, state[0] + 18, state[1] + 10), fill=hexc('#f2efe8'),
                outline=hexc('#1a1817'))
    text(im, '53', state[0], state[1] - 7, '#141414', center=True)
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
    im = Image.new('RGBA', (W, H), hexc('#141932') + (255,))
    d = ImageDraw.Draw(im)
    q = PX2 / 4    # a quarter-mile block
    # neighbourhood blocks with houses as dots
    for gy in range(-4, 5):
        for gx in range(-9, 10):
            for sx in range(4):
                for sy in range(4):
                    x0, y0 = reg(gx + sx * .25, gy + sy * .25)
                    d.rectangle((x0 + 1, y0 + 1, x0 + q - 1, y0 + q - 1), fill=hexc('#191f40'))
                    if rng.random() < .7:
                        d.rectangle((x0 + 3, y0 + 3, x0 + 4, y0 + 4), fill=hexc('#22294d'))
                    if rng.random() < .7:
                        d.rectangle((x0 + q - 4, y0 + q - 4, x0 + q - 3, y0 + q - 3), fill=hexc('#22294d'))
    # Elk Grove business park, Schaumburg and Rosemont office blocks
    for (ax, ay, nx, ny) in ((2.35, -0.7, 3, 5), (-8.2, 4.4, 4, 2), (7.9, -0.9, 2, 3)):
        for gx in range(nx):
            for gy in range(ny):
                x0, y0 = reg(ax + gx * .45, ay - gy * .4)
                w = rng.randint(10, 17)
                d.rectangle((x0, y0, x0 + w, y0 + 8), fill=hexc('#303865'), outline=hexc('#26231f'))
                d.line((x0 + 1, y0 + 1, x0 + w - 1, y0 + 1), fill=hexc('#464e7b'))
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
    dither_fill(d, [reg(*p) for p in woods], hexc('#123432'), hexc('#183e40'))
    for _ in range(700):
        x, y = rng.uniform(-3.35, -0.15), rng.uniform(0.25, 2.84)
        if Polygon(woods).contains(Polygon([(x, y), (x + .01, y), (x, y + .01)])):
            px, py = reg(x, y)
            d.ellipse((px - 2, py - 2, px + 2, py + 1), fill=hexc(rng.choice(['#195047', '#184640', '#255a50'])))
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
    im.paste(hexc('#14265a') + (255,), mask=mask)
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
    text(im, 'GOLF RD', *reg(-4.9, 3.36), '#a3b6df')
    text(im, 'HIGGINS RD', *reg(-8.4, 1.55), '#a3b6df')
    text(im, 'ROSELLE', *reg(-7.45, 2.2), '#8099c7')
    text(im, 'ARLINGTON HTS RD', *reg(0.14, -2.4), '#8099c7')
    text(im, 'BUSSE WOODS', *reg(-3.1, 2.6), '#77b7a5')
    text(im, "O'HARE INTL", *reg(4.0, -2.95), '#8099c7')
    text(im, 'SCHAUMBURG', *reg(-8.4, 0.6), '#6e83b5')
    text(im, 'ELK GROVE VILLAGE', *reg(0.3, -0.55), '#6e83b5')
    shield(im, '90', *reg(-1.2, 3.95))
    shield(im, '290', *reg(-3.5, -1.9))
    shield(im, '294', *reg(7.6, 2.6))
    shield(im, '190', *reg(6.0, -1.25))
    save(im, 'LMIMAP3')


# ======================================================= the Chapter 3 map
# The west suburbs from Elk Grove's industrial park out to the Fox River, placed by
# latitude and longitude: Santa's Village on Route 25 in Dundee, Stratford Square on
# Gary Avenue in Bloomingdale, One Schaumburg Place off Martingale Road.
def west(lon, lat):
    return ((lon + 88.42) * 1310, (42.122 - lat) * 1770)


TOLL90 = [(-88.42, 42.076), (-88.264, 42.066), (-88.195, 42.068), (-88.145, 42.067), (-88.08, 42.064), (-88.034, 42.062),
          (-87.985, 42.046), (-87.95, 42.03), (-87.935, 42.02), (-87.88, 41.99), (-87.815, 41.985)]
I290 = [(-88.034, 42.122), (-88.034, 42.03), (-88.028, 42.01), (-87.99, 41.972), (-87.968, 41.948), (-87.94, 41.92)]
LAKE_ST = [(-88.42, 42.05), (-88.29, 42.018), (-88.195, 41.99), (-88.13, 41.972), (-88.06, 41.962), (-87.968, 41.948), (-87.9, 41.928)]
RT72 = [(-88.42, 42.103), (-88.262, 42.099), (-88.195, 42.084), (-88.145, 42.057), (-88.08, 42.046), (-88.034, 42.032), (-87.95, 42.012), (-87.86, 41.999)]
RT25 = [(-88.268, 42.122), (-88.262, 42.099), (-88.264, 42.066), (-88.272, 42.03), (-88.262, 41.98), (-88.25, 41.92)]
FOX = [(-88.29, 42.125), (-88.282, 42.1), (-88.288, 42.07), (-88.284, 42.035), (-88.296, 42.0), (-88.286, 41.965), (-88.3, 41.918)]
STOPS3 = {'PARK': (-87.95, 42.0), 'VILLAGE': (-88.249, 42.106), 'STRATFORD': (-88.13, 41.945), 'PLACE': (-88.05, 42.038)}
ROUTE_12_13 = [(-87.95, 42.0), (-87.95, 42.03), (-87.985, 42.046), (-88.034, 42.062), (-88.08, 42.064), (-88.145, 42.067), (-88.195, 42.068),
               (-88.264, 42.066), (-88.262, 42.106), (-88.249, 42.106)]
ROUTE_13_14 = [(-88.249, 42.106), (-88.262, 42.106), (-88.264, 42.066), (-88.195, 42.068), (-88.195, 41.99), (-88.13, 41.972), (-88.13, 41.945)]
ROUTE_14_15 = [(-88.13, 41.945), (-88.13, 41.972), (-88.06, 41.962), (-87.968, 41.948), (-87.99, 41.972), (-88.028, 42.01), (-88.034, 42.032),
               (-88.05, 42.0365), (-88.05, 42.038)]


def west_map():
    rng = random.Random(33)
    im = Image.new('RGBA', (W, H), hexc('#141932') + (255,))
    d = ImageDraw.Draw(im)
    for y in range(-2, H, 9):
        for x in range(-2, W, 9):
            d.rectangle((x + 1, y + 1, x + 7, y + 7), fill=hexc('#191f40'))
            for dx, dy in ((2, 2), (5, 5)):
                if rng.random() < .6:
                    d.point((x + dx, y + dy), fill=hexc('#2a3260'))

    def wood(lon, lat, rx, ry, n):
        x, y = west(lon, lat)
        for _ in range(n):
            a, r = rng.uniform(0, 6.283), rng.random() ** .5
            px, py = x + rx * r * math.cos(a), y + ry * r * math.sin(a)
            d.ellipse((px - 4, py - 3, px + 4, py + 3), fill=hexc(rng.choice(['#123432', '#184640', '#195047'])))
    wood(-88.003, 42.024, 26, 24, 260)          # Busse Woods
    wood(-88.2, 42.105, 30, 15, 160)            # Barbara Belding woods by Dundee
    wood(-88.225, 41.965, 26, 26, 200)          # Pratt's Wayne Woods
    wood(-88.1, 42.018, 14, 9, 60)
    d.ellipse((*(v - 6 for v in west(-88.0, 42.022)), *(v + 7 for v in west(-88.0, 42.022))), fill=hexc('#14265a'), outline=hexc('#2a4560'))
    path = [west(*p) for p in FOX]
    for _ in range(2):
        path = [path[0]] + [(x + t * (u - x), y + t * (v - y)) for (x, y), (u, v) in zip(path, path[1:]) for t in (.25, .75)] + [path[-1]]
    d.line(path, fill=hexc('#2a4560'), width=13, joint='curve')
    d.line(path, fill=hexc('#16306e'), width=9, joint='curve')
    # Industrial park roofs around the pinball factory
    for gx in range(5):
        for gy in range(4):
            x, y = west(-87.979 + gx * .0125, 42.013 - gy * .0062)
            w = rng.randint(10, 16)
            d.rectangle((x, y, x + w, y + 7), fill=hexc('#303865'), outline=hexc('#26231f'))
            d.line((x + 1, y + 1, x + w - 1, y + 1), fill=hexc('#464e7b'))
    # O'Hare
    x, y = west(-87.905, 41.978)
    dither_fill(d, [(x - 44, y - 26), (x + 44, y - 26), (x + 44, y + 26), (x - 44, y + 26)], hexc('#262624'), hexc('#2a2a27'))
    for a, b in (((-40, -20), (36, -22)), ((-38, 18), (40, 16)), ((-34, -14), (20, 22)), ((-20, 22), (34, -14))):
        d.line((x + a[0], y + a[1], x + b[0], y + b[1]), fill=hexc('#6a665e'), width=4)
    # Santa's Village: the peaked roofs, the dome and two pines
    x, y = west(-88.24, 42.113)
    d.rectangle((x - 18, y - 2, x + 38, y + 20), fill=hexc('#27382c'))
    for k, c in ((-12, '#c22237'), (4, '#d8a234')):
        d.rectangle((x + k, y + 6, x + k + 12, y + 15), fill=hexc('#c8bda4'), outline=hexc('#2b241c'))
        d.polygon([(x + k - 3, y + 6), (x + k + 6, y - 6), (x + k + 15, y + 6)], fill=hexc(c), outline=hexc('#2b241c'))
    d.pieslice((x + 19, y + 2, x + 37, y + 26), 180, 360, fill=hexc('#dfe8ef'), outline=hexc('#54657a'))
    # Stratford Square: the ring of department stores round one long roof
    x, y = west(-88.13, 41.945)
    d.rectangle((x - 46, y - 18, x + 46, y + 24), fill=hexc('#27272a'))
    for box in ((-32, -3, 32, 7), (-40, -9, -24, 12), (24, -9, 40, 12), (-10, -13, 10, -2), (-14, 6, 6, 19)):
        d.rectangle((x + box[0], y + box[1], x + box[2], y + box[3]), fill=hexc('#8b7f70'), outline=hexc('#3b3834'))
    # One Schaumburg Place: long, green, flags the whole way down
    x, y = west(-88.05, 42.038)
    d.rectangle((x - 17, y - 24, x + 5, y + 26), fill=hexc('#27272a'))
    d.rectangle((x - 13, y - 21, x - 3, y + 23), fill=hexc('#2f7a55'), outline=hexc('#12301f'))
    d.ellipse((x - 9, y - 6, x + 3, y + 6), fill=hexc('#7fc49e'), outline=hexc('#12301f'))
    for k in range(-20, 22, 7):
        d.line((x - 8, y + k, x - 8, y + k - 5), fill=hexc('#e8e2d0'))
        d.rectangle((x - 7, y + k - 5, x - 5, y + k - 4), fill=hexc('#f0923c' if k % 2 else '#4f8fd8'))
    grain(im, 4, 17)
    d = ImageDraw.Draw(im)
    roads = [('street', [(-88.195, 42.122), (-88.195, 41.92)]), ('street', [(-88.145, 42.122), (-88.145, 41.978)]),
             ('street', [(-88.08, 42.122), (-88.08, 41.92)]), ('street', [(-88.13, 41.972), (-88.13, 41.92)]),
             ('street', [(-87.95, 42.122), (-87.95, 41.96)]), ('street', [(-87.985, 42.122), (-87.985, 41.98)]),
             ('arterial', RT72), ('arterial', LAKE_ST), ('arterial', RT25), ('freeway', I290), ('freeway', TOLL90)]
    style = {'street': (2, '#5a5550', None), 'arterial': (4, '#8f8a82', '#3a3633'), 'freeway': (7, '#b5b0a7', '#2b2826')}
    for k, pts in roads:
        width, fill, case = style[k]
        path = [west(*p) for p in pts]
        if case:
            d.line(path, fill=hexc(case), width=width + 2, joint='curve')
        d.line(path, fill=hexc(fill), width=width, joint='curve')
        if k == 'freeway':
            d.line(path, fill=hexc('#2b2826'), width=1)
    text(im, 'FOX RIVER', *west(-88.365, 41.99), '#6fa0d8')
    text(im, 'ELGIN', *west(-88.345, 42.035), '#6e83b5')
    text(im, 'LAKE ST', *west(-88.255, 42.021), '#a3b6df')
    text(im, 'RT 59', *west(-88.192, 42.034), '#8099c7')
    text(im, 'HIGGINS RD', *west(-88.19, 42.052), '#a3b6df')
    text(im, 'NORTHWEST TOLLWAY', *west(-88.225, 42.079), '#a3b6df')
    text(im, 'ROSELLE', *west(-88.125, 42.0), '#8099c7')
    text(im, "O'HARE", *west(-87.925, 41.962), '#8099c7')
    text(im, 'BUSSE WOODS', *west(-88.028, 42.047), '#77b7a5')
    text(im, 'ELK GROVE', *west(-87.92, 42.078), '#6e83b5')
    text(im, 'BLOOMINGDALE', *west(-88.09, 41.94), '#6e83b5')
    shield(im, '90', *west(-88.06, 42.064))
    shield(im, '290', *west(-88.005, 41.985))
    save(im, 'LMIMAP4')


# ======================================================= the Chapter 5 map
# One night around the Northwest suburbs, placed by latitude and longitude: the
# grill on Higgins Road, Orbit in Palatine, B'Ginnings on Golf Road and the
# station up Arlington Heights Road.
def night(lon, lat):
    return ((lon + 88.17) * 2667, (42.142 - lat) * 2400)


N90 = [(-88.18, 42.067), (-88.08, 42.064), (-88.034, 42.062), (-87.985, 42.046), (-87.95, 42.03), (-87.9, 42.004), (-87.86, 41.99)]
N53 = [(-88.005, 42.15), (-88.013, 42.12), (-88.018, 42.097), (-88.034, 42.066), (-88.034, 42.03), (-88.022, 42.005), (-88.0, 41.985)]
GOLF = [(-88.18, 42.054), (-88.08, 42.05), (-88.034, 42.048), (-87.985, 42.0505), (-87.86, 42.052)]
HIGG = [(-88.18, 42.0625), (-88.145, 42.057), (-88.08, 42.044), (-88.034, 42.032), (-87.97, 42.019), (-87.93, 42.008), (-87.86, 41.998)]
US14 = [(-88.09, 42.15), (-88.045, 42.113), (-87.985, 42.083), (-87.93, 42.062), (-87.86, 42.036)]
RAND = [(-88.04, 42.15), (-87.98, 42.106), (-87.935, 42.075), (-87.86, 42.026)]
STOPS5 = {'GRILL': (-87.97, 42.019), 'ORBIT': (-88.045, 42.097), 'CLUB': (-88.075, 42.0498), 'WSEX': (-87.985, 42.119)}
ROUTE_23_24 = [(-87.97, 42.019), (-88.034, 42.032), (-88.034, 42.066), (-88.018, 42.097), (-88.045, 42.097)]
ROUTE_24_25 = [(-88.045, 42.097), (-88.018, 42.097), (-88.034, 42.066), (-88.034, 42.048), (-88.075, 42.0498)]
ROUTE_25_26 = [(-88.075, 42.0498), (-88.034, 42.048), (-87.985, 42.0505), (-87.985, 42.119)]


def night_map():
    rng = random.Random(55)
    im = Image.new('RGBA', (W, H), hexc('#10142c') + (255,))
    d = ImageDraw.Draw(im)
    for y in range(-2, H, 9):          # blocks, with a few windows still lit
        for x in range(-2, W, 9):
            d.rectangle((x + 1, y + 1, x + 7, y + 7), fill=hexc('#171d3c'))
            for dx, dy in ((2, 2), (5, 5)):
                q = rng.random()
                if q < .6:
                    d.point((x + dx, y + dy), fill=hexc('#d8a848' if q < .05 else '#2a3260'))
    for lon, lat, rx, ry, n in ((-88.003, 42.027, 52, 34, 420), (-88.13, 42.125, 60, 26, 260), (-87.9, 42.12, 34, 20, 130), (-88.125, 42.02, 30, 18, 110)):
        x, y = night(lon, lat)
        for _ in range(n):
            a, r = rng.uniform(0, 6.283), rng.random() ** .5
            px, py = x + rx * r * math.cos(a), y + ry * r * math.sin(a)
            d.ellipse((px - 4, py - 3, px + 4, py + 3), fill=hexc(rng.choice(['#0f2c2c', '#143c38', '#174640'])))
    x, y = night(-87.997, 42.03)
    d.ellipse((x - 15, y - 8, x + 13, y + 10), fill=hexc('#14265a'), outline=hexc('#2a4560'))
    # Woodfield, and the racetrack oval off Euclid
    x, y = night(-88.044, 42.0415)
    d.rectangle((x - 17, y - 9, x + 17, y + 9), fill=hexc('#27272a')); d.rectangle((x - 10, y - 5, x + 10, y + 5), fill=hexc('#8b7f70'), outline=hexc('#3b3834'))
    x, y = night(-88.004, 42.092)
    d.ellipse((x - 22, y - 11, x + 22, y + 11), outline=hexc('#7a6448'), width=4); d.rectangle((x - 12, y - 4, x + 12, y + 4), fill=hexc('#163a2c'))
    grain(im, 4, 21)
    d = ImageDraw.Draw(im)
    V = lambda lon: [(lon, 42.15), (lon, 41.99)]
    A = lambda lat: [(-88.18, lat), (-87.86, lat)]
    roads = [('street', V(-88.08)), ('street', V(-88.145)), ('street', V(-87.935)), ('street', A(42.112)), ('street', A(42.097)), ('street', A(42.134)), ('street', V(-88.11)),
             ('arterial', V(-87.985)), ('arterial', RAND), ('arterial', US14), ('arterial', GOLF), ('arterial', HIGG), ('freeway', N53), ('freeway', N90)]
    style = {'street': (2, '#4c4844', None), 'arterial': (4, '#827d76', '#34302d'), 'freeway': (7, '#aaa59c', '#262321')}
    for k, pts in roads:
        width, fill, case = style[k]
        path = [night(*p) for p in pts]
        if case:
            d.line(path, fill=hexc(case), width=width + 2, joint='curve')
        d.line(path, fill=hexc(fill), width=width, joint='curve')
        if k == 'freeway':
            d.line(path, fill=hexc('#262321'), width=1)
    # The four stops, each with its sign lit
    x, y = night(*STOPS5['GRILL'])         # chrome diner car
    d.rounded_rectangle((x + 6, y + 8, x + 40, y + 20), 5, fill=hexc('#aeb6be'), outline=hexc('#23262c')); d.rectangle((x + 10, y + 11, x + 36, y + 14), fill=hexc('#ffd070')); d.line((x + 8, y + 17, x + 38, y + 17), fill=hexc('#d0281e'), width=2)
    x, y = night(*STOPS5['ORBIT'])         # barn with a ringed planet
    d.rectangle((x - 40, y - 24, x - 8, y - 6), fill=hexc('#7c8088'), outline=hexc('#23262c')); d.line((x - 39, y - 12, x - 9, y - 12), fill=hexc('#d86a1c'), width=2); d.ellipse((x - 29, y - 38, x - 19, y - 28), fill=hexc('#58e6ff')); d.ellipse((x - 37, y - 36, x - 11, y - 30), outline=hexc('#ffa030'))
    x, y = night(*STOPS5['CLUB'])          # low brick box, marquee bulbs
    d.rectangle((x - 40, y + 8, x - 8, y + 24), fill=hexc('#6a3226'), outline=hexc('#23181a')); d.rectangle((x - 36, y + 11, x - 12, y + 15), fill=hexc('#f0b030'))
    x, y = night(*STOPS5['WSEX'])          # the tower
    d.line((x + 20, y + 14, x + 26, y - 30, x + 32, y + 14), fill=hexc('#c8ccd0'), width=2); [d.line((x + 26 - k, y - 30 + k * 7, x + 26 + k, y - 30 + k * 7), fill=hexc('#d0281e' if k % 2 else '#c8ccd0')) for k in range(1, 6)]; d.ellipse((x + 23, y - 35, x + 29, y - 29), fill=hexc('#ff3a2a'))
    text(im, 'HIGGINS RD', *night(-88.15, 42.041), '#a3b6df')
    text(im, 'GOLF RD', *night(-87.92, 42.0475), '#a3b6df')
    text(im, 'RAND RD', *night(-87.945, 42.09), '#a3b6df')
    text(im, 'PALATINE', *night(-88.125, 42.106), '#6e83b5')
    text(im, 'SCHAUMBURG', *night(-88.14, 42.03), '#6e83b5')
    text(im, 'ELK GROVE', *night(-87.955, 42.008), '#6e83b5')
    text(im, 'BUSSE WOODS', *night(-88.027, 42.0385), '#77b7a5')
    text(im, 'WOODFIELD', *night(-88.08, 42.0345), '#8099c7')
    shield(im, '90', *night(-88.115, 42.065))
    shield(im, '290', *night(-88.0235, 42.012))
    text(im, 'RT 53', *night(-88.008, 42.128), '#a3b6df')
    save(im, 'LMIMAP5')


# ============================================================ ZScript routes
def virt(p):
    return (round(PANEL_X + p[0] * 452/W, 1), round(PANEL_Y + p[1] * 182/H, 1))


def zs_block(us_path):
    out = []

    def emit(beat, mapname, path, stops):
        out.append('  if(beat==%d) {' % beat)
        out.append('   mapTex="%s";' % mapname)
        # Cut corners on the long interstate drive. Preserve the termini
        # and keep the local drives on the actual suburban street grid.
        if beat == 1:
            for _ in range(2):
                path = [path[0]] + [(x+t*(u-x),y+t*(v-y)) for (x,y),(u,v)
                                    in zip(path,path[1:]) for t in (.25,.75)] + [path[-1]]
        for p in path:
            out.append('   AddPoint(%s,%s);' % virt(p))
        for label, p, state, side in stops:
            x, y = virt(p)
            out.append('   AddStop(%s,%s,"%s",%d,%d);' % (x, y, label, state, side))
        out.append('  }')

    # stop states: 0 visited, 1 leaving, 2 destination, 3 waypoint. side: 0 right, 1 left, 2 above, 3 below
    emit(1, 'LMIMAP1', us_path,
         [('PHOENIX, AZ', us_path[0], 1, 0), ('ELK GROVE VILLAGE', us_path[-1], 2, 1),
          ('FLAGSTAFF', us_path[2], 3, 2), ('ALBUQUERQUE', us_path[5], 3, 3),
          ('OKLAHOMA CITY', us_path[8], 3, 3), ('TULSA', us_path[9], 3, 2),
          ('ST. LOUIS', us_path[13], 3, 0)])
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
    # Chapter 3. Beat 16 comes out of the call center (the secret level) by its freight lift.
    P = lambda name: west(*STOPS3[name])
    out3 = [west(*p) for p in ROUTE_12_13]
    emit(12, 'LMIMAP4', out3, [('INDUSTRIAL PARK', P('PARK'), 1, 3), ("SANTA'S VILLAGE", P('VILLAGE'), 2, 0)])
    emit(13, 'LMIMAP4', [west(*p) for p in ROUTE_13_14],
         [('INDUSTRIAL PARK', P('PARK'), 0, 3), ("SANTA'S VILLAGE", P('VILLAGE'), 1, 0), ('STRATFORD SQUARE', P('STRATFORD'), 2, 1)])
    emit(14, 'LMIMAP4', [west(*p) for p in ROUTE_14_15],
         [("SANTA'S VILLAGE", P('VILLAGE'), 0, 0), ('STRATFORD SQUARE', P('STRATFORD'), 1, 1), ('ONE SCHAUMBURG PLACE', P('PLACE'), 2, 1)])
    emit(16, 'LMIMAP4', out3, [('THE PHONE COMPANY', P('PARK'), 1, 3), ("SANTA'S VILLAGE", P('VILLAGE'), 2, 0)])
    # Chapter 5. Beat 27 comes out of the tape (the secret level), still parked at the rink.
    Q = lambda name: night(*STOPS5[name])
    emit(23, 'LMIMAP5', [night(*p) for p in ROUTE_23_24], [('MIDNIGHT GRILL', Q('GRILL'), 1, 0), ('ORBIT SKATE CENTER', Q('ORBIT'), 2, 3)])
    emit(24, 'LMIMAP5', [night(*p) for p in ROUTE_24_25], [('MIDNIGHT GRILL', Q('GRILL'), 0, 0), ('ORBIT', Q('ORBIT'), 1, 3), ("B'GINNINGS", Q('CLUB'), 2, 2)])
    emit(25, 'LMIMAP5', [night(*p) for p in ROUTE_25_26], [('ORBIT', Q('ORBIT'), 0, 3), ("B'GINNINGS", Q('CLUB'), 1, 2), ('WSEX 92.7', Q('WSEX'), 2, 1)])
    emit(27, 'LMIMAP5', [night(*p) for p in ROUTE_24_25], [('ORBIT', Q('ORBIT'), 1, 3), ("B'GINNINGS", Q('CLUB'), 2, 2)])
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
    west_map()
    night_map()
    zs_block(path)
    print('LMIMAP1, LMIMAP2, LMIMAP3, LMIMAP4, LMIMAP5 and the intermission routes written')
