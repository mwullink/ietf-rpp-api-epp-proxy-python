from enum import Enum


class AuthInfoMessageKind(Enum):
    """What the registry notifies about the authorisation information of a domain name, with the identifier of the message type
    that reports it."""
    EXPIRED = "authInfoExpiryMessage"
    ISSUED = "authInfoIssueMessage"
    WITHDRAWN = "authInfoWithdrawalMessage"
