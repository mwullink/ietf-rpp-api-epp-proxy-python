import re
from typing import Union

from core.model.domain.domains import HostAttr, HostObj, NS
from registry_adapter.epp.xml.generated.domain_1_0 import HostAttrType, NsType, PeriodType, PUnitType
from registry_adapter.epp.xml.generated.host_1_0 import AddrType, IpType


def ns_type(ns) -> NsType:
    """Build a domain nsType from an internal NS model (hostObj xor hostAttr)."""
    if ns.host_objs:
        return NsType(host_obj=[h.id for h in ns.host_objs])
    return NsType(
        host_attr=[
            HostAttrType(
                host_name=h.id,
                host_addr=[AddrType(value=ip, ip=IpType.V4) for ip in (h.ipv4 or [])]
                + [AddrType(value=ip, ip=IpType.V6) for ip in (h.ipv6 or [])],
            )
            for h in (ns.host_attrs or [])
        ]
    )


def period_of(duration: str) -> PeriodType:
    match = re.match(r"P([0-9]+)([MY])", duration)
    if not match:
        raise ValueError(
            "Unsupported duration format. Only whole years (Y) or months (M) are allowed."
        )
    value, unit = match.groups()
    return PeriodType(value=int(value), unit=PUnitType(unit.lower()))


def ns_from_epp(ns) -> Union[NS, None]:
    """Map an EPP domain nsType to the internal NS model."""
    if ns is None:
        return None
    if ns.host_obj:
        return NS(host_objs=[HostObj(id=h) for h in ns.host_obj], host_attrs=None)
    if ns.host_attr:
        host_attrs = [
            HostAttr(
                id=ha.host_name,
                ipv4=[a.value for a in ha.host_addr if a.ip and a.ip.value == "v4"] or None,
                ipv6=[a.value for a in ha.host_addr if a.ip and a.ip.value == "v6"] or None,
            )
            for ha in ns.host_attr
        ]
        return NS(host_objs=None, host_attrs=host_attrs)
    return None
