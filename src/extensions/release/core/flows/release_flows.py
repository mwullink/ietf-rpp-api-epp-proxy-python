from core.flows.mutation_result import MutationResult
from core.ports.registry_backend import RegistryBackend
from core.result.error_response import ErrorResponse
from extensions.release.core.model.release import Release
from extensions.release.core.ports.release_gateways import EXTENSION_ID, ReleaseGateways


def create_release(backend: RegistryBackend, name: str, release: Release,
                   client_transaction_id) -> MutationResult[Release] | ErrorResponse:
    """Releases the domain name to the server. The result holds the release that applied."""
    gateways: ReleaseGateways = backend.extension(EXTENSION_ID)
    released = gateways.releases.create(name, release, client_transaction_id=client_transaction_id)
    if isinstance(released, ErrorResponse):
        return released
    return MutationResult(mutation=released, stored=release)
