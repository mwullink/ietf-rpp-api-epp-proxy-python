# Writing an extension, end to end

This guide adds an RPP extension to the proxy, from its specification to a running deployment. Its example adds one
string member, `colour`, to a domain name. The example is real code: the test extension `org.example.colour` in
[tests/helper/colour/](../../tests/helper/colour/), which
[test_colour_extension_wire.py](../../tests/unit/test_colour_extension_wire.py) composes and runs end to end against a fake
EPP server. Each code block below marked `<!-- excerpt <path> -->` is taken verbatim from that file, and
[test_dev_guide.py](../../tests/unit/test_dev_guide.py) fails when they drift apart.

Read this for the order of the steps and where each piece goes. The rules behind them are in
[architecture.project.md](../agents/architecture.project.md#rpp-extensions), and the guide links to them instead of
repeating them. A real extension also follows the [process](../agents/process.md) and the
[specification rules](../agents/specification.md).

## Overview

An extension is spread over the repository in four places: its specification, its own package (everything that is not a
backend), one part in each backend that holds it, and the configuration that turns it on. Its package and its parts import
the generic code; the generic code imports neither, and finds them through the module paths of `rpp_extensions` and the
`PARTS` catalogues only. The files of an extension `<name>` that adds members to an object (`[…]` is needed only by an
extension with objects, processes or message types of its own):

```
docs/extensions/<name>-extension.md          the specification (step 1)
.spec/<name>-extension.schema.json           the schema, the source of truth; copy_models.sh copies it into the package

src/extensions/<name>/                       the extension's package: no backend, no protocol (step 2)
├── __init__.py                              exports register
├── register_<name>.py                       register(registry): the mappers, and one RegisteredExtension
├── core/                                    pure Python, as src/core
│   ├── extension_id.py                      EXTENSION_ID, which everything else imports
│   ├── model/                               the typed values of its members
│   └── […ports/, flows/]                    the gateways its own objects need, and their flows
└── rpp/                                     the RPP side, as src/rpp
    ├── mapping/                             the MemberMapper of each object it extends
    ├── schema/                              the copied schema, presets (*.yaml), profiles; […openapi_fragment.py]
    └── […dto/, handlers/]                   the JSON classes and the handlers of its own paths

src/registry_adapter/<backend>/extensions/   one part per backend that holds it (step 3)
├── __init__.py                              PARTS = {extension id: part module}, the backend's catalogue
└── <name>/
    ├── __init__.py                          MEMBERS (hooks by object); EPP: EPP_EXTENSIONS; SQLite: PART, HOOKS;
    │                                        RRI: […MESSAGE_TYPES]; […gateways(...)]
    ├── <object>_members.py                  the hooks, one per object it extends
    └── […commands/, gateways]               the commands of its own objects

config/backends/<backend>.yaml               rpp_extensions and the server's presets (step 4)

tests/unit/                                  the mapper, the hooks, a wire test (step 5)
tests/integration/test_case_data/<group>/    cases against the live backends
```

The example has the same shape, with all of it under [tests/helper/colour/](../../tests/helper/colour/), because it is not
part of the product:

| Place | Real extension | The example |
|---|---|---|
| specification | `docs/extensions/<name>-extension.md` | none: this guide |
| schema | `.spec/<name>-extension.schema.json`, copied to `rpp/schema/` | `tests/helper/colour/rpp/schema/colour-extension.schema.json` |
| package | `src/extensions/<name>/` | `tests/helper/colour/` (`register_colour.py`, `core/extension_id.py`, `rpp/mapping/colour_members.py`) |
| EPP part | `src/registry_adapter/epp/extensions/<name>/`, listed in its `PARTS` | `tests/helper/colour/epp_part.py`, added to `PARTS` by the test |
| configuration | `rpp_extensions: [extensions.<name>]` | `rpp_extensions: [tests.helper.colour]`, set by the test |
| tests | `tests/unit/`, `tests/integration/` | `tests/unit/test_colour_extension_wire.py`, `test_epp_extension_parts.py` |

## The steps

| Step | You write | Read by |
|---|---|---|
| [1. Specify](#1-specify-it) | `docs/extensions/<name>-extension.md`, `.spec/<name>-extension.schema.json`, a line in `copy_models.sh` | the reviewers, `test_extension_docs.py`, `copy_models.sh` |
| [2. Register](#2-register-it) | `src/extensions/<name>/`: `register_<name>.py`, `core/`, `rpp/mapping/`, `rpp/schema/` | `registry_setup.load_registry`, the mappers of the object |
| [3. Map it to a backend](#3-map-it-to-each-backend) | `registry_adapter/<backend>/extensions/<name>/`, an entry in that backend's `PARTS` | the backend's gateways |
| [4. Configure](#4-configure-it) | `rpp_extensions` and the presets of the backend's configuration | `main.compose` |
| [5. Test](#5-test-it) | unit tests, a wire test, integration cases | CI and the smoke suite |

### 1. Specify it

An extension is specified before it is coded:

- **The specification:** `docs/extensions/<name>-extension.md` for a generic extension of the tree
  `io.github.pawel-kow.rpp.<name>`, with the sections of guidelines §9. Its shape and markers are in
  [specification.project.md](../agents/specification.project.md#kinds-of-specification). Add the name to `NAMES` and
  `FOLDERS` of [test_extension_docs.py](../../tests/unit/test_extension_docs.py), which validates each marked example
  against the schema.
- **The schema:** `.spec/<name>-extension.schema.json`. `rpp:extension` names the extension, and `rpp:extends` maps each
  base definition it adds to (`#/$defs/domainName.create`, `.read`, `.update`) to a definition of its own,
  `ext.<short name>.<object>.<kind>`, that holds the added members only:

<!-- excerpt tests/helper/colour/rpp/schema/colour-extension.schema.json -->
```json
  "rpp:extension": {
    "name": "RPP Colour",
    "id": "org.example.colour",
    "version": "1.0",
    "objects": []
  },
  "rpp:extends": {
    "#/$defs/domainName.create": "#/$defs/ext.colour.domainName.create",
    "#/$defs/domainName.read": "#/$defs/ext.colour.domainName.read",
    "#/$defs/domainName.update": "#/$defs/ext.colour.domainName.update",
```

- **The copy:** add a line to [copy_models.sh](../../copy_models.sh) that copies the schema into
  `src/extensions/<name>/rpp/schema/`. The copy in `src/` is never edited by hand
  ([Generated artifacts](../agents/architecture.project.md#generated-artifacts-do-not-hand-edit)).

### 2. Register it

The package `src/extensions/<name>/` holds everything of the extension that is not a backend: `core/` (its id and the typed
values its members stand for, pure Python), `rpp/mapping/` (JSON to those values and back) and `rpp/schema/` (the copied
schema, and its presets and profiles). An extension with objects or processes of its own also has `rpp/dto/`,
`rpp/handlers/` and an OpenAPI fragment; the [registered extensions](../agents/architecture.project.md#registered-extensions)
show those. The core holds the id that everything else imports:

<!-- excerpt tests/helper/colour/core/extension_id.py -->
```python
EXTENSION_ID = "org.example.colour"
```

**The member mapper.** The domain's mappers know no extension: they ask the mapper of each extension in the request's preset,
through `DOMAIN_MEMBERS` (`CONTACT_MEMBERS`, `HOST_MEMBERS` and the others for other objects). A mapper turns the members it
names into the typed value of its core (`to_model`) and back (`to_rpp`). A full update that omits the member asks with none,
so `to_model({})` gives the *empty value*, which removes what the backend holds. The empty value of a string is `""`:

<!-- excerpt tests/helper/colour/rpp/mapping/colour_members.py -->
```python
class ColourMembers:
    """The member mapper of the extension (`MemberMapper` of rpp/mapping/shared), the same for each object it extends."""
    extension_id = EXTENSION_ID
    members = (MEMBER,)

    def to_model(self, present: dict) -> str:
        """The colour a request states; none (a full update without it) is "", which removes the colour held."""
        return present.get(MEMBER, "")

    def to_rpp(self, value: str | None) -> dict:
        return {MEMBER: value} if value else {}
```

A mapper may also have `check` (prose rules the schema cannot express), `array_members` (a member a patch addresses as an
array) and `to_changes` (a backend that patches natively). [member_mapper.py](../../src/rpp/mapping/shared/member_mapper.py)
states each, and "Members an extension adds to an object" in
[architecture.project.md](../agents/architecture.project.md#rpp-extensions) states what full update and PATCH do with them.
The core model of the domain holds the value in `Domain.extensions`, by extension id; no model declares a field of its own.

**The registration.** `register(registry)` adds the mapper to the members of each object it extends and adds one
`RegisteredExtension` with the schema and what the extension adds to the backend profile: itself in `extensions`, the
presets it brings in `presets`, and any leaves of its own (`profile_leaves` gives their types). The package's `__init__.py`
exports `register`.

<!-- excerpt tests/helper/colour/register_colour.py -->
```python
def register(registry: ExtensionRegistry) -> None:
    """Registers the extension: its schema, the mapper of the member it adds to each object, the extension and the preset it
    adds to the backend profile, and the preset. It has no object, process or message type of its own, so no paths and no
    handlers."""
    for members in (DOMAIN_MEMBERS, CONTACT_MEMBERS, HOST_MEMBERS):
        members.add(ColourMembers())
    registry.add(RegisteredExtension(
        id=EXTENSION_ID,
        schema=json.loads((SCHEMAS / "colour-extension.schema.json").read_text(encoding="utf-8")),
        data_objects={},
        objects=(),
        profile_layer={"extensions": [EXTENSION_ID], "presets": [PRESET_KEY]},
        presets={PRESET_KEY: PRESET},
    ))
```

**Presets and profiles.** A member is accepted only under a preset that contains the extension; under any other it is
undeclared, a 400. The extension brings that preset (`presets`, a definition as a preset file states it; a real one is a
YAML file in `rpp/schema/`, as [rri-preset.yaml](../../src/extensions/rri/rpp/schema/rri-preset.yaml)), and any profiles
that constrain it (`profiles`). How they combine is in
[RPP presets and profiles](../agents/architecture.project.md#rpp-presets-and-profiles).

### 3. Map it to each backend

The extension names no backend. Each backend that holds it lists its part in its own catalogue,
`src/registry_adapter/<backend>/extensions/__init__.py`, by extension id, as a plain string:

```python
PARTS = {
    "org.example.colour": "registry_adapter.epp.extensions.colour",
}
```

An extension that `rpp_extensions` names and the configured backend has no part of stops the app at start.
[test_backend_extension_catalogues.py](../../tests/unit/test_backend_extension_catalogues.py) checks each key against the
`EXTENSION_ID` of its extension; add the backend to its `CATALOGUES` if it is not there yet. A part works on the typed value
of the core, never on JSON, through a hook per object (`MEMBERS`), which the object's gateway calls in its commands.

**EPP.** The part names the EPP extensions it is built on (`EPP_EXTENSIONS`, each an `EppExtension` with its URI and default
prefix), which the login names when the server offers them. Nothing is configured: `rpp_epp_ns_map` only overrides a
prefix. A hook has `read(epp)` (the value of an INFO's reply, the empty value without one), `create(value)` and
`update(change)` (`ExtensionChange(before, after)`), each giving xsdata elements for the command's `<extension>`. A value the
EPP extension cannot state raises `UnsupportedFeature`, answered before anything is sent; a server whose greeting lacks the
EPP extension answers 501 per request. The example's part is [epp_part.py](../../tests/helper/colour/epp_part.py):

<!-- excerpt tests/helper/colour/epp_part.py -->
```python
COLOUR = EppExtension(uri="urn:example:colour-1.0", prefix="colour")
NAMESPACE = COLOUR.uri

EPP_EXTENSIONS = (COLOUR,)
```

<!-- excerpt tests/helper/colour/epp_part.py -->
```python
MEMBERS = {"domainName": ColourHook(), "contact": ColourHook(), "host": ColourHook()}
```

EPP updates by difference, so a full update that restates the value read sends no update. A part with objects, processes or
handlers of its own also has `gateways(client, ns_map, parts)`. The EPP adapter is item 9 of
[Request lifecycle](../agents/architecture.project.md#request-lifecycle).

**RRI.** A hook has `read(info_data)` and `fields(value)`: the fields of the command's xsdata class that state the value,
a list field joined to the command's own. RRI updates by replacement, so `fields` states the whole value every time.
Real ones: the member of a contact,
[verification/contact_members.py](../../src/registry_adapter/rri/extensions/verification/contact_members.py), and the
request contacts of a domain, [rri/domain_members.py](../../src/registry_adapter/rri/extensions/rri/domain_members.py).
A part may also have `gateways(client, parts)` and `MESSAGE_TYPES`.

**SQLite.** The SQLite backend holds none of the drafts' objects, only the demo planets, so it cannot hold a member of a
domain name. A member of a planet or a satellite has a part with `PART` (its tables) and `HOOKS` by object, each
`create`, `replace`, `change`, `read` and `delete` in the gateway's unit of work:
[planet_atmosphere/](../../src/registry_adapter/sqlite/extensions/planet_atmosphere/).

### 4. Configure it

A deployment names the extension's package in `rpp_extensions` and offers its preset in the server's profile
(`rpp_backend_profile.presets`, which the server's layer states in full). Both belong to the backend layer of
[config/](../../config/README.md), as [config/backends/rri.yaml](../../config/backends/rri.yaml) does for the RRI
extensions:

```yaml
rpp_extensions:
  - extensions.colour

rpp_backend_profile:
  extends: epp
  presets:
    - base
    - epp-compatible
    - colour
```

A change of keys reaches every configuration that states them, the deployment's templates too
([process.project.md](../agents/process.project.md#configurations)). The extension's paths, its definitions in the served
OpenAPI document and its preset in discovery follow from the registration; nothing else is wired by hand.

### 5. Test it

- **Unit tests** of the mapper (create, read, full update with and without the member, PATCH) and of each part's hooks,
  against the XML a command sends and a reply holds, as
  [test_epp_extension_parts.py](../../tests/unit/test_epp_extension_parts.py) does for the example's EPP part.
- **A wire test** that composes the app with `main.compose`, as a deployment does, with only the connection faked:
  [test_colour_extension_wire.py](../../tests/unit/test_colour_extension_wire.py). It covers the login, create, read under the
  extension's preset and outside it, a full update that changes the member and one that repeats the read, and a value the
  backend cannot state.
- **Integration cases** under `tests/integration/test_case_data/<group>/`, run against the live backends, with selectors on
  the profile leaves the extension adds: [Test data format](../agents/testing.project.md#test-data-format) and
  [Selectors](../agents/testing.project.md#selectors).
- **The checks** of [process.project.md](../agents/process.project.md#checks-before-done), in order.
