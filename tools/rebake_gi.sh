#!/bin/sh
# Refresh scene-matched static GI on a supported native GPU. The shipped
# probe volumes are generated assets; never manufacture or silently replace
# them when the engine cannot produce a valid bake.
set -eu
cd "$(dirname "$0")/../game"
engine=${BONES_ENGINE:-/private/tmp/noorigin-bones-011}
pin=06a04713f02b0c316eb19b5cebb0fe0314963ed3
if [ ! -f "$engine/tools/bones" ] || [ "$(git -C "$engine" rev-parse HEAD)" != "$pin" ]; then
    echo "Set BONES_ENGINE to the Bones v0.11.0 checkout." >&2
    exit 1
fi
export BLOOD_TOOLCHAIN=0.0.28
export BONES_SESSION=${BONES_SESSION:-gi-rebake}
export BONES_SLOTS=${BONES_SLOTS:-3}
dry=0
if [ "${1:-}" = --dry-run ]; then dry=1; shift; fi
if [ "$#" -eq 0 ]; then set -- court narthex combat_cell junction root_vault treasure_hollow shrine cantor_sanctum; fi
# Validate every argument before invoking the engine or moving any file.
seen=" "
for room in "$@"; do
    case "$seen" in *" $room "*) echo "Duplicate scene: $room" >&2; exit 2 ;; esac
    seen="$seen$room "
    case "$room" in
        court|narthex|combat_cell|junction|root_vault|treasure_hollow|shrine|cantor_sanctum) ;;
        *) echo "Unknown scene: $room" >&2; exit 2 ;;
    esac
done
if [ "$dry" -eq 0 ]; then
    mkdir -p build/gi-rebake
    tmp=$(mktemp -d "$PWD/build/gi-rebake/run.XXXXXX")
    stage=${tmp#"$PWD/"}
    trap 'rm -rf "$tmp"' EXIT
fi
for room in "$@"; do
    case "$room" in
        court) count=3; spacing=0.75; centre=0,1.5,0 ;;
        *) count=2; spacing=0.70; centre=0,1.4,0 ;;
    esac
    printf 'Bake %s: %s cascades, spacing %s m, centre %s\n' "$room" "$count" "$spacing" "$centre"
    [ "$dry" -eq 0 ] || continue
    bun --bun run bun "$engine/tools/bones" scene bake "games/no_origin/assets/$room.scene" --center "$centre" --spacing "$spacing" --cascades "$count" --save "$stage/$room.bgi"
    # The Bones baker already validates its probe data and checksum. Reject
    # incomplete output independently, before replacing the prior volume.
    size=$(wc -c < "$tmp/$room.bgi" | tr -d ' ')
    expected=$((count * 6291456 + 64))
    [ "$size" = "$expected" ] || { echo "Invalid BGI size for $room: $size" >&2; exit 1; }
    [ "$(head -c 4 "$tmp/$room.bgi")" = "BGI1" ] || { echo "Invalid BGI magic for $room" >&2; exit 1; }
done
# A failure in any selected room leaves every old volume untouched.
if [ "$dry" -eq 0 ]; then
    for room in "$@"; do
        mv "$tmp/$room.bgi" "no_origin/assets/$room.bgi"
    done
    echo "Baked selected rooms. Restart the game and review the native and WebGPU lighting."
fi
