from dataclasses import dataclass, field

from extensions.verification.core.model.verification_information import VerificationInformation


@dataclass(kw_only=True)
class ContactVerifications:
    """What the verification extension adds to a contact: its verification information (0 or more records, the maximum is the registry's). In a replacement an empty list
    is the removal of the records the contact holds."""
    blocks: list[VerificationInformation] = field(default_factory=list)
