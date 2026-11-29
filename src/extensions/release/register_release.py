import json
from pathlib import Path

from extensions.release.core.extension_id import EXTENSION_ID
from extensions.release.rpp.mapping.messages import ReleaseMessageMapper
from extensions.release.rpp.schema.openapi_fragment import HANDLERS, openapi_fragment
from registration import ExtensionRegistry, RegisteredExtension
from rpp.mapping.message.message_mappers import MESSAGE_MAPPERS

SCHEMAS = Path(__file__).parent / "rpp" / "schema"

# The Process Object it adds to a domain name (docs/extensions/release-extension.md).
PROCESSES = {"domainName": ("releaseProcess",)}

# Its operations, the leaf the test selectors read.
RELEASE_PROCESS = "domainName.processes.releaseProcess.operations"


def register(registry: ExtensionRegistry) -> None:
    """Registers the extension (docs/extensions/release-extension.md): its schema, the path and handler of its Process Object, the
    mapper of its message type, and the leaf it adds to the backend profile. It has no object of its own and depends on the
    messages extension. The members other extensions add to the Process Object are those of `RELEASE_PROCESS_MEMBERS`."""
    MESSAGE_MAPPERS.add(ReleaseMessageMapper())
    registry.add(RegisteredExtension(
        id=EXTENSION_ID,
        schema=json.loads((SCHEMAS / "release-extension.schema.json").read_text(encoding="utf-8")),
        data_objects={},
        objects=(),
        processes=PROCESSES,
        openapi=openapi_fragment,
        handlers=HANDLERS,
        profile_layer={
            "extensions": [EXTENSION_ID],
            "domainName": {"processes": {"releaseProcess": {"operations": ["create"]}}},
        },
        profile_leaves={RELEASE_PROCESS: tuple},
    ))
