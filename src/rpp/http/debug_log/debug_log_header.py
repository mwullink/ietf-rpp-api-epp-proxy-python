"""The header fields of the debug log of a request (#294): `RPP-Debug`, the categories a client asks for, a List of tokens,
and `RPP-Debug-Log`, the log lines, a Byte Sequence of their gzip (Structured Fields, RFC 9651)."""
import gzip

import http_sfv

REQUEST_HEADER = "RPP-Debug"
RESPONSE_HEADER = "RPP-Debug-Log"


def requested_categories(values: list[str]) -> list[str]:
    """The tokens of the field, in order, each once. A member that is no token is ignored, and a field that is no List
    names none: the debug log is a help, not part of the request."""
    members = http_sfv.List()
    try:
        members.parse(", ".join(values).encode("latin-1"))
    except ValueError:
        return []
    categories = []
    for member in members:
        if isinstance(member, http_sfv.Item) and isinstance(member.value, http_sfv.Token) and member.value not in categories:
            categories.append(str(member.value))
    return categories


def debug_log_value(lines: list[str], max_bytes: int) -> str:
    """The field value of the lines, at most `max_bytes` long: the first lines that fit, `;truncated` when not all do."""
    value = _value(lines, truncated=False)
    if len(value) <= max_bytes:
        return value
    fits, beyond = 0, len(lines)       # the most lines that fit: `fits` do, `beyond` do not
    while beyond - fits > 1:
        middle = (fits + beyond) // 2
        if len(_value(lines[:middle], truncated=True)) <= max_bytes:
            fits = middle
        else:
            beyond = middle
    return _value(lines[:fits], truncated=True)


def _value(lines: list[str], truncated: bool) -> str:
    text = "\n".join(lines).encode("utf-8")
    item = http_sfv.Item(gzip.compress(text, mtime=0) if lines else b"")
    if truncated:
        item.params["truncated"] = True
    return str(item)
