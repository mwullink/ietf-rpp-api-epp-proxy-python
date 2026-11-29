"""The message types of the verification extension (docs/extensions/verification-extension.md, Message Types): the events of its core
as the `data` of a message, for the definitions `rpp:messages` of its schema maps."""
from extensions.messages.rpp.mapping.components import notice, reference, subject
from extensions.verification.core.extension_id import EXTENSION_ID
from extensions.verification.core.model.contact_verification_message_event import ContactVerificationMessageEvent
from extensions.verification.core.model.domain_status_message_event import DomainStatusMessageEvent


def _domain_status(event: DomainStatusMessageEvent) -> dict:
    rpp = {**subject(event.object), "status": [{"@type": "domainStatus", "label": label} for label in event.status],
           "holders": [reference(r) for r in event.holders]}
    if event.hold_deadline:
        rpp["holdDeadline"] = event.hold_deadline
    if event.deletion_deadline:
        rpp["deletionDeadline"] = event.deletion_deadline
    if event.notices:
        rpp["notices"] = [notice(n) for n in event.notices]
    return rpp


def _contact_verification(event: ContactVerificationMessageEvent) -> dict:
    rpp = {**subject(event.object), "claims": list(event.claims), "referencedDomains": event.referenced_domains,
           "earliestDeletion": reference(event.earliest_deletion), "notices": [notice(n) for n in event.notices]}
    if event.earliest_hold is not None:
        rpp["earliestHold"] = reference(event.earliest_hold)
    return rpp


class VerificationMessageMapper:
    """Maps the events of the verification extension to the data of its message types."""
    extension_id = EXTENSION_ID

    def to_rpp(self, event) -> dict:
        if isinstance(event, DomainStatusMessageEvent):
            return {"@type": "domainStatusMessage", **_domain_status(event)}
        if isinstance(event, ContactVerificationMessageEvent):
            return {"@type": "contactVerificationMessage", **_contact_verification(event)}
        raise ValueError(f"No message type of the verification extension for {type(event).__name__}")
