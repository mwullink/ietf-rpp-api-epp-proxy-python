"""The SIDN EPP extension: the `properties` member and its EPP part (the CIRA Fury-2.1 extension)."""
from core.model.shared.extension_change import ExtensionChange
from extensions.sidn_epp.core.extension_id import EXTENSION_ID
from extensions.sidn_epp.core.model.properties import Properties
from extensions.sidn_epp.rpp.mapping.properties_mapper import PropertiesMapper
from registry_adapter.epp.commands.contact.create import create_contact_xml
from registry_adapter.epp.commands.contact.update import update_contact_xml
from core.model.contact.contacts import Contact, ContactType
from core.model.contact.contact_update import ContactUpdate
from core.model.contact.address import Address
from registry_adapter.epp.extension_part import load_extension_parts, namespace_prefixes
from registry_adapter.epp.extensions import PARTS
from registry_adapter.epp.extensions.sidn_epp import FURY, MEMBERS
from registry_adapter.epp.xml.codec import str_to_epp
from tests.helper.epp_ns_map import EPP_NS_MAP
from tests.unit.test_contact_xml import CONTACT_NS

PART = load_extension_parts(PARTS)
NS_MAP = {**EPP_NS_MAP, **namespace_prefixes(PART, EPP_NS_MAP)}
HOOKS = MEMBERS["contact"]


def flat(xml: str) -> str:
    return xml.replace("\n", "").replace("  ", "")


def contact():
    return Contact(id="JD-1", type=ContactType.PERSON, name="Joe", address=Address(street=None, city="Berlin", country="DE"))


def test_the_part_belongs_to_the_extension_and_names_the_fury_namespace():
    (part,) = PART
    assert part.extension_id == EXTENSION_ID and part.epp_extensions == (FURY,)
    assert NS_MAP["fury"] == "urn:ietf:params:xml:ns:fury-2.1"


def test_a_create_sends_a_property_with_one_value():
    elements = HOOKS.create(Properties({"colour": "red"}))

    xml = flat(create_contact_xml(contact(), "cl-1", ns_map=NS_MAP, extension_elements=elements))

    assert ("<fury:create><fury:properties><fury:property><fury:key>colour</fury:key>"
            "<fury:value>red</fury:value></fury:property></fury:properties></fury:create>") in xml


def test_no_properties_send_no_extension():
    assert HOOKS.create(Properties()) == []
    assert HOOKS.update(ExtensionChange(Properties({"a": "1"}), Properties({"a": "1"}))) == []


def test_an_update_replaces_a_changed_value_and_removes_a_dropped_key():
    change = ExtensionChange(Properties({"a": "1", "b": "2", "c": "3"}), Properties({"a": "9", "c": "3"}))

    xml = flat(update_contact_xml(ContactUpdate(id="JD-1"), "cl-1", ns_map=NS_MAP, extension_elements=HOOKS.update(change)))

    assert "<fury:add><fury:properties><fury:property><fury:key>a</fury:key><fury:value>9</fury:value>" in xml
    assert "<fury:key>a</fury:key><fury:value>1</fury:value>" in xml
    assert "<fury:key>b</fury:key><fury:remAll>true</fury:remAll>" in xml
    assert "<fury:key>c</fury:key>" not in xml


def _reply(extension=""):
    return (
        '<epp xmlns="urn:ietf:params:xml:ns:epp-1.0"><response>'
        '<result code="1000"><msg>ok</msg></result>'
        f'<resData><contact:infData {CONTACT_NS}><contact:id>JD-1</contact:id><contact:roid>R-1</contact:roid>'
        '<contact:clID>C</contact:clID><contact:crID>C</contact:crID>'
        '<contact:crDate>2026-01-01T00:00:00.0Z</contact:crDate></contact:infData></resData>'
        f'{extension}<trID><clTRID>cl-1</clTRID><svTRID>sv-1</svTRID></trID></response></epp>'
    )


def test_an_info_reply_gives_the_first_value_of_each_property():
    reply = _reply(f'<extension><fury:info xmlns:fury="{FURY.uri}"><fury:properties>'
                   '<fury:property><fury:key>colour</fury:key><fury:value>red</fury:value><fury:value>blue</fury:value>'
                   '</fury:property></fury:properties></fury:info></extension>')

    assert HOOKS.read(str_to_epp(reply)) == Properties({"colour": "red"})


def test_a_reply_without_properties_reads_as_none():
    assert HOOKS.read(str_to_epp(_reply())) == Properties()


def test_the_mapper_round_trips_the_member():
    mapper = PropertiesMapper()

    assert mapper.to_rpp(mapper.to_model({"properties": {"colour": "red"}})) == {"properties": {"colour": "red"}}
    assert mapper.to_rpp(mapper.to_model({})) == {}
