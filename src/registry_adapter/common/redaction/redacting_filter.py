import logging
import re
from collections.abc import Iterable

# What a secret is replaced with.
REDACTED = "***"


class RedactingFilter(logging.Filter):
    """Redacts secrets on log output (#294): on a handler, it renders the message of each record it passes, and its
    exception and stack text, and replaces the group `secret` of each pattern with `REDACTED`. Whatever logged the record,
    nothing it lets through holds a secret its patterns name. The record is changed in place, so another handler the
    record reaches sees it redacted too; redacting again changes nothing."""

    def __init__(self, patterns: Iterable[re.Pattern]):
        super().__init__()
        self.patterns = tuple(patterns)

    def redact(self, text: str) -> str:
        for pattern in self.patterns:
            text = pattern.sub(_redacted, text)
        return text

    def filter(self, record: logging.LogRecord) -> bool:
        record.msg, record.args = self.redact(record.getMessage()), None
        if record.exc_info and not record.exc_text:
            record.exc_text = logging.Formatter().formatException(record.exc_info)
        if record.exc_text:
            record.exc_text = self.redact(record.exc_text)
        if record.stack_info:
            record.stack_info = self.redact(record.stack_info)
        return True


def _redacted(match: re.Match) -> str:
    start, end = match.span("secret")
    whole = match.group(0)
    return whole[:start - match.start()] + REDACTED + whole[end - match.start():]
