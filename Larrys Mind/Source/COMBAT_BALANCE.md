# Combat, encounters, and pickup balance — first pass

The aim is readable, spatial combat puzzles, rather than enemies forming a single
blob. This is an original game using a retro shooter engine, not a recreation
of another game's maps. Keep each opponent's tell and voice intact.

## AI roles
- Shift Lead: 175–340-unit midrange fighter, alternating strafes, backs up,
  and uses staggered plasma attacks.
- Superintendent: heavy territorial fighter, slow strafes, 120–390-unit
  preference, long random burst cooldown.
- Smoke Dude: 285–540-unit area-denial shooter; soft 300-unit home radius.
  His partner and boosted attack remain intact.
- Wine Lady: 230–440-unit throwing range, lateral movement and retreat.
- Foot Racer: classic fast melee pursuit and existing telegraphed swing.
- Vibe Girl: retains partner handoff and grab, but cannot finish a failed
  handoff or hold through an obstructing wall or significant height change.

Visible ranged enemies can still fire at the edge of their soft territory.
Native chase logic handles blocked routes and out-of-sight targets; movement
uses collision checks and does not permit deliberate drop-offs. These are
distance preferences, not invulnerability zones.

## Map and resource intent
- Arizona: isolated initial fight, optional flank pressure on higher skills,
  opposing pump-station threats, radiation suit before sludge, smaller shell
  pickups, melee pressure beyond the shutter.
- Elk Grove: boardwalk SSG payoff; layered container-lane and signal-house
  fights; useful depot armor cache; cafe detour now offers Berserk, not another
  Soulsphere. Fixed enemies near truck/wall.
- Woodfield: reduce simultaneous normal-skill concourse pressure, correct
  blocked shelf/fountain placements, rocket launcher on the upper side
  approach and backup in Lord & Taylor, optional Nordstrom armor/rocket cache.
- Rotary Fest: stagger melee at midway/haunted ride and separate pool/arena
  fights; visible rocket launcher near pool approach, plasma remains the new
  chapter weapon, compatible ammo in the bathhouse and at the finale.
- Main weapons and progression remain available on direct level starts with
  shotgun and pistol. Existing secret chains and exits are unchanged.
- Substitutions reduce redundant shell boxes and some large recovery items;
  existing high-skill groups remain more numerous.

## Art
Replaced flat sign panels with palette-indexed enamel, recessed shading,
mounting details and readable raised lettering, including the House of Mirrors
and Bumper Cars marquees. Redrew corrugated shutters and pass doors; redrew
parking concrete and regenerated both adjacent secret-hint textures from the
same concrete base. Original texture names and pixel sizes are retained.
Scripts regenerate the updated textures.

## Testing
- Run `python combat_audit.py` from Source for the radius-based spawn audit
  and skill counts (includes automatically spawned Vibe Girls).
- Run `python build.py` and `python qa.py` on the dev PC.
- Play-test normal skill from a fresh level-select start on each map. Verify
  each access route, boss key, lift and five secrets. Confirm that a ranged
  fighter backs off/strafe-fires, a blocked retreat still allows a shot, melee
  pursues, and the player can break Vibe Girl contact with cover.
- Check resource balances after each major arena; direct starts should not
  require a secret, and ammo should not be handed out in excess.
- Revisit UV and low difficulty after normal is good, and start new levels
  instead of loading an old save when map actors have changed.

Static geometry tests and a full package build succeeded. On UZDoom 5.0.4
with Freedoom 0.13.0, all four production maps started, rendered, accepted
movement and weapon fire, and exited without VM errors. Targeted QA-only
probes confirmed distinct enemy movement, attacks, dropped red cards, and
red doors opening on every map. The headless Linux startup crash was caused
by a missing joystick manager; `+use_joystick 0` and an explicit path to the
bundled SoundFont resolved the environment issues. No engine changes were
needed for Windows. Audio was sent to a dummy sink. Full ordinary-player
campaign balance and all secrets remain to be verified by a human playthrough.
