#!/bin/bash
# build.sh -- build Citymaker from this repository and install it in the game.
#
#   GAME=/path/to/game/executable  MANAGED=/path/to/..._Data/Managed  BLENDER=/path/to/blender  MODS=/path/to/the/game/Mods  bash tools/build.sh
#
# Needs the .NET SDK 8 or later, Blender 5.x and Python 3. Close the game first. On Windows run it from Git Bash.
# The game's prop atlas is exported from your own copy of the game and stays on your machine.
set -euo pipefail
: "${GAME:?set GAME to the game executable}" "${MANAGED:?set MANAGED to the Managed folder of the game}" "${BLENDER:?set BLENDER to the Blender executable}" "${MODS:?set MODS to the Mods folder of the game}"
R="$(cd "$(dirname "$0")/.." && pwd)"; D="$MODS/SceneryStudio"; S="$D/Source"; O="$(mktemp -d)"
tool(){ rm -f "$D/build-report.json"; SteamAppId=2828020 "$GAME" -screen-fullscreen 0 -screen-width 1280 -screen-height 720 "-mod$1" "$D" >/dev/null 2>&1 || true
  python3 -c 'import json,sys; r=json.load(open(sys.argv[1])); bad=[i["name"]+": "+str(i.get("error")) for i in r["items"] if not i["ok"]]; print(len(r["items"]),"items,",len(bad),"errors"); print("\n".join(bad)); sys.exit(bool(bad))' "$D/build-report.json"; }

echo "== 1/4 code"
dotnet build "$R/src" -c Release -v q -o "$O" -p:GameManaged="$MANAGED"
mkdir -p "$S"; cp "$O/SceneryStudio.dll" "$R/mod/mod.json" "$R/mod/icon.png" "$D/"; cp -R "$R/mod/Icons" "$D/"

echo "== 2/4 prop atlas from your game"
cp "$R/tools/templates/_prop template.json" "$S/"; tool template || true; rm -f "$S/_prop template.json"
ATLAS=$(ls "$S"/Templates/prop/*/Prop_0_albedo.png | head -1); [ -e "$ATLAS" ] || { echo "the game did not export its prop atlas"; exit 1; }

echo "== 3/4 props (Blender)"
rm -rf "$S/props"; "$BLENDER" -b --factory-startup -P "$R/tools/blender/props.py" -- "$S/props" "$ATLAS"

echo "== 4/4 packages"
cp "$R/mod/Source/"*.json "$S/"; tool build
echo "Installed in $D"
