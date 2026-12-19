# Larry's Mind

[**Download for Windows**](https://github.com/doc-crane/larrys-mind/releases/latest/download/LarrysMind-Windows.zip) · [What's new](https://github.com/doc-crane/larrys-mind/releases/latest)

Grab a shotgun in the Arizona desert and fight your way to Rotary Fest, 2002. Along the way you'll dodge a katana, clouds of bong smoke, a whole lot of flying white wine and a girl who just wants to grab you and hit the bong.

![The Shift Lead throwing plasma in Arizona](Visiting%20Arizona.png)

## Play it

1. Download **LarrysMind-Windows.zip** from the link up top.
2. Right-click it and pick **Extract All**.
3. Open the **Larrys Mind** folder and double-click **PLAY LARRYS MIND.cmd**.

That's it. There's no installer and no account, and you don't need to own any other game. It runs offline. Windows might warn you about an unknown publisher because the build isn't signed. That's normal for a small homemade game like this.

**WASD** move · **Mouse** look · **Left-click** shoot · **E** doors and switches · **Tab** map · **F2 / F3** save and load · **Esc** menu

## Updates

Just launch the game. It checks for a new version, installs it and then starts. If you're offline it starts the version you have. Your saves and settings are left alone, and the old version goes into the Backups folder in case you want it back. The levels got bigger in v1.0.4, so start a level fresh instead of loading an old save.

**Still on v1.0.0?** That version can't update itself. Grab the ZIP above once, extract it into a new folder and you're covered from then on. Keep the old folder if you want your saves.

To check by hand, close the game and run **Check for updates.exe**.

## Chapter 1

Every level opens with the white Ford Tempo rolling up to wherever you're headed. Press **E** to skip it. **Esc → Level Select** jumps to any map or changes the difficulty. There are five difficulties, from Mom's Driving (double ammo, half damage, fewer enemies) up to Double Shift (half again as many enemies) and Yo What The Fuck (Doom's Nightmare).

![The Ford Tempo pulling up to Elk Grove Village](Ford%20Tempo.png)

Between levels you get a shift report (kills, items, secrets and your time against par, plus a performance review), then the Tempo drives the road map to the next stop. Any key skips ahead.

It starts easy and gets meaner every map. You pick up one new gun per level, the crowds get bigger, and the Superintendent gets tougher each time you see him.

**01 · Visiting Arizona.** Get the yellow key in the mine, then head down the slot canyon to the Pump Station and throw the switch to open the yard. Take the red card off the Superintendent and the exit drops you straight into Illinois.

**02 · Elk Grove Village.** Head past the elk pasture and over the Pirates' Cove boardwalk, then through the business park. The depot gate won't budge until you throw the switch in the rail yard signal house. Stop into Rose Garden Café on Higgins on the way, and check behind the counter.

![Higgins Road, the elk pasture and the water tower](Elk%20Grove%20Village.png)

![Inside Rose Garden Café](Rose%20Garden%20Cafe.png)

**03 · Woodfield Mall, 1998.** The keys are in KB Toys and Electronics Boutique, in either order. Ride the escalator up from Center Court, decide whether the Nordstrom detour is worth it, then fight through Lord & Taylor and both levels of the parking deck to get out. This is a made-up version of the mall. Distances are squished, and the store directory is mostly imagination.

![Center Court and the fountain at Woodfield](Woodfield%20Mall.png)

**04 · Rotary Fest, 2002.** Leave the band in the beer tent and cut through the food stands. Funnel cakes give you health and a speed boost. Swing by the Lions Park pool for the yellow pass in the bath house, then walk the Ghost Train to get the pass for Bumper Cars. The red pass there opens the gate to the back lot, where the Superintendent makes his last stand at the Giant Wheel. He fights you on the asphalt, jumps on the wheel and rides it while his Shift Leads clock in, then comes down mad when it jams. Put him down, clock out at the booth behind the wheel, and Chapter 1 ends.

![Vibe Girl and Smoke Dude walking out of the beer tent](Rotary%20Fest.png)

### The gold rooms

Every level hides a gold room behind a wall with gold seams in it. Inside: coin piles for health, dancers throwing money in the air and the **Gold Cannon** sitting on a pedestal. Good luck finding all four.

![A gold room](Gold%20Room.png)

## Who's after you

- **Shift Lead** fires plasma and yells about productivity. Goes down fast. The **Superintendent** is the big one, and he's holding the red key. At Rotary Fest he's the final boss.
- **Smoke Dude** blows a spread of bong smoke. Strafe out of the way.
- **Vibe Girl** rolls with Smoke Dude. She drifts toward you real slow, then grabs on and squeezes, and you crawl until you break free. If she gets to his bong, they both go green and fast. Take her out before she gets there. "What's up though."
- **Foot Racer** only has a katana, but he's quick and tough. Back off when he winds up.
- **Wine Lady** scowls, then whips white wine at you. Move when the glass goes up.

Every character talks and has their own caption color, including you. All the animation frames are on the [sprite sheet](Larrys%20Mind/Sprite%20Sheet.png).

## What you're packing

You pick up one new gun per level. Each one hits exactly as hard as the Doom weapon it stands in for.

1. **Mag-Lite.** A four-cell flashlight in black aluminum. You start with it.
2. **The Nine.** A beat-up 9mm. Also from the start.
3. **Ranch pump** (you start with it) and the **coach gun**, a side-by-side with outside hammers, from Elk Grove on.
4. **Tec-9.** Shares the 9mm with the Nine. Found in Arizona.
5. **Firework launcher.** A mortar tube duct-taped to a PVC frame, lit with a barbecue lighter. The shells whistle and go off in a starburst. Woodfield.
6. **Bug zapper.** A backyard zapper bolted onto a cordless drill, running on batteries. Rotary Fest.
7. **Gold Cannon.** Sitting on a pedestal in every gold room.

Ammo comes the way you'd find it: 9mm boxes, buckshot, firework shells and crates, D batteries and car batteries, and a fanny pack that doubles what you can carry.

Single player. Cartoon violence, lots of swearing, booze and weed jokes, and bikini dancers in the gold rooms. The characters are fictionalized.

## Under the hood

Want to mess with the maps or build it yourself? Start with the [build notes](Larrys%20Mind/Source/BUILD.md). If you're the one shipping updates, see [publishing](PUBLISHING.md).

The ZIP comes with the unmodified [UZDoom 5.0.4 engine](https://github.com/UZDoom/UZDoom/tree/5.0.4) and [Freedoom Phase 2 v0.13.0](https://github.com/freedoom/freedoom/releases/tag/v0.13.0). Their licenses and credits are in the Engine folder. Larry's Mind is an independent game. The green Code button and GitHub's source archives are for developers. Players should use the download link at the top.
