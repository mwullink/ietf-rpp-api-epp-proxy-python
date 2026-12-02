"""The DNSSEC extension of EPP (RFC 5910, secDNS-1.1): the `dnsSEC` of a domain."""
import base64

from core.model.domain.dns_sec import DnsSec
from core.model.domain.ds_data import DsData
from core.model.domain.key_data import KeyData
from registry_adapter.epp.epp_extensions.epp_extension import EppExtension
from registry_adapter.epp.xml.extension_elements import find_extension
from registry_adapter.epp.xml.generated.epp_1_0 import Epp
from registry_adapter.epp.xml.generated.sec_dns_1_1 import (
    Create, DsDataType, DsOrKeyType, InfData, KeyDataType, RemType, Update,
)

SEC_DNS = EppExtension(uri="urn:ietf:params:xml:ns:secDNS-1.1", prefix="secDNS")


def _ds_data(dns_sec: DnsSec) -> list[DsDataType]:
    return [
        DsDataType(key_tag=ds.keyTag, alg=ds.algorithm, digest_type=ds.digestType, digest=bytes.fromhex(ds.digest))
        for ds in dns_sec.ds_data or []
    ]


def _key_data(dns_sec: DnsSec) -> list[KeyDataType]:
    return [
        KeyDataType(flags=key.flags, protocol=key.protocol, alg=key.algorithm, pub_key=base64.b64decode(key.publicKey))
        for key in dns_sec.key_data or []
    ]


def create_element(dns_sec: DnsSec) -> Create:
    """secDNS:create of a domain create (RFC 5910 §5.2.1)."""
    return Create(ds_data=_ds_data(dns_sec), key_data=_key_data(dns_sec))


def update_element(add: DnsSec | None, remove: DnsSec | None) -> Update | None:
    """secDNS:update of a domain update (RFC 5910 §5.2.5), or None when nothing changes."""
    if not (add or remove):
        return None
    return Update(
        add=DsOrKeyType(ds_data=_ds_data(add), key_data=_key_data(add)) if add else None,
        rem=RemType(ds_data=_ds_data(remove), key_data=_key_data(remove)) if remove else None,
    )


def read(epp: Epp) -> DnsSec | None:
    """The DNSSEC data of an Info response. A keyData inside a dsData is not kept (spec-issues.md)."""
    data = find_extension(epp, InfData)
    if data is None or not (data.ds_data or data.key_data):
        return None
    return DnsSec(
        ds_data=[
            DsData(keyTag=ds.key_tag, algorithm=ds.alg, digestType=ds.digest_type, digest=ds.digest.hex().upper())
            for ds in data.ds_data
        ] or None,
        key_data=[
            KeyData(
                flags=key.flags,
                protocol=key.protocol,
                algorithm=key.alg,
                publicKey=base64.b64encode(key.pub_key).decode(),
            )
            for key in data.key_data
        ] or None,
    )
