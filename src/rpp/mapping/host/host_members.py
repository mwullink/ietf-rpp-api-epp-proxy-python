"""The members extensions add to a host (`HOST_MEMBERS`), which map to and from what the core model of a host holds
(`Host.extensions` and `HostReplacement.extensions`, a typed object per extension id). An extension registers its mapper in its
`register` function. A full update states every member, as for a domain name (`DOMAIN_MEMBERS`)."""
from rpp.mapping.shared.member_mappers import MemberMappers

HOST_MEMBERS = MemberMappers()
