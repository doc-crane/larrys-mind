"""Render world art for the PK3. Never write into the artist's indexed tree."""
from io import BytesIO
from pathlib import Path
from struct import unpack

import numpy as np
from PIL import Image, ImageFilter, ImageFont


# Use the original lump for the physical size and offsets. UZDoom substitutes
# only the pixels from hires/. Exclude first-person weapons and player graphics.
IWAD_FAMILIES = """
    SHEL SBOX AMMO CLIP ROCK BROK CELL CELP BPAK STIM MEDI ARM1 ARM2 BON1 BON2
    SOUL MEGA PINV PINS SUIT PMAP PVIS PSTR BAL1 BAR1 BEXP
""".split()
DETAIL = set("""
    RKEY BKEY YKEY LMWF C2BC C2BN C2GB C3PT HCBO HCPR HCRM HCSP
    MTSS MTTR RGST LMES LMCH LMGP LMCN LMGC RFCK C2TL C2NL LMZP LMPF LMRS
""".split())
FOLIAGE = {'RMPLA0', 'RMPLB0', 'LMILB0', 'LMILC0'}
SCENERY = {'RMPL', 'LMIL', 'RGRS', 'LMPW', 'NRPC', 'NRLM', 'NRGT', 'NRTL',
           'NRPN', 'RFST', 'WFPM', 'C2FA', 'C2GU'}
SOFT_EDGES = {'HCPN', 'HCBL', 'LMLP'}
GLOW = {'BAL1', 'BEXP', 'LMZP', 'LMPF', 'LMRS', 'RFST'}
GROUND = set("""
    ILROAD ILGRASS ROBCARP RFGRASS LOCARP LOCARPR WFCARP OHCARP OHCARP2
    LMGRAVL LOCEIL OHCEIL WFCEIL LMCONC OHAPRN ROGRAN MTSAND LMGOLDF
    ILWHITE ILYELLOW TXCHECK
""".split())


def base_patches(wad):
    """Read the small column-format patches from the bundled Freedoom 0.13."""
    with wad.open('rb') as stream:
        magic, count, offset = unpack('<4sII', stream.read(12))
        if magic != b'IWAD':
            raise ValueError(f'Bad IWAD header in {wad}')
        stream.seek(offset)
        entries = {}
        for _ in range(count):
            pos, size, name = unpack('<II8s', stream.read(16))
            entries[name.rstrip(b'\0').decode('ascii')] = pos, size
        stream.seek(entries['PLAYPAL'][0])
        palette = np.frombuffer(stream.read(768), np.uint8).reshape(256, 3)
        for family in IWAD_FAMILIES:
            if family + 'A0' not in entries:
                raise ValueError(f'Missing {family} in {wad}')
            for stem, (pos, size) in entries.items():
                if len(stem) != 6 or stem[:4] != family or stem[5] != '0':
                    continue
                stream.seek(pos)
                patch = BytesIO(stream.read(size))
                w, h, _, _ = unpack('<HHhh', patch.read(8))
                if not (0 < w <= 128 and 0 < h < 255):
                    raise ValueError(f'Unexpected patch dimensions for {stem}')
                pixels = np.zeros((h, w, 4), np.uint8)
                for x, col in enumerate(unpack(f'<{w}I', patch.read(4*w))):
                    patch.seek(col)
                    while (y := patch.read(1)[0]) != 255:
                        length, _ = patch.read(2)
                        indices = np.frombuffer(patch.read(length), np.uint8)
                        pixels[y:y+length, x, :3] = palette[indices]
                        pixels[y:y+length, x, 3] = 255
                        patch.read(1)
                yield stem, Image.fromarray(pixels)


def neighbors(a, wrap=False):
    padded = np.pad(a, 1, mode='wrap' if wrap else 'constant')
    return (padded[:-2, 1:-1], padded[1:-1, :-2],
            padded[2:, 1:-1], padded[1:-1, 2:])


def shell_label(rgb):
    """Follow the original six gold letters at four times the resolution.

    Each S only has four rows on the box. Resampling closes both counters.
    Use the same face, stripe and red stock with a one-pixel embossed edge.
    """
    letters = {
        'S': (15, 16, 16, 14, 1, 1, 30),
        'H': (17, 17, 17, 31, 17, 17, 17),
        'E': (31, 16, 16, 30, 16, 16, 31),
        'L': (16, 16, 16, 16, 16, 16, 31),
    }
    ink = np.array([[bool(row & bit) for bit in (16, 8, 4, 2, 1)]
                    for ch in 'SHELLS' for row in letters[ch]])
    ink = ink.reshape(6, 7, 5).transpose(1, 0, 2)
    ink = np.pad(ink, ((0, 0), (0, 0), (0, 2))).reshape(7, 42)
    ink = ink.repeat(2, axis=0).repeat(2, axis=1)
    rgb[22:42, 42:130] = rgb[18:19, 42:130]
    rgb[25:39, 47:131][ink] = (49, 11, 13)
    gold = rgb[24:38, 46:130]
    gold[ink] = (227, 155, 55)
    top, _, bottom, _ = neighbors(ink)
    gold[ink & ~top] = (255, 220, 126)
    gold[ink & ~bottom] = (177, 94, 29)


def enamel(rgb, mask, stem):
    """Reflect a strip of sky across the existing paint, dial and hardware."""
    y, x = np.indices(mask.shape)
    h, w = mask.shape
    u, v = x / w, y / h
    along = u + .38 * v
    shine = np.maximum(0, 1 - abs(along - .53) * 7)
    glint = np.maximum(0, 1 - abs(along - .42) * 55)
    light = 12 - v * 30 + shine * 34 + glint * 23
    if stem.startswith('NRPC'):
        radius = np.hypot(x - 64, y - 53)
        dial = radius < 29
        light[dial] = 10 - 45 * (radius[dial] / 29)**6 + 14 * shine[dial]
        light += (abs(radius - 32) < 1) * (53 - y) * 1.4
    if stem.startswith('NRTL'):
        # Round off the receiver and leave a cast shadow under its grips.
        light += 48 * np.exp(-((y - 6) / 3)**2) - 32 * np.exp(-((y - 14) / 3)**2)
        light += 23 * np.exp(-((x - 14) / 4)**2)
    if stem.startswith('NRLM') and stem[4] in 'ABF':
        radius = np.hypot(x - 64, y - 48)
        light += np.where(radius < 32, 28 - radius * 1.7, 0)
    # Each color boundary gets a narrow highlight and a darker reverse edge.
    relief = rgb.mean(axis=2) * mask
    top, left, bottom, right = neighbors(relief)
    light += np.clip((bottom + right - top - left) * .23, -42, 42)
    rgb += (light * np.clip(relief / 75, .1, 1))[:, :, None]


def caution_label(rgb, scale):
    """Typeset the original legend with the same Anton face at output size."""
    y, x = np.indices(rgb.shape[:2]) / scale
    width = 7 + y * .162
    band = (y >= 24) & (y < 46) & (abs(x - 18) < width)
    rgb[band] = (248, 195, 18)
    for text, center, pt in [('CAUTION', 29, 6), ('WET FLOOR', 39, 5)]:
        font = ImageFont.truetype('fonts/Anton-Regular.ttf', pt * scale)
        ink = font.getmask(text, 'L')
        w, h = ink.size
        a = np.asarray(ink).reshape(h, w, 1) / 255
        left, top = 18 * scale - w // 2, center * scale - h // 2
        face = rgb[top:top+h, left:left+w]
        face[:] = face * (1 - a) + np.array([28, 19, 21]) * a


def cutout(image, scale, stem):
    """Reconstruct small contours, then light the cutout from upper left."""
    size = tuple(n * scale for n in image.size)
    image = image.convert('RGBA')
    family = stem[:4]
    soft = family in SOFT_EDGES or family == 'NRLM'
    if not soft and any(0 < a < 255 for _, a in image.getchannel('A').getcolors()):
        raise ValueError('Cutout treatment requires binary transparency')
    # Resample premultiplied so transparent matte colors cannot bleed.
    rgba = np.asarray(image.resize(size, Image.Resampling.BICUBIC))
    rgb = rgba[:, :, :3].astype(np.float32)
    mask = rgba[:, :, 3] >= (1 if soft else 128)
    if scale > 1:
        # Restore a short, hard step through the center of each color ramp.
        # Thin diagonals and bright trim disappear with cubic sampling alone.
        nearest = np.asarray(image.resize(size, Image.Resampling.NEAREST))
        inside = nearest[:, :, 3] > 0
        rgb[inside] += .28 * (nearest[inside, :3] - rgb[inside])
        if scale == 4:
            broad = np.asarray(image.resize(size, Image.Resampling.BILINEAR))
            rgb += .94 * (rgb - broad[:, :, :3])
    luma = rgb @ np.array([.27, .60, .13], np.float32)
    n, w, s, e = neighbors(luma * mask)
    up, left, down, right = neighbors(mask)
    # Tight highlights on stamped metal and small folds, with a cooler ink
    # along the lower edge. Keep the darks colored and bright cues legible.
    relief = luma - (n + w + s + e) * .25
    light = np.clip(relief * (1.35 if scale > 1 else .48), -32, 32)
    light += np.clip((s + e - n - w) * .10, -14, 14)
    if family not in GLOW:
        light[~up | ~left] += 12
        light[~down | ~right] -= 30
        rgb[~down | ~right] *= .73
    rgb += light[:, :, None]
    rgb += np.clip((luma - 80) / 80, -1, 1)[:, :, None] * [6, 1, -6]
    if family == 'LMWF':
        caution_label(rgb, scale)
    if family in {'NRPC', 'NRGT', 'NRLM', 'NRTL', 'LMES', 'LMWF'}:
        enamel(rgb, mask, stem)
    if family == 'LMPW':
        # Borrow the actual lumber grain for the cylindrical service pole.
        with Image.open('indexed/hires/BWDECK.png') as deck:
            wood = np.asarray(deck.convert('RGB'), np.float32)[46:59, :192].transpose(1, 0, 2)
        cylinder = np.sin(np.linspace(.2, 3.3, 13)) * .60 + .31
        rgb[8:200, 83:96] = wood * cylinder[None, :, None]
    if family == 'RFST':
        # Preserve the wire silhouette. Catch the light on the front of the posts.
        y, x = np.indices(mask.shape)
        posts = mask & (y > 26) & ((x < 10) | (x > 242))
        rgb[posts] += np.array([8, 87, 39, -16])[x[posts] % 4, None]
    if stem == 'SBOXA0' and size == (136, 52):
        shell_label(rgb)
    # Reserve index 255 for transparent pixels. A stable, undithered ramp
    # avoids a screen of moving speckles as the sprite approaches the camera.
    rgb[~mask] = 0
    if soft:
        # Preserve the actual moving alpha, including halos on the route lamps.
        result = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8))
        result.putalpha(Image.fromarray(rgba[:, :, 3]))
        return result
    result = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)).quantize(
        255, dither=Image.Dither.NONE)
    # PNG tRNS is truncated to the actual PLTE length by the encoder.
    result.putpalette(result.getpalette() + [0] * (768 - len(result.getpalette())))
    result.paste(255, mask=Image.fromarray(~mask))
    result.info['transparency'] = 255
    return result


def ground(image):
    """Subdue isolated flecks between the larger clusters, across tile seams."""
    rgb = np.asarray(image.convert('RGB'), dtype=np.float32)
    for channel in rgb.transpose(2, 0, 1):
        local = sum(neighbors(channel, wrap=True)) * .25
        channel += np.clip((local - channel) * .34, -14, 14)
    return Image.fromarray(rgb.astype(np.uint8)).quantize(256, dither=Image.Dither.NONE)


def floor_art():
    """Register a single motif per platform, with the sector center at its hub."""
    with Image.open('indexed/textures/WFWOOD.png') as wood:
        grain = np.asarray(wood.convert('L'), np.float32) - 90
    for name, paint in [('HCGREEN', (20, 97, 63)), ('HCGOLD', (234, 169, 52))]:
        boards = paint + grain[:, :, None] * .46
        yield name, Image.fromarray(np.clip(boards, 0, 255).astype(np.uint8))

    for name, size, radius in [('HCREEL', 256, 117), ('HCAMP', 320, 151),
                               ('HCRECORD', 256, 98)]:
        y, x = np.indices((size, size)) - size / 2
        r = np.hypot(x, y) / radius
        angle = np.arctan2(y, x)
        gleam = np.cos(angle + .64)**12
        grooves = np.sin(r * 132) * 4
        base = np.array([24, 20, 36]) + (grooves + gleam * 34)[:, :, None]
        if name == 'HCRECORD':
            base[r > .91] = (75, 17, 43)
            base[(r > .88) & (r < .91)] = (203, 121, 52)
            base[r < .34] = (193, 50, 79)
            base[r < .27] = (247, 184, 81)
            base[r < .065] = (26, 15, 30)
        else:
            # Recessed red rings retain the objective color at approach distance.
            for ring in (.36, .51, .79):
                d = abs(r - ring)
                base[d < .065] = (11, 7, 14)
                base[d < .044] = (155, 19, 25)
                base[d < .029] = (248, 47, 20)
                base[d < .011] = (255, 146, 62)
            base[r > .88] = (56, 51, 63)
            base[(r > .90) & (r < .92)] = (151, 137, 121)
            studs = (abs(r - .86) < .018) & (np.cos(angle * 16) > .96)
            base[studs] = (230, 184, 117)
        yield name, Image.fromarray(base.astype(np.uint8)).quantize(192, dither=Image.Dither.NONE)


def backdrop(image):
    """Reduce single-pixel glints in large illuminated facades before encoding."""
    return Image.blend(image, image.filter(ImageFilter.BoxBlur(1)), .35)


def png(image):
    out = BytesIO()
    image.save(out, 'PNG', optimize=True)
    return out.getvalue()


def finish(path, data):
    if path.parent.name == 'sprites' and path.stem[:4] in SCENERY and path.stem not in FOLIAGE:
        with Image.open(BytesIO(data)) as image:
            return png(cutout(image, 1, path.stem))
    if path.parent.name == 'textures' and path.stem in GROUND:
        with Image.open(BytesIO(data)) as image:
            return png(ground(image))
    return data


def world_art():
    for name, image in floor_art():
        yield 'textures/' + name + '.png', png(image)
    for stem, image in base_patches(Path('../Engine/freedoom2.wad')):
        scale = 2 if stem[:4] in {'BAL1', 'BEXP', 'BAR1'} else 4
        yield 'hires/' + stem + '.png', png(cutout(image, scale, stem))
    for path in sorted(Path('indexed/sprites').glob('*.png')):
        if path.stem[:4] in DETAIL | SOFT_EDGES or path.stem in FOLIAGE:
            with Image.open(path) as image:
                scale = 3 if path.stem[:4] == 'LMWF' else 2
                yield 'hires/' + path.name, png(cutout(image, scale, path.stem))
