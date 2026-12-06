"""The patterns of a secret in a message of a registry protocol, for `RedactingFilter`: the group `secret` is what it
redacts. The protocols name their secrets (`registry_adapter/<protocol>/log_redaction.py`)."""
import re


def secret_element(name: str, text_only: bool = False) -> re.Pattern:
    """The content of an XML element `name`, with any prefix and attributes, over several lines. `text_only` takes only
    an element whose content is text, so that one of the same name with child elements is left to their patterns."""
    content = "[^<]*" if text_only else ".*?"
    return re.compile(rf"<(?:[\w.-]+:)?{name}(?:\s[^>]*)?>(?P<secret>{content})</(?:[\w.-]+:)?{name}\s*>", re.DOTALL)


def secret_attribute(name: str) -> re.Pattern:
    """The value of an XML attribute `name`, in either quote."""
    return re.compile(rf"(?<![\w.:-]){name}\s*=\s*(?P<quote>[\"'])(?P<secret>.*?)(?P=quote)", re.DOTALL)
