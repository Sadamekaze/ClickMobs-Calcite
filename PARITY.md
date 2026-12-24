# ClickMobs parity notes

Status: the Calcite port is not yet equivalent to the Paper plugin.

## API review

- The original Paper source is available in the [ClickMobs GitHub repository](https://github.com/Clickism/ClickMobs).
- The Calcite plugin API registry, plugin documentation, SDK, and host validation were reviewed in the checked out Calcite source.
- The plugin API does not expose a dispenser event, dispenser inventory access, passenger or vehicle setters, or mount and dismount operations.
- Calcite's `entity_spawn` rejects entity NBT containing a `Passengers` key. The server can restore passenger trees internally, but plugins have no API for that path.
- Entity NBT read and merge calls do not create live vehicle relationships. The entity API also does not expose an entity's vehicle or passenger list.
- The available interaction events expose player interaction and block placement data, not a dispenser's inventory.

These API limits prevent a 1:1 implementation of dispenser behavior and vehicle or passenger handling with the current Calcite checkout.

## Remaining differences

1. Dispensing captured mob items and the `enable_dispensers` setting are not implemented.
2. Pickup does not resolve a target to the root entity of its vehicle. Passenger trees cannot be saved and restored. Pickup is refused when the saved NBT already contains passengers.
3. Captured mobs cannot be placed into boats, chest boats, or minecarts.
4. `/clickmobs get` and `/clickmobs path` are available. The plugin API does not let this command write `config.toml`, so `set` cannot change a setting. Reloading the config in-process is not available; use Calcite's `/plugin reload clickmobs`.
5. Update checks, join notifications, and bStats are not implemented.
6. Some predicates use NBT as a proxy for Bukkit's `Ageable`, `Tameable`, and `Monster` interfaces, so modded or unusual entity types may behave differently.
7. Paper's predicate parser ignores invalid predicates. The port rejects the tested malformed cases, but other malformed expressions may still differ.
8. Bukkit snapshot NBT and Calcite entity NBT are not guaranteed to match for every entity or plugin. Paper-created item compatibility has not been tested.
9. Item metadata, lore, custom model data, messages, and textures have been mapped, but the client presentation has not been compared directly with Paper.

## Verification

- `calx check src/main/clickmobs.calx` passed.
- The release bundle is WebAssembly only. It has no Windows, Linux, or macOS native binary.
- 57 controlled cases passed when comparing the port's predicate rules with the original Java parser using Bukkit test doubles. These doubles do not test a Paper server or Bukkit's real entity types.
- Calcite 26.4.1 loaded and reloaded the bundle as WASM, then shut down cleanly.
- Pickup, placement, full inventory behavior, permissions, and saved items across a restart have not been tested with a live Minecraft client.

The smoke test writes its log to `tests/server-smoke.log`. See [Build from source](README.md#build-from-source) for the WASM build instructions. GitHub Actions packages the module as `clickmobs.calcite`.
