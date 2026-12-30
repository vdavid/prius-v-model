#!/bin/sh
# Puts the borrowed shapes into a copy of our model: imports/build.sh spark-plug-area
# It writes private/models/<name>.glb, which never goes into git. Without the borrowed files, our own model is all there is.
set -e
here=$(cd "$(dirname "$0")" && pwd)
name=${1:?which model in imports/shapes.json?}
mkdir -p "$here/../private/models"
raw=$(mktemp -d)
trap 'rm -rf "$raw"' EXIT
"${BLENDER:-/opt/homebrew/bin/blender}" -b --factory-startup --python-exit-code 1 -P "$here/build.py" -- "$name" "$raw/raw.glb" >"$raw/log" 2>&1 || { cat "$raw/log"; exit 1; }
grep ' triangles, ' "$raw/log"
node "$here/../blender/swap.mjs" "$name" "$raw/raw.glb" "$here/../private/models/$name.glb"
