from typing import Protocol


class MemberMapper(Protocol):
    """What an extension that adds members to an object (a data object or a process of RPP or of another extension) gives the
    mappers of that object: how its JSON members become the typed value of the extension's own core, and back. Nothing of the
    JSON goes beyond the mapper: the core model of the object holds the value in its `extensions` (`ExtensionValues`, by
    extension id), and a backend hands it to its part of the extension.

    `members` are the names of the JSON members the extension adds to the object, whichever definition (create, update, read, a
    process request) adds them: which member a definition has is the extension's schema's (`added_members`). A mapper may name
    in `array_members` those that are arrays, which a patch addresses as arrays even where the object has none."""
    extension_id: str
    members: tuple[str, ...]

    def to_model(self, present: dict) -> object:
        """The typed value the members of a request stand for (`present` holds those of `self.members` the request has). A full
        update asks with none where the request omits them: the value is then the empty one, which removes what is stored."""

    def to_changes(self, values: dict, cleared: frozenset[str]) -> object:
        """Optional, for an object whose backend changes it natively (the planets): the typed changes of a partial update, the
        members set (`values`, name to JSON value) and those removed."""

    def to_rpp(self, value: object | None) -> dict:
        """The members of a read, from the extension's value of the object read (None where it holds none)."""

    def check(self, rpp: dict) -> None:
        """Optional. What RPP or the extension states of the request in prose and the schema cannot express, refused as the
        extension defines it (not as a broken constraint of a profile, core §Extensions and Profiles of a Request): it runs
        after step 1 of the validation and before step 2."""
