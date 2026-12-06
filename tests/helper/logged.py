"""What the log shows of a message: the redaction of the proxy's handlers (#294), with the secrets of both protocols."""
import logging

from registry_adapter.common.redaction.redacting_filter import RedactingFilter
from registry_adapter.epp.log_redaction import EPP_SECRETS
from registry_adapter.rri.log_redaction import RRI_SECRETS

REDACTION = RedactingFilter((*EPP_SECRETS, *RRI_SECRETS))


def logged(message: str) -> str:
    record = logging.LogRecord("test", logging.DEBUG, __file__, 1, "%s", (message,), None)
    REDACTION.filter(record)
    return record.getMessage()
