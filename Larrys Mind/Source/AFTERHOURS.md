# Corporate and Off the Clock

The four chapters play in sequence. Level Select also lets you start at Lower Wacker for Chapter 3 or After the Bell for Chapter 4. The standard build command in BUILD.md includes the new maps without the personal radio recording. The two drives use the same Tempo as the earlier chapters.

| Map | Goal | Optional route or trick |
| --- | --- | --- |
| 11 · Lower Wacker | Follow the amber ramps to the toll gate. Cross the stripe. | Clip all three time clocks for 500 points. |
| 12 · Second Shift | A pinball factory in Elk Grove’s industrial park. The blue badge is in the boxcar on the rail spur and opens the assembly floor. The red badge is at the far docks, past the cabinet shop and the warehouse racks. It opens the prototype, a table the size of a building. Shoot out all three bumpers and leave through the Extra Ball dock. | Each badge opens doors behind you. The steel ball flattens everybody, not only you. Three secrets: the scrap bin in the cabinet shop, the returns rack in the warehouse and a wall in the supervisor’s office. The phone behind that wall leads to MAP16. |
| 13 · Off Season | Santa’s Village in Dundee, closed for the winter. The elf key is on the workbench at the back of Santa’s House and opens the Toy Factory. Climb to the catwalk and light the tree. That opens the Polar Dome, where the Conductor is on the ice. Beat him and board the Magic Train behind the rink. | Taking the key opens the fireplace. The tree wakes the puppet stage and the ticket rooms. Move when he marks the ice, and stop early because it is slick. Three secrets: the naughty list, Rudy’s stall and a cracked peppermint. |
| 14 · Everything Must Go | Stratford Square in Bloomingdale, after its last day. The blue key is on Round One’s prize counter in the west wing and opens the mall office. Throw the breaker: the lights, the waterfall, the escalators and the glass elevator come back. The red key is in the empty Montgomery Ward upstairs and opens Theatre 1. Walk to the front row, clear the audience and take the fire door. | Each key and the breaker open shops behind you. Three secrets: behind the waterfall, a cracked mirror in Ward’s and a cabinet in Round One that says it’s out of order. |
| 15 · Corporate | Pull the three lines, finish HR and hang up. | Strafe when OfficeBot leans back. It locks its aim before launching. |
| 16 · Please Hold | Answer the gold phone, then take the east lift back to MAP13. | Cross the toner and move north. |
| 17 · After the Bell | Fire at the west and east hoops in the gym to open the way out. | Both aisles work. |
| 18 · Gutterball | Poplar Creek Bowl. Take the staff key from the lounge stage, open the blue pin deck door and throw the breaker. Then stand on the lane 13 arrows and fire or press E to roll. | The token activates Channel 3 in the east arcade and leads to MAP22. |
| 19 · The Last Drive-In | The 53 Drive-In. Take the blue key from the playground under the big screen, open the snack bar projection door and light that projector. Then light the west and east projectors. Use the image behind the big screen. | Each projector drops the gate to the next lot. Taking the key empties the restrooms. |
| 20 · Arlington Heights | Drive through the garage. | The detour doubles pin and ram points. 1,500 points from pins alone starts Gold Rush once and pays 1,000 extra. |
| 21 · One More Song | A house party on Tonne Road in Elk Grove. The basement key is in the backyard shed, and taking it drops the fence behind you. Downstairs, fire near each amp to draw Larry’s echo to it. Each broken amp opens a closet. Use the radio after the third hit. | Start at the south amp. Three secrets: a loose panel in the bar, one in the laundry room and one in the garage. |
| 22 · Channel 3 | Follow the tape through the video store and into the big TV. Take the staff key from the saloon, open the stockroom at the back of the store, then go through the graveyard, the haunted house and the crypt to the birthday party. Grab the gold remote and use the north TV to reach MAP19. | Three secrets: a tape shelf in the store, the back of the bank and a slab in the crypt. |

## Pier Panic

A and D move, W or alt fire jumps, primary fire shoots. Grab a pink S for spread and a life. The Ferris wheel at the end has 26 HP. Five lives and a 90-second timer are local to the cabinet. Win, run out of lives, time out or hold S to return. The arcade handler stays in MAP14 so the player's inventory and booth switches survive. The return marker is MapSpot 1420. The score record lasts for the current visit. The game discards held fire until it is released on return.

## Developer notes

- The game loads the finished indexed art and sounds on an ordinary build. Run `python build.py` in Source. Each map has its own MIDI score. The arcade track is LMPIERST.
- Geometry is in city.py, home.py and nightdrive.py. Their handlers, the bot and the arcade are in mod/scripts. Menu and chapter-level voice triggers are in mod/ZSCRIPT. The ten standard stops and two secret levels use the existing map compiler.
- To re-import the optional numbered masters run `node afterhours.cjs path/to/masters` with Sharp and @napi-rs/canvas. The first six sheets provide the walls and backdrops, then come two bosses, the arcade sheet, the skyline and the OfficeBot. cityart.cjs, homeart.cjs and nightdrive_art.py supply additional signs and props.
- Regenerate the supporting cast with `python latevoices.py` in the voicecast.py environment. The original Smoke Dude returns in MAP20. Relief Larry blends the original Larry profile with a second voice and a delay.
- The QA script writes a separate Engine/qa.pk3. Do not ship that archive or the local recording.
