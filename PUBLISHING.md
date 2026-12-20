# Shipping an update

This is for whoever maintains doc-crane/larrys-mind on the dev PC. Players can ignore it.

1. Finish your changes, play through them, then close the game.
2. Double-click **PUBLISH UPDATE.cmd** in the project root. Type a short note for players, or just hit Enter for the default.
3. Check the proposed version and type **Y**. Leave the window open until it shows the download link.

That shortcut rebuilds all 22 maps, commits the packaged project files, pushes main, creates a draft release, checks both uploaded files against the local hashes and then publishes. The patch number goes up automatically. If an upload fails, the last public version stays up. If a draft already has conflicting files, it's left alone.

Players keep using [the same download link](https://github.com/doc-crane/larrys-mind/releases/latest/download/LarrysMind-Windows.zip), and the launcher picks up new releases on its own at startup. Some things to know:

- A plain Git push doesn't update anyone. Only a release does.
- Existing players must be able to update by launching the game. Only LarrysMind.pk3 and VERSION.txt get replaced. Keep gameplay compatible with the installed engine and launcher. Test the new PK3 in a copy of the previous player installation before release.
- Keep the standalone LarrysMind.pk3 at or below 104,857,600 bytes (100 MiB). This limit is built into installed updaters. Changing the new updater or shrinking the Windows ZIP alone cannot raise it. The publisher checks the game archive before pushing and checks the draft asset name, size, upload state and SHA-256 digest before going live.
- Anyone still on the original v1.0.0 launcher needs the new ZIP once.
- To roll back, close the game and copy both files from the Backups subfolder you want into the game folder.

## Dev setup

The shortcut needs the original Git checkout with the Engine folder from a Windows release, plus Git, GitHub CLI signed in as doc-crane, Python 3.13 with NumPy and Shapely 2.1.2, FFmpeg and the Windows .NET Framework compiler. This PC keeps a local Shapely copy in .build/deps. On a new PC, follow [BUILD.md](Larrys%20Mind/Source/BUILD.md). Players don't need any of this.

Before publishing:

- Update the source and the compiled assets. New audio, graphics and maps go under Source/mod/sounds, Source/indexed and Source/mod/maps. If you changed any masters, rebuild the graphics and voices as described in BUILD.md.
- The Windows download contains the playable game. Git keeps the editable sources. The publisher includes existing tracked sources and new assets packed into the game. Commit any new build scripts and approved editable masters before publishing.
- Keep personal photos, the full-size face master, tokens, machine-specific settings and saves out of it.
- Test the player ZIP locally with `python -I publish.py --prepare`.

The shortcut skips game data that hasn't changed. The `--full-release` option can refresh the Windows ZIP with unchanged game data. All updater checks still apply.

The dev checkout never auto-updates itself, so your local builds are safe. To test updates, use a fresh extraction. The launcher waits up to four seconds for release info and 25 seconds for the game file. To play a restored backup without it checking for updates, set the environment variable `LARRYS_MIND_OFFLINE=1`.
