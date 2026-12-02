from core.capabilities.unsupported_feature import UnsupportedFeature
from core.result.result_code import ResultCode
from extensions.delegation_check.core.model.delegation_check import DelegationCheck
from registry_adapter.rri.commands.domain.common import state_of_domain
from registry_adapter.rri.commands.domain.update import rri_domain_update
from registry_adapter.rri.commands.shared.rri_command import refused
from registry_adapter.rri.member_hooks import MemberHooks

# The registry refuses the UPDATE of a domain whose DNS data fail its predelegation check with one of these codes (MTEST:
# 53300102912, domain_update/test48): class 5 codes, which would be a 500 without this mapping. 53300100021 (a technical problem
# of the check, retry later) is not mapped.
CODES = {code: ResultCode.PARAMETER_VALUE_POLICY_ERROR
         for code in ("53300102902", "53300102912", "56300108812", "63300102913")}


def rri_delegation_check_repeat(client, check: DelegationCheck, members: MemberHooks, client_transaction_id=None):
    """UPDATE with the data the INFO read, which the registry replaces by itself (an UPDATE changes nothing it states again), and
    on which it runs the predelegation check. Two commands with the INFO, not atomic."""
    name = check.domain.name
    try:
        state = state_of_domain(check.domain, members)
    except UnsupportedFeature as e:      # what an extension cannot state in a command of RRI
        return refused(e.code, str(e), client_transaction_id)
    if not state.dnsentries(name):
        return refused(ResultCode.UNIMPLEMENTED_OPTION, "A domain without DNS data cannot be expressed in RRI", client_transaction_id)
    return rri_domain_update(client, name, state, client_transaction_id, codes=CODES)
