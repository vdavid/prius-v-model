#!/bin/bash
# Runs on the M1: Pixal3D from several photos, one part after the other: p3run.sh inverter rear-caliper. Each needs its folder in ~/ai3d/views.
cd ~/ai3d
calm() { [ "$(sysctl -n vm.loadavg | awk '{print int($2)}')" -lt 25 ]; }
for n in "$@"; do
	while pgrep -f 'trellis-cli --views' >/dev/null || ! calm; do sleep 10; done
	s=$(date +%s); /usr/bin/time -l nice -n 15 pixal3d.cpp/build/trellis-cli --views views/$n --models weights/pixal3d-gguf --seed 42 --res 1024 --no-texture --decim 0 out/p3.$n.glb > p3.$n.log 2>&1
	echo "P3 $n $(( $(date +%s) - s )) s" >> worker.log
done
