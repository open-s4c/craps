#!/bin/sh
set -eu

# Dice Roll is the only runtime build: C and Rust both consume the generated
# configuration. No fixed extension IDs or legacy dispatch tables.
ROOT=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
export DICE_MODULE_DIRS="$ROOT/dice-extension"
export DICE_ROLL_CONFIG="$ROOT/dice-extension/roll/craps-runtime.dice"
export DICE_ROLL_IMPORT_PATHS="dice=$ROOT/dice-extension/roll"
# The standalone build enables dice-malloc and dice-pthread_create.
# Keep those defaults and append any caller-supplied imports.
export DICE_ROLL_IMPORTS="malloc;pthread_create${DICE_ROLL_IMPORTS:+;$DICE_ROLL_IMPORTS}"
extra_modules=${DICE_MODULES:-}
export DICE_MODULES="dirent;fcntl;ioctl;mman_ext;poll;pthread_detach;pthread_key;pthread_once;socket;stat;stdio;time;uio;unistd;syscall"
if [ "$(uname -s)" = Linux ]; then
    DICE_MODULES="$DICE_MODULES;eventfd;random;epoll"
fi
DICE_MODULES="$DICE_MODULES${extra_modules:+;$extra_modules}"
export DICE_MODULES
export DICE_MEMPOOL_SIZE="${DICE_MEMPOOL_SIZE:-100000000}"
export DICE_RS_BINDING="${DICE_RS_BINDING:-dynamic}"

# Standalone Craps requires exactly one serialization backend.
serialization=${CRAPS_SERIALIZATION:-serde-json}
case "$serialization" in
    serde-json|abomonation) ;;
    *) echo "CRAPS_SERIALIZATION must be serde-json or abomonation" >&2; exit 1 ;;
esac
cargo build --release --features "log-debug dice dice-pthread_create dice-self dice-malloc $serialization"
# The workspace currently defines one Craps static library (libcraps.a).
# Runtime mode selects record or replay; keep the old .so names as aliases.
for output in libcraps_recorder.so libcraps_replayer.so; do
    rm -f "$output"
    gcc -O3 -shared -o "$output" \
        -Wl,--whole-archive target/release/libcraps.a -Wl,--no-whole-archive \
        -ldl -lpthread -lm
done
