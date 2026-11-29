"""The notifications of the registry (QUEUE-READ) that the verification extension has a message type for
(docs/extensions/verification-extension.md, Mapping to DENIC RRI): `domainStatusUpdate` and `contactVerificationRequired`, as the events
of the extension's core. The domain is referred to by its A-label (`msg:ace`), a contact by its handle. Nothing but names, dates,
codes and the notices' texts is taken: the rest of a message can be personal data."""
from core.model.message.extension_event import ExtensionEvent
from extensions.verification.core.extension_id import EXTENSION_ID
from extensions.verification.core.model.contact_verification_message_event import ContactVerificationMessageEvent
from extensions.verification.core.model.domain_status_message_event import DomainStatusMessageEvent
from registry_adapter.rri.commands.shared.rri_time import utc_time
from registry_adapter.rri.extensions.messages.references import contact_reference, domain_reference, registry_notices
from registry_adapter.rri.message_type import RriMessageType
from registry_adapter.rri.statuses import status_labels
from registry_adapter.rri.xml.generated.message_5_0 import Message, MsgTypeType


def _domain_status(message: Message):
    element = message.domain_status_update
    return DomainStatusMessageEvent(
        object=domain_reference(element.domain), status=tuple(status_labels(element.status)),
        holders=tuple(contact_reference(handle) for handle in element.holders.handle),
        hold_deadline=utc_time(element.verification_deadline_before_dedelegation)
        if element.verification_deadline_before_dedelegation else None,
        deletion_deadline=utc_time(element.verification_deadline_before_deletion)
        if element.verification_deadline_before_deletion else None,
        notices=registry_notices(element.message))


def _contact_verification(message: Message):
    element = message.contact_verification_required
    hold = element.earliest_domain_for_dedelegation
    deletion = element.earliest_domain_for_deletion
    return ContactVerificationMessageEvent(
        object=contact_reference(element.handle), claims=tuple(element.verification_claims.claim),
        referenced_domains=element.number_of_referenced_domains_total,
        earliest_hold=domain_reference(hold.domain, utc_time(hold.verification_deadline)) if hold else None,
        earliest_deletion=domain_reference(deletion.domain, utc_time(deletion.verification_deadline)),
        notices=registry_notices(element.message))


def _message_type(msg_type: MsgTypeType, identifier: str, translate) -> RriMessageType:
    return RriMessageType(msg_type=msg_type, identifier=identifier,
                          translate=lambda message: ExtensionEvent(extension_id=EXTENSION_ID, event=translate(message)))


MESSAGE_TYPES = (
    _message_type(MsgTypeType.DOMAIN_STATUS_UPDATE, "domainStatusMessage", _domain_status),
    _message_type(MsgTypeType.CONTACT_VERIFICATION_REQUIRED, "contactVerificationMessage", _contact_verification),
)
