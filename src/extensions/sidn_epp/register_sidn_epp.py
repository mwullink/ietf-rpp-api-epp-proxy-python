import json
from pathlib import Path

import yaml

from extensions.sidn_epp.core.extension_id import EXTENSION_ID
from extensions.sidn_epp.rpp.mapping.properties_mapper import PropertiesMapper
from registration import ExtensionRegistry, RegisteredExtension
from rpp.mapping.contact.contact_members import CONTACT_MEMBERS
from rpp.mapping.domain.domain_members import DOMAIN_MEMBERS
from rpp.mapping.host.host_members import HOST_MEMBERS

SCHEMAS = Path(__file__).parent / "rpp" / "schema"

PRESET_KEY = "sidn-epp-compatible"


def register(registry: ExtensionRegistry) -> None:
    """Registers the extension (docs/extensions/sidn-epp-extension.md): its schema, its mapper for the members of a domain name, a
    contact and a host, and the preset that offers it. The EPP backend holds its part (`registry_adapter.epp.extensions`)."""
    mapper = PropertiesMapper()
    for members in (DOMAIN_MEMBERS, CONTACT_MEMBERS, HOST_MEMBERS):
        members.add(mapper)
    registry.add(RegisteredExtension(
        id=EXTENSION_ID,
        schema=json.loads((SCHEMAS / "sidn-epp-extension.schema.json").read_text(encoding="utf-8")),
        data_objects={},
        objects=(),
        profile_layer={"extensions": [EXTENSION_ID], "presets": [PRESET_KEY]},
        presets={PRESET_KEY: yaml.safe_load((SCHEMAS / "sidn-epp-preset.yaml").read_text(encoding="utf-8"))},
    ))
