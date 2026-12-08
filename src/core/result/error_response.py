from dataclasses import dataclass, field
from typing import Any, Optional

from core.result.operation_response import OperationResponse


@dataclass(kw_only=True)
class ErrorResponse(OperationResponse):
    """A refusal. `registry_code` is the backend's own code of the refusal where it has a finer one than `code`, which
    the detail of the answer names. `extension_data` holds the members an extension adds to the error object of the
    answer (`{extension id: {member: value}}`); they are rendered only when the extension is active for the request."""
    registry_code: Optional[str] = None
    extension_data: dict[str, dict[str, Any]] = field(default_factory=dict)
