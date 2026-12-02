from dataclasses import dataclass
from typing import Optional

from core.model.host.host_update_changes import HostUpdateChanges
from core.model.shared.extensible import Extensible


@dataclass(kw_only=True)
class HostUpdate(Extensible):
    name: str
    new_name: Optional[str] = None
    add: Optional[HostUpdateChanges] = None
    remove: Optional[HostUpdateChanges] = None
