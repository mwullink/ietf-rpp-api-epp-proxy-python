import importlib
from dataclasses import dataclass, field
from typing import Callable, Mapping, Sequence

from registry_adapter.rri.message_type import RriMessageType
from registry_adapter.rri.session.rri_client import RriClient


@dataclass(frozen=True)
class RriExtensionPart:
    """The RRI part of an extension: the gateways it gives a session, and the notifications of the registry it has message types
    for. The module of an extension (`registry_adapter.rri.extensions.<name>`) may have `gateways(client, parts)` (an extension of
    message types only has none; `parts` are the parts of every extension of the backend, for the hooks of other extensions),
    `MESSAGE_TYPES`, and `MEMBERS`: the hooks by which it takes part in the commands of another extension or of the base objects, by
    target (`hooks(parts, target)` finds those of a target; each target's owner states what a hook is):
    - `contact`: `read(InfoData)` gives the extension's typed object of a contact INFO, `fields(object)` the fields of CREATE and UPDATE
      that state it;
    - `organisation`: a callable that gives the extension's typed object of a regacc INFO;
    - `releaseProcess.create`: `fields(object)` gives the fields of TRANSIT that the extension's typed object states."""
    extension_id: str
    gateways: Callable[[RriClient, Sequence["RriExtensionPart"]], object] | None = None
    message_types: tuple[RriMessageType, ...] = ()
    members: Mapping[str, object] = field(default_factory=dict)


def hooks(parts, target: str) -> dict[str, object]:
    """The hooks the extension parts have for a target (`MEMBERS`), by extension id."""
    return {part.extension_id: part.members[target] for part in parts if target in part.members}


def load_extension_parts(modules: dict[str, str], needing_gateways=frozenset()) -> list[RriExtensionPart]:
    """Imports the module of each registered extension that the RRI backend holds (by extension id). An extension that has
    objects, processes or handlers (`needing_gateways`) must have `gateways(client, parts)`, and one without them is an error."""
    parts = []
    for extension_id, path in modules.items():
        try:
            module = importlib.import_module(path)
            parts.append(RriExtensionPart(extension_id=extension_id, gateways=getattr(module, "gateways", None),
                                          message_types=tuple(getattr(module, "MESSAGE_TYPES", ())),
                                          members=dict(getattr(module, "MEMBERS", {}))))
            if extension_id in needing_gateways and parts[-1].gateways is None:
                raise ValueError(f"The RRI part {path!r} of the extension {extension_id} has no gateways(client, parts), which an extension "
                                 f"with objects, processes or handlers needs")
        except (ImportError, AttributeError) as e:
            raise ValueError(f"The RRI part {path!r} of the extension {extension_id} cannot be loaded: {e}") from e
    return parts
