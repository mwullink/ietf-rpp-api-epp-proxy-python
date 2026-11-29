from extensions.release.core.model.release import Release
from registry_adapter.rri.extension_part import hooks
from registry_adapter.rri.extensions.release.commands.release.create import rri_release_create


class RriReleaseGateway:
    """The release of a domain name to the registry: TRANSIT."""

    def __init__(self, client, parts=()):
        self.client = client
        # What the extensions add to the TRANSIT, by extension id (`MEMBERS["releaseProcess.create"]`).
        self._members = hooks(parts, "releaseProcess.create")

    def create(self, name, release: Release, client_transaction_id=None):
        return rri_release_create(self.client, name, release, self._members, client_transaction_id)
