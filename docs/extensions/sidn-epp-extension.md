# RPP SIDN EPP extension

Extension id: `nl.sidn.rpp.epp`, version 0.1.0. Schema: [sidn-epp-extension.schema.json](../../.spec/sidn-epp-extension.schema.json).
Preset: `nl.sidn.rpp.preset.sidn-epp-compatible`.

## Purpose

The extension carries the properties of the CIRA Fury-2.1 EPP extension
(`urn:ietf:params:xml:ns:fury-2.1`) on a domain name, a contact and a host.
It is held by the EPP backend only.

## The `properties` member

`properties` is an object. Each member name is a property key; each value is
one string.

```json
{ "properties": { "colour": "red" } }
```

## Mapping to EPP

| RPP | EPP |
|-----|-----|
| create: each key | `fury:create/fury:properties/fury:property` with `fury:key` and `fury:value` |
| update: key added or changed | `fury:add` with the new value, and `fury:rem` with the old value when it changed |
| update: key dropped | `fury:rem` with `fury:remAll` true |
| read | the first `fury:value` of each `fury:property` of `fury:info` |

An update that changes nothing sends no extension. Extra values of a property
in a reply are not shown.

## Server configuration

Name `extensions.sidn_epp` in `rpp_extensions` of the environment and add the
preset `sidn-epp-compatible`. The login of the EPP session then names the
Fury namespace.
