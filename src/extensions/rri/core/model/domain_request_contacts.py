from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class DomainRequestContacts:
    """The request contacts of a domain name (the members `generalRequest` and `abuse` the rri extension adds to it, each a
    reference to a request contact by its id): its value in `Domain.extensions`. None: the domain has none of that role."""
    general_request: Optional[str] = None
    abuse: Optional[str] = None
