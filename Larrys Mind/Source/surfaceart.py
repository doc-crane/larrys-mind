"""Repaints the MAP03 and MAP04 surfaces so they match MAP01 and MAP02.

The Arizona and Elk Grove maps use dense, hand-shaded 1994-style materials:
deep shadows, lit edges, grime and about 255 colours per texture. The mall and
Rotary Fest art from mallart.py and midwayart.py was flat colour fills. This
script runs after those two and overwrites the same texture names at the same
sizes, so every wall, floor and sign keeps its alignment in the maps.

It does three things:
  * paints each plain material (tile, carpet, wood, brass, grass, dirt ...) from
    a lit height map, the way the MAP01/MAP02 atlases are shaded,
  * redraws the text signs in the MAP01/MAP02 sign style: black band, dashed
    accent rails and condensed Impact lettering, with key doors on the same
    riveted panel as RMLIFT and ILBLUE,
  * gives the storefronts, booths and banners the same light, grit and wear.

Run it from anywhere with: python -I surfaceart.py   (needs NumPy and Pillow)
It uses Impact when Windows has it, otherwise the bundled Anton (OFL).
"""
from pathlib import Path
import os
import zlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from PIL.PngImagePlugin import PngInfo

HERE = Path(__file__).resolve().parent
OUT = HERE / 'indexed' / 'textures'
SEED = 1998
MARK = 'Larrys Mind surfaceart.py'


# ---------------------------------------------------------------- toolkit
def rgb(h):
    h = h.lstrip('#')
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)


def noise(w, h, cells, seed, octaves=4, persist=.55):
    """Tileable fractal value noise in 0..1. cells is the coarsest grid size."""
    r = np.random.default_rng(seed)
    total = np.zeros((h, w))
    amp, norm = 1.0, 0.0
    cx, cy = cells if isinstance(cells, tuple) else (cells, cells)
    for _ in range(octaves):
        g = r.random((cy, cx))
        ys = np.arange(h) * cy / h
        xs = np.arange(w) * cx / w
        y0 = np.floor(ys).astype(int)
        x0 = np.floor(xs).astype(int)
        fy = ys - y0
        fx = xs - x0
        fy = fy * fy * (3 - 2 * fy)
        fx = fx * fx * (3 - 2 * fx)
        y1 = (y0 + 1) % cy
        x1 = (x0 + 1) % cx
        a = g[y0][:, x0]
        b = g[y0][:, x1]
        c = g[y1][:, x0]
        d = g[y1][:, x1]
        top = a + (b - a) * fx
        bot = c + (d - c) * fx
        total += amp * (top + (bot - top) * fy[:, None])
        norm += amp
        amp *= persist
        cx, cy = cx * 2, cy * 2
    return total / norm


def grain(w, h, seed):
    return np.random.default_rng(seed).random((h, w))


def stretch(a, lo=0.0, hi=1.0):
    mn, mx = a.min(), a.max()
    return lo + (a - mn) / max(1e-6, mx - mn) * (hi - lo)


def ramp(t, stops):
    """Map 0..1 values onto a list of hex colours."""
    cols = np.array([rgb(s) for s in stops])
    t = np.clip(t, 0, 1) * (len(stops) - 1)
    i = np.clip(np.floor(t).astype(int), 0, len(stops) - 2)
    f = (t - i)[..., None]
    return cols[i] * (1 - f) + cols[i + 1] * f


def light(height, strength=1.0, wrap=True):
    """Lambert-style factor around 1 with the sun at the upper left, as in the
    MAP01 and MAP02 atlases."""
    if wrap:
        dx = np.roll(height, -1, 1) - np.roll(height, 1, 1)
        dy = np.roll(height, -1, 0) - np.roll(height, 1, 0)
    else:
        dx = np.gradient(height, axis=1) * 2
        dy = np.gradient(height, axis=0) * 2
    return 1 + strength * (-dx - dy) * .5


def blur(a, radius):
    im = Image.fromarray(np.uint8(np.clip(stretch(a) * 255, 0, 255)))
    lo, hi = a.min(), a.max()
    out = np.asarray(im.filter(ImageFilter.GaussianBlur(radius)), float) / 255
    return lo + out * (hi - lo)


def edge_distance(w, h, tw, th, stagger=0, ox=0, oy=0):
    """Distance in pixels to the nearest seam of a running-bond or square grid,
    plus a per-tile id for colour variation."""
    y = (np.arange(h)[:, None] + oy) % (h * 4)
    x = np.arange(w)[None, :] + ox
    row = y // th
    xx = (x + (row % 2) * stagger) % w
    col = xx // tw
    fx = xx % tw
    fy = y % th
    d = np.minimum(np.minimum(fx, tw - 1 - fx), np.minimum(fy, th - 1 - fy))
    tid = (row * 131 + col * 17) % 997
    return d.astype(float), tid


def bevel(dist, width):
    return np.clip(dist / max(1, width), 0, 1)


def tid_jitter(tid, seed, spread):
    r = np.random.default_rng(seed).random(997)
    return (r[tid] - .5) * spread


def compose(base, shade=None, ao=None):
    out = base.copy()
    if shade is not None:
        out = out * shade[..., None]
    if ao is not None:
        out = out * ao[..., None]
    return np.clip(out, 0, 255)


def save(name, arr, alpha=None):
    """255 colour palette PNG, like the MAP01 and MAP02 textures. A boolean
    alpha keeps holes in masked mid textures."""
    im = Image.fromarray(np.uint8(np.clip(np.round(arr), 0, 255)), 'RGB')
    if alpha is None:
        p = im.quantize(255, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    else:
        p = im.quantize(254, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
        pal = p.getpalette()[:254 * 3]
        pal += [0] * (254 * 3 - len(pal)) + [0, 255, 255]
        p.putpalette(pal)
        p.paste(254, mask=Image.fromarray(np.uint8(~alpha) * 255))
        p.info['transparency'] = 254
    meta = PngInfo()
    meta.add_text('Software', MARK)
    p.save(OUT / (name + '.png'), pnginfo=meta)


def done(name):
    """True once this script has already worn a picture texture, so running it
    twice does not stack the grime. mallart.py and midwayart.py reset it."""
    return Image.open(OUT / (name + '.png')).info.get('Software') == MARK


def load(name):
    im = Image.open(OUT / (name + '.png'))
    alpha = None
    if 'transparency' in im.info:
        alpha = np.asarray(im.convert('RGBA'))[..., 3] > 0
    return np.asarray(im.convert('RGB'), float), alpha


def font(size):
    for f in ['C:/Windows/Fonts/impact.ttf', str(HERE / 'fonts' / 'Anton-Regular.ttf')]:
        if os.path.exists(f):
            return ImageFont.truetype(f, size)
    raise SystemExit('Needs Impact or fonts/Anton-Regular.ttf')


def fit(text, size, width):
    while size > 7 and font(size).getlength(text) > width:
        size -= 1
    return font(size)


def dither_tex(arr, seed, amount=10):
    """Fine pixel grit so flat areas break up like hand-pixelled art."""
    h, w = arr.shape[:2]
    g = (grain(w, h, seed) - .5) * amount
    return np.clip(arr + g[..., None], 0, 255)


def grime(w, h, seed, amount=.28, cells=4, bottom=.0):
    n = noise(w, h, cells, seed, 5, .6)
    n = np.clip((n - .45) * 2.2, 0, 1)
    if bottom:
        n = np.clip(n + bottom * (np.arange(h)[:, None] / h) ** 2, 0, 1)
    return 1 - amount * n


# ------------------------------------------------- shared metal sign panel
def pipe_panel(w, h):
    """The riveted steel used behind every MAP01/MAP02 key sign (RMPIPE)."""
    src = Image.open(OUT / 'RMPIPE.png').convert('RGB')
    if (w, h) == src.size:
        return np.asarray(src, float)
    tiled = Image.new('RGB', (w, h))
    for y in range(0, h, src.height):
        for x in range(0, w, src.width):
            tiled.paste(src, (x, y))
    return np.asarray(tiled, float)


def dashed_sign(base, label, accent, size, y, band, rails='both'):
    """Same layout as Add-Sign in Art.ps1: black band and four dashed rails."""
    im = Image.fromarray(np.uint8(base))
    d = ImageDraw.Draw(im)
    w, h = im.size
    d.rectangle((0, y - 6, w - 1, y + band + 5), fill='black')
    rows = [y - 5, y + band + 2]
    if rails == 'both':
        rows = [0, y - 5, y + band + 2, h - 4]
    for j in rows:
        for i in range(0, w, 8):
            d.rectangle((i, j, i + 5, j + 2), fill=accent)
    f = fit(label, size, w - 12)
    # Hard single-bit lettering, like SingleBitPerPixelGridFit in Art.ps1.
    mask = Image.new('L', (w, h), 0)
    ImageDraw.Draw(mask).text((w / 2, y + band / 2), label, font=f, fill=255, anchor='mm')
    mask = mask.point(lambda v: 255 if v > 110 else 0)
    im.paste(Image.new('RGB', (w, h), accent), mask=mask)
    return np.asarray(im, float)


def detailed_sign(name, w, h, lines, face, rim, carnival=False):
    """A real mounted sign, not a black rectangle: worn enamel, lit bevels,
    raised lettering, visible screws and (for the midway) incandescent bulbs.
    Native texture dimensions and the original wayfinding colors are preserved."""
    seed = zlib.crc32(name.encode())
    yy, xx = np.mgrid[:h, :w]
    coarse = noise(w, h, (max(3, w // 35), 4), seed, 4)
    fine = grain(w, h, seed + 9)
    base = rgb(face)[None, None, :] * (1.08 - .38 * yy[..., None] / h)
    base = np.clip(base + (coarse[..., None] - .5) * 21 + (fine[..., None] - .5) * 10, 0, 255)
    im = Image.fromarray(np.uint8(base), 'RGB')
    d = ImageDraw.Draw(im)
    trim = rgb(rim)
    def shade(c, v):
        return tuple(np.uint8(np.clip(c*v,0,255)))
    border = max(2, min(5, h//14))
    d.rectangle((0,0,w-1,h-1), outline=shade(trim,.38), width=border)
    d.line((1,1,w-2,1),fill=shade(trim,1.28),width=1)
    d.line((1,1,1,h-2),fill=shade(trim,.94),width=1)
    d.line((0,h-2,w-1,h-2),fill=shade(trim,.22),width=2)
    d.line((border+1,border+1,w-border-2,border+1),fill=shade(trim,.72))
    d.line((border+1,h-border-2,w-border-2,h-border-2),fill=shade(trim,.85))
    for x in (border+4,w-border-5):
        for y in (border+4,h-border-5):
            d.ellipse((x-2,y-2,x+2,y+2),fill=shade(trim,.38))
            d.point((x-1,y-1),fill=shade(trim,1.22))
            d.line((x-1,y,x+1,y),fill=shade(trim,.16))
    if carnival and w>180:
        for x in range(15,w-10,14):
            for y in (8,h-9):
                d.ellipse((x-3,y-3,x+3,y+3),fill=shade(trim,.55))
                d.ellipse((x-1,y-1,x+1,y+1),fill='#ffdf9e')
                d.point((x-1,y-1),fill='#fff8d6')
    else:
        for x in range(14,w-10,12):
            d.line((x,border+2,x+5,border+2),fill=shade(trim,.85))
            d.line((x,h-border-3,x+5,h-border-3),fill=shade(trim,.60))
    for label,accent,size,cy,max_width in lines:
        f=fit(label,size,max_width)
        mask=Image.new('L',(w,h),0)
        ImageDraw.Draw(mask).text((w/2,cy),label,font=f,fill=255,anchor='mm')
        mask=mask.point(lambda v:255 if v>110 else 0)
        shadow=Image.new('L',(w,h),0);shadow.paste(mask,(2,3))
        im.paste('#07070b',(0,0,w,h),shadow)
        edge=Image.new('L',(w,h),0);edge.paste(mask,(0,1))
        im.paste(shade(rgb(accent),.48),(0,0,w,h),edge)
        fill = np.empty((h,w,3),dtype=np.uint8)
        strength=np.clip(1.10-.25*(yy-cy+size/2)/max(1,size)+(fine-.5)*.055,.72,1.12)
        fill[:]=np.uint8(np.clip(rgb(accent)*strength[...,None],0,255))
        im.paste(Image.fromarray(fill),mask=mask)
    save(name,np.asarray(im,float))


def band_sign(name, w, h, label, accent, size):
    face = {'RFGHOST':'#221d32','RFBEER':'#3e1f19','WFKB':'#27263e',
            'WFEB':'#172d43','WFLORD':'#292720'}.get(name,'#252733')
    rim = {'RFGHOST':'#658850','RFBEER':'#ae7e40','WFKB':'#b68c49',
           'WFEB':'#547a91','WFLORD':'#b4a064'}.get(name,'#78727a')
    detailed_sign(name,w,h,[(label,accent,min(size,h-16),h/2,w-24)],
                  face,rim,carnival=name=='RFGHOST')


def key_sign(name, label, accent, size, w=128, h=128):
    save(name, dashed_sign(pipe_panel(w, h), label, accent, size, 48, 34))


# ------------------------------------------------------- floor materials
def floor_tiles(name, stops, grout, size=32, seed=0, diamond=None, marble=.6, gloss=.1, ao=.12, w=64, h=64, bev=1.5):
    dist, tid = edge_distance(w, h, size, size)
    body = bevel(dist, bev)
    n = noise(w, h, 4, seed, 5)
    vein = np.abs(noise(w, h, 3, seed + 1, 4) - .5)
    vein = np.clip(1 - vein * 9, 0, 1) ** 2
    t = .55 + (n - .5) * marble + tid_jitter(tid, seed, .18) - vein * .25 * marble
    col = ramp(t, stops)
    fine = grain(w, h, seed + 2)
    hgt = body * .7 + n * .35 + fine * .12
    sh = light(hgt, .9)
    col = col * sh[..., None]
    g = rgb(grout)
    gm = (dist < 1)[..., None]
    col = np.where(gm, (g * .6 + ramp(np.full((h, w), .3), stops) * .4) * (.8 + .3 * n[..., None]), col)
    # soft occlusion next to the seams and a sheen across each tile
    occ = 1 - ao * np.exp(-dist / 1.5)
    sheen = 1 + gloss * np.clip(1 - np.abs(((np.arange(w)[None, :] + np.arange(h)[:, None]) % size) / size - .35) * 5, 0, 1)
    col = col * (occ * sheen)[..., None]
    if diamond:
        x = np.arange(w)[None, :] % size
        y = np.arange(h)[:, None] % size
        dx = np.minimum(x, size - x)
        dy = np.minimum(y, size - y)
        dd = dx + dy
        inside = dd <= 5
        dcol = ramp(.4 + n * .5, diamond)
        dsh = light(np.clip(5 - dd, 0, 2) * 1.0, .9)
        col = np.where(inside[..., None], dcol * dsh[..., None], col)
        col = np.where((dd == 6)[..., None], g * .7, col)
    # scuffs and chipped corners from foot traffic
    scuff = noise(w, h, 8, seed + 9, 3)
    col = col * (1 - .18 * np.clip((scuff - .62) * 6, 0, 1))[..., None]
    col = col * grime(w, h, seed + 7, .22)[..., None]
    save(name, dither_tex(col, seed, 14))


def carpet(name, stops, seed, pattern=None, w=64, h=64):
    fine = grain(w, h, seed)
    weave = ((np.arange(w)[None, :] + np.arange(h)[:, None]) % 2) * .08
    n = noise(w, h, 4, seed, 5)
    t = .45 + (n - .5) * .5 + (fine - .5) * .35 + weave
    if pattern is not None:
        t = t + pattern
    col = ramp(t, stops)
    col = col * light(blur(fine, .6) + n, .6)[..., None]
    col = col * grime(w, h, seed + 3, .3)[..., None]
    save(name, col)


def speckle_floor(name, stops, flecks, seed, size=32, w=64, h=64):
    dist, tid = edge_distance(w, h, size, size)
    n = noise(w, h, 4, seed, 5)
    t = .5 + (n - .5) * .45 + tid_jitter(tid, seed, .12)
    col = ramp(t, stops)
    r = np.random.default_rng(seed)
    f = r.random((h, w))
    for i, c in enumerate(flecks):
        m = (f > 1 - .012 * (i + 1)) & (f <= 1 - .012 * i)
        col = np.where(m[..., None], rgb(c) * (.8 + .3 * n[..., None]), col)
    col = col * light(bevel(dist, 1.5) + n * .2, 1.0)[..., None]
    col = col * (1 - .35 * np.exp(-dist / 1.6))[..., None]
    col = col * grime(w, h, seed + 2, .25)[..., None]
    save(name, dither_tex(col, seed, 6))


# --------------------------------------------------------- wall materials
def planks(name, stops, seed, width=16, w=64, h=64, horizontal=False, trim=None, ring=1.0):
    W_, H_ = (h, w) if horizontal else (w, h)
    x = np.arange(W_)[None, :].repeat(H_, 0).astype(float)
    y = np.arange(H_)[:, None].repeat(W_, 1).astype(float)
    pid = (x // width).astype(int)
    off = np.random.default_rng(seed).random(64)[pid] * 40
    fx = x % width
    gr = noise(W_, H_, (2, 1), seed, 3)
    grain_lines = np.sin((x + gr * 9 + off) * 1.7) * .5 + .5
    streak = noise(W_, H_, (16, 2), seed + 5, 4)
    t = .5 + (streak - .5) * .7 + (grain_lines - .5) * .22 * ring + tid_jitter(pid % 997, seed, .25)
    d = np.minimum(fx, width - 1 - fx)
    hgt = bevel(d, 1.5) + streak * .2
    col = ramp(t, stops) * light(hgt, .9)[..., None]
    col = col * (1 - .45 * (d < 1))[..., None]
    # board ends
    ends = (np.abs(((y + off * 3) % H_) - H_ / 2) < .6) & (pid % 2 == 1)
    col = col * (1 - .4 * ends)[..., None]
    if horizontal:
        col = col.transpose(1, 0, 2)
    col = col * grime(w, h, seed + 9, .25, bottom=.25)[..., None]
    if trim:
        col = brass_trim(col, 0, trim)
    save(name, dither_tex(col, seed, 7))


def brass_trim(col, y, stops, height=7):
    w = col.shape[1]
    prof = np.array([.1, .35, .95, .75, .55, .3, .05])[:height]
    n = noise(w, height, (8, 1), 3, 3)
    band = ramp(prof[:, None] * .9 + n * .15, stops)
    col = col.copy()
    col[y:y + height] = band
    return col


BRASS = ['2a1710', '5c3418', '9a6127', 'd29a45', 'f6d48a', 'fff3c9']
GOLD = ['241408', '5a3610', '966618', 'cc9c38', 'f2cc70', 'fff4cc']
STEEL = ['0b0f16', '1d2632', '34404f', '56636f', '8d98a0', 'd0d6d4']


def metal_panels(name, stops, seed, pw=32, ph=64, w=64, h=64, brushed=True, trim=None, rivets=True, base_t=.5, grimy=.25):
    dist, tid = edge_distance(w, h, pw, ph)
    n = noise(w, h, 4, seed, 5)
    br = noise(w, h, (1, 32), seed + 1, 3) if brushed else n
    vgrad = np.arange(h)[:, None] / h
    t = base_t + (br - .5) * .35 + (n - .5) * .2 + tid_jitter(tid, seed, .1) + (.18 - vgrad * .36)
    hgt = bevel(dist, 2.5)
    col = ramp(t, stops) * light(hgt * 1.3, 1.0)[..., None]
    col = col * (1 - .55 * (dist < 1))[..., None]
    if rivets:
        x = np.arange(w)[None, :] % pw
        y = np.arange(h)[:, None] % ph
        for cx in (4, pw - 5):
            for cy in (4, ph - 5):
                rr = (x - cx) ** 2 + (y - cy) ** 2
                m = rr <= 2.5
                hl = (x - cx) + (y - cy) < 0
                col = np.where((m & hl)[..., None], ramp(np.full((h, w), .95), stops), col)
                col = np.where((m & ~hl)[..., None], ramp(np.full((h, w), .2), stops), col)
    col = col * grime(w, h, seed + 4, grimy, bottom=.2)[..., None]
    if trim:
        col = brass_trim(col, 0, trim)
    save(name, dither_tex(col, seed, 6))


def leaves(name, seed, w=64, h=64, stops=('06100a', '0f2612', '1e421c', '346228', '5a8636', '9ab35a')):
    r = np.random.default_rng(seed)
    hgt = np.zeros((h, w))
    shade_t = np.zeros((h, w))
    yy, xx = np.mgrid[0:h, 0:w]
    for _ in range(260):
        cx, cy = r.random() * w, r.random() * h
        a = r.random() * np.pi
        L, Wd = 4 + r.random() * 4, 1.6 + r.random() * 1.4
        dx = (xx - cx + w / 2) % w - w / 2
        dy = (yy - cy + h / 2) % h - h / 2
        u = dx * np.cos(a) + dy * np.sin(a)
        v = -dx * np.sin(a) + dy * np.cos(a)
        e = (u / L) ** 2 + (v / Wd) ** 2
        m = e < 1
        z = r.random()
        upd = m & (z > hgt)
        hgt = np.where(upd, z + (1 - e) * .15, hgt)
        shade_t = np.where(upd, .35 + .5 * z + (1 - e) * .2 - (u / L) * .15, shade_t)
    col = ramp(shade_t, list(stops)) * light(hgt * 2.2, .5)[..., None]
    col = np.where((hgt == 0)[..., None], rgb('07120a'), col)
    save(name, dither_tex(col, seed, 6))


def water(name, seed, w=64, h=64):
    x = np.arange(w)[None, :]
    n = noise(w, h, (8, 1), seed, 4)
    s = noise(w, h, (16, 2), seed + 1, 3)
    t = .35 + n * .45 + s * .2
    col = ramp(t, ['061a26', '0c3648', '176478', '3c9cb0', '9adce6', 'f0ffff'])
    foam = (grain(w, h, seed) > .93) & (n > .55)
    col = np.where(foam[..., None], rgb('e8ffff'), col)
    col = col * (1 - .25 * (x % 32 < 1))[..., None]
    save(name, dither_tex(col, seed, 5))


def steps(name, seed, w=64, h=64):
    x = np.arange(w)[None, :].repeat(h, 0)
    groove = (x % 4)
    prof = np.array([.15, .55, .85, .45])[groove]
    n = noise(w, h, 4, seed, 4)
    col = ramp(prof * .8 + n * .2, STEEL)
    col[0:2] = ramp(np.array([[.9], [.6]]) + 0 * n[:2], GOLD)
    col[2] = col[2] * .5
    col = col * grime(w, h, seed + 1, .3, bottom=.3)[..., None]
    save(name, dither_tex(col, seed, 5))


def riser(name, seed, w=64, h=64):
    n = noise(w, h, (8, 2), seed, 4)
    vg = np.arange(h)[:, None] / h
    col = ramp(.25 + vg * .4 + (n - .5) * .25, STEEL)
    dist, _ = edge_distance(w, h, 32, 64)
    col = col * light(bevel(dist, 2), .8)[..., None] * (1 - .5 * (dist < 1))[..., None]
    col[0:2] = ramp(np.array([[.95], [.55]]) + 0 * n[:2], GOLD)
    save(name, dither_tex(col, seed, 5))


def rail(name, seed, w=64, h=64):
    """Dark smoked glass balustrade with a polished cap."""
    n = noise(w, h, 4, seed, 4)
    x = np.arange(w)[None, :]
    y = np.arange(h)[:, None]
    t = .22 + (n - .5) * .15 + .12 * np.clip(1 - np.abs((x + y * .7) % 48 - 14) / 5, 0, 1)
    col = ramp(t, ['05080d', '101a26', '1d2e40', '3b5670', '8fb2c8', 'e8f6ff'])
    post = (x % 32 < 3)
    col = np.where(post[..., None], ramp(.3 + (x % 32 == 1) * .4 + 0 * y, STEEL), col)
    col = brass_trim(col, 0, GOLD, 4)
    col = col * grime(w, h, seed, .2, bottom=.3)[..., None]
    save(name, dither_tex(col, seed, 5))


def tufted(name, seed, stops, w=64, h=64, cell=12):
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    u = (xx + yy) % cell - cell / 2
    v = (xx - yy) % cell - cell / 2
    hgt = 1 - (np.abs(u) + np.abs(v)) / cell
    hgt = np.clip(hgt, 0, 1) ** .6
    n = noise(w, h, 4, seed, 4)
    col = ramp(.2 + hgt * .55 + (n - .5) * .2, stops) * light(hgt * 2, .7)[..., None]
    btn = (np.abs(u) + np.abs(v)) >= cell - 1.2
    col = np.where(btn[..., None], rgb('f0c070'), col)
    col = brass_trim(col, 0, BRASS)
    col = col * grime(w, h, seed + 2, .25)[..., None]
    save(name, dither_tex(col, seed, 5))


def stucco(name, seed, stops, w=64, h=64, trim=None, seams=True):
    n = noise(w, h, 4, seed, 6, .65)
    fine = grain(w, h, seed)
    hgt = n * 2 + fine * .5
    col = ramp(.35 + (n - .5) * .6 + (fine - .5) * .2, stops) * light(hgt, .9)[..., None]
    if seams:
        dist, _ = edge_distance(w, h, 32, 64)
        col = col * (1 - .4 * (dist < 1))[..., None]
    col = col * grime(w, h, seed + 1, .3, bottom=.3)[..., None]
    if trim:
        col = brass_trim(col, 0, trim)
    save(name, dither_tex(col, seed, 6))


def acoustic(name, seed, w=64, h=64):
    dist, tid = edge_distance(w, h, 32, 32)
    fine = grain(w, h, seed)
    n = noise(w, h, 4, seed, 4)
    t = .62 + (n - .5) * .25 + (fine > .8) * -.18 + tid_jitter(tid, seed, .08)
    col = ramp(t, ['3a3128', '7d6c58', 'b8a68a', 'ddd0b4', 'f4ead2'])
    col = col * (1 - .3 * np.exp(-dist / 2))[..., None]
    grid = dist < 1
    col = np.where(grid[..., None], ramp(.55 + 0 * n, STEEL), col)
    # recessed downlight in each tile
    yy, xx = np.mgrid[0:h, 0:w]
    r2 = ((xx % 32) - 15.5) ** 2 + ((yy % 32) - 15.5) ** 2
    glow = np.exp(-r2 / 40)
    col = col + glow[..., None] * rgb('ffe4a8') * .35
    col = np.where((r2 < 20)[..., None], ramp(np.full((h, w), .85), ['3a2a1a', 'a07040', 'ffe8b8', 'fffdf2']), col)
    col = np.where(((r2 >= 20) & (r2 < 27))[..., None], ramp(np.full((h, w), .5), STEEL), col)
    col = col * grime(w, h, seed + 1, .2)[..., None]
    save(name, dither_tex(col, seed, 5))


def skylight(name, seed, w=64, h=64):
    dist, tid = edge_distance(w, h, 32, 32)
    yy, xx = np.mgrid[0:h, 0:w]
    n = noise(w, h, 3, seed, 4)
    sky = ramp(.25 + (yy % 32) / 32 * .4 + (n - .5) * .3, ['0e2440', '1e4a72', '4a82aa', '8ab8cc', 'd8ecec'])
    streak = np.clip(1 - np.abs(((xx % 32) - (yy % 32))) / 2.5, 0, 1)
    sky = sky + streak[..., None] * 40
    dirt = np.clip(1 - dist / 6, 0, 1) * (n > .45)
    sky = sky * (1 - .3 * dirt)[..., None]
    frame = dist < 2
    fcol = ramp(.35 + (dist == 0) * -.2 + (dist == 1) * .3 + 0 * n, STEEL)
    col = np.where(frame[..., None], fcol, sky)
    save(name, dither_tex(col, seed, 4))


# ---------------------------------------------------- outdoor materials
def turf(name, seed, stops, w=64, h=64, clover=.0, blades=900):
    """Grass blades over dark soil, the way ILGRASS is drawn."""
    r = np.random.default_rng(seed)
    n = noise(w, h, 4, seed, 5)
    hgt = n * .3
    t = .18 + n * .25
    col = ramp(t, stops)
    im = Image.fromarray(np.uint8(col))
    d = ImageDraw.Draw(im)
    for _ in range(blades):
        x, y = r.random() * w, r.random() * h
        L = 2 + r.random() * 4
        a = -np.pi / 2 + (r.random() - .5) * 1.2
        tt = .35 + r.random() * .6 * (.6 + .4 * n[int(y) % h, int(x) % w])
        c = tuple(int(v) for v in ramp(np.array(tt), stops))
        for ox in (-w, 0, w):
            for oy in (-h, 0, h):
                d.line((x + ox, y + oy, x + ox + np.cos(a) * L, y + oy + np.sin(a) * L), fill=c)
    col = np.asarray(im, float)
    col = col * grime(w, h, seed + 3, .3)[..., None]
    save(name, dither_tex(col, seed, 5))


def mowed(name):
    """The ballfield stripes: the Elk Grove lawn (ILGRASS) freshly mowed, so
    it reads lighter and a touch yellower beside the uncut grass."""
    col = np.asarray(Image.open(OUT / 'ILGRASS.png').convert('RGB'), float)
    col = col * np.array([1.32, 1.36, 1.05]) + 4
    save(name, col)


def dirt(name, seed, stops, w=64, h=64, pebbles=60):
    n = noise(w, h, 4, seed, 6, .7)
    fine = grain(w, h, seed + 3)
    crack = np.abs(noise(w, h, 3, seed + 1, 4) - .5)
    crack = np.clip(1 - crack * 30, 0, 1)
    hgt = n * .6 + fine * .35 - crack * .5
    col = ramp(.45 + (n - .5) * .5 + (fine - .5) * .25 - crack * .35, stops) * light(hgt, .8)[..., None]
    r = np.random.default_rng(seed)
    im = Image.fromarray(np.uint8(np.clip(col, 0, 255)))
    d = ImageDraw.Draw(im)
    for _ in range(pebbles):
        x, y, s = r.integers(0, w), r.integers(0, h), r.integers(1, 3)
        d.ellipse((x, y, x + s, y + s), fill=tuple(int(v) for v in rgb(stops[-2]) * .95))
        d.point((x + s, y + s + 1), fill=tuple(int(v) for v in rgb(stops[0])))
    save(name, dither_tex(np.asarray(im, float), seed, 7))


def court(name, seed, stops, w=64, h=64):
    n = noise(w, h, 4, seed, 5)
    fine = grain(w, h, seed)
    col = ramp(.45 + (n - .5) * .4 + (fine - .5) * .35, stops) * light(fine * .6 + n, .5)[..., None]
    crack = np.abs(noise(w, h, 2, seed + 4, 4) - .5) < .012
    col = col * (1 - .4 * crack)[..., None]
    col = col * grime(w, h, seed + 1, .25)[..., None]
    save(name, dither_tex(col, seed, 5))


def hedge_edge(name, seed, stops, w=64, h=64):
    """Low clipped hedge with a timber kick-board cap."""
    n = noise(w, h, 4, seed, 5)
    fine = grain(w, h, seed)
    hgt = n + fine * .6
    col = ramp(.3 + (n - .5) * .6 + (fine - .5) * .4, stops) * light(hgt, .9)[..., None]
    col[:3] = ramp(np.array([[.9], [.6], [.2]]) + 0 * n[:3], ['1e1208', '5a3a1c', 'a8783e', 'e0b070'])
    save(name, dither_tex(col, seed, 5))


def timber(name, seed, w=64, h=64, stops=('180b08', '3b1d12', '6a3522', '94532f', 'c27c48', 'e8b27a')):
    planks(name, list(stops), seed, width=8, w=w, h=h, horizontal=True)
    col, _ = load(name)
    col[:2] = ramp(np.array([[.9], [.5]]) + 0 * col[:2, :, 0], ['1e1208', '5a3a1c', 'a8783e', 'e0b070'])
    save(name, col)


def awning(name, seed, a, b, ground, w=64, h=64, bulbs=True):
    """Canvas stripes with folds, stitched seams and a bulb string on top."""
    x = np.arange(w)[None, :].repeat(h, 0)
    yy = np.arange(h)[:, None].repeat(w, 1)
    n = noise(w, h, (4, 2), seed, 4)
    stripe = (x % 32) < 16
    fold = np.sin((x % 16) / 16 * np.pi)
    t = .35 + fold * .35 + (n - .5) * .25 - (yy / h) * .15
    ca = ramp(t, a)
    cb = ramp(t, b)
    col = np.where(stripe[..., None], ca, cb)
    col = col * (1 - .45 * ((x % 16) == 0))[..., None]
    col = col * grime(w, h, seed + 2, .3, bottom=.35)[..., None]
    if bulbs:
        col[:4] = rgb('120d1c')
        col = string_lights(col, 6, 12)
    save(name, dither_tex(col, seed, 5))


LIGHTS = ['ff4379', 'ffefc2', 'ffbb3e', '44f6fc']


def string_lights(col, y, sep):
    im = Image.fromarray(np.uint8(np.clip(col, 0, 255)))
    d = ImageDraw.Draw(im, 'RGBA')
    w = im.width
    d.line((0, y - 3, w, y - 3), fill='#120d1c')
    for i, x in enumerate(range(5, w, sep)):
        c = '#' + LIGHTS[(x // sep) % 4]
        d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=c + '30')
        d.ellipse((x - 3, y - 3, x + 3, y + 3), fill='#120d1c')
        d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=c)
        d.point((x - 1, y - 1), fill='#ffffff')
    return np.asarray(im.convert('RGB'), float)


def canvas_tent(name, seed, w=128, h=128):
    """Weathered cream tent canvas, the beer tent walls."""
    x = np.arange(w)[None, :].repeat(h, 0)
    n = noise(w, h, (8, 2), seed, 5)
    fold = np.sin((x % 64) / 64 * np.pi) ** .7
    sag = noise(w, h, (16, 1), seed + 1, 3)
    t = .35 + fold * .3 + (n - .5) * .25 + (sag - .5) * .25
    col = ramp(t, ['3a2a1a', '7a6146', 'b89f7c', 'ddc9a2', 'f4e7c4'])
    seam = (x % 64) < 2
    col = np.where(seam[..., None], ramp(np.full((h, w), .25), ['2a1a10', '6a4a2c', 'a07850']), col)
    col = np.where(((x % 64) == 2)[..., None], col * 1.15, col)
    col = col * grime(w, h, seed + 2, .35, bottom=.45)[..., None]
    col[:3] = rgb('3a2518')
    col[3:5] = rgb('a86a3a')
    save(name, dither_tex(col, seed, 6))


def speaker(name, seed, w=128, h=128):
    n = noise(w, h, 8, seed, 4)
    fine = grain(w, h, seed)
    col = ramp(.3 + (n - .5) * .2 + (fine - .5) * .3, ['07070c', '15151f', '262634', '3c3c4c', '5c5a6c'])
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    for cy in (31, 94):
        r = np.sqrt((xx - 64) ** 2 + (yy - cy) ** 2)
        cone = (r < 26)
        hgt = np.clip(1 - r / 26, 0, 1)
        ccol = ramp(.25 + hgt * .35 + ((r % 6) < 1) * .1 + (n - .5) * .1, ['06060a', '1c1a24', '3a3644', '5e5868', 'a09aa8'])
        ccol = ccol * light(np.where(cone, -hgt ** .5, 0), 8, wrap=False)[..., None]
        col = np.where(cone[..., None], ccol, col)
        surround = (r >= 26) & (r < 30)
        col = np.where(surround[..., None], ramp(np.clip(.6 - (xx - 64 + yy - cy) / 60, 0, 1), ['0a0a10', '2c2a34', '6a6674', 'b0aab8']), col)
        cap = r < 6
        col = np.where(cap[..., None], ramp(np.clip(.7 - (xx - 64 + yy - cy) / 12, 0, 1), ['101018', '3a3844', '8a8496', 'd8d2e0']), col)
    # cabinet corners
    edge = (xx < 4) | (xx > 123) | (yy < 3) | (yy > 124)
    col = np.where(edge[..., None], ramp(.4 + (n - .5) * .3, STEEL), col)
    for cx, cy in [(6, 5), (121, 5), (6, 122), (121, 122)]:
        m = (xx - cx) ** 2 + (yy - cy) ** 2 <= 4
        col = np.where(m[..., None], rgb('c8c8d0'), col)
    save(name, dither_tex(col, seed, 5))


def pole(name, seed, w=12, h=128):
    n = noise(w, h, (1, 8), seed, 3)
    x = np.arange(w)[None, :].repeat(h, 0)
    prof = np.array([.02, .15, .35, .6, .9, .98, .8, .6, .45, .3, .15, .02])[x]
    col = ramp(prof * .9 + (n - .5) * .15, ['0c0a10', '3a332e', '7a6c5c', 'b8a88e', 'efe2c2', 'fffaf0'])
    col = col * grime(w, h, seed, .3, cells=(1, 4), bottom=.5)[..., None]
    save(name, dither_tex(col, seed, 4))


def fence(name, seed, w=64, h=120):
    """Galvanised chain link, masked so the level shows through."""
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    a = (xx + yy) % 12
    b = (xx - yy) % 12
    wire = (a < 1.4) | (b < 1.4)
    t = .45 + .3 * (a < .7) - .2 * (b < .7)
    col = ramp(t + noise(w, h, 4, seed, 3) * .2 - .1, ['1d252c', '44525c', '7d8a90', 'b8c2c2', 'eef2ee'])
    frame = (xx < 4) | (yy < 5)
    fcol = ramp(np.where(xx < 4, np.array([.15, .5, .9, .4])[np.clip(xx, 0, 3).astype(int)], .55 - (yy == 0) * .3 + (yy == 1) * .4), STEEL)
    col = np.where(frame[..., None], fcol, col)
    col = col * grime(w, h, seed, .3, bottom=.4)[..., None]
    save(name, col, alpha=wire | frame)


def net(name, seed, w=64, h=32):
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    mesh = (xx % 4 < 1) | (yy % 4 < 1)
    col = ramp(.35 + noise(w, h, 4, seed, 3) * .3, ['05080a', '102024', '1c3a3e', '3a6466'])
    top = yy < 4
    col = np.where(top[..., None], ramp(np.array([.95, .8, .6, .3])[np.clip(yy, 0, 3).astype(int)], ['3a3428', 'a09878', 'f0e8d0', 'ffffff']), col)
    save(name, col, alpha=mesh | top)


def rails(name, vertical, seed, w=54, h=54):
    """Bumper car and ride rails, lit cyan strips on dark steel."""
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    a, b = (xx, yy) if vertical else (yy, xx)
    n = noise(w, h, 4, seed, 4)
    col = ramp(.2 + (n - .5) * .2 + (grain(w, h, seed) - .5) * .15, ['06040c', '120e20', '201a32', '342c48'])
    for i in (5, 32):
        m = (a >= i) & (a < i + 9)
        prof = (a - i) / 8
        rc = ramp(.3 + np.sin(prof * np.pi) * .5 + (n - .5) * .2, ['1a0a08', '4a2016', '83453a', 'c07a5a', 'f0b088'])
        col = np.where(m[..., None], rc, col)
    for j in (6, 44):
        m = (b >= j) & (b < j + 4)
        glow = np.exp(-((b - j - 1.5) ** 2) / 8)
        col = col + (np.exp(-((b - j - 1.5) ** 2) / 12))[..., None] * rgb('44f6fc') * .15
        col = np.where(m[..., None], ramp(.35 + glow * .45, ['06343c', '138a96', '2ad0dc', '9cfcff']), col)
    save(name, dither_tex(col, seed, 4))


# ------------------------------------------------- grit pass for picture art
def weather(name, seed, strength=1.0, emboss=1.0, darken=.82, grit=8, vignette=.25, sat=.9, brick=False):
    """Shade and wear an existing flat picture texture (storefronts, booths,
    banners) so it sits next to the MAP01/MAP02 art. Layout and lettering are
    kept; flat fills pick up light, edge shadow, grime and pixel grit."""
    if done(name):
        return
    col, alpha = load(name)
    h, w = col.shape[:2]
    flat_brick = None
    if brick:
        col, flat_brick = rebrick(col)
    lum = col.mean(2) / 255
    hgt = blur(lum, 1.2)
    sh = light(hgt * 3.0 * emboss, .9 * strength, wrap=False)
    # cavity: darken where the picture steps down in value next to brighter
    cav = np.clip(blur(lum, 2.5) - lum, 0, 1)
    gray = col.mean(2, keepdims=True)
    col = gray + (col - gray) * sat
    col = col * sh[..., None] * darken * (1 - cav * 1.4 * strength)[..., None]
    n = noise(w, h, (max(2, w // 32), max(2, h // 32)), seed, 5, .6)
    col = col * (1 + (n - .5) * .3 * strength)[..., None]
    col = col * grime(w, h, seed + 1, .3 * strength, cells=(max(2, w // 48), max(2, h // 48)), bottom=.25 * strength)[..., None]
    yy, xx = np.mgrid[0:h, 0:w]
    vig = 1 - vignette * strength * (((xx / w - .5) * 2) ** 4 + ((yy / h - .5) * 2) ** 4) / 2
    col = col * vig[..., None]
    if flat_brick is not None:
        # The Elk Grove brick is already shaded; only let the grime reach it.
        real = brick_tile(w, h) * grime(w, h, seed + 1, .3 * strength, cells=(max(2, w // 48), max(2, h // 48)), bottom=.25 * strength)[..., None]
        col = np.where(flat_brick[..., None], real, col)
    col = dither_tex(col, seed, grit)
    save(name, col, alpha)


def brick_tile(w, h):
    src = Image.open(OUT / 'ILBRICK.png').convert('RGB')
    tiled = Image.new('RGB', (w, h))
    for y in range(0, h, src.height):
        for x in range(0, w, src.width):
            tiled.paste(src, (x, y))
    return np.asarray(tiled, float)


def rebrick(col):
    """Find the flat brick in a Rotary Fest wall so the Elk Grove brick
    (ILBRICK) can replace it."""
    m = np.zeros(col.shape[:2], bool)
    for c in ['944938', '955343', '9f5945', '763c39']:
        m |= np.abs(col - rgb(c)).sum(2) < 18
    # the mortar between those bricks is the wall's background colour
    near = np.asarray(Image.fromarray(np.uint8(m) * 255).filter(ImageFilter.MaxFilter(3))) > 0
    m = m | (near & ~m & (col.max(2) < 110) & (np.abs(col[..., 0] - col[..., 2]) < 40))
    return col, m


# ------------------------------------------------------------------ build
def mall():
    floor_tiles('WFTILE', ['4a3426', '7a5a44', 'a8866a', 'c9aa88', 'e2c9a6'], '2a1c16', seed=11,
                diamond=['220d10', '4e2224', '7a3c3a', 'a25a50'])
    floor_tiles('WFROSE', ['3c1c16', '6e3628', '985040', 'b86e58', 'd8987c'], '24120e', seed=12)
    floor_tiles('WFMINT', ['0b2426', '164446', '24625e', '3a8478', '70b2a0'], '0a1616', seed=13, marble=.45, gloss=.25)
    floor_tiles('WFCAFE', ['4a3a2a', '7c6650', 'a8907a', 'c8b296', 'e4d2b6'], '2e241a', seed=14, marble=.35)
    carpet('WFCARP', ['1c0608', '3e0e16', '64182a', '8c2a3a', 'b84a56'], 15)
    speckle_floor('WFTOYFL', ['0c1430', '1a2a58', '2a4282', '40609e', '6684c0'], ['c8a030', 'b03040', 'c8c8b8'], 16)
    yy, xx = np.mgrid[0:64, 0:64]
    zig = (((xx + (yy // 8) * 4) % 16) < 2) * .25
    carpet('WFEBFL', ['07050f', '161028', '28204a', '3c3270', '5e54a0'], 17, pattern=zig)
    acoustic('WFCEIL', 18)
    skylight('WFGLASS', 19)
    planks('WFWOOD', ['1a0906', '3e1a10', '6a2e1a', '944a28', 'c0703c', 'e09a5c'], 20)
    planks('WFOAK', ['3a200e', '6e4422', 'a06c3a', 'c8955a', 'e8bc80', 'fbe0a8'], 21)
    metal_panels('WFBRASS', BRASS, 22, trim=GOLD)
    metal_panels('WFGOLD', GOLD, 23, rivets=False, base_t=.55)
    leaves('WFGREEN', 24)
    stucco('WFPOT', 25, ['2a120a', '5a2c1a', '8a4a2c', 'b06e48', 'd8a070'], trim=BRASS)
    rail('WFRAIL', 26)
    steps('WFSTEP', 27)
    riser('WFRISE', 28)
    water('WFFALL', 29)
    tufted('WFBOOTH', 30, ['1a0408', '3e0c18', '6a1a2c', '922c40', 'c05060'])
    # Signs on the MAP01/MAP02 system: key doors on riveted steel, lintels as
    # black bands with dashed rails.
    key_sign('WFYELL', 'KB  /  YELLOW', '#ffce17', 26)
    key_sign('WFBLUE', 'EB  /  BLUE', '#4fc3ff', 28)
    key_sign('WFRED', 'RED  /  EXIT', '#ff3920', 28)
    ent = dashed_sign(pipe_panel(208, 128), 'ENTRANCE  1', '#ffd888', 36, 44, 40)
    save('WFENT', ent)
    save('WFPARK', dashed_sign(pipe_panel(208, 128), 'PARKING  >', '#ffdc7a', 36, 44, 40))
    band_sign('WFARCH', 416, 50, 'WOODFIELD  /  1998', '#ffd888', 30)
    band_sign('WFTOYS', 456, 60, 'SEARS   /   KB TOYS', '#ffcf45', 36)
    band_sign('WFGAME', 456, 60, 'JCPENNEY   /   EB', '#7fdcff', 36)
    band_sign('WFLORD', 208, 48, 'LORD & TAYLOR', '#ffd888', 26)
    band_sign('WFKB', 544, 130, 'K B   T O Y S', '#ffdf20', 80)
    band_sign('WFEB', 628, 130, 'ELECTRONICS  BOUTIQUE', '#7fdcff', 76)
    for n, s in [('WFSEARS', 1), ('WFJCP', 1), ('WFFIELD', 1), ('WFNORD', 1), ('WFLORD2', 1),
                 ('WFBKS', 1), ('WFRADIO', 1), ('WFCD', 1), ('WFJUNGLE', 1), ('WFPLAZA', 1),
                 ('WFBOX', 1), ('WFSHELF', 1), ('WFCASE', 1), ('WFDRESS', 1), ('WFCRT', 1), ('WFPORT', .8)]:
        weather(n, zlib.crc32(n.encode()) % 1000, s)


def fest():
    mowed('RFGRASS')
    dirt('RFDIRT', 41, ['200e08', '4a2212', '783c20', '9c5630', 'bc7646', 'd89a64'], pebbles=40)
    court('RFCOURT', 42, ['0a1e1c', '163a34', '22524a', '346e62', '5a9484'])
    court('RFTENN', 43, ['0e2a22', '1c4a3a', '2c6a52', '44886a', '72aa88'])
    hedge_edge('RFEDGE', 44, ['050c06', '0e2010', '1c381a', '2e5226', '50783a'])
    hedge_edge('RFMESH', 45, ['060c0c', '10201e', '1c3430', '2e4c44', '4a6e60'])
    timber('RFTIMB', 46)
    awning('RFSTRP', 47, ['2a0610', '5e0e22', '9a1a34', 'c83048', 'ee6070'], ['3a2a14', '8a6a3a', 'd0aa6a', 'f0d498', 'fff0c8'], None)
    awning('RFROOF', 48, ['05050f', '0e1030', '1c2050', '2c3270', '4a52a0'], ['070512', '160e28', '241838', '342450', '4c3670'], None)
    canvas_tent('RFCAN', 49)
    speaker('RFAMP', 50)
    pole('RFPOLE', 51)
    fence('RFCHAIN', 52)
    net('RFNET', 53)
    rails('RFRAIL', False, 54)
    rails('RFTRACK', True, 55)
    # Preserve the hand-finished House of Mirrors marquee (RFGHOST).
    band_sign('RFBEER', 96, 44, 'COLD BEER', '#ffd888', 22)
    detailed_sign('RFBLUE',198,128,[
        ('BUMPER CARS','#44f6fc',34,36,174),
        ('BLUE PASS','#ffefc2',30,91,174)],'#19283e','#438caa',True)
    for n in ['RFBEEF', 'RFCAKE', 'RFLEMO', 'RFTIX', 'RFWIN', 'RFCURT', 'RFSCORE',
              'RFSCHOOL', 'RFENTRY', 'RFHAUNT', 'RFSKUL']:
        weather(n, zlib.crc32(n.encode()) % 1000, .9, brick=n in ('RFSCHOOL', 'RFENTRY', 'RFHAUNT', 'RFSKUL'))


if __name__ == '__main__':
    mall()
    fest()
    print('MAP03 and MAP04 surfaces repainted')
