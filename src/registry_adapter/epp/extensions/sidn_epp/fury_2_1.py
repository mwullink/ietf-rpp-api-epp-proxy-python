"""The binding of the CIRA Fury-2.1 EPP extension (urn:ietf:params:xml:ns:fury-2.1), for its properties: what a create and an
update add to the `<extension>` of a command and what an info response has in it. Written by hand after the schema of the
extension, as only these elements are used."""
from dataclasses import dataclass, field
from typing import List, Optional

NAMESPACE = "urn:ietf:params:xml:ns:fury-2.1"


def _element(name: str | None = None, **extra) -> dict:
    return {"type": "Element", "namespace": NAMESPACE, **({"name": name} if name else {}), **extra}


@dataclass
class Value:
    """A value of a property. `default` asks for the registry's default value, which has no text."""
    class Meta:
        name = "value"
        namespace = NAMESPACE

    default: Optional[bool] = field(default=None, metadata={"type": "Attribute"})
    value: str = field(default="", metadata={"type": "Text"})


@dataclass
class Property:
    class Meta:
        name = "property"
        namespace = NAMESPACE

    key: str = field(default="", metadata=_element(required=True))
    value: List[Value] = field(default_factory=list, metadata=_element())
    rem_all: Optional[bool] = field(default=None, metadata=_element("remAll"))


@dataclass
class Properties:
    class Meta:
        name = "properties"
        namespace = NAMESPACE

    property: List[Property] = field(default_factory=list, metadata=_element())


@dataclass
class Add:
    class Meta:
        name = "add"
        namespace = NAMESPACE

    properties: Optional[Properties] = field(default=None, metadata=_element())


@dataclass
class Rem:
    class Meta:
        name = "rem"
        namespace = NAMESPACE

    properties: Optional[Properties] = field(default=None, metadata=_element())


@dataclass
class Create:
    class Meta:
        name = "create"
        namespace = NAMESPACE

    properties: Optional[Properties] = field(default=None, metadata=_element())


@dataclass
class Update:
    class Meta:
        name = "update"
        namespace = NAMESPACE

    add: Optional[Add] = field(default=None, metadata=_element())
    rem: Optional[Rem] = field(default=None, metadata=_element())


@dataclass
class Info:
    """The `<fury:info>` of an info response. The bundle of a domain is not read: it lands in `other_element`."""
    class Meta:
        name = "info"
        namespace = NAMESPACE

    properties: Optional[Properties] = field(default=None, metadata=_element())
    other_element: List[object] = field(default_factory=list, metadata={"type": "Wildcard", "namespace": "##any"})
