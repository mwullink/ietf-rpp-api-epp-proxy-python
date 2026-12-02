from dataclasses import dataclass, field
from typing import Optional

from core.model.shared.common import AuthInfo
from core.model.shared.extension_values import ExtensionValues


@dataclass(kw_only=True)
class PlanetReplacement:
    """A full update of a planet: its read-write data elements as they are to be. Without `authInfo` the planet keeps
    its own."""
    id: str
    type: str
    radius: Optional[float] = None
    mass: Optional[float] = None
    authInfo: Optional[AuthInfo] = None
    extensions: ExtensionValues = field(default_factory=ExtensionValues)
