"""#294: what the log shows of an RRI exchange over a real TCP client, through a handler with the proxy's redaction: the
exchange at DEBUG, its secrets redacted, and its other data, verification information too, as it is."""
import logging

import pytest

from core.model.contact.contacts import Contact, ContactType
from extensions.verification.core.extension_id import EXTENSION_ID
from extensions.verification.core.model.contact_verifications import ContactVerifications
from extensions.verification.core.model.verification_information import VerificationInformation
from registry_adapter.common.transport.tcp_client import TCPClient
from registry_adapter.rri.gateways.rri_backend import RriBackend
from registry_adapter.rri.session.rri_client import RriClient
from tests.helper.captured_log import CapturedLog
from tests.helper.fake_rri_client import reply
from tests.helper.logged import REDACTION
from tests.helper.profiles import RRI_PARTS, RRI_PROFILE
from tests.helper.scripted_server import ScriptedServer
from tests.unit.test_rri_adapter import DOMAIN_INFO, NAME, _transfer

PASSWORD = "Login-S3cret"
REFERENCE = "ABC123"


@pytest.fixture
def log():
    """The records of the transport at DEBUG, through the redaction of the proxy's handlers."""
    logger = logging.getLogger("registry_adapter.common.transport")
    handler = CapturedLog()
    handler.setLevel(logging.DEBUG)
    handler.addFilter(REDACTION)
    saved = logger.level
    logger.setLevel(logging.DEBUG)
    logger.addHandler(handler)
    try:
        yield handler
    finally:
        logger.removeHandler(handler)
        logger.setLevel(saved)


def backend_over(port):
    client = RriClient(TCPClient("127.0.0.1", port), "DENIC-1000022-RRI", PASSWORD)
    return RriBackend(client, RRI_PROFILE, extension_parts=RRI_PARTS), client


def test_the_login_is_logged_without_its_password(log):
    with ScriptedServer([reply(), DOMAIN_INFO]) as server:
        gateway, client = backend_over(server.port)
        gateway.domains.info(NAME)
        client.disconnect(send_logout=False)

    assert "<user>DENIC-1000022-RRI</user>" in log.text and NAME in log.text
    assert PASSWORD not in log.text


def test_the_auth_info_of_a_transfer_is_logged_redacted(log):
    with ScriptedServer([reply(), DOMAIN_INFO, reply()]) as server:
        gateway, client = backend_over(server.port)
        gateway.domains.transfer(_transfer())
        client.disconnect(send_logout=False)

    assert "<domain:chprov" in log.text and "Abc2345678" not in log.text


def test_verification_information_is_logged_as_it_is(log):
    record = VerificationInformation(claims=["name"], result="success", reference=REFERENCE,
                                     date="2023-11-11T15:36:21+02:00", evidence="idcard", method="auth",
                                     trust_framework="de_denic")
    contact = Contact(id="DENIC-1000022-HOLDER", type=ContactType.PERSON, name="Erika Mustermann",
                      email=["erika@example.com"], extensions={EXTENSION_ID: ContactVerifications(blocks=[record])})
    with ScriptedServer([reply(), reply()]) as server:
        gateway, client = backend_over(server.port)
        gateway.contacts.create(contact)
        client.disconnect(send_logout=False)

    assert REFERENCE in log.text and "Mustermann" in log.text
