"""The members extensions add to the Release Process Object (`RELEASE_PROCESS_MEMBERS`), which map to and from what the core model of
a release holds (`Release.extensions`). An extension registers its mapper in its `register` function.

The definitions an extension extends are those of this extension with a prefix, so the mappers are asked with their names
(`ext.release.releaseProcess.create`, `.read`), which the `rpp:extends` of the extension maps."""
from rpp.mapping.shared.member_mappers import MemberMappers

CREATE = "ext.release.releaseProcess.create"

READ = "ext.release.releaseProcess.read"


# A mapper's `to_model` gives `{extension id: typed value}`, which `rpp_to_release` puts in `Release.extensions` (the default merge).
RELEASE_PROCESS_MEMBERS = MemberMappers()
