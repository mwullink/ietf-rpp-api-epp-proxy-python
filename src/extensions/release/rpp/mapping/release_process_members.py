"""The members extensions add to the Release Process Object (`RELEASE_PROCESS_MEMBERS`), which map to and from what the core model of
a release holds (`Release`). An extension registers its mapper in its `register` function.

The definitions an extension extends are those of this extension with a prefix, so the mappers are asked with their names
(`ext.release.releaseProcess.create`, `.read`), which the `rpp:extends` of the extension maps."""
from extensions.release.core.model.release import Release
from rpp.mapping.shared.member_mappers import MemberMappers

CREATE = "ext.release.releaseProcess.create"

READ = "ext.release.releaseProcess.read"


def _release(results: list[bool]) -> Release:
    """The release the mappers' members stand for: a mapper's `to_model` gives whether it keeps the name servers. Without a
    member the name servers are kept, and with several mappers they are kept only if every one keeps them."""
    return Release(keep_nameservers=all(results))


RELEASE_PROCESS_MEMBERS = MemberMappers(merge=_release)
