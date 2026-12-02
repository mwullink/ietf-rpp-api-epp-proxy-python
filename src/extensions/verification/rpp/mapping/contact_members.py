"""The verification information of a contact: the member the verification extension adds to it (`verifications`,
docs/extensions/verification-extension.md). The model holds it as the `ContactVerifications` of the extension's entry of `Contact.extensions`."""
from extensions.verification.core.model.contact_verifications import ContactVerifications
from extensions.verification.core.extension_id import EXTENSION_ID
from extensions.verification.rpp.mapping import verification_information

MEMBER = "verifications"


class ContactVerificationMembers:
    """The mapper of the verification extension for the members of a contact (`CONTACT_MEMBERS`)."""
    extension_id = EXTENSION_ID
    members = (MEMBER,)
    array_members = (MEMBER,)

    def to_model(self, present: dict) -> ContactVerifications:
        """The records a request states; a request without the member states none, which removes the stored ones."""
        return ContactVerifications(blocks=[verification_information.rpp_to_model(entry) for entry in present.get(MEMBER) or []])

    def to_rpp(self, held: ContactVerifications | None) -> dict:
        """The records a contact has (none: no member)."""
        if not isinstance(held, ContactVerifications) or not held.blocks:
            return {}
        return {MEMBER: [verification_information.model_to_dto(record).to_rpp() for record in held.blocks]}
