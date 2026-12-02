from registry_adapter.epp.xml.generated.epp_1_0 import Epp


def find_extension(epp: Epp, extension_type):
    """Return the first response extension of the given xsdata type."""
    if epp.response is None or epp.response.extension is None:
        return None
    for item in epp.response.extension.other_element:
        if isinstance(item, extension_type):
            return item
    return None
