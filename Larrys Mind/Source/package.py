from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import os,subprocess,sys
root=Path(__file__).resolve().parents[1]
os.chdir(root)
def compiler():
 csc=Path(os.environ["WINDIR"])/'Microsoft.NET/Framework64/v4.0.30319/csc.exe'
 subprocess.run([str(csc),'/nologo','/target:winexe','/optimize+','/r:System.Web.Extensions.dll','/r:System.IO.Compression.dll','/out:../Updates.building.exe','Updater.cs'],cwd='Source',check=True)
 Path('Updates.building.exe').replace('Check for updates.exe')
compiler()
def save(file,txt):
 Path(file).write_bytes(txt.strip().replace("\n","\r\n").encode("ascii")+b"\r\n")
save('PLAY LARRYS MIND.cmd',r"""
@echo off
setlocal
pushd "%~dp0Engine" || exit /b 1
if exist "..\..\publish.py" if exist "..\..\.git" goto play
if "%LARRYS_MIND_OFFLINE%"=="1" goto play
if not exist "..\Check for updates.exe" goto play
echo Checking GitHub for Larry's Mind updates...
"..\Check for updates.exe" --auto
:play
if not exist "LarrysMind.ini" copy /y "Defaults.ini" "LarrysMind.ini" >nul
if not exist "Saves" mkdir "Saves"
uzdoom.exe -config LarrysMind.ini -savedir Saves -iwad freedoom2.wad -file "..\LarrysMind.pk3" -noautoload +set skill 2 %*
if errorlevel 1 pause
popd
""")
save('Engine/Defaults.ini',"""
[LastRun]
Version=234
[GlobalSettings]
vid_fullscreen=true
vid_scale_linear=false
vid_scalemode=0
vid_scalefactor=0.5
vid_maxfps=120
gl_texture_filter=0
gl_texture_hqresizemode=0
m_pitch=0
freelook=false
lookspring=false
queryiwad=false
showendoom=0
updater_auto_updates=false
updater_check_updates=false
updater_check_updates_initialized=true
snd_mastervolume=0.48
snd_musicvolume=0.40
snd_sfxvolume=0.95

[Doom.ConsoleVariables]
screenblocks=10
st_scale=-1
crosshair=0
""")
save("READ ME.txt","""
LARRY'S MIND   /   WINDOWS x64
Press a button at the title. NEW GAME starts the campaign after you pick
a difficulty. LEVEL SELECT offers 23 starts across five chapters.
01   Visiting Arizona
02   Elk Grove Village, IL
03   Woodfield Mall, 1998
04   Rotary Fest, June 2002

CHAPTER 2   REGIONAL
05   O'Hare, Terminal 1
06   Rosemont
07   Medieval Times
08   Busse Woods
09   Regional Office
One extra map is hidden in Chapter 2.

CHAPTER 3   CORPORATE
11   Lower Wacker
12   Merchandise Mart
13   Last Train
14   Navy Pier
15   Corporate

CHAPTER 4   OFF THE CLOCK
17   After the Bell
18   Gutterball
19   The Last Drive-In
20   Arlington Heights
21   One More Song

CHAPTER 5   DEAD AIR
23   Midnight Grill
24   Video Hell
25   The Empty Bottle
26   Dead Air

Chapters connect automatically. Each chapter starts fresh. Try the service
lift in Rosemont, the copier at the Mart, the arcade at Gutterball and the
east stockroom wall in Video Hell for hidden levels.

At O'Hare go through the middle security arch. Take the yellow pass from
the C17 podium. On the ramp follow the yellow stripe to Baggage Makeup.
Take the red pass from the manager and use the exit by the white car.

Extract the entire ZIP to a writable folder. Double-click PLAY LARRYS MIND.cmd.
Keep the entire folder together. Everything needed to play is included.

UPDATES
Just launch the game. It checks GitHub for new releases and installs verified
game data automatically before play. Offline? The installed version starts.
For a manual check, close the game and double-click Check for updates.exe.
Updates replace game data and version only. Saves and settings stay in place.
Your previous version is in Backups. Older saves may need a fresh level.
For a new engine, launcher, or editable source, download the latest full ZIP.
https://github.com/doc-crane/larrys-mind/releases/latest/download/LarrysMind-Windows.zip
Extract full ZIPs to a new folder so you can keep the previous one.

WASD    Move and strafe              Mouse     Turn
LMB     Fire                         E         Doors and switches
1-6     Change weapon                Tab       Automap
F2/F3   Save and load                Esc       Menu and quit
Alt+Enter    Toggle fullscreen
E            Skip the white Ford Tempo intro

The shotgun is ready. Aim left and right. Classic vertical auto-aim is on.
01   VISITING ARIZONA
Head left into West Mine and take the yellow passcard from the raised deck.
Return through the mine. Use the yellow door at East Gate. Defeat the
Superintendent, take his red passcard and use the red door under CLOCK OUT.
Press E at the green EXIT panel. The exit takes you straight to level 2.

02   ELK GROVE VILLAGE, IL
Drive the Tempo into town. On foot, go straight past the elk pasture. Cross the Pirates' Cove boardwalk and
take the blue key from the platform in front of the ship. Head back to
the intersection and turn left toward Busse Road. Open the blue door
and cross the business park to the depot. Defeat the Superintendent,
pick up the red card and exit through Dock 06 to reach Woodfield.
On Higgins, visit the Rose Garden Cafe before the blue gate. Check behind
the counter for supplies. Each map has a secret.

03   WOODFIELD MALL, 1998
Collect the yellow card from KB Toys in the Sears wing and the blue card
from Electronics Boutique in the JCPenney wing. Either order works.
Return to the fountain. Face the escalators and ride the left lane up.
Open the yellow shutter, then take the blue gate to Lord & Taylor.
The diagonal Nordstrom branch has a weapon. Take the Superintendent's
red key and head to the parking deck. The exit leads to Rotary Fest.

04   ROTARY FEST, 2002
Start under the beer tent. Walk north past the band and food stands.
Funnel cakes give 35 health (up to 200) and 12 seconds of extra speed.
Keep the tennis courts on your left and the diamond on your right.
Walk through the House of Mirrors for the blue pass. Clear Bumper Cars and take
the red pass. The red gate leads to the Giant Wheel and the Superintendent.
He rides the wheel, then comes down hard. Beat him and clock out behind it.
05-09   REGIONAL
From O'Hare go to Rosemont, Medieval Times, Busse Woods and Regional's office.
The service lift behind the Rosemont bar leads to a secret in Suite 1420.
Stand still on the pontoon. At the island, step east to the wreck and take
the yellow pass back. Tap E on the winch control and head to the limo.

11-15   CORPORATE
Use the headlights and amber markers on Lower Wacker. At the Mart, shoot
the safe. Watch for OfficeBot's red beacon and step sideways. In the train
use both red handles. At Navy Pier cut both feeds and use FOCUS on the north
pier. A gold star west of the wheel hides an arcade portal. In Pier Panic,
hold fire, use A/D to move and W or right click to jump. Hold S to leave.
At Corporate disconnect all three lines and hang up on HR.

17-21   OFF THE CLOCK
Shoot the hoops. On lane 13 use the gold arrows and roll the ball. Light
the three projectors at the drive-in. On the road 1,500 pin points start
Gold Rush. The detour pays double. In the basement stand by each amp
and fire to bait your double. Once all three break, use the radio.

The maps are stylized layouts. See Source/BUILD.md for references.

To change difficulty use Esc and Level Select. To reset the video
settings, close the game and copy Engine/Defaults.ini over Engine/LarrysMind.ini.

The custom maps, sprites, signs, scenery and taunts are in LarrysMind.pk3.
Smoke Dude raises a green bong and blows three drifting clouds. Strafe away.
Foot Racer wears a white cap and red track pants. Back away when he raises
the katana. The Shift Lead fires plasma. The Superintendent drops the key.
Wine Lady scowls before flinging white wine. Dodge when the glass goes up.
Vibe Girl rolls with Smoke Dude. She sways in slow, grabs on and squeezes,
so keep your distance. If she gets his bong for a hit, both of them glow
green and hit harder. Shoot her while she smokes to stop it.
Wine Lady has cream captions. Smoke Dude has green, Foot Racer orange, Vibe
Girl cyan, the Shift Lead gold and the player blue.
All voices are synthetic. The original photos are excluded.
See Sprite Sheet.png for the animation frames and Source/BUILD.md for edits.

ENGINE AND GAME DATA
UZDoom 5.0.4, unmodified Windows x86_64 build, GPL and bundled licenses.
See Engine/licenses.zip. Corresponding engine source and build information
https://github.com/UZDoom/UZDoom/tree/5.0.4
https://github.com/UZDoom/UZDoom/releases/tag/5.0.4

Freedoom Phase 2 v0.13.0 provides the base game, weapons, HUD, music and sounds.
See Engine/Freedoom for copyright, license and contributor credits.
https://github.com/freedoom/freedoom/releases/tag/v0.13.0

These are independent levels. No commercial game data is included.
""")
files=[Path(name) for name in ('PLAY LARRYS MIND.cmd','READ ME.txt','LarrysMind.pk3','Engine/Defaults.ini','Engine/freedoom2.wad')]
with ZipFile("Engine/licenses.zip") as licenses: assert licenses.testzip() is None
for p in Path("Engine").rglob("*"):
 if p.is_file() and (p.parent.name in ('Freedoom','fm_banks','soundfonts') or p.name in ('licenses.zip','uzdoom.exe','updater.exe','libcurl-x64.dll','sndfile.dll','soft_oal.dll','brightmaps.pk3','game_support.pk3','game_widescreen_gfx.pk3','lights.pk3','uzdoom.pk3')):files.append(p)
files.extend([Path("Sprite Sheet.png"),Path("VERSION.txt"),Path("Check for updates.exe")])
src=Path("Source")
source_names=set("""arrivalart.py nightscenes.py Art.ps1 BUILD.md COMBAT_BALANCE.md combat_audit.py build.py Cast.ps1 Compact.ps1 encode.ps1 level.py mall.py mallart.py fest.py midwayart.py score.py surfaceart.py NewArt.ps1 package.py PlayerLines.txt PlayerVoice.ps1 prompts.txt qa.py Roster.ps1 test.ps1 Title.ps1 uiart.py Updater.cs village.py voice.ps1 WineVoice.ps1 vibeart.py vibevoice.py playervoice.py goldart.py secret.py propart.py vipvoice.py hazards.py hazardart.py finale.py finaleart.py bossvoice.py drive.py tempoart.py temposound.py interart.py usmap.json
PlayerFaces.ps1 tempo.png tempo4.png band.png blade.png enemy.png gold.png illtiles.png ilsky.png plants.png puff.png sky.png smoke.png tiles.png village.png white.png vibe1.png vibe2.png vibe3.png
cast0.wav cast1.wav cast2.wav cast3.wav cast4.wav cast5.wav ranger0.wav voice0.wav voice1.wav voice2.wav voice3.wav wine0.wav wine1.wav wine2.wav vibe0.wav vibe1.wav vibe2.wav lovejeff0.wav lovejeff1.wav boss0.wav boss1.wav boss2.wav boss3.wav boss4.wav""".split())
# All five chapters must be rebuildable from an unpacked source distribution.
source_names.update("""CHAPTER2.md busse.py busseart.py c2art.py c2rooms.py c2sound.py c2voice.py
castle.py castleart.py chase.py floorplan.py gridkit.py mind.py office.py officeart.py ohare.py ohareart.py
regionalscenes.py rosemont.py rosemontart.py routeart.py terminalart.py terminalsound.py voicecast.py
import_scenery.cjs import_panels.cjs import_dancers.cjs tempo_console.cjs
barrier_audit.py scenery_check.py walk_audit.py""".split())
source_names.update("""city.py home.py nightdrive.py nightdrive_art.py cityart.cjs homeart.cjs
afterhours.cjs latevoices.py AFTERHOURS.md encounters.py ohare_route.py OHARE.md
backstage.py deadair.py deadair_art.cjs air_audit.py DEADAIR.md""".split())
source_names.update('ranger%d.wav'%i for i in range(sum(bool(s.strip()) for s in (src/'PlayerLines.txt').read_text(encoding='utf-8-sig').splitlines())))
for p in src.rglob("*"):
 if not p.is_file() or "__pycache__" in p.parts or p.name in ("wine.png","splash.png"): continue
 if p.suffix==".png" and "mod" in p.parts: continue
 if p.parent==src and p.name in source_names: files.append(p)
 elif p.parent==src/'mod' and p.name in ('GAMEINFO','ZSCRIPT','MAPINFO','SNDINFO','MENUDEF','TEXTCOLO','ANIMDEFS'): files.append(p)
 elif p.parent.parent==src/'mod'/'fonts' and p.name=='font.inf': files.append(p)
 elif p.parent==src/'mod'/'maps' and p.suffix=='.wad': files.append(p)
 elif p.parent==src/'mod'/'scripts' and p.suffix=='.zs': files.append(p)
 elif p.parent==src/'mod'/'music' and p.suffix=='.mid': files.append(p)
 elif p.parent==src/'mod'/'sounds' and p.suffix=='.ogg': files.append(p)
 elif p.parent==src/'ch2art' and p.suffix=='.png': files.append(p)
 elif src/'indexed' in p.parents and p.suffix=='.png': files.append(p)
 elif p.parent==src/'fonts' and p.name in ('Anton-Regular.ttf','Anton-OFL.txt'): files.append(p)
target=Path('../Larrys Mind.zip')
staged=target.with_suffix('.building')
with ZipFile(staged,'w',ZIP_DEFLATED,compresslevel=8) as pkg:
 for p in sorted(files):
  # Keep editable masters at their full dimensions with 256 colors per sheet.
  if p.parent==src and p.suffix=='.png':
   import subprocess
   buf=subprocess.check_output(['ffmpeg','-loglevel','error','-i',str(p),'-filter_complex','[0:v]split[v1][v2];[v1]palettegen=reserve_transparent=1:stats_mode=single[p];[v2][p]paletteuse=dither=none:alpha_threshold=118','-frames:v','1','-compression_level','9','-vcodec','png','-f','image2pipe','-'])
   pkg.writestr('Larrys Mind/'+p.as_posix(),buf)
  else:
   pkg.write(p,'Larrys Mind/'+p.as_posix())
with ZipFile(staged) as z:
 assert z.testzip() is None
 print('Shared ZIP',staged.stat().st_size,'extracted',sum(i.file_size for i in z.infolist()),'files',len(files))

staged.replace(target)
