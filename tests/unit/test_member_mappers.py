"""The registry of the mappers of the members extensions add to an object (rpp/mapping/shared/member_mappers.py), the one of every
object, with the domain's and the contact's and the mappers of the rri and verification extensions."""
import pytest

from core.model.contact.contacts import Contact
from core.model.shared.extension_values import ExtensionValues
from extensions.rri.core.model.domain_request_contacts import DomainRequestContacts
from extensions.verification.core.model.contact_verifications import ContactVerifications
from extensions.verification.core.model.verification_information import VerificationInformation
from rpp.mapping.contact.contact_members import CONTACT_MEMBERS
from extensions.rri.core.ports.rri_gateways import EXTENSION_ID
from extensions.verification.core.extension_id import EXTENSION_ID as VERIFICATION_ID
from rpp.mapping.domain.domain_members import DOMAIN_MEMBERS
from rpp.mapping.shared.member_mappers import MemberMappers
from tests.helper.profiles import RRI_REGISTRY  # registers the rri extension, and so its mapper

REQUEST = {"@type": "requestContact", "id": "DENIC-1000022-GR"}


def test_the_mapper_of_an_extension_is_used_for_the_extensions_of_the_request_only():
    assert DOMAIN_MEMBERS.members("domainName.create", (EXTENSION_ID,)) == ("generalRequest", "abuse")
    assert DOMAIN_MEMBERS.members("domainName.create", ()) == ()


def test_the_members_a_definition_has_are_the_extension_schemas():
    # the extension adds the request contacts to a domain and to the request of its transfer
    assert DOMAIN_MEMBERS.members("domainTransferProcess.create", (EXTENSION_ID,)) == ("generalRequest", "abuse")
    assert DOMAIN_MEMBERS.members("contact.create", (EXTENSION_ID,)) == ()


def test_split_takes_the_members_out_and_gives_the_typed_value_by_extension_id():
    rest, held = DOMAIN_MEMBERS.split({"name": "a.de", "abuse": REQUEST}, "domainName.create", (EXTENSION_ID,))

    assert rest == {"name": "a.de"} and held == {EXTENSION_ID: DomainRequestContacts(abuse="DENIC-1000022-GR")}


def test_split_without_the_extension_leaves_the_members_undeclared():
    rest, held = DOMAIN_MEMBERS.split({"name": "a.de", "abuse": REQUEST}, "domainName.create", ())

    assert rest == {"name": "a.de", "abuse": REQUEST} and held == {}


def test_a_member_is_shown_as_the_read_definition_has_it():
    held = {EXTENSION_ID: DomainRequestContacts(abuse="X")}

    assert DOMAIN_MEMBERS.to_rpp(held, "domainName.read", (EXTENSION_ID,)) == {"abuse": {"@type": "requestContact", "id": "X"}}
    assert DOMAIN_MEMBERS.to_rpp(held, "domainName.read", ()) == {}


def test_registering_a_mapper_twice_is_no_change():
    before = DOMAIN_MEMBERS.of((EXTENSION_ID,))

    DOMAIN_MEMBERS.add(before[0])

    assert DOMAIN_MEMBERS.of((EXTENSION_ID,)) == before


@pytest.mark.parametrize("value", [False, 0, "", [], None])
def test_a_member_the_request_has_reaches_the_mapper_whatever_its_value(value):
    seen = []

    class Recording:
        extension_id = EXTENSION_ID
        members = ("abuse",)

        def to_model(self, present):
            seen.append(present)
            return object()

    mappers = MemberMappers()
    mappers.add(Recording())

    rest, _ = mappers.split({"name": "a.de", "abuse": value}, "domainName.create", (EXTENSION_ID,))

    assert seen == [{"abuse": value}] and rest == {"name": "a.de"}


def test_a_full_update_states_the_members_so_an_omitted_one_is_the_empty_value():
    members = CONTACT_MEMBERS.members("contact.update", (VERIFICATION_ID,))

    rest, held = CONTACT_MEMBERS.split({"contactInfo": {}}, "contact.update", (VERIFICATION_ID,), stated=members)

    assert rest == {"contactInfo": {}} and held[VERIFICATION_ID].blocks == []


def test_a_preset_without_the_extension_makes_no_entry_even_for_a_full_update():

    rest, held = CONTACT_MEMBERS.split({"contactInfo": {}}, "contact.update", (), stated=())

    assert held == {}


def test_a_patch_states_only_the_members_it_names_and_drops_the_others_unconverted():
    read = {"contactInfo": {}, "verifications": [{"@type": "verificationInformation", "claims": ["name"], "result": "success"}]}

    rest, untouched = CONTACT_MEMBERS.split(read, "contact.update", (VERIFICATION_ID,), stated=frozenset())
    _, removed = CONTACT_MEMBERS.split({"contactInfo": {}}, "contact.update", (VERIFICATION_ID,), stated={"verifications"})

    assert rest == {"contactInfo": {}} and untouched == {}
    assert removed[VERIFICATION_ID].blocks == []


def test_the_members_of_a_contact_are_shown_as_the_read_definition_has_them():
    contact = Contact(id="DENIC-1-X", extensions=ExtensionValues({VERIFICATION_ID: ContactVerifications(
        blocks=[VerificationInformation(claims=["name"], result="success")])}))

    assert CONTACT_MEMBERS.to_rpp(contact.extensions, "contact.read", (VERIFICATION_ID,)) == {"verifications": [
        {"@type": "verificationInformation", "claims": ["name"], "result": "success"}]}
    assert CONTACT_MEMBERS.to_rpp(contact.extensions, "contact.read", ()) == {}
    assert CONTACT_MEMBERS.to_rpp(Contact(id="DENIC-1-X").extensions, "contact.read", (VERIFICATION_ID,)) == {}


def test_what_the_mappers_make_is_an_extension_values():
    held = MemberMappers().split({"x": 1}, "contact.create", ())[1]

    assert isinstance(held, ExtensionValues) and held == {}


def test_a_mapper_is_asked_for_a_read_even_where_the_object_holds_no_value_of_its_extension():
    seen = []

    class Defaulting:
        extension_id = EXTENSION_ID
        members = ("abuse",)

        def to_rpp(self, value):
            seen.append(value)
            return {"abuse": "default"}

    mappers = MemberMappers()
    mappers.add(Defaulting())

    assert mappers.to_rpp(ExtensionValues(), "domainName.read", (EXTENSION_ID,)) == {"abuse": "default"} and seen == [None]


def test_the_changes_of_a_native_patch_are_those_of_the_mappers_of_the_members_it_names():
    class Changing:
        extension_id = EXTENSION_ID
        members = ("abuse", "generalRequest")

        def to_changes(self, values, cleared):
            return values, cleared

    mappers = MemberMappers()
    mappers.add(Changing())

    assert mappers.changes({"abuse": 1, "name": "x"}, {"generalRequest"}, "domainName.update", (EXTENSION_ID,)) == {
        EXTENSION_ID: ({"abuse": 1}, frozenset({"generalRequest"}))}
    assert mappers.changes({"name": "x"}, set(), "domainName.update", (EXTENSION_ID,)) == {}


def test_the_hooks_of_a_target_are_those_of_the_parts_that_have_one():
    from registry_adapter.rri.extension_part import RriExtensionPart, hooks

    parts = [RriExtensionPart(extension_id="a", members={"t": "hook-a", "u": "x"}), RriExtensionPart(extension_id="b"),
             RriExtensionPart(extension_id="c", members={"t": "hook-c"})]

    assert hooks(parts, "t") == {"a": "hook-a", "c": "hook-c"} and hooks(parts, "none") == {}


def test_extension_values_are_a_mapping_by_extension_id():
    from collections.abc import Mapping

    from core.model.shared.extension_values import ExtensionValues

    values = ExtensionValues({"a": 1, "b": 2})

    assert isinstance(values, Mapping) and len(values) == 2 and list(values) == ["a", "b"]
    assert dict(values.items()) == {"a": 1, "b": 2} and "a" in values and values.get("c") is None
