"""The member `properties` of a domain name, contact or host: a JSON object whose names are property keys and whose values are
one string each. The core holds it as the `Properties` of the extension."""
from extensions.sidn_epp.core.extension_id import EXTENSION_ID
from extensions.sidn_epp.core.model.properties import Properties

MEMBER = "properties"


class PropertiesMapper:
    """The member mapper (`MemberMapper`) of the extension, the same for each object it extends."""
    extension_id = EXTENSION_ID
    members = (MEMBER,)

    def to_model(self, present: dict) -> Properties:
        """The properties a request states; a request without the member states none, which removes the stored ones."""
        return Properties(values=dict(present.get(MEMBER) or {}))

    def to_rpp(self, value: Properties | None) -> dict:
        return {MEMBER: dict(value.values)} if value is not None and value.values else {}
