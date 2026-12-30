#!/bin/sh
# A piece of a photo, enlarged, under a grid labeled in the photo's own pixels, to read points for photos.mjs:
#   blender/grid.sh photo.jpg 880 420 680 420 out.png [grid step, 50] [output width, 1500]
# (left, top, width, height of the piece). Reading off such a picture is good to about one pixel of the photo.
set -e
in=$1; x=$2; y=$3; w=$4; h=$5; out=$6; step=${7:-50}; wide=${8:-1500}
font=/System/Library/Fonts/Supplemental/Arial.ttf
draw=$(gawk -v x="$x" -v y="$y" -v w="$w" -v h="$h" -v s="$step" -v wide="$wide" 'BEGIN {
	k = wide / w
	for (g = int((x + s - 1) / s) * s; g < x + w; g += s) { p = (g - x) * k; printf "line %.1f,0 %.1f,%.1f text %.1f,12 \"%d\" ", p, p, h * k, p + 2, g }
	for (g = int((y + s - 1) / s) * s; g < y + h; g += s) { p = (g - y) * k; printf "line 0,%.1f %d,%.1f text 2,%.1f \"%d\" ", p, wide, p, p - 2, g }
}')
magick "$in" -crop "${w}x${h}+${x}+${y}" +repage -resize "${wide}x" -font $font -pointsize 13 -fill cyan -stroke none -strokewidth 0 -draw "stroke rgba(0,255,255,0.45) $draw" "$out"
