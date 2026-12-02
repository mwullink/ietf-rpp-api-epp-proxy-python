# Documentation: project specifics

Generic rules are in [documentation.md](documentation.md).

## Developer guides

The guides are in [docs/dev/](../dev/README.md). A change to one of these mechanisms updates
[writing-an-extension.md](../dev/writing-an-extension.md) in the same change:

- the registration of an extension: `registration/`, `RegisteredExtension`, `register_<name>.py`, `registry_setup`;
- the members an extension adds to an object: `MemberMapper`, `MemberMappers` (`DOMAIN_MEMBERS` and the others), `ExtensionValues`;
- the backend parts: the `PARTS` catalogues, the `MemberHook` of each backend, `extension_part.py`, `EPP_EXTENSIONS`;
- `copy_models.sh` and the place of an extension's schema;
- the loading of presets and profiles, and the configuration keys an extension needs (`rpp_extensions`, the server's presets).

Its worked example, the test extension `org.example.colour` ([tests/helper/colour/](../../tests/helper/colour/)), changes with
the guide. [test_dev_guide.py](../../tests/unit/test_dev_guide.py) checks that each `<!-- excerpt <path> -->` block of a guide
is in its file verbatim and that each relative link resolves, and
[test_colour_extension_wire.py](../../tests/unit/test_colour_extension_wire.py) that the example runs end to end.
