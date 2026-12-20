"""Art for the Chapter 1 finale at Rotary Fest.

* LMGW A-H  eight animation steps of the Giant Wheel.
* LMGC A-D  four seat colours, hung on the spoke pins in ZSCRIPT.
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
    # Eagle 16 double-star light package, rendered as incandescent chasers.
    # Every eighth frame the wheel advances by one seat. All rotating
    # details must repeat after exactly one spoke, including the lamp phase.
    pitch = math.tau / SPOKES
    rot = step * pitch / 8
    steel = '#9a7c60'

    def at(a, r):
        return cx + math.cos(a)*r, cy + math.sin(a)*r

    def lamp(pt, on, blue=False):
        x, y = pt
        if not lit:
            c.ball(x, y, 1.45, '#65574a')
            return
        colours = ('#143c93', '#2cdeff', '#efffff') if blue else ('#bd2b06', '#ffad14', '#ffffd4')
        c.ellipse(x, y, 2.9, 2.9, colours[0])
        c.ellipse(x, y, 2.15, 2.15, colours[1])
        if on:
            c.ellipse(x, y, 1.55, 1.55, colours[2])
            c.line([(x-2.6, y), (x+2.6, y)], colours[2], .6)

    # Lattice towers, diagonal bracing and reinforced mounting plates.
    foot = GH-7
    for side in (-1, 1):
        def truss(w, i):
            return cx + side*w*i/12, cy + (foot-cy)*i/12

        for i in range(1, 12):
            c.tube(*truss(98, i), *truss(48, i+1), 2.8, '#644443')
            c.tube(*truss(48, i), *truss(98, i+1), 2.8, '#bf8449')
        for w in (48, 98):
            c.tube(cx, cy, *truss(w, 12), 8, '#672337')
            c.tube(cx, cy, *truss(w, 12), 4, steel)
            for i in range(1, 25):
                lamp(truss(w, i/2), i%4 != 0)
    c.rect(45, foot-2, 240, 10, '#522031')
    c.tube(44, foot, 286, foot, 5, steel)
    for x in range(49, 284, 10):
        lamp((x, foot+1), True)
    # Laced double rim. Keep the outer rail on the actual hanging pins.
    for r, width, col in ((R, 9, '#9a2827'), (R-14, 5, '#95581e'), (R-52, 3, '#573375')):
        c.ellipse(cx, cy, r+width/2, r+width/2, None, '#331128', width)
        c.ellipse(cx, cy, r+width/2-1, r+width/2-1, None, col, width-2)
    for k in range(96):
        a = rot + k*math.tau/96
        r0, r1 = (R, R-14) if k%2 else (R-14, R)
        c.tube(*at(a, r0), *at(a+math.tau/96, r1), 2, '#ecaa54')
        lamp(at(a, R), (k-step)%2 == 0)
    for j in range(SPOKES):
        a = rot + j*pitch
        # Paired enamel spokes and the points of two interlocking stars.
        for side in (-1, 1):
            c.tube(*at(a+side*.13, 22), *at(a+side*.024, R-14), 3.8, '#b32b17')
            c.tube(*at(a, R-14), *at(a+side*pitch/2, 85), 4.6, '#153795')
            c.tube(*at(a, 85), *at(a+side*pitch/2, 43), 4.6, '#ae4e16')
        c.tube(*at(a, 22), *at(a, R-14), 4.4, '#cf7315')
        for k in range(14):
            lamp(at(a, 29+k*8), (k-step)%4 != 0)
        for r0, r1, blue in ((R-14, 85, True), (85, 43, False)):
            for k in range(-5, 6):
                t = abs(k)/5.5
                lamp(at(a+pitch*k/11, r0*(1-t)+r1*t), (k+step)%4 != 0, blue)

    # Domed brass axle cover with chasing lights around its rim.
    for r, col in [(30, '#340d23'), (29, '#df7514'), (28, '#701827'), (22, '#34133d')]:
        c.ellipse(cx, cy, r, r, col)
    for k in range(16):
        lamp(at(rot+k*pitch, 25), True)
    c.ball(cx, cy, 20, '#ffae27')
    for k in range(16):
        a = rot + k*pitch
        c.poly([at(a, 20), at(a+.19, 20), at(a+.1, 4)], '#aa4917')
    lamp((cx, cy), True)
    c.grit(44, 14)
    return c.finish()


def gondola(col):
    # The open sides leave the bench visible through the chrome lap rail.
    # The hanger starts at y=0, 76 map units above the sprite origin.
    c = pa.Canvas(48, 40)
    for x in (5, 43):
        c.tube(24, 2, x, 19, 2, '#d0a679')
        c.tube(x, 18, x, 26, 2, '#775540')
    c.ball(24, 2, 2, '#ffc55e')
    c.poly([(6,13),(10,10),(38,10),(42,13),(40,23),(8,23)], pa.shade(col,.55), pa.INK)
    for x in range(10, 40, 4):
        c.tube(x, 12, x, 20, 3.3, pa.shade(col,.82), rim=pa.shade(col,.35))
    c.tube(6, 21, 42, 21, 4, '#30182c')
    c.tube(4, 18, 44, 18, 1.8, '#efe3cd')
    # Rolled lip, flared bucket and chrome trim around the rounded corners.
    for y in range(23, 39):
        inset = max(0, y-34)**2*.5 + (y-23)*.22
        half = 22-inset
        for t, value in ((1,.44), (.9,.8), (.68,1), (.45,1.22), (.21,1.48)):
            c.rect(24-half*t-half*(1-t)*.58, y, half*2*t, 1, pa.shade(col, value*(1-(y-23)/39)))
    c.tube(2, 23, 46, 23, 2.5, '#e5a93c')
    c.tube(7, 35, 41, 35, 2, '#be9f65')
    c.line([(5,26),(24,32),(43,26)], '#ffe9a1', 1.8)
    for x in (6, 24, 42):
        c.ball(x, 28 if x != 24 else 31, 1.7, '#fff6a0')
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


def wheel_sprites():
    for i in range(8):
        pa.save('LMGW' + 'ABCDEFGH'[i] + '0', *giant_wheel(i, True))

    for j, col in enumerate(pa.SEATS):
        pa.save('LMGC' + 'ABCD'[j] + '0', *gondola(col))


if __name__ == '__main__':
    wheel_sprites()
    if '--wheel-only' in sys.argv:
        sys.exit()
    save_graphic(ending_backdrop(), 'LMEND1')
    save_graphic(chapter_two(), 'LMCH2')
    print('finale art written')
