from dataclasses import dataclass

from core.model.shared.extensible import Extensible


@dataclass(kw_only=True)
class Release(Extensible):
    """The release of a domain name to the server: the request of the Create and what applied. What an extension adds to the
    Release Process Object (the choice whether the name servers are kept, for one) is its own typed value in `extensions`
    (`RELEASE_PROCESS_MEMBERS`); the server keeps the name servers where no extension states otherwise."""
