from registry_adapter.rri.extensions.rri.contact_members import CONTACT_MEMBERS
from registry_adapter.rri.extensions.rri.messages import MESSAGE_TYPES
from registry_adapter.rri.extensions.rri.organisation_members import ORGANISATION_MEMBERS
from registry_adapter.rri.extensions.rri.release_members import RELEASE_MEMBERS
from registry_adapter.rri.extensions.rri.rri_gateways_factory import gateways

# The hooks of the extension, by target (`RriExtensionPart.members`).
MEMBERS = {"contact": CONTACT_MEMBERS, "organisation": ORGANISATION_MEMBERS, "releaseProcess.create": RELEASE_MEMBERS}

__all__ = ["MEMBERS", "MESSAGE_TYPES", "gateways"]
