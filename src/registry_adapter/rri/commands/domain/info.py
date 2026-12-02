from registry_adapter.rri.commands.domain.common import domain_names, domain_from_rri
from registry_adapter.rri.commands.shared.rri_command import data_of, run
from registry_adapter.rri.member_hooks import MemberHooks
from registry_adapter.rri.xml.generated.domain_5_0 import Info, InfoData


def rri_domain_info(client, name: str, client_transaction_id=None, *, lgr: str | None = None,
                    members: MemberHooks | None = None):
    """Domain INFO, not recursive: the contacts by handle only. `members` are the hooks of the extensions for a domain
    (`MEMBERS["domainName"]`), which read what they add."""
    return run(client, client_transaction_id, write=False,
               payload_of=lambda transaction: domain_from_rri(data_of(transaction, InfoData), lgr, members),
               info_1=Info(**domain_names(name), recursive=False))
