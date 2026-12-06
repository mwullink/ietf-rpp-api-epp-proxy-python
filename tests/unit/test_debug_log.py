"""#294: the debug log of a request. A client names categories in `RPP-Debug`; the response carries what the loggers of
those categories logged while the request was handled, in `RPP-Debug-Log`: a byte sequence (RFC 9651) of the gzip of the
log lines, `;truncated` when the lines that fit in `rpp_debug_log_max_bytes` are not all."""
import asyncio
import gzip
import logging
import threading

import http_sfv
import pytest
from starlette.testclient import TestClient

from rpp.http.debug_log.debug_log_header import debug_log_value, requested_categories
from rpp.http.debug_log.debug_log_middleware import DebugLogMiddleware
from rpp.http.debug_log.request_log_handler import RequestLogHandler
from tests.helper.logged import REDACTION

CATEGORIES = {"wire": ("registry_adapter.common.transport",), "proxy": ("registry_adapter", "rpp")}
WIRE = logging.getLogger("registry_adapter.common.transport.tcp_client")
GATEWAY = logging.getLogger("registry_adapter.epp.gateways.epp_backend")
FOREIGN = logging.getLogger("connexion.test")


def decoded(value: str) -> tuple[list[str], bool]:
    """The lines of an `RPP-Debug-Log` field value, and whether it is truncated."""
    item = http_sfv.Item()
    item.parse(value.encode("ascii"))
    assert isinstance(item.value, bytes) and set(item.params) <= {"truncated"}
    text = gzip.decompress(item.value).decode("utf-8") if item.value else ""
    return (text.split("\n") if text else []), bool(item.params.get("truncated"))


# The request header

def test_the_categories_are_the_tokens_of_the_list_in_order_once_each():
    assert requested_categories(["wire, proxy", "wire"]) == ["wire", "proxy"]


def test_a_member_that_is_no_token_is_ignored():
    assert requested_categories(['"wire", proxy;level=1, (a b), 1']) == ["proxy"]


def test_a_field_that_is_no_list_names_no_category():
    assert requested_categories(["wire,,"]) == [] and requested_categories([]) == []


# The response header

def test_the_value_is_the_gzip_of_the_lines_as_a_byte_sequence():
    lines, truncated = decoded(debug_log_value(["one", "zwei ü"], 8192))

    assert lines == ["one", "zwei ü"] and not truncated


def test_no_lines_are_an_empty_byte_sequence():
    assert debug_log_value([], 8192) == "::" and decoded("::") == ([], False)


def test_lines_beyond_the_limit_are_left_out_from_the_end_and_the_value_says_so():
    many = [f"line {n} {'x' * n}" for n in range(400)]

    value = debug_log_value(many, 600)
    lines, truncated = decoded(value)

    assert len(value) <= 600 and truncated
    assert 0 < len(lines) < 400 and lines == many[:len(lines)]


def test_a_limit_that_no_line_fits_in_gives_an_empty_truncated_value():
    assert decoded(debug_log_value(["a" * 100], 15)) == ([], True)


# The middleware and the handler

def logging_app(status=200):
    """An ASGI app that logs as the proxy does while it handles a request, in the event loop and in a worker thread."""
    async def app(scope, receive, send):
        WIRE.debug("Sent message: <pw>s3cret</pw><check/>")
        GATEWAY.info("checked")
        FOREIGN.warning("not the proxy's")
        await asyncio.to_thread(_in_thread)  # a copy of the context, as a2wsgi runs the Flask app
        await send({"type": "http.response.start", "status": status, "headers": [(b"content-type", b"text/plain")]})
        await send({"type": "http.response.body", "body": b"done"})
    return app


def _in_thread():
    WIRE.debug("Received message: <ok/>")


@pytest.fixture
def handler():
    """The handler on the root logger with the proxy's redaction, and the loggers at DEBUG, as main configures them."""
    root = logging.getLogger()
    capture = RequestLogHandler()
    capture.addFilter(REDACTION)
    capture.setFormatter(logging.Formatter("%(levelname)s %(name)s: %(message)s"))
    saved = {name: logging.getLogger(name).level for name in ("registry_adapter", "rpp")}
    for name in saved:
        logging.getLogger(name).setLevel(logging.DEBUG)
    root.addHandler(capture)
    try:
        yield capture
    finally:
        root.removeHandler(capture)
        for name, level in saved.items():
            logging.getLogger(name).setLevel(level)


def client_of(app, max_bytes=8192):
    return TestClient(DebugLogMiddleware(app, CATEGORIES, max_bytes))


def test_the_response_carries_what_the_loggers_of_the_category_logged_redacted(handler):
    response = client_of(logging_app()).get("/", headers={"RPP-Debug": "wire"})

    lines, truncated = decoded(response.headers["RPP-Debug-Log"])
    assert lines == ["DEBUG registry_adapter.common.transport.tcp_client: Sent message: <pw>***</pw><check/>",
                     "DEBUG registry_adapter.common.transport.tcp_client: Received message: <ok/>"]
    assert not truncated and response.text == "done"


def test_a_wider_category_takes_the_loggers_under_its_names_and_no_other(handler):
    response = client_of(logging_app()).get("/", headers={"RPP-Debug": "proxy"})

    lines, _ = decoded(response.headers["RPP-Debug-Log"])
    assert [line.split(":")[0] for line in lines] == [
        "DEBUG registry_adapter.common.transport.tcp_client", "INFO registry_adapter.epp.gateways.epp_backend",
        "DEBUG registry_adapter.common.transport.tcp_client"]


def test_a_response_with_an_error_status_carries_it_too(handler):
    response = client_of(logging_app(status=500)).get("/", headers={"RPP-Debug": "wire"})

    assert response.status_code == 500 and len(decoded(response.headers["RPP-Debug-Log"])[0]) == 2


def test_without_the_request_header_the_response_has_none(handler):
    assert "RPP-Debug-Log" not in client_of(logging_app()).get("/").headers


def test_a_request_that_names_no_known_category_gets_none(handler):
    assert "RPP-Debug-Log" not in client_of(logging_app()).get("/", headers={"RPP-Debug": "everything"}).headers


def test_a_long_log_is_cut_to_the_limit(handler):
    response = client_of(logging_app(), max_bytes=40).get("/", headers={"RPP-Debug": "wire"})

    value = response.headers["RPP-Debug-Log"]
    assert len(value) <= 40 and decoded(value)[1]


def test_a_request_gets_only_what_was_logged_while_it_was_handled(handler):
    """Two requests at once, each logs its own name in the event loop and a thread: neither sees the other's lines."""
    both_in = threading.Barrier(2, timeout=5)

    async def app(scope, receive, send):
        name = scope["path"].strip("/")
        await asyncio.get_running_loop().run_in_executor(None, both_in.wait)
        WIRE.debug(name)
        await send({"type": "http.response.start", "status": 200, "headers": []})
        await send({"type": "http.response.body", "body": b""})

    middleware = DebugLogMiddleware(app, CATEGORIES, 8192)
    headers = {}

    async def call(path):
        async def receive():
            return {"type": "http.request", "body": b""}

        async def send(message):
            if message["type"] == "http.response.start":
                headers[path] = dict(message["headers"])
        await middleware({"type": "http", "method": "GET", "path": path, "headers": [(b"rpp-debug", b"wire")]},
                         receive, send)

    async def both():
        await asyncio.gather(call("/a"), call("/b"))
    asyncio.run(both())

    for path in ("/a", "/b"):
        lines, _ = decoded(headers[path][b"rpp-debug-log"].decode())
        assert lines == [f"DEBUG registry_adapter.common.transport.tcp_client: {path.strip('/')}"]


def test_outside_a_request_the_handler_keeps_nothing(handler):
    WIRE.debug("between requests")

    response = client_of(logging_app()).get("/", headers={"RPP-Debug": "wire"})

    assert "between requests" not in "\n".join(decoded(response.headers["RPP-Debug-Log"])[0])
