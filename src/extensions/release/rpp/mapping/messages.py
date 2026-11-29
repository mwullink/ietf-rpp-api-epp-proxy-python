"""The message type of the release extension (docs/extensions/release-extension.md): the event of its core as the `data` of a
message, for the definition `rpp:messages` of its schema maps."""
from extensions.messages.rpp.mapping.components import notice, subject
from extensions.release.core.extension_id import EXTENSION_ID
from extensions.release.core.model.release_message_event import ReleaseMessageEvent


class ReleaseMessageMapper:
    """Maps the event of the release extension to the data of its message type."""
    extension_id = EXTENSION_ID

    def to_rpp(self, event) -> dict:
        if not isinstance(event, ReleaseMessageEvent):
            raise ValueError(f"No message type of the release extension for {type(event).__name__}")
        return {"@type": "domainReleaseMessage", **subject(event.object), "notices": [notice(n) for n in event.notices]}
