from registration.extension_registry import ExtensionRegistry

# The leaves that are lists the extensions add to, not replace (an extension brings its presets).
ADDITIVE = ("objects", "extensions", "presets")


def _merge(into: dict, layer: dict, extension_id: str, owners: dict, path: str = "") -> None:
    """Merges the leaves of `layer` into `into`, recursively where both are dicts. A leaf (or an object met by a leaf) two extensions state with different
    values is a configuration error naming both extensions; the same value twice is fine. `owners` has the extension that
    stated each leaf, by its dotted path."""
    for key, value in layer.items():
        leaf = f"{path}.{key}" if path else key
        if isinstance(value, dict) and isinstance(into.get(key), dict):
            owners.setdefault(leaf, extension_id)
            _merge(into[key], value, extension_id, owners, leaf)
        elif isinstance(value, dict) and key not in into:
            into[key] = {}
            owners.setdefault(leaf, extension_id)
            _merge(into[key], value, extension_id, owners, leaf)
        elif key in into and into[key] != value:
            raise ValueError(f"The extensions {owners[leaf]} and {extension_id} add different values to the profile leaf {leaf}: "
                             f"{into[key]!r} and {value!r}")
        elif key not in into:
            into[key] = value
            owners.setdefault(leaf, extension_id)


def with_extensions(layers, registry: ExtensionRegistry) -> list[dict]:
    """The layers of a backend profile with those of the registered extensions: the leaves they add (merged where several extensions add to the same
    object, refused where they give one leaf different values) are a layer of
    their own after the generic profile, and the `objects` and `extensions` they list are added to those of the generic
    profile (the first layer), which would otherwise be replaced."""
    layers = list(layers)
    if not len(registry) or not layers:
        return layers
    added = {key: [] for key in ADDITIVE}
    extra: dict = {}
    owners: dict[str, str] = {}
    for extension in registry:
        for key, value in extension.profile_layer.items():
            if key in ADDITIVE:
                added[key].extend(value)
            else:
                _merge(extra, {key: value}, extension.id, owners)
    first = dict(layers[0])
    for key in ADDITIVE:
        if not added[key]:
            continue
        first[key] = [*first.get(key, ()), *(item for item in added[key] if item not in first.get(key, ()))]
    return [first, extra, *layers[1:]]
