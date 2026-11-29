"""The member `keepNameservers` the rri extension adds to the Release Process Object of the release extension
(docs/rri/rri-extension.md): the model holds it as the `KeepNameservers` of the extension's entry of `Release.extensions`, which the
RRI part of the extension sends as `disconnect`."""
from extensions.release.core.model.release import Release
from extensions.rri.core.model.keep_nameservers import KeepNameservers
from extensions.rri.core.ports.rri_gateways import EXTENSION_ID

MEMBER = "keepNameservers"


class KeepNameserversMembers:
    """The mapper of the rri extension for the members of a release (`RELEASE_PROCESS_MEMBERS`)."""
    extension_id = EXTENSION_ID
    members = (MEMBER,)

    def to_model(self, present: dict) -> dict:
        """The Keep Name Servers a request states."""
        return {EXTENSION_ID: KeepNameservers(value=present[MEMBER])}

    def to_rpp(self, release: Release) -> dict:
        """The Keep Name Servers that applied: the name servers are kept where the request states none."""
        return {MEMBER: release.extensions.get(EXTENSION_ID, KeepNameservers()).value}
