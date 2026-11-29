"""The Verification Information Object of the verification extension (docs/extensions/verification-extension.md), model ↔ RPP, for a contact's
`verifications` and the holders of a verification process."""
import re

from extensions.verification.core.model.verification_information import VerificationInformation
from extensions.verification.rpp.dto.rpp_verification_information import RPPVerificationInformation
from rpp.mapping.shared.common import parse_rpp


LOWER = re.compile("[tz]")


def instant(text: str) -> str:
    """The date of a record as RFC 3339 with `T` and `Z` in upper case (a lower case one is valid, and Python does not read it).
    The date is passed on as stated: a backend that cannot state some instants refuses them itself."""
    return LOWER.sub(lambda match: match.group().upper(), text)


def rpp_to_model(rpp: dict) -> VerificationInformation:
    """A record of a request, whose schema the caller has validated."""
    record = parse_rpp(RPPVerificationInformation, rpp)
    return VerificationInformation(claims=list(record.claims), result=record.result, reference=record.reference,
                                   date=instant(record.date) if record.date is not None else None, evidence=record.evidence, method=record.method,
                                   trust_framework=record.trustFramework)


def model_to_dto(record: VerificationInformation) -> RPPVerificationInformation:
    return RPPVerificationInformation(claims=list(record.claims), result=record.result, reference=record.reference,
                                      date=record.date, evidence=record.evidence, method=record.method,
                                      trustFramework=record.trust_framework)
