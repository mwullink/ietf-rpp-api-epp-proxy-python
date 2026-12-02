"""The members extensions add to a domain name (`DOMAIN_MEMBERS`), which map to and from what the core model of a domain holds
(`Domain.extensions` and `DomainReplacement.extensions`, a typed object per extension id). An extension registers its mapper in its
`register` function. The request of a domain's transfer converts its domain data as a create does, so its members are these too.

A full update states every member, so a mapper is asked with the members the request has, none if it omits them: the object is
then the member's empty value, and the backend removes what it held. Under a preset without the extension the mapper is not asked,
and the replacement has no entry for the extension, which the backend reads as "keep what is stored"."""
from rpp.mapping.shared.member_mappers import MemberMappers

DOMAIN_MEMBERS = MemberMappers()
