"""The member `colour` of a domain name, a contact and a host, and the value the core holds of it: a string, "" where the object
has none."""
from tests.helper.colour.core.extension_id import EXTENSION_ID

MEMBER = "colour"


class ColourMembers:
    """The member mapper of the extension (`MemberMapper` of rpp/mapping/shared), the same for each object it extends."""
    extension_id = EXTENSION_ID
    members = (MEMBER,)

    def to_model(self, present: dict) -> str:
        """The colour a request states; none (a full update without it) is "", which removes the colour held."""
        return present.get(MEMBER, "")

    def to_rpp(self, value: str | None) -> dict:
        return {MEMBER: value} if value else {}
