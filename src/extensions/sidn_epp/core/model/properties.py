from dataclasses import dataclass, field


@dataclass(frozen=True)
class Properties:
    """The properties of a domain, contact or host that the registry defines (CIRA Fury-2.1 `fury:properties`): one value per
    property key. The key is the registry's identifier, the value the one string the registry holds."""
    values: dict[str, str] = field(default_factory=dict)
