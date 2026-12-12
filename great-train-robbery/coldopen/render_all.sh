#!/bin/bash
# usage: render_all.sh W H SPP suffix [shots...]
cd "$(dirname "$0")"; export MHDATA=${MHDATA:-/home/user/mhdata/x/usr/share/makehuman/data}
W=$1; H=$2; S=$3; SUF=$4; shift 4
for s in ${@:-s02 s03a s03b s04a s04b s04c s05 s06 s07 s08 s09 s10 s11}; do
  /home/user/realviz/.venv/bin/python shots.py $s out/${s}_$SUF.png $W $H $S > out/${s}_$SUF.log 2>&1 && echo "ok $s" || { echo "FAIL $s"; tail -5 out/${s}_$SUF.log; }
done
