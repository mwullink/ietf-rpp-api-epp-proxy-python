"""What the rri extension adds to the TRANSIT of the release extension (docs/rri/rri-extension.md, "Mapping to DENIC RRI"): its Keep Name
Servers is the `disconnect` of the command, negated."""
from extensions.rri.core.model.keep_nameservers import KeepNameservers


class ReleaseMembers:
    """The hook of the rri extension for `releaseProcess.create` (`MEMBERS`)."""

    def fields(self, held: KeepNameservers) -> dict:
        """The fields of TRANSIT that state the Keep Name Servers."""
        return {"disconnect": not held.value}


RELEASE_MEMBERS = ReleaseMembers()
