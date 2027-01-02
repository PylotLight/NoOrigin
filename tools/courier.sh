#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
# bpy lives inside Blender. Run the asset compiler with its bundled interpreter.
export UV_CACHE_DIR="${UV_CACHE_DIR:-$PWD/game/build/uv-cache}"
export BLENDER_USER_RESOURCES="$UV_CACHE_DIR/blender"
export XDG_CACHE_HOME="$UV_CACHE_DIR"
exec uv run --no-project --offline blender -b --factory-startup -t 3 --python-exit-code 1 --python tools/courier.py
