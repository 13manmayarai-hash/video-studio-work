set -e
# Blender (bpy) Python for the mannequin / still renders
if [ ! -x realviz/.venv/bin/python ]; then
  python3 -m venv realviz/.venv
  realviz/.venv/bin/pip install -q bpy==5.3.1 numpy pillow
fi
# MakeHuman CC0 data (bodies, clothes, targets)
if [ ! -d mhdata/x/usr/share/makehuman/data ]; then
  mkdir -p mhdata
  curl -sSL -o mhdata/mhd.deb http://old-releases.ubuntu.com/ubuntu/pool/universe/m/makehuman/makehuman-data_1.1.1-1.2_all.deb
  dpkg-deb -x mhdata/mhd.deb mhdata/x
  rm mhdata/mhd.deb
fi
