"""Art for the Chapter 1 finale at Rotary Fest.

* LMGW A-P  the Giant Wheel, a big Eli-style carnival wheel with sixteen paired
            spokes. A-H are the eight steps of one spoke turn with the chaser
            lights on, I-P the same eight with the lights dead after the
            Superintendent jams it. The seats are separate sprites (LMGC) so
            they can swing round with the wheel, carry him and fall off.
* LMGC A-D  open bench gondolas in the four seat colours. E is a wrecked one.
* LMEND1    the backdrop for the ending text: the dark wheel and fireworks
            over Lions Park, dimmed so the words read.
* LMCH2     the last picture: the Tempo heading out on the tollway toward a
            lit office tower. Chapter 2 is coming.

Sprites are painted with propart.py's supersampled Canvas; the two screens
with nightscenes.py's dithered night sky and bloom, so they match the
arrival backdrops. Run it with `python -I finaleart.py` after propart.py.
"""
from pathlib import Path
import math
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import propart as pa
import nightscenes as ns
from PIL import Image, ImageDraw, ImageFilter, ImageChops

HERE = Path(__file__).resolve().parent
IDX = HERE / 'indexed'

# Giant Wheel geometry, in sprite pixels. The actor is drawn at Scale 2, so in
# the map the rim radius is 300 and the hub sits 360 above the deck. ZSCRIPT's
# GiantWheel uses the same numbers to hang the gondolas.
GW, GH, GX, GY, GR, SPOKES = 330, 400, 165, 218, 150, 16


def giant_wheel(step, lit):
    c = pa.Canvas(GW, GH)
    cx, cy, R = GX, GY, GR
    steel = '#dcd8ce'
    foot = GH - 4
    # Two lattice towers lean in to the axle from a wide footprint.
    for side in (-1, 1):
        outer, inner = (cx + side * 98, foot), (cx + side * 34, foot)
        for b in (outer, inner):
            c.tube(cx, cy, *b, 4.2, steel)
        for i in range(1, 12):
            t0, t1 = i / 12, (i + .5) / 12
            p0 = (cx + side * 98 * t0, cy + (foot - cy) * t0)
            p1 = (cx + side * 34 * t1, cy + (foot - cy) * t1)
            p2 = (cx + side * 34 * t0, cy + (foot - cy) * t0)
            c.line([p0, p1], pa.shade(steel, .7), 1.4)
            c.line([p2, p1 if i % 2 else p0], pa.shade(steel, .55), 1.1)
    # Steel skid and a red-painted drive housing at the base.
    c.rect(50, foot - 6, 230, 10, pa.shade('#5a4636', .9))
    c.rect(50, foot - 6, 230, 2, '#a08060')
    for x in range(54, 280, 14):
        c.rect(x, foot - 3, 2, 7, pa.shade('#5a4636', .6))
    c.rect(cx - 26, foot - 30, 52, 26, pa.shade('#8a1c2a', .9))
    c.rect(cx - 26, foot - 30, 52, 3, '#e05060')
    c.text(cx, foot - 17, 'BIG ELI', 9, '#ffe9b0' if lit else '#9a8a70', 44)
    rot = (step / 8) * (2 * math.pi / SPOKES)
    rim = '#c83048' if lit else '#7a2634'
    for rr, w in [(R, 3.4), (R - 12, 2.8)]:
        ring = [(cx + math.cos(t / 160 * 2 * math.pi) * rr, cy + math.sin(t / 160 * 2 * math.pi) * rr) for t in range(161)]
        c.line(ring, pa.INK, w + 1.2)
        c.line(ring, rim, w)
        c.line(ring, '#ff7a8a' if lit else '#a04a56', w * .35)
    for k in range(96):
        a0 = rot + k * 2 * math.pi / 96
        a1 = rot + (k + 1) * 2 * math.pi / 96
        r0, r1 = (R, R - 12) if k % 2 else (R - 12, R)
        c.line([(cx + math.cos(a0) * r0, cy + math.sin(a0) * r0),
                (cx + math.cos(a1) * r1, cy + math.sin(a1) * r1)], '#e8e2d2' if lit else '#a8a296', 1)
    spokes = [rot + j * 2 * math.pi / SPOKES for j in range(SPOKES)]
    for a in spokes:
        for off in (-.03, .03):
            c.tube(cx + math.cos(a + off * 4) * 12, cy + math.sin(a + off * 4) * 12,
                   cx + math.cos(a + off) * (R - 12), cy + math.sin(a + off) * (R - 12), 1.7, steel)
        # the seat pin at the end of every spoke
        c.ball(cx + math.cos(a) * R, cy + math.sin(a) * R, 2.2, '#b8b2a4')
    dead = '#4a4038'
    for j, a in enumerate(spokes):
        for k in range(3, 11):
            r = (R - 12) * k / 11
            col = pa.LIGHTS[(j + k + step // 2) % 4] if lit else dead
            c.ball(cx + math.cos(a) * r, cy + math.sin(a) * r, 1.4, col)
    for k in range(64):
        a = rot + (k + .5) * 2 * math.pi / 64
        col = pa.LIGHTS[(k + step) % 4] if lit else dead
        c.ball(cx + math.cos(a) * (R + 4.5), cy + math.sin(a) * (R + 4.5), 1.6, col)
    hub = [(20, pa.INK), (19, '#7a1424'), (15, '#c22237'), (10, '#ffbb3e'), (5, '#fff0b8')]
    if not lit:
        hub = [(20, pa.INK), (19, '#3a1218'), (15, '#5a1a22'), (10, '#6a5a3a'), (5, '#8a8270')]
    for r, col in hub:
        c.ellipse(cx - (19 - r) * .1, cy - (19 - r) * .1, r, r, col)
    for k in range(8):
        a = rot * 2 + k * math.pi / 4
        c.ball(cx + math.cos(a) * 13, cy + math.sin(a) * 13, 1.4, '#e8e2d2')
    c.grit(step + (3 if lit else 41), 10)
    return c.finish()


def gondola(col, wrecked=False):
    """An open bench seat 48x40: hanger, seat back, tub and lap bar.
    The pin sits at the top middle; ZSCRIPT hangs the actor 76 units below it."""
    c = pa.Canvas(48, 40)
    x = 24
    if wrecked:
        # On its side in the dirt, hanger snapped, lap bar bent up.
        c.poly([(5, 26), (41, 20), (44, 37), (8, 38)], pa.INK)
        c.poly([(7, 27), (40, 22), (42, 35), (9, 36)], pa.shade(col, .7))
        c.poly([(7, 27), (24, 24), (25, 34), (9, 36)], pa.shade(col, .95))
        c.rect(10, 18, 3, 9, '#8a8a8a')
        c.line([(15, 22), (30, 12), (36, 14)], '#e8e8dc', 1.2)
        c.grit(7, 12)
        return c.finish()
    c.tube(x, 1, x, 12, 2.4, '#a0a0a0')
    c.rect(x - 9, 1, 18, 3, '#7a7a7a')
    # canopy rail and seat back
    c.rect(x - 20, 10, 40, 10, pa.INK)
    c.rect(x - 19, 11, 38, 8, pa.shade(col, .55))
    c.rect(x - 19, 11, 38, 2, pa.shade(col, 1.2))
    # tub
    c.poly([(x - 22, 20), (x + 22, 20), (x + 19, 38), (x - 19, 38)], pa.INK)
    c.poly([(x - 21, 21), (x + 21, 21), (x + 18, 37), (x - 18, 37)], pa.shade(col, .8))
    c.poly([(x - 21, 21), (x + 6, 21), (x + 4, 37), (x - 18, 37)], pa.shade(col, 1.05))
    c.rect(x - 19, 22, 4, 14, pa.shade(col, 1.35))
    c.line([(x - 18, 19.5), (x + 18, 19.5)], '#f2f2e6', 1.4)
    c.text(x + 10, 30, '%d' % (1 + sum(ord(ch) for ch in col) % 9), 7, '#fff4d8', 8)
    c.grit(len(col), 10)
    return c.finish()


def fireworks(cv, x, y, r, col, seed):
    rng = cv.rng
    for i in range(34):
        a = i * 2 * math.pi / 34 + rng.uniform(-.05, .05)
        rr = r * rng.uniform(.7, 1.0)
        for k in range(6):
            t = (k + 1) / 6
            px, py = x + math.cos(a) * rr * t, y + math.sin(a) * rr * t + t * t * r * .25
            ns.bulb(cv, round(px), round(py), col if k < 5 else '#fff4d8', 1 if k < 5 else 0)


def heading(cv, text, y, size, fill='#fff0d0', shadow='#3a0d12'):
    f = ns.font(size, 'impact')
    for dx, dy in [(4, 5), (3, 4), (2, 3)]:
        cv.d.text((320 + dx, y + dy), text, font=f, fill=shadow, anchor='mm')
    cv.d.text((320, y), text, font=f, fill=fill, anchor='mm')


def lions_park(cv, w, h, ground):
    """Night sky, fireworks and the Lions Park tree line, at 640x400."""
    cv.vgrad(0, 0, w, ground, [(0, '#06061a'), (.5, '#1a1238'), (.85, '#4a1f4c'), (1, '#a8443e')])
    for _ in range(140):
        cv.d.point((cv.rng.randrange(w), cv.rng.randrange(0, int(ground * .7))), cv.rng.choice(['#c8c0e8', '#8a84b8', '#f4ecd8']))
    oak, maple = ns.load('sprites', 'LMILB0'), ns.load('sprites', 'LMILC0')
    for i, x in enumerate(range(-20, w + 30, 46)):
        cv.paste(oak if i % 3 else maple, x + cv.rng.randrange(-8, 8), ground + 4, cv.rng.uniform(.42, .55),
                 tint=(30, 22, 48), flip=i % 2 == 0)
    cv.vgrad(0, ground, w, h, [(0, '#1a2a1e'), (1, '#0a120c')])


def ending_backdrop():
    cv = ns.Canvas(640, 400, seed=6152002)
    lions_park(cv, 640, 400, 300)
    for x, y, r, col in [(120, 90, 60, '#ff4f8a'), (250, 60, 44, '#5cf4ff'), (520, 70, 58, '#ffc44a'), (600, 150, 36, '#fff1c8')]:
        fireworks(cv, x, y, r, col, x)
    # The jammed wheel, lights dead, on the right.
    col, alpha = giant_wheel(0, False)
    wheel = Image.fromarray(pa.np.uint8(col), 'RGB').convert('RGBA')
    wheel.putalpha(Image.fromarray(pa.np.uint8(alpha) * 255))
    wheel = wheel.resize((int(GW * .8), int(GH * .8)), Image.NEAREST)
    cv.im.alpha_composite(wheel, (640 - wheel.width + 30, 330 - wheel.height))
    cv.vgrad(0, 330, 640, 400, [(0, '#1e1c22'), (1, '#0c0b10')])
    out = cv.finish(150).convert('RGB')
    # Dim it so the ending text reads in front.
    shade = Image.linear_gradient('L').rotate(90).resize(out.size).point(lambda v: 60 + v * 0.5)
    out = ImageChops.multiply(out, Image.merge('RGB', [shade] * 3))
    return out


def chapter_two():
    cv = ns.Canvas(640, 400, seed=2003)
    cv.vgrad(0, 0, 640, 262, [(0, '#05060f'), (.55, '#141a3a'), (.85, '#3a2a5a'), (1, '#c8603a')])
    for _ in range(120):
        cv.d.point((cv.rng.randrange(640), cv.rng.randrange(0, 160)), cv.rng.choice(['#c8c0e8', '#8a84b8', '#f4ecd8']))
    # Office park skyline along the tollway, one tower taller than the rest.
    for x0, x1, top in [(20, 70, 214), (78, 120, 230), (380, 430, 222), (438, 470, 236), (540, 600, 218), (604, 640, 232)]:
        cv.rect(x0, top, x1, 262, '#141428')
        for yy in range(top + 6, 258, 7):
            for xx in range(x0 + 4, x1 - 4, 6):
                if cv.rng.random() < .35:
                    cv.rect(xx, yy, xx + 2, yy + 3, '#e8c878')
    tx0, tx1, ttop = 236, 334, 188
    cv.rect(tx0, ttop, tx1, 262, '#1a1a34')
    cv.rect(tx0, ttop, tx0 + 6, 262, '#2a2a4c')
    for yy in range(ttop + 22, 256, 8):
        for xx in range(tx0 + 8, tx1 - 6, 7):
            if cv.rng.random() < .55:
                cv.rect(xx, yy, xx + 3, yy + 4, '#ffe2a0')
                cv.gd.rectangle((xx - 2, yy - 2, xx + 5, yy + 6), '#5a4a28')
    cv.rect(tx0 + 14, ttop + 6, tx1 - 14, ttop + 16, '#0c0c18')
    cv.text((285, ttop + 11), 'REGIONAL', ns.font(9, 'impact'), '#ff4f6a', glow='#ff2a4a')
    cv.light(285, ttop - 6, 6, '#ff3040', 2)
    cv.rect(283, ttop - 6, 287, ttop, '#2a2a4c')
    # Tollway: shoulder, two lanes and the median wall.
    cv.vgrad(0, 262, 640, 400, [(0, '#2a2830'), (1, '#16151a')])
    cv.rect(0, 262, 640, 270, '#8a8494')
    cv.rect(0, 270, 640, 274, '#3a3842')
    for x in range(0, 640, 56):
        cv.rect(x, 330, x + 30, 334, '#f2ae55')
    for x in range(30, 640, 120):
        cv.rect(x, 230, x + 3, 268, '#3a3a48')
        cv.rect(x - 10, 228, x + 14, 232, '#5a5a68')
        cv.light(x - 6, 234, 8, '#ffd890', 2)
        cv.pool(x, 290, 40, 10, '#ffd890', .35)
    # The Tempo with its brake lights on, tyres placed as in ShiftRadio.Tempo.
    car = ns.load('graphics', 'LMCARB')
    tire = ns.load('graphics', 'LMTIRE3').resize((86, 86), Image.NEAREST)
    whole = Image.new('RGBA', (car.width, car.height + 10))
    whole.alpha_composite(car, (0, 0))
    for tx, ty in ((89, 113.6), (444.4, 113)):
        whole.alpha_composite(tire, (round(tx), round(ty)))
    cv.paste(whole, 170, 360, .46)
    out = cv.finish(170).convert('RGB')
    cv2 = ns.Canvas(640, 400)
    cv2.im = out.convert('RGBA')
    cv2.d = ImageDraw.Draw(cv2.im)
    f = ns.font(18, 'impact')
    cv2.d.text((320, 40), "LARRY'S MIND   /   CHAPTER 1 COMPLETE", font=f, fill='#ffe9c0', anchor='mm')
    heading(cv2, 'CHAPTER 2', 92, 82)
    heading(cv2, 'REGIONAL WANTS A WORD', 156, 32, '#ffd27a')
    cv2.d.text((320, 384), 'COMING SOON', font=ns.font(18, 'impact'), fill='#ffe9c0', anchor='mm')
    return cv2.im.convert('RGB')


def save_graphic(im, name):
    p = im.quantize(255, dither=Image.Dither.NONE)
    p.save(IDX / 'graphics' / (name + '.png'))


if __name__ == '__main__':
    for i in range(8):
        pa.save('LMGW' + 'ABCDEFGH'[i] + '0', *giant_wheel(i, True))
        pa.save('LMGW' + 'IJKLMNOP'[i] + '0', *giant_wheel(i, False))
    for j, col in enumerate(pa.SEATS):
        pa.save('LMGC' + 'ABCD'[j] + '0', *gondola(col))
    pa.save('LMGCE0', *gondola(pa.SEATS[0], True))
    save_graphic(ending_backdrop(), 'LMEND1')
    save_graphic(chapter_two(), 'LMCH2')
    print('finale art written')
