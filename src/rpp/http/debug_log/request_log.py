from contextvars import ContextVar


class RequestLog:
    """The log lines of one request that asked for its debug log (#294): what the loggers of the categories it named, and
    the loggers under them, logged while it was handled."""

    def __init__(self, loggers):
        self.loggers = tuple(loggers)
        self.lines: list[str] = []

    def takes(self, name: str) -> bool:
        return any(name == logger or name.startswith(logger + ".") for logger in self.loggers)


# The log of the request being handled, None outside a request or for one that asked for none. An ASGI middleware sets it,
# and the context reaches the thread a2wsgi runs the Flask app in (it runs it in a copy of the context).
CURRENT_REQUEST_LOG: ContextVar[RequestLog | None] = ContextVar("rpp_request_log", default=None)
