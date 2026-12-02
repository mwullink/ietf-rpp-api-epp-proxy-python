from core.model.shared.extension_values import ExtensionValues
from registry_adapter.epp.xml.generated.epp_1_0 import Epp, ExtAnyType


def find_extension(epp: Epp, extension_type):
    """Return the first response extension of the given xsdata type."""
    if epp.response is None or epp.response.extension is None:
        return None
    for item in epp.response.extension.other_element:
        if isinstance(item, extension_type):
            return item
    return None


def extension_of(elements) -> ExtAnyType | None:
    """The `<extension>` of a command with the elements of the EPP extensions, or None without any."""
    return ExtAnyType(other_element=list(elements)) if elements else None


def no_extensions(epp: Epp) -> ExtensionValues:
    """What a reply holds of the RPP extensions where no EPP part reads it: nothing."""
    return ExtensionValues()
