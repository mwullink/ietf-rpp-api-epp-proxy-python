"""The worked example of docs/dev/writing-an-extension.md end to end: the test extension `org.example.colour`
(`tests/helper/colour/`) named in `rpp_extensions`, its EPP part listed in the backend's `PARTS`, and the app composed by
`main.compose` as a deployment composes it, with a fake EPP server behind the session. A domain name takes its member
`colour` through create, read and full update, under the preset that offers the extension only."""
import base64
import dataclasses

import pytest

import main
import registry_adapter.epp.extensions as epp_extensions
from settings.load_settings import load_settings
from tests.helper.colour.core.extension_id import EXTENSION_ID
from tests.helper.colour.epp_part import COLOUR
from tests.helper.colour.register_colour import PRESET
from tests.helper.fake_epp_client import FakeEppClient
from tests.helper.test_environment import REPOSITORY

NAME = "foo.example"
DOMAIN_NS = 'xmlns:domain="urn:ietf:params:xml:ns:domain-1.0"'

HEADERS = {
    "Authorization": "Basic " + base64.b64encode(b"user:pw").decode(),
    "Accept": "application/rpp+json",
    "Content-Type": "application/rpp+json",
    "RPP-Cltrid": "cl-1",
}

UNDER_THE_PRESET = {**HEADERS, "RPP-Preset": f"preset={PRESET['id']};version=1.0"}


def epp_reply(code, res_data="", extension=""):
    return ('<epp xmlns="urn:ietf:params:xml:ns:epp-1.0"><response>'
            f'<result code="{code}"><msg>Message</msg></result>{res_data}{extension}'
            '<trID><clTRID>cl-1</clTRID><svTRID>sv-1</svTRID></trID></response></epp>')


def info(colour=None):
    extension = (f'<extension><colour:infData xmlns:colour="{COLOUR.uri}"><colour:value>{colour}</colour:value>'
                 '</colour:infData></extension>') if colour else ""
    return (True, "1000", epp_reply(1000, (
        f'<resData><domain:infData {DOMAIN_NS}><domain:name>FOO.EXAMPLE</domain:name><domain:roid>D1</domain:roid>'
        '<domain:status s="ok"/><domain:clID>user</domain:clID><domain:crID>user</domain:crID>'
        '<domain:crDate>2026-11-04T10:00:00.0Z</domain:crDate></domain:infData></resData>'), extension))


CREATED = (True, "1000", epp_reply(1000, (
    f'<resData><domain:creData {DOMAIN_NS}><domain:name>FOO.EXAMPLE</domain:name>'
    '<domain:crDate>2026-11-04T10:00:00.0Z</domain:crDate></domain:creData></resData>')))
DONE = (True, "1000", epp_reply(1000))


class Server:
    """The EPP clients the composed app opens, each answering with the replies given, and the commands they were sent."""

    def __init__(self):
        self.replies, self.clients = [], []

    def client(self, transport, username, password, login_extensions):
        client = FakeEppClient(username, password, extensions=(COLOUR.uri,))
        client.replies = self.replies           # shared, so that a test adds replies to the session already open
        client.login_extensions = login_extensions
        self.clients.append(client)
        return client

    def sent(self):
        return [message for client in self.clients for message in client.sent]


@pytest.fixture
def server(monkeypatch):
    """The app of the EPP environment with the extension: `rpp_extensions` names it, the backend's `PARTS` its EPP part,
    and the server offers its preset. `main.compose` builds it; only the EPP connection is a fake."""
    monkeypatch.setitem(epp_extensions.PARTS, EXTENSION_ID, "tests.helper.colour.epp_part")
    fake = Server()
    monkeypatch.setattr(main, "EPPClient", fake.client)
    settings = load_settings(str(REPOSITORY / "config/environments/epp-docker.yaml"))
    generic, *own = settings.profile_layers
    own = [{**layer, "presets": [*layer["presets"], "colour"]} if "presets" in layer else layer for layer in own]
    composition = main.compose(dataclasses.replace(settings, extensions=("tests.helper.colour",),
                                                   profile_layers=(generic, *own)))
    fake.http = composition.rpp_app.test_client()
    yield fake
    composition.sessions.close()


def test_the_login_names_the_epp_extension_of_the_part(server):
    server.replies.append(info())

    server.http.get(f"/domainNames/{NAME}", headers=UNDER_THE_PRESET)

    assert COLOUR.uri in server.clients[0].login_extensions


def test_a_create_states_the_colour_in_the_extension_of_the_command(server):
    server.replies.extend([CREATED, info("blue")])

    response = server.http.post("/domainNames", json={"@type": "domainName", "name": NAME, "colour": "blue"},
                                headers=UNDER_THE_PRESET)

    assert response.status_code == 201, response.json()
    assert "<colour:set><colour:value>blue</colour:value></colour:set>" in server.sent()[0]


def test_a_read_shows_the_colour_under_the_preset_of_the_extension_only(server):
    server.replies.extend([info("blue"), info("blue")])

    assert server.http.get(f"/domainNames/{NAME}", headers=UNDER_THE_PRESET).json()["colour"] == "blue"
    assert "colour" not in server.http.get(f"/domainNames/{NAME}", headers=HEADERS).json()


def test_without_the_preset_the_member_is_undeclared(server):
    response = server.http.post("/domainNames", json={"@type": "domainName", "name": NAME, "colour": "blue"},
                                headers=HEADERS)

    assert response.status_code == 400
    assert server.sent() == []


def test_a_full_update_changes_the_colour(server):
    server.replies.extend([info("green"), DONE, info("blue")])

    response = server.http.put(f"/domainNames/{NAME}", json={"@type": "domainName", "colour": "blue"},
                               headers=UNDER_THE_PRESET)

    assert response.status_code == 200, response.json()
    update = server.sent()[1]
    assert "<colour:old>green</colour:old>" in update and "<colour:new>blue</colour:new>" in update


def test_a_full_update_that_repeats_the_read_sends_nothing(server):
    server.replies.append(info("blue"))

    response = server.http.put(f"/domainNames/{NAME}", json={"@type": "domainName", "colour": "blue"},
                               headers=UNDER_THE_PRESET)

    assert response.status_code == 200, response.json()
    assert len(server.sent()) == 1


def test_a_value_the_part_cannot_state_is_refused_before_anything_is_sent(server):
    response = server.http.post("/domainNames", json={"@type": "domainName", "name": NAME, "colour": "ultraviolet"},
                                headers=UNDER_THE_PRESET)

    assert response.status_code == 501
    assert server.sent() == []
