from dataclasses import dataclass
from typing import Optional

from extensions.authinfo.core.model.auth_info_message_kind import AuthInfoMessageKind
from extensions.messages.core.model.object_reference import ObjectReference
from extensions.messages.core.model.registry_notice import RegistryNotice


@dataclass(kw_only=True)
class AuthInfoMessageEvent:
    """The expiry of the authorisation information of a domain name (with the date), its issue to the registrants, or its
    withdrawal (with the notices of the registry)."""
    kind: AuthInfoMessageKind
    object: ObjectReference
    expiry_date: Optional[str] = None
    notices: tuple[RegistryNotice, ...] = ()
