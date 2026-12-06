from rpp.http.asgi_headers import request_values, rewriting_start
from rpp.http.debug_log.debug_log_header import REQUEST_HEADER, RESPONSE_HEADER, debug_log_value, requested_categories
from rpp.http.debug_log.request_log import CURRENT_REQUEST_LOG, RequestLog


class DebugLogMiddleware:
    """The debug log of a request (#294): a request that names categories in `RPP-Debug` gets what the loggers of those
    categories logged while it was handled in `RPP-Debug-Log` of its response, also of an error. The log is the records the
    `RequestLogHandler` keeps for the request; the handlers and the rest of the app know nothing of it. A category the
    configuration does not name is ignored, and a request that names none gets no log."""

    def __init__(self, app, categories: dict[str, tuple[str, ...]], max_bytes: int):
        self.app = app
        self.categories = categories
        self.max_bytes = max_bytes

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        named = [category for category in requested_categories(request_values(scope, REQUEST_HEADER))
                 if category in self.categories]
        if not named:
            await self.app(scope, receive, send)
            return
        log = RequestLog(logger for category in named for logger in self.categories[category])
        token = CURRENT_REQUEST_LOG.set(log)
        try:
            await self.app(scope, receive, rewriting_start(send, lambda status, headers: [
                *headers, (RESPONSE_HEADER.lower().encode("latin-1"),
                           debug_log_value(list(log.lines), self.max_bytes).encode("latin-1"))]))
        finally:
            CURRENT_REQUEST_LOG.reset(token)
