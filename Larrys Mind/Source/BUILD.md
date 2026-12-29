# Larry's Mind build notes

Want to play? Double-click PLAY LARRYS MIND.cmd in the parent folder. Nothing in here is needed for that.

This Source folder is for changing the game. The maps, enemies, voices, art and music all get rebuilt from here.

## Setup and build

You'll need Python 3.13 with Shapely 2.1.2, NumPy and Pillow, plus PowerShell 7, FFmpeg with Vorbis and the usual Windows fonts.

```powershell
python -m pip install shapely==2.1.2 numpy pillow
python build.py
python package.py
```

build.py builds LarrysMind.pk3 from the indexed art, ZScript, audio and map scripts. package.py creates the Windows player ZIP with the launcher, updater, engine, game data and credits. Keep this Source directory in the Git checkout. For a new development setup, copy the Engine folder from a fresh Windows download into the checkout before building. Player updates download only LarrysMind.pk3.

### World artwork

The build reads the bundled Engine/freedoom2.wad for pickup and fireball frames.
Keep that file from the player download beside the engine. pixelart.py derives
high-resolution sprite replacements, lights selected cutouts and tones down
fine noise on ground tiles and panoramas during packing. Author the originals in
indexed. Use SOFT_EDGES for translucent hires frames such as the bowling ball
and pins. The engine uses the original offsets and world dimensions for hires
replacements. The floor_art function builds the court paint, projector and amp
pads, and record. Keep the pads centered using the floor panning in home.py.

Run `python -I pixelart_audit.py` from Source after building. It checks the
packaged transparency masks, offsets, replacement dimensions and opaque tiles.
It also checks all 27 maps for floor materials and verifies the generated tiles.
Compare the Arizona entrance, Higgins Road and Gutterball at player height.
Check close-up objects in motion as well as lettering across the room.

## Maps and enemies

- Every map is a Python script running through the same sector compiler. **level.py** has the compiler and Arizona. **village.py** is Elk Grove, **mall.py** is Woodfield and **fest.py** is Rotary Fest.
- **New Game** uses the first episode after player class initialization and goes straight to difficulty selection. **Level Select** shows 23 starts. The hidden maps are 10, 16, 22 and 27. Both follow the same campaign from that point.
- **mod/MAPINFO** sets the chapter order, Level Select and actor numbers. Enemy IDs are 12001 Shift Lead, 12002 Superintendent, 12007 the Superintendent's Rotary Fest finale, 12003 Smoke Dude, 12004 Foot Racer, 12005 Wine Lady and 12006 Vibe Girl.
- **mod/ZSCRIPT** covers movement, attacks, captions, cooldowns, hints, hazards and the car radio intro (ShiftRadio). **mod/SNDINFO** maps the sound names.
- Weapons arrive one tier per map: shotgun and chaingun in Arizona, super shotgun in Elk Grove, rockets at Woodfield, plasma at Rotary Fest. Later maps still place the earlier weapons for Level Select starts. Shift Lead plays Doom's imp, Foot Racer the pinky, and the Superintendent gets tougher each level (550, 700, 850, 1000 HP). Encounters ramp up the same way: Arizona is mostly Shift Leads and meets each other enemy alone first, Elk Grove brings pairs and small squads, Woodfield full mixed squads, and Rotary Fest the biggest crowds. When moving enemies, keep each map's total threat (enemy health times damage, summed per fight) above the map before it.
- Difficulty has five skills in Doom's shape, named in mod/MAPINFO, with a tagline for each under the menu (LMListMenu in mod/ZSCRIPT). Mom's Driving grants double ammo and halves damage. Funnel Cake Break is the default and grants 1.5× ammo with 75% damage. Clocking In uses the standard roster. Double Shift adds crowds and Yo What The Fuck uses the hard set with fast respawns. The compiler in level.py builds skill variants first. Then encounters.py adds individually positioned guards and supplies, keeping alternate light guards on the easiest skill. The final chapter also keeps more low-health targets on the default skill. See mod/MAPINFO for the engine settings. From MAP05 on, quiet_start in encounters.py turns guards who can see the start away from it, so the player gets the first shot, and leaves at most three of them within 1500 units on the two easiest skills.
- **mod/zscript/intermission.zs** is the screen between levels (LMStatusScreen, hooked up with statscreen_single in MAPINFO's gameinfo). It works like Doom's: a shift report counts up kills, items and secrets as percentages, then time against the MAPINFO par, and stamps a performance review on it. A key press skips the counting, the next one moves on. Then the Tempo drives a road map to the next stop while two story lines type out, and the level loads a few seconds after it arrives (any key hurries it). The car radio (LMTEMPO) plays throughout. After MAP04, MAP09, MAP15 and MAP21 the chapter's ending types out first and waits for a key (EndingText in the same file). The file is pulled into mod/ZSCRIPT with #include.
- Each map has an expansion on the main route. Arizona: a slot canyon south of the refinery leads to the Pump Station, whose switch raises the shutters to the Superintendent's yard. Elk Grove: the depot gate stays down until the switch in the rail yard's signal house is thrown. Woodfield: the red gate opens onto a two-level parking deck with the exit at the far end of the lower level. Rotary Fest: the House of Mirrors needs the yellow pass from the Rainbow Falls bath house, west of the beer tent.
- **finale.py** builds the Chapter 1 finale behind Rotary Fest's red gate: a staff lane out to the Giant Wheel lot, an octagon of asphalt with food trailers and generators for cover, the wheel beyond the northwest fence (GiantWheel, 12069), two staff trailers and the north exit booth (shutter tag 70). The red pass now lies in the Bumper Cars arena. FinaleBoss in mod/ZSCRIPT stays on the ground with 3000 HP and takes damage throughout the fight. At 2000 HP he calls four Shift Leads. At 1000 HP he calls two more, speeds up and alternates a ring of twelve fireballs with a five-ball spread. The wheel is animated scenery. Killing him launches fireworks and opens the booth shutter. Its switch leads through the shift report to Chapter 2 at O'Hare. The roof leads to Lower Wacker. Corporate leads to the reunion. MAP21 leads to Midnight Grill. MAP26 ends the campaign. See [AFTERHOURS.md](AFTERHOURS.md) and [DEADAIR.md](DEADAIR.md). The wheel and its sixteen gondolas share a fixed plane facing the lot.
- **office.py** is MAP09, Regional's office tower, and **mind.py** is MAP10, the secret level Inside Larry's Mind. Both are built straight from the approved Chapter 2 plan drawings with **gridkit.py**: one drawing square is 128 units, every drawn area becomes a room with a 24-unit wall on its outline, and doors, openings, wall plaques and enemy groups go where the drawing puts them. MAP09's three floors sit side by side like the drawing; its elevators are Teleport_NoFog button panels (the lobby car only goes to 12, the freight car needs the yellow exec card). Regional opens the corner office window (tag 71) for phase 2 and moves to MapSpots 901 (roof) and 902 (helipad); his death special raises the roof access kiosk (tag 72), whose switch ends the chapter. MAP10's Big Head is an Icon of Sin layout: Joe D's face (JDFACE) on a 512x256 recess in the north wall, his mouth a 128x128 opening at height 96 with JoeDHead behind it, BossTarget spots over the floor, and his death special raising the WAKE UP booth (tag 73).
- **secret.py** builds the gold room each map hides: a vault with dancers throwing coins, coin piles (+2 health each) and the Gold Cannon (a BFG) on a pedestal. A panel with gold seams in it opens the way: Arizona's canyon west wall, the cargo box against Elk Grove's rail yard fence, the south wall of Woodfield's lower parking deck, and the pump shed on the Rainbow Falls deck. Each map has five secrets, chained Doom-style: off-shade wall panels (LMHS1-3) open supply closets, lifts with yellow chevrons (LMLIFTF, use the face) climb to a soulsphere on a container top, loading platform or lifeguard tower, and a ruby panel (LMGOLDX) inside every gold room opens a second secret: a megasphere vault on maps 1-3, and on Rotary Fest the VIP room, where bikini dancers throw coins at you under a WE LOVE YOU JEFF banner and chant it (vipvoice.py, Kokoro, writes lovejeff0/1).
- **goldart.py** draws the gold room art, coins, the lever switch (mod/ANIMDEFS flips it), shutters, rail yard ground, concrete, the hint panels and the new wayfinding signs straight into indexed. Run it with `python -I goldart.py`. It also redraws the Rotary Fest fireworks (RFFX), so run it after midwayart.py.
- **import_dancers.cjs** imports the two transparent sheets in ch2art/ with `node import_dancers.cjs` (requires sharp). The three rows of dancers.png supply the gold rooms (LMDA–LMDC), Chapter 2 and the bowling pin celebration (C2DA–C2DC). The two rows of vip_dancers.png supply the VIP room (LMDV and LMDW). Each row has four poses in game order, aligned at the boots. The indexed frames are checked in, so ordinary builds can skip this step.
- **drive.py** builds the opening of Elk Grove: the level starts behind the wheel of the Tempo a mile south of town on Arlington Hts Rd. The road bends past the Grove Gas station (the bong duo, Wine Lady and barrels by the pumps), through a barrel roadblock with gunmen behind it, past the welcome sign and up to a ROAD CLOSED barricade at the town line. Its posts are 40 apart, so you can walk through but the car can't. Park, get out and walk the last stretch to the Higgins Rd crossing where the level used to start. The road sits south of y=-245 with a low sky (176) so the gas canopy and shop fronts get short faces. Lane paint stops at the barricade so the board and posts stay single faces.
- **mod/zscript/tempo.zs** is the car, included from mod/ZSCRIPT. TempoCar (12069) is the parked Tempo; a first arg of 1 means the hero starts the map at the wheel. Use it to get in, Use again (below about 13 mph) to get out the driver's door. While driving, MesaRanger.MovePlayer hands movement to TempoSeat.Drive: forward is gas, back brakes then reverses, turn keys, mouse or strafe steer once the wheels roll, fire honks. Anything in front of the bumper takes speed-squared damage (a Shift Lead dies above about 17 mph), gets thrown and splats the windshield. Hits on the driver go to the car's 300 HP instead; the temperature gauge climbs, the glass cracks and the radiator steams. At zero the Tempo is totaled: you're thrown out and it burns, then blows up three seconds later (72 damage near the car). TempoDrive draws the driver's seat under the status bar.
- Smoke Dude shoots a three-cloud spread. Foot Racer has no ranged attack. Wine Lady keeps hold of her glass, and only the wine flies.
- **hazards.py** adds each map's environmental hazards. Like Doom's nukage and crushers they hurt enemies as well as you, and each one warns you first. Arizona: the cacti prick anyone who brushes them, a glowing slag pit sits between the refinery's north pillars (the medkit is in it), and the Pump Station sludge now burns enemies too. Elk Grove: a storm-downed power line arcs into a live puddle on the warehouse road, and the cardboard baler at dock 01 is a crusher cycling over the ammo. Woodfield: the Center Court escalators are Boom conveyors. Treads, risers and handrails scroll with the belt (left lane up, right lane down), they carry players and enemies, and each lane end has an entry light, green arrow to get on and red bar to stay off. The fountain surrounds are mopped wet tile with WET FLOOR signs, and you slide on them. Rotary Fest: three bumper cars run loose in the arena and ram whoever they hit, and the swing ride rings its bell, then spins for ten seconds with the chairs flung out, knocking flying anyone under them (stand by the centre pole or outside the ring). The actors are under Hazards at the end of mod/ZSCRIPT (DoomEd 12070-12076). Map-load line specials such as the floor scrollers go in `hazards.statics`, and the compiler hangs each one on a free line.
- Every Smoke Dude brings Vibe Girl along. She spawns beside him (SmokeDude.PostBeginPlay), so the map scripts don't place her. She walks slow and swaying, grabs, holds the player at 30% speed while she squeezes, then needs a moment before she can grab again. A few seconds after spotting the player she walks over and takes his bong for a hit. Pain cancels it and she tries again later. When she finishes, both power up: she gets the green sprites, more speed and health and a palm blast, and he fires five green clouds. A 12006 placed on its own looks for the nearest free Smoke Dude.

## Voices

- **Player quips.** Put one line per row in PlayerLines.txt, run playervoice.py (Kokoro voice am_michael, works on any OS, writes the WAVs and Oggs in one go), then rebuild. The older PlayerVoice.ps1 + encode.ps1 route uses Microsoft Mark on Windows; use one route for every line so the hero keeps one voice. The quip waits for the current taunt to finish and has a nine-second cooldown. Make sure package.py picks up the new ranger WAVs.
- **Enemies.** voice.ps1 does the Shift Lead with Microsoft David Desktop. Cast.ps1 does Smoke Dude (Microsoft David) and Foot Racer (Microsoft Mark). WineVoice.ps1 does Wine Lady with Microsoft Zira Desktop. vibevoice.py does Vibe Girl with the open Kokoro TTS model (af_bella). bossvoice.py does the Superintendent's four finale lines with Kokoro am_onyx, pitched down; the captions and their lengths are in ShiftRadio.BossLine. Her lines are written as phonemes for the Minnesota vowels, and the script lists what it needs.
- All the WAV recordings and the Ogg files the game plays are already in here, so you only need the voices to make new lines.

## Art

- **indexed/** is the game-ready art. For small fixes, just edit those sprites directly.
- **vibeart.py** slices vibe1-3.png (Vibe Girl, calm, bong and powered-up sheets) into LMVGA0 to LMVGR0. It keys out the flat grey backdrop. Run it with `python -I vibeart.py`.
- **c2art.py** slices the Chapter 2 sheets in ch2art/ (generated from the Chapter 2 section of prompts.txt) into the C2 sprites: the ten enemies and bosses (frames A-H), the Regional chopper (C2HC), the Nail Gun and Lance view sprites (C2NG, C2LN), and the binder, turkey leg, golf ball and business card projectiles cut out of the attack frames. It also imports the Joe D head (C2JD) and vehicle rotations. See import_dancers.cjs for the gold-room cast. Run it with `python -I c2art.py`.
- **prompts.txt** keeps the prompts behind the character sheets.
- **NewArt.ps1** slices white.png and gold.png (Wine Lady and her wine) and the Illinois landmark atlas, then encodes her three lines and the splash.
- **mallart.py** draws the mall and café shop windows, signs, props and floors straight into indexed. It needs Pillow plus Impact, Arial and Georgia. Run it with `python -I mallart.py`.
- **midwayart.py** makes the Rotary Fest scenery and the level title cards (LMTAG), and slices band.png.
- **uiart.py** draws the menu and HUD look from hand-placed pixel data: the big and small fonts (indexed/fonts), the red selector drop, the gunmetal status bar, its red numbers and the view border. build.py runs it, so it only needs Pillow. The menu layout is in **mod/MENUDEF**, the menu colors in **mod/TEXTCOLO**, and the title plates in the menu classes at the end of mod/ZSCRIPT.
- **surfaceart.py** runs after mallart.py and midwayart.py and repaints the Woodfield and Rotary Fest walls, floors and signs so they match the shaded, gritty look of Arizona and Elk Grove. Sizes stay the same, so nothing moves in the maps. Signs use the same black band, dashed rails and Impact lettering as Art.ps1, and key doors sit on the RMPIPE steel. Without Impact it falls back to fonts/Anton-Regular.ttf (SIL Open Font License). Run it with `python -I surfaceart.py`.
- **finaleart.py** paints the Giant Wheel (LMGW A-H, eight steps of one spoke turn), the gondolas (LMGC A-D), the ending backdrop LMEND1 and the Chapter 2 card LMCH2 into indexed. It borrows propart.py's painter and nightscenes.py's night sky. Run `python -I finaleart.py --wheel-only` to update just the wheel and its four cars. The freestanding beer tent sign and the early map wayfinding panels are finished indexed artwork.
- **propart.py** runs after surfaceart.py and redraws the props that were flat shapes: the Ferris wheel, swing ride, bumper car, funnel cake, Rose Garden chandelier, roses and table, the Woodfield palm and directory, and the Rotary Fest gate. Each one is painted at four times the size with light from the upper left, then shrunk like the digitized sprites. Sizes stay the same. It also weathers the Rose Garden walls. Run it with `python -I propart.py` before arrivalart.py, which reuses these sprites.
- **bowl.py** is MAP18, Poplar Creek Bowl, and **bowlart.py** paints its PK* textures at 4x into indexed/hires with matching base sizes in indexed/textures. packart.py stores that prefix as high-quality WebP. Run it with `python -I bowlart.py`. LMROAD18 is a cropped in-game view of the front doors.
- **drivein.py** is MAP19, the 53 Drive-In, and **driveart.py** paints its DI* textures the same way (`python -I driveart.py`, after bowlart.py). HomeTarget.RollFilm in home.zs puts the films on the screen lines (80 to 82) and drops the lot gates (71 and 72). ANIMDEFS runs the DISCR3 countdown. LMROAD19 is an in-game view from Hicks Road. The ticket canopy is a 3D floor (Sector_Set3dFloor) modeled in a small sector out in the void.
- **works.py** is MAP12, the pinball factory in the Elk Grove industrial park, and **worksart.py** paints its IP* textures plus the bumper and steel ball sprites (`python -I worksart.py`, after houseart.py). Pinball machines stand on whole grid squares because the IPPLAY playfield is a flat. suburbs.zs holds the state of the rebuilt Chapter 3 maps: SuburbShift opens the engine shed (75, 78) with the blue badge, the trailers and shortcut (71 to 74) with the red one, then the closets (76, 77) and exit (70) as the bumpers go. **santa.py** is MAP13, Santa's Village, painted by **santaart.py** (SV*, `python -I santaart.py`, after worksart.py). Its facades come from facade.py, which cuts the sky above a building into narrow sectors that follow the roof and lays one picture across the whole wall, doors included. **strat.py** is MAP14, Stratford Square, painted by **stratart.py** (SQ*, after santaart.py). The breaker swaps SQDRY and SQBED for the animated SQFAL1 and SQWAT1 with ReplaceTextures and lights every sector tagged 150. The Pier Panic cabinet stands behind a false wall in Round One. **schaum.py** is MAP15, One Schaumburg Place, painted by **osart.py** (OS* textures and the OSFO/OSFB pennant sprites, `python -I osart.py`, after stratart.py). It is laid out from the 1998 county aerial. The pennants are LMPennant (12218), one every two squares along the roof. Three pay phones (tids 421 to 423) open the closets 77, 79 and 80, and HR can only be hurt after the third. **tollway.py** is MAP11, the Northwest Tollway drive, painted by **tollart.py** (TW* textures and the TWMS mast and TWJT jet sprites, `python -I tollart.py`, after osart.py). It shares the drive state in nightdrive.zs with MAP20. **callcenter.py** is MAP16, the phone company, painted by **callart.py** (CC*, `python -I callart.py`, after tollart.py); its state is CityShift in city.zs. **facade.py** holds front() and the picture fitting that these maps share. **suburbcards.py** repaints the title cards and puts an in-game view on each drive-up backdrop. **diner.py** is MAP23, the Midnight Grill on Higgins Road, painted by **dinerart.py** (DN*, `python -I dinerart.py`, last). Trailers and the dispatch shack use a sky ceiling one unit above the roof so nothing is drawn in the air above them. **station.py** is MAP26, WSEX 92.7, painted by **airart.py** (WX*, `python -I airart.py`, after dinerart.py). **club.py** is MAP25, B'Ginnings, painted by **clubart.py** (BG*, `python -I clubart.py`, after airart.py). Its el bridge, stoplights and street signs are 3D floors: slab() makes a control sector off to the side whose one line carries special 160.
- **house.py** is MAP21, the house party on Tonne Road, and **houseart.py** paints its HM* textures (`python -I houseart.py`, after bowlart.py). The house is a 1950s builder ranch and no particular address. A soffit sector along each outside wall carries the HMROOF shingles, with a lower strip of sky in front so the roof has a ridge. HomeShow drops the fence (75) when the basement key is taken, and HomeTarget opens closets 71 to 73 as the amps break. HomeEcho needs the music room to stay north of y 12.
- **video.py** is MAP22, Channel 3, and **videoart.py** paints its CV* textures (`python -I videoart.py`, after houseart.py). Two of its areas are soundstages with painted backdrops, so they have a truss ceiling instead of sky. A room lays its own solid walls, so doors, gaps and pictures are queued with `late` until every room is down. HomeShow lights the tape (ids 140 to 175), opens the lockup (72) when the key is taken and the party closets (71, 73) when the remote is grabbed.
- **officeart.py** paints the MAP09 and MAP10 surfaces with surfaceart.py's toolkit, so they match Chapter 1: office drywall, carpet, ceiling tiles and troffers, cubicle fabric, the dawn curtain wall, elevator doors and button panels, server racks, the helipad, gold urinals and the BADGE / EXEC / REGIONAL key doors (LO*), and the warped memories for the secret level (LX*): smoke walls, the Arizona rock and sand melting, the Rose Garden storefront hung upside down and the tinted Woodfield court. Run it with `python -I officeart.py` after surfaceart.py.
- **hazardart.py** draws the hazard art straight into indexed: escalator treads, risers and handrails (LMESC, LMESCR, LMHAND), the lane lights (LMES), the swing ride at full spin (RFTL E-H, cut from frames A-D), the power pole and sparks (LMPW, LMZP), the WET FLOOR sign and wet tile (LMWF, LMWETT) and the baler (LMBALR, LMBALS). It also writes the arc, bell, bump and sizzle sounds with FFmpeg. Run it with `python -I hazardart.py` after propart.py and goldart.py.
- **arrivalart.py** makes the level arrival intro: the white Ford Tempo from **tempo.png** (Jeff's side-profile art, with spinning wheels and a brake-light frame) and the ten places it rolls up to (LMROAD1-10), built from the finished sprites and textures in indexed. Run it with `python -I arrivalart.py` after midwayart.py. The Woodfield and Rotary Fest scenes are painted by **nightscenes.py** (dithered skies, per-panel and per-brick colour, lamp light pools and bloom), and the Chapter 2 stops by **regionalscenes.py** with the same tools: O'Hare Terminal 1's arrivals curb under the departures deck, the Rosemont hotel, skybridge and convention center with the kickoff banner, the Medieval Times castle on Roselle Road at night, the Busse Woods preserve sign, elk pasture and picnic shelter, Regional's glass tower on Golf Road at 6 AM, and the melted Chapter 1 of Inside Larry's Mind. arrivalart.py also makes the Chapter 2 title cards (LMTAG5-10) to match midwayart.py's Chapter 1 cards; on a PC without Impact it uses the bundled Anton, widened to Impact's shape. ShiftRadio.Tempo in mod/ZSCRIPT plays it for 6 seconds at the start of every map.
- **tempoart.py** cuts the parked Tempo (LMTV, five rotations plus the burnt-out wreck) from Jeff's four-view sheet **tempo4.png** and his side profile tempo.png, paints the driver's seat (LMDASH, the zebra-covered wheel LMWHL0-6, the pine air freshener, windshield cracks, splats and steam) and the road textures (ROAD CLOSED board, barricade stripes, Grove Gas canopy sign, pump face, Food Mart front). Run it with `python -I tempoart.py`. **temposound.py** synthesizes the engine loop, horn, crash, thump, splat, door, hit and fire sounds straight into mod/sounds (`python -I temposound.py`, needs FFmpeg).
- **castleart.py** paints MAP07 Medieval Times: the castle front and MEDIEVAL TIMES marquee (MTCASTL, MTSIGN), portcullis, banners, arena seating, rail, sand and lanes, dungeon, stables and throne room materials, the key signs and the wall torch and sword-in-the-stone sprites (MTTR, MTSS). Run it with `python -I castleart.py` after surfaceart.py.
- First-person sprites and their hires counterparts are authored in indexed. The same applies to the castle oak doors, Busse gate, barn and bunker panels, portable toilets, dock pilings, school and drive-in walls, elevator interiors and TV displays. Keep the indexed art when regenerating older scenery. Run walk_audit.py after a map build to check the Busse secret entrances and the route out of the reward grove.
- **busseart.py** paints MAP08 Busse Woods: the sky (BWSKY), tree lines, grove, lake bank, grills, the key signs, the chase backdrop and street signs (BWSUBUR, BWHIGG, BWGOLF, BWSCHM) and the Regional office front. It also renders Regional's limo, the parked cars and the pontoon boat as small 3D models (BWLM, BWCR, BWPN). Run it with `python -I busseart.py` after castleart.py.
- **interart.py** paints the three road maps for the intermission: LMIMAP1, Phoenix to Elk Grove Village on I-17, I-40, I-44 and I-55, LMIMAP2, the Northwest suburbs with Busse Woods, Woodfield and Lions Park, and LMIMAP3, Chapter 2's map zoomed out from the same street plan to take in O'Hare, Rosemont, I-90, Medieval Times at Roselle Road and Regional's tower on Golf Road. The legs are O'Hare to Rosemont, Rosemont to Medieval Times, Medieval Times to Busse Woods, Busse Woods to Golf Road, and the drive nobody remembers from the secret level back to Medieval Times. MAP06's secret exit gets the plain NOW ENTERING card. The US outline comes from usmap.json, a simplified cut of Natural Earth's public domain 1:50m states, countries and lakes. It also rewrites the generated routes and stop labels in mod/scripts/intermission.zs, so run it again after moving a route. It needs Pillow and Shapely. Run it with `python -I interart.py`.
- **PlayerFaces.ps1** turns faces.png into the 42 status bar slots from 9 expressions, and **Roster.ps1** adds them to Sprite Sheet.png. faces.png is a private master that only lives on the dev PC, so it isn't in the ZIP or on GitHub. Without it, the script keeps the faces already in indexed/graphics.

To regenerate all the art from the sheets, run this from Source. It needs the Impact font, and it **overwrites anything you hand-edited** in indexed.

```powershell
./NewArt.ps1
./Title.ps1
./Compact.ps1
python midwayart.py
python -I surfaceart.py
python -I propart.py
python -I hazardart.py
python -I finaleart.py
python -I castleart.py
python -I busseart.py
python -I arrivalart.py
python -I interart.py
./PlayerFaces.ps1
./Roster.ps1
python build.py
python package.py
```

## Music

build.py runs score.py, which writes a short MIDI take on Tha Crossroads for the car radio plus four original combat pieces, one per map, each with its own band and groove: desert thrash with a western trumpet for Arizona, night-drive industrial funk for Elk Grove, store muzak that turns into late-90s electro for Woodfield, and a punk carnival waltz for Rotary Fest. Chapter 2 adds six more (LMRUN5-10): jungle breakbeat with the terminal chime for O'Hare, corporate keynote synth-pop with applause stings for the Rosemont kickoff, a 12/8 harpsichord-and-trumpet gallop for Medieval Times, bluegrass punk with banjo and fiddle for the Busse Woods picnic, organ-and-choir doom metal with a hold-music break and a helicopter for Regional's office, and for Inside Larry's Mind a slowed, pitch-bent dream of the Chapter 1 tunes. The `gain` argument to `song()` keeps them level with each other. The radio cue is built from [chord references](https://www.cifraclub.com/bone-thugs-n-harmony/tha-crossroads/) and has no recording in it.

## Testing

After building, run `python qa.py`. It makes a separate Engine/qa.pk3 with teleport and combat shortcuts. Those shortcuts and any test saves never end up in the real game.

From the parent of the game folder:

```powershell
& './Larrys Mind/Source/test.ps1' -mod qa.pk3 -commands '+wait 34 +netevent arrive +netevent smoke +wait 55 +netevent health +netevent sword +wait 23 +netevent health'
```

Add `-map 2`, `-map 3` or `-map 4` for the other levels. Events you can fire with `+netevent`:

- **Any map:** `go X Y` and `turn ANGLE` (teleport anywhere, e.g. `+netevent go 470 -480` on MAP01 for the gold room), god, give (Gold Cannon and cells), secrets (secret, item and kill counts), sec and `ceil X Y` (sector heights, handy for shutters), arrive (skips the Tempo intro), wine, smoke, sword, sound, health, shoot, quiet (clears enemies so you can look at geometry), and where, keys and check (print position, keys and door heights). t1 through t4 drop you just short of each map's key pickup, so walking forward trips the real ambush.
- **MAP01:** west, mine, closet, key, gate, boss, dump, red, out
- **Elk Grove's drive:** tempo (car state, speed, HP), wreck (totals the car you're in). quiet clears the road of enemies first.
- **MAP02:** pasture, pirate, blue, busse, park, yard, dock, finish, cafe, dining
- **MAP03:** court, kb, eb, up, down, loft, upper, yellow, ld, perfume, garage, end
- **MAP04:** meal, path, ball, rides, mirrors, pass, bump, cars, kiosk, last, status, cake (then walk forward into it), lot (the Giant Wheel lot entrance), `hurt N` (damage the finale boss), bossstat (his health and phase) and clockout (end the map and play the ending)

In a normal game, E skips the five-second intro after the first quarter second. The shortcuts and invulnerability are good for checking geometry and progression. They tell you nothing about difficulty, so play it for real too.

## Places and references

None of the maps are exact. Each one squashes real places into something fun to play, and the signs, scenery and the water tower are original takes.

**Elk Grove Village (MAP02)**

- [Busse Woods and the elk pasture](https://fpdcc.com/places/locations/busse-woods/)
- [Pirates' Cove and its ship](https://www.elkgroveparks.org/wp-content/uploads/2023/12/Elk-Grove-Park-District-ACFR-22.pdf#page=8)
- [Busse Road and the business park](https://www.elkgrove.org/home/showpublisheddocument/2675/635931396139270000#page=42)
- [Rose Garden Café, 800 E Higgins](https://rosegardencafeelkgrove.com/) and its [dining room](https://rosegardencafeelkgrove.com/elk-grove-village-rose-garden-cafe-party). The in-game café borrows from the newer building. Seating, doors and pickups are made up.

**Woodfield Mall, 1998 (MAP03)**

The layout follows the directory on page 12 of the 2018 map below. The short Marshall Field's link faces the long forked wing, with Sears across from JCPenney. Either key card can come first. The escalator lanes link the fountain to the upper level, where the walkway is a 3D floor on tag 88. The diagonal branch goes to Nordstrom, and the red key fight is on the Lord & Taylor floor. Each store approach opens a service shutter for the trip back. The directory is from years later, so it doesn't prove where any shop actually was in 1998.

- [Woodfield layout, 2018, page 12](https://uniqlo.scene7.com/is/content/UNIQLO/us_site_assets/image_assets/site_assets/2018/09/092618_woodfield_NSO_lp_update/Woodfield_Newspaper_SinglePage_12_FINAL_R1.pdf#page=12)
- [Schaumburg Township District Library on the 1995 expansion, Center Court and waterfall](https://ourlocalhistory.wordpress.com/2015/01/11/woodfield-mall-photos/)
- [Local history and memories of the aquarium and fountain](https://ourlocalhistory.wordpress.com/2010/07/04/woodfield-mall-opening-day/)
- [1998 account of Schaumburg shopping](https://www.latimes.com/archives/la-xpm-1998-jan-01-mn-4040-story.html)
- [Electronics Boutique catalog and Woodfield memories](https://huguesjohnson.com/scans/EBFall87/)
- [Later record of KB Toys at Woodfield](https://www.arlingtoncardinal.com/2008/11/woodfield-black-friday-deals-and-info-for-woodfield-mall-on-the-friday-after-thanksgiving/)

**Rotary Fest, 2002 (MAP04)**

It runs south to north from a hand-drawn sketch. You start under the pole tent facing the food, curve past the tennis courts on the left and the ball diamond in front of the school on the right, and end up in the ride lot. The shops, the walk-through House of Mirrors and the Bumper Cars arena are made up for gameplay.

- [June 2002 fest calendar](https://www.festfinderfor60srock.com/web%20pages/150m/sumr02p1.html)
- [Elk Grove High School photos](https://www.homes.com/school/elk-grove-village-il/elk-grove-high-school/cv4mysrsv1jbv/)

## Two-chapter playtest

This branch includes Regional from draft PR 21 and the Chapter 1 changes through v1.0.9. New Game begins in Arizona. Level Select includes the nine main maps. Use the giant bong in Rosemont suite 1420 for MAP10, which rejoins the regular route at Medieval Times. The two chapters have separate endings.

The default build includes Bone Thugs-N-Harmony’s “Tha Crossroads” from `radio/crossroads.mp3`. The Tempo starts 52 to 238 seconds into this 4:43 recording on each ride. Use `python build.py --no-radio` to omit the MP3 or `python build.py --radio "path/to/track.mp3"` for an alternate copy of the same edit.

A base texture with an opaque hires replacement is never seen, since the engine only takes its name and size. The packer stores a small lossy copy of it (pack_covered in packart.py). To keep updates below 100 MiB, it also stores wide, opaque hires panoramas at full resolution as quality 96 JPEGs with full chroma detail. For other artwork it uses lossless WebP when it reduces the size of large opaque graphics, textures and hires art. It checks every WebP image against the original pixels. Editable PNGs remain in Git.

- `python combat_audit.py` checks Chapter 1 spawn clearance and encounter counts. The map compiler also checks that the lines for interactive switches exist.
- After a build run `python barrier_audit.py` for blocking lines, firing paths and shutter seams, `python scenery_check.py` for tree placement and `python walk_audit.py` for enemy and key reachability across all 27 maps. Run `python air_audit.py` for the five new maps and see [OHARE.md](OHARE.md) for the airport playtest. The walk check models level geometry with tagged doors open and separately tests individual locks. It treats scripted ride destinations as starts.
- For a test build, `python qa.py` adds `netevent sight X Y` and `netevent testshot X Y` to check an enemy's view and launch a projectile toward Larry. Use `netevent hp` to read his health. These events stay out of the release PK3.
- `voicecast.py` defines the synthetic cast and renders the additional lines. The player, Vibe Girl, finale and Chapter 2 keep their original speech using the matching voices. The gull and falcon have their own calls.
- `c2art.py` imports the Chapter 2 sheets. `import_panels.cjs` imports the mall and fair atlases. Run `node import_scenery.cjs path/to/surfaces` **last** if you rebuild the art from the separate scenery archive. It uses Sharp, replaces the arrival panels above the animated road, fits the road signs and writes high-resolution texture replacements under `indexed/hires`. The optional perimeter.png atlas supplies green park fencing and blue freight yard panels. The base textures establish the world dimensions.
- `qa.py` writes a separate local test package. Keep the normal game package for playing. The test scripts and driving inputs are excluded from the private playtest ZIP.
