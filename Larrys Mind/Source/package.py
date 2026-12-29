from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import os,subprocess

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
cl_run=false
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
11   Exact Change
12   Second Shift
13   Off Season
14   Everything Must Go
15   Last Call

CHAPTER 4   OFF THE CLOCK
17   After the Bell
18   Gutterball
19   The Last Drive-In
20   Arlington Heights
21   One More Song

CHAPTER 5   DEAD AIR
23   Midnight Grill
24   All Skate
25   Sound Check
26   Dead Air

Chapters connect automatically. Each chapter starts fresh. Try the service
lift in Rosemont, the supervisor's office in Second Shift, the arcade at Gutterball and the
dead arcade game at Orbit in All Skate for hidden levels.

At O'Hare go through the middle security arch. Take the yellow pass from
the C17 podium. On the ramp follow the yellow stripe to Baggage Sorting.
Take the red pass from the manager and use the exit by the white car.

Extract the entire ZIP to a writable folder. Double-click PLAY LARRYS MIND.cmd.
Keep the entire folder together. Everything needed to play is included.

UPDATES
Just launch the game. It checks GitHub for new releases and installs verified
game data automatically before play. Offline? The installed version starts.
For a manual check, close the game and double-click Check for updates.exe.
Updates replace game data and version only. Saves and settings stay in place.
Your previous version is in Backups. Older saves may need a fresh level.
For a fresh install, download the Windows ZIP.
https://github.com/doc-crane/larrys-mind/releases/latest/download/LarrysMind-Windows.zip
Extract full ZIPs to a new folder so you can keep the previous one.

WASD    Move and strafe              Mouse     Turn
LMB     Fire                         E         Doors and switches
1-7     Change weapon                Tab       Automap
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
the red pass. Go through the red gate and defeat the Superintendent in the
back lot. Clock out at the booth on the north fence.
05-09   REGIONAL
From O'Hare go to Rosemont, Medieval Times, Busse Woods and Regional's office.
The service lift behind the Rosemont bar leads to a secret in Suite 1420.
In Busse Woods, walk aboard or press E beside the pontoon and stand still.
If you fall in, swim close and press E to climb back on. Step east at the
island, collect the yellow pass at the wreck and board again. Step east at
the dam. Tap E on the winch control and head to the limo.
At the top of a lift, press E to ride down. In the Regional Office secret
above the cubicles, you can also walk west off the raised lift.

11-15   CORPORATE
Exact Change is the Northwest Tollway: follow the amber markers. In Second
Shift the blue badge is in the boxcar on the rail spur and the red one is at
the far docks. Shoot out all three bumpers to leave the pinball table. Watch for OfficeBot's red beacon and
step sideways. In Santa's Village the elf key is at the back of Santa's House.
Light the tree from the Toy Factory catwalk to open the Polar Dome. At Stratford
Square bring Round One's blue key to the mall office and throw the breaker. The
red key is upstairs in Montgomery Ward. One cabinet in Round One isn't really
out of order. In Pier Panic,
hold fire, use A/D to move and W or right click to jump. Hold S to leave.
At One Schaumburg Place the blue key is on Phar-Mor's pharmacy counter. Take
the garage ramp to the upper level. The red key is in the projection booth.
In Venus hang up all three pay phones, then finish HR.

17-21   OFF THE CLOCK
Shoot the hoops. On lane 13 use the gold arrows and roll the ball. Light
the three projectors at the drive-in. On the road 1,500 pin points start
Gold Rush. The detour pays double. In the basement stand by each amp
and fire to bait your double. Once all three break, use the radio.

23-26   DEAD AIR
Take the blue ticket to the kitchen. Get the all skate rolling at Orbit.
Use the mixers at both ends of the stage. At the radio station, use the
red ON AIR switch to enter the studio. Defeat the DJ and exit behind him.

The maps are stylized layouts.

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
See Sprite Sheet.png for the animation frames.

ENGINE AND GAME DATA
UZDoom 5.0.4, unmodified Windows x86_64 build, GPL and bundled licenses.
See Engine/licenses.zip. Corresponding engine source and build information
https://github.com/UZDoom/UZDoom/tree/5.0.4
https://github.com/UZDoom/UZDoom/releases/tag/5.0.4

Tempo radio music - Bone Thugs-N-Harmony, Tha Crossroads.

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
target=Path('../Larrys Mind.zip')
staged=target.with_suffix('.building')
with ZipFile(staged,'w',ZIP_DEFLATED,compresslevel=8) as pkg:
 for p in sorted(files):
  pkg.write(p,'Larrys Mind/'+p.as_posix())
with ZipFile(staged) as z:
 assert z.testzip() is None
 print('Player ZIP',staged.stat().st_size,'extracted',sum(i.file_size for i in z.infolist()),'files',len(files))

staged.replace(target)
