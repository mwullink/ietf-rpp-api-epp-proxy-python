"""The notification of the registry (QUEUE-READ) that the release extension has a message type for: `domainTransit`, as the event of
the extension's core (docs/extensions/release-extension.md). The domain is referred to by its A-label (`msg:ace`)."""
from core.model.message.extension_event import ExtensionEvent
from extensions.release.core.extension_id import EXTENSION_ID
from extensions.release.core.model.release_message_event import ReleaseMessageEvent
from registry_adapter.rri.extensions.messages.references import domain_reference, registry_notices
from registry_adapter.rri.message_type import RriMessageType
from registry_adapter.rri.xml.generated.message_5_0 import Message, MsgTypeType


def _released(message: Message):
    element = message.domain_transit
    return ExtensionEvent(extension_id=EXTENSION_ID, event=ReleaseMessageEvent(
        object=domain_reference(element.domain), notices=registry_notices(element.message)))


MESSAGE_TYPES = (
    RriMessageType(msg_type=MsgTypeType.DOMAIN_TRANSIT, identifier="domainReleaseMessage", translate=_released),
)
