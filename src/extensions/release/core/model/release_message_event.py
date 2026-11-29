from dataclasses import dataclass

from extensions.messages.core.model.object_reference import ObjectReference
from extensions.messages.core.model.registry_notice import RegistryNotice


@dataclass(kw_only=True)
class ReleaseMessageEvent:
    """The release of a domain name, which the registry explains with notices."""
    object: ObjectReference
    notices: tuple[RegistryNotice, ...]
