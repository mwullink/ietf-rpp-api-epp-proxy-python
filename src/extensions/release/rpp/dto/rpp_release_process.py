from dataclasses import dataclass

from dataclasses_json import dataclass_json, Undefined

from rpp.dto.rpp_object import RPPObject, type_field


@dataclass_json(undefined=Undefined.RAISE)
@dataclass(kw_only=True)
class RPPReleaseProcess(RPPObject):
    """The Release Process Object of the release extension (docs/extensions/release-extension.md): it has no data element of
    its own, the members of other extensions are the mappers' (`RELEASE_PROCESS_MEMBERS`)."""
    at_type: str = type_field("releaseProcess")
