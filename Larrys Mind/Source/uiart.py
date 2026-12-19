"""Menu and HUD art: the two pixel fonts, the status bar and the menu selector.

Inspired by the clean, tall silver lettering in Blood's menus, drawn from scratch here.
Every glyph is hand-placed pixel art, so this needs only Pillow. Run with: python -I uiart.py
"""
from pathlib import Path
from PIL import Image, ImageDraw
import os
os.chdir(Path(__file__).resolve().parent)
OUT = Path('indexed')

def expand(spec):
    # 'row*3' repeats a row, '/' separates rows.
    rows = []
    for part in spec.split('/'):
        if '*' in part:
            r, n = part.split('*'); rows += [r] * int(n)
        else:
            rows.append(part)
    w = max(len(r) for r in rows)
    return [r.ljust(w, '.') for r in rows]

# Big font: 13 px caps, 2 px stems and 1 px bars, high waists. Menus, titles and level names.
BIG = {
'A': '.#####./##...##*4/#######/##...##*7',
'B': '######./##...##*3/##..##./######./##...##*6/######.',
'C': '.#####./##...##/##.....*9/##...##/.#####.',
'D': '#####../##..##./##...##*9/##..##./#####..',
'E': '#######/##.....*4/#####../##.....*6/#######',
'F': '#######/##.....*4/#####../##.....*7',
'G': '.#####./##...##/##.....*4/##..###/##...##*5/.#####.',
'H': '##...##*5/#######/##...##*7',
'I': '##*13',
'J': '....##*11/##..##/.####.',
'K': '##...##*2/##..##.*2/##.##../####.../##.##../##..##.*2/##...##*4',
'L': '##.....*12/#######',
'M': '##.....##/###...###/####.####/##.###.##/##..#..##/##.....##*8',
'N': '##...##/###..##*2/####.##/##.#.##/##.####/##..###*2/##...##*5',
'O': '.#####./##...##*11/.#####.',
'P': '######./##...##*4/######./##.....*7',
'Q': '.#####./##...##*9/##.####/##..##./.###.##',
'R': '######./##...##*4/######./##.##../##..##.*2/##...##*4',
'S': '.#####./##...##/##.....*3/.#####./.....##*5/##...##/.#####.',
'T': '########/...##...*12',
'U': '##...##*12/.#####.',
'V': '##...##*8/.##.##.*3/..###..*2',
'W': '##.....##*8/##..#..##/##.###.##/####.####/###...###/##.....##',
'X': '##...##*3/.##.##.*2/..###..*3/.##.##.*2/##...##*3',
'Y': '##...##*4/.##.##./..###..*8',
'Z': '#######/.....##*2/....##.*2/...##..*2/..##...*2/.##....*2/##...../#######',
'0': '.#####./##...##*4/##..###/##.#.##/###..##/##...##*4/.#####.',
'1': '..##/.###/####/..##*10',
'2': '.#####./##...##/.....##*4/.#####./##.....*5/#######',
'3': '.#####./##...##/.....##*3/..####./.....##*5/##...##/.#####.',
'4': '##...##*6/#######/.....##*6',
'5': '#######/##.....*3/######./.....##*6/##...##/.#####.',
'6': '.#####./##...##/##.....*3/######./##...##*6/.#####.',
'7': '#######/.....##*2/....##.*2/...##..*8',
'8': '.#####./##...##*4/.#####./##...##*6/.#####.',
'9': '.#####./##...##*6/.######/.....##*3/##...##/.#####.',
'.': '..*11/##*2',
',': '..*10/##*2/.#',
':': '..*3/##*2/..*6/##*2',
';': '..*3/##*2/..*6/##*2/.#',
'!': '##*9/..*2/##*2',
'?': '.#####./##...##/.....##*2/....##./...##../..##...*3/.......*2/..##...*2',
'-': '.....*6/#####/.....*6',
'+': '......*3/..##..*3/######/..##..*3/......*3',
"'": '##*3/.#/..*9',
'"': '##.##*3/..*10',
'/': '.....##*2/....##.*2/...##..*3/..##...*2/.##....*2/##.....*2',
'(': '..##/.##./##..*9/.##./..##',
')': '##../.##./..##*9/.##./##..',
'&': '.####../##..##.*3/.####../.###...*1/##.##.#/##..##./##..##.*3/##...##/.####.#',
'%': '##....##/##...##./.....##.*2/....##..*2/...##...*2/..##....*2/.##...##/##....##*2',
'*': '.......*2/##.#.##/.#####./#######/.#####./##.#.##/.......*6',
'#': '.......*2/.##.##.*2/#######/.##.##.*2/#######/.##.##.*2/.......*2',
'=': '......*4/######/....../######/......*6',
'_': '.......*12/#######',
'<': '....##/...##./..##../.##.../##..../.##.../..##../...##./....##/......*4',
'>': '##..../.##.../..##../...##./....##/...##./..##../.##.../##..../......*4',
}

# Small font: 6 px caps. HUD captions, option menus, messages and pickups.
SMALL = {
'A': '.###./#...#*2/#####/#...#*2', 'B': '####./#...#/####./#...#*2/####.',
'C': '.####/#....*4/.####', 'D': '####./#...#*4/####.',
'E': '#####/#..../####./#....*2/#####', 'F': '#####/#..../####./#....*3',
'G': '.####/#..../#..##/#...#*2/.####', 'H': '#...#*2/#####/#...#*3',
'I': '#*6', 'J': '...#*4/#..#/.##.',
'K': '#...#/#..#./###../#..#./#...#*2', 'L': '#....*5/#####',
'M': '#...#/##.##/#.#.#/#...#*3', 'N': '#...#/##..#/#.#.#/#..##/#...#*2',
'O': '.###./#...#*4/.###.', 'P': '####./#...#*2/####./#....*2',
'Q': '.###./#...#*3/#..#./.##.#', 'R': '####./#...#*2/####./#..#./#...#',
'S': '.####/#..../.###./....#*2/####.', 'T': '#####/..#..*5',
'U': '#...#*5/.###.', 'V': '#...#*3/.#.#.*2/..#..',
'W': '#...#*3/#.#.#/##.##/#...#', 'X': '#...#*2/.###./#...#*3',
'Y': '#...#*2/.#.#./..#..*3', 'Z': '#####/...#./..#../.#.../#..../#####',
'0': '.###./#..##/#.#.#*2/##..#/.###.', '1': '.#/##/.#*4',
'2': '.###./#...#/...#./..#../.#.../#####', '3': '####./....#/.###./....#*2/####.',
'4': '#..#*3/####/...#*2', '5': '#####/#..../####./....#*2/####.',
'6': '.###./#..../####./#...#*2/.###.', '7': '#####/....#/...#./..#..*3',
'8': '.###./#...#/.###./#...#*2/.###.', '9': '.###./#...#*2/.####/....#/.###.',
'.': '.*5/#', ',': '..*5/.#/#.', ':': '.*2/#/.*2/#', ';': '..*2/.#/..*2/.#/#.',
'!': '#*4/./#', '?': '.###./#...#/...#./..#../...../..#..',
'-': '...*3/###/...*2', '+': '...../..#../#####/..#../.....*2', '=': '....*2/####/..../####/....',
'/': '...#/..#./..#./.#../.#../#...', '\\': '#.../.#../.#../..#./..#./...#',
"'": '#*2/.*4', '"': '#.#*2/...*4', '(': '.#/#.*4/.#', ')': '#./.#*4/#.',
'[': '##/#.*4/##', ']': '##/.#*4/##', '<': '...#/..#./.#../..#./...#/....',
'>': '#.../.#../..#./.#../#.../....', '_': '....*5/####', '%': '#...#/...#./..#../.#.../#...#/.....',
'#': '.#.#./#####/.#.#./#####/.#.#./.....', '*': '...../#.#.#/.###./#.#.#/...../.....',
'&': '.##../#..#./.##../#.#.#/#..#./.##.#', '@': '.###./#.###/#.#.#/#.###/#..../.###.',
'^': '.#./#.#/...*4', '|': '#*6', '~': '...../.#..#/#.##./.....*3', '$': '.####/#.#../.###./..#.#/####./..#..',
'\u25c4': '...#/..##/.###/..##/...#/....', '\u25b2': '..#../.###./#####/...../.....*2', '\u25bc': '#####/.###./..#../...../.....*2',
}

TOP, BOTTOM, SHADOW = (255, 255, 252), (150, 146, 140), (16, 6, 6)

def glyph(rows, steel=True):
    """Draw a glyph with a soft vertical silver gradient and a one pixel shadow down and right."""
    w, h = len(rows[0]), len(rows)
    im = Image.new('RGBA', (w + 1, h + 1), (0, 0, 0, 0))
    px = im.load()
    for y, row in enumerate(rows):
        for x, c in enumerate(row):
            if c == '#':
                px[x + 1, y + 1] = SHADOW + (255,)
    for y, row in enumerate(rows):
        t = y / max(1, h - 1)
        col = tuple(round(a + (b - a) * t) for a, b in zip(TOP, BOTTOM))
        # A thin highlight seam just below the waist, the way brushed steel catches light.
        if steel and h > 8 and y == h // 2 - 1:
            col = tuple(min(255, c + 18) for c in col)
        for x, c in enumerate(row):
            if c == '#':
                px[x, y] = col + (255,)
    return im

def save(im, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path)

def font(name, table, steel=True):
    folder = OUT / 'fonts' / name
    if folder.exists():
        for old in folder.glob('*.png'): old.unlink()
    for ch, spec in table.items():
        save(glyph(expand(spec), steel), folder / ('%04X.png' % ord(ch)))

font('bigfont', BIG)
font('bigupper', BIG)
font('smallfont', SMALL, steel=False)

# Blood-red drop used as the menu selector.
DROP = ['..#..', '..#..', '.###.', '.###.', '#####', '#####', '#####', '.###.']
im = Image.new('RGBA', (6, 9), (0, 0, 0, 0)); px = im.load()
for y, row in enumerate(DROP):
    for x, c in enumerate(row):
        if c == '#':
            px[x + 1, y + 1] = (20, 0, 0, 255)
for y, row in enumerate(DROP):
    for x, c in enumerate(row):
        if c == '#':
            shade = 120 + y * 14
            px[x, y] = (min(255, shade + 40), 10, 8, 255)
px[1, 4] = (255, 150, 130, 255)
save(im, OUT / 'graphics' / 'LMDROP.png')

# ---------------------------------------------------------------- status bar
# Same layout as the classic Doom bar so every number lands where the engine draws it,
# re-skinned as dark gunmetal with black, steel-framed readouts like Blood's HUD.
def steel_bg(w, h, seed=7, rim=True):
    import random
    rng = random.Random(seed)
    im = Image.new('RGB', (w, h))
    px = im.load()
    for y in range(h):
        for x in range(w):
            v = 46 + rng.randint(-6, 6) + (4 if (x * 7 + y * 3) % 23 == 0 else 0)
            px[x, y] = (v + 2, v, v - 2)
    if rim:
        d = ImageDraw.Draw(im)
        d.line([(0, 0), (w - 1, 0)], fill=(110, 106, 102))
        d.line([(0, 1), (w - 1, 1)], fill=(78, 75, 72))
    return im

def well(d, x0, y0, x1, y1):
    # Raised steel frame around a black inset, lit from the top left.
    d.rectangle([x0, y0, x1, y1], fill=(130, 126, 120))
    d.line([(x1, y0), (x1, y1)], fill=(28, 26, 25)); d.line([(x0, y1), (x1, y1)], fill=(28, 26, 25))
    d.rectangle([x0 + 1, y0 + 1, x1 - 1, y1 - 1], fill=(84, 81, 78))
    d.rectangle([x0 + 2, y0 + 2, x1 - 2, y1 - 2], fill=(20, 18, 18))
    d.rectangle([x0 + 3, y0 + 3, x1 - 2, y1 - 2], fill=(6, 5, 5))

def label(im, text, cx, y):
    x = cx - (sum(len(expand(SMALL[c])[0]) + 1 for c in text) - 1) // 2
    for c in text:
        g = glyph(expand(SMALL[c]), steel=False)
        im.alpha_composite(g, (x, y)) if im.mode == 'RGBA' else im.paste(g, (x, y), g)
        x += g.width

# Compact hot-metal instrument surrounds. Keep native offsets for live HUD data.
def instrument(im, box):
    x, y, right, bottom = box
    d = ImageDraw.Draw(im)
    d.rounded_rectangle(box, 2, fill=(8,5,6), outline=(52,30,23))
    d.line((x+2,y,right-2,y),fill=(207,165,113))
    d.line((x,y+2,x,bottom-2),fill=(127,111,95))
    d.line((x+2,bottom,right-2,bottom),fill=(101,72,58))
    d.line((x+2,y+1,right-2,y+1),fill=(119,31,16))
    for i in (x+1,right-1):
        d.point((i,y+1),fill=(254,196,92))
        d.point((i,bottom-1),fill=(149,99,43))

bar = steel_bg(320, 32)
d = ImageDraw.Draw(bar)
instrument(bar, (2, 2, 47, 23))      # ammo, digits right-aligned at x=44
instrument(bar, (49, 2, 104, 23))    # health with % at 90
well(d, 106, 3, 141, 30)   # arms panel sits on top
instrument(bar, (143, 0, 177, 31))   # face
instrument(bar, (179, 2, 235, 23))   # armor with % at 221
for ky in (2, 12, 22):
    well(d, 237, ky, 248, ky + 8)  # key slots
instrument(bar, (250, 2, 317, 30))   # ammo table
label(bar, 'AMMO', 25, 25); label(bar, 'HEALTH', 77, 25); label(bar, 'ARMOR', 207, 25)
# Four rows of current / max ammo: bullets, shells, rockets, cells. Little rivets mark each row.
for yy in (5, 11, 17, 23):
    label(bar, '/', 295, yy)
    # Match the four ammo counts to their weapons.
    label(bar, ('BUL','SHL','RKT','CEL')[(yy-5)//6], 261, yy)
# Contrast on the key column and short red enamel inlays beside the labels.
for y, color in zip((3,13,23), ((70,151,240),(244,186,57),(214,52,36))):
    d.line((238,y,238,y+5), fill=color)
    d.line((247,y,247,y+5), fill=tuple(c//2 for c in color))
for left,right in ((4,46),(51,103),(181,233)):
    for x in (left, right-5):
        d.line((x,27,x+5,27),fill=(248,65,28))
        d.line((x,28,x+5,28),fill=(127,16,10))
save(bar.convert('RGB'), OUT / 'graphics' / 'STBAR.png')
# Widescreen filler on either side of the bar and around a shrunken view.
save(steel_bg(64, 64, seed=3, rim=False), OUT / 'flats' / 'LMBORDR.png')
# Bevel pieces around a shrunken view (screen size below full): steel with a dark lip toward the view.
for name, lip in [('BRDR_T', 'b'), ('BRDR_B', 't'), ('BRDR_L', 'r'), ('BRDR_R', 'l'),
                  ('BRDR_TL', ''), ('BRDR_TR', ''), ('BRDR_BL', ''), ('BRDR_BR', '')]:
    im = steel_bg(8, 8, seed=3, rim=False); d = ImageDraw.Draw(im)
    edge = {'b': [(0, 7), (7, 7)], 't': [(0, 0), (7, 0)], 'r': [(7, 0), (7, 7)], 'l': [(0, 0), (0, 7)]}.get(lip)
    if edge: d.line(edge, fill=(14, 12, 12))
    save(im, OUT / 'graphics' / (name + '.png'))

arms = Image.new('RGBA', (38, 32), (0, 0, 0, 0))
d = ImageDraw.Draw(arms)
instrument(arms, (0, 0, 37, 29))
label(arms, 'ARMS', 19, 23)
save(arms, OUT / 'graphics' / 'STARMS.png')

# Big red readouts: tall Blood-style digits, red hot at the top and darker at the base.
def red_digit(spec, name):
    rows = expand(spec)
    w, h = len(rows[0]), len(rows)
    im = Image.new('RGBA', (w + 1, 16), (0, 0, 0, 0)); px = im.load()
    oy = 16 - h - 1
    for y, row in enumerate(rows):
        for x, c in enumerate(row):
            if c == '#': px[x + 1, y + oy + 1] = (40, 0, 0, 255)
    for y, row in enumerate(rows):
        t = y / (h - 1)
        col = (round(255 - 80 * t), round(52 - 40 * t), round(36 - 26 * t), 255)
        for x, c in enumerate(row):
            if c == '#': px[x, y + oy] = col
    save(im, OUT / 'graphics' / (name + '.png'))
    return im

for n in range(10):
    red_digit(BIG[str(n)], 'STTNUM%d' % n)
red_digit('##....##/##...##./.....##.*2/....##..*2/...##...*2/..##....*2/.##...##/##....##*2', 'STTPRCNT')
red_digit('.......*6/#######/.......*6', 'STTMINUS')

# Small yellow and gray numbers in the ammo table and arms panel.
def tiny(spec, name, top, bottom):
    rows = expand(spec)
    im = Image.new('RGBA', (4, 6), (0, 0, 0, 0)); px = im.load()
    for y, row in enumerate(rows[:6]):
        col = tuple(round(a + (b - a) * y / 5) for a, b in zip(top, bottom)) + (255,)
        for x, c in enumerate(row[:4]):
            if c == '#': px[x, y] = col
    save(im, OUT / 'graphics' / (name + '.png'))

TINY = ['###./#.#./#.#./#.#./###./....', '.#../##../.#../.#../###./....', '###./..#./###./#.../###./....',
        '###./..#./.##./..#./###./....', '#.#./#.#./###./..#./..#./....', '###./#.../###./..#./###./....',
        '###./#.../###./#.#./###./....', '###./..#./..#./.#../.#../....', '###./#.#./###./#.#./###./....',
        '###./#.#./###./..#./###./....']
for n, spec in enumerate(TINY):
    tiny(spec, 'STYSNUM%d' % n, (255, 236, 200), (214, 160, 120))   # owned ammo, warm bone
    tiny(spec, 'STGNUM%d' % n, (110, 104, 100), (70, 66, 64))       # weapon you don't have
print('UI art written to', OUT)
