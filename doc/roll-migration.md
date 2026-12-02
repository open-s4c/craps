# Dice Roll is the only Craps runtime

Craps' C extension defines **event structures**, not numeric event IDs.
`dice-extension/roll/craps.dice` imports the built-in Dice modules and all
Craps module descriptions; the individual `.dice` files declare publications
and initialization subscriptions. Dice Roll assigns the event IDs, module slots
and dispatch routes automatically. The generated C header is also the source
of truth for Rust bindgen.

`dice-extension/include/dice/events/*.h` contain **no numeric EVENT_ defines**.
The extension explicitly registers each interceptor implementation with
`dice_add_interpose_module()`. Dice creates independent `dice-roll-<module>`
object targets sharing the generated `dice-roll-core` interface. Rust selects the targets to compile and archives
only their object files together with the core.
Legacy Dice build paths and `DICE_MAX_TYPES` are unsupported in Craps.

To build:

```sh
git submodule update --init --recursive
./build.sh
```

The script sets `DICE_ROLL_CONFIG`, `DICE_ROLL_IMPORT_PATHS`,
`DICE_MODULE_DIRS` and `DICE_MODULES` and builds the configured C/Rust
runtime. To inspect the generated event IDs and dispatch routes, run
`dice-roll --query` or `dice-roll --graph` on the manifest.

**Trace compatibility:** this changes the numeric event IDs. Record and replay
must use binaries built from the **same** Roll configuration, and pre-migration
traces are not assumed to be compatible. Never compare or hard-code event IDs;
use generated event constants and `DiceEvent::ID`.

The extension registers interposition tests with Dice's shared
`dice_add_interpose_test()` helper, passing its Roll configuration,
signature mappings and function lists. Dice owns the shared C test template
and creates each module's isolated Roll runtime. There is no Craps-specific
test generator. For a build configured with `DICE_TESTS=ON`, run:

```sh
cmake --build build-roll-tests --target dice-roll-interpose-tests
ctest --test-dir build-roll-tests --output-on-failure -R '^roll-interpose-'
```

**Before merging:** run the Roll `--check` validator, build the complete
extension (including `syscall.S`), execute the interposer tests, run the Rust
tests and validate a Servo record/replay cycle. The migration remains a draft
until these checks pass.
