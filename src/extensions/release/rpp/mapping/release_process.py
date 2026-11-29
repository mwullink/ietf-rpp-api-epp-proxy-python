"""The Release Process Object of the release extension (docs/extensions/release-extension.md): a sponsor returns a domain name to the
server. The members other extensions add are mapped by `RELEASE_PROCESS_MEMBERS`."""
from core.model.shared.extension_values import ExtensionValues
from extensions.release.core.model.release import Release
from extensions.release.rpp.dto.rpp_release_process import RPPReleaseProcess
from extensions.release.rpp.mapping.release_process_members import CREATE, READ, RELEASE_PROCESS_MEMBERS
from rpp.mapping.shared.common import parse_rpp
from rpp.schema.validator import validate_request_schema, validate_schema


def rpp_to_release(rpp: dict, extensions: tuple[str, ...] = ()) -> Release:
    """Validates a create request and returns its release."""
    validate_request_schema("releaseProcess.create", rpp, extensions)
    own, held = RELEASE_PROCESS_MEMBERS.split(rpp, CREATE, extensions)
    parse_rpp(RPPReleaseProcess, own)
    return Release(extensions=ExtensionValues(held))


def model_to_rpp(release: Release, extensions: tuple[str, ...] = ()) -> dict:
    """The response of a create: the members of the extensions with what applied."""
    process_dict = {**RPPReleaseProcess().to_rpp(), **RELEASE_PROCESS_MEMBERS.to_rpp(release, READ, extensions)}
    validate_schema("releaseProcess.read", process_dict, extensions)
    return process_dict
