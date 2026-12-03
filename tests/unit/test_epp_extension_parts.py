"""The EPP parts of RPP extensions (#285): a part maps its RPP extension onto EPP extensions, takes part in the create,
info and update of domains, contacts and hosts by its hooks, is named at login, and gives its gateways by extension id.
The part is a fake of the tests (`tests/helper/colour/epp_part.py`): no extension has an EPP part yet."""
import logging

import pytest

from core.flows.domain.domain_flows import replace_domain
from core.model.contact.contacts import Contact
from core.model.domain.domain_replacement import DomainReplacement
from core.model.domain.domains import Domain
from core.model.host.host import Host
from core.model.host.host_update import HostUpdate
from core.model.shared.extension_change import ExtensionChange
from core.model.shared.extension_values import ExtensionValues
from core.result.error_response import ErrorResponse
from core.result.result_code import ResultCode
from registry_adapter.epp.epp_extensions.built_in import BUILT_IN
from registry_adapter.epp.epp_extensions.sec_dns import SEC_DNS
from registry_adapter.epp.extension_part import (
    EppExtensionPart, load_extension_parts, login_extensions, namespace_prefixes,
)
from registry_adapter.epp.gateways.epp_backend import EppBackend
from registry_adapter.epp.session.epp_client import EPPClient
from registry_setup import held_parts
from tests.helper.colour.epp_part import COLOUR, EXTENSION_ID
from tests.helper.epp_ns_map import EPP_NS_MAP
from tests.helper.fake_epp_client import FakeEppClient
from tests.helper.profiles import EPP_PROFILE
from tests.unit.test_eppclient_greeting import LOGIN_OK, ScriptedTransport, greeting

NAME = "foo.example"
DOMAIN_NS = 'xmlns:domain="urn:ietf:params:xml:ns:domain-1.0"'
PARTS = load_extension_parts({EXTENSION_ID: "tests.helper.colour.epp_part"})
BOTH = (SEC_DNS.uri, COLOUR.uri)


def epp_reply(code, res_data="", extension=""):
    return ('<epp xmlns="urn:ietf:params:xml:ns:epp-1.0"><response>'
            f'<result code="{code}"><msg>Message</msg></result>{res_data}{extension}'
            '<trID><svTRID>sv-1</svTRID></trID></response></epp>')


def domain_info(colour=None):
    extension = (f'<extension><colour:infData xmlns:colour="{COLOUR.uri}"><colour:value>{colour}</colour:value>'
                 '</colour:infData></extension>') if colour else ""
    return (True, "1000", epp_reply(1000, (
        f'<resData><domain:infData {DOMAIN_NS}><domain:name>FOO.EXAMPLE</domain:name><domain:roid>D1</domain:roid>'
        '<domain:status s="ok"/><domain:clID>foo</domain:clID><domain:crID>foo</domain:crID>'
        '<domain:crDate>2026-11-04T10:00:00.0Z</domain:crDate></domain:infData></resData>'), extension))


CREATED = (True, "1000", epp_reply(1000, (
    f'<resData><domain:creData {DOMAIN_NS}><domain:name>FOO.EXAMPLE</domain:name>'
    '<domain:crDate>2026-11-04T10:00:00.0Z</domain:crDate></domain:creData></resData>')))
HOST_CREATED = (True, "1000", epp_reply(1000, (
    '<resData><host:creData xmlns:host="urn:ietf:params:xml:ns:host-1.0"><host:name>ns1.foo.example</host:name>'
    '<host:crDate>2026-11-04T10:00:00.0Z</host:crDate></host:creData></resData>')))
DONE = (True, "1000", epp_reply(1000))


def backend(*replies, extensions=BOTH, parts=PARTS):
    return EppBackend(FakeEppClient("foo", "p", replies=replies, extensions=extensions), EPP_NS_MAP, EPP_PROFILE,
                      extension_parts=parts)


def coloured(colour):
    return ExtensionValues({EXTENSION_ID: colour})


def test_a_part_names_its_epp_extensions_and_hooks():
    (part,) = PARTS
    assert part.extension_id == EXTENSION_ID and part.epp_extensions == (COLOUR,)
    assert set(part.members) == {"domainName", "contact", "host"} and part.gateways is not None


def test_a_part_that_cannot_be_loaded_stops_the_app():
    with pytest.raises(ValueError, match="cannot be loaded"):
        load_extension_parts({EXTENSION_ID: "tests.helper.no_such_part"})


def test_a_part_without_gateways_of_an_extension_that_needs_them_stops_the_app():
    with pytest.raises(ValueError, match="has no gateways"):
        load_extension_parts({EXTENSION_ID: "tests.helper.epp_part_without_gateways"}, needing_gateways={EXTENSION_ID})


def test_the_epp_backend_holds_the_sidn_extension_only():
    assert set(held_parts("epp")) == {"nl.sidn.rpp.epp"}


def test_the_login_names_the_built_in_extensions_and_those_of_the_parts_once():
    shared = EppExtensionPart(extension_id="org.example.other", epp_extensions=(COLOUR, SEC_DNS))

    assert login_extensions([*PARTS, shared]) == (*(extension.uri for extension in BUILT_IN), COLOUR.uri)


def test_the_session_logs_in_with_the_extensions_of_the_parts_the_server_offers():
    transport = ScriptedTransport(greeting(SEC_DNS.uri, COLOUR.uri), LOGIN_OK)
    client = EPPClient(transport, "user", "pw", login_extensions(PARTS))

    client.connect()

    assert f"<extURI>{COLOUR.uri}</extURI>" in transport.sent[0] and f"<extURI>{SEC_DNS.uri}</extURI>" in transport.sent[0]


def test_an_extension_the_ns_map_does_not_name_gets_its_own_prefix_and_the_configured_one_wins():
    assert namespace_prefixes(PARTS, EPP_NS_MAP)["colour"] == COLOUR.uri
    assert "colour" not in namespace_prefixes(PARTS, {**EPP_NS_MAP, "c": COLOUR.uri})


def test_a_prefix_the_ns_map_uses_for_another_uri_stops_the_app():
    with pytest.raises(ValueError, match="prefix 'colour'"):
        namespace_prefixes(PARTS, {**EPP_NS_MAP, "colour": "urn:example:other"})


def test_the_backend_gives_the_gateways_of_a_part_by_extension_id():
    epp = backend()

    gateways = epp.extension(EXTENSION_ID)

    assert gateways.client is epp.epp_client and gateways.ns_map["colour"] == COLOUR.uri and gateways.parts == PARTS
    with pytest.raises(KeyError):
        epp.extension("org.example.other")


def test_a_create_states_the_value_in_the_extension_of_the_command():
    epp = backend(CREATED)

    epp.domains.create(Domain(name=NAME, extensions=coloured("blue")))

    sent = epp.epp_client.sent[0]
    assert f'xmlns:colour="{COLOUR.uri}"' in sent and "<colour:set><colour:value>blue</colour:value></colour:set>" in sent


def test_a_create_without_a_value_has_no_extension():
    epp = backend(CREATED)

    epp.domains.create(Domain(name=NAME, extensions=coloured("")))

    assert "<extension>" not in epp.epp_client.sent[0]


def test_a_value_on_a_server_without_the_epp_extension_is_a_501_and_nothing_is_sent():
    epp = backend(CREATED, extensions=(SEC_DNS.uri,))

    result = epp.domains.create(Domain(name=NAME, extensions=coloured("blue")), client_transaction_id="cl-1")

    assert isinstance(result, ErrorResponse) and result.code == ResultCode.UNIMPLEMENTED_EXTENSION
    assert COLOUR.uri in result.msg and EXTENSION_ID in result.msg and result.client_transaction_id == "cl-1"
    assert epp.epp_client.sent == []


def test_a_value_epp_cannot_state_is_refused_before_anything_is_sent():
    epp = backend(CREATED)

    result = epp.domains.create(Domain(name=NAME, extensions=coloured("ultraviolet")), client_transaction_id="cl-1")

    assert isinstance(result, ErrorResponse) and result.code == ResultCode.UNIMPLEMENTED_OPTION
    assert epp.epp_client.sent == []


def test_an_info_reads_the_value_of_the_extension():
    assert backend(domain_info("green")).domains.info(NAME).payload.extensions == {EXTENSION_ID: "green"}


def test_an_info_without_the_element_reads_the_empty_value():
    assert backend(domain_info()).domains.info(NAME).payload.extensions == {EXTENSION_ID: ""}


def test_without_parts_an_info_holds_no_value():
    assert backend(domain_info("green"), parts=[]).domains.info(NAME).payload.extensions == {}


def test_a_replacement_that_changes_the_value_sends_the_change_of_the_hook():
    epp = backend(domain_info("green"), DONE, domain_info("blue"))

    replace_domain(epp, DomainReplacement(name=NAME, extensions=coloured("blue")), "cl-1")

    update = epp.epp_client.sent[1]
    assert "domain:update" in update and "<colour:old>green</colour:old>" in update and "<colour:new>blue</colour:new>" in update


def test_a_replacement_that_repeats_the_value_sends_no_update():
    epp = backend(domain_info("green"))

    replace_domain(epp, DomainReplacement(name=NAME, extensions=coloured("green")), "cl-1")

    assert len(epp.epp_client.sent) == 1


def test_a_replacement_without_the_extension_keeps_the_value_held():
    epp = backend(domain_info("green"))

    replace_domain(epp, DomainReplacement(name=NAME), "cl-1")

    assert len(epp.epp_client.sent) == 1


def test_contacts_and_hosts_take_part_in_create_and_update():
    epp = backend(CREATED, HOST_CREATED, DONE)

    epp.contacts.create(Contact(id="C1", extensions=coloured("red")))
    epp.hosts.create(Host(name="ns1.foo.example", extensions=coloured("red")))
    epp.hosts.update(HostUpdate(name="ns1.foo.example", extensions=ExtensionValues(
        {EXTENSION_ID: ExtensionChange(before="red", after="blue")})))

    contact, host, update = epp.epp_client.sent
    assert "contact:create" in contact and "<colour:value>red</colour:value>" in contact
    assert "host:create" in host and "<colour:value>red</colour:value>" in host
    assert "host:update" in update and "<colour:new>blue</colour:new>" in update


def test_connect_warns_of_an_epp_extension_a_part_needs_that_the_server_lacks(caplog):
    epp = backend(extensions=(SEC_DNS.uri,))

    with caplog.at_level(logging.WARNING):
        epp.connect()

    assert COLOUR.uri in caplog.text


def test_connect_is_silent_when_the_server_offers_every_extension(caplog):
    with caplog.at_level(logging.WARNING):
        backend().connect()

    assert COLOUR.uri not in caplog.text

