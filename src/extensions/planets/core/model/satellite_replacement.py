from dataclasses import dataclass, field
from typing import Optional

from core.model.shared.extension_values import ExtensionValues


@dataclass(kw_only=True)
class SatelliteReplacement:
    """A full update of a satellite: its read-write data elements as they are to be."""
    id: str
    orbitalPeriod: Optional[float] = None
    extensions: ExtensionValues = field(default_factory=ExtensionValues)
