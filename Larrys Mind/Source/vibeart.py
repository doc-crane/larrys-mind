"""Slices the Vibe Girl sheets (vibe1-3.png) into game-ready sprites in indexed/sprites.

Each sheet is a 3 x 2 grid of 350 px cells on a flat grey backdrop. The backdrop is
flood-filled away from the cell edges so greys inside the figure (boots, tights) stay.
Every cell is scaled whole to 144 x 144, so all frames share one scale and the feet
land on the same line. Run it with `python -I vibeart.py`.

Frames (LMVG):
  vibe1  A idle   B walk  C walk   D lunge  E pain     F dead
  vibe2  G taunt  H hold  I reach  J bong   K hit      L power up
  vibe3  M idle   N walk  O walk   P lunge  Q hold     R palm blast   (powered up)
"""
from pathlib import Path
import os
from collections import deque
from PIL import Image

os.chdir(Path(__file__).parent)
BACK = (82, 81, 86)
CELL = 350


def key(cell):
    """Return the cell as RGBA with the backdrop connected to the border removed."""
    rgb = cell.convert('RGB')
    w, h = rgb.size
    px = rgb.load()
    near = lambda p: sum(abs(a - b) for a, b in zip(p, BACK)) <= 30
    clear = bytearray(w * h)
    todo = deque()
    for x in range(w):
        todo.extend(((x, 0), (x, h - 1)))
    for y in range(h):
        todo.extend(((0, y), (w - 1, y)))
    while todo:
        x, y = todo.pop()
        i = y * w + x
        if clear[i] or not near(px[x, y]):
            continue
        clear[i] = 1
        if x > 0: todo.append((x - 1, y))
        if x < w - 1: todo.append((x + 1, y))
        if y > 0: todo.append((x, y - 1))
        if y < h - 1: todo.append((x, y + 1))
    alpha = Image.frombytes('L', (w, h), bytes(0 if c else 255 for c in clear))
    out = rgb.convert('RGBA')
    out.putalpha(alpha)
    return out


def shrink(im, size=144):
    """Premultiplied resize so the removed backdrop does not bleed grey into the edges."""
    r, g, b, a = im.split()
    pre = Image.merge('RGB', [Image.composite(c, Image.new('L', im.size, 0), a) for c in (r, g, b)])
    pre = pre.resize((size, size), Image.Resampling.LANCZOS)
    a = a.resize((size, size), Image.Resampling.LANCZOS)
    px, pa = pre.load(), a.load()
    out = Image.new('RGBA', (size, size))
    po = out.load()
    for y in range(size):
        for x in range(size):
            al = pa[x, y]
            if al >= 118:
                po[x, y] = tuple(min(255, round(c * 255 / al)) for c in px[x, y]) + (255,)
    return out


def save(im, name):
    # Same result as Compact.ps1: up to 255 colours plus one transparent index.
    solid = Image.new('RGB', im.size, (0, 0, 0))
    solid.paste(im, mask=im.getchannel('A'))
    pal = solid.quantize(255, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    data = bytearray(pal.tobytes())
    mask = im.getchannel('A').tobytes()
    for i, m in enumerate(mask):
        if not m:
            data[i] = 255
    out = Image.frombytes('P', im.size, bytes(data))
    palette = pal.getpalette()[:765] + [0, 255, 255]
    out.putpalette(palette)
    out.save(Path('indexed/sprites') / (name + '.png'), transparency=255)


letters = iter('ABCDEFGHIJKLMNOPQR')
for sheet in ('vibe1.png', 'vibe2.png', 'vibe3.png'):
    src = Image.open(sheet)
    for row in range(2):
        for col in range(3):
            cell = src.crop((col * CELL, row * CELL, (col + 1) * CELL, (row + 1) * CELL))
            save(shrink(key(cell)), 'LMVG' + next(letters) + '0')
print('LMVG A-R written')
