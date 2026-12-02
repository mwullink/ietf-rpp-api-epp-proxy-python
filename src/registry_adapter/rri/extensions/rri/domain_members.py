"""What the rri extension adds to the domain commands (docs/rri/rri-extension.md, "Mapping to DENIC RRI"): its request contacts
are the `contact` entries of the roles GENERALREQUEST and ABUSECONTACT of INFO, CREATE, UPDATE, CHHOLDER and CHPROV."""
from extensions.rri.core.model.domain_request_contacts import DomainRequestContacts
from registry_adapter.rri.xml.generated.contact_5_0 import RoleType
from registry_adapter.rri.xml.generated.domain_5_0 import ContactType


class DomainMembers:
    """The hook of the rri extension for `domainName` (`MEMBERS`)."""

    def read(self, data) -> DomainRequestContacts:
        """The request contacts of a domain INFO, the first of each role."""
        by_role = {}
        for contact in data.contact:
            if contact.handle is not None:
                by_role.setdefault(contact.role, contact.handle.value)
        return DomainRequestContacts(general_request=by_role.get(RoleType.GENERALREQUEST), abuse=by_role.get(RoleType.ABUSECONTACT))

    def fields(self, held: DomainRequestContacts) -> dict:
        """The `contact` entries that state the request contacts."""
        roles = ((held.general_request, RoleType.GENERALREQUEST), (held.abuse, RoleType.ABUSECONTACT))
        return {"contact": [ContactType(value=handle, role=role) for handle, role in roles if handle]}


DOMAIN_MEMBERS = DomainMembers()
