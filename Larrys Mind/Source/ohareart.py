"""MAP05 O'Hare art. Texture names for ohare.py, and (run as a script) the
painter that writes them straight into indexed/textures.

It uses the Chapter 1 pipelines so the terminal looks like the rest of the
game: surfaceart.py's lit height-map materials (about 255 colours each, grit
and grime), goldart.py's Art.ps1-style wayfinding bands (black band, dashed
accent rails, the game's own big font) and its Doom-style hint panels.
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

# (name, text, accent, width): the overhead wayfinding, black and yellow like
# the real terminal's, in the Chapter 1 band style.
SIGNS = [(SIGN_CLAIM, 'BAGGAGE CLAIM', 'f8d040', 256), (SIGN_ARRIVALS, 'ARRIVALS', 'f8d040', 256),
         (SIGN_TICKET_UP, 'TICKETING  /  ALL GATES', 'f8d040', 768), (SIGN_TICKET, 'TICKETING', 'f8d040', 256),
         (SIGN_SECURITY, 'SECURITY >', 'f8d040', 256), (SIGN_CLAIM_DN, '< BAGGAGE CLAIM', 'f8d040', 384),
         (SIGN_GATES, 'GATES B + C', 'f8d040', 256), (SIGN_B, 'CONCOURSE B  B1-B22', 'f8d040', 512),
         (SIGN_DUTYFREE, 'DUTY FREE', '7fe0e0', 256), (SIGN_C, 'CONCOURSE C  C1-C32', 'f8d040', 512),
         (SIGN_C17, 'GATE C17  >', 'f8d040', 512), (SIGN_MAKEUP, 'BAGGAGE MAKEUP', 'ff9040', 256)]


if __name__ == '__main__':
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import terminalart
    terminalart.ohare()
