"""Level arrival intros: Jeff's white Ford Tempo rolling up to each map.

Run from Source with `python -I arrivalart.py` after the other art scripts.
It reads tempo.png (the side-profile master) and the finished sprites and
textures in indexed/, and writes LMCAR, LMCARB, LMTIRE0-7 and LMROAD1-10 into
indexed/graphics. ShiftRadio.Tempo in mod/ZSCRIPT draws them at half size, so
every graphic here is twice the 480x270 virtual screen resolution.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance
import math, os, random, sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nightscenes  # noqa: E402  (the Woodfield and Rotary Fest paintings)
import regionalscenes  # noqa: E402  (the Chapter 2 stops)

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
        im.alpha_composite(nightscenes.woodfield(), (0, 0))
    elif j == 4:  # Rotary Fest, Lions Park, June 2002
        im.alpha_composite(nightscenes.rotaryfest(), (0, 0))
    else:         # Chapter 2: Regional's itinerary
        paint = {5: regionalscenes.ohare, 6: regionalscenes.rosemont, 7: regionalscenes.medieval_times,
                 8: regionalscenes.busse_woods, 9: regionalscenes.regional_office, 10: regionalscenes.larrys_mind}[j]
        im.alpha_composite(paint(), (0, 0))
    roadway(im)
    save(im, 'LMROAD%d' % j)
    return im


# ---------------------------------------------------------------- Chapter 2 title cards
# midwayart.py makes the Chapter 1 cards (LMTAG1-4) with Windows Impact. These
# match them: same bands, same colours, Impact on the dev PC and the bundled
# Anton (widened to Impact's proportions) anywhere else. The bottom band is
# copied from LMTAG1 so the radio line and the skip prompt are pixel-identical.
CHAPTER2 = {5: ("O'HARE", 'TERMINAL 1  /  FRIDAY NIGHT'),
            6: ('REGIONAL KICKOFF', 'ROSEMONT  /  SATURDAY'),
            7: ('MEDIEVAL TIMES', 'SCHAUMBURG  /  SATURDAY NIGHT'),
            8: ('BUSSE WOODS', 'COMPANY PICNIC  /  SUNDAY'),
            9: ('REGIONAL OFFICE', 'GOLF ROAD  /  MONDAY 6 AM'),
            10: ("INSIDE LARRY'S MIND", '???  /  ???')}
INK, GOLD, CREAM = '#161226', '#ffbb3e', '#ffefc2'


def card_text(im, cx, cy, s, size, fill, hard=True):
    try:
        f = nightscenes.ImageFont.truetype('C:/Windows/Fonts/impact.ttf', size)
        widen = 1.0
    except OSError:
        f = nightscenes.font(round(size * .9), 'impact')
        widen = 1.16
    w = round(f.getlength(s)) + 8
    h = size * 2
    for (dx, dy), c in (((1, 2), INK), ((0, 0), fill)):
        layer = Image.new('RGBA', (w, h))
        ImageDraw.Draw(layer).text((w / 2, h / 2), s, anchor='mm', font=f, fill=c)
        layer = layer.resize((round(w * widen), h), Image.Resampling.LANCZOS)
        if hard:   # over the backdrop: no half-transparent edge pixels
            layer.putalpha(layer.getchannel('A').point(lambda a: 255 if a > 110 else 0))
        im.alpha_composite(layer, (round(cx - layer.width / 2 + dx), round(cy - h / 2 + dy)))


def title_card(j):
    title, where = CHAPTER2[j]
    im = Image.new('RGBA', (480, 270))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 479, 27), INK)
    im.alpha_composite(load('graphics', 'LMTAG1').crop((0, 242, 480, 270)), (0, 242))
    card_text(im, 240, 13, 'CHAPTER  2      /      %02d      /      ' % j + where, 13, GOLD, hard=False)
    card_text(im, 240, 49, title, 29, CREAM)
    save(im, 'LMTAG%d' % j)


if __name__ == '__main__':
    for j in range(1, 11):
        scene(j)
    for j in range(5, 11):
        title_card(j)
