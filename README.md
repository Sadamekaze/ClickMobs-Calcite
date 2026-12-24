# ClickMobs for Calcite (unofficial port)

ClickMobs lets players pick up a mob and carry it as a custom player head. This is an unofficial [Calcite](https://github.com/ellipog/calcite) port of [Clickism's ClickMobs](https://github.com/Clickism/ClickMobs), available on [Modrinth](https://modrinth.com/mod/clickmobs). It is not yet a 1:1 replacement. Read [Known differences](#known-differences) before using it on an important world.

The current bundle contains a **WebAssembly (WASM) plugin** and runs on supported Calcite server platforms. Players do not need a client mod.

## How to use it

1. Sneak and right-click a mob with your main hand. By default, cows, pigs, and sheep are allowed. A lead, saddle, or harness in your main hand prevents pickup.
2. The mob becomes a player head in your hand, or goes into an empty inventory slot. If your inventory is full, the head drops near you.
3. Place the head as you would place a block to release the mob. You can use your main hand or offhand. The head is consumed after the mob spawns.

The pickup message supports English (`en_US`) and German (`de_DE`). Pickup and placement play sounds and particles.

## Install

1. Download **clickmobs.calcite** from [GitHub Releases](https://github.com/Sadamekaze/ClickMobs-Calcite/releases/latest).
2. Stop your Calcite server and copy the bundle into its `plugins/` folder.
3. Start the server. Look for `Loaded plugin clickmobs` in the console.
4. Edit `plugins/clickmobs/config.toml` if you want to change the defaults, then run `/plugin reload clickmobs` from the server console.

This plugin is built as WASM, so the same bundle works on supported Calcite server platforms.

## Settings

Calcite creates `plugins/clickmobs/config.toml` when the plugin first loads. Its defaults are:

```toml
language = "en_US"
check_update = true
per_mob_permissions = false
enable_dispensers = true
whitelisted_mobs = ["cow", "pig", "sheep"]
blacklisted_mobs = ["?hostile", "wither", "ender_dragon"]
blacklisted_items_in_hand = ["lead", "saddle"]
custom_model_data = []
```

`whitelisted_mobs` takes priority over `blacklisted_mobs`. You can list mob IDs such as `"creeper"` or use predicates such as `"?baby"`. Add `"?all"` to `blacklisted_items_in_hand` to require an empty main hand. For a custom model, add an entry such as `"creeper=123"` to `custom_model_data`. This is a list of strings, unlike the map in the Paper configuration.

`check_update` and `enable_dispensers` are present for configuration compatibility, but their features are not implemented in this port.

## Commands and permissions

| Command | What it does |
| --- | --- |
| `/clickmobs get <option>` | Shows a configuration value. |
| `/clickmobs path` | Shows the configuration file path. |
| `/clickmobs reload` | Tells you to use `/plugin reload clickmobs`. |
| `/clickmobs set <option> <value>` | Explains that the file must be edited manually. |

`clickmobs.pickup` and `clickmobs.place` are granted to players by default. `clickmobs.config` requires operator access by default. If `per_mob_permissions` is enabled, non-whitelisted mobs also require a node such as `clickmobs.pickup.creeper`; this requires a Calcite permission provider that grants those nodes.

## Known differences

Calcite's current plugin API does not expose the dispenser event and inventory access, or the vehicle and passenger operations needed by the Paper plugin. This port cannot dispense captured mobs, pick up a vehicle's root entity, restore passenger trees, or place a captured mob into a boat or minecart. It refuses pickup when the mob's saved data contains passengers, to avoid losing them.

The Paper plugin's in-process config `set` and `reload` behavior, update notifications, and bStats are not ported. Bukkit entity predicates and Calcite NBT predicates may differ for some mobs. Compatibility with heads created by the Paper plugin has not been verified.

See [PARITY.md](PARITY.md) for the detailed comparison.

## Build from source

Install the Calx nightly version `0.1.0-nightly.202612220241` and LLVM's `wasm-ld`. On Ubuntu or Debian, install the linker with `sudo apt install lld`. See the [Calx installation guide](https://calxlang.com/guide/install/).

Clone the SDK beside the plugin directory, then check and build the WASM module:

```sh
git clone https://github.com/ellipog/calcite.git ../calcite-upstream
git -C ../calcite-upstream checkout --detach f1d87082ffd0b58d79f211140ca115226d289bf3
calx check src/main/clickmobs.calx
calx build --target wasm32 --release src/main/clickmobs.calx -o plugin.wasm
```

Place `plugin.wasm` beside `plugin.toml` in the server's `plugins/` folder. Source files are grouped under `src/main/` into `config/`, `command/`, `listener/`, `item/`, `predicate/`, and `util/`.

## Releases

Update the version in both TOML files and the Calx entry point, then push a matching `vX.Y.Z` tag. CI publishes the WASM bundle, source with SDK, and checksums. The Studio job needs the `CALCITE_CREATOR_KEY` Actions secret. It creates the `clickmobs` Mod Port draft if needed. To retry, run **Submit ClickMobs to Studio** with the published tag.

## Verification

The current source passed `calx check`, 57 controlled Java/Calx predicate comparisons, and a Calcite 26.4.1 server load/reload smoke test. Pickup, placement, saved heads across restarts, and client-visible presentation have not yet been tested in a live Minecraft client.

## License

This port is derived from Clickism's ClickMobs Paper source and uses the same GPL-3.0 license. See [NOTICE.md](NOTICE.md) for attribution and [LICENSE.md](LICENSE.md) for the full license text.

