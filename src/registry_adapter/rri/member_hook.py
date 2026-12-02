from typing import Protocol


class MemberHook(Protocol):
    """What the RRI part of an extension that adds members to an object (a data object or a process of RPP or of another
    extension) does in the commands of that object. A part names its hooks by object in `MEMBERS` (`contact`, `domainName`,
    `organisation`, `releaseProcess`), and the gateway of the object calls those of every part (`MemberHooks`). A value is the typed
    object of the extension's own core, as `ExtensionValues` holds it, never XML or JSON. A hook has what the commands of its object
    use, one or both."""

    def read(self, data) -> object:
        """The extension's value of the object, from the reply of an INFO (the xsdata `InfoData` of the object)."""

    def fields(self, value) -> dict:
        """The fields of a command that writes the object (CREATE, UPDATE, CHHOLDER, CHPROV, TRANSIT) that state the extension's
        value, by the names of the command's xsdata class. A list field is joined to the command's own of that name. Raises
        `UnsupportedFeature` for a value RRI cannot state, which the gateway answers as a refusal before it sends anything."""
