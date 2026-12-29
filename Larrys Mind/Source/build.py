from pathlib import Path
import argparse,struct,zipfile,zlib,os,runpy
os.chdir(Path(__file__).parent)
import sys
sys.path.insert(0,str(Path.cwd()))
sys.path.append(str(Path.cwd().parents[1]/'.build'/'deps'))
from packart import ART_FOLDERS, pack_art, pack_covered
import pixelart

P=Path("mod")

def thrown_sprites():
    """Compose a dark edge and a hot rim around moving enemy throws only."""
    frames = []
    # Center the spinning artwork on the damage volume. The original
    # bottom offsets are still used for the dropped and broken frames.
    for source, sprite_name, letters, center in [
        ('C2BC', 'LMBC', 'AB', 3), ('C2BN', 'LMBN', 'ABCD', 5),
        ('C2TL', 'LMTL', 'ABCD', 5), ('C2GB', 'LMGB', 'A', 2)
    ]:
        for letter in letters:
            filename = f'sprites/{source}{letter}0.png'
            w, h = struct.unpack('>II', (Path('indexed') / filename).read_bytes()[16:24])
            frames.append(f'Sprite {sprite_name}{letter}0, {w+6}, {h+6} {{ Offset {w//2+3}, {h//2+3+center}')
            for radius, color in [(3, '29 0c 0a'), (2, 'ff 54 08'), (1, 'ff cb 39')]:
                diag = max(1, round(radius * .7))
                for x, y in [(radius,0), (-radius,0), (0,radius), (0,-radius),
                             (diag,diag), (diag,-diag), (-diag,diag), (-diag,-diag)]:
                    frames.append(f' Patch "{filename}", {3+x}, {3+y} {{ Blend "{color}" }}')
            frames.append(f' Patch "{filename}", 3, 3 }}')
    return ('\n' + '\n'.join(frames) + '\n').encode('ascii')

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
# HUD registration in logical pixels. Flash frames are independent overlays.
VIEW_SPRITES = {'C2NG', 'C2LN', 'PISG', 'SHTG', 'SHT2', 'CHGG', 'MISG',
                'PLSG', 'BFGG', 'GLDG', 'PUNG', 'SAWG'}
FLASH_Y = {'CHGF':108, 'MISF':105, 'PLSF':110, 'BFGF':101,
           'SHT2I':103, 'SHT2J':103}
# The punching hand moves in from the right. The extended arm and the
# cartridge belt are asymmetric, so register by knuckle or barrel.
VIEW_X = {'C2NGA':185, 'C2NGB':185, 'C2NGC':185, 'CHGGA':156, 'CHGGB':156,
          'PUNGA':198, 'PUNGB':186, 'PUNGC':178, 'PUNGD':174,
          'C2LNA':169, 'C2LNB':178, 'C2LNC':164}

def sprite(data,stem):
    # Doom graphic anchor metadata
    w,h=struct.unpack(">II",data[16:24])
    anchor=h-(1 if stem.startswith("RMPL") else 2)
    if stem.startswith(('LMPF','LMRS','DKRK','TXFX')):anchor=h//2
    if stem=='LMILH0':anchor=h-16
    if stem=='LMSMH0' or stem=='LMKTH0':anchor=h-10
    off=b"grAb"+struct.pack(">ii",w//2,anchor)
    flash=FLASH_Y.get(stem[:5],FLASH_Y.get(stem[:4]))
    if flash is not None:
        off=b"grAb"+struct.pack(">ii",w//2-160,h//2-flash)
    elif stem[:4] in VIEW_SPRITES:
        off=b"grAb"+struct.pack(">ii",w//2-VIEW_X.get(stem[:5],160),h-168)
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
    # Keep retired scenery editable. Repack automatically if a map, script
    # or texture definition references one of these panels again.
    retired_walls={'LM23A','LM25A','LM26A','LM26C','LM27C','LM24A','LM24B','LM24C','TXHOR','TXHORON','TXSCI','TXSCION','TXDECK','TXFLY','TXSTORE','LM18A','LM19A','LM19B','MTSIGN','ROREVOL','FSTIX','LMGAME0','OHCNTR','WFBOOK','ROTOWER','HCPAD','HCECHO','LM12A','LM12B','LM12C','C3SAFE','LM13A','LM13B','LM13C','LM14A','LM14B','LM14C','C3KIOSK','C3STAR','C3WHEEL','C3FOCUS','C3KILL','LM15A','LM15B','LM15C','C3LINE1','C3LINE2','C3LINE3','C3OFFICE','C3SLAM','LM11A','LM11B','LM16A','LM16B','LM16C','C3BUSY','C3GOLD','C3TONER','C3TRAIN','C3LOBBY','C3LOOP'}
    refs=b'\n'.join(f.read_bytes() for f in files if f.suffix in ('','.wad','.zs')).upper()
    unused={name for name in retired_walls if name.encode() not in refs}
    files.extend(P/f.relative_to('indexed') for f in Path('indexed').rglob('*.png')
                 if f.parent.name not in ('hires','textures') or f.stem not in unused)
    assert len(files)>50, "Run NewArt.ps1, Title.ps1 and Compact.ps1"
    # Keep the same archive order as 1.0.11 on both Windows and Unix.
    for file in sorted(files, key=Path.as_posix):

        source=file
        if file.suffix=='.png':
            source=Path('indexed')/file.relative_to(P)
            assert not file.exists() or source.stat().st_mtime>=file.stat().st_mtime, 'Run Compact.ps1'
        data=source.read_bytes()
        if file.name=="TEXTURES":
            data+=thrown_sprites()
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
        if file.suffix=='.png':data=pixelart.finish(source,data)
        if file.parent.name=="sprites":data=sprite(data,file.stem)
        key=file.relative_to(P).as_posix()
        if not (key in ('TEXTURES','MAPINFO','ZSCRIPT','GAMEINFO','SNDINFO','MENUDEF','TEXTCOLO','ANIMDEFS') or
                (key.startswith('fonts/') and (key.endswith('.png') or key.endswith('/font.inf'))) or (key.startswith('maps/') and key.endswith('.wad')) or (key.startswith('scripts/') and key.endswith('.zs')) or
                (key.startswith('music/') and key.endswith('.mid')) or (key.startswith('sounds/') and key.endswith('.ogg')) or (key.startswith(('textures/','graphics/','sprites/','flats/','hires/')) and key.endswith('.png'))):
            raise ValueError('Unexpected game asset '+key)
        if file.suffix=='.png' and file.parent.name in ART_FOLDERS:
            covered=(pack_covered(data) if file.parent.name=='textures' and
                     (Path('indexed/hires')/file.name).is_file() else None)
            if covered:key,data=key[:-4]+'.webp',covered
            else:key,data=pack_art(key,data)
        pk.writestr(zipfile.ZipInfo(key),data,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    for key, data in pixelart.world_art():
        if key in pk.NameToInfo:
            raise ValueError("Duplicate art replacement: " + key)
        pk.writestr(zipfile.ZipInfo(key),data,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
Path("../LarrysMind.building").replace("../LarrysMind.pk3")
print("LarrysMind.pk3",Path("../LarrysMind.pk3").stat().st_size)
