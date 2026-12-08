"""What the EPP parts of the extensions read from the `<result>` of an error reply (RFC 5730 §2.6: `<extValue>`), by
extension id. A part registers its reader when it is loaded (`load_extension_parts`); the generic error parsing calls them
all, so it names no extension."""
from typing import Callable

ErrorDataReader = Callable[[object], dict]

_READERS: dict[str, ErrorDataReader] = {}


def register_error_data(extension_id: str, reader: ErrorDataReader) -> None:
    """Registers the reader of an extension: it takes the `<result>` element and returns the members the extension adds to
    the error object (an empty dict for none). Registering it again replaces it."""
    _READERS[extension_id] = reader


def read_error_data(result) -> dict[str, dict]:
    """The members of each extension that has some in the `<result>` of the reply."""
    data = {}
    for extension_id, reader in _READERS.items():
        members = reader(result)
        if members:
            data[extension_id] = members
    return data
