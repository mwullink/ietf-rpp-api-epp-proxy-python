"""The registry of the extensions a configuration names (src/registration) and what builds on it."""
import sys
import textwrap

import pytest

from core.capabilities.backend_profile import BackendProfile
from registration import ExtensionRegistry, RegisteredExtension, load_extensions, with_extensions
from tests.helper.profiles import generic_profile


def extension(extension_id="x.ext", **parts):
    return RegisteredExtension(
        id=extension_id, schema={}, data_objects={}, objects=(), openapi=lambda drafts: {"paths": {}}, handlers="x.handlers",
        **parts)


def test_an_extension_is_registered_once():
    registry = ExtensionRegistry()
    registry.add(extension())

    with pytest.raises(ValueError, match="twice"):
        registry.add(extension())
    assert registry.ids() == ("x.ext",)


def test_the_registry_gives_what_each_extension_registered():
    registry = ExtensionRegistry()
    registry.add(extension("a", profile_leaves={"a.x": int}))
    registry.add(extension("b", profile_leaves={"b.y": str}))

    assert registry.profile_leaves() == {"a.x": int, "b.y": str}
    assert registry.handler_packages() == ("x.handlers", "x.handlers")


def test_a_module_that_cannot_be_imported_stops_the_app():
    with pytest.raises(ValueError, match="cannot import 'no.such.module'"):
        load_extensions(["no.such.module"])


def test_a_module_without_register_stops_the_app():
    with pytest.raises(ValueError, match="has no register"):
        load_extensions(["json"])


def test_a_module_registers_its_parts(tmp_path, monkeypatch):
    (tmp_path / "demo_extension.py").write_text(textwrap.dedent('''
        from registration import RegisteredExtension

        def register(registry):
            registry.add(RegisteredExtension(id="demo", schema={}, data_objects={}, objects=("thing",),
                                             openapi=lambda drafts: {"paths": {}}, handlers="demo.handlers"))
    '''))
    monkeypatch.syspath_prepend(str(tmp_path))
    try:
        registry = load_extensions(["demo_extension"])
    finally:
        sys.modules.pop("demo_extension", None)

    assert registry.ids() == ("demo",)
    assert registry.get("demo").objects == ("thing",)


def test_without_extensions_the_layers_are_the_generic_ones():
    layers = [{"objects": ["a"]}, {"name": "x"}]

    assert with_extensions(layers, ExtensionRegistry()) == layers


def test_extensions_add_their_objects_and_leaves_to_the_generic_profile():
    registry = ExtensionRegistry()
    registry.add(extension("a", profile_layer={"objects": ["thing"], "extensions": ["a"],
                                               "thing": {"size": 3}}, profile_leaves={"thing.size": int}))
    generic = {"objects": ["domainName"], "extensions": []}
    server = {"profiles": ["base"]}

    layers = with_extensions([generic, server], registry)

    assert layers == [{"objects": ["domainName", "thing"], "extensions": ["a"]}, {"thing": {"size": 3}}, server]
    assert generic == {"objects": ["domainName"], "extensions": []}  # the generic layer itself is not changed


def test_a_leaf_of_an_extension_is_known_with_the_extension_only():
    base = {**_tree(generic_profile("sqlite")), "thing": {"size": 3}}

    with pytest.raises(ValueError, match="unknown thing.size"):
        BackendProfile.from_layers(base)
    profile = BackendProfile.from_layers(base, extra_leaves={"thing.size": int})
    assert profile.thing.size == 3
    assert profile.with_changes({"objects": ["thing"]}).thing.size == 3  # the leaves stay known


def test_a_leaf_of_an_extension_has_its_type():
    base = {**_tree(generic_profile("sqlite")), "thing": {"size": "big"}}

    with pytest.raises(ValueError, match="thing.size must be of type int"):
        BackendProfile.from_layers(base, extra_leaves={"thing.size": int})


def _tree(profile: BackendProfile) -> dict:
    return profile._tree


def test_an_extension_with_objects_processes_or_handlers_needs_gateways_in_its_rri_part():
    from registry_adapter.rri.extension_part import load_extension_parts
    registry = ExtensionRegistry()
    registry.add(extension("x.handlers"))
    registry.add(RegisteredExtension(id="x.messages", schema={}, data_objects={}, objects=()))
    modules = {"x.messages": "registry_adapter.rri.extensions.messages"}

    assert registry.needing_gateways() == {"x.handlers"}
    assert load_extension_parts(modules, registry.needing_gateways())[0].gateways is None
    with pytest.raises(ValueError, match="has no gateways.*objects, processes or handlers"):
        load_extension_parts({"x.handlers": "registry_adapter.rri.extensions.messages"}, registry.needing_gateways())


def test_the_rri_backend_names_the_extension_it_has_no_gateways_for():
    from registry_adapter.rri.gateways.rri_backend import RriBackend
    from tests.helper.fake_rri_client import FakeRriClient
    from tests.helper.profiles import RRI_PARTS, RRI_PROFILE

    backend = RriBackend(FakeRriClient("u", "p", replies=[]), RRI_PROFILE, None, RRI_PARTS)

    with pytest.raises(KeyError, match="no gateways for the extension io.github.pawel-kow.rpp.messages"):
        backend.extension("io.github.pawel-kow.rpp.messages")


def test_extensions_that_add_to_the_same_object_have_their_leaves_merged():
    """Latent defect before #262: the second extension replaced the whole object of the first, as only one extension added
    leaves of a domain name."""
    registry = ExtensionRegistry()
    registry.add(extension("a", profile_layer={"domainName": {"abuse": {"max_count": 1}, "processes": {"p": {"operations": ["read"]}}}}))
    registry.add(extension("b", profile_layer={"domainName": {"processes": {"q": {"operations": ["create"]}}}}))

    layers = with_extensions([{"objects": []}], registry)

    assert layers[1] == {"domainName": {"abuse": {"max_count": 1},
                                        "processes": {"p": {"operations": ["read"]}, "q": {"operations": ["create"]}}}}


def test_a_leaf_two_extensions_state_with_the_same_value_is_fine():
    registry = ExtensionRegistry()
    registry.add(extension("a", profile_layer={"domainName": {"size": 3}}))
    registry.add(extension("b", profile_layer={"domainName": {"size": 3}}))

    assert with_extensions([{"objects": []}], registry)[1] == {"domainName": {"size": 3}}


def test_a_leaf_two_extensions_state_with_different_values_stops_the_app_naming_both():
    registry = ExtensionRegistry()
    registry.add(extension("a", profile_layer={"domainName": {"processes": {"p": {"operations": ["read"]}}}}))
    registry.add(extension("b", profile_layer={"domainName": {"processes": {"p": {"operations": ["create"]}}}}))

    with pytest.raises(ValueError, match=r"a and b.*domainName\.processes\.p\.operations"):
        with_extensions([{"objects": []}], registry)


@pytest.mark.parametrize("first, second", [({"d": {"x": 1}}, {"d": 5}), ({"d": 5}, {"d": {"x": 1}})])
def test_a_leaf_meeting_an_object_stops_the_app_naming_both_extensions(first, second):
    registry = ExtensionRegistry()
    registry.add(extension("a", profile_layer={"domainName": first}))
    registry.add(extension("b", profile_layer={"domainName": second}))

    with pytest.raises(ValueError, match=r"a and b.*domainName\.d"):
        with_extensions([{"objects": []}], registry)
