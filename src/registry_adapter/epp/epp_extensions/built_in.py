"""The EPP extensions the generic EPP commands speak, for data of the drafts' objects (`dnsSEC`, `idn`, `rgpStatus`):
the login names those of them the server offers, with those the EPP parts of the registered RPP extensions use."""
from registry_adapter.epp.epp_extensions.idn import IDN
from registry_adapter.epp.epp_extensions.rgp import RGP
from registry_adapter.epp.epp_extensions.sec_dns import SEC_DNS

BUILT_IN = (SEC_DNS, IDN, RGP)
