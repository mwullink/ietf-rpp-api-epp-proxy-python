from dataclasses import dataclass
from typing import Optional

from core.model.shared.extensible import Extensible


@dataclass(kw_only=True)
class SatelliteChanges(Extensible):
    """A partial update of a satellite: the members to set, and those to remove (`cleared`: `orbitalPeriod`).
    `extensions` is as for `PlanetChanges`."""
    orbitalPeriod: Optional[float] = None
    cleared: frozenset[str] = frozenset()
