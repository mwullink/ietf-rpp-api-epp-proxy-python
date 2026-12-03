"""The extensions the EPP backend holds: the module of its part of each, by extension id (the `EXTENSION_ID` of the
extension). Plain strings, so that importing this imports no extension, and a deployment loads only the parts of the
extensions it configures. An extension of `rpp_extensions` that is not here stops the app at start.

A part (`registry_adapter.epp.extensions.<name>`) maps its RPP extension onto EPP extensions (RFC 5730 §2.7), see
`registry_adapter.epp.extension_part`. `sidn_epp` is held."""

PARTS = {"nl.sidn.rpp.epp": "registry_adapter.epp.extensions.sidn_epp"}
