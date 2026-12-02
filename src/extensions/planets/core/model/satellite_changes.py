from dataclasses import dataclass, field
from typing import Optional

from core.model.shared.extension_values import ExtensionValues


@dataclass(kw_only=True)
class SatelliteChanges:
    """A partial update of a satellite: the members to set, and those to remove (`cleared`: `orbitalPeriod`).
    `extensions` is as for `PlanetChanges`."""
    orbitalPeriod: Optional[float] = None
    cleared: frozenset[str] = frozenset()
    extensions: ExtensionValues = field(default_factory=ExtensionValues)
