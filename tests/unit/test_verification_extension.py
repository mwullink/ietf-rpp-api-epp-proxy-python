"""The verification extension (docs/extensions/verification-extension.md) with and without the rri extension, which only requires
it: its schema in the package, its members of a contact, its message types and its place in the RRI composition."""
import json
from pathlib import Path

import pytest

from extensions.verification.core.extension_id import EXTENSION_ID
from rpp.mapping.contact import contacts
from rpp.mapping.message.messages import model_to_rpp
from rpp.schema.extensions import EXTENSIONS
from tests.unit.test_rri_messages import backend, queue

pytestmark = pytest.mark.lazy_schemas

ROOT = Path(__file__).parents[2]

MESSAGES = "io.github.pawel-kow.rpp.messages"
RELEASE = "io.github.pawel-kow.rpp.release"      # the rri extension extends its Process Object
RRI = "de.denic.rpp.rri"

WITH = (RRI, MESSAGES, RELEASE, EXTENSION_ID)
WITHOUT = (RRI, MESSAGES, RELEASE)

BLOCK = {"@type": "verificationInformation", "claims": ["name"], "result": "success", "reference": "R1",
         "date": "2023-11-11T15:36:21Z", "evidence": "idcard", "method": "auth", "trustFramework": "de_denic"}


def test_the_schema_in_the_package_is_the_one_of_the_specification():
    copy = ROOT / "src" / "extensions" / "verification" / "rpp" / "schema" / "verification-extension.schema.json"
    spec = ROOT / ".spec" / "verification-extension.schema.json"

    assert json.loads(copy.read_text(encoding="utf-8")) == json.loads(spec.read_text(encoding="utf-8"))
    assert EXTENSIONS[EXTENSION_ID].version == "0.1.0"


def test_a_contact_takes_verifications_with_the_extension_and_refuses_them_without_it():
    rpp = {"@type": "contact", "id": "DENIC-1-X", "contactInfo": {"@type": "Card", "version": "2.0", "name": {"full": "Erika"}},
           "verifications": [BLOCK]}

    contact = contacts.rpp_to_model(rpp, WITH)

    assert EXTENSION_ID in contact.extensions and contact.extensions[EXTENSION_ID].blocks[0].evidence == "idcard"
    with pytest.raises(ValueError, match="Undeclared property"):
        contacts.rpp_to_model(rpp, WITHOUT)


@pytest.mark.parametrize("notification, message_type", [("domainStatusUpdate", "domainStatusMessage"),
                                                         ("contactVerificationRequired", "contactVerificationMessage")])
def test_a_notification_of_the_extension_is_its_message_type_and_a_service_notice_under_a_preset_without_it(notification, message_type):
    gateway, _ = backend(queue(notification))
    message = gateway.messages.poll().payload.message

    assert message.event.extension_id == EXTENSION_ID
    assert model_to_rpp(message, backend_name="RRI", extensions=WITH)["data"]["@type"] == message_type
    assert model_to_rpp(message, backend_name="RRI", extensions=WITHOUT)["data"]["@type"] == "serviceNoticeMessage"


def test_the_generic_mapping_passes_a_valid_date_on_and_leaves_the_instants_a_backend_cannot_state_to_it():
    from extensions.verification.rpp.mapping import verification_information

    record = verification_information.rpp_to_model({**BLOCK, "date": "9999-12-31T23:30:00z"})

    assert record.date == "9999-12-31T23:30:00Z"
