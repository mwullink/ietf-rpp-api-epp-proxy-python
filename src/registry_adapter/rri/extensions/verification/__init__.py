from registry_adapter.rri.extensions.verification.contact_members import CONTACT_MEMBERS
from registry_adapter.rri.extensions.verification.messages import MESSAGE_TYPES
from registry_adapter.rri.extensions.verification.verification_gateways_factory import gateways

# The hooks of the extension, by target (`RriExtensionPart.members`).
MEMBERS = {"contact": CONTACT_MEMBERS}

__all__ = ["MEMBERS", "MESSAGE_TYPES", "gateways"]
