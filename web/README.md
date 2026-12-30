# Larry's Mind in the browser

This folder turns a normal game build into a web page that plays the whole game with no install. It runs on any ordinary web host: plain files, no database, and no special server settings.

## Build it

```bash
web/build_engine.sh /tmp/engine          # once; compiles the engine
python web/build_web.py --game "Larrys Mind/LarrysMind.pk3" \
  --iwad "Larrys Mind/Engine/freedoom2.wad" --engine /tmp/engine/site/engine
```

The result is `web/LarrysMind-Web.zip`. Upload it to the host's public folder and extract it. The game is then at `yoursite.com/larrys-mind/`. To update the game, build again and replace the folder. Players only download the parts that changed.

To try it locally, run `python -m http.server --directory web/dist` and open http://localhost:8000. Opening index.html straight from disk does not work.

## How it works

- **Engine.** GZDoom 4.14.2 compiled to WebAssembly (ZDoomWeb plus the Pink Valley port's faster renderer). It is GPL v3, so keep CREDITS.txt and the licenses folder on the site. The desktop game uses UZDoom 5.0.4, so test new ZScript in both.
- **Download.** The game is split into 16 MB parts named in manifest.json. The browser keeps them after the first visit. That needs https; on plain http it falls back to the normal browser cache.
- **Radio.** build_web.py leaves out the licensed "Tha Crossroads" recording and the Tempo plays the MIDI version. Use `--keep-radio` to include it, as the live site at https://lw.jeffco.io does.
- **Saves** and settings stay in the player's browser.
- **Testing.** Add `?args=-warp 5 -skill 3` to the address to start on a level. `+pv_fast 0` switches to GZDoom's own renderer for comparison.
