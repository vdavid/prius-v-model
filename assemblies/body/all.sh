#!/bin/sh
# Rebuilds everything that's cut from the body's skins, in order, after a change to them or to the door hinges:
#   assemblies/body/all.sh            # about a minute; prints only errors, warnings, and what the tests say
# The tests come last, since they compare the files with each other.
root=$(cd "$(dirname "$0")/../.." && pwd)
blender=${BLENDER:-/opt/homebrew/bin/blender}
all='body glass lamps body-shell doors tailgate door-labels license-plates outside-fittings door-mirrors'
for name in ${*:-$all}; do
	log=$("$blender" -b --factory-startup --python-exit-code 1 -P "$root/assemblies/$name/build.py" 2>&1) || { echo "$name failed"; echo "$log" | grep -v INFO | tail -15; exit 1; }
	echo "$log" | grep -i 'warn\|not closed\| window: \|rod turns' ; echo "$name built"
done
node "$root/assemblies/doors/write-motion.mjs"
for name in $all; do node --test --test-reporter=dot "$root/assemblies/$name" 2>&1 | grep -v '^\.*$'; done
exit 0
