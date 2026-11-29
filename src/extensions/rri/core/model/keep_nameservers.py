from dataclasses import dataclass


@dataclass(frozen=True)
class KeepNameservers:
    """Whether the server keeps the name servers of a released domain name (the `keepNameservers` the rri extension adds to the Release
    Process Object): its value in `Release.extensions`."""
    value: bool = True
