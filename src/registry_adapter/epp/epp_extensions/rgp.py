"""The Registry Grace Period extension of EPP (RFC 3915, rgp-1.0): the `rgpStatus` of a domain and its restore."""
from xsdata.models.datatype import XmlDateTime

from core.model.domain.domain_restore import DomainRestore
from core.model.domain.restore_report import RestoreReport
from registry_adapter.epp.epp_extensions.epp_extension import EppExtension
from registry_adapter.epp.xml.extension_elements import find_extension
from registry_adapter.epp.xml.generated.epp_1_0 import Epp
from registry_adapter.epp.xml.generated.rgp_1_0 import (
    InfData, MixedType, ReportTextType, ReportType, RestoreType, RgpOpType, UpData, Update,
)

RGP = EppExtension(uri="urn:ietf:params:xml:ns:rgp-1.0", prefix="rgp")


def _report(report: RestoreReport) -> ReportType:
    return ReportType(
        pre_data=MixedType(content=[report.preData]),
        post_data=MixedType(content=[report.postData]),
        del_time=XmlDateTime.from_string(report.deleteTime),
        res_time=XmlDateTime.from_string(report.restoreTime),
        res_reason=ReportTextType(content=[report.restoreReason]),
        statement=[ReportTextType(content=[statement]) for statement in report.statements],
        other=MixedType(content=[report.other]) if report.other is not None else None,
    )


def restore_element(restore: DomainRestore) -> Update:
    """rgp:update of a domain update (RFC 3915 §4.2.5): the request of a restore, or its report."""
    if restore.report is None:
        return Update(restore=RestoreType(op=RgpOpType.REQUEST))
    return Update(restore=RestoreType(op=RgpOpType.REPORT, report=_report(restore.report)))


def _statuses(data) -> list[str]:
    """The RGP statuses of rgp:infData or rgp:upData (RFC 3915 §4.1.2, §4.2.5)."""
    return [status.s.value for status in data.rgp_status if status.s is not None] if data else []


def read(epp: Epp) -> list[str]:
    """The RGP statuses of an Info response (rgp:infData), none without it."""
    return _statuses(find_extension(epp, InfData))


def read_restored(epp: Epp) -> list[str] | None:
    """The RGP statuses of the reply to a restore (rgp:upData), or None without it."""
    data = find_extension(epp, UpData)
    return _statuses(data) if data is not None else None
