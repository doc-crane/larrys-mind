"""Dead Air. MAP23 is diner.py, MAP24 is rink.py and MAP26 is station.py. The club and game show live in backstage.py."""
from gridkit import G


def build(kit,number):
    from diner import build as diner
    from rink import build as rink
    from station import build as station
    {23:diner,24:rink,26:station}[number](G(kit))
