"""Slices the Chapter 2 sprite sheets in ch2art/ into game-ready sprites in indexed/sprites.

The sheets were made with ChatGPT image generation from the Chapter 2 section of
prompts.txt and already have transparent backgrounds. Enemy sheets are 4 x 2 grids
of square cells (frames A-H, the same order as the Chapter 1 enemies), the chopper
is 2 x 1 and the weapon sheets are 3 x 1.

Pieces are grouped by connected shape, so a binder or a tipped cart that pokes
across a cell border stays with its own frame. Every frame of a sheet uses the
same scale; enemy frames are anchored on the cell centre and the lowest opaque
row (build.py puts the grAb anchor at the bottom), weapon frames are cut on the grid and keep their whole
cell width so the hands do not jump between frames. Colours are reduced the same
way as vibeart.py. Run it with `python -I c2art.py`.
"""
from pathlib import Path
import os
from collections import deque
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


def frames(sheet, cols, rows):
    """Split a sheet into per-cell RGBA layers, assigning each connected shape to
    the cell that holds its centre."""
    w, h = sheet.size
    cw, ch = w / cols, h / rows
    alpha = sheet.getchannel('A').point(lambda v: 255 if v >= 64 else 0)
    # Label shapes on a quarter-size mask (fast enough in pure Python).
    q = 4
    sw, sh = w // q, h // q
    small = alpha.resize((sw, sh), Image.Resampling.BOX).load()
    label = [0] * (sw * sh)
    cells = {}
    n = 0
    for sy in range(sh):
        for sx in range(sw):
            if small[sx, sy] < 40 or label[sy * sw + sx]:
                continue
            n += 1
            todo = deque([(sx, sy)])
            label[sy * sw + sx] = n
            tx = ty = cnt = 0
            while todo:
                x, y = todo.pop()
                tx += x; ty += y; cnt += 1
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if 0 <= nx < sw and 0 <= ny < sh and not label[ny * sw + nx] and small[nx, ny] >= 40:
                        label[ny * sw + nx] = n
                        todo.append((nx, ny))
            col = min(cols - 1, int(tx / cnt * q / cw))
            row = min(rows - 1, int(ty / cnt * q / ch))
            cells[n] = row * cols + col
    # Build a full-size mask per cell from the labels.
    masks = [Image.new('L', (sw, sh), 0) for _ in range(cols * rows)]
    mp = [m.load() for m in masks]
    for sy in range(sh):
        for sx in range(sw):
            lab = label[sy * sw + sx]
            if lab:
                mp[cells[lab]][sx, sy] = 255
    out = []
    for i, m in enumerate(masks):
        # Grow the coarse mask a little so anti-aliased edges are kept, then
        # cut with the sheet's own alpha.
        big = m.resize((w, h), Image.Resampling.NEAREST)
        from PIL import ImageFilter
        big = big.filter(ImageFilter.MaxFilter(9))
        layer = sheet.copy()
        a = Image.composite(sheet.getchannel('A'), Image.new('L', (w, h), 0), big)
        layer.putalpha(a)
        out.append((layer, ((i % cols) + 0.5) * cw))
    return out, cw


def enemy(name, prefix, px):
    sheet = Image.open(Path('ch2art') / (name + '.png')).convert('RGBA')
    cols, rows = (2, 1) if name == 'chopper' else (4, 2)
    layers, cw = frames(sheet, cols, rows)
    s = px / cw
    for letter, (layer, cx) in zip('ABCDEFGH', layers):
        l, t, r, b = layer.getbbox()
        half = max(cx - l, r - cx)
        crop = layer.crop((round(cx - half), t, round(cx + half), b))
        size = (max(2, round(crop.width * s)), max(2, round(crop.height * s)))
        save(shrink(crop, size), prefix + letter + '0')
    return s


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


# Projectiles are cut out of the attack frames (frame E) so they match the thrower.
from PIL import ImageDraw


def cutout(sheet, box, shape):
    """Crop box from a sheet, keeping only the pixels inside a polygon or circle
    given in crop coordinates."""
    im = Image.open(Path('ch2art') / (sheet + '.png')).convert('RGBA').crop(box)
    mask = Image.new('L', im.size, 0)
    d = ImageDraw.Draw(mask)
    if len(shape) == 3:
        x, y, r = shape
        d.ellipse((x - r, y - r, x + r, y + r), fill=255)
    else:
        d.polygon(shape, fill=255)
    im.putalpha(Image.composite(im.getchannel('A'), mask, mask))
    return im.crop(im.getbbox())


def fit(im, width):
    return shrink(im, (width, max(2, round(im.height * width / im.width))))


def spin(im, letters, prefix, width):
    for i, letter in enumerate(letters):
        save(fit(im.rotate(-90 * i, expand=True), width if i % 2 == 0 else round(width * im.height / im.width)), prefix + letter + '0')


binder = cutout('districtmgr', (5, 650, 110, 780), [(0, 40), (95, 5), (105, 5), (105, 80), (20, 110), (0, 100)])
spin(binder, 'ABCD', 'C2BN', 28)
save(fit(binder.resize((binder.width, binder.height // 2)), 28), 'C2BNE0')
leg = cutout('wench', (25, 610, 230, 830), [(5, 175), (30, 200), (85, 190), (120, 150), (175, 95), (190, 50), (175, 15), (140, 15), (60, 70), (25, 130)])
spin(leg, 'ABCD', 'C2TL', 32)
save(fit(leg.resize((leg.width, leg.height // 2)), 30), 'C2TLE0')
save(fit(leg.resize((leg.width, leg.height // 3)), 26), 'C2TLF0')
save(fit(cutout('regional', (60, 740, 140, 830), (37, 62, 33)), 14), 'C2GBA0')
card = cutout('lanyard', (20, 568, 85, 612), [(0, 0), (65, 0), (65, 44), (0, 44)])
save(fit(card, 24), 'C2BCA0')
save(fit(card.rotate(90, expand=True), 10), 'C2BCB0')
print('C2BN, C2TL, C2GB, C2BC written')


# Placeholder for Joe D's wall until Jeff's art arrives: dark carved stone,
# 512 x 256, with the 128 x 128 black mouth hole at the bottom centre that
# MAP10's recess lines up with (x 192-320, the bottom 128 rows).
import random
rng = random.Random(10)
wall = Image.new('RGB', (512, 256))
wp = wall.load()
for y in range(256):
    for x in range(512):
        v = 70 + (x * 7 + y * 13) % 9 + rng.randint(-10, 10) - (12 if (x // 64 + y // 32) % 2 else 0)
        wp[x, y] = (v + 30, v, v - 10)
d = ImageDraw.Draw(wall)
d.rectangle((192, 128, 319, 255), fill=(0, 0, 0))
d.rectangle((186, 122, 325, 127), fill=(40, 22, 18))
save(wall.convert('RGBA'), '../textures/JDFACE')
print('JDFACE placeholder written')
