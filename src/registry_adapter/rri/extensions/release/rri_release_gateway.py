from extensions.release.core.model.release import Release
from registry_adapter.rri.extensions.release.commands.release.create import rri_release_create
from registry_adapter.rri.member_hooks import MemberHooks


class RriReleaseGateway:
    """The release of a domain name to the registry: TRANSIT."""

    def __init__(self, client, parts=()):
        self.client = client
        # What the extensions add to the TRANSIT (`MEMBERS["releaseProcess"]`).
        self._members = MemberHooks(parts, "releaseProcess")

    def create(self, name, release: Release, client_transaction_id=None):
        return rri_release_create(self.client, name, release, self._members, client_transaction_id)
