"""The `registryCode` and `registryReason` the SIDN EPP extension adds to the error object (docs/extensions/sidn-epp-extension.md)."""
import json
from types import SimpleNamespace

import pytest
from connexion import ProblemException

from extensions.sidn_epp.core.extension_id import EXTENSION_ID
from registry_adapter.epp.commands.shared.epp_core import get_epp_error_response
from registry_adapter.epp.extension_part import load_extension_parts
from registry_adapter.epp.extensions import PARTS
from rpp.http.preset_middleware import SELECTED_PRESET, SIGNALLING
from rpp.http.problem import handle_rpp_error, raise_registry_error

load_extension_parts(PARTS)

FURY = "urn:ietf:params:xml:ns:fury-2.1"


def reply(ext_value: str = "", code: str = "2306") -> str:
    return (
        '<epp xmlns="urn:ietf:params:xml:ns:epp-1.0">'
        f'<response><result code="{code}"><msg>Parameter value policy error</msg>{ext_value}</result>'
        '<trID><clTRID>cl-1</clTRID><svTRID>sv-1</svTRID></trID></response></epp>'
    )


def ext_value(cira: str | None, reason: str | None = "Domain name is reserved") -> str:
    code = f'<fury:ciraCode xmlns:fury="{FURY}">{cira}</fury:ciraCode>' if cira is not None else ""
    return f"<extValue><value>{code}</value>{f'<reason>{reason}</reason>' if reason else ''}</extValue>"


def rendered(response, active: tuple[str, ...]) -> dict:
    exc = _raise(response)
    selected = SimpleNamespace(request=SimpleNamespace(extension_ids=active))
    request = SimpleNamespace(
        context={SELECTED_PRESET: selected, SIGNALLING: SimpleNamespace(problem_headers=lambda _, headers: headers)},
        headers={},
    )
    body = handle_rpp_error(request, exc).body
    return json.loads(body)["errors"][0]


def _raise(response) -> ProblemException:
    with pytest.raises(ProblemException) as caught:
        raise_registry_error(response)
    return caught.value


def test_the_cira_code_and_reason_are_read_from_the_ext_value():
    response = get_epp_error_response(reply(ext_value("8001")), "cl-1")

    assert response.extension_data == {EXTENSION_ID: {"registryCode": 8001, "registryReason": "Domain name is reserved"}}


def test_the_error_object_has_the_members_and_keeps_its_own_reason_when_the_extension_is_active():
    error = rendered(get_epp_error_response(reply(ext_value("8001")), "cl-1"), (EXTENSION_ID,))

    assert error["registryCode"] == 8001 and error["registryReason"] == "Domain name is reserved"
    assert error["reason"] == "Parameter value policy error"


def test_the_error_object_has_no_members_when_the_extension_is_not_active():
    error = rendered(get_epp_error_response(reply(ext_value("8001")), "cl-1"), ())

    assert "registryCode" not in error and "registryReason" not in error


def test_a_reply_without_ext_value_adds_nothing():
    response = get_epp_error_response(reply(), "cl-1")

    assert response.extension_data == {}
    assert "registryCode" not in rendered(response, (EXTENSION_ID,))


@pytest.mark.parametrize("value", [ext_value(None), ext_value("abc")])
def test_an_ext_value_without_a_numeric_cira_code_adds_nothing(value):
    assert get_epp_error_response(reply(value), "cl-1").extension_data == {}


def test_the_reason_is_left_out_when_the_ext_value_has_none():
    response = get_epp_error_response(reply(ext_value("8001", reason=None)), "cl-1")

    assert response.extension_data == {EXTENSION_ID: {"registryCode": 8001}}


def test_only_the_first_ext_value_is_read():
    response = get_epp_error_response(reply(ext_value("8001") + ext_value("8002", "other")), "cl-1")

    assert response.extension_data[EXTENSION_ID]["registryCode"] == 8001
