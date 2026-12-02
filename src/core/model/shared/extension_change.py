from dataclasses import dataclass


@dataclass(frozen=True)
class ExtensionChange:
    """What a full update changes of the value an extension adds to an object: the value the backend holds (`before`,
    None where it holds none) and the one wanted (`after`), each the typed object of the extension's own core. A backend
    that updates by difference (EPP) hands it to the part of the extension, which states it in its own terms."""
    before: object
    after: object
