"""Pack Larry's Mind into a folder and ZIP for any ordinary web host.

  python web/build_web.py --game LarrysMind.pk3 --iwad freedoom2.wad --engine path/to/engine

The engine folder holds gzdoom.js, gzdoom.wasm, gzdoom.data and pvdraw.js (see
README.md). The licensed Tempo radio song is left out unless --keep-radio is
given; the car radio then plays the MIDI version. Output: web/dist and web/LarrysMind-Web.zip.
"""
import argparse
import hashlib
import io
import json
import shutil
import struct
import zipfile
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / 'Larrys Mind' / 'Source'
PART = 16 * 1024 * 1024
SONG = 'sounds/crossroads.mp3'
MAP_LUMPS = {b'THINGS', b'LINEDEFS', b'SIDEDEFS', b'VERTEXES', b'SEGS', b'SSECTORS', b'NODES',
             b'SECTORS', b'REJECT', b'BLOCKMAP', b'BEHAVIOR', b'SCRIPTS'}


def without_song(data):
    source, output = zipfile.ZipFile(io.BytesIO(data)), io.BytesIO()
    with zipfile.ZipFile(output, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as target:
        for item in source.infolist():
            if item.filename == SONG:
                continue
            body = source.read(item)
            if item.filename == 'SNDINFO':
                body = b''.join(row for row in body.splitlines(keepends=True) if SONG.encode() not in row)
            target.writestr(item, body, compress_type=item.compress_type)
    return output.getvalue()


def without_maps(data):
    """Drop Freedoom's levels. MAP01 stays because the engine uses it to identify the file."""
    kind, count, directory = struct.unpack_from('<4sii', data)
    body, lumps, skipping = bytearray(12), [], False
    for n in range(count):
        offset, size, name = struct.unpack_from('<ii8s', data, directory + 16 * n)
        clean = name.rstrip(b'\0')
        if clean[:3] == b'MAP' and clean[3:].isdigit():
            skipping = clean != b'MAP01'
        elif clean not in MAP_LUMPS:
            skipping = False
        if not skipping:
            lumps.append((len(body), size, name))
            body += data[offset:offset + size]
    struct.pack_into('<4sii', body, 0, kind, len(lumps), len(body))
    return bytes(body) + b''.join(struct.pack('<ii8s', *lump) for lump in lumps)


def main():
    options = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    options.add_argument('--game', type=Path, required=True)
    options.add_argument('--iwad', type=Path, required=True)
    options.add_argument('--engine', type=Path, required=True)
    options.add_argument('--out', type=Path, default=HERE / 'dist')
    options.add_argument('--keep-radio', action='store_true', help='Include the Tha Crossroads recording')
    options = options.parse_args()

    game = options.game.read_bytes()
    if not options.keep_radio:
        game = without_song(game)
    out = options.out
    if out.exists():
        if not (out / 'manifest.json').is_file():
            raise SystemExit(f'{out} exists and is not a web build. Choose another --out.')
        shutil.rmtree(out)
    (out / 'files').mkdir(parents=True)
    (out / 'engine').mkdir()

    def entry(url, data):
        return {'url': url, 'size': len(data), 'hash': hashlib.sha256(data).hexdigest()[:12]}

    def split(name, data):
        parts = []
        for n, start in enumerate(range(0, len(data), PART)):
            url, piece = f'files/{name}.{n:02}.part', data[start:start + PART]
            (out / url).write_bytes(piece)
            parts.append(entry(url, piece))
        return {'name': name, 'size': len(data), 'parts': parts}

    def copy(source, url):
        data = source.read_bytes()
        (out / url).write_bytes(data)
        return entry(url, data)

    manifest = {
        'files': [split('gzdoom.wasm', (options.engine / 'gzdoom.wasm').read_bytes()),
                  split('gzdoom.data', (options.engine / 'gzdoom.data').read_bytes()),
                  split('freedoom2.wad', without_maps(options.iwad.read_bytes())),
                  split('LarrysMind.pk3', game)],
        'script': copy(options.engine / 'gzdoom.js', 'engine/gzdoom.js'),
        # Many web hosts refuse to serve .ini files, so it goes out as .txt.
        'config': copy(HERE / 'site' / 'web.ini', 'settings.txt'),
    }
    page = (HERE / 'site' / 'index.html').read_text(encoding='utf-8')
    for source, url in [(options.engine / 'pvdraw.js', 'engine/pvdraw.js'), (HERE / 'site' / 'play.js', 'play.js')]:
        item = copy(source, url)
        page = page.replace(f'src="{url}"', f'src="{url}?v={item["hash"]}"')
    (out / 'index.html').write_text(page, encoding='utf-8')
    copy(HERE / 'site' / 'htaccess', '.htaccess')
    copy(SOURCE / 'fonts' / 'Anton-Regular.ttf', 'Anton-Regular.ttf')
    copy(HERE / 'CREDITS.txt', 'CREDITS.txt')
    if options.keep_radio:
        with open(out / 'CREDITS.txt', 'a', encoding='utf-8') as credits:
            credits.write('\nMusic\n  Tempo radio: "Tha Crossroads" by Bone Thugs-N-Harmony, used under license.\n')
    shutil.copytree(HERE / 'licenses', out / 'licenses')
    with zipfile.ZipFile(options.game) as pk, Image.open(io.BytesIO(pk.read('graphics/LMTITLE.png'))) as title:
        title.crop((0, 0, 800, 450)).save(out / 'title.png', optimize=True)   # without PRESS ANY KEY
    (out / 'manifest.json').write_text(json.dumps(manifest, indent=1))

    archive = HERE / 'LarrysMind-Web.zip'
    with zipfile.ZipFile(archive, 'w', zipfile.ZIP_STORED) as pack:
        for file in sorted(out.rglob('*')):
            if file.is_file():
                pack.write(file, 'larrys-mind/' + file.relative_to(out).as_posix())
    print(f'{out}\n{archive}  {archive.stat().st_size / 1048576:.0f} MB')


if __name__ == '__main__':
    main()
