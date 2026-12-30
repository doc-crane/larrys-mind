#!/usr/bin/env bash
# Compile the browser engine on Linux: web/build_engine.sh WORKDIR
# Needs git, Python 3 and Node. Takes about 10 minutes and 3 GB.
# The result is WORKDIR/site/engine, the --engine folder for build_web.py.
set -euo pipefail
work=$(realpath -m "$1")
python=$(readlink -f "$(command -v python3)")

fetch() {   # repository, commit, folder
  git init -q "$3"
  git -C "$3" fetch -q --depth 1 "$1" "$2"
  git -C "$3" checkout -q FETCH_HEAD
}
mkdir -p "$work/build" "$work/site/engine"
fetch https://github.com/alynspecter/pink-valley 4eabbf45fc3ca84815c5732e0e99c42458c2508d "$work/pink-valley"
fetch https://github.com/nbarkhina/ZDoomWeb 243edf64d81a149e4cc9662054ab4ee59df7aafd "$work/build/zdw"
git clone -q --depth 1 https://github.com/emscripten-core/emsdk "$work/build/emsdk"
"$work/build/emsdk/emsdk" install 3.1.49
"$work/build/emsdk/emsdk" activate 3.1.49

cp -r "$work/pink-valley/tools" "$work/tools"
cp "$work/pink-valley/site/fast/pvdraw.js" "$work/site/engine/"
# The build script is written for Windows. Point it at this system's programs.
node_dir=$(basename "$work"/build/emsdk/node/*)
sed -i "s#^const PY = .*#const PY = '$python';#; s#'node.exe'#'node'#; s#'24.19.0_64bit'#'$node_dir'#" "$work/tools/engine/build.mjs"
# Keep the renderer's statistics in the console, off the player's screen.
sed -i 's/Printf("pv_fast/Printf(PRINT_NONOTIFY, "pv_fast/' "$work/tools/engine/pv/pv_fast.cpp"
python3 "$work/tools/engine/patch_engine.py" "$work/build/zdw"
git -C "$work/build/zdw" apply "$(dirname "$(realpath "$0")")/save-pictures.patch"
git -C "$work/build/zdw" apply "$(dirname "$(realpath "$0")")/sound-start.patch"
node "$work/tools/engine/build.mjs"
