"""The message types of the authinfo extension (docs/extensions/authinfo-extension.md): the event of its core as the `data` of a
message, for the definitions `rpp:messages` of its schema maps."""
from extensions.authinfo.core.extension_id import EXTENSION_ID
from extensions.authinfo.core.model.auth_info_message_event import AuthInfoMessageEvent
from extensions.authinfo.core.model.auth_info_message_kind import AuthInfoMessageKind
from extensions.messages.rpp.mapping.components import notice, subject


class AuthInfoMessageMapper:
    """Maps the event of the authinfo extension to the data of its message types."""
    extension_id = EXTENSION_ID

    def to_rpp(self, event) -> dict:
        if not isinstance(event, AuthInfoMessageEvent):
            raise ValueError(f"No message type of the authinfo extension for {type(event).__name__}")
        members = subject(event.object)
        if event.kind is AuthInfoMessageKind.EXPIRED:
            members["expiryDate"] = event.expiry_date
        elif event.kind is AuthInfoMessageKind.WITHDRAWN:
            members["notices"] = [notice(n) for n in event.notices]
        return {"@type": event.kind.value, **members}
