from dataclasses import dataclass
from typing import Optional

from core.model.contact.contact_update_change import ContactUpdateChange
from core.model.contact.contact_update_changes import ContactUpdateChanges
from core.model.shared.extensible import Extensible


@dataclass(kw_only=True)
class ContactUpdate(Extensible):
    id: str
    add: Optional[ContactUpdateChanges] = None
    remove: Optional[ContactUpdateChanges] = None
    change: Optional[ContactUpdateChange] = None
