#!/bin/sh
# Builds, tests, and draws one assembly: blender/make.sh hybrid-battery
# Prints each mesh's triangles, the tests that fail, and where the contact sheet is. `--no-pictures` skips the drawing.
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
grep -v 'INFO\|^prune:\|^Blender \|use_nodes\|^$' "$log" || true
node --test --test-reporter=dot "$folder" "$here/materials.test.mjs"
[ "$2" = --no-pictures ] || node "$here/stills.mjs" "$name"
