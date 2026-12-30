#!/bin/sh
# Reads a STEP file into STL pieces and a list of them: imports/step.sh <file.stp> <out folder> [--error 0.1]
# The reader is Open CASCADE, through CadQuery's Python package. It's pinned, and nothing newer than three days gets in.
set -e
here=$(cd "$(dirname "$0")" && pwd)
exec uv run --no-project --isolated --quiet --python 3.13 --exclude-newer 2026-12-27 --with cadquery-ocp==8.0.1.2.0 python -I "$here/step.py" "$@"
