#!/bin/sh
# Launch from the repo using Bones' external workspace support.
set -eu
cd "$(dirname "$0")/../game"
engine=${BONES_ENGINE:-/private/tmp/noorigin-bones-011}
pin=06a04713f02b0c316eb19b5cebb0fe0314963ed3
if [ ! -f "$engine/tools/bones" ] || [ "$(git -C "$engine" rev-parse HEAD)" != "$pin" ]; then
    echo "Set BONES_ENGINE to the Bones v0.11.0 checkout. See README.md." >&2
    exit 1
fi
export BLOOD_TOOLCHAIN=0.0.28
export BONES_SLOTS=${BONES_SLOTS:-3}
export BONES_SESSION=${BONES_SESSION:-court}

# A checkout previously populated by sync_engine.sh has colliding package
# names. Reuse only a Bones workspace linked to this exact game and engine.
if [ -z "${BONES_PLACE:-}" ] && [ -d "$engine/games/no_origin" ]; then
    for place in "${BONES_CACHE:-$HOME/.cache/bones}"/place/*; do
        if [ "$place/games/no_origin" -ef "$PWD/no_origin" ] &&
           [ "$place/tools" -ef "$engine/tools" ] && [ "$place/build" -ef "$PWD/build" ]; then
            export BONES_PLACE="$place"
            break
        fi
    done
fi

bones() {
    bun --bun run bun "$engine/tools/bones" "$@"
}

case "${1:-play}" in
    play|replay|gear|footwork|cloth|climb|raider|counter)
        bones build no_origin
        export BONES_ASSETS="$PWD/no_origin/assets"
        if [ "${1:-play}" = replay ]; then
            export KIT_MENU=play BONES_SIZE=1280x720 BONES_FRAMES=321
            export BONES_SCRIPT="$PWD/../tests/courier.txt"
        elif [ "${1:-play}" = raider ]; then
            export KIT_MENU=play BONES_SIZE=1280x720 BONES_FRAMES=465
            export BONES_SCRIPT="$PWD/../tests/raider.txt"
        elif [ "${1:-play}" = counter ]; then
            export KIT_MENU=play BONES_SIZE=1280x720 BONES_FRAMES=385
            export BONES_SCRIPT="$PWD/../tests/raider_guard.txt"
        elif [ "${1:-play}" = footwork ]; then
            export KIT_MENU=play BONES_SIZE=1280x720 BONES_FRAMES=470
            export BONES_SCRIPT="$PWD/../tests/footwork.txt"
        elif [ "${1:-play}" = climb ]; then
            export KIT_MENU=play NOORIGIN_VILLAGE=1 NOORIGIN_SANDBOX=1 BONES_SIZE=1280x720 BONES_FRAMES=460
            export BONES_SCRIPT="$PWD/../tests/climb_route.txt"
        elif [ "${1:-play}" = cloth ]; then
            export KIT_MENU=play BONES_SIZE=1280x720 BONES_FRAMES=150
            export BONES_SCRIPT="$PWD/../tests/cloth.txt"
        elif [ "${1:-play}" = gear ]; then
            export KIT_MENU=play BONES_SIZE=1280x720 BONES_FRAMES=515
            export BONES_SCRIPT="$PWD/../tests/gear.txt"
        fi
        exec "build/agent/$BONES_SESSION/bin/no_origin"
        ;;
    check)
        bones check no_origin
        blood test motion content sim --offline
        bones test no_origin
        ;;
    web) bones build no_origin --web ;;
    *) echo "Usage: sh tools/court.sh [play|replay|gear|footwork|cloth|climb|raider|counter|check|web]" >&2; exit 2 ;;
esac
