"""Title cards and drive-up backdrops for the rebuilt Chapters 3 and 5.

python -I suburbcards.py              repaints the title cards
python -I suburbcards.py 12 view.png  also puts a 1280x720 in-game view (HUD
off, taken with screenblocks 12) above the road of that map's backdrop
"""
from pathlib import Path
import sys
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from surfaceart import font

GFX = HERE / 'indexed' / 'graphics'
CARDS = {11: ('EXACT CHANGE', 'NORTHWEST TOLLWAY'),
         12: ('SECOND SHIFT', 'ELK GROVE INDUSTRIAL PARK'),
         13: ('OFF SEASON', "SANTA'S VILLAGE, DUNDEE"),
         14: ('EVERYTHING MUST GO', 'STRATFORD SQUARE, BLOOMINGDALE'),
         15: ('LAST CALL', 'ONE SCHAUMBURG PLACE'),
         16: ('PLEASE HOLD', 'THE PHONE COMPANY, LINE ONE'),
         23: ('MIDNIGHT GRILL', 'HIGGINS ROAD, ELK GROVE VILLAGE'),
         24: ('ALL SKATE', 'ORBIT SKATE CENTER, PALATINE'),
         25: ('SOUND CHECK', "B'GINNINGS, SCHAUMBURG"),
         26: ('DEAD AIR', 'WSEX 92.7, ARLINGTON HEIGHTS'),
         27: ('TRACKING ERROR', 'SOMEBODY TAPED OVER YOUR MOVIE')}

# The part of the 1280x720 view that shows above the road.
VIEW = {24: (0, 60, 1280, 490), 11: (110, 28, 1137, 373), 13: (0, 0, 1280, 430), 14: (0, 0, 1280, 430), 15: (0, 0, 1280, 430), 25: (0, 60, 1280, 490), 26: (0, 60, 1280, 490)}


def small(size):
    for f in ('C:/Windows/Fonts/arialbd.ttf', '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'):
        if Path(f).exists():
            return ImageFont.truetype(f, size)
    return font(size)


def card(number):
    title, where = CARDS[number]
    im = Image.open(GFX / f'LMTAG{number}.png').convert('RGBA')
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 959, 53), fill=(12, 12, 25, 255))
    d.rectangle((0, 54, 959, 160), fill=(0, 0, 0, 0))
    d.text((480, 28), f'CHAPTER  {3 if number < 17 else 5}      /      {number}      /      {where}', font=small(25), fill='#ffbb4a', anchor='mm')
    t = Image.new('RGBA', (960, 110))
    ImageDraw.Draw(t).text((480, 50), title, font=font(62), fill='#ffefc2', anchor='mm', stroke_width=6, stroke_fill='#0b0a10')
    t.putalpha(t.getchannel('A').point(lambda a: 255 if a > 110 else 0))
    im.alpha_composite(t, (0, 50))
    im.save(GFX / f'LMTAG{number}.png')


if __name__ == '__main__':
    # Or name the cards to repaint: python -I suburbcards.py card 23 26
    for n in map(int, sys.argv[2:]) if sys.argv[1:2] == ['card'] else CARDS:
        card(n)
    if len(sys.argv) == 3 and sys.argv[1] != 'card':
        path = GFX / f'LMROAD{int(sys.argv[1])}.png'
        road = Image.open(path).convert('RGBA')
        view = Image.open(sys.argv[2]).convert('RGBA').crop(VIEW.get(int(sys.argv[1]), (113, 62, 1167, 416)))
        road.paste(view.resize((1024, 344), Image.LANCZOS), (0, 0))
        road.save(path)
