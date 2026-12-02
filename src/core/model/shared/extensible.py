from dataclasses import dataclass, field

from core.model.shared.extension_values import ExtensionValues


@dataclass(kw_only=True)
class Extensible:
    """What every data object, process, replacement and change set of the core shares: the values extensions add to it
    (`extensions`, a typed object of the extension's own core per extension id). The core names no extension and no member.

    On an object that was read, they are the values the backend holds. On a replacement or a change set, an extension without
    an entry is not restated and the backend keeps what it holds of it; an entry whose value is the empty one (a full update
    that omits the member) removes it."""
    extensions: ExtensionValues = field(default_factory=ExtensionValues)
