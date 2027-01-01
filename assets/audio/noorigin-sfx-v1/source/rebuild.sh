#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
# Requires git, Blood 0.0.29, clang/lld, Python3 numpy/scipy, ffmpeg.
# BLOOD_BIN may be an absolute path to the official 0.0.29 executable.
BLOOD_BIN="${BLOOD_BIN:-blood}"
"$BLOOD_BIN" --version | grep -F '0.0.29'
ROOT="${1:-$PWD/rebuild}"
mkdir -p "$ROOT"; ROOT="$(cd "$ROOT" && pwd)"
if [[ ! -d "$ROOT/engine/.git" ]]; then
 git clone --depth 1 --branch v0.2.0 https://github.com/anomalyco/blood-sound.git "$ROOT/engine"
fi
test "$(git -C "$ROOT/engine" rev-parse HEAD)" = 930dbf1542c5fe4393a8729065f6dc88f4e59bcc
python3 prepare.py
cp noorigin_sfx.blood "$ROOT/engine/examples/sfx/"
mkdir -p "$ROOT/engine/target/noorigin_raw"
(cd "$ROOT/engine" && "$BLOOD_BIN" build sounds_examples.noorigin_sfx.main --release -o target/noorigin_render && target/noorigin_render)
python3 mix.py --raw "$ROOT/engine/target/noorigin_raw" --out "$ROOT/NoOrigin-SFX"
python3 preview.py --pack "$ROOT/NoOrigin-SFX" --output "$ROOT"
echo "Rebuilt pack and audition page in $ROOT"
