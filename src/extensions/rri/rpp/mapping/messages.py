"""The message types of the rri extension (docs/rri/rri-extension.md, Message Types): the events of its core as the `data` of a
message, for the definitions `rpp:messages` of its schema maps."""
from extensions.messages.rpp.mapping.components import notice, reference, subject
from extensions.rri.core.model.bulk_message_event import BulkMessageEvent
from extensions.rri.core.ports.rri_gateways import EXTENSION_ID


def _bulk(event: BulkMessageEvent) -> dict:
    return {"objects": [reference(r) for r in event.objects]}


class RriMessageMapper:
    """Maps the events of the rri extension to the data of its message types."""
    extension_id = EXTENSION_ID

    def to_rpp(self, event) -> dict:
        if isinstance(event, BulkMessageEvent):
            members = _bulk(event)
        else:
            raise ValueError(f"No message type of the rri extension for {type(event).__name__}")
        return {"@type": event.kind.identifier, **members}
