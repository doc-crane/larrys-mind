"""Textures for MAP16, the phone company's call center under the industrial park.

Terminals and headsets from about 1998, relay frames, a wait-time board and
motivational posters. Uses bowlart.py's toolkit at 4x.

Run it with: python -I callart.py   (needs NumPy and Pillow)
"""
from pathlib import Path
import sys
import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from surfaceart import noise, ramp, rgb
from bowlart import K, img, arr, save, raised, glow, steel as plate
from houseart import grad
from santaart import text
from stratart import grime, tiles, neonword
from osart import panel

INK, CREAM, BLUE, RED, GOLD, TEAL = '#14120f', '#f1ead6', '#1f4a8a', '#c4231c', '#f0b93a', '#3f6a68'


def fabric(w, h, seed, color):
    n = noise(w, h, (w // 6, h // 6), seed, 2); m = noise(w, h, 4, seed + 1, 4)
    return img(rgb(color)[None, None] * (.72 + .3 * n + .3 * (m - .5))[..., None])


def main():
    # A desk seen from the aisle: 128 x 64. Tube terminal, phone, headset, notes.
    for k, glowing in enumerate(('#4aff8a', '#ffb347')):
        w, h = 128 * K, 64 * K; im = fabric(w, h, 3 + k, TEAL); d = ImageDraw.Draw(im)
        raised(im, (0, 0, w, 14), '#aab0ac', 5)
        for x in (0, w): raised(im, (x - 10, 0, x + 10, h), '#8f9692', 4)
        raised(im, (150, 34, 350, 178), '#cfc7b0', 10, 14); raised(im, (172, 52, 328, 154), '#06140c', 4, 12)
        for j in range(7): d.rectangle((184, 62 + j * 12, 184 + (40, 118, 90, 126, 60, 104, 30)[(j + k) % 7], 66 + j * 12), fill=glowing)
        im = glow(im, _box(im.size, (180, 58, 320, 148)), glowing, 26, .35); d = ImageDraw.Draw(im)
        raised(im, (200, 176, 300, 190), '#a8a08a', 4); raised(im, (40, 134, 128, 190), '#2a2c30', 7, 10); d.arc((44, 112, 124, 160), 180, 360, fill='#17181c', width=14)
        for i, c in enumerate(('#f6e04a', '#f48a9a', '#8ad0f0')): d.polygon([(380 + i * 40, 40 + i * 22), (414 + i * 40, 36 + i * 22), (418 + i * 40, 72 + i * 22), (384 + i * 40, 76 + i * 22)], fill=c)
        d.arc((390, 110, 470, 190), 200, 340, fill='#17181c', width=9); d.ellipse((386, 140, 412, 180), fill='#17181c'); d.ellipse((450, 140, 476, 180), fill='#17181c')
        raised(im, (0, 190, w, 208), '#c8bfa8', 6); save('CCDSK' + 'AB'[k], grime(im, 4 + k, .25), .2)
    w = h = 512
    im = fabric(w, h, 9, TEAL); raised(im, (0, 0, w, 26), '#aab0ac', 7); raised(im, (0, h - 34, w, h), '#4a4e4c', 6)
    for x in (0, 256): raised(im, (x, 0, x + 18, h), '#8f9692', 5)
    save('CCPART', grime(im, 5, .3), .22)
    # Hall wall: painted block over a rubber base, with a phone company stripe.
    y, x = np.mgrid[:h, :w]; im = img(ramp(np.clip(.6 + (noise(w, h, 6, 4, 5) - .5) * .4, 0, 1), ['7a7466', 'a59d8b', 'c6bda8', 'e0d8c4'])); d = ImageDraw.Draw(im)
    for q in range(0, 512, 64): d.line((0, q, w, q), fill='#8d8573', width=3); [d.line((z + (q // 64 % 2) * 64, q, z + (q // 64 % 2) * 64, q + 64), fill='#8d8573', width=3) for z in range(0, 512, 128)]
    raised(im, (0, 290, w, 330), BLUE, 5); raised(im, (0, 334, w, 346), '#5aa0e0', 3); raised(im, (0, 464, w, 512), '#2a2826', 7); save('CCWALL', grime(im, 6, .3), .25)
    # Relay frame: rows of switches, a loom of cable, live lamps.
    im = img(plate(512, 512, 8, .3)); d = ImageDraw.Draw(im); r = np.random.default_rng(5)
    for q in (0, 170, 341, 512): raised(im, (q - 12, 0, q + 12, 512), '#7a8288', 5)
    for j in range(10):
        yy = 14 + j * 50
        for i in range(24):
            xx = 16 + i * 21; raised(im, (xx, yy, xx + 15, yy + 32), ('#c9b98a', '#a8a294', '#5a5e60')[int(r.integers(3))], 3)
            if r.random() < .2: d.rectangle((xx + 4, yy + 3, xx + 11, yy + 9), fill=('#ff5a30', '#5aff7a', '#ffc040')[int(r.integers(3))])
        for c in range(4): d.line([(0, yy + 38 + c * 3), (170, yy + 40 + c * 3 + c % 2 * 4), (340, yy + 37 + c * 3), (512, yy + 38 + c * 3)], fill=('#c4231c', '#e8d8a0', '#2f5fae', '#2f8a5a')[c], width=3)
    save('CCRACK', grime(im, 7, .3), .22)
    # The board over the floor: 384 x 112.
    w, h = 384 * K, 112 * K; im = img(np.zeros((h, w, 3)) + rgb('#101214')); raised(im, (0, 0, w, h), '#22262a', 14)
    for i, (a, b, c) in enumerate((('CALLS WAITING', '9,999', '#ff4a30'), ('AVERAGE WAIT', '17 YRS', '#ffb030'), ('CALLS SOLVED', '0', '#4aff7a'))):
        x0 = 30 + i * 500; raised(im, (x0, 40, x0 + 476, h - 40), '#07080a', 8); text(im, a, x0 + 238, 96, 66, CREAM, 430); im = neonword(im, b, x0 + 238, 260, 190, c)
    save('CCBORD', im, .1)
    # The company's name over reception: 256 x 80. Plain letters, no logo.
    w, h = 256 * K, 80 * K; im = img(plate(w, h, 4, .62)); raised(im, (0, 0, w, h), '#c9ced2', 12); raised(im, (28, 28, w - 28, h - 28), BLUE, 9)
    text(im, 'PHONE COMPANY', w / 2, 124, 140, CREAM, w - 130); text(im, 'YOUR CALL IS IMPORTANT TO SOMEBODY', w / 2, 228, 52, '#9ad0ff', w - 160); save('CCSIGN', grime(im, 3, .2), .15)
    for i, (big, small, c) in enumerate((('SMILE', 'THEY CAN HEAR IT', '#e8a01c'), ('TEAMWORK', 'SO NOBODY HANGS UP ALONE', '#2f7a5a'), ('BREAKS', 'ARE FOR BONES', '#8a2438'))):
        def f(im, d, i=i, big=big, small=small, c=c):
            raised(im, (40, 10, 472, 502), INK, 10); im.paste(grad(392, 330, .9, .3, ['0a1020', '2a4a7a', 'e07a4a', 'ffe0a0'], 5 + i, .3), (60, 30)); d = ImageDraw.Draw(im)
            if i == 0: d.ellipse((160, 90, 352, 282), fill='#ffd23c'); d.arc((200, 140, 312, 250), 15, 165, fill=INK, width=14); d.ellipse((210, 140, 234, 172), fill=INK); d.ellipse((278, 140, 302, 172), fill=INK)
            elif i == 1: [d.ellipse((90 + q * 66, 180 - (q % 2) * 20, 140 + q * 66, 230 - (q % 2) * 20), fill=INK) or d.rectangle((94 + q * 66, 230 - (q % 2) * 20, 136 + q * 66, 358), fill=INK) for q in range(5)]
            else: d.line([(110, 250), (240, 180), (262, 214), (400, 130)], fill=CREAM, width=34); [d.ellipse((q[0] - 28, q[1] - 28, q[0] + 28, q[1] + 28), fill=CREAM) for q in ((104, 236), (116, 266), (394, 116), (412, 146))]
            text(im, big, 256, 408, 84, c, 380); text(im, small, 256, 468, 34, CREAM, 380); return im
        panel(f'CCPOS{i + 1}', '#a59d8b', f)
    def key(im, d):
        raised(im, (6, 6, 506, 506), '#8f989e', 12); raised(im, (40, 40, 472, 150), BLUE, 7); text(im, 'SWITCH ROOM', 256, 84, 62, CREAM, 400); text(im, 'BLUE KEY', 256, 128, 34, '#9ad0ff', 400)
        im.paste(grad(300, 150, .5, .2, ['04080c', '123048', '2a6a8a', '9ad8e8'], 4, .3), (106, 180)); raised(im, (196, 372, 316, 452), INK, 6); d.ellipse((236, 384, 276, 424), fill='#4aa0ff'); d.rectangle((249, 416, 263, 444), fill='#4aa0ff')
    panel('CCBLUE', '#5a6268', key)
    def hint(im, d):
        raised(im, (30, 6, 482, 506), '#8a2020', 14, 16); im.paste(grad(300, 330, .9, .4, ['20060a', '8a1a20', 'f05a3a', 'ffe8b0'], 5, .3), (60, 60)); text(im, 'POP', 210, 130, 130, CREAM, 260)
        for j in range(4): raised(im, (390, 70 + j * 62, 450, 116 + j * 62), CREAM, 5)
        text(im, 'OUT OF', 210, 250, 60, INK, 260); text(im, 'EVERYTHING', 210, 312, 60, INK, 270); raised(im, (90, 420, 420, 476), INK, 6); d.polygon([(486, 220), (512, 230), (512, 290), (486, 280)], fill='#0a0a0a')
    panel('CCHINT', '#a59d8b', hint)
    def vend(im, d):
        raised(im, (30, 6, 482, 506), '#24406a', 14, 16); im.paste(grad(290, 380, .95, .5, ['101a2a', '3a5a7a', 'a8c8d8', 'fff8e0'], 5, .2), (56, 40)); d = ImageDraw.Draw(im)
        for j in range(5):
            for i in range(5): d.rounded_rectangle((68 + i * 54, 56 + j * 72, 108 + i * 54, 106 + j * 72), 6, fill=(RED, GOLD, '#2f8a5a', '#7a4aa8', CREAM)[(i * 2 + j) % 5])
            d.line((56, 112 + j * 72, 346, 112 + j * 72), fill='#8a9298', width=5)
        raised(im, (370, 60, 456, 130), '#0a0a0a', 5); text(im, 'SNAX', 412, 96, 30, '#ff6a4a', 76); raised(im, (90, 436, 330, 486), INK, 7); return im
    panel('CCVEND', '#a59d8b', vend)
    def out(im, d):
        raised(im, (20, 20, 492, 492), '#23392e', 12); im = neonword(im, 'EXIT', 256, 130, 150, '#5aff8a'); raised(im, (70, 220, 442, 320), CREAM, 6); text(im, 'FREIGHT LIFT', 256, 254, 52, INK, 340); text(im, 'WAIT TIME: NONE', 256, 298, 30, RED, 340)
        raised(im, (196, 350, 316, 470), '#d8dcd4', 9, 60); ImageDraw.Draw(im).polygon([(256, 372), (292, 436), (220, 436)], fill='#2f8a5a'); return im
    panel('CCEXIT', '#5a6268', out)
    for k in range(2):
        def gold(im, d, k=k):
            raised(im, (40, 40, 472, 472), '#3a2a12', 14); raised(im, (90, 210, 422, 420), ('#e8b83a', '#6a5a3a')[k], 26, 40); d = ImageDraw.Draw(im); d.ellipse((186, 236, 326, 376), fill=INK)
            for a in range(10): q = a * .55 + .6; d.ellipse((256 + 48 * np.cos(q) - 11, 306 + 48 * np.sin(q) - 11, 256 + 48 * np.cos(q) + 11, 306 + 48 * np.sin(q) + 11), fill=('#fff0b0', '#8a8068')[k])
            if k: d.line([(110, 180), (80, 300), (130, 440), (60, 500)], fill=INK, width=12); text(im, 'HUNG UP', 256, 100, 80, RED, 380)
            else: raised(im, (76, 120, 436, 186), '#f6d060', 16, 32); raised(im, (66, 130, 146, 220), '#e8b83a', 14, 24); raised(im, (366, 130, 446, 220), '#e8b83a', 14, 24); text(im, 'LINE 1', 256, 84, 60, '#fff0b0', 300)
            return im
        panel('CCGOL' + 'DX'[k], '#a59d8b', gold)


def _box(size, b):
    m = Image.new('L', size); ImageDraw.Draw(m).rectangle(b, fill=255); return m


if __name__ == '__main__':
    main()
