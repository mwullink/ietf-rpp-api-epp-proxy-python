from dataclasses import dataclass, field
from typing import Optional

from core.model.shared.common import ProvisioningObject
from core.model.shared.extension_values import ExtensionValues


@dataclass(kw_only=True)
class Satellite(ProvisioningObject):
    """A satellite of one planet (docs/demo/planets-extension.md). Its sponsor is the sponsor of its planet."""
    id: str
    planet: str
    orbitalPeriod: Optional[float] = None
    extensions: ExtensionValues = field(default_factory=ExtensionValues)
