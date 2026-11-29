import json
from pathlib import Path

from extensions.verification.core.extension_id import EXTENSION_ID
from extensions.verification.rpp.mapping.contact_members import ContactVerificationMembers
from extensions.verification.rpp.mapping.messages import VerificationMessageMapper
from extensions.verification.rpp.schema.openapi_fragment import HANDLERS, openapi_fragment
from registration import ExtensionRegistry, RegisteredExtension
from rpp.mapping.contact.contact_members import CONTACT_MEMBERS
from rpp.mapping.message.message_mappers import MESSAGE_MAPPERS

SCHEMAS = Path(__file__).parent / "rpp" / "schema"

# The Process Object it adds to a domain name (docs/extensions/verification-extension.md).
PROCESSES = {"domainName": ("verificationProcess",)}

# Its operations, the leaf the test selectors read.
VERIFICATION_PROCESS = "domainName.processes.verificationProcess.operations"


def register(registry: ExtensionRegistry) -> None:
    """Registers the extension (docs/extensions/verification-extension.md): its schema, the member it adds to a contact, the path and
    handler of its Process Object, the mapper of its message types, and the leaf it adds to the backend profile. It has no object of
    its own and depends on the messages extension."""
    CONTACT_MEMBERS.add(ContactVerificationMembers())
    MESSAGE_MAPPERS.add(VerificationMessageMapper())
    registry.add(RegisteredExtension(
        id=EXTENSION_ID,
        schema=json.loads((SCHEMAS / "verification-extension.schema.json").read_text(encoding="utf-8")),
        data_objects={},
        objects=(),
        processes=PROCESSES,
        openapi=openapi_fragment,
        handlers=HANDLERS,
        profile_layer={
            "extensions": [EXTENSION_ID],
            "domainName": {"processes": {"verificationProcess": {"operations": ["read"]}}},
        },
        profile_leaves={VERIFICATION_PROCESS: tuple},
    ))
