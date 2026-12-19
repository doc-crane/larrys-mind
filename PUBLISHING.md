# Shipping an update

This is for whoever maintains doc-crane/larrys-mind on the dev PC. Players can ignore it.

1. Finish your changes, play through them, then close the game.
2. Double-click **PUBLISH UPDATE.cmd** in the project root. Type a short note for players, or just hit Enter for the default.
3. Check the proposed version and type **Y**. Leave the window open until it shows the download link.

That one shortcut rebuilds all four maps, commits the packaged project files, pushes main, creates a draft release, checks both uploaded files against the local hashes and then publishes. The patch number goes up automatically. If an upload fails, the last public version stays up, so just run the shortcut again. If a draft already has conflicting files, it's left alone.

Players keep using [the same download link](https://github.com/doc-crane/larrys-mind/releases/latest/download/LarrysMind-Windows.zip), and the launcher picks up new releases on its own at startup. Some things to know:

- A plain Git push doesn't update anyone. Only a release does.
- An update only swaps LarrysMind.pk3 and VERSION.txt. If a change also needs the new engine or launcher, say so in the release notes so people grab the full ZIP.
- Anyone still on the original v1.0.0 launcher needs the new ZIP once.
- To roll back, close the game and copy both files from the Backups subfolder you want into the game folder.

## Dev setup

The shortcut needs the original Git checkout with the Engine folder from a Windows release, plus Git, GitHub CLI signed in as doc-crane, Python 3.13 with NumPy and Shapely 2.1.2, FFmpeg and the Windows .NET Framework compiler. This PC keeps a local Shapely copy in .build/deps. On a new PC, follow [BUILD.md](Larrys%20Mind/Source/BUILD.md). Players don't need any of this.

Before publishing:

- Update the source and the compiled assets. New audio, graphics and maps go under Source/mod/sounds, Source/indexed and Source/mod/maps. If you changed any masters, rebuild the graphics and voices as described in BUILD.md.
- If you added new master files, check the source_names list in package.py.
- Keep personal photos, the full-size face master, tokens, machine-specific settings and saves out of it.
- Test the player ZIP locally with `python -I publish.py --prepare`.

The shortcut skips game data that hasn't changed. For a launcher-only release, run `python -I publish.py --full-release` and mention in the notes that people need the full ZIP.

The dev checkout never auto-updates itself, so your local builds are safe. To test updates, use a fresh extraction. The launcher waits up to four seconds for release info and 25 seconds for the game file. To play a restored backup without it checking for updates, set the environment variable `LARRYS_MIND_OFFLINE=1`.
