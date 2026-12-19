"""Level arrival intros: Jeff's white Ford Tempo rolling up to each map.

Run from Source with `python -I arrivalart.py` after the other art scripts.
It reads tempo.png (the side-profile master) and the finished sprites and
textures in indexed/, and writes LMCAR, LMCARB, LMTIRE0-7 and LMROAD1-4 into
indexed/graphics. ShiftRadio.Tempo in mod/ZSCRIPT draws them at half size, so
every graphic here is twice the 480x270 virtual screen resolution.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance
import math, os, random

os.chdir(Path(__file__).resolve().parent)
rng = random.Random(19890521)
IDX = Path('indexed')
W, H = 1024, 540          # backdrop, 2x of the 512x270 virtual strip
CURB, ROAD = 344, 372     # sidewalk top and road top (2x)


def load(kind, name):
    return Image.open(IDX / kind / (name + '.png')).convert('RGBA')


def save(im, name):
    """Indexed PNG with a hard transparent index, like the rest of the art."""
    alpha = im.getchannel('A')
    p = im.convert('RGB').quantize(255, dither=Image.Dither.NONE)
    pal = (p.getpalette()[:765] + [0] * 765)[:765] + [0, 255, 0]
    p.putpalette(pal)
    if alpha.getextrema()[0] < 255:
        p.paste(255, mask=alpha.point(lambda a: 255 if a < 118 else 0))
        p.info['transparency'] = 255
    p.save(IDX / 'graphics' / (name + '.png'), optimize=True)


# ---------------------------------------------------------------- the car
S = 0.33                      # master -> 2x graphic
src = Image.open('tempo.png').convert('RGBA').transpose(Image.Transpose.FLIP_LEFT_RIGHT)
MW = src.width
alpha = src.getchannel('A').point(lambda a: 255 if a > 118 else 0)
src.putalpha(alpha)
box = alpha.getbbox()
pad = 6
crop = (box[0] - pad, box[1] - pad, box[2] + pad, box[3] + 4)
# Hub centres measured from the bolt pattern on the unflipped master.
hubs = [(MW - 1 - 1523, 594), (MW - 1 - 446, 592)]
TR = 131                      # tyre radius on the master

body = src.crop(crop)
cw, ch = round(body.width * S), round(body.height * S)
body = body.resize((cw, ch), Image.Resampling.LANCZOS)
shadow = Image.new('RGBA', (cw, ch + 10))
ImageDraw.Draw(shadow).ellipse((10, ch - 12, cw - 10, ch + 8), '#120e1a')
shadow.alpha_composite(body)
car = shadow
save(car, 'LMCAR')

# Brake lights: the tail lamp sits at the back (left after the flip).
brake = car.copy()
px = brake.load()
for y in range(brake.height):
    for x in range(int(cw * .16)):
        r, g, b, a = px[x, y]
        if a and r > 120 and r > g * 1.7 and r > b * 1.7:
            px[x, y] = (255, min(255, 70 + g), min(255, 40 + b), 255)
save(brake, 'LMCARB')

# Rotating wheels: cut the front hub disk, spin it through a quarter turn.
cx, cy = hubs[0]
disk = src.crop((cx - TR, cy - TR, cx + TR, cy + TR))
mask = Image.new('L', disk.size, 0)
ImageDraw.Draw(mask).ellipse((0, 0, 2 * TR - 1, 2 * TR - 1), 255)
tw = round(2 * TR * S)
for frame in range(8):
    # The car drives right, so the wheels turn clockwise.
    spun = disk.rotate(-frame * 90 / 8, Image.Resampling.BICUBIC)
    spun.putalpha(mask)
    tyre = spun.resize((tw, tw), Image.Resampling.LANCZOS)
    tyre.putalpha(tyre.getchannel('A').point(lambda a: 255 if a > 118 else 0))
    save(tyre, 'LMTIRE%d' % frame)

print('car %dx%d virtual %.1fx%.1f, tyre %d virtual %.1f' % (cw, ch + 10, cw / 2, (ch + 10) / 2, tw, tw / 2))
for hx, hy in hubs:
    vx = ((hx - crop[0]) * S - tw / 2) / 2
    vy = ((hy - crop[1]) * S - tw / 2) / 2
    print('tyre offset in virtual px: %.1f, %.1f' % (vx, vy))


# ---------------------------------------------------------------- backdrops
def tile(im, tex, x0, y0, x1, y1, scale=1):
    t = tex.resize((tex.width * scale, tex.height * scale), Image.Resampling.NEAREST)
    for y in range(y0, y1, t.height):
        for x in range(x0, x1, t.width):
            im.alpha_composite(t.crop((0, 0, min(t.width, x1 - x), min(t.height, y1 - y))), (x, y))


def put(im, sprite, cx, bottom, scale=1.0, flip=False, dim=1.0):
    s = sprite
    if flip:
        s = s.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    if scale != 1:
        s = s.resize((max(1, round(s.width * scale)), max(1, round(s.height * scale))), Image.Resampling.NEAREST)
    if dim != 1:
        a = s.getchannel('A')
        s = ImageEnhance.Brightness(s.convert('RGB')).enhance(dim).convert('RGBA')
        s.putalpha(a)
    im.alpha_composite(s, (round(cx - s.width / 2), round(bottom - s.height)))


def band(im, y0, y1, top, bot):
    d = ImageDraw.Draw(im)
    a, b = bytes.fromhex(top.lstrip('#')), bytes.fromhex(bot.lstrip('#'))
    for y in range(y0, y1):
        f = (y - y0) / max(1, y1 - y0 - 1)
        d.line((0, y, W, y), tuple(round(p + (q - p) * f) for p, q in zip(a, b)) + (255,))


def sky(im, name, top):
    s = load('textures', name)
    band(im, 0, 64, top, top)
    im.alpha_composite(s, (0, 64))


def roadway(im, curb='#6e6672', lip='#c9bfae', lines='#f2ae55'):
    """Sidewalk, curb and two-lane road shared by every arrival."""
    d = ImageDraw.Draw(im)
    tile(im, load('textures', 'ILCURB'), 0, CURB, W, ROAD)
    d.rectangle((0, CURB, W, CURB + 3), lip)
    d.rectangle((0, ROAD - 6, W, ROAD - 1), curb)
    d.rectangle((0, ROAD - 2, W, ROAD - 1), '#2a2330')
    tile(im, load('textures', 'ILROAD'), 0, ROAD, W, H)
    # Darken the asphalt toward the camera so the car pops.
    shade = Image.new('RGBA', (W, H - ROAD))
    sd = ImageDraw.Draw(shade)
    for y in range(H - ROAD):
        sd.line((0, y, W, y), (14, 10, 24, int(40 + 120 * y / (H - ROAD))))
    im.alpha_composite(shade, (0, ROAD))
    for x in range(0, W, 206):
        d.rectangle((x, 462, x + 123, 467), lines)
        d.rectangle((x, 468, x + 123, 469), '#8c5a2e')
    d.rectangle((0, 527, W, 530), '#d8d2c2')


def scene(j):
    im = Image.new('RGBA', (W, H), '#161226')
    d = ImageDraw.Draw(im)
    if j == 1:   # Visiting Arizona / Red Mesa
        sky(im, 'RMSKY', '#3a0d1d')
        tile(im, load('textures', 'RMSAND'), 0, 316, W, CURB)
        d.line((0, 316, W, 316), '#5a1e1e', 2)
        plants = [load('sprites', 'RMPL' + c + '0') for c in 'ABCD']
        rocks = load('textures', 'RMROCK')
        # Mine sign on two posts, the way into Red Mesa.
        sign = load('textures', 'RMAZ').resize((192, 192), Image.Resampling.NEAREST)
        for px_ in (838, 966):
            d.rectangle((px_, 200, px_ + 9, CURB), '#2b1a14')
            d.rectangle((px_ + 2, 200, px_ + 4, CURB), '#6d4a33')
        im.alpha_composite(sign.crop((0, 70, 192, 142)), (808, 190))
        for x, k, sc, b in [(40, 0, 1.05, 352), (150, 3, .8, 340), (230, 1, .7, 322),
                            (420, 2, .55, 322), (560, 0, .6, 320), (700, 3, .65, 322),
                            (760, 1, 1.15, 352), (996, 2, .8, 352), (330, 2, .7, 340)]:
            put(im, plants[k], x, b, sc, flip=x % 2 == 1, dim=.78 if b < 330 else 1)
    elif j == 2:  # Elk Grove Village, Higgins Road
        sky(im, 'ILSKY', '#0c0d3a')
        tile(im, load('textures', 'ILGRASS'), 0, 300, W, CURB)
        s = {c: load('sprites', 'LMIL' + c + '0') for c in 'ABCDEFG'}
        for x in range(-20, W, 74):   # far tree line
            put(im, s['B' if (x // 74) % 3 else 'C'], x, 314, .62, flip=x % 3 == 0, dim=.55)
        put(im, s['D'], 868, 318, 1.18)                  # water tower
        put(im, s['E'], 470, 316, .62, dim=.7)           # pirate ship at the park
        put(im, s['B'], 650, 330, .9)
        put(im, s['C'], 330, 330, .86, flip=True)
        brick = load('textures', 'ILBRICK')
        tile(im, brick, 0, 322, W, 334)
        d.rectangle((0, 320, W, 322), '#c9bfae')
        put(im, s['C'], 24, 350, 1.12)
        put(im, s['F'], 214, 352, 1.32)                  # ELK GROVE VILLAGE sign
        put(im, s['A'], 382, 352, .86)                   # elk
        put(im, s['G'], 760, 356, 1.38)                  # Higgins Rd / Arlington Hts Rd
        put(im, s['B'], 1000, 354, 1.05, flip=True)
    elif j == 3:  # Woodfield Mall, Schaumburg, 1998
        band(im, 0, 330, '#07081c', '#41204a')
        for _ in range(140):
            x, y = rng.randrange(W), rng.randrange(60, 200)
            d.point((x, y), rng.choice(['#8d86b0', '#f6e6c9', '#5c4c7e']))
        # The mall: a long low box with the department store anchors.
        d.rectangle((0, 170, W, 322), '#c9a77f')
        for y in range(172, 322, 6):
            d.line((0, y, W, y), '#b8956d')
        d.rectangle((0, 160, W, 172), '#6c3d2c')
        d.rectangle((0, 170, W, 173), '#ffbb3e')
        jcp = load('textures', 'WFJCP').crop((0, 130, 456, 190))
        sears = load('textures', 'WFSEARS').crop((0, 130, 456, 190))
        for img, x in [(jcp, 18), (sears, 778)]:
            im.alpha_composite(img.resize((228, 30), Image.Resampling.LANCZOS), (x, 180))
            d.rectangle((x - 4, 210, x + 232, 322), '#a2795a')
            for k in range(4):
                d.rectangle((x + 8 + k * 56, 236, x + 50 + k * 56, 314), '#1f2538')
                d.rectangle((x + 10 + k * 56, 238, x + 48 + k * 56, 270), '#ffd99a')
        # Centre entrance with the Woodfield arch and glass doors.
        d.rectangle((300, 160, 724, 322), '#a2795a')
        d.polygon([(286, 164), (512, 138), (738, 164)], '#6c3d2c')
        d.polygon([(304, 162), (512, 146), (720, 162)], '#d9b68a')
        im.alpha_composite(load('textures', 'WFARCH').resize((416, 50), Image.Resampling.NEAREST), (304, 168))
        glass = load('textures', 'WFGLASS')
        tile(im, glass, 340, 226, 684, 316)
        lit = Image.new('RGBA', (344, 90), (255, 214, 140, 110))
        im.alpha_composite(lit, (340, 226))
        for x in range(340, 684, 64):
            d.rectangle((x, 226, x + 2, 316), '#2a2330')
        # Parking lot under sodium lights.
        d.rectangle((0, 322, W, CURB), '#2b2732')
        for x in range(10, W, 46):
            d.line((x, 324, x - 14, CURB - 2), '#e8e1d0')
        for x in (150, 260, 790, 900):
            d.rectangle((x, 150, x + 5, CURB), '#3b3540')
            d.rectangle((x - 20, 142, x + 26, 150), '#3b3540')
            d.rectangle((x - 16, 150, x + 22, 154), '#ffd56b')
            glow = Image.new('RGBA', (120, 190))
            ImageDraw.Draw(glow).polygon([(42, 0), (78, 0), (120, 190), (0, 190)], (255, 205, 110, 36))
            im.alpha_composite(glow, (x - 57, 154))
        park = load('textures', 'WFPARK').resize((104, 64), Image.Resampling.NEAREST)
        d.rectangle((962, 250, 967, CURB), '#3b3540')
        im.alpha_composite(park, (914, 196))
    else:        # Rotary Fest, Lions Park, June 2002
        sky(im, 'RFSKY', '#120c22')
        tile(im, load('textures', 'RFGRASS'), 0, 300, W, CURB)
        wheel = load('sprites', 'RFWLA0')
        put(im, wheel, 858, 326, 1.0)
        put(im, load('sprites', 'RFTLA0'), 190, 300, .8, dim=.85)
        put(im, load('sprites', 'RFSPA0'), 660, 312, .9)
        put(im, load('sprites', 'RFSTA0'), 520, 300, 1.0)
        # Striped game tents along the midway.
        for x in (316, 438, 590):
            d.rectangle((x - 46, 252, x + 46, 320), '#c22237')
            d.polygon([(x - 50, 254), (x, 212), (x + 50, 254)], '#ffefc2')
            for a in range(5):
                d.polygon([(x, 212), (x - 50 + a * 22, 254), (x - 40 + a * 22, 254)], '#c22237')
            d.rectangle((x - 34, 266, x + 34, 312), '#1a1324')
        put(im, load('sprites', 'RFBNA0'), 470, 344, .82)   # ROTARY FEST gate
        put(im, load('sprites', 'RFBRA0'), 986, 352, .78)   # BEER TENT
        tix = load('textures', 'RFTIX').resize((168, 78), Image.Resampling.NEAREST)
        im.alpha_composite(tix, (70, 262))
        d.rectangle((70, 340, 238, CURB), '#3b2531')
        lights = ['#ff4379', '#ffefc2', '#ffbb3e', '#44f6fc']
        for x in range(0, W, 14):
            y = 300 + int(10 * math.sin(x / 70))
            d.ellipse((x - 3, y - 3, x + 3, y + 3), '#161226')
            d.ellipse((x - 2, y - 2, x + 2, y + 2), lights[(x // 14) % 4])
    roadway(im)
    save(im, 'LMROAD%d' % j)
    return im


if __name__ == '__main__':
    for j in range(1, 5):
        scene(j)
