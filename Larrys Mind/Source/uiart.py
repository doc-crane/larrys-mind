"""Menu and HUD art: pixel fonts, status bar numbers and menu selectors.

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

# Arcade cabinet face. Five-bit scanlines, three pixels per row with
# overlapping strokes. Use a dedicated font so hints and subtitles stay legible.
ARCADE = {
    '%':'19190204081313', ':':'00040400040400', ',':'00000000000408',
    '.':'00000000000004', '/':'01010204081010', '!':'04040404040004',
    'A':'0e1111111f1111', 'B':'1e11111e11111e', 'C':'0f10101010100f',
    'D':'1e11111111111e', 'E':'1f10101e10101f', 'F':'1f10101e101010',
    'G':'0f10101311110f', 'H':'1111111f111111', 'I':'0e04040404040e',
    'J':'0702020212120c', 'K':'11121418141211', 'L':'1010101010101f',
    'M':'111b1515111111', 'N':'11191513111111', 'O':'0e11111111110e',
    'P':'1e11111e101010', 'Q':'0e11111115120d', 'R':'1e11111e141211',
    'S':'0f10100e01011e', 'T':'1f040404040404', 'U':'1111111111110e',
    'V':'11111111110a04', 'W':'1111111515150a', 'X':'11110a040a1111',
    'Y':'11110a04040404', 'Z':'1f01020408101f', "'":'04040800000000',
    '-':'0000000e000000', '0':'0e11111111110e', '1':'040c040404040e',
    '2':'1e01010e10101f', '3':'1e01010e01011e', '4':'1111111f010101',
    '5':'1f10101e01011e', '6':'0e10101e11110e', '7':'1f010204080808',
    '8':'0e11110e11110e', '9':'0e11110f01010e', '?':'0e110102040004',
}

def arcade_glyph(bits):
    cells = [(3*x, 3*y) for y,row in enumerate(bytes.fromhex(bits))
             for x in range(5) if row & (16 >> x)]
    left = min(x for x,y in cells)
    face = {(x-left+i, y+j) for x,y in cells for i in range(5) for j in range(5)}
    # Chamfer outside corners, leaving the inside corners square.
    face -= {(x,y) for x,y in face if ((x-1,y) not in face or (x+1,y) not in face)
             and ((x,y-1) not in face or (x,y+1) not in face)}
    img = Image.new('RGBA', (max(x for x,y in face)+3,25))
    px = img.load()
    for off, color in [(2,(9,18,87,255)), (1,(44,79,255,255))]:
        for x,y in face:
            px[x+off,y+off] = color
    for x,y in face:
        dot = (x + y%2) % 3 == 0
        hot = (y>=5 and dot) if y<12 else (y>=18 or not dot)
        if y == 0: color = (255,250,157)
        elif hot: color = (255,max(20,104-5*y),14)
        else: color = (255,240-4*y,24)
        px[x,y] = color+(255,)
    return img

for char, bits in ARCADE.items():
    save(arcade_glyph(bits), OUT / 'fonts' / 'lmcoin' / ('%04X.png' % ord(char)))

# Cabinet bezel and paired selection arrows share one virtual pixel grid.
def cabinet(w,h,selected):
    panel = Image.new('RGBA',(w,h))
    pen = ImageDraw.Draw(panel)
    colors = (['#731329','#fd392a','#ffbc36','#560f1d'] if selected else
              ['#08051a','#243e9f','#7191f2','#0e153e','#080b20'])
    for i,ink in enumerate(colors):
        pen.rounded_rectangle((i,i,w-i-1,h-i-1),max(1,7-i),ink)
    for y in range(5,h-5,2):
        pen.line((5,y,w-6,y),'#410d18' if selected else '#0c1029')
    for x,step in [(9,1),(w-10,-1)]:
        if selected:
            for i in range(7):
                pen.line((x+i*step,h//2-6+i,x+i*step,h//2+6-i),'#ffed68' if i<3 else '#ff8320')
        else:
            for y in (8,h-10):
                pen.rectangle((x-1,y,x+1,y+1),'#6783db')
    return panel

save(cabinet(300,178,False), OUT/'graphics'/'LMCAB.png')
save(cabinet(278,25,True), OUT/'graphics'/'LMPICK.png')

# Score panel and fixed-width digits use the same face as the menu. Keep
# their original lump names so the HUD needs no additional font registration.
def cabinet_word(word):
    label = Image.new('RGBA', (20*len(word)-1,25))
    for i,ch in enumerate(word):
        label.alpha_composite(arcade_glyph(ARCADE[ch]), (20*i,0))
    return label

score = cabinet(232,46,False)
score.alpha_composite(cabinet_word('SCORE').resize((73,20),Image.Resampling.NEAREST),(16,13))
save(score, OUT/'graphics'/'LMPTS.png')
for digit in '0123456789':
    tile = Image.new('RGBA',(20,25))
    number = arcade_glyph(ARCADE[digit])
    for y in range(25):
        for x in range(number.width):
            if number.getpixel((x,y))[0]==255:
                number.putpixel((x,y),(255-4*y,250-3*y,255-y,255))
    tile.alpha_composite(number,((20-number.width)//2,0))
    save(tile, OUT/'graphics'/('LMPT'+digit+'.png'))

# Leave location, driving controls and subtitle lines clear when the engine pauses the game.
paused = Image.new('RGBA',(76,100))
paused.alpha_composite(cabinet(76,24,False),(0,76))
paused.alpha_composite(cabinet_word('PAUSED').resize((56,12),Image.Resampling.NEAREST),(10,82))
save(paused, OUT/'graphics'/'M_PAUSE.png')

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

# STBAR is authored art. Its 640x32 base patch centers a 320-unit cluster
# between two wings. Preserve the grAb offsets and the 4x hires counterparts.
# The arms bezel is painted into STBAR. STARMS is intentionally transparent.
# Widescreen filler on either side of the bar and around a shrunken view.
save(steel_bg(64, 64, seed=3, rim=False), OUT / 'flats' / 'LMBORDR.png')
# Bevel pieces around a shrunken view (screen size below full): steel with a dark lip toward the view.
for name, lip in [('BRDR_T', 'b'), ('BRDR_B', 't'), ('BRDR_L', 'r'), ('BRDR_R', 'l'),
                  ('BRDR_TL', ''), ('BRDR_TR', ''), ('BRDR_BL', ''), ('BRDR_BR', '')]:
    im = steel_bg(8, 8, seed=3, rim=False); d = ImageDraw.Draw(im)
    edge = {'b': [(0, 7), (7, 7)], 't': [(0, 0), (7, 0)], 'r': [(7, 0), (7, 7)], 'l': [(0, 0), (0, 7)]}.get(lip)
    if edge: d.line(edge, fill=(14, 12, 12))
    save(im, OUT / 'graphics' / (name + '.png'))

# Keep the status bar's native advances, including its narrow 1. Both
# graphic resolutions come from the same face, independent of the portraits.
for ch in '0123456789%-':
    name = {'%':'STTPRCNT', '-':'STTMINUS'}.get(ch, 'STTNUM'+ch)
    width = {'1':5, '%':9}.get(ch, 8)
    bits = ARCADE[ch]
    glyph = arcade_glyph(bits)
    for folder,scale in [('graphics',1),('hires',4)]:
        counter = Image.new('RGBA',(width*scale,16*scale))
        counter.paste(glyph.resize(((width-1)*scale,14*scale),Image.Resampling.NEAREST),(0,scale))
        save(counter, OUT / folder / (name+'.png'))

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
