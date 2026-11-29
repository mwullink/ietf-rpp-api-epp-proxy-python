from typing import Protocol

from core.result.error_response import ErrorResponse
from core.result.operation_response import OperationResponse
from extensions.release.core.model.release import Release


class ReleaseGateway(Protocol):
    """The sponsor returns a domain name to the server, which administers it until another client takes it over."""

    def create(self, name: str, release: Release, client_transaction_id=None) -> OperationResponse[None] | ErrorResponse: ...
