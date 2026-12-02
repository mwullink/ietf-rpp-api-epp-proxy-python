from core.capabilities.unsupported_feature import UnsupportedFeature
from core.model.shared.extension_values import ExtensionValues
from core.result.error_response import ErrorResponse
from registry_adapter.epp.epp_extensions.missing_extension import missing_extension
from registry_adapter.epp.xml.generated.epp_1_0 import Epp


class MemberHooks:
    """The hooks (`MemberHook`) of the EPP parts for one object (`domainName`, `contact`, `host`), by extension id: what the
    gateway of the object calls to read the values of the extensions and to state them in its commands. Without a part that
    has a hook for the object, a read holds no value and a command has no element."""

    def __init__(self, parts, target: str):
        self._parts = {part.extension_id: part for part in parts if target in part.members}
        self._by_id = {extension_id: part.members[target] for extension_id, part in self._parts.items()}

    def read(self, epp: Epp) -> ExtensionValues:
        """The values of the extensions of an INFO's reply, of those whose hook reads."""
        return ExtensionValues({extension_id: hook.read(epp) for extension_id, hook in self._by_id.items()
                                if hasattr(hook, "read")})

    def create(self, epp_client, values, client_transaction_id) -> list | ErrorResponse:
        """The elements of a create that state the values (by extension id), or its refusal (`_elements`)."""
        return self._elements(epp_client, values, "create", client_transaction_id)

    def update(self, epp_client, changes, client_transaction_id) -> list | ErrorResponse:
        """The elements of an update that state the changes (`ExtensionChange` by extension id), or its refusal (`_elements`)."""
        return self._elements(epp_client, changes, "update", client_transaction_id)

    def _elements(self, epp_client, values, method: str, client_transaction_id) -> list | ErrorResponse:
        """The elements the hooks give (`method`) for the values of their extensions, or the refusal of the command before
        anything is sent: a value a hook cannot state (`UnsupportedFeature`), or elements of a part whose EPP extensions the
        server's greeting does not all offer (`UNIMPLEMENTED_EXTENSION`). A value that gives no element needs no extension."""
        elements = []
        for extension_id, hook in self._by_id.items():
            if extension_id not in values or not hasattr(hook, method):
                continue
            try:
                stated = getattr(hook, method)(values[extension_id])
            except UnsupportedFeature as e:      # what an extension cannot state in a command of EPP
                return ErrorResponse(code=e.code, msg=str(e), server_transaction_id=None,
                                     client_transaction_id=client_transaction_id)
            for extension in self._parts[extension_id].epp_extensions:
                missing = missing_extension(epp_client, extension, f"The extension {extension_id}", stated, client_transaction_id)
                if missing:
                    return missing
            elements.extend(stated)
        return elements
