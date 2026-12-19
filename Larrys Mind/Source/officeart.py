"""Textures for MAP09 (Regional's office tower) and MAP10 (Inside Larry's Mind).

Everything goes through surfaceart.py's toolkit, so the new walls, floors and
signs get the same lit height maps, grime, pixel grit and 255-colour palettes
as Chapter 1, and the signs use the same black band, dashed rails and Impact
lettering (Art.ps1 style). Key doors sit on the RMPIPE steel like every
Chapter 1 key door.

The secret level is a warped memory of Chapter 1, so most of its surfaces are
Chapter 1 textures run through a filter here: the Arizona rock and sand
melting downwards, the Rose Garden storefront hung upside down, the mall and
midway tinted by the smoke.

Run it from anywhere with: python -I officeart.py   (needs NumPy and Pillow)
"""
from pathlib import Path
import sys
import zlib
import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import surfaceart as sa
from surfaceart import (rgb, noise, grain, ramp, light, blur, edge_distance, bevel, save, load,
                        dither_tex, grime, dashed_sign, pipe_panel, key_sign, detailed_sign,
                        floor_tiles, carpet, speckle_floor, planks, brass_trim, STEEL, GOLD, fit)

OUT = sa.OUT
DRYWALL = ['3a352c', '5e574a', '847c6c', 'a39b89', 'bdb6a3', 'd8d2c0']
GLASSY = ['0a0f18', '18263a', '2c4a68', '5d86a8', 'a6c8de', 'f4fbff']


def seed_of(name):
    return zlib.crc32(name.encode()) % 10000


def yy_xx(w, h):
    return np.mgrid[0:h, 0:w].astype(float)


# ---------------------------------------------------------------- office
def drywall(w=128, h=128, seed=0, stops=DRYWALL, base=True):
    """Painted gypsum with orange-peel texture, a taped seam and a vinyl
    cove base, scuffed at shoe height."""
    yy, xx = yy_xx(w, h)
    n = noise(w, h, 4, seed, 5)
    peel = blur(grain(w, h, seed + 1), .7)
    t = .62 + (n - .5) * .16 + (peel - .5) * .12 - .1 * (yy / h)
    col = ramp(t, stops) * light(peel * .9 + n * .3, .5)[..., None]
    seam = np.abs(xx - w / 2) < 1
    col = col * (1 - .06 * seam)[..., None]
    if base:
        b = yy >= h - 10
        bcol = ramp(.25 + .25 * (yy == h - 10) + (n - .5) * .1, ['0d0d0f', '1c1c20', '2e2e34', '4a4a52', '6a6a74'])
        col = np.where(b[..., None], bcol, col)
        scuff = (yy > h - 22) & (yy < h - 10) & (noise(w, h, (8, 2), seed + 3, 3) > .66)
        col = col * (1 - .22 * scuff)[..., None]
    col = col * grime(w, h, seed + 5, .14, bottom=.2)[..., None]
    return dither_tex(col, seed, 6)


def ceiling_tiles(name, seed, troffer=False):
    """2x2 acoustic tiles in a white T-bar grid. The troffer version has a
    prismatic lens lit from inside."""
    w = h = 64
    yy, xx = yy_xx(w, h)
    dist, tid = edge_distance(w, h, 32, 32)
    pits = grain(w, h, seed) > .9
    n = noise(w, h, 4, seed, 4)
    t = .72 + (n - .5) * .12 - .2 * pits + sa.tid_jitter(tid, seed, .08)
    col = ramp(t, ['3c3a36', '6c6a64', '9a978e', 'c4c0b4', 'e2ded2', 'f6f4ec'])
    col = col * light(bevel(dist, 2.5), .7)[..., None]
    grid = dist < 1.5
    col = np.where(grid[..., None], ramp(.85 + 0 * n, ['4a4a4a', 'cfcfcf', 'ffffff']), col)
    if troffer:
        lens = (xx > 4) & (xx < 59) & (yy > 18) & (yy < 45)
        prism = ((xx + yy) % 3 == 0) | ((xx - yy) % 3 == 0)
        glow = np.clip(1 - np.abs(yy - 31.5) / 16, 0, 1)
        lc = ramp(.75 + .25 * glow - .08 * prism, ['8a9098', 'd8e0e6', 'f4faff', 'ffffff'])
        col = np.where(lens[..., None], lc, col)
        frame = ((xx == 4) | (xx == 59)) & (yy > 18) & (yy < 45) | ((yy == 18) | (yy == 45)) & (xx >= 4) & (xx <= 59)
        col = np.where(frame[..., None], rgb('9a9a9a'), col)
    col = col * grime(w, h, seed + 2, .12)[..., None]
    save(name, dither_tex(col, seed, 5))


def cubicle(name, seed):
    """Fabric partition: slate blue weave in a putty aluminium frame, capped."""
    w = h = 64
    yy, xx = yy_xx(w, h)
    weave = ((xx + yy) % 2) * .06
    n = noise(w, h, 4, seed, 4)
    t = .5 + (n - .5) * .25 + (grain(w, h, seed) - .5) * .2 + weave
    col = ramp(t, ['121822', '222c3a', '334255', '4a5c72', '687c94'])
    frame = (xx < 3) | (xx > 60) | (yy < 6) | (yy > 60)
    fc = ramp(.55 + .3 * (yy < 3) - .25 * (yy > 61) + 0 * xx, ['3a3834', '6e6a60', 'a8a294', 'd6d0c0'])
    col = np.where(frame[..., None], fc, col)
    col = col * grime(w, h, seed + 1, .18, bottom=.15)[..., None]
    save(name, dither_tex(col, seed, 5))


def curtain_wall(name, seed):
    """Tinted glass from inside a tower at 6 AM: dawn over Schaumburg, the
    flat roofs of Woodfield and the Zurich tower, behind aluminium mullions."""
    w = h = 128
    yy, xx = yy_xx(w, h)
    sky = ramp(yy / 100, ['1a2446', '3a3e6a', '7a5a7a', 'c87a62', 'f0b070', 'ffd890'])
    r = np.random.default_rng(seed)
    hz = np.full(w, 100.0)
    x = 0
    while x < w:
        bw = int(r.integers(6, 22))
        top = 100 - r.integers(4, 26)
        hz[x:x + bw] = top
        x += bw + int(r.integers(0, 4))
    hz[40:46] = 52  # the Zurich tower
    bld = yy >= hz[None, :]
    bcol = ramp(.25 + (noise(w, h, 8, seed, 3) - .5) * .2 + 0 * yy, ['06070c', '10121c', '1c1e2c', '2a2c3c'])
    win = bld & ((xx % 4) == 1) & ((yy % 5) == 2) & (grain(w, h, seed + 1) > .55)
    col = np.where(bld[..., None], bcol, sky)
    col = np.where(win[..., None], rgb('ffd88a'), col)
    col = np.where((yy > 104)[..., None], ramp(.3 + (noise(w, h, 6, seed + 2, 3) - .5) * .3, ['05060a', '14161c', '24262e']), col)
    # reflections and tint
    streak = np.clip(1 - np.abs(((xx + yy * .6) % 64) - 20) / 6, 0, 1) * .18
    col = col * .82 + 255 * streak[..., None] * .5
    mull = (xx % 64 < 4) | (yy < 4) | (yy > 123)
    mcol = ramp(.45 + .35 * ((xx % 64) == 1) + 0 * yy, ['1c1e22', '4c5058', '8a909a', 'c6ccd4'])
    col = np.where(mull[..., None], mcol, col)
    save(name, dither_tex(col, seed, 5))


def elevator(name, seed):
    """Brushed steel elevator doors in a bronze surround, centre seam."""
    w = h = 128
    yy, xx = yy_xx(w, h)
    br = noise(w, h, (1, 48), seed, 3)
    t = .55 + (br - .5) * .3 + (noise(w, h, 4, seed + 1, 4) - .5) * .12 - .15 * yy / h
    col = ramp(t, STEEL)
    seam = np.abs(xx - 63.5) < 1
    col = col * (1 - .6 * seam)[..., None]
    frame = (xx < 10) | (xx > 117) | (yy < 10)
    fc = ramp(.5 + .3 * ((xx == 9) | (xx == 118) | (yy == 9)) + (noise(w, h, 4, seed + 2, 3) - .5) * .2, sa.BRASS)
    col = np.where(frame[..., None], fc * .8, col)
    col = col * grime(w, h, seed + 3, .15, bottom=.2)[..., None]
    save(name, dither_tex(col, seed, 5))


def server_rack(name, seed):
    """A 42U rack front: black bezels, drive sleds and status LEDs."""
    w, h = 64, 128
    yy, xx = yy_xx(w, h)
    unit = (yy // 8).astype(int)
    r = np.random.default_rng(seed)
    kinds = r.integers(0, 4, 20)
    t = .35 + (noise(w, h, 4, seed, 4) - .5) * .15
    col = ramp(t + 0 * xx, ['050506', '121316', '24262c', '3c3f48', '60646e'])
    edge = (yy % 8 == 0)
    col = col * (1 - .5 * edge)[..., None]
    sled = (kinds[unit % 20] == 1) & (xx > 8) & (xx < 56) & ((xx - 8) % 6 == 0)
    col = np.where(sled[..., None], rgb('4c5058'), col)
    vent = (kinds[unit % 20] == 2) & (xx > 10) & (xx < 54) & (yy % 2 == 0) & (yy % 8 > 1)
    col = col * (1 - .4 * vent)[..., None]
    led = (xx % 7 == 3) & (yy % 8 == 4) & (xx > 44) & (grain(w, h, seed + 1) > .35)
    green = grain(w, h, seed + 2) > .3
    col = np.where((led & green)[..., None], rgb('6cff6a'), col)
    col = np.where((led & ~green)[..., None], rgb('ffb02e'), col)
    rails = (xx < 4) | (xx > 59)
    col = np.where(rails[..., None], ramp(.4 + .3 * (yy % 4 == 0) + 0 * xx, STEEL), col)
    save(name, dither_tex(col, seed, 4))


def copier(name, seed):
    """Side of a big office copier: putty plastic, paper drawers, a vent."""
    w = h = 64
    yy, xx = yy_xx(w, h)
    n = noise(w, h, 4, seed, 4)
    col = ramp(.6 + (n - .5) * .15 - .2 * yy / h, ['3a3830', '6e6a5e', 'a49e8c', 'cfc8b4', 'e8e2d0'])
    for top in (22, 36, 50):
        d = (yy == top) & (xx > 4) & (xx < 60)
        col = col * (1 - .55 * d)[..., None]
        handle = (yy > top + 3) & (yy < top + 6) & (xx > 26) & (xx < 38)
        col = np.where(handle[..., None], rgb('3c3c40'), col)
    vent = (yy > 6) & (yy < 16) & (xx > 40) & (xx < 58) & (yy % 2 == 0)
    col = col * (1 - .5 * vent)[..., None]
    lamp = (yy > 8) & (yy < 12) & (xx > 6) & (xx < 10)
    col = np.where(lamp[..., None], rgb('ff5a2a'), col)
    col = col * grime(w, h, seed + 1, .2, bottom=.3)[..., None]
    save(name, dither_tex(col, seed, 5))


def lift_panel(name, label, seed):
    """Elevator car control panel: brushed steel, a lit floor button."""
    w = h = 64
    base = np.asarray(Image.open(OUT / 'LOELEV.png').convert('RGB'), float)[:64, 20:84]
    im = Image.fromarray(np.uint8(base))
    d = ImageDraw.Draw(im)
    d.rectangle((14, 6, 49, 57), fill='#1a1c20', outline='#8a8f96')
    d.line((15, 7, 48, 7), fill='#c8ccd2')
    d.ellipse((22, 24, 41, 43), fill='#2a2208', outline='#ffcf5a')
    d.ellipse((25, 27, 38, 40), fill='#ffb22a')
    f = fit(label, 12, 30)
    d.text((32, 15), label, font=f, fill='#ffe6a0', anchor='mm')
    save(name, np.asarray(im, float))


def off_shade(src, name, seed, warm=6, seam_gold=False):
    """A secret panel: the same wall a shade off, with a faint outline. The
    gold version has gold seams, like LMHNT1-4 in Chapter 1."""
    arr, _ = load(src)
    h, w = arr.shape[:2]
    yy, xx = yy_xx(w, h)
    out = arr.copy()
    if seam_gold:
        n = noise(w, h, 6, seed, 4)
        crack = (np.abs(n - .5) < .006) & (noise(w, h, 2, seed + 1, 3) > .45)
        out = np.where(crack[..., None], ramp(.7 + 0 * n, GOLD), out)
    else:
        out = out + np.array([warm, warm * .6, -warm * .3])
        edge = (xx == 2) | (xx == w - 3) | (yy == 2)
        out = out * (1 - .12 * edge)[..., None]
    save(name, out)


def helipad(name, seed, letter=False):
    """Painted roof concrete. The 256 version carries the white H in a
    yellow ring, aligned to a 256-unit grid square."""
    w = h = 256 if letter else 64
    yy, xx = yy_xx(w, h)
    n = noise(w, h, 4 if not letter else 8, seed, 5)
    col = ramp(.5 + (n - .5) * .3 + (grain(w, h, seed) - .5) * .15, ['24262a', '3c3e44', '585a60', '74767c', '96989c'])
    if letter:
        rr = np.hypot(xx - 127.5, yy - 127.5)
        ring = (rr > 112) & (rr < 124)
        col = np.where(ring[..., None], rgb('e6b822') * (.85 + .2 * n[..., None]), col)
        H = ((np.abs(xx - 88) < 10) | (np.abs(xx - 168) < 10)) & (np.abs(yy - 128) < 60)
        H |= (np.abs(yy - 128) < 9) & (np.abs(xx - 128) < 44)
        col = np.where(H[..., None], rgb('e8e8e4') * (.85 + .2 * n[..., None]), col)
    col = col * grime(w, h, seed + 1, .25)[..., None]
    save(name, dither_tex(col, seed, 8))


def urinals(name, seed):
    """Two gold urinals on the washroom's gold wall."""
    arr, _ = load('LMGOLDW')
    im = Image.fromarray(np.uint8(arr))
    d = ImageDraw.Draw(im)
    for cx in (34, 94):
        d.rounded_rectangle((cx - 18, 46, cx + 18, 112), 12, fill='#7a5414', outline='#2a1a06')
        d.rounded_rectangle((cx - 13, 54, cx + 13, 104), 9, fill='#f2cc70')
        d.ellipse((cx - 9, 60, cx + 9, 96), fill='#c89a38')
        d.ellipse((cx - 5, 64, cx + 1, 84), fill='#fff4cc')
        d.rectangle((cx - 2, 30, cx + 2, 46), fill='#cc9c38')
        d.rectangle((cx - 6, 26, cx + 6, 31), fill='#f2cc70')
    save(name, np.asarray(im, float))


def office():
    save('LOWALL', drywall(seed=901))
    save('LOWALLB', drywall(seed=902, stops=['1a1d22', '2c3038', '40454e', '565c66', '6e7480', '8a909a']))
    off_shade('LOWALL', 'LOHS4', 903)
    off_shade('LOWALL', 'LOHNT5', 904, seam_gold=True)
    carpet('LOCARP', ['10141c', '1c2230', '2a3244', '3a4458', '56627a'], 905,
           pattern=0.06 * ((np.add.outer(np.arange(64), np.arange(64)) // 8) % 2))
    carpet('LOCARPR', ['1c0a0c', '3a1216', '5a1c22', '7a2a30', '9a3c40'], 906)
    ceiling_tiles('LOCEIL', 907)
    ceiling_tiles('LOLITE', 908, troffer=True)
    cubicle('LOCUBE', 909)
    curtain_wall('LOGLASS', 910)
    elevator('LOELEV', 911)
    floor_tiles('LOMARB', ['1a1814', '3a362e', '6a6456', '9c9584', 'c8c2b0', 'eae6da'], '1c1a16',
                size=64, seed=912, marble=.9, gloss=.16, w=128, h=128)
    planks('LOWOOD', ['140904', '2a1408', '44220e', '623418', '86502a'], 913, width=16, w=64, h=128,
           trim=sa.BRASS)
    server_rack('LORACK', 914)
    off_shade('LOWOOD', 'LOHS5', 919, warm=10)
    copier('LOCOPY', 915)
    for name, label in (('LOBT12', '12'), ('LOBT30', '30'), ('LOBTL', 'L')):
        lift_panel(name, label, seed_of(name))
    key_sign('LOBLUE', 'BADGE', '#4d8cff', 34)
    key_sign('LOYEL', 'EXEC', '#ffd02a', 34)
    key_sign('LORED', 'REGIONAL', '#ff3a2a', 28)
    for name, label, accent, w in (('LOFL12', 'FLOOR 12  /  SALES', '#7ec8ff', 256),
                                   ('LOFL30', 'FLOOR 30  /  EXECUTIVE', '#ffd27a', 256),
                                   ('LOSECU', 'SECURITY', '#7ec8ff', 128),
                                   ('LOMAIL', 'MAIL ROOM', '#e8e8e8', 128),
                                   ('LOPARK', 'PARKING  P1', '#ffd02a', 128),
                                   ('LOSERV', 'SERVER ROOM', '#6cff6a', 128),
                                   ('LOBRD', 'BOARDROOM', '#ffd27a', 128),
                                   ('LOROOF', 'ROOF ACCESS', '#ff7a3a', 128)):
        base = np.asarray(Image.fromarray(np.uint8(drywall(w, 48, seed_of(name), base=False))), float)
        save(name, dashed_sign(base, label, accent, 26, 13, 22, rails='inner'))
    detailed_sign('LOLOBY', 256, 64, [('REGIONAL', '#e8e2d0', 30, 24, 230),
                                      ('NORTHWEST SUBURBS DISTRICT', '#c89a38', 12, 48, 230)],
                  '#16181e', '#8a7a5a')
    helipad('LOPAD', 916)
    helipad('LOPADH', 917, letter=True)
    urinals('LOURIN', 918)


# ---------------------------------------------------------------- the mind
def melt(src, name, seed, tint=None, amount=18):
    """Pull a Chapter 1 texture downwards in drips, the way a memory melts."""
    arr, _ = load(src)
    h, w = arr.shape[:2]
    n = noise(w, 1, max(2, w // 16), seed, 4)[0]
    drop = (np.clip(n - .35, 0, 1) * amount * 2.2).astype(int)
    out = arr.copy()
    for x in range(w):
        for y in range(h - 1, -1, -1):
            out[y, x] = arr[max(0, y - drop[x] * y // h), x]
    if tint is not None:
        out = out * .7 + rgb(tint) * .3
    save(name, dither_tex(out, seed, 4))


def flip(src, name, seed, tint=None):
    arr, alpha = load(src)
    out = arr[::-1].copy()
    if tint is not None:
        out = out * .78 + rgb(tint) * .22
    save(name, out, None if alpha is None else alpha[::-1])


def tinted(src, name, tint, mix=.3, seed=0):
    arr, alpha = load(src)
    save(name, arr * (1 - mix) + rgb(tint) * mix, alpha)


def smoke_wall(name, seed, w=128, h=128, stops=('120a1a', '2a1636', '48285a', '6c4a80', '9a7aaa', 'd2c2dc')):
    """Bong smoke curling up a wall: domain-warped noise, lit from above."""
    yy, xx = yy_xx(w, h)
    a = noise(w, h, 3, seed, 5)
    b = noise(w, h, 4, seed + 1, 5)
    warp = noise(w, h, (2, 4), seed + 2, 4)
    sx = (xx + (a - .5) * 40) % w
    sy = (yy + (b - .5) * 40) % h
    m = noise(w, h, 5, seed + 3, 5)
    v = m[sy.astype(int), sx.astype(int)] * .7 + warp * .3
    col = ramp(.2 + v * .8 - .15 * yy / h, list(stops))
    col = col * light(blur(v, 1.2) * 2, .6)[..., None]
    save(name, dither_tex(col, seed, 5))


def flesh(name, seed, w=128, h=128):
    """The meat of Larry's mind around the face: Doom's flesh walls, veins."""
    yy, xx = yy_xx(w, h)
    n = noise(w, h, 4, seed, 5)
    folds = np.abs(noise(w, h, (3, 6), seed + 1, 4) - .5)
    hgt = 1 - np.clip(folds * 4, 0, 1)
    col = ramp(.3 + n * .4 + hgt * .3, ['1a0406', '3e0a10', '6c1a20', '9a3438', 'c86a62', 'eeaa96'])
    col = col * light(hgt * 2.5, 1.0)[..., None]
    vein = np.abs(noise(w, h, 5, seed + 2, 3) - .5) < .02
    col = np.where(vein[..., None], rgb('3a0a40'), col)
    save(name, dither_tex(col, seed, 6))


def mind():
    smoke_wall('LXSMOK', 931)
    carpet('LXSMKF', ['0c0612', '1e1030', '34204a', '4e3468', '6a4c86'], 932,
           pattern=.12 * noise(64, 64, 2, 933, 3))
    melt('RMSAND', 'LXSAND', 934, amount=14)
    melt('RMROCK', 'LXROCK', 935, amount=22)
    off_shade('LXROCK', 'LXHS', 940, warm=12)
    off_shade('LXRGWIN', 'LXHS2', 941, warm=10)
    flip('RGWINDOW', 'LXRGWIN', 936)
    flip('RGNAME', 'LXRGNAM', 937)
    flip('RGMENU', 'LXRGMEN', 938)
    tinted('WFTILE', 'LXTILE', '3a6aa0', .25)
    tinted('WFPLAZA', 'LXPLAZ', '3a6aa0', .25)
    flesh('LXFLSH', 939)
    key_sign('LXBLUE', 'BLUE', '#4d8cff', 34)
    key_sign('LXYEL', 'YELLOW', '#ffd02a', 34)
    key_sign('LXRED', 'RED', '#ff3a2a', 34)
    for name, label, accent in (('LXMINE', 'ARIZONA', '#ff9a4a'), ('LXCAFE', 'ROSE GARDEN', '#ffb0c0'),
                                ('LXFOUN', 'WOODFIELD', '#7ec8ff'), ('LXFEST', 'ROTARY FEST', '#ffd02a'),
                                ('LXWAKE', 'WAKE UP', '#6cff6a')):
        base = np.asarray(Image.fromarray(np.uint8(np.asarray(Image.open(OUT / 'LXSMOK.png').convert('RGB'))[:48])), float)
        save(name, dashed_sign(base, label, accent, 26, 13, 22, rails='inner'))
    tinted('LMVELV', 'LXVELV', '2a1040', .35)
    off_shade('LXPLAZ', 'LXHNT', 942, seam_gold=True)


if __name__ == '__main__':
    office()
    mind()
    print('MAP09 and MAP10 surfaces painted')
