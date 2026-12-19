from pathlib import Path
import struct,zipfile,zlib,os,runpy
os.chdir(Path(__file__).parent)
import sys
sys.path.insert(0,str(Path.cwd()))
sys.path.append(str(Path.cwd().parents[1]/'.build'/'deps'))
P=Path("mod")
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
    if stem.startswith(('LMPF','LMRS')):anchor=h//2
    if stem=='LMILH0':anchor=h-16
    if stem=='LMSMH0' or stem=='LMKTH0':anchor=h-10
    off=b"grAb"+struct.pack(">ii",w//2,anchor)
    # Chapter 2 weapons sit bottom-centre on the 320x200 weapon screen.
    if stem.startswith(('C2NG','C2LN')):off=b"grAb"+struct.pack(">ii",-(160-w//2),-(200-h)+32)
    return data[:33]+struct.pack(">I",8)+off+struct.pack(">I",zlib.crc32(off))+data[33:]
runpy.run_path("score.py")
runpy.run_path("uiart.py")
if Path("level.py").exists(): runpy.run_path("level.py")
with zipfile.ZipFile("../LarrysMind.building","w",zipfile.ZIP_DEFLATED) as pk:
    files=[f for f in P.rglob("*") if f.is_file() and f.suffix!='.png']
    files.extend(P/f.relative_to('indexed') for f in Path('indexed').rglob('*.png'))
    assert len(files)>50, "Run NewArt.ps1, Title.ps1 and Compact.ps1"
    for file in sorted(files):

        source=file
        if file.suffix=='.png':
            source=Path('indexed')/file.relative_to(P)
            assert not file.exists() or source.stat().st_mtime>=file.stat().st_mtime, 'Run Compact.ps1'
        data=source.read_bytes()
        if file.name=="ZSCRIPT":
            data=data.decode().replace('// PLAYER_LINES',switch).replace('RangerCount',str(len(quips))).encode()
        if file.name=="SNDINFO":
            data+=bytes([10])+bytes([10]).join(f'mesa/ranger{i} sounds/ranger{i}.ogg'.encode() for i in range(len(quips)))+bytes([10])
        if file.parent.name=="sprites":data=sprite(data,file.stem)
        key=file.relative_to(P).as_posix()
        if not (key in ('MAPINFO','ZSCRIPT','GAMEINFO','SNDINFO','MENUDEF','TEXTCOLO','ANIMDEFS') or
                (key.startswith('fonts/') and (key.endswith('.png') or key.endswith('/font.inf'))) or (key.startswith('maps/') and key.endswith('.wad')) or (key.startswith('scripts/') and key.endswith('.zs')) or
                (key.startswith('music/') and key.endswith('.mid')) or (key.startswith('sounds/') and key.endswith('.ogg')) or (key.startswith(('textures/','graphics/','sprites/','flats/')) and key.endswith('.png'))):
            raise ValueError('Unexpected game asset '+key)
        pk.writestr(zipfile.ZipInfo(key),data,compress_type=zipfile.ZIP_DEFLATED)
Path("../LarrysMind.building").replace("../LarrysMind.pk3")
print("LarrysMind.pk3",Path("../LarrysMind.pk3").stat().st_size)
