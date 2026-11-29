from dataclasses import dataclass

from extensions.release.core.extension_id import EXTENSION_ID
from extensions.release.core.ports.release_gateway import ReleaseGateway

__all__ = ["EXTENSION_ID", "ReleaseGateways"]


@dataclass(frozen=True)
class ReleaseGateways:
    """What a backend that holds the release extension gives for it (`RegistryBackend.extension(EXTENSION_ID)`)."""
    releases: ReleaseGateway
