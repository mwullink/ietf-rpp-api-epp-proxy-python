from extensions.verification.core.ports.verification_gateways import VerificationGateways
from registry_adapter.rri.extensions.verification.rri_verification_process_gateway import RriVerificationProcessGateway
from registry_adapter.rri.session.rri_client import RriClient


def gateways(client: RriClient, parts=()) -> VerificationGateways:
    """The gateways of the verification extension over one RRI session (`RriBackend.extension`)."""
    return VerificationGateways(verification_processes=RriVerificationProcessGateway(client))
