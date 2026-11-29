"""The member `keepNameservers` the rri extension adds to the Release Process Object of the release extension
(docs/rri/rri-extension.md): the model holds it as the `keep_nameservers` of the core `Release`, which the release extension's RRI part
sends as `disconnect`."""
from extensions.release.core.model.release import Release
from extensions.rri.core.ports.rri_gateways import EXTENSION_ID

MEMBER = "keepNameservers"


class KeepNameserversMembers:
    """The mapper of the rri extension for the members of a release (`RELEASE_PROCESS_MEMBERS`)."""
    extension_id = EXTENSION_ID
    members = (MEMBER,)

    def to_model(self, present: dict) -> bool:
        """Whether the request keeps the name servers; without the member it does (docs/rri/rri-extension.md, Create)."""
        return present[MEMBER]

    def to_rpp(self, release: Release) -> dict:
        """The Keep Name Servers that applied."""
        return {MEMBER: release.keep_nameservers}
