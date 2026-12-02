from core.model.shared.extension_change import ExtensionChange
from core.model.shared.extension_values import ExtensionValues


def extension_changes(current: ExtensionValues, wanted: ExtensionValues) -> ExtensionValues:
    """The values of the extensions a replacement changes, as an `ExtensionChange` by extension id: an extension it states
    with a value other than the stored one. One it does not state keeps what is stored (`Extensible`)."""
    return ExtensionValues({extension_id: ExtensionChange(before=current.get(extension_id), after=value)
                            for extension_id, value in wanted.items() if current.get(extension_id) != value})
