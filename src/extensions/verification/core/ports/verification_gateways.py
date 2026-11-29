from dataclasses import dataclass

from extensions.verification.core.extension_id import EXTENSION_ID
from extensions.verification.core.ports.verification_process_gateway import VerificationProcessGateway

__all__ = ["EXTENSION_ID", "VerificationGateways"]


@dataclass(frozen=True)
class VerificationGateways:
    """What a backend that holds the verification extension gives for it (`RegistryBackend.extension(EXTENSION_ID)`)."""
    verification_processes: VerificationProcessGateway
