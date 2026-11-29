from dataclasses import dataclass, field
from collections.abc import Mapping
from typing import Iterator


@dataclass(frozen=True)
class ExtensionValues(Mapping):
    """What the extensions of a request's preset add to an object of the core: a typed object of the extension's own core per
    extension id. The core of the object names no extension, so a backend hands each extension's value to the part of that extension."""
    extensions: Mapping[str, object] = field(default_factory=dict)

    def get(self, extension_id: str, default=None):
        return self.extensions.get(extension_id, default)

    def __getitem__(self, extension_id: str):
        return self.extensions[extension_id]

    def __iter__(self) -> Iterator[str]:
        return iter(self.extensions)

    def __len__(self) -> int:
        return len(self.extensions)
