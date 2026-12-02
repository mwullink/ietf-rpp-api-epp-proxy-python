"""The EPP part of the test extension `org.example.colour` (docs/dev/writing-an-extension.md), which adds a colour (a string) to
domains, contacts and hosts. It maps it onto the fake EPP extension `urn:example:colour-1.0` (`<colour:set>` in a
create, `<colour:chg>` in an update that names the colour held, `<colour:infData>` in an INFO's reply)."""
from dataclasses import dataclass, field

from core.capabilities.unsupported_feature import UnsupportedFeature
from registry_adapter.epp.epp_extensions.epp_extension import EppExtension
from tests.helper.colour.core.extension_id import EXTENSION_ID

COLOUR = EppExtension(uri="urn:example:colour-1.0", prefix="colour")
NAMESPACE = COLOUR.uri

EPP_EXTENSIONS = (COLOUR,)


@dataclass
class Set:
    class Meta:
        name = "set"
        namespace = NAMESPACE

    value: str = field(metadata={"type": "Element"})


@dataclass
class Chg:
    class Meta:
        name = "chg"
        namespace = NAMESPACE

    old: str | None = field(default=None, metadata={"type": "Element"})
    new: str | None = field(default=None, metadata={"type": "Element"})


class ColourHook:
    """`read`: the colour of `<colour:infData>`, "" (the empty value) without it. "ultraviolet" cannot be stated."""

    def read(self, epp):
        extension = epp.response.extension if epp.response else None
        for element in (extension.other_element if extension else []):
            if getattr(element, "qname", None) == f"{{{NAMESPACE}}}infData":
                return element.children[0].text
        return ""

    def create(self, value):
        self._check(value)
        return [Set(value=value)] if value else []

    def update(self, change):
        self._check(change.after)
        return [Chg(old=change.before or None, new=change.after or None)]

    @staticmethod
    def _check(value):
        if value == "ultraviolet":
            raise UnsupportedFeature("ultraviolet cannot be stated in EPP")


MEMBERS = {"domainName": ColourHook(), "contact": ColourHook(), "host": ColourHook()}


class ColourGateways:
    def __init__(self, client, ns_map, parts):
        self.client, self.ns_map, self.parts = client, ns_map, parts


def gateways(client, ns_map, parts):
    return ColourGateways(client, ns_map, parts)
