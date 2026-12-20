"""Build-time packing for large, game-ready artwork."""
from io import BytesIO

from PIL import Image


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


def pack_panorama(key, data):
    """Fit the updater limit without resizing wall art or touching the source PNGs."""
    with Image.open(BytesIO(data)) as image:
        if (image.width < 600 or image.width <= image.height or
                image.mode != 'RGB' or image.info.keys() - {'dpi'}):
            return key, data
        image.load()
        if image.private_chunks:
            return key, data
        output = BytesIO()
        image.save(output, 'JPEG', quality=96, subsampling=0, optimize=True)
        if output.tell() < len(data):
            return key[:-4] + '.jpg', output.getvalue()
    return key, data
