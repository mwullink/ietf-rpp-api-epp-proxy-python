# RPP SIDN EPP extension

Extension id: `nl.sidn.rpp.epp`, version 0.1.0. Schema: [sidn-epp-extension.schema.json](../../.spec/sidn-epp-extension.schema.json).
Preset: `nl.sidn.rpp.preset.sidn-epp-compatible`.

## Purpose

The extension carries the properties of the CIRA Fury-2.1 EPP extension
(`urn:ietf:params:xml:ns:fury-2.1`) on a domain name, a contact and a host.
It also carries the registry's own code of an error (the Fury `ciraCode`) in the error object.
It is held by the EPP backend only.

## The `properties` member

`properties` is an object. Each member name is a property key; each value is
one string.

```json
{ "properties": { "colour": "red" } }
```

## Error members

A request for which the extension is active gets two more members in the error
object of an error reply (core §9) when the EPP `result` has an `extValue` with
a `fury:ciraCode`:

```json
{ "type": "urn:ietf:params:rpp:error", "result": "02306", "reason": "Parameter value policy error",
  "registryCode": 8001, "registryReason": "Domain name is reserved" }
```

`registryCode` is the integer `ciraCode`. `registryReason` is the `reason` of the
same `extValue`, if it has one; it does not replace `reason`. Only the first
`extValue` is read. An `extValue` without a numeric `ciraCode` adds nothing, and a
request the extension is not active for does not get the members. There is no
published list of the codes.

## Mapping to EPP

| RPP | EPP |
|-----|-----|
| create: each key | `fury:create/fury:properties/fury:property` with `fury:key` and `fury:value` |
| update: key added or changed | `fury:add` with the new value, and `fury:rem` with the old value when it changed |
| update: key dropped | `fury:rem` with `fury:remAll` true |
| read | the first `fury:value` of each `fury:property` of `fury:info` |
| error: `registryCode` | `epp:extValue/epp:value/fury:ciraCode` of the error `result` |
| error: `registryReason` | `epp:extValue/epp:reason` |

An update that changes nothing sends no extension. Extra values of a property
in a reply are not shown.

## Server configuration

Name `extensions.sidn_epp` in `rpp_extensions` of the environment and add the
preset `sidn-epp-compatible`. The login of the EPP session then names the
Fury namespace.
