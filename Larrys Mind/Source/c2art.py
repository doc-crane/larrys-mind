"""Slices the Chapter 2 sprite sheets in ch2art/ into game-ready sprites in indexed/sprites.

The new Chapter 2 art uses transparent sheets. Enemies and Joe D use 4 x 2
cells, A through H, the chopper uses 2 x 1, and first-person weapons 3 x 1.
Cut each row at its transparent gutters. Keep scale and the horizontal anchor
across each animation. build.py adds the bottom-centre grAb offsets.
Run it with `python -I c2art.py`.
"""
from pathlib import Path
import os
from PIL import Image

os.chdir(Path(__file__).parent)
OUT = Path('indexed/sprites')

# sheet, sprite prefix, columns, rows, output pixels per cell
ENEMIES = [
    ('rentacop', 'C2RC', 144), ('cartguy', 'C2CG', 144), ('lanyard', 'C2LB', 144),
    ('gull', 'C2GU', 96), ('falcon', 'C2FA', 96), ('wench', 'C2WN', 144),
    ('knight', 'C2KN', 160), ('districtmgr', 'C2DM', 176), ('redknight', 'C2RK', 200),
    ('regional', 'C2RG', 176),
]
WEAPONS = [('nailgun', 'C2NG', 136), ('lance', 'C2LN', 136)]


def save(im, name):
    # Same result as Compact.ps1: up to 255 colours plus one transparent index.
    solid = Image.new('RGB', im.size, (0, 0, 0))
    solid.paste(im, mask=im.getchannel('A'))
    pal = solid.quantize(255, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    data = bytearray(pal.tobytes())
    for i, m in enumerate(im.getchannel('A').tobytes()):
        if not m:
            data[i] = 255
    out = Image.frombytes('P', im.size, bytes(data))
    colours = pal.getpalette()[:765]
    out.putpalette(colours + [0] * (765 - len(colours)) + [0, 255, 255])
    out.save(OUT / (name + '.png'), transparency=255)


def shrink(im, size):
    """Premultiplied resize with a hard alpha cut, so edges stay crisp and clean."""
    r, g, b, a = im.split()
    zero = Image.new('L', im.size, 0)
    pre = Image.merge('RGB', [Image.composite(c, zero, a) for c in (r, g, b)])
    pre = pre.resize(size, Image.Resampling.LANCZOS)
    a = a.resize(size, Image.Resampling.LANCZOS)
    px, pa = pre.load(), a.load()
    out = Image.new('RGBA', size)
    po = out.load()
    for y in range(size[1]):
        for x in range(size[0]):
            al = pa[x, y]
            if al >= 118:
                po[x, y] = tuple(min(255, round(c * 255 / al)) for c in px[x, y]) + (255,)
    return out


def cells(name, cols=4, rows=2):
    sheet = Image.open(Path('ch2art') / (name + '.png')).convert('RGBA')
    cw, ch = sheet.width / cols, sheet.height / rows
    ys = [round(i * ch) for i in range(rows + 1)]
    # In the 1774 x 887 masters the cop's shoes run six pixels over the
    # midline and the gull's trailing wing reaches left into the next cell.
    if name == 'rentacop' and sheet.size == (1774, 887):
        ys[1] = 450
    for row in range(rows):
        xs = [round(i * cw) for i in range(cols + 1)]
        if name == 'gull' and row == 1 and sheet.size == (1774, 887):
            xs[2] = 815
        for col in range(cols):
            cell = sheet.crop((xs[col], ys[row], xs[col + 1], ys[row + 1]))
            yield cell, (col + 0.5) * cw - xs[col], cw


def bounds(im):
    box = im.getchannel('A').point(lambda v: 255 if v >= 118 else 0).getbbox()
    if not box:
        raise ValueError("Empty cell in sprite sheet")
    return box


def enemy(name, prefix, px):
    cols, rows = (2, 1) if name == 'chopper' else (4, 2)
    for letter, (cell, cx, cw) in zip('ABCDEFGH', cells(name, cols, rows)):
        l, t, r, b = bounds(cell)
        half = round(max(cx - l, r - cx)) + 1
        crop = cell.crop((round(cx) - half, t, round(cx) + half, b))
        size = (max(2, round(crop.width * px / cw)), max(2, round(crop.height * px / cw)))
        save(shrink(crop, size), prefix + letter + '0')


def weapon(name, prefix, px):
    # The hands run off the bottom of every cell and touch the next frame, so
    # weapon cells are cut straight on the grid.
    sheet = Image.open(Path('ch2art') / (name + '.png')).convert('RGBA')
    cw = sheet.width / 3
    s = px / cw
    for i, letter in enumerate('ABC'):
        cell = sheet.crop((round(i * cw), 0, round((i + 1) * cw), sheet.height))
        l, t, r, b = cell.getbbox()
        crop = cell.crop((0, t, cell.width, b))
        save(shrink(crop, (round(crop.width * s), round(crop.height * s))), prefix + letter + '0')


for name, prefix, px in ENEMIES:
    enemy(name, prefix, px)
    print(prefix, 'A-H written')
enemy('chopper', 'C2HC', 300)
print('C2HC A-B written')
for name, prefix, px in WEAPONS:
    weapon(name, prefix, px)
    print(prefix, 'A-C written')


# Projectiles and pickups have dedicated cells so they don't include the
# thrower's fingers or the first-person hands.
def fit(im, width):
    return shrink(im, (width, max(2, round(im.height * width / im.width))))


def spin(im, letters, prefix, width):
    for i, letter in enumerate(letters):
        save(fit(im.rotate(-90 * i, expand=True), width if i % 2 == 0 else round(width * im.height / im.width)), prefix + letter + '0')


binder, leg, ball, card, gun, lance, nail, passcard = [
    cell.crop(bounds(cell)) for cell, _, _ in cells("props")
]
spin(binder, 'ABCD', 'C2BN', 28)
save(fit(binder.resize((binder.width, binder.height // 2)), 28), 'C2BNE0')
spin(leg, 'ABCD', 'C2TL', 32)
save(fit(leg.resize((leg.width, leg.height // 2)), 30), 'C2TLE0')
save(fit(leg.resize((leg.width, leg.height // 3)), 26), 'C2TLF0')
save(fit(ball, 14), 'C2GBA0')
spin(card, 'AB', 'C2BC', 24)
save(fit(gun, 42), 'C2NPA0')
save(fit(lance, 57), 'C2LPA0')
save(fit(nail, 12), 'C2NLA0')
forklift = Image.open('ch2art/forklift.png').convert('RGBA')
save(fit(forklift.crop(bounds(forklift)), 112), 'C2FKA0')
print("Projectiles, pickups and forklift written")

# Same canvas and baseline for all eight expressions so the head stays put.
for letter, (cell, _, _) in zip('ABCDEFGH', cells("joed")):
    save(shrink(cell, (256, 256)), 'C2JD' + letter + '0')
print('C2JD A-H written')

for i, (cell, cx, cw) in enumerate(cells("dancers", 4, 3)):
    t, b = bounds(cell)[1::2]
    save(shrink(cell.crop((0, t, cell.width, b)), (164, round((b-t)*164/cw))),
         'C2D' + 'ABC'[i//4] + 'ABCD'[i%4] + '0')
print('Regional gold room cast written')

# Vehicles. Doom rotations 2, 3, 4 are mirrored for 8, 7, 6. The artists'
# atlases have variable gutters, and front and rear views have more padding.
def rotation(sheet, box, stem, index, width):
    cell = sheet.crop(box)
    sprite = cell.crop(bounds(cell))
    rot = str(index) if index in (1, 5) else str(index) + stem[-1] + str(10-index)
    save(fit(sprite, width), stem + rot)


traffic = Image.open('ch2art/parking.png').convert('RGBA')
xs = [0, 248, 589, 985, 1300, 1536]
ys = [0, 210, 424, 605, 797, 1024]
for row, stem in enumerate(('BWCRA', 'BWCRB', 'BWCRC', 'BWCRD', 'BWPNA')):
    sizes = (140, 238, 272, 226, 136) if row < 4 else (176, 300, 362, 290, 176)
    for c, width in enumerate(sizes):
        rotation(traffic, (xs[c], ys[row], xs[c+1], ys[row+1]), stem, c+1, width)

pursuit = Image.open('ch2art/chase.png').convert('RGBA')
for stem, top, sizes in [('BWLMA', 0, (156, 300, 446, 300, 160)),
                          ('BWCRE', 512, (142, 241, 286, 236, 142))]:
    for i, width in enumerate(sizes):
        row, c = divmod(i, 3)
        xs = [0, 460 if row == 0 else 540, 1022, 1536]
        box = (xs[c], top + row*256, xs[c+1], top + (row+1)*256)
        rotation(pursuit, box, stem, i+1, width)
print('Seven vehicles, all rotations written')

# Three continuous 1152 x 256 panoramas for the separate chase roads.
street = Image.open('ch2art/roadside.png').convert('RGBA')
for i, name in enumerate(('BWHSHOP', 'BWGMOTEL', 'BWTOWER')):
    crop = street.crop((0, (0,343,684)[i], street.width, (341,682,1024)[i]))
    save(shrink(crop, (1152,256)), '../textures/' + name)
print("Higgins, Golf and Office Park scenery written")

# Align the poles at the bottom of the four torch frames. Their fire
# leans in different directions, so the flame bounds are not the centre.
castle = Image.open('ch2art/castle.png').convert('RGBA')
stone = castle.crop((0, 0, 412, castle.height))
stone = stone.crop(bounds(stone))
save(shrink(stone, (38, 78)), 'MTSSA0')
for frame, (l, x, r) in enumerate([(412,590,747),(747,897,1053),(1053,1209,1419),(1419,1554,1774)]):
    torch = Image.new('RGBA', (440, 848))
    torch.paste(castle.crop((l, 0, r, 848)), (220+l-x, 0))
    save(shrink(torch, (34, 64)), 'MTTR' + 'ABCD'[frame] + '0')
print("Sword and torches written")

# Stand the guide signs on the grass so they don't interrupt the new panorama.
from busseart import highway_sign
for i, legend in enumerate([('HIGGINS RD', 'FOLLOW THE LIMO', '#17633c'),
                            ('GOLF RD', 'SCHAUMBURG', '#17633c'),
                            ('OFFICE PARK', 'GARAGE AHEAD', '#194b88')]):
    sign = highway_sign(*legend).crop((37, 36, 219, 256))
    save(shrink(sign, sign.size), 'BWSD' + 'ABC'[i] + '0')
