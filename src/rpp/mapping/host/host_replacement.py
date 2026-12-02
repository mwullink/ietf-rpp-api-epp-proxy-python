from core.model.host.host_replacement import HostReplacement
from rpp.dto.rpp_host import RPPHost
from rpp.mapping.host.host_members import HOST_MEMBERS
from rpp.mapping.host.hosts import replacement_from_rpp, require_own_ns
from rpp.mapping.shared.common import parse_rpp
from rpp.schema.validator import validate_request_schema, validate_schema

UPDATE = "host.update"


def rpp_to_model(host_name: str, rpp: dict, extensions: tuple[str, ...] = ()) -> HostReplacement:
    """Converts a full update of the host `host_name` to the host it asks for. The members of the offered `extensions` are
    restated (one omitted is removed), those of the others are kept as stored."""
    validate_schema(UPDATE, rpp, extensions)
    HOST_MEMBERS.check(rpp, extensions)    # before step 2: an extension's refusal is not a broken profile constraint
    validate_request_schema(UPDATE, rpp, extensions)
    rest, held = HOST_MEMBERS.split(rpp, UPDATE, extensions, stated=HOST_MEMBERS.members(UPDATE, extensions))
    host_rpp = parse_rpp(RPPHost, rest)
    wanted = replacement_from_rpp(host_name, host_rpp, held)
    require_own_ns(host_rpp)
    return wanted
