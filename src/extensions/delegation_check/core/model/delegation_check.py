from dataclasses import dataclass
from typing import Optional

from core.model.domain.domains import Domain


@dataclass(kw_only=True)
class DelegationCheck:
    """What a domain name holds of its delegation check, as the backend's read of the domain shows it: the domain itself, whether its
    delegation failed, and the deadline at which the server deletes it. The domain is the data a repetition of the check states
    again (`DelegationCheckGateway.repeat`); its sponsor decides who may read or repeat the check."""
    domain: Domain
    failed: bool
    deletion_deadline: Optional[str] = None

    @property
    def sponsor_id(self) -> str:
        return self.domain.clID or ""
