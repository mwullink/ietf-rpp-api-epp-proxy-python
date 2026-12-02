from core.model.shared.extension_values import ExtensionValues
from rpp.mapping.shared.member_mapper import MemberMapper
from rpp.schema.extensions import added_members


class MemberMappers:
    """The mappers of the extensions that add members to one kind of object (`DOMAIN_MEMBERS`, `HOST_MEMBERS`,
    `CONTACT_MEMBERS`, `ORGANISATION_MEMBERS`, and those an extension keeps for its own objects and processes). Each extension
    adds its mapper when it registers, once (a second registration of the same id is no change, as for the schemas of the
    extensions), and the mappers of an object use those of the extensions of the request's preset only: a member of another
    extension is undeclared, which the schema already refused (400).

    What the mappers make of a request is an `ExtensionValues`, the typed value of each extension by its id, which the core model
    of every object holds as `extensions`. In a full update an extension without an entry (one outside the request's preset)
    keeps what is stored."""

    def __init__(self):
        self._by_id: dict[str, MemberMapper] = {}

    def add(self, mapper: MemberMapper) -> None:
        self._by_id.setdefault(mapper.extension_id, mapper)

    def of(self, extensions) -> list[MemberMapper]:
        return [mapper for extension_id, mapper in self._by_id.items() if extension_id in extensions]

    @staticmethod
    def _added(mapper: MemberMapper, schema: str) -> tuple[str, ...]:
        added = added_members(schema, (mapper.extension_id,))
        return tuple(name for name in mapper.members if name in added)

    def members(self, schema: str, extensions) -> tuple[str, ...]:
        """The members the mappers of these extensions handle on a definition."""
        return tuple(name for mapper in self.of(extensions) for name in self._added(mapper, schema))

    def arrays(self, schema: str, extensions) -> tuple[str, ...]:
        """The members of the mappers of these extensions that are arrays on a definition (a mapper names them in
        `array_members`), which a patch addresses as arrays even where the object has none."""
        return tuple(name for mapper in self.of(extensions)
                     for name in self._added(mapper, schema) if name in getattr(mapper, "array_members", ()))

    def check(self, rpp: dict, extensions) -> None:
        """The checks of the mappers of these extensions on a request (or the object a patch results in)."""
        for mapper in self.of(extensions):
            check = getattr(mapper, "check", None)
            if check is not None:
                check(rpp)

    def split(self, rpp: dict, schema: str, extensions, stated=None) -> tuple[dict, ExtensionValues]:
        """The representation without the members the mappers handle on a definition, and the typed values they make of those
        it has.

        `stated` names the members the request restates (a full update states them all, a patch those its operations name):
        a mapper with one of them is converted even where its member is absent from `rpp` (`to_model({})`, the empty
        value), and a mapper with none is dropped unconverted. Without it a mapper is converted when a member is present."""
        rest = dict(rpp)
        values: dict[str, object] = {}
        for mapper in self.of(extensions):
            names = self._added(mapper, schema)
            present = {name: rest[name] for name in names if name in rest}
            rest = {name: value for name, value in rest.items() if name not in names}
            if stated is None:
                convert = bool(present)
            else:
                convert = any(name in stated for name in names)
                present = {name: value for name, value in present.items() if name in stated}
            if convert:
                values[mapper.extension_id] = mapper.to_model(present)
        return rest, ExtensionValues(values)

    def changes(self, values: dict, cleared, schema: str, extensions) -> ExtensionValues:
        """The typed changes of a partial update that a backend applies natively (`to_changes`), for the extensions whose
        members it sets (`values`, name to JSON value) or removes (`cleared`)."""
        typed: dict[str, object] = {}
        for mapper in self.of(extensions):
            names = self._added(mapper, schema)
            own = {name: values[name] for name in names if name in values}
            removed = frozenset(name for name in names if name in cleared)
            if own or removed:
                typed[mapper.extension_id] = mapper.to_changes(own, removed)
        return ExtensionValues(typed)

    def to_rpp(self, held, schema: str, extensions) -> dict:
        """The members of a read of the extensions' mappers, from what the object holds (`held`, its `extensions`), as far as the
        definition has them."""
        rpp: dict = {}
        for mapper in self.of(extensions):
            names = self._added(mapper, schema)
            rpp.update({name: value for name, value in mapper.to_rpp(held.get(mapper.extension_id)).items() if name in names})
        return rpp
