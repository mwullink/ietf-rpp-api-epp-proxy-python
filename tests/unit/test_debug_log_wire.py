"""#294: the debug log of a request end to end, as main composes the app: an RRI backend over a real TCP client, the
logging main configures, and `RPP-Debug: wire`. The response carries the exchange with the registry, its secrets
redacted, only where the configuration switches the debug log on."""
import base64
import dataclasses
import gzip

import http_sfv
import pytest
from starlette.testclient import TestClient

from main import compose
from settings.load_settings import load_settings
from settings.logging_settings import LoggingSettings
from settings.rri_settings import RriSettings
from tests.helper.fake_rri_client import reply
from tests.helper.scripted_server import ScriptedServer
from tests.helper.test_environment import REPOSITORY
from tests.unit.test_rri_adapter import DOMAIN_INFO, NAME

PASSWORD = "Login-S3cret"
AUTHORIZATION = "Basic " + base64.b64encode(f"DENIC-1000022-RRI:{PASSWORD}".encode()).decode()


def app_over(port, enabled):
    settings = load_settings(str(REPOSITORY / "config/environments/rri-local.yaml"))
    settings = dataclasses.replace(
        settings, rri=RriSettings(rpp_rri_host="127.0.0.1", rpp_rri_port=port, rpp_rri_use_tls=False),
        logging=LoggingSettings(rpp_debug_log_enabled=enabled))
    return compose(settings)


def lines_of(value: str) -> list[str]:
    item = http_sfv.Item()
    item.parse(value.encode("ascii"))
    return gzip.decompress(item.value).decode("utf-8").split("\n")


def read(enabled, headers):
    with ScriptedServer([reply(), DOMAIN_INFO], length_includes_header=False) as server:  # RRI's framing
        composition = app_over(server.port, enabled)
        response = TestClient(composition.app).get(f"/domainNames/{NAME}", headers={"Authorization": AUTHORIZATION, "RPP-Cltrid": "cl-1", **headers})
        composition.sessions.close()
    return response


def test_the_response_carries_the_exchange_with_the_registry_without_the_password():
    response = read(True, {"RPP-Debug": "wire"})

    assert response.status_code == 200, response.text
    text = "\n".join(lines_of(response.headers["RPP-Debug-Log"]))
    assert "Sent message: " in text and "<user>DENIC-1000022-RRI</user>" in text and "<password>***</password>" in text
    assert f"<domain:handle>{NAME}</domain:handle>" in text and "Received message: " in text
    assert PASSWORD not in text


def test_the_header_is_exposed_to_a_browser_client_of_another_origin():
    response = read(True, {"RPP-Debug": "wire", "Origin": "https://client.example"})

    assert "RPP-Debug-Log" in response.headers["Access-Control-Expose-Headers"]


@pytest.mark.parametrize("enabled, headers", [(False, {"RPP-Debug": "wire"}), (True, {})],
                         ids=["switched off", "not asked for"])
def test_no_debug_log_unless_switched_on_and_asked_for(enabled, headers):
    response = read(enabled, headers)

    assert response.status_code == 200 and "RPP-Debug-Log" not in response.headers
