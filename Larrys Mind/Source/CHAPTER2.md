# Chapter 2: Regional (build contract)

Jeff approved the plan on 2026-12-19. The plan doc and the top-down drawings are the spec:
the drawings are in the project files under `chapter-2/` and the data behind them (rooms,
doors, things, all in 128-unit squares) under `chapter-2/source/map05.py` to `map10.py`.
Convert a drawing square to map units with `x = 128*tx`, `y = -128*ty` (north is up in both;
shift the whole map if you like, the compiler doesn't care). Keep every room, door, key,
secret and hazard the drawing shows. Counts are for the normal skill; `skill_pass` builds
easy and hard.

**Art rule from Jeff: everything must look like Chapter 1.** Use the same pipelines and the
same look: shaded ~255-colour materials and Art.ps1-style signs (black band, dashed rails,
Impact), props painted big and shrunk like propart.py, digitized-looking sprites, the
Chapter 1 HUD and fonts. Reuse Chapter 1 textures wherever they fit (concrete, steel, brick,
grass, road, lake water, gold room) before making new ones.

## Maps

| Map | Module (Source/) | Name | Exit |
|---|---|---|---|
| MAP05 | ohare.py | O'Hare, Terminal 1 | normal exit (243) |
| MAP06 | rosemont.py | Rosemont, Regional Kickoff 2002 | 243, plus secret exit 244 at the giant bong in Suite 1420 |
| MAP07 | castle.py | Medieval Times, Schaumburg | 243 |
| MAP08 | busse.py | Busse Woods, Company Picnic | 243 at the limo (Tempo chase optional, Jeff said yes) |
| MAP09 | office.py | Regional Office, Schaumburg | Regional's death ends the chapter (LMEnding2) |
| MAP10 | mind.py | Inside Larry's Mind (secret) | 243, returns to MAP07 |

Each module defines `build(kit)`. `kit` has `layer, slab, sign, obj, doors, octagon, rock,
box, Polygon` from level.py. level.py compiles every module that exists, so maps can land
one at a time. MAPINFO entries, Level Select entries (05-09) and the ending are already in.
MAP05 resets health and inventory (pistol start, like a new Doom episode).

Door tags: keep the Chapter 1 rules (tags under 60 are use-doors; remote shutters 60+ and
never touching a 0-height background sector). Each map has its own tag space.

## Actor numbers (mod/MAPINFO)

| Num | Class | Role |
|---|---|---|
| 12100 | RentACop | Hitscan taser grunt (Doom zombieman). 50 HP. Drops a clip. |
| 12101 | CartGuy | Charger pushing a cart train in a straight line (pinky). 110 HP. |
| 12102 | LanyardBro | Fast weak swarmer, flings business cards (lost soul on foot). 25 HP. |
| 12103 | Gull | Flyer, swoops and pecks. 30 HP. O'Hare apron, Busse Lake. |
| 12104 | Wench | Lobs turkey legs in an arc. 80 HP. Medieval Times. |
| 12105 | Falcon | Gull's castle twin (falconry show). 30 HP. |
| 12106 | CastleKnight | Heavy, mace, shield blocks shots from the front (Hell Knight). 260 HP. |
| 12107 | DistrictManager | Red-key holder on MAP05/06/08; first arg = round 1, 2 or 3. Drops the red key. |
| 12108 | RedKnight | MAP07 mounted champion. Drops the red key. |
| 12109 | Regional | MAP09 final boss, 3 phases (desk, window/roof, helicopter door). |
| 12110 | JoeDHead | MAP10 secret boss: Joe D's giant face in the wall (Icon of Sin style, rockets into the brain). |
| 12111 | NailGun | Weapon pickup, new (MAP06 contractor booth). |
| 12112 | Lance | Weapon pickup, new melee with a charge (MAP07 armory). |
| 12120 | RegionalLimo | MAP08: Regional's limo. Drives a MapSpot route (arg0 first tid, arg1 count); keeps just ahead of the player. |
| 12121 | ParkedCar | Parked car prop, arg0 = paint (0-3 sedans, 4 police cruiser). |
| 12122 | SwordStone | MAP07 sword-in-the-stone plinth (use it to open the display case secret). |
| 12123 | LMRelay | Runs its own thing special when activated (Thing_Activate). Used for boss-death chains. |
| 12124 | MTTorch | MAP07 wall torch. |
| 12125 | BussePontoon | MAP08 pontoon boat: a bridge actor that runs a MapSpot route while the hero stands on it. |
| 12126 | ChaseCue | MAP08: cuts to the Tempo on Higgins Road and starts the limo chase. |
| 12127 | SpillwayControl | MAP08 spillway current; activating it shuts the floodgates. |
| 12128 | LakeWater | MAP08 swimming: slows the hero and swaps to bare hands in the lake sector. |

Existing Chapter 1 numbers keep working (12001-12006 enemies, gold room 12060-12064,
hazards 12070-12076, TempoCar 12077). Smoke Dude still brings Vibe Girl.

Threat values for `skill_pass` are in level.py (THREAT and BOSS).

MAP07/MAP08 code lives in mod/scripts/castlebusse.zs; shared room helpers for both maps are
in c2rooms.py, the chase road in chase.py (called at the end of busse.py). The chase reuses
the Chapter 1 TempoCar (12077) and its LMTV sprites, so changes to the Chapter 1 Tempo carry
over to the chase.
