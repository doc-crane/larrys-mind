"""Check the built world sprites against their source masks and registration."""
from io import BytesIO
from pathlib import Path
from struct import unpack
import sys
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.append(str(Path(__file__).resolve().parents[2] / '.build' / 'deps'))
from PIL import Image
import pixelart


def check_mask(package, key, original, scale):
    size = tuple(n * scale for n in original.size)
    alpha = original.convert('RGBA').getchannel('A')
    reference = alpha.resize(size, Image.Resampling.BICUBIC)
    if Path(key).stem[:4] not in pixelart.SOFT_EDGES | {'NRLM'}:
        reference = reference.point([0] * 128 + [255] * 128)
    with Image.open(BytesIO(package.read(key))) as sprite:
        assert sprite.size == size, key
        assert sprite.convert('RGBA').getchannel('A').tobytes() == reference.tobytes(), key


def verify(path):
    with ZipFile(path) as package:
        count = 0
        for stem, image in pixelart.base_patches(Path('../Engine/freedoom2.wad')):
            scale = 2 if stem[:4] in {'BAL1', 'BAR1', 'BEXP'} else 4
            check_mask(package, 'hires/' + stem + '.png', image, scale)
            count += 1
        for source in sorted(Path('indexed/sprites').glob('*.png')):
            stem = source.stem
            family = stem[:4]
            if family not in pixelart.DETAIL | pixelart.SCENERY | pixelart.SOFT_EDGES:
                continue
            key = 'sprites/' + source.name
            data = package.read(key)
            with Image.open(source) as image:
                anchor = image.height - (1 if family == 'RMPL' else 2)
                if stem == 'LMILH0':
                    anchor = image.height - 16
                if family in {'LMPF', 'LMRS'}:
                    anchor = image.height // 2
                assert data[37:41] == b'grAb', key
                assert unpack('>ii', data[41:49]) == (image.width // 2, anchor), key
                if family in pixelart.DETAIL | pixelart.SOFT_EDGES or stem in pixelart.FOLIAGE:
                    assert data[:33] + data[53:] == source.read_bytes(), key
                    check_mask(package, 'hires/' + source.name, image, 3 if family == 'LMWF' else 2)
                else:
                    check_mask(package, key, image, 1)
            count += 1
        for name in pixelart.GROUND:
            key = 'textures/' + name + '.png'
            with Image.open('indexed/' + key) as original, Image.open(BytesIO(package.read(key))) as tile:
                assert tile.size == original.size, key
                assert tile.convert('RGBA').getchannel('A').getextrema() == (255, 255), key
        maps = [package.read(f'maps/MAP{i:02d}.wad') for i in range(1, 28)]
        assert all(b'texturefloor="ILPLANK"' not in m for m in maps)
        for name, image in pixelart.floor_art():
            assert package.read('textures/' + name + '.png') == pixelart.png(image), name
            assert any(f'texturefloor="{name}"'.encode() in m for m in maps), name
        print(path, count, 'world sprite masks verified, 27 maps checked for floor materials')


if __name__ == '__main__':
    for archive in sys.argv[1:] or ['../LarrysMind.pk3']:
        verify(archive)
