from dataclasses import dataclass


@dataclass(kw_only=True)
class Release:
    """The release of a domain name to the server: whether the name servers are kept (the server otherwise replaces them). It is the
    request of the Create and what applied, and the one value of an extension's data element that reaches the backend, so that no
    backend imports the extension that adds the element (`RELEASE_PROCESS_MEMBERS`)."""
    keep_nameservers: bool = True
