"""The members an extension adds to a host (`HOST_MEMBERS`, #286): the same mechanism as for every other object, through create,
read, full and partial update. A test extension that adds a member `tag` to a host stands for one."""
from dataclasses import dataclass

import pytest

from core.model.host.host import Host
from core.model.shared.extension_values import ExtensionValues
from rpp.mapping.host import host_patch, host_replacement, hosts
from rpp.mapping.host.host_members import HOST_MEMBERS
from rpp.schema.extensions import EXTENSIONS, register_extension

# the tests map without an app, so a validator is built on first use (tests/conftest.py)
pytestmark = pytest.mark.lazy_schemas

EXTENSION_ID = "org.example.test.host-tag"

TAG = {"type": "object", "properties": {"tag": {"type": "string", "minLength": 1}}}

SCHEMA = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "$id": "https://example.org/test/host-tag-extension.schema.json",
    "rpp:extension": {"name": "Host tag (test)", "id": EXTENSION_ID, "version": "1.0", "objects": []},
    "rpp:extends": {f"#/$defs/host.{kind}": f"#/$defs/ext.tag.host.{kind}" for kind in ("create", "read", "update")},
    "$defs": {f"ext.tag.host.{kind}": TAG for kind in ("create", "read", "update")},
}


@dataclass(frozen=True)
class Tag:
    value: str | None = None


class TagMapper:
    extension_id = EXTENSION_ID
    members = ("tag",)

    def to_model(self, present: dict) -> Tag:
        return Tag(present.get("tag"))

    def to_rpp(self, held: Tag | None) -> dict:
        return {"tag": held.value} if held is not None and held.value is not None else {}


@pytest.fixture(autouse=True, scope="module")
def tag_extension():
    """The test extension, registered for these tests only (the mapper stays, unused by any preset without the extension)."""
    register_extension(SCHEMA)
    HOST_MEMBERS.add(TagMapper())
    yield
    EXTENSIONS.pop(EXTENSION_ID, None)

OFFERED = (EXTENSION_ID,)

NAME = "ns1.example.example"

NS = {"@type": "dnsRecord", "name": "@", "type": "ns", "rdata": {"nsdname": f"{NAME}."}}

HOST = {"@type": "host", "hostName": NAME, "dns": {"@type": "dnsData", "records": [NS]}}


def test_a_create_holds_the_value_of_the_extension():
    host = hosts.rpp_to_model({**HOST, "tag": "blue"}, OFFERED)

    assert host.extensions == {EXTENSION_ID: Tag("blue")}


def test_without_the_extension_the_member_is_undeclared():
    with pytest.raises(ValueError):
        hosts.rpp_to_model({**HOST, "tag": "blue"})


def test_a_read_shows_the_member_under_the_extension_only():
    host = Host(name=NAME, clID="ClientX", status=["ok"], extensions=ExtensionValues({EXTENSION_ID: Tag("blue")}))

    assert hosts.model_to_rpp(host, OFFERED)["tag"] == "blue"
    assert "tag" not in hosts.model_to_rpp(host)


def test_a_full_update_restates_the_member():
    assert host_replacement.rpp_to_model(NAME, {**HOST, "tag": "red"}, OFFERED).extensions == {EXTENSION_ID: Tag("red")}
    assert host_replacement.rpp_to_model(NAME, HOST, OFFERED).extensions == {EXTENSION_ID: Tag(None)}
    assert host_replacement.rpp_to_model(NAME, HOST).extensions == {}


def test_a_patch_of_the_member_reads_the_host_and_sets_it():
    operation = {"op": "replace", "path": "/tag", "value": "green"}
    current = hosts.model_to_rpp(Host(name=NAME, clID="ClientX", status=["ok"], extensions=ExtensionValues({EXTENSION_ID: Tag("blue")})), OFFERED)

    assert host_patch.rpp_to_model(NAME, [operation], OFFERED) is None
    wanted = host_patch.rpp_to_model_with_current(NAME, [operation], current, OFFERED)

    assert wanted.extensions == {EXTENSION_ID: Tag("green")}


def test_a_patch_of_the_member_without_the_extension_is_refused():
    with pytest.raises(ValueError, match="/tag"):
        host_patch.rpp_to_model(NAME, [{"op": "remove", "path": "/tag"}])
