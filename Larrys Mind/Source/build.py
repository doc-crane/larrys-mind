from pathlib import Path
import argparse,struct,zipfile,zlib,os,runpy
os.chdir(Path(__file__).parent)
import sys
sys.path.insert(0,str(Path.cwd()))
sys.path.append(str(Path.cwd().parents[1]/'.build'/'deps'))
from packart import ART_FOLDERS, pack_art

P=Path("mod")
options=argparse.ArgumentParser(description="Build Larry's Mind.")
music=options.add_mutually_exclusive_group()
music.add_argument('--radio',type=Path,default=Path('radio/crossroads.mp3'),metavar='MP3',
                   help='Override the bundled 4:43 Tempo recording')
music.add_argument('--no-radio',dest='radio',action='store_const',const=None,
                   help='Omit the MP3 for a MIDI-only build')
radio=options.parse_args().radio
if radio and (not radio.is_file() or radio.suffix.lower()!='.mp3'):
    raise SystemExit(f'Missing or invalid Tempo MP3: {radio}. Use --no-radio to omit it.')
import json,wave
quips=[l.strip() for l in Path('PlayerLines.txt').read_text(encoding='utf-8-sig').splitlines() if l.strip()]
assert quips
switch='switch (quipNo) {'
for n,q in enumerate(quips):
    with wave.open('ranger%d.wav'%n) as wav:
        duration=max(85,round(37*wav.getnframes()/wav.getframerate())+12)
    assert (P/f'sounds/ranger{n}.ogg').is_file()
    switch+=f'case {n}: caption={json.dumps("YOU: "+q.upper())}; subtitleEnd=level.time+{duration}; break; '
switch+='}'
def sprite(data,stem):
    # Doom graphic anchor metadata
    w,h=struct.unpack(">II",data[16:24])
    anchor=h-(1 if stem.startswith("RMPL") else 2)
    if stem.startswith(('LMPF','LMRS','DKRK','TXFX')):anchor=h//2
    if stem=='LMILH0':anchor=h-16
    if stem=='LMSMH0' or stem=='LMKTH0':anchor=h-10
    off=b"grAb"+struct.pack(">ii",w//2,anchor)
    # Weapon coordinates are on a 320x200 canvas with a 32-unit status bar.
    # Register the contact tip on the sight line, with the grip to the right.
    if stem.startswith(('C2NG','C2LN','PISG','SHTG')):
        center=185 if stem in ('C2NGA0','C2NGB0','C2NGC0') else 160
        off=b"grAb"+struct.pack(">ii",w//2-center,h-168)
    return data[:33]+struct.pack(">I",8)+off+struct.pack(">I",zlib.crc32(off))+data[33:]
runpy.run_path("score.py")
runpy.run_path("uiart.py")
if Path("level.py").exists(): runpy.run_path("level.py")
with zipfile.ZipFile("../LarrysMind.building","w",zipfile.ZIP_DEFLATED,compresslevel=9) as pk:
    if radio:
        pk.writestr(zipfile.ZipInfo('sounds/crossroads.mp3'),radio.read_bytes(),compress_type=zipfile.ZIP_STORED)
    # Keep the retired performances editable on disk. Their roles now
    # use the original cast, including damage and death sounds.
    import re
    retired = re.compile(r"^(?:c2/(?:line|dm|rg|rk)[0-9]+|cast/(?:cop|cart|bro|wench|knight|dm|red|regional)(?:pain|down)|future/(?:fare|hr))$")
    soundinfo=(P/'SNDINFO').read_text(encoding='utf8').splitlines(keepends=True)
    def old_voice(row):
        return row.strip() and retired.fullmatch(row.split()[0])
    omit={P/row.split()[1] for row in soundinfo if old_voice(row)}
    files=[f for f in P.rglob("*") if f.is_file() and f.suffix!='.png' and f not in omit]
    files.extend(P/f.relative_to('indexed') for f in Path('indexed').rglob('*.png'))
    assert len(files)>50, "Run NewArt.ps1, Title.ps1 and Compact.ps1"
    # Keep the same archive order as 1.0.11 on both Windows and Unix.
    for file in sorted(files, key=Path.as_posix):

        source=file
        if file.suffix=='.png':
            source=Path('indexed')/file.relative_to(P)
            assert not file.exists() or source.stat().st_mtime>=file.stat().st_mtime, 'Run Compact.ps1'
        data=source.read_bytes()
        if file.name=="MAPINFO":
            # The Chapter 2 dev branch registers episodes before the maps
            # arrive. A missing slot would otherwise launch a Freedoom level.
            data=b"".join(row for row in data.splitlines(keepends=True)
                if not row.startswith(b"episode MAP") or
                (P/'maps'/(row.split()[1].decode()+'.wad')).exists())
        if file.name=="ZSCRIPT":
            data=data.decode().replace('// PLAYER_LINES',switch).replace('RangerCount',str(len(quips))).encode()
        if file.name=="SNDINFO":
            data="".join(row for row in soundinfo if not old_voice(row)).encode()
            if radio:data+=b"\ntempo/crossroads sounds/crossroads.mp3\n"
            data+=bytes([10])+bytes([10]).join(f'mesa/ranger{i} sounds/ranger{i}.ogg'.encode() for i in range(len(quips)))+bytes([10])
        if file.parent.name=="sprites":data=sprite(data,file.stem)
        key=file.relative_to(P).as_posix()
        if not (key in ('TEXTURES','MAPINFO','ZSCRIPT','GAMEINFO','SNDINFO','MENUDEF','TEXTCOLO','ANIMDEFS') or
                (key.startswith('fonts/') and (key.endswith('.png') or key.endswith('/font.inf'))) or (key.startswith('maps/') and key.endswith('.wad')) or (key.startswith('scripts/') and key.endswith('.zs')) or
                (key.startswith('music/') and key.endswith('.mid')) or (key.startswith('sounds/') and key.endswith('.ogg')) or (key.startswith(('textures/','graphics/','sprites/','flats/','hires/')) and key.endswith('.png'))):
            raise ValueError('Unexpected game asset '+key)
        if file.suffix=='.png' and file.parent.name in ART_FOLDERS:
            key,data=pack_art(key,data)
        pk.writestr(zipfile.ZipInfo(key),data,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
Path("../LarrysMind.building").replace("../LarrysMind.pk3")
print("LarrysMind.pk3",Path("../LarrysMind.pk3").stat().st_size)
