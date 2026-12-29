# Chapter 5 · Dead Air

One More Song leads straight to Midnight Grill. Start a fresh level to load the revised encounters. The chapter starts with fresh health and weapons. Weapons carry across the rest of the chapter, including the bonus stage. Each level is also laid out for a pistol start.

## Route

| Map | Stop | Route |
| --- | --- | --- |
| 23 | Midnight Grill | A chrome diner on Higgins Road. Your blue order ticket is on the stage in the party room, east. Open the blue kitchen door behind the counter. The red key hangs with the beef in the walk-in cooler. The red door leads through the office to the truck yard. Ring the driver from the dispatch shack and leave through the north gate. Each key and the bell open closets behind you. Three secrets: a jukebox, a mirror and a trailer. |
| 24 | All Skate | Orbit Skate Center, Palatine. Blue key behind the skate rental, west. Blue door to the locker room for the red key. Red door to the sound room, east. Press ALL SKATE, last the 30 second song, then leave by the back door at the north end. The dead VHS QUEST game in the snack bar hides the PLAY panel to MAP27. |
| 27 | Tracking Error | Use PLAY behind the dead arcade game at Orbit. Three numbered doors, any order: dinner (1, west), the lot at Busse Woods (2, north) and the bucket game (3, east). Press the heart at the end of each date. Each one opens closets. The third raises the curtain, and the exit to the club is on the stage behind it. Three secrets: the wrong plywood backstage, a crooked picture in the restaurant and bucket seven. |
| 25 | Sound Check | B'Ginnings, the Schaumburg rock club from the 1970s, built like a Chicago street indoors. The blue key is in the arcade on the east side. The blue door in the tavern leads up to the west el platform and the red key, which also opens the train gate, so the el bridge becomes a way across. One mixer is on the east platform, up the arcade stairs. The other is in the sound booth behind the red stage door. Both raise the curtain to the loading dock and the exit. Three secrets: a dressing room mirror, the keg cooler and a system map. |
| 26 | Dead Air | WSEX 92.7 in Arlington Heights. The blue key is in the record library, east of the lobby. The blue door leads backstage. The red key is in the production room on the west side of the hall and opens the booth across from it. Hit ON AIR to open the big studio. The DJ fires three rings at once. Use either MONO panel to cut him down to one. His death opens the door behind the stage. Pull the main breaker in the transmitter hut and leave through the north gate. Both keys and the breaker open closets. Three secrets: a gold record, a record shelf and a loose fence board. |

Press **E** at eye-level controls and doors. Tab shows the map. The two mixers work in either order. The level remembers the first switch and changes the on-screen directions. The secret game show, MONO switches and gold rooms are optional.

## Encounters

The compiler adds individually placed enemies and supplies after the regular skill pass. See `encounters.py` for each group and clearance checks. The default difficulty is Funnel Cake Break. Mom’s Driving gets alternate light support enemies and all added supplies. Some tougher guards appear from Clocking In upward.

| Difficulty | Enemies in Chapter 5 | Total on all 27 maps |
| --- | ---: | ---: |
| Mom’s Driving | 219 | 1,105 |
| Funnel Cake Break | 280 | 1,233 |
| Clocking In | 325 | 1,726 |
| Double Shift | 508 | 2,641 |
| Yo What The Fuck | 508 | 2,641 |

Counts include placed bosses, all secret stages and driving targets. They exclude summons and respawns. Individual shift reports count only actors flagged for the kill tally. For directions and the controls-only airport test see [O’Hare](OHARE.md).

## Rebuild and test

Run `python build.py` from Source as described in [BUILD.md](BUILD.md). Indexed artwork, scores and voices are included. The default build includes the Tempo radio recording.

- `diner.py` builds the diner and `dinerart.py` paints its DN* textures. `club.py` builds the rock club and `clubart.py` paints its BG* textures. `station.py` builds the radio station and `airart.py` paints its WX* textures. `rink.py` builds the roller rink and `rinkart.py` paints its OR* textures. `dating.py` builds the game show and `dateart.py` paints its GS* textures. `deadair.py` only picks the right one. The episode table and exits live in `mod/MAPINFO`. The DJ, switches and hints live in `mod/scripts/deadair.zs`.
- To re-import the three original sheets, use `node deadair_art.cjs path/to/masters` with sharp and @napi-rs/canvas. Files are txart0.png and txart1.png for the venue panels and txart2.png for the DJ. Rebuild after importing.
- `score.py` produces five original MIDI tracks during the build. Optional `latevoices.py` uses the offline Kokoro setup from voicecast.py to regenerate the late chapter voices.
- Run `python air_audit.py` to check all five new maps, switch access, keys, exit locks and each numbered door. Also run `python barrier_audit.py`, `python walk_audit.py`, `python scenery_check.py` and `python combat_audit.py`. The geometry tests do not play through combat.
- For controlled engine tests only, `python qa.py --advance` generates a separate test package with automatic report advancement. Never distribute the QA package.
