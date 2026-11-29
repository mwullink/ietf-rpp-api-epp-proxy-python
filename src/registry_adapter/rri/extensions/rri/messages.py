"""The notifications of the registry (QUEUE-READ) that the rri extension has a message type for (docs/rri/rri-extension.md, Mapping to
DENIC RRI): each `msgType` the extension reads, with the event of the extension's core the XML message becomes. The domain is
referred to by its A-label (`msg:ace`), a contact by its handle. Nothing but names, dates, codes and the notices' texts is
taken: the rest of a message can be personal data."""
from core.model.message.extension_event import ExtensionEvent
from extensions.rri.core.model.bulk_message_event import BulkMessageEvent
from extensions.rri.core.model.message_kind import RriMessageKind
from extensions.rri.core.ports.rri_gateways import EXTENSION_ID
from registry_adapter.rri.commands.shared.rri_time import utc_time
from registry_adapter.rri.extensions.messages.references import domain_reference
from registry_adapter.rri.message_type import RriMessageType
from registry_adapter.rri.xml.generated.message_5_0 import Message, MsgTypeType


def _expiry(message: Message, kind: RriMessageKind, element) -> BulkMessageEvent:
    return BulkMessageEvent(kind=kind, objects=tuple(domain_reference(domain, utc_time(domain.expire)) for domain in element.domain))


def _extension(kind: RriMessageKind, msg_type: MsgTypeType, translate) -> RriMessageType:
    return RriMessageType(msg_type=msg_type, identifier=kind.identifier,
                          translate=lambda message: ExtensionEvent(extension_id=EXTENSION_ID, event=translate(message)))


MESSAGE_TYPES = (
    _extension(RriMessageKind.EXPIRE_WARNING, MsgTypeType.EXPIRE_WARNING,
               lambda m: _expiry(m, RriMessageKind.EXPIRE_WARNING, m.expire_warning)),
    _extension(RriMessageKind.EXPIRE, MsgTypeType.EXPIRE, lambda m: _expiry(m, RriMessageKind.EXPIRE, m.expire)),
)
