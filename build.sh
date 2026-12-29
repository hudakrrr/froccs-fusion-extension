#!/usr/bin/env bash
# Packs the extension into dist/. Add the result in Fröccs:
# Preferences -> Extensions -> Add extension.
#
#   ./build.sh           with the Proton build inside (about 600 MB)
#   ./build.sh --small   without it: Fröccs downloads it when installing Fusion
#
# Anything else in payload/ whose name the recipe knows is packed too.
# "Fusion Admin Install.exe" belongs to Autodesk: keep a file with it inside
# for yourself, don't publish it.
set -euo pipefail
cd "$(dirname "$0")"
exec python3 build.py "$@"
