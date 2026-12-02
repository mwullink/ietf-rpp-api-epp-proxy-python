import json
from pathlib import Path

from registration import ExtensionRegistry, RegisteredExtension
from rpp.mapping.contact.contact_members import CONTACT_MEMBERS
from rpp.mapping.domain.domain_members import DOMAIN_MEMBERS
from rpp.mapping.host.host_members import HOST_MEMBERS
from tests.helper.colour.core.extension_id import EXTENSION_ID
from tests.helper.colour.rpp.mapping.colour_members import ColourMembers

SCHEMAS = Path(__file__).parent / "rpp" / "schema"

PRESET_KEY = "colour"

# The preset that offers the extension: the base preset with it.
PRESET = {
    "id": "org.example.preset.colour",
    "name": "Colour preset",
    "description": "The base preset with the colour of a domain name, a contact and a host.",
    "version": "1.0",
    "rppVersion": "1.0",
    "basePresets": [{"id": "urn:ietf:params:rpp:preset:base", "version": "1.0"}],
    "extensions": [{"id": EXTENSION_ID, "version": "1.0"}],
    "profiles": [],
}


def register(registry: ExtensionRegistry) -> None:
    """Registers the extension: its schema, the mapper of the member it adds to each object, the extension and the preset it
    adds to the backend profile, and the preset. It has no object, process or message type of its own, so no paths and no
    handlers."""
    for members in (DOMAIN_MEMBERS, CONTACT_MEMBERS, HOST_MEMBERS):
        members.add(ColourMembers())
    registry.add(RegisteredExtension(
        id=EXTENSION_ID,
        schema=json.loads((SCHEMAS / "colour-extension.schema.json").read_text(encoding="utf-8")),
        data_objects={},
        objects=(),
        profile_layer={"extensions": [EXTENSION_ID], "presets": [PRESET_KEY]},
        presets={PRESET_KEY: PRESET},
    ))
