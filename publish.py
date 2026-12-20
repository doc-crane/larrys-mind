"""Build and publish Larry's Mind. Double-click PUBLISH UPDATE.cmd on Windows."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time
from zipfile import BadZipFile, ZipFile

ROOT = Path(__file__).resolve().parent
os.chdir(ROOT)
GAME = Path('Larrys Mind')
SRC = GAME / 'Source'
PK3 = GAME / 'LarrysMind.pk3'
# Already-installed launchers only replace game data and the version stamp.
# These limits must remain compatible even if a future updater changes.
UPDATE_LIMIT = 100 * 1024 * 1024
UPDATE_REQUIRED = {'MAPINFO', 'ZSCRIPT', 'maps/MAP01.wad', 'maps/MAP02.wad',
                   'maps/MAP03.wad', 'maps/MAP04.wad'}
STAMP = GAME / 'VERSION.txt'
ZIP = Path('.build/LarrysMind-Windows.zip')
REPO = 'doc-crane/larrys-mind'
HOME = 'https://github.com/' + REPO
LINK = HOME + '/releases/latest/download/' + ZIP.name
PUBLIC = ['README.md', 'PUBLISHING.md', 'PUBLISH UPDATE.cmd', 'publish.py',
          '.gitignore', 'Elk Grove Village.png', 'Visiting Arizona.png',
          'Woodfield Mall.png', 'Rose Garden Cafe.png', 'Rotary Fest.png',
          'Ford Tempo.png', 'Gold Room.png']


def require(condition, message):
    if not condition:
        raise ValueError(message)


def output(*args):
    return subprocess.check_output(args, encoding='utf-8').strip()


def api(path, *args):
    return json.loads(output('gh', 'api', 'repos/' + REPO + '/releases' + path, *args))


def run(*args):
    subprocess.run(args, check=True)


def digest(path):
    with path.open('rb') as stream:
        return 'sha256:' + hashlib.file_digest(stream, 'sha256').hexdigest()


def version(tag):
    require(re.fullmatch(r'v[0-9]{1,6}\.[0-9]{1,6}\.[0-9]{1,6}', tag),
            'Installed updaters cannot read release tag ' + tag)
    return tuple(map(int, tag[1:].split('.')))


def check_update_size(size):
    require(0 < size <= UPDATE_LIMIT,
            f'Installed launchers reject a {size:,}-byte update. '
            f'Keep LarrysMind.pk3 between 1 and {UPDATE_LIMIT:,} bytes.')


def check_update(path):
    require(path.name == 'LarrysMind.pk3', 'Installed launchers require LarrysMind.pk3.')
    size = path.stat().st_size
    check_update_size(size)
    with ZipFile(path) as z:
        names = set(z.namelist())
        require(len(names) == len(z.infolist()), 'Duplicate game data entries.')
        missing = UPDATE_REQUIRED - names
        require(not missing, 'Updater requires ' + ', '.join(sorted(missing)))
        maps = re.findall(rb'(?im)^\s*map\s+(MAP[0-9]+)\b', z.read('MAPINFO'))
        required = UPDATE_REQUIRED | {'maps/' + m.decode().upper() + '.wad' for m in maps}
        require(maps and all(n in names and z.getinfo(n).file_size for n in required),
                'Missing or empty game data. Check MAPINFO, ZSCRIPT and the playable maps.')
        require(z.testzip() is None, 'Game data failed CRC verification.')
    print(f'Auto-update size {size:,} bytes, {UPDATE_LIMIT-size:,} bytes remaining.', flush=True)


def check_draft(release, tag, size, checksum):
    # The installed client reads the first matching asset on the latest release.
    require(release['draft'] and not release['prerelease'] and release['tag_name'] == tag,
            'Expected a stable draft with the new version tag.')
    matches = [a for a in release['assets'] if a['name'] == 'LarrysMind.pk3']
    require(len(matches) == 1, 'The draft needs exactly one LarrysMind.pk3.')
    item = matches[0]
    check_update_size(item['size'])
    require(item.get('state') == 'uploaded' and item['size'] == size and
            item.get('digest') == checksum, 'The updater asset is incomplete or changed.')


def source_files():
    """Keep editable files in Git. Only pick up new assets used by this build."""
    tracked = output('git', 'ls-tree', '-r', '-z', '--name-only', 'HEAD', '--', str(SRC))
    files = set(tracked.rstrip('\0').split('\0'))
    with ZipFile(PK3) as pack:
        for key in pack.namelist():
            if key.endswith(('.webp', '.jpg')):
                key = Path(key).with_suffix('.png').as_posix()
            folder = SRC / ('indexed' if key.endswith('.png') else 'mod')
            source = folder / key
            if source.is_file() and source.resolve().is_relative_to(folder.resolve()):
                files.add(source.as_posix())
    return sorted(files)


def verify(path):
    with ZipFile(path) as z:
        require(z.testzip() is None, 'ZIP validation failed.')
        require(not any(n.startswith('Larrys Mind/Source/') for n in z.namelist()),
                'Player ZIP contains editable sources.')
        for p in (PK3, STAMP, GAME/'Check for updates.exe', GAME/'PLAY LARRYS MIND.cmd',
                  GAME/'Engine/uzdoom.exe', GAME/'Engine/freedoom2.wad',
                  GAME/'Engine/licenses.zip', GAME/'Engine/Freedoom/COPYING.txt'):
            require(z.read(p.as_posix()) == p.read_bytes(), 'ZIP mismatch for ' + str(p))
        project = [f for f in z.namelist() if f.startswith('Larrys Mind/Engine/Freedoom/')
                   or f in ('Larrys Mind/Sprite Sheet.png', 'Larrys Mind/Engine/Defaults.ini',
                            'Larrys Mind/PLAY LARRYS MIND.cmd', 'Larrys Mind/READ ME.txt',
                            'Larrys Mind/VERSION.txt')]
    return PUBLIC + project + source_files()


def push(files, tag):
    # Stage only the approved project files, sources and game assets.
    # The list goes through stdin: Windows rejects a command line this long.
    subprocess.run(['git', '--literal-pathspecs', 'add', '--pathspec-from-file=-', '--pathspec-file-nul'],
                   input='\0'.join(files).encode('utf-8'), check=True)
    staged = set(output('git', 'diff', '--cached', '--name-only').splitlines())
    require(staged <= set(files), 'Unexpected staged files. Review git status before publishing.')
    if staged:
        run('git', 'commit', '-q', '-m', "Release Larry's Mind " + tag)
    head = output('git', 'rev-parse', 'HEAD')
    run('git', '-c', 'credential.helper=', '-c', 'credential.helper=!gh auth git-credential',
        'push', '-u', 'origin', 'main')
    return head


def upload(tag, head, note, draft, expected):
    if not draft:
        notes = (note + '\n\n[**Download for Windows x64**](' + HOME + '/releases/download/' +
                 tag + '/' + ZIP.name + ')\n\nExtract the entire ZIP and double-click '
                 '**PLAY LARRYS MIND.cmd**. No installation required.\n\n'
                 'With the automatic launcher, just start the game to update. '
                 'Players with the original v1.0.0 launcher need this Windows ZIP once. '
                 'The PK3 below is game data for the updater.')
        draft = api('', '--method', 'POST', '-f', 'tag_name=' + tag,
                    '-f', 'target_commitish=' + head, '-F', 'draft=true',
                    '-f', "name=Larry's Mind " + tag, '-f', 'body=' + notes)
        # The GitHub CLI finds draft uploads via the release list, which can lag.
        for attempt in range(10):
            if any(r['id'] == draft['id'] for r in api('')):
                break
            time.sleep(2)
        else:
            raise ValueError('GitHub is still indexing the draft. Retry in a minute.')
    require(draft['draft'] and draft['tag_name'] == tag, 'Unexpected draft. Check GitHub.')
    require(draft['target_commitish'] == head, 'Existing draft has a different commit. Review it on GitHub.')
    path = '/' + str(draft['id'])

    def assets(release):
        return {a['name']: (a['size'], a.get('digest')) for a in release['assets']}

    existing = assets(draft)
    require(existing.items() <= expected.items(), 'Conflicting draft assets. Review the draft on GitHub.')
    for p in (ZIP, PK3):
        if p.name not in existing:
            print('Uploading', p.name, flush=True)
            run('gh', 'release', 'upload', tag, str(p), '--repo', REPO)
    for attempt in range(6):
        candidate = api(path)
        if assets(candidate) == expected:
            check_draft(candidate, tag, *expected[PK3.name])
            break
        time.sleep(2)
    else:
        raise ValueError('Upload verification failed. The release remains a draft.')
    print('Both GitHub file sizes and SHA-256 checksums match. Publishing...', flush=True)
    published = api(path, '--method', 'PATCH', '-F', 'draft=false', '-f', 'make_latest=true')
    require(not published['draft'] and assets(published) == expected, 'Check release status on GitHub.')
    print('Published', published['html_url'], '\nShare this link:', LINK)


def main():
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--prepare', action='store_true', help='Only build and verify locally')
    mode.add_argument('--publish', action='store_true', help='Publish with default notes without prompting')
    parser.add_argument('--full-release', action='store_true', help='Allow a launcher or engine release even when game data is unchanged')
    parser.add_argument('--notes', help='Release summary for players')
    args = parser.parse_args()
    print("Building Larry's Mind...", flush=True)
    run(sys.executable, '-I', str(SRC/'build.py'))
    check_update(PK3)
    checked_pk3 = (PK3.stat().st_size, digest(PK3))
    ZIP.parent.mkdir(exist_ok=True)
    draft = None
    if not args.prepare:
        require(output('git', 'remote', 'get-url', '--push', 'origin') == HOME+'.git'
                and output('git', 'branch', '--show-current') == 'main', 'Check the project remote and branch.')
        require(output('gh', 'api', 'user', '--jq', '.login') == 'doc-crane', 'Sign in to GitHub CLI as doc-crane.')
        releases = api('?per_page=100')
        stable = [r for r in releases if not r['draft'] and not r['prerelease']]
        tag = 'v1.0.0'
        note = "Visit Arizona and Elk Grove Village, Illinois. Two levels and four enemies."
        if stable:
            latest = max(stable, key=lambda r: version(r['tag_name']))
            if not args.full_release and any(a['name'] == PK3.name and a.get('digest') == checked_pk3[1] for a in latest['assets']):
                print('Game data is already live at', latest['tag_name'], '\n', LINK)
                return
            major, minor, patch = version(latest['tag_name'])
            tag = f'v{major}.{minor}.{patch+1}'
            note = "Game update for Larry's Mind."
        version(tag)
        draft = next((r for r in releases if r['draft'] and r['tag_name'] == tag), None)
        print('Proposed release:', tag, 'on', HOME)
        note = args.notes or note
        if not args.publish:
            if not draft and not args.notes:
                note = input('Short note for players (Enter for default): ').strip() or note
            if input('Publish this public update? [y/N] ').strip().lower() not in ('y', 'yes'):
                print('Cancelled. Nothing was published.')
                return
        STAMP.write_bytes((tag[1:]+'\r\n').encode('ascii'))
    if not draft or not ZIP.exists():
        run(sys.executable, '-I', str(SRC/'package.py'))
        Path('Larrys Mind.zip').replace(ZIP)
    files = verify(ZIP)
    require((PK3.stat().st_size, digest(PK3)) == checked_pk3, 'Game data changed during packaging. Rebuild first.')
    print('Verified', ZIP, flush=True)
    if not args.prepare:
        expected = {ZIP.name: (ZIP.stat().st_size, digest(ZIP)), PK3.name: checked_pk3}
        head = push(files, tag)
        upload(tag, head, note, draft, expected)


if __name__ == '__main__':
    try:
        main()
    except (OSError, BadZipFile, ValueError, subprocess.CalledProcessError, StopIteration) as error:
        sys.exit('Stopped. ' + str(error) + '\nCheck GitHub and your connection, then retry.')

