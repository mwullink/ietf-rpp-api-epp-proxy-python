from typing import Protocol

from core.model.shared.extension_change import ExtensionChange
from registry_adapter.epp.xml.generated.epp_1_0 import Epp


class MemberHook(Protocol):
    """What the EPP part of an RPP extension that adds members to an object does in the commands of that object. A part names
    its hooks by object in `MEMBERS` (`domainName`, `contact`, `host`), and the gateway of the object calls those of every part
    (`MemberHooks`). A value is the typed object of the extension's own core, as `ExtensionValues` holds it, never XML or JSON;
    an element is an xsdata object of one of the part's EPP extensions (`EPP_EXTENSIONS`), which goes into the `<extension>` of
    the command. A hook has what the commands of its object use; one that has none of them takes no part in them."""

    def read(self, epp: Epp) -> object:
        """The extension's value of the object, from the reply of an INFO. Where the reply has none, the value a full update
        that omits the member gives (the mapper's `to_model({})`), so that a replacement that repeats the read changes nothing."""

    def create(self, value) -> list:
        """The elements of a create that state the value. Raises `UnsupportedFeature` for a value EPP cannot state, which the
        gateway answers as a refusal before it sends anything."""

    def update(self, change: ExtensionChange) -> list:
        """The elements of an update that turn the value held (`change.before`, None where the server holds none) into the
        wanted one (`change.after`), as the EPP extension states a change (add, rem, chg). Raises `UnsupportedFeature` as
        `create`."""
