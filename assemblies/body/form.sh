#!/bin/sh
# Builds the outside with the borrowed car's shape: `body`, `glass`, `lamps`, and `body-shell` in private/models/. Never commit those.
#   assemblies/body/form.sh [--fit] [body …]      --fit makes the skins again first (2 minutes)
set -e
root=$(cd "$(dirname "$0")/../.." && pwd)
cd "$root"
if [ "$1" = --fit ]; then
	shift
	uv run -q assemblies/body/fit/form.py | tail -1
fi
for name in ${@:-body glass lamps body-shell}; do
	OUTSIDE=form "${BLENDER:-/opt/homebrew/bin/blender}" -b --factory-startup --python-exit-code 1 -P "assemblies/$name/build.py" 2>&1 | grep -E 'Error|Traceback|line [0-9]|triangles drawn|KB' || true
done
