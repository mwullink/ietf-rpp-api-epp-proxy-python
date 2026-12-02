"""The request contacts of a domain: the members the rri extension adds to it that each refer to a request contact
(`generalRequest` and `abuse`, docs/rri/rri-extension.md). They are not `contacts`: the model holds them as the
`DomainRequestContacts` of the extension's entry of `Domain.extensions`, which the RRI part of the extension writes in their roles."""

from core.capabilities.not_supported_by_backend import NotSupportedByBackend
from extensions.rri.core.model.domain_request_contacts import DomainRequestContacts
from extensions.rri.core.ports.rri_gateways import EXTENSION_ID

TYPE = "requestContact"

GENERAL_REQUEST = "generalRequest"

ABUSE = "abuse"


def _id(present: dict, member: str) -> str | None:
    reference = present.get(member)
    return reference["id"] if reference is not None else None


class RequestContactMembers:
    """The mapper of the rri extension for the members of a domain name (`DOMAIN_MEMBERS`)."""
    extension_id = EXTENSION_ID
    members = (GENERAL_REQUEST, ABUSE)

    def to_model(self, present: dict) -> DomainRequestContacts:
        """The request contacts a request states (a member that is null or absent states none)."""
        return DomainRequestContacts(general_request=_id(present, GENERAL_REQUEST), abuse=_id(present, ABUSE))

    def to_rpp(self, held: DomainRequestContacts | None) -> dict:
        """The members of the request contacts a domain has."""
        if held is None:
            return {}
        ids = {GENERAL_REQUEST: held.general_request, ABUSE: held.abuse}
        return {member: {"@type": TYPE, "id": contact_id} for member, contact_id in ids.items() if contact_id is not None}

    def check(self, rpp: dict) -> None:
        """The roles of the request contacts are members of their own, not labels of `contacts`: a label that names one is a
        contact label RRI cannot hold, whichever profile applies (core §Extensions and Profiles of a Request: what an extension
        defines is refused as it defines it, and not with 02308)."""
        for contact in rpp.get("contacts") or ():
            if isinstance(contact, dict) and contact.get("label") in self.members:
                raise NotSupportedByBackend(f"Contact label '{contact['label']}'")
