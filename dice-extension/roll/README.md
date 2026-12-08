# Craps Roll configuration

- `craps.dice`: reusable C interception declarations, suitable for native C tests.
- `craps-rust.dice`: exact Rust subscriber routes, in four separate slots.
- `craps-runtime.dice`: includes both; used by the standalone build.

Use `DICE_RS_BINDING=static ./build.sh` for direct linked handlers or
`DICE_RS_BINDING=dynamic ./build.sh` (default) for constructor-based registration.
Both modes include record and replay in the same binary. Craps's private
`subscribe_mode!` macro checks `RUNTIME_MODE` in the callback body, in
both binding modes. In dynamic mode, both sets of handlers are registered;
inactive handlers return `DiceResult::Ok` without executing their bodies.

The standalone script selects `serde-json` by default; set
`CRAPS_SERIALIZATION=abomonation` to use the other backend. Embedded builds
still select their own serialization feature through Cargo.

Embedders must include both configurations and declare their ordering. For
example, a Slice slot that must follow ordinary Craps handlers and precede its
initialization handlers can use:

```scheme
(module slice
  (after (craps record) (craps replay))
  (before (craps record-init) (craps replay-init))
  (subscribes ...))
```

Do not use the previous numeric CRAPS_PRIORITY/CRAPS_INIT_PRIORITY to order
declared slots; Roll resolves the ordering. Extension callbacks execute after
all declared slots, irrespective of numeric priority. Migrate other subscribers
to declared slots to preserve interleaving.
