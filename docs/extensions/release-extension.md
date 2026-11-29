%%%
title = "Release Extension for the RESTful Provisioning Protocol (RPP)"
abbrev = "RPP Release"
area = "Applications and Real-Time"
workgroup = "Network Working Group"
submissiontype = "IETF"
keyword = ["RPP", "provisioning", "registry", "extension", "release"]
TocDepth = 4
date = 2026-11-29

[seriesInfo]
name = "Internet-Draft"
value = "draft-kowalik-rpp-release-00"
stream = "IETF"
status = "informational"

[[author]]
initials="P."
surname="Kowalik"
fullname="Pawel Kowalik"
organization = "DENIC"

%%%

.# Abstract

This document defines a private extension of the RESTful Provisioning Protocol (RPP) with a Process Object of the Domain Name Data Object, with which the sponsoring client releases a domain name to the server. The server then administers the domain name in place of a sponsoring client until a client takes it over by a transfer. The extension also defines a message type, which notifies the sponsoring client that a domain name was released.

{mainmatter}

# Introduction {#introduction}

This section states the purpose of the extension, the specifications it builds upon, and the reasons for the extension points it uses.

The RESTful Provisioning Protocol (RPP) is defined by [@!I-D.ietf-rpp-core], [@!I-D.ietf-rpp-data-objects], and [@!I-D.ietf-rpp-json]. This document follows the extension specification format of [@!I-D.wullink-rpp-extension-guidelines, section 9]. It builds on the message components extension [@!RPP-MESSAGES], whose Registry Notice Object its message type uses, and whose rules for the message types of a dependent extension apply to its message type.

A server can let the sponsoring client return a domain name to the server, which then administers the domain name in place of a sponsoring client, until a client takes it over by a transfer. The domain name stays registered. The base specifications define no operation for it: the Delete operation [@!I-D.ietf-rpp-data-objects, section 11.3.5] deletes the domain name, and a push transfer [@!I-D.ietf-rpp-data-objects, section 2.7.7] designates a client as the gaining client.

A domain name can also be released other than at the request of its sponsoring client, for example by the server at the request of the registrant. The base specifications define no message type for this event [@!I-D.ietf-rpp-data-objects, section 9.19], and a Service Notice Message Object carries no structured data.

This extension defines a Process Object for the release and a message type for the event. In which status of a domain name a server allows a release, and which data of the domain name a release removes or keeps, are matters of server policy and out of scope of this extension. Another extension can add data elements to the Process Object with which a client chooses how the server releases the domain name.

## Conventions and Terminology {#terminology}

The key words "MUST", "MUST NOT", "REQUIRED", "SHALL", "SHALL NOT", "SHOULD", "SHOULD NOT", "RECOMMENDED", "NOT RECOMMENDED", "MAY", and "OPTIONAL" in this document are to be interpreted as described in BCP 14 [@!RFC2119] [@!RFC8174] when, and only when, they appear in all capitals, as shown here.

Terms of the RPP data model, such as Data Object, Component Object, Process Object, data element, cardinality, mutability, Identifier, Unique Identifier, Reference, Owner Data Object, This Object, and message type, are used as defined in [@!I-D.ietf-rpp-data-objects]. The terms Extension Mapper (`rpp:extends`) and Effective Schema are used as defined in [@!I-D.ietf-rpp-json]. The message components extension is the extension `io.github.pawel-kow.rpp.messages` [@!RPP-MESSAGES], and the term dependent extension is used as defined there.

The following term is used in this document:

Released domain name
: A domain name that the server administers in place of a sponsoring client after a release (#release-process), until a client becomes its sponsoring client by a transfer.

## Choice of Extension Points {#choice}

This section is non-normative.

The release of a domain name is defined as a new Process Object of the Domain Name Data Object, the Release Process Object (#release-process), and not as an operation of the Domain Name Data Object. The base specifications map no operation of a Data Object beyond the uniform interface to an endpoint [@!I-D.ietf-rpp-core, section 16.1], and the Delete operation takes no input, so that a delete that carries data needs a new process [@!I-D.ietf-rpp-core, section 16.1.4]. A release is not a push transfer either: it designates no gaining client, and the server is not a client.

The Release Process Object has no data element of its own. A choice that only some servers offer, such as whether the name servers of the domain name are kept, is left to an extension that adds a data element to it, so that a server without that choice offers the release without it.

The event is defined as a message type that extends the Base Message Object [@!I-D.ietf-rpp-data-objects, section 9.19.1], as [@!I-D.ietf-rpp-data-objects, section 5] recommends for extensions. The message is about one domain name, which the Object Type and the Object Identifier of the Base Message Object name. The notices of the registry about the release are Registry Notice Objects of the message components extension, so that a client reads them in the same form as in the message types of other extensions.

The extension is a dependent extension of the message components extension, which states how its message type becomes part of the Message Data Object and of the `data` property of its JSON representation.

# Extension Overview {#overview}

This section identifies the extension.

| Field                | Value |
| -------------------- | ----- |
| Name                 | RPP Release |
| Identifier           | `io.github.pawel-kow.rpp.release` |
| Version              | 0.1.0 |
| RPP version          | [@!I-D.ietf-rpp-core], [@!I-D.ietf-rpp-data-objects], [@!I-D.ietf-rpp-json] |
| Schema `$id`         | <https://github.com/pawel-kow/ietf-rpp-api-epp-proxy-python/blob/main/.spec/release-extension.schema.json> |
| Changed base objects | `domainName`, `processes`, `message` |
| New objects          | `releaseProcess`, `domainReleaseMessage` |
Table: Extension Overview

A server that offers a preset with this extension MUST offer the message components extension `io.github.pawel-kow.rpp.messages` [@!RPP-MESSAGES] in the same preset, in version 0.1.0 or a later version with the same major version. The Domain Release Message Object (#domain-release-message) refers to its Registry Notice Object.

# External Data Types {#external-data-types}

None.

# Result Codes {#result-codes}

None. The extension uses the result codes of [@!I-D.ietf-rpp-core, section 18].

# Problem Details {#problem-details}

None.

# HTTP Headers {#http-headers}

None.

# Discovery Document {#discovery}

A server that supports the extension lists it in the `extensions` of its Discovery document with the values of (#overview), in each preset that contains it. It lists no object in `objects`.

# Updated Data Objects {#updated-data-objects}

This section states the additions of the extension to the Domain Name Data Object, the Processes Object, and the Message Data Object.

## Domain Name Data Object {#domain-name}

* Identifier: domainName

### Data Elements {#domain-name-data-elements}

None.

### Operations {#domain-name-operations}

None.

### Processes {#domain-name-processes}

The Domain Name Data Object supports, in addition to the Process Objects of [@!I-D.ietf-rpp-data-objects, section 11.4], the Process Object of (#new-process-objects).

## Processes Object {#processes}

* Identifier: processes

### Data Elements {#processes-data-elements}

The following data element is added to the Processes Object [@!I-D.ietf-rpp-data-objects, section 9.16], as it requires for the Process Objects that an extension defines.

* Release Processes
  * Identifier: releaseProcess
  * Cardinality: 0+
  * Mutability: read-only
  * Data Type: Aggregation[Release Process Object]
  * Direct Access: true
  * Description: The release processes initiated on the owning domain name.
  * Constraints: (None)

This data element appears only in the Processes Object of a Domain Name Data Object.

## Message Data Object {#message}

* Identifier: message

The message type of (#message-types) is a message type of a dependent extension. The Data of a message, the values of the Message Type parameter (`type`) of the Query operation, and the Read and Delete operations follow the rules of the message components extension for them [@!RPP-MESSAGES]. A server that supports the extension sends the notification of an event that the message type of (#message-types) describes as a message of that type.

# New Data Objects {#new-data-objects}

This section defines the message type of the extension. A server uses it as the Data (`data`) of a Message Data Object [@!I-D.ietf-rpp-data-objects, section 15]. In it, the Object Type (`objectType`) and the Object Identifier (`objectId`) of the Base Message Object are required.

| Identifier | Extends | Objects |
| ---------- | ------- | ------- |
| `domainReleaseMessage` | `baseMessage` | a domain name |
Table: Message Types of the Extension

## Message Types {#message-types}

### Domain Release Message Object {#domain-release-message}

* Name: Domain Release Message Object
* Identifier: domainReleaseMessage
* Extends: Base Message Object
* Description: Notification for the sponsoring client that a domain name was released to the server, which administers it in place of a sponsoring client.
* Data Elements:
  * Notices
    * Identifier: notices
    * Cardinality: 1+
    * Mutability: read-only
    * Data Type: Registry Notice Object [@!RPP-MESSAGES]
    * Description: The notices of the registry about the event that the message reports.
    * Constraints: (None)

The Object Type (`objectType`) is `domainName`, and the Object Identifier (`objectId`) is the name of the domain name.

# Updated Process Objects {#updated-process-objects}

None.

# New Process Objects {#new-process-objects}

This section defines the Process Object that the extension introduces. Its Owner Data Object is the Domain Name Data Object.

## Release Process Object {#release-process}

* Name: Release Process Object
* Identifier: releaseProcess
* Unique Identifier: processId
* Extends: Base Process Object
* Description: Represents the release of a domain name by its sponsoring client to the server, which then administers the domain name in place of a sponsoring client. Creating this object releases the domain name.
* Data Elements: (None)

An extension can add data elements to the Release Process Object with which a client states how the server releases the domain name. A data element that an extension adds applies only under a preset that contains that extension.

### Operations {#release-process-operations}

#### Create {#release-process-create}

* Identifier: create

The Create operation releases a domain name.

* Input:
  * Reference: Owner Data Object
  * Object: Release Process Object
* Output:
  * Object: Release Process Object
* Authorisation:
  * Only the sponsoring client is authorised to perform this operation.

The release is completed immediately. The client is then no longer the sponsoring client of the domain name. A client becomes the sponsoring client of a released domain name by a transfer request [@!I-D.ietf-rpp-data-objects, section 10.1.1.1].

The release keeps the name servers of the domain name, which are its Nameservers (`nameservers`) or the `ns` records of its DNS Data (`dns`), unless an extension that the preset of the request contains, or the policy of the server, states otherwise. Which other data of the domain name the release removes or keeps, such as its authorisation information, its contacts, or its DNSSEC data, is a matter of server policy.

The server MUST reject a Create that its policy does not allow, for example for a status of the domain name or for a domain name that is locked against changes through the protocol.

The response to the Create informs the client of the release. When a domain name is released other than by a Create of its sponsoring client, for example by the server at the request of the registrant, the server informs the sponsoring client with a message whose Data is a Domain Release Message Object (#domain-release-message). A client can also receive a Domain Release Message Object for a domain name that it released itself.

The Read, Update, and Delete operations are not supported.

# Endpoints {#endpoints}

This section lists the endpoint that results from the new Process Object, derived by the rules of [@!I-D.ietf-rpp-core, section 16.1]. The `plural()` function applied to the Identifier `releaseProcess` gives the path segment `releaseProcesses`. This section is non-normative.

| Operation                                      | HTTP Method | URL path                                                  |
| ---------------------------------------------- | ----------- | --------------------------------------------------------- |
| Release: create                                | POST        | /domainNames/{id}/processes/releaseProcesses              |
Table: Endpoints of the Process Object

A server that assigns no Process ID exposes no process resource. It responds to a Create of the Release Process Object with HTTP status code 200 (OK) and without a `Location` header field [@!I-D.ietf-rpp-core, section 16.1.4].

The message type of the extension adds no endpoints: a client retrieves it at the messages endpoint [@!I-D.ietf-rpp-core, section 16.10] and selects it with the `type` query parameter.

Example Release create request:

```http
POST /domainNames/foo.example/processes/releaseProcesses HTTP/1.1
Host: rpp.example
Authorization: Bearer <token>
Accept: application/rpp+json
Content-Type: application/rpp+json
RPP-Cltrid: ABC-12351
Content-Length: 33
```

Example Release create response:

```http
HTTP/1.1 200 OK
Date: Sat, 14 Nov 2026 12:00:00 GMT
Content-Type: application/rpp+json
RPP-Svtrid: XYZ-12351
RPP-Cltrid: ABC-12351
RPP-Code: 01000
```

Example request for the oldest message about the release of a domain name:

```http
GET /messages?type=domainReleaseMessage HTTP/1.1
Host: rpp.example
Authorization: Bearer <token>
Accept: application/rpp+json
RPP-Cltrid: ABC-12353
```

# JSON Schema {#json-schema}

This section defines the JSON representation of the new and updated objects, following the rules of [@!I-D.ietf-rpp-json, section 4] and the Extension Framework of [@!I-D.ietf-rpp-json, section 7].

The extension defines one JSON Schema document, <https://github.com/pawel-kow/ietf-rpp-api-epp-proxy-python/blob/main/.spec/release-extension.schema.json>. Every definition of the extension has the prefix `ext.release.`. It refers to the Registry Notice Object of the message components extension by its name, `#/$defs/ext.messages.registryNotice.read` [@!RPP-MESSAGES].

An extension that adds a data element to the Release Process Object maps its sub-schemas to the definitions `ext.release.releaseProcess.create` and `ext.release.releaseProcess.read`, named by the `$id` of the schema document of this extension and the pointer of the definition.

## Extension Mapping {#extension-mapping}

The Extension Mapper maps the base definition of the Processes Object to the definition of the extension:

```json
{
  "rpp:extends": {
    "#/$defs/processes.read": "#/$defs/ext.release.processes.read"
  }
}
```

The key of the Extension Mapper and the `$ref` values refer to the base definitions by their keys in the shared `$defs` object [@!I-D.ietf-rpp-json, section 4.10], because the JSON Schema document of the base specifications has no `$id` yet.

The schema document states the Name, Identifier, and Version of (#overview) in the property `rpp:extension`. The New objects are a Process Object and a message type, and `objects` names only Data Objects:

```json
{
  "rpp:extension": {
    "name": "RPP Release",
    "id": "io.github.pawel-kow.rpp.release",
    "version": "0.1.0",
    "objects": []
  }
}
```

## Message Type Mapping {#message-type-mapping}

The schema document maps the Identifier of the message type of the extension to its definition in the member `rpp:messages`, as the message components extension defines for a dependent extension [@!RPP-MESSAGES]:

```json
{
  "rpp:messages": {
    "domainReleaseMessage": "#/$defs/ext.release.domainReleaseMessage.read"
  }
}
```

## Processes Object {#json-processes}

Read response schema:

<!-- definition ext.release.processes.read -->
```json
{
  "$defs": {
    "ext.release.processes.read": {
      "type": "object",
      "properties": {
        "releaseProcess": {
          "type": "array",
          "items": { "$ref": "#/$defs/ext.release.releaseProcess.reference" },
          "readOnly": true
        }
      }
    }
  }
}
```

## Release Process Object {#json-release-process}

### Create

Create request schema:

<!-- definition ext.release.releaseProcess.create -->
```json
{
  "$defs": {
    "ext.release.releaseProcess.create": {
      "type": "object",
      "properties": {
        "@type": { "type": "string", "const": "releaseProcess" }
      },
      "required": ["@type"]
    }
  }
}
```

Response schema of the Create operation:

<!-- definition ext.release.releaseProcess.read -->
```json
{
  "$defs": {
    "ext.release.releaseProcess.read": {
      "type": "object",
      "properties": {
        "@type": { "type": "string", "const": "releaseProcess", "readOnly": true },
        "processId": { "type": "string", "readOnly": true }
      },
      "required": ["@type"]
    }
  }
}
```

### Reference

<!-- definition ext.release.releaseProcess.reference -->
```json
{
  "$defs": {
    "ext.release.releaseProcess.reference": {
      "type": "object",
      "properties": {
        "@type": { "type": "string", "const": "releaseProcess" },
        "processId": { "type": "string", "readOnly": true }
      },
      "required": ["@type", "processId"]
    }
  }
}
```

## Message Types {#json-message-types}

The message type repeats the data elements that it inherits as top-level properties [@!I-D.ietf-rpp-json, section 6.2.16].

Domain Release Message Object:

<!-- definition ext.release.domainReleaseMessage.read -->
```json
{
  "$defs": {
    "ext.release.domainReleaseMessage.read": {
      "type": "object",
      "properties": {
        "@type": { "type": "string", "const": "domainReleaseMessage", "readOnly": true },
        "objectType": { "type": "string", "const": "domainName", "readOnly": true },
        "objectId": { "type": "string", "readOnly": true },
        "notices": { "type": "array", "minItems": 1, "items": { "$ref": "#/$defs/ext.messages.registryNotice.read" }, "readOnly": true }
      },
      "required": ["@type", "objectType", "objectId", "notices"]
    }
  }
}
```

# Examples {#examples}

This section is non-normative.

## Release {#examples-release}

Example release create request:

<!-- example valid releaseProcess.create -->
```json
{
    "@type": "releaseProcess"
}
```

Example release create response:

<!-- example valid releaseProcess.read -->
```json
{
    "@type": "releaseProcess"
}
```

## Messages {#examples-messages}

Example message read response with a Domain Release Message Object:

<!-- example valid message.read -->
```json
{
    "@type": "message",
    "id": "3a6c8e10-4f2b-4d71-b5e3-9c0d1e2f3a74",
    "creationDate": "2026-12-07T10:15:00Z",
    "status": "queued",
    "data": {
        "@type": "domainReleaseMessage",
        "objectType": "domainName",
        "objectId": "foo.example",
        "notices": [
            {
                "@type": "registryNotice",
                "code": "1001",
                "text": "The domain name was released at the request of the registrant"
            }
        ]
    }
}
```

## Invalid Examples {#examples-invalid}

Example release create request with a Process ID, which only the server assigns:

<!-- example invalid releaseProcess.create -->
```json
{
    "@type": "releaseProcess",
    "processId": "1"
}
```

Example message read response with a Domain Release Message Object without notices:

<!-- example invalid message.read -->
```json
{
    "@type": "message",
    "id": "3a6c8e10-4f2b-4d71-b5e3-9c0d1e2f3a75",
    "creationDate": "2026-12-07T10:15:00Z",
    "status": "queued",
    "data": {
        "@type": "domainReleaseMessage",
        "objectType": "domainName",
        "objectId": "foo.example",
        "notices": []
    }
}
```

# IANA Considerations {#iana}

This document has no IANA actions. The extension is a private extension [@!I-D.wullink-rpp-extension-guidelines, section 10], and its Identifier is formed by reverse domain name notation [@!I-D.wullink-rpp-extension-guidelines, section 7] under the domain `pawel-kow.github.io`.

For a standardised version of the extension, the following entries would be registered in the RPP Data Object Registry [@!I-D.ietf-rpp-data-objects].

Object: processes (additions)

Data Elements

| Element Identifier | Element Name      | Card. | Mutability | Data Type                           | Description                                                |
| ------------------ | ----------------- | ----- | ---------- | ----------------------------------- | ---------------------------------------------------------- |
| releaseProcess     | Release Processes | 0+    | read-only  | Aggregation[Release Process Object] | The release processes initiated on the owning domain name. |

Object: releaseProcess

Object Name: Release Process Object

Object Type: Process

Extends: baseProcess

Description: Represents the release of a domain name by its sponsoring client to the server.

Reference: [This-ID]

Data Elements: (None)

Operations: create. Input Data Elements: (None). Parameters: (None).

Object: domainReleaseMessage

Object Name: Domain Release Message Object

Object Type: Component

Extends: baseMessage

Description: Notification for the sponsoring client that a domain name was released to the server, which administers it in place of a sponsoring client.

Reference: [This-ID]

Data Elements

| Element Identifier | Element Name | Card. | Mutability | Data Type | Description |
| ------------------ | ------------ | ----- | ---------- | --------- | ----------- |
| notices | Notices | 1+ | read-only | Registry Notice Object | The notices of the registry about the event that the message reports. |

# Security Considerations {#security}

The extension inherits the authentication and authorisation services of the objects it extends [@!I-D.wullink-rpp-extension-guidelines, section 12]. Only the sponsoring client is authorised to release a domain name, and a server queues a Domain Release Message Object for the sponsoring client of the domain name only.

A release cannot be undone by the client that requested it. The client is no longer the sponsoring client (#release-process-create), and becomes it again only by a transfer request with authorisation information that the registrant provides. A release whose server policy, or an extension, removes data of the domain name, such as its name servers or its DNSSEC data, can change how the domain name resolves.

# Privacy Considerations {#privacy}

The Release Process Object carries no personal data. The data of the registrants that a release keeps by the policy of the server is held by the server without a sponsoring client.

The message type names a domain name and carries no contact information. The privacy considerations of the Registry Notice Object [@!RPP-MESSAGES] apply to its notices.

# Internationalisation Considerations {#i18n}

None.

{removeInRFC="true"}
{toc="exclude"}
# Changes History

{toc="exclude"}
{numbered="false"}
## 0.1.0

* initial version: the release process object, its data element of the processes object, and the domain release message type, moved from the extension de.denic.rpp.rri 0.3.0 without the data element keepNameservers #263

{backmatter}

<reference anchor="RPP-MESSAGES" target="https://github.com/pawel-kow/ietf-rpp-api-epp-proxy-python/blob/main/docs/extensions/messages-extension.md">
  <front>
    <title>Message Components Extension for the RESTful Provisioning Protocol (RPP)</title>
    <author initials="P." surname="Kowalik" fullname="Pawel Kowalik"/>
    <date year="2026" month="November"/>
  </front>
</reference>
