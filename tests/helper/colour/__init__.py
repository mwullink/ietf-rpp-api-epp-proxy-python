"""The worked example of docs/dev/writing-an-extension.md: the test extension `org.example.colour`, which adds the member
`colour` (a string) to a domain name, a contact and a host. Its EPP part is `epp_part.py`. The tests register it by its module
path, as `rpp_extensions` names an extension."""
from tests.helper.colour.register_colour import register

__all__ = ["register"]
