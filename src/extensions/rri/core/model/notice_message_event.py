from dataclasses import dataclass

from extensions.rri.core.model.message_kind import RriMessageKind
from extensions.messages.core.model.object_reference import ObjectReference
from extensions.messages.core.model.registry_notice import RegistryNotice


@dataclass(kw_only=True)
class NoticeMessageEvent:
    """A notification about one object that the registry explains with notices (the release of a domain name)."""
    kind: RriMessageKind
    object: ObjectReference
    notices: tuple[RegistryNotice, ...]
