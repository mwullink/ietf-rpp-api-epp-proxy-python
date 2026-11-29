from dataclasses import dataclass, field

from core.model.shared.extension_values import ExtensionValues


@dataclass(kw_only=True)
class Release:
    """The release of a domain name to the server: the request of the Create and what applied. What an extension adds to the
    Release Process Object (the choice whether the name servers are kept, for one) is its own typed value in `extensions`
    (`RELEASE_PROCESS_MEMBERS`); the server keeps the name servers where no extension states otherwise."""
    extensions: ExtensionValues = field(default_factory=ExtensionValues)
