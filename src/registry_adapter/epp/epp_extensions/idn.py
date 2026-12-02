"""The IDN extension of EPP (draft-obispo-epp-idn-04, idn-1.0): the `idn` of a domain."""
import logging

from core.model.domain.domain_idn import DomainIdn
from registry_adapter.epp.epp_extensions.epp_extension import EppExtension
from registry_adapter.epp.idn_tables import IdnTables
from registry_adapter.epp.xml.extension_elements import find_extension
from registry_adapter.epp.xml.generated.epp_1_0 import Epp
from registry_adapter.epp.xml.generated.idn_1_0 import Data

logger = logging.getLogger(__name__)

IDN = EppExtension(uri="urn:ietf:params:xml:ns:idn-1.0", prefix="idn")


def create_element(idn: DomainIdn, idn_tables: IdnTables) -> Data:
    """idn:data of a domain create: the IDN table of the LGR, which a registry without one refuses."""
    return Data(table=idn_tables.table(idn.lgr), uname=idn.uname)


def read(epp: Epp, idn_tables: IdnTables) -> DomainIdn | None:
    """The IDN data of an Info response. Without an LGR for its table there is none, as json §6.4 does not allow
    `uName` without `lgr`."""
    data = find_extension(epp, Data)
    if data is None:
        return None
    lgr = idn_tables.lgr(data.table)
    if lgr is None:
        logger.warning("No LGR is configured for the IDN table '%s', so uName and lgr are left out", data.table)
        return None
    return DomainIdn(lgr=lgr, uname=data.uname)
