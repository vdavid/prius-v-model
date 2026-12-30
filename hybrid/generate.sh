#!/bin/sh
# Shapes from photos, by TripoSG on the M1. One photo gives one shape, good on the side that it shows, and made up behind it.
#   hybrid/generate.sh add front-caliper private/photos/a.jpg [b.jpg=left,top,width,height ...]   # cut free, sent, and queued: 5 to 8 minutes each
#   hybrid/generate.sh fetch                                                                       # brings back what's done
#   hybrid/generate.sh add engine-cover 'bay.jpg=poly:x,y x,y x,y …'      # outlined by hand, where a part stands among others
# `SEED=2` before it makes another try of the same photos. Cut photos go to private/imports/ai-triposg/cut/, shapes to raw/, both named
# <part>.<folder>-<photo>. photos.txt there says which photo each came from. The setup on the M1: docs/hybrid.md.
set -e
here=$(cd "$(dirname "$0")" && pwd)
home="$here/../private/imports/ai-triposg"
far=ai3d
mkdir -p "$home/cut" "$home/raw"
what=${1:?add or fetch}
shift
if [ "$what" = add ]; then
	part=${1:?which part?}
	shift
	[ -x "$home/cut-free" ] && [ "$home/cut-free" -nt "$here/cut.swift" ] || swiftc -O "$here/cut.swift" -o "$home/cut-free"
	for one in "$@"; do
		photo=${one%%=*}
		crop=; [ "$photo" = "$one" ] || crop=${one#*=}
		file=$(basename "$photo")
		name="$part.$(basename "$(dirname "$photo")")-${file%.*}${SEED:+--$SEED}"
		case $crop in
		poly:*) magick "$photo" -auto-orient \( +clone -alpha off -fill black -colorize 100 -fill white -draw "polygon ${crop#poly:}" -blur 0x1 \) -alpha off -compose CopyOpacity -composite "$home/cut/$name.png" ;;
		*) "$home/cut-free" "$photo" "$home/cut/$name.png" $crop ;;
		esac
		grep -q "^$name	" "$home/photos.txt" 2>/dev/null || printf '%s\t%s\n' "$name" "$one" >>"$home/photos.txt"
		scp -q "$home/cut/$name.png" "m1mbp:$far/queue/"
	done
	scp -q "$here/m1/worker.py" "$here/m1/p3run.sh" "$here/m1/p3go.sh" "m1mbp:$far/"
	ssh m1mbp "cd $far; pgrep -f '[a]i3d/worker.py' >/dev/null || (nohup nice -n 15 venv/bin/python ~/ai3d/worker.py >>worker.log 2>&1 </dev/null &) >/dev/null 2>&1"
fi
rsync -a --exclude 'p3.*' "m1mbp:$far/out/" "$home/raw/"
ssh m1mbp "cd $far; grep -aE 'DONE|FAILED' worker.log | tail -5; echo waiting: \$(ls queue | tr '\n' ' ')"
