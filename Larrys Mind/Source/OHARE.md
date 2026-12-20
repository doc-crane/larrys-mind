# O’Hare, Terminal 1 · MAP05

Start the level fresh from Level Select to load the revised security lanes. The easiest setting is Mom’s Driving. Use **E** on doors, including the glass doors. The directions at the top of the screen turn with you.

1. **Baggage claim** — Open the glass doors straight ahead. Take the aisle between the first two carousels. The up escalator is the left-hand one.
2. **Blue boarding pass** — Upstairs, turn left and follow the long counter to the blue pass on a lit square at its far end. Walk over it. The office doors open behind you. Come back around the counter on the passenger side.
3. **Security** — Open the blue door at the opposite end of the hall. Walk straight through the center arch between the X-ray belts. Press **E** at the glass doors at the far end.
4. **Concourse B to C** — Turn left after the glass doors. Follow the aisle, then turn right into the long neon tunnel. On the other side, turn right toward C17. Go past the seats, then turn right into the gate lounge.
5. **Yellow pass** — Walk right up against the front of the C17 podium to collect the yellow pass. The jet bridge door is beside the desk. Open it, go down the stairs, then use the yellow door at the bottom.
6. **Ramp to baggage** — Outside, turn right. Keep the terminal wall on your right and follow the yellow line past the jet. At the end of the line, turn right again and walk up the low conveyor into Baggage Sorting. The blue health orb is on the belt.
7. **Red pass and exit** — Sidestep the manager’s flying binders and avoid the charging cart. Walk across the sorting belts to collect the red pass where the manager fell. Open the red door on the south wall. Cross the service lane and press **E** on the exit switch in the lit recess beside the white Tempo. This leads to Rosemont.

The orange striped roadblock is a dead end. You don’t need the parked cars, engine blast area, or any secret to finish this level.

## Repeat the engine check on Windows

From the Source folder after building, with the matching Engine folder alongside Source, run the following in PowerShell. The test builds its own package, steers the player, presses Use and fires normally. It advances the report screen after the exit and checks for all three cards and a live transition to MAP06. Combat varies between runs.

```powershell
python ohare_route.py
Push-Location ../Engine
Copy-Item -LiteralPath Defaults.ini -Destination airport-route.ini
$options = '-iwad freedoom2.wad -file airport-route.pk3 -config airport-route.ini -noautoload -nojoy -nomouse -nosound -window -skill 2 -warp 5 -stdout +wipetype 0 -exec airport-route.cfg'
Start-Process -FilePath ./uzdoom.exe -WorkingDirectory (Get-Location).Path -WindowStyle Hidden -ArgumentList $options -Wait -RedirectStandardOutput airport-run.log
Pop-Location
python ohare_route.py --check ../Engine/airport-run.log
```

Keep the airport-route files local. The normal build excludes the test controls.
