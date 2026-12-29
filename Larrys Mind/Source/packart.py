"""Build-time packing for large, game-ready artwork."""
from io import BytesIO

from PIL import Image
from pixelart import backdrop


MIN_IMAGE_BYTES = 48_000
# Opaque 4x walls are stored as high-quality WebP: their film grain defeats
# lossless packing. Wide pictures from other tools keep the JPEG path below,
# except the ones painted by bowlart.py, driveart.py, houseart.py and videoart.py.
PAINTED = ('PK', 'DI', 'HM', 'CV', 'IP', 'SV', 'SQ', 'OS', 'TW', 'CC', 'DN', 'WX', 'BG', 'OR', 'GS')
ART_FOLDERS = {'graphics', 'hires', 'textures'}


def compact_art(data):
    """Preserve tagged and indexed PNGs, including Doom's grAb offsets."""
    if len(data) < MIN_IMAGE_BYTES:
        return data
    with Image.open(BytesIO(data)) as image:
        image.load()
        if image.mode not in ('RGB', 'RGBA') or image.info.keys() - {'dpi'} or image.private_chunks:
            return data

        options = {'dpi': image.info['dpi']} if 'dpi' in image.info else {}
        # An opaque PNG can store the same colors without a constant alpha channel.
        if image.mode == 'RGBA' and image.getextrema()[3] == (255, 255):
            image = image.convert('RGB')
        output = BytesIO()
        image.save(output, 'PNG', optimize=True, **options)
    return output.getvalue() if output.tell() < len(data) else data


def pack_covered(data):
    """Shrink a base texture that a hires replacement always covers.

    The engine only takes the size and name from the base. Keep a readable
    copy at the same dimensions, in case a renderer ever skips the hires art.
    Masked art, tagged PNGs and offsets are left alone.
    """
    with Image.open(BytesIO(data)) as image:
        image.load()
        if ('transparency' in image.info or image.private_chunks or
                image.mode not in ('P', 'RGB', 'RGBA') or
                image.mode == 'RGBA' and image.getextrema()[3] != (255, 255)):
            return None
        output = BytesIO()
        image.convert('RGB').save(output, 'WEBP', quality=60, method=6)
    return output.getvalue() if output.tell() < len(data) else None


def pack_art(key, data):
    """Use lossless WebP for large opaque artwork when it saves space.
    The bundled engine looks up these textures by stem. Keep offsets,
    transparency, palettes and special PNG chunks in their original format.
    """
    if len(data) < MIN_IMAGE_BYTES:
        return key, data
    with Image.open(BytesIO(data)) as image:
        image.load()
        if image.info.keys() - {'dpi'} or image.private_chunks:
            return key, data
        panorama = image.mode == 'RGB' and image.width >= 600 and image.width > image.height
        if (key.startswith('hires/') and (key[6:8] in PAINTED or not panorama) and
                image.info.get('transparency') is None and image.mode in ('P', 'RGB')):
            output = BytesIO()
            image.convert('RGB').save(output, 'WEBP', quality=92, method=6)
            if output.tell() < len(data):
                return key[:-4] + '.webp', output.getvalue()
        # Keep the full-resolution, 4:4:4 panorama encoding used on main.
        # This budget leaves room for the complete radio track and new maps.
        if key.startswith('hires/') and panorama:
            jpg = BytesIO()
            backdrop(image).save(jpg, 'JPEG', quality=96, subsampling=0, optimize=True)
            if jpg.tell() < len(data):
                return key[:-4] + '.jpg', jpg.getvalue()
        if image.mode == 'RGBA' and image.getextrema()[3] == (255, 255):
            image = image.convert('RGB')
        if image.mode == 'RGB':
            output = BytesIO()
            image.save(output, 'WEBP', lossless=True, method=6, exact=True)
            if output.tell() < len(data):
                with Image.open(output) as decoded:
                    if decoded.size != image.size or decoded.convert('RGB').tobytes() != image.tobytes():
                        raise ValueError('Lossless round trip failed for ' + key)
                return key[:-4] + '.webp', output.getvalue()
    return key, compact_art(data)
