# Publish an update

For the maintainer of doc-crane/larrys-mind on the development PC

1. Finish your changes, test the game, then close it.
2. Double-click **PUBLISH UPDATE.cmd** in the project root. Enter a short note for players, or press Enter to use the default.
3. Check the proposed version and type **Y** to publish. Leave the window open until it shows the download link.

The shortcut rebuilds both maps, commits the packaged project files, pushes main, creates a draft, checks the two uploaded files against the local hashes and publishes the release. Patch versions advance automatically. If the upload fails, the last public version remains available. Retry the same shortcut. A draft that already contains conflicting files is left alone.

Players keep using [the same download](https://github.com/doc-crane/larrys-mind/releases/latest/download/LarrysMind-Windows.zip). Players with the updater only need to run **Check for updates.exe**. The update replaces LarrysMind.pk3 and VERSION.txt. Tell players in the release notes if a change also requires the full engine or launcher. To restore a previous version, close the game and copy both files from the desired Backups subfolder into the game folder.

## Developer setup

The publishing shortcut requires the original Git checkout with the Engine folder from a Windows release, Git, GitHub CLI signed in as doc-crane, Python 3.13 with NumPy and Shapely 2.1.2, FFmpeg and the Windows .NET Framework compiler. This Windows PC has a local Shapely copy in .build/deps. On a new PC follow [BUILD.md](Larrys%20Mind/Source/BUILD.md). Players do not need these tools.

Update the source and compiled assets before publishing. New audio, graphics and maps belong under Source/mod/sounds, Source/indexed and Source/mod/maps. Rebuild graphics and voices as described in BUILD.md after changing masters. Review the source_names list in package.py when adding new master files. Never add personal photos, tokens, machine-specific settings or saves. Check the player ZIP locally with `python -I publish.py --prepare`. The shortcut only publishes changes that alter the playable game data.

