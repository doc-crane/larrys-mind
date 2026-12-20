"""Build-time packing for large, game-ready artwork."""
from io import BytesIO

from PIL import Image
from pixelart import backdrop


MIN_IMAGE_BYTES = 48_000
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
        # Keep the full-resolution, 4:4:4 panorama encoding used on main.
        # This budget leaves room for the complete radio track and new maps.
        if (key.startswith('hires/') and image.mode == 'RGB' and
                image.width >= 600 and image.width > image.height):
            jpg = BytesIO()
            backdrop(image).save(jpg, 'JPEG', quality=96, subsampling=0, optimize=True)
            if jpg.tell() < len(data):
                return key[:-4] + '.jpg', jpg.getvalue()
        if image.mode == 'RGBA' and image.getextrema()[3] == (255, 255):
            image = image.convert('RGB')
        if image.mode == 'RGB':
            output = BytesIO()
            image.save(output, 'WEBP', lossless=True, method=4, exact=True)
            if output.tell() < len(data):
                with Image.open(output) as decoded:
                    if decoded.size != image.size or decoded.convert('RGB').tobytes() != image.tobytes():
                        raise ValueError('Lossless round trip failed for ' + key)
                return key[:-4] + '.webp', output.getvalue()
    return key, compact_art(data)
