# Free voice cloning (Chatterbox, MIT licence) — run from the repo root. Needs ~6 GB disk.
set -e
cd voice
if [ ! -x .venv/bin/python ]; then
  uv venv -q -p 3.11 .venv
  VIRTUAL_ENV=$PWD/.venv uv pip install -q chatterbox-tts "setuptools<80"
fi
mkdir -p ref out
echo "Put an ~18 s clean voice clip at voice/ref/ref18.wav (mono, 24 kHz), then run gen_test.py / gen_full.py"
