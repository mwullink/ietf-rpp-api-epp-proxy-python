from dataclasses import dataclass, field
from typing import Dict, List, Optional

from core.model.shared.common import ProvisioningObject
from core.model.shared.extension_values import ExtensionValues


@dataclass(kw_only=True)
class Host(ProvisioningObject):
    name: str
    ipv4: Optional[List[str]] = None
    ipv6: Optional[List[str]] = None
    status_reasons: Dict[str, str] = field(default_factory=dict)
    # What the extensions add to a host: a typed object of the extension's own core per extension id.
    extensions: ExtensionValues = field(default_factory=ExtensionValues)
