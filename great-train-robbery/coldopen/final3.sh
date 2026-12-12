#!/bin/bash
# v3 review batch: map stills, all shot stills at 1280x720 / 64 spp, then a 4 s moving test of x04 (640x360 / 20 spp)
cd "$(dirname "$0")"; export MHDATA=${MHDATA:-/home/user/mhdata/x/usr/share/makehuman/data}
for t in 0.15 0.85; do /home/user/realviz/.venv/bin/python map3.py out3/map_${t}_f.png 1280 720 64 $t > out3/map_f.log 2>&1 && echo "ok map $t"; done
./render3.sh 1280 720 64 f x01 x02 x03a x03b x04 x05 i06 i07 x08 x09 x10 i11 i12 x13 i14
mkdir -p out3/anim_x04; FRAMES=100 /home/user/realviz/.venv/bin/python shots3.py x04 out3/anim_x04/f_ 640 360 20 -1 > out3/anim_x04.log 2>&1 && echo "ok anim x04"
