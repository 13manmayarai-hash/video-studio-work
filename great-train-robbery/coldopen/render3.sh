#!/bin/bash
# usage: render3.sh W H SPP suffix shots...
cd "$(dirname "$0")"; export MHDATA=${MHDATA:-/home/user/mhdata/x/usr/share/makehuman/data}; mkdir -p out3
W=$1; H=$2; S=$3; SUF=$4; shift 4
for s in "$@"; do
  /home/user/realviz/.venv/bin/python shots3.py $s out3/${s}_$SUF.png $W $H $S ${T:-0} > out3/${s}_$SUF.log 2>&1 && echo "ok $s" || { echo "FAIL $s"; tail -5 out3/${s}_$SUF.log; }
done
