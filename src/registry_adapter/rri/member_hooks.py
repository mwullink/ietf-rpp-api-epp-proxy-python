from core.model.shared.extension_values import ExtensionValues
from registry_adapter.rri.extension_part import hooks


class MemberHooks:
    """The hooks (`MemberHook`) of the extension parts for one object, by extension id: what the commands of the object call to
    read and to write the values of the extensions."""

    def __init__(self, parts, target: str):
        self._by_id = hooks(parts, target)

    def read(self, data) -> ExtensionValues:
        """The values of the extensions of an INFO's reply, of those whose hook reads."""
        return ExtensionValues({extension_id: hook.read(data) for extension_id, hook in self._by_id.items()
                                if hasattr(hook, "read")})

    def fields(self, values, base: dict | None = None) -> dict:
        """The fields of a command that state the values of the extensions (`values`, by extension id) that have a hook, on
        top of `base`: a field is set, a list field joined to the one of `base`."""
        fields = dict(base or {})
        for extension_id, hook in self._by_id.items():
            if extension_id in values and hasattr(hook, "fields"):
                for name, value in hook.fields(values[extension_id]).items():
                    fields[name] = [*fields[name], *value] if isinstance(value, list) and name in fields else value
        return fields
