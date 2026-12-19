# Larry's Mind

The game starts in **01 / Visiting Arizona**. Double-click PLAY LARRYS MIND.cmd in the parent folder. Share the single Larrys Mind.zip. There is no separate download or mod setup.

## Update and share

Visiting Arizona leads straight into Elk Grove Village. Both levels use all four enemy types and the Superintendent. Work in this Source folder. Python 3.13, Shapely 2.1.2, NumPy, PowerShell 7 and FFmpeg with Vorbis are for rebuilding only.

```powershell
python -m pip install shapely==2.1.2 numpy
python build.py
python package.py
```

The first build step reads the indexed PNG assets, the ZScript actors, audio and level geometry. The package step refreshes the launcher, instructions and one Windows ZIP next to the game folder. It includes source, sprites, audio, the engine and base WAD with credits. It leaves out saves, test artifacts, personal settings, reference photos and redundant intermediate renders. To save space the ZIP uses indexed copies of the full-size art masters. The original full-color masters are retained locally. Rebuilds from the ZIP use the same game-ready indexed assets.

## Edit the game

- Edit Arizona in level.py and Illinois in village.py. Both use the same sector compiler. Enemy IDs are 12001 for the Shift Lead, 12002 for the Superintendent, 12003 for Smoke Dude, 12004 for Foot Racer and 12005 for Wine Lady.
- mod/ZSCRIPT defines movement, attacks, captions and cooldowns. mod/MAPINFO names the game and map. mod/SNDINFO maps the sound names. Smoke Dude fires a three-cloud spread. Foot Racer has no ranged attack.
- To add player quips, put one line per row in PlayerLines.txt, run PlayerVoice.ps1 and encode.ps1, then rebuild. PlayerVoice.ps1 needs Microsoft Mark. The player voice waits for the current taunt to finish and has a nine-second cooldown.
- Cast.ps1 synthesizes the two new voices via Microsoft David and Microsoft Mark. The original voice.ps1 uses Microsoft David Desktop. All WAV recordings and playable Ogg files are supplied.
- Art prompts from the built-in image generator are in prompts.txt. Edit the indexed sprites directly for small changes. To regenerate all art from the PNG sheets, run the following from Source with the Impact font, then rebuild. This regenerates the indexed assets, replacing direct edits.

```powershell
./NewArt.ps1
./Title.ps1
./Compact.ps1
./Roster.ps1
python build.py
python package.py
```

## Test

Run python qa.py after building. From the parent of the game folder run the test below. It creates a separate test-only copy inside Engine with position and combat shortcuts. Neither the shortcuts nor test saves are included in the game.

```powershell
& './Larrys Mind/Source/test.ps1' -mod qa.pk3 -commands '+wait 34 +netevent smoke +wait 55 +netevent health +netevent sword +wait 23 +netevent health'
```

WineVoice.ps1 uses Microsoft Zira Desktop for Wine Lady. Her sprites and projectile are white.png and gold.png. NewArt.ps1 slices those files and the Illinois landmark atlas, then encodes the three lines and splash. The projectile deals damage and the glass stays in her hand.

Test the second map with the -map 2 flag in test.ps1 and events pasture, pirate, blue, busse, park, yard, dock and finish. Test events include wine, smoke, sword, sound, health, west, mine, closet, key, gate, boss, dump, red, out and shoot. The test harness can use invulnerability and shortcuts for progression. These tests do not measure difficulty.

## Illinois references

This fictional layout compresses several locations into one level. The tower, signs and scenery are original interpretations.

- [Busse Woods and the elk pasture](https://fpdcc.com/places/locations/busse-woods/)
- [Pirates' Cove and its ship](https://www.elkgroveparks.org/wp-content/uploads/2023/12/Elk-Grove-Park-District-ACFR-22.pdf#page=8)
- [Busse Road and the business park](https://www.elkgrove.org/home/showpublisheddocument/2675/635931396139270000#page=42)
