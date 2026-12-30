#!/bin/sh
# Builds, tests, and draws one assembly: blender/make.sh hybrid-battery
# Prints each mesh's triangles, the tests that fail, and where the contact sheet is. `--no-pictures` skips the drawing, and
# `--clash` looks for parts that poke through each other, at rest and at the ends of their joints (about 8 seconds).
# `--leaks` pours every fluid that runs through it (about 15 seconds), and updates docs/leaks.md.
# `--cycles` runs them through the build's whole cycles, such as two turns of the engine.
set -e
here=$(cd "$(dirname "$0")" && pwd)
name=${1:?which folder in assemblies/?}
folder="$here/../assemblies/$name"
blender=${BLENDER:-/opt/homebrew/bin/blender}
[ -d "$here/node_modules" ] || (cd "$here" && pnpm install --frozen-lockfile)

log=$(mktemp)
trap 'rm -f "$log"' EXIT
if ! "$blender" -b --factory-startup --python-exit-code 1 -P "$folder/build.py" >"$log" 2>&1; then
	cat "$log"
	exit 1
fi
grep -v 'INFO\|^prune:\|^Blender \|use_nodes\|^quantize:\|^$' "$log" || true
node --test --test-reporter=dot "$folder" "$here/materials.test.mjs"
if [ "$2" = --clash ] || [ "$2" = --cycles ]; then
	[ "$2" = --cycles ] && cycles=cycles
	"$blender" -b --factory-startup --python-exit-code 1 -P "$here/clash.py" -- "$name" ${3:-0.5} $cycles 2>&1 | grep -v 'INFO\|^Blender '
	exit
fi
[ "$2" = --leaks ] && exec node "$here/leaks.mjs" --with "$name"
[ "$2" = --no-pictures ] || node "$here/stills.mjs" "$name"
