from dataclasses import dataclass


@dataclass(frozen=True)
class EppExtension:
    """An EPP extension (RFC 5730 §2.7) the proxy speaks: its namespace URI, which the greeting offers and the login
    names (`<svcExtension>`), and the prefix its elements are rendered with where `rpp_epp_ns_map` names none. Its
    elements are built and read by the module of the extension (`epp_extensions/<name>.py`, or the EPP part of an RPP
    extension)."""
    uri: str
    prefix: str
