"""Dead Air. MAP23 is diner.py, MAP24 rink.py, MAP25 club.py, MAP26 station.py and MAP27 dating.py."""
from importlib import import_module
from gridkit import G


def build(kit,number):
    import_module({23:'diner',24:'rink',25:'club',26:'station',27:'dating'}[number]).build(G(kit))
