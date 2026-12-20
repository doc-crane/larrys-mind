"""MAP05 O'Hare art. Texture names for ohare.py, and (run as a script) the
painter that writes them straight into indexed/textures.

It uses the Chapter 1 pipelines so the terminal looks like the rest of the
game: surfaceart.py's lit height-map materials (about 255 colours each, grit
and grime), goldart.py's Doom-style hint panels. Final wayfinding and illustrated
check-in bays are independent of this legacy material generator.
Run it with: python -I ohareart.py   (after goldart.py and surfaceart.py)
"""
# ----------------------------------------------------------------- names
CONC = WALK = DECK = 'LMCONC'
APRON, BLAST = 'OHAPRN', 'OHBLST'
JET, JETTOP, JETNOSE, JETTAIL, ENGINE = 'OH737', 'OH737T', 'OH737N', 'OH737A', 'OHENG'
STEP, AIRSTAIR = 'OHSTEP', 'RMPIPE'
CABINF, CABIN, COCKPIT = 'OHCARP2', 'OHCEIL', 'OHCKPT'
TUG, TUGTOP, CART, CARTTOP = 'OHTUG', 'RMDECK', 'OHCART', 'OHBAGS'
TERRAZZO, CEIL, WALL, WALL2 = 'OHTERZ', 'OHCEIL', 'OHWALL', 'OHWALL2'
CARPET, CARPET2, TILE = 'OHCARP', 'OHCARP2', 'WFTILE'
GLASS, OFFICEDOOR, JETDOOR = 'OHGLASS', 'OHODOOR', 'OHJDOOR'
BELT, CAROUSEL, HUB, FLAPS, WIRE = 'OHBELT', 'OHCARS', 'OHHUB', 'OHFLAP', 'OHWALL'
LITPAD, COUNTERTOP, COUNTER, SCALE, SCALETOP = 'OHPAD', 'OHCTOP', 'OHCNTR', 'OHCARS', 'OHHUB'
GRATE, BOARD = 'OHGRATE', 'OHFIDS'
CHECKIN, POSTERS, SCALES, AGENTS = 'OHUNITED', 'OHPOSTER', 'OHCHECK', 'OHAGENT'
TUGEND, SIGN_ROOM, SIGN_BACK, SIGN_TUNNEL = 'OHTUGEND', 'OHGATE17', 'OHSC17L', 'OHSCWAY'
XRAY, ARCH, ARCHTOP = 'OHXRAY', 'OHARCH', 'OHCEIL'
SEAT, SEATS = 'OHSEAT', 'OHSEATS'
SHELF, SHELFHINT = 'OHSHELF', 'OHSHLFH'
WOOD, BARWALL, BARFRONT = 'WFOAK', 'OHBARW', 'OHBARF'
SMOKEWALL = 'OHSMOKE'
TUNNELF, NEONCEIL, NEON, WALKWAY, WALKSIDE = 'OHTUNF', 'OHNEONC', 'OHNEON', 'OHWALKW', 'OHCARS'
WINDOW, PODIUM, MAKEUP = 'OHWIND', 'OHPOD', 'OHMKUP'
HINT, GOLDHINT = 'OHHS1', 'OHHNT'
SIGN_CLAIM, SIGN_ARRIVALS, SIGN_TICKET_UP, SIGN_TICKET = 'OHSCLM', 'OHSARR', 'OHSTKU', 'OHSTKT'
SIGN_SECURITY, SIGN_CLAIM_DN, SIGN_GATES, SIGN_B = 'OHSSEC', 'OHSCLD', 'OHSGTS', 'OHSB'
SIGN_DUTYFREE, SIGN_C, SIGN_C17, SIGN_MAKEUP = 'OHSDF', 'OHSC', 'OHSC17', 'OHSMKP'

# Final signs and keyed doors come from the terminal importer, outside the legacy painter.


if __name__ == '__main__':
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import terminalart
    terminalart.ohare()
