from core.result.error_response import ErrorResponse
from core.result.result_code import ResultCode
from registry_adapter.epp.epp_extensions.epp_extension import EppExtension


def missing_extension(epp_client, extension: EppExtension, feature: str, data, client_transaction_id) -> ErrorResponse | None:
    """The error for data that needs an EPP extension the server does not offer, or None. `epp_client` answers
    `supports_extension(uri)` from the server's greeting."""
    if not data or epp_client.supports_extension(extension.uri):
        return None
    return ErrorResponse(
        code=ResultCode.UNIMPLEMENTED_EXTENSION,
        msg=f"{feature} needs {extension.uri}, which the EPP server does not offer",
        server_transaction_id=None,
        client_transaction_id=client_transaction_id,
    )
