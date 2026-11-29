from extensions.release.core.ports.release_gateways import ReleaseGateways
from registry_adapter.rri.extensions.release.rri_release_gateway import RriReleaseGateway
from registry_adapter.rri.session.rri_client import RriClient


def gateways(client: RriClient, parts=()) -> ReleaseGateways:
    """The gateways of the release extension over one RRI session (`RriBackend.extension`)."""
    return ReleaseGateways(releases=RriReleaseGateway(client, parts))
