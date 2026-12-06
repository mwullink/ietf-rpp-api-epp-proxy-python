import logging

from rpp.http.debug_log.request_log import CURRENT_REQUEST_LOG


class RequestLogHandler(logging.Handler):
    """Keeps a record in the log of the request being handled where the request asked for its logger (#294). On the root
    logger, at no level of its own: the loggers decide what they log. Outside a request it keeps nothing."""

    def emit(self, record: logging.LogRecord):
        try:
            CURRENT_REQUEST_LOG.get().lines.append(self.format(record))
        except Exception:  # noqa: BLE001 - logging must not fail the request
            self.handleError(record)

    def handle(self, record: logging.LogRecord) -> bool:
        """Passes to the filters (the redaction) and `emit` only the records a request keeps."""
        log = CURRENT_REQUEST_LOG.get()
        if log is None or not log.takes(record.name):
            return False
        return super().handle(record)
