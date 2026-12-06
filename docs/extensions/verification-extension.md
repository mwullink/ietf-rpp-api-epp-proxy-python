%%%
title = "Verification Extension for the RESTful Provisioning Protocol (RPP)"
abbrev = "RPP Verification"
area = "Applications and Real-Time"
workgroup = "Network Working Group"
submissiontype = "IETF"
keyword = ["RPP", "provisioning", "registry", "extension", "verification", "NIS2"]
TocDepth = 4
date = 2026-11-29

[seriesInfo]
name = "Internet-Draft"
value = "draft-kowalik-rpp-verification-00"
stream = "IETF"
status = "informational"

[[author]]
initials="P."
surname="Kowalik"
fullname="Pawel Kowalik"
organization = "DENIC"

%%%

.# Abstract

This document defines a private extension of the RESTful Provisioning Protocol (RPP) with which the sponsoring client states the verifications of the contact information of a contact that it performed, as a registry can require of its clients, for example under the Directive (EU) 2022/2555 (NIS2). The extension adds these verifications to the Contact Data Object, and defines a Process Object of the Domain Name Data Object with which a client reads the verification of the holders of a domain name that the server requires, with its deadlines. It also defines message types, which notify the sponsoring client of the status of a domain name that the server decided, and of the contacts for which it requires verification information.

{mainmatter}

# Introduction {#introduction}

This section states the purpose of the extension, the specifications it builds upon, and the reasons for the extension points it uses.

The RESTful Provisioning Protocol (RPP) is defined by [@!I-D.ietf-rpp-core], [@!I-D.ietf-rpp-data-objects], and [@!I-D.ietf-rpp-json]. This document follows the extension specification format of [@!I-D.wullink-rpp-extension-guidelines, section 9]. It builds on the message components extension [@!RPP-MESSAGES], whose Component Objects its message types use, and whose rules for the message types of a dependent extension apply to its message types.

A registry can require its clients to verify the contact information of the holders of domain names, such as their names, their postal addresses, their email addresses, and their telephone numbers, and to report each verification to the registry. The Directive (EU) 2022/2555 (NIS2) [@NIS2, Article 28] requires the registries of top-level domain names and the entities that provide domain name registration services to have procedures, including procedures to verify, that ensure that the registration data that they hold is accurate and complete. A client then states each verification of a contact, with the claims verified, its result, its evidence, and its method. After an assessment of the risk of a domain name, the server can set deadlines by which verification information for its holders must be provided, after which it places the domain name on hold or deletes it. The base specifications define no data element for the verification of a contact and no object for the deadlines.

This extension defines a data element of the Contact Data Object for the verifications, a Process Object of the Domain Name Data Object for the verification that the server requires, and message types for the notifications about it. Which claims, evidence, methods, and trust frameworks a server accepts, how many verifications it holds per contact, and when it requires verification information are matters of server policy. A profile can constrain them to the values of a registry.

## Conventions and Terminology {#terminology}

The key words "MUST", "MUST NOT", "REQUIRED", "SHALL", "SHALL NOT", "SHOULD", "SHOULD NOT", "RECOMMENDED", "NOT RECOMMENDED", "MAY", and "OPTIONAL" in this document are to be interpreted as described in BCP 14 [@!RFC2119] [@!RFC8174] when, and only when, they appear in all capitals, as shown here.

Terms of the RPP data model, such as Data Object, Component Object, Process Object, data element, cardinality, mutability, Identifier, Unique Identifier, Reference, Owner Data Object, This Object, and message type, are used as defined in [@!I-D.ietf-rpp-data-objects]. The terms Extension Mapper (`rpp:extends`) and Effective Schema are used as defined in [@!I-D.ietf-rpp-json]. The terms Profile and Preset are used as defined in [@!I-D.ietf-rpp-data-objects]. The message components extension is the extension `io.github.pawel-kow.rpp.messages` [@!RPP-MESSAGES], and the term dependent extension is used as defined there.

The following terms are used in this document:

Holder
: A contact that holds a domain name: its Registrant (`registrant`), and each contact of its Contacts (`contacts`) with the label `registrant`, where the policy of the server allows a domain name more than one holder.

Claim
: An item of the contact information of a contact whose accuracy a verification establishes, such as its name or its postal address.

Trust framework
: A set of rules under which a verification is performed, which states the evidence and the methods that a verification can rely on.

## Choice of Extension Points {#choice}

This section is non-normative.

The verification information of a contact is a data element of the Contact Data Object, the Verifications (`verifications`), whose Data Type is a new Component Object, the Verification Information Object (#verification-information). It describes the contact, not a domain name, and a client provides it with the contact in the Create and Update operations, where the server takes it.

The verification that the server requires for a domain name is a new Process Object of the Domain Name Data Object, the Verification Process Object (#verification-process), and not a data element of the domain name: the server starts and ends it, for example after a risk assessment, it has deadlines, and a client completes it through the Contact Data Objects of the holders and not with an operation on the domain name. A client can therefore only read it.

The values of the Claims, the Evidence, the Method, and the Trust Framework, and the number of verifications of a contact, are not enumerated by this extension. They differ between registries and between the regulations that a registry follows. A server states its values in its policy, and a profile that constrains the extension can state them as enumerations, so that a client can validate a request before it sends it. The Result has two values, `success` and `failed`, for every registry.

The notifications are defined as message types that extend the Base Message Object [@!I-D.ietf-rpp-data-objects, section 9.19.1], as [@!I-D.ietf-rpp-data-objects, section 5] recommends for extensions. Each is about one object, which the Object Type and the Object Identifier of the Base Message Object name. The other objects that a notification names are Object Reference Objects and Dated Object Reference Objects, and its notices are Registry Notice Objects of the message components extension, so that a client reads them in the same form as in the message types of other extensions.

The extension is a dependent extension of the message components extension, which states how its message types become part of the Message Data Object and of the `data` property of its JSON representation.

# Extension Overview {#overview}

This section identifies the extension.

| Field                | Value |
| -------------------- | ----- |
| Name                 | RPP Verification |
| Identifier           | `io.github.pawel-kow.rpp.verification` |
| Version              | 0.1.0 |
| RPP version          | [@!I-D.ietf-rpp-core], [@!I-D.ietf-rpp-data-objects], [@!I-D.ietf-rpp-json] |
| Schema `$id`         | <https://github.com/pawel-kow/ietf-rpp-api-epp-proxy-python/blob/main/.spec/verification-extension.schema.json> |
| Changed base objects | `contact`, `domainName`, `processes`, `message` |
| New objects          | `verificationInformation`, `holderVerification`, `verificationProcess`, `domainStatusMessage`, `contactVerificationMessage` |
Table: Extension Overview

A server that offers a preset with this extension MUST offer the message components extension `io.github.pawel-kow.rpp.messages` [@!RPP-MESSAGES] in the same preset, in version 0.1.0 or a later version with the same major version. The message types of (#message-types) refer to its Component Objects.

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

This section states the additions of the extension to the Contact Data Object, the Domain Name Data Object, the Processes Object, and the Message Data Object.

## Contact Data Object {#contact}

* Identifier: contact

### Data Elements {#contact-data-elements}

The following data element is added to the Contact Data Object.

* Verifications
  * Identifier: verifications
  * Cardinality: 0+
  * Mutability: read-write
  * Data Type: Verification Information Object
  * Description: The verifications of the contact information that the sponsoring client performed, each with the claims verified, its result, and how it was performed.
  * Constraints:
    * Two entries MUST NOT be equal.
    * The number of entries MUST NOT exceed the maximum that the policy of the server sets.
    * The combination of the Claims, the Evidence, the Method, and the Trust Framework of each entry MUST be one that the policy of the server allows.

The Create, Read, and Update operations [@!I-D.ietf-rpp-data-objects, section 12.3] process the Verifications as any other read-write data element. The server MUST reject a Create or Update whose Verifications do not satisfy these constraints or the constraints of (#verification-information). The Read response contains every data element of each Verification Information Object, so that a full update that repeats the Verifications of a Read is valid. A server MUST NOT return the Verifications in a response to a client other than the sponsoring client of the contact.

A full update [@!I-D.ietf-rpp-core, section 16.8] replaces the Verifications of the contact with those of the request, and a full update without Verifications removes them, when the preset of the request contains the extension. A preset that does not contain the extension does not declare the Verifications, so that a client cannot send them. A server MUST NOT change the Verifications of a contact on a full update whose preset does not contain the extension.

A Read can contain an entry that the server no longer accepts in a Create or Update, for example with a value that its policy has ceased to support. A client that changes a contact with such an entry and keeps the entry uses a partial update [@!I-D.ietf-rpp-core, section 16.8] that does not change the Verifications, which leaves them as they are.

A change of the Verifications of a holder can change the status of the domain names that it holds, see (#verification-process). The server informs the sponsoring client of the result with a Domain Status Message Object (#domain-status-message).

### Operations {#contact-operations}

None.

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

* Verification Processes
  * Identifier: verificationProcess
  * Cardinality: 0+
  * Mutability: read-only
  * Data Type: Aggregation[Verification Process Object]
  * Direct Access: true
  * Description: The verification processes of the owning domain name.
  * Constraints: (None)

This data element appears only in the Processes Object of a Domain Name Data Object.

## Message Data Object {#message}

* Identifier: message

The message types of (#message-types) are message types of a dependent extension. The Data of a message, the values of the Message Type parameter (`type`) of the Query operation, and the Read and Delete operations follow the rules of the message components extension for them [@!RPP-MESSAGES]. A server that supports the extension sends the notification of an event that a message type of (#message-types) describes as a message of that type.

# New Data Objects {#new-data-objects}

This section defines the Component Objects and the message types that the extension introduces.

## Verification Information Object {#verification-information}

* Name: Verification Information Object
* Identifier: verificationInformation
* Description: A record of a verification of the contact information of a contact, as the server requires it of the sponsoring client: which claims were verified, with which result, when, and by which evidence and method, under which trust framework.
* Data Elements:
  * Claims
    * Identifier: claims
    * Cardinality: 1+
    * Mutability: read-write
    * Data Type: String
    * Description: The claims of the contact information that were verified, for example `name` (the name of the contact), `address` (its postal address), `email` (its email address), or `phone` (its telephone number), which are the items of contact information that [@NIS2, Article 28(1)] names.
    * Constraints:
      * Each value MUST contain at least one character. Values are case-sensitive.
      * The values MUST be distinct.
      * Each value MUST be one that the policy of the server supports.
  * Result
    * Identifier: result
    * Cardinality: 1
    * Mutability: read-write
    * Data Type: String
    * Description: The result of the verification.
    * Constraints:
      * The value MUST be `success` or `failed`.
  * Reference
    * Identifier: reference
    * Cardinality: 0-1
    * Mutability: read-write
    * Data Type: String
    * Description: An identifier of the verification in the records of the sponsoring client, for example the identifier of an audit record or a ticket.
    * Constraints:
      * The value MUST contain at least one character.
  * Date
    * Identifier: date
    * Cardinality: 0-1
    * Mutability: read-write
    * Data Type: Timestamp
    * Description: The date and time of the verification.
    * Constraints: (None)
  * Evidence
    * Identifier: evidence
    * Cardinality: 0-1
    * Mutability: read-write
    * Data Type: String
    * Description: The kind of evidence on which the verification is based, for example `idcard` (an identity card), `passport`, `company_register` (an entry in a register of companies), or `email_ver_transaction_log` (the record of a verification of an email address).
    * Constraints:
      * The value MUST contain at least one character. Values are case-sensitive.
      * The value MUST be one that the policy of the server supports.
  * Method
    * Identifier: method
    * Cardinality: 0-1
    * Mutability: read-write
    * Data Type: String
    * Description: The method of the verification, for example `auth` (an electronic identification), `physical_document` (the inspection of a physical document), `pvr` (a verification by video), or `reachability` (a test of reachability).
    * Constraints:
      * The value MUST contain at least one character. Values are case-sensitive.
      * The value MUST be one that the policy of the server supports.
  * Trust Framework
    * Identifier: trustFramework
    * Cardinality: 0-1
    * Mutability: read-write
    * Data Type: String
    * Description: The trust framework whose rules the verification follows.
    * Constraints:
      * The value MUST contain at least one character. Values are case-sensitive.
      * The value MUST be one that the policy of the server supports.

In the input of the Create and Update operations of a Contact Data Object, every data element of the Verification Information Object is REQUIRED. The output of an operation contains only the Claims and the Result where (#verification-process-read) says so.

A client MUST accept, in a response, any value of the Claims, the Evidence, the Method, or the Trust Framework, including one that the policy of the server does not support in a request.

The example values of the Evidence, the Method, and the Trust Framework follow the vocabulary of OpenID Connect for Identity Assurance [@OIDC-IDA] and the predefined values of its schema definition [@OIDC-IDA-SCHEMA]. A server MAY support values of that vocabulary, so that a client that verifies contacts under it can state its verifications without a translation.

## Holder Verification Object {#holder-verification}

* Name: Holder Verification Object
* Identifier: holderVerification
* Description: The verification information of one holder of a domain name, as a Verification Process Object (#verification-process) shows it.
* Data Elements:
  * Holder
    * Identifier: holder
    * Cardinality: 0-1
    * Mutability: read-only
    * Data Type: Aggregation[Contact Data Object]
    * Description: The holder.
    * Constraints:
      * The value MUST be present in a response to the sponsoring client and MUST NOT be present in a response to another client.
  * Verifications
    * Identifier: verifications
    * Cardinality: 0+
    * Mutability: read-only
    * Data Type: Verification Information Object
    * Description: The Verifications (`verifications`) of the holder (#contact-data-elements).
    * Constraints: (None)

## Message Types {#message-types}

This section defines the message types of the extension. A server uses each of them as the Data (`data`) of a Message Data Object [@!I-D.ietf-rpp-data-objects, section 15]. In them, the Object Type (`objectType`) and the Object Identifier (`objectId`) of the Base Message Object are required.

| Identifier | Extends | Objects |
| ---------- | ------- | ------- |
| `domainStatusMessage` | `baseMessage` | a domain name |
| `contactVerificationMessage` | `baseMessage` | a contact |
Table: Message Types of the Extension

### Domain Status Message Object {#domain-status-message}

* Name: Domain Status Message Object
* Identifier: domainStatusMessage
* Extends: Base Message Object
* Description: Notification for the sponsoring client of the status of a domain name that the server decided after a request of the client, for example after a risk assessment, and of the deadlines to provide verification information.
* Data Elements:
  * Status
    * Identifier: status
    * Cardinality: 1+
    * Mutability: read-only
    * Data Type: Domain Name Status Object
    * Description: The status of the domain name.
    * Constraints: (None)
  * Holders
    * Identifier: holders
    * Cardinality: 1+
    * Mutability: read-only
    * Data Type: Object Reference Object [@!RPP-MESSAGES]
    * Description: The holders of the domain name that the notification concerns.
    * Constraints:
      * The Object Type of each entry MUST be `contact`.
  * Hold Deadline
    * Identifier: holdDeadline
    * Cardinality: 0-1
    * Mutability: read-only
    * Data Type: Timestamp
    * Description: The date and time by which verification information must be provided, after which the server places the domain name on hold.
    * Constraints: (None)
  * Deletion Deadline
    * Identifier: deletionDeadline
    * Cardinality: 0-1
    * Mutability: read-only
    * Data Type: Timestamp
    * Description: The date and time by which verification information must be provided, after which the server deletes the domain name.
    * Constraints: (None)
  * Notices
    * Identifier: notices
    * Cardinality: 0+
    * Mutability: read-only
    * Data Type: Registry Notice Object [@!RPP-MESSAGES]
    * Description: The notices of the registry about the event that the message reports.
    * Constraints: (None)

The Object Type (`objectType`) is `domainName`, and the Object Identifier (`objectId`) is the name of the domain name.

### Contact Verification Message Object {#contact-verification-message}

* Name: Contact Verification Message Object
* Identifier: contactVerificationMessage
* Extends: Base Message Object
* Description: Notification for the sponsoring client that verification information must be provided for a contact, to avoid that the domain names that refer to it are placed on hold or deleted.
* Data Elements:
  * Claims
    * Identifier: claims
    * Cardinality: 1+
    * Mutability: read-only
    * Data Type: String
    * Description: The claims of the contact to verify, for example `name`, `address`, `email`, or `phone`.
    * Constraints: (None)
  * Referenced Domain Names
    * Identifier: referencedDomains
    * Cardinality: 1
    * Mutability: read-only
    * Data Type: Integer
    * Description: The number of domain names that refer to the contact.
    * Constraints:
      * The value MUST NOT be negative.
  * Earliest Hold
    * Identifier: earliestHold
    * Cardinality: 0-1
    * Mutability: read-only
    * Data Type: Dated Object Reference Object [@!RPP-MESSAGES]
    * Description: The domain name that refers to the contact and that the server places on hold first, with the deadline for it.
    * Constraints:
      * The Object Type MUST be `domainName`.
  * Earliest Deletion
    * Identifier: earliestDeletion
    * Cardinality: 1
    * Mutability: read-only
    * Data Type: Dated Object Reference Object [@!RPP-MESSAGES]
    * Description: The domain name that refers to the contact and that the server deletes first, with the deadline for it.
    * Constraints:
      * The Object Type MUST be `domainName`.
  * Notices
    * Identifier: notices
    * Cardinality: 1+
    * Mutability: read-only
    * Data Type: Registry Notice Object [@!RPP-MESSAGES]
    * Description: The notices of the registry about the event that the message reports.
    * Constraints: (None)

The Object Type (`objectType`) is `contact`, and the Object Identifier (`objectId`) is the Handle ID of the contact.

# Updated Process Objects {#updated-process-objects}

None.

# New Process Objects {#new-process-objects}

This section defines the Process Object that the extension introduces. Its Owner Data Object is the Domain Name Data Object.

## Verification Process Object {#verification-process}

* Name: Verification Process Object
* Identifier: verificationProcess
* Unique Identifier: processId
* Extends: Base Process Object
* Description: Represents the verification of the holders of a domain name that the server requires, for example after a risk assessment of the domain name, with the deadlines by which verification information must be provided. The server starts and ends the process. A client provides the verification information in the Verifications (`verifications`) of the Contact Data Objects of the holders (#contact).

### Data Elements {#verification-process-data-elements}

* Hold Deadline
  * Identifier: holdDeadline
  * Cardinality: 0-1
  * Mutability: read-only
  * Data Type: Timestamp
  * Description: The date and time by which verification information must be provided, after which the server places the domain name on hold.
  * Constraints: (None)
* Deletion Deadline
  * Identifier: deletionDeadline
  * Cardinality: 0-1
  * Mutability: read-only
  * Data Type: Timestamp
  * Description: The date and time by which verification information must be provided, after which the server deletes the domain name.
  * Constraints: (None)
* Holders
  * Identifier: holders
  * Cardinality: 1+
  * Mutability: read-only
  * Data Type: Holder Verification Object
  * Description: The verification information of the holders of the domain name.
  * Constraints:
    * The entries MUST be in the order of the holders of the domain name: the Registrant (`registrant`) first, then the entries of the Contacts (`contacts`) labelled `registrant`, in their order.

A Verification Process Object has at least one of the Hold Deadline and the Deletion Deadline. The deadlines have the meaning of the Hold Deadline (`holdDeadline`) and the Deletion Deadline (`deletionDeadline`) of the Domain Status Message Object (#domain-status-message). A domain name has at most one Verification Process Object. The server ends it when it no longer requires verification information for the domain name.

The server informs the sponsoring client with a message whose Data is a Domain Status Message Object (#domain-status-message) when it decides the status of the domain name and when it sets the deadlines, and with a Contact Verification Message Object (#contact-verification-message) for each holder for which it requires verification information, with the claims to verify.

### Operations {#verification-process-operations}

#### Read {#verification-process-read}

* Identifier: read

The Read operation returns the deadlines and the verification information of the holders of a domain name.

* Input:
  * Reference: This Object
* Output:
  * Object: Verification Process Object
* Authorisation:
  * Sponsoring client:
    * Full object
  * Other client:
    * Without Object Authorisation:
      * Operation denied
    * With Object Authorisation:
      * The object without the Holder (`holder`) of each entry, and with only the Claims (`claims`) and the Result (`result`) of each Verification Information Object

The server MUST respond to a Read for a domain name for which it requires no verification information as for a Process Object that does not exist. The server MUST NOT return to a client other than the sponsoring client the Holder of an entry, or a data element of a Verification Information Object other than the Claims and the Result.

The Create, Update, and Delete operations are not supported.

# Endpoints {#endpoints}

This section lists the endpoint that results from the new Process Object, derived by the rules of [@!I-D.ietf-rpp-core, section 16.1]. The `plural()` function applied to the Identifier `verificationProcess` gives the path segment `verificationProcesses`. This section is non-normative.

| Operation                                      | HTTP Method | URL path                                                  |
| ---------------------------------------------- | ----------- | --------------------------------------------------------- |
| Verification: read                             | GET         | /domainNames/{id}/processes/verificationProcesses/latest  |
Table: Endpoints of the Process Object

A server that assigns no Process ID serves the Read of a Verification Process Object at `latest` only.

The Verifications of the Contact Data Object do not have Direct Access and add no endpoints. The message types of the extension add no endpoints either: a client retrieves them at the messages endpoint [@!I-D.ietf-rpp-core, section 16.10] and selects them with the `type` query parameter.

Example Verification read request of another client with Object Authorisation:

```http
GET /domainNames/foo.example/processes/verificationProcesses/latest HTTP/1.1
Host: rpp.example
Authorization: Bearer <token>
Accept: application/rpp+json
RPP-Cltrid: ABC-12350
RPP-Authorization: authinfo value=QWJjMjM0NTY3OA==
```

Example request for the oldest message about the status of a domain name or the verification of a contact:

```http
GET /messages?type=domainStatusMessage&type=contactVerificationMessage HTTP/1.1
Host: rpp.example
Authorization: Bearer <token>
Accept: application/rpp+json
RPP-Cltrid: ABC-12347
```

# JSON Schema {#json-schema}

This section defines the JSON representation of the new and updated objects, following the rules of [@!I-D.ietf-rpp-json, section 4] and the Extension Framework of [@!I-D.ietf-rpp-json, section 7].

The extension defines one JSON Schema document, <https://github.com/pawel-kow/ietf-rpp-api-epp-proxy-python/blob/main/.spec/verification-extension.schema.json>. Every definition of the extension has the prefix `ext.verification.`. It refers to the Component Objects of the message components extension by their names, `#/$defs/ext.messages.<definition>` [@!RPP-MESSAGES].

A profile that constrains the values or the number of the Verifications of a contact constrains the definitions `ext.verification.contact.create`, `ext.verification.contact.update`, and `ext.verification.verificationInformation.create`, named by the `$id` of the schema document of this extension and the pointer of the definition.

## Extension Mapping {#extension-mapping}

The Extension Mapper maps the base definitions to the definitions of the extension:

```json
{
  "rpp:extends": {
    "#/$defs/contact.create": "#/$defs/ext.verification.contact.create",
    "#/$defs/contact.read": "#/$defs/ext.verification.contact.read",
    "#/$defs/contact.update": "#/$defs/ext.verification.contact.update",
    "#/$defs/processes.read": "#/$defs/ext.verification.processes.read"
  }
}
```

The keys of the Extension Mapper and the `$ref` values refer to the base definitions by their keys in the shared `$defs` object [@!I-D.ietf-rpp-json, section 4.10], because the JSON Schema document of the base specifications has no `$id` yet.

The schema document states the Name, Identifier, and Version of (#overview) in the property `rpp:extension`. The New objects are Component Objects, a Process Object, and message types, and `objects` names only Data Objects:

```json
{
  "rpp:extension": {
    "name": "RPP Verification",
    "id": "io.github.pawel-kow.rpp.verification",
    "version": "0.1.0",
    "objects": []
  }
}
```

## Message Type Mapping {#message-type-mapping}

The schema document maps the Identifier of each message type of the extension to its definition in the member `rpp:messages`, as the message components extension defines for a dependent extension [@!RPP-MESSAGES]:

```json
{
  "rpp:messages": {
    "domainStatusMessage": "#/$defs/ext.verification.domainStatusMessage.read",
    "contactVerificationMessage": "#/$defs/ext.verification.contactVerificationMessage.read"
  }
}
```

## Contact Data Object {#json-contact}

Create request schema:

<!-- definition ext.verification.contact.create -->
```json
{
  "$defs": {
    "ext.verification.contact.create": {
      "type": "object",
      "properties": {
        "verifications": { "type": "array", "uniqueItems": true, "items": { "$ref": "#/$defs/ext.verification.verificationInformation.create" } }
      }
    }
  }
}
```

Read response schema:

<!-- definition ext.verification.contact.read -->
```json
{
  "$defs": {
    "ext.verification.contact.read": {
      "type": "object",
      "properties": {
        "verifications": { "type": "array", "items": { "$ref": "#/$defs/ext.verification.verificationInformation.read" } }
      }
    }
  }
}
```

Update request schema:

<!-- definition ext.verification.contact.update -->
```json
{
  "$defs": {
    "ext.verification.contact.update": {
      "type": "object",
      "properties": {
        "verifications": { "type": "array", "uniqueItems": true, "items": { "$ref": "#/$defs/ext.verification.verificationInformation.create" } }
      }
    }
  }
}
```

The Verification Information Object in a Create or Update request, with every data element required. The Claims, the Evidence, the Method, and the Trust Framework are not enumerated, as their values are server policy (#verification-information):

<!-- definition ext.verification.verificationInformation.create -->
```json
{
  "$defs": {
    "ext.verification.verificationInformation.create": {
      "type": "object",
      "properties": {
        "@type": { "type": "string", "const": "verificationInformation" },
        "claims": { "type": "array", "minItems": 1, "uniqueItems": true, "items": { "type": "string", "minLength": 1 } },
        "result": { "type": "string", "enum": ["success", "failed"] },
        "reference": { "type": "string", "minLength": 1 },
        "date": { "type": "string", "format": "date-time" },
        "evidence": { "type": "string", "minLength": 1 },
        "method": { "type": "string", "minLength": 1 },
        "trustFramework": { "type": "string", "minLength": 1 }
      },
      "required": ["@type", "claims", "result", "reference", "date", "evidence", "method", "trustFramework"]
    }
  }
}
```

The Verification Information Object in a response, in which only the Claims and the Result are required:

<!-- definition ext.verification.verificationInformation.read -->
```json
{
  "$defs": {
    "ext.verification.verificationInformation.read": {
      "type": "object",
      "properties": {
        "@type": { "type": "string", "const": "verificationInformation", "readOnly": true },
        "claims": { "type": "array", "minItems": 1, "items": { "type": "string" } },
        "result": { "type": "string", "enum": ["success", "failed"] },
        "reference": { "type": "string" },
        "date": { "type": "string", "format": "date-time" },
        "evidence": { "type": "string" },
        "method": { "type": "string" },
        "trustFramework": { "type": "string" }
      },
      "required": ["@type", "claims", "result"]
    }
  }
}
```

The rule that two entries of the Verifications are not equal is `uniqueItems`. Which values of the Claims, the Evidence, the Method, and the Trust Framework a server supports, the maximum number of entries, and whether a combination of them is allowed are server policy and are not expressed in this schema. A profile can express the values and the maximum (#json-schema).

## Processes Object {#json-processes}

Read response schema:

<!-- definition ext.verification.processes.read -->
```json
{
  "$defs": {
    "ext.verification.processes.read": {
      "type": "object",
      "properties": {
        "verificationProcess": {
          "type": "array",
          "items": { "$ref": "#/$defs/ext.verification.verificationProcess.reference" },
          "readOnly": true
        }
      }
    }
  }
}
```

## Verification Process Object {#json-verification-process}

### Read

Read response schema:

<!-- definition ext.verification.verificationProcess.read -->
```json
{
  "$defs": {
    "ext.verification.verificationProcess.read": {
      "type": "object",
      "properties": {
        "@type": { "type": "string", "const": "verificationProcess", "readOnly": true },
        "processId": { "type": "string", "readOnly": true },
        "holdDeadline": { "type": "string", "format": "date-time", "readOnly": true },
        "deletionDeadline": { "type": "string", "format": "date-time", "readOnly": true },
        "holders": { "type": "array", "minItems": 1, "items": { "$ref": "#/$defs/ext.verification.holderVerification.read" }, "readOnly": true }
      },
      "required": ["@type", "holders"],
      "anyOf": [{ "required": ["holdDeadline"] }, { "required": ["deletionDeadline"] }]
    }
  }
}
```

The Holder Verification Object:

<!-- definition ext.verification.holderVerification.read -->
```json
{
  "$defs": {
    "ext.verification.holderVerification.read": {
      "type": "object",
      "properties": {
        "@type": { "type": "string", "const": "holderVerification", "readOnly": true },
        "holder": { "$ref": "#/$defs/contact.reference", "readOnly": true },
        "verifications": { "type": "array", "items": { "$ref": "#/$defs/ext.verification.verificationInformation.read" }, "readOnly": true }
      },
      "required": ["@type"]
    }
  }
}
```

### Reference

<!-- definition ext.verification.verificationProcess.reference -->
```json
{
  "$defs": {
    "ext.verification.verificationProcess.reference": {
      "type": "object",
      "properties": {
        "@type": { "type": "string", "const": "verificationProcess" },
        "processId": { "type": "string", "readOnly": true }
      },
      "required": ["@type", "processId"]
    }
  }
}
```

## Message Types {#json-message-types}

Each message type repeats the data elements that it inherits as top-level properties [@!I-D.ietf-rpp-json, section 6.2.16]. The value of `objectType` of a referenced object is constrained with `allOf`.

Domain Status Message Object:

<!-- definition ext.verification.domainStatusMessage.read -->
```json
{
  "$defs": {
    "ext.verification.domainStatusMessage.read": {
      "type": "object",
      "properties": {
        "@type": { "type": "string", "const": "domainStatusMessage", "readOnly": true },
        "objectType": { "type": "string", "const": "domainName", "readOnly": true },
        "objectId": { "type": "string", "readOnly": true },
        "status": { "type": "array", "minItems": 1, "items": { "$ref": "#/$defs/domainStatus.read" }, "readOnly": true },
        "holders": { "type": "array", "minItems": 1, "items": { "allOf": [{ "$ref": "#/$defs/ext.messages.objectReference.read" }, { "properties": { "objectType": { "const": "contact" } } }] }, "readOnly": true },
        "holdDeadline": { "type": "string", "format": "date-time", "readOnly": true },
        "deletionDeadline": { "type": "string", "format": "date-time", "readOnly": true },
        "notices": { "type": "array", "items": { "$ref": "#/$defs/ext.messages.registryNotice.read" }, "readOnly": true }
      },
      "required": ["@type", "objectType", "objectId", "status", "holders"]
    }
  }
}
```

Contact Verification Message Object:

<!-- definition ext.verification.contactVerificationMessage.read -->
```json
{
  "$defs": {
    "ext.verification.contactVerificationMessage.read": {
      "type": "object",
      "properties": {
        "@type": { "type": "string", "const": "contactVerificationMessage", "readOnly": true },
        "objectType": { "type": "string", "const": "contact", "readOnly": true },
        "objectId": { "type": "string", "readOnly": true },
        "claims": { "type": "array", "minItems": 1, "items": { "type": "string" }, "readOnly": true },
        "referencedDomains": { "type": "integer", "minimum": 0, "readOnly": true },
        "earliestHold": { "allOf": [{ "$ref": "#/$defs/ext.messages.datedObjectReference.read" }, { "properties": { "objectType": { "const": "domainName" } } }], "readOnly": true },
        "earliestDeletion": { "allOf": [{ "$ref": "#/$defs/ext.messages.datedObjectReference.read" }, { "properties": { "objectType": { "const": "domainName" } } }], "readOnly": true },
        "notices": { "type": "array", "minItems": 1, "items": { "$ref": "#/$defs/ext.messages.registryNotice.read" }, "readOnly": true }
      },
      "required": ["@type", "objectType", "objectId", "claims", "referencedDomains", "earliestDeletion", "notices"]
    }
  }
}
```

# Examples {#examples}

This section is non-normative.

## Contact {#examples-contact}

### Create

Example contact create request with verification information:

<!-- example valid contact.create -->
```json
{
    "@type": "contact",
    "id": "sh8013",
    "contactInfo": {
        "@type": "Card",
        "version": "2.0",
        "kind": "individual",
        "name": { "full": "Jane Doe" },
        "addresses": {
            "addr": {
                "components": [
                    { "kind": "name", "value": "Example Street 1" },
                    { "kind": "locality", "value": "Example City" },
                    { "kind": "postcode", "value": "12345" }
                ],
                "countryCode": "DE"
            }
        },
        "emails": { "email": { "address": "jane@example.com" } },
        "phones": { "voice": { "number": "tel:+49.6912345678" } }
    },
    "verifications": [
        {
            "@type": "verificationInformation",
            "claims": [ "name", "address" ],
            "result": "success",
            "reference": "ABC123/45GHT",
            "date": "2026-11-11T14:36:21Z",
            "evidence": "idcard",
            "method": "auth",
            "trustFramework": "eidas"
        }
    ]
}
```

### Read

Example contact read response of the sponsoring client:

<!-- example valid contact.read -->
```json
{
    "@type": "contact",
    "id": "sh8013",
    "provMetadata": {
        "@type": "provMetadata",
        "spClientId": "ClientX",
        "upDate": "2026-11-12T09:00:00Z"
    },
    "status": [ { "@type": "contactStatus", "label": "ok" } ],
    "contactInfo": {
        "@type": "Card",
        "version": "2.0",
        "kind": "individual",
        "name": { "full": "Jane Doe" },
        "addresses": {
            "addr": {
                "components": [
                    { "kind": "name", "value": "Example Street 1" },
                    { "kind": "locality", "value": "Example City" },
                    { "kind": "postcode", "value": "12345" }
                ],
                "countryCode": "DE"
            }
        },
        "emails": { "email": { "address": "jane@example.com" } },
        "phones": { "voice": { "number": "tel:+49.6912345678" } }
    },
    "verifications": [
        {
            "@type": "verificationInformation",
            "claims": [ "name", "address" ],
            "result": "success",
            "reference": "ABC123/45GHT",
            "date": "2026-11-11T14:36:21Z",
            "evidence": "idcard",
            "method": "auth",
            "trustFramework": "eidas"
        }
    ]
}
```

### Update

Example contact partial update request that adds the result of a failed verification of the email address:

```json
[
  {
    "op": "add",
    "path": "/verifications",
    "value": {
      "@type": "verificationInformation",
      "claims": [ "email" ],
      "result": "failed",
      "reference": "ABC123/45GHU",
      "date": "2026-11-12T09:00:00Z",
      "evidence": "email_ver_transaction_log",
      "method": "reachability",
      "trustFramework": "eidas"
    }
  }
]
```

The following contact full update request validates against the Effective Schema, but a server whose policy does not support the claim `phone` rejects it (see (#verification-information)):

<!-- example valid contact.update -->
```json
{
    "@type": "contact",
    "contactInfo": {
        "@type": "Card",
        "version": "2.0",
        "kind": "individual",
        "name": { "full": "Jane Doe" },
        "phones": { "voice": { "number": "tel:+49.6912345678" } }
    },
    "verifications": [
        {
            "@type": "verificationInformation",
            "claims": [ "phone" ],
            "result": "success",
            "reference": "ABC123/45GHW",
            "date": "2026-11-11T14:36:21Z",
            "evidence": "utility_account",
            "method": "data",
            "trustFramework": "eidas"
        }
    ]
}
```

## Verification {#examples-verification}

Example verification read response of the sponsoring client for a domain name on hold:

<!-- example valid verificationProcess.read -->
```json
{
    "@type": "verificationProcess",
    "deletionDeadline": "2026-11-24T14:51:08Z",
    "holders": [
        {
            "@type": "holderVerification",
            "holder": { "@type": "contact", "id": "sh8013" },
            "verifications": [
                {
                    "@type": "verificationInformation",
                    "claims": [ "name" ],
                    "result": "failed",
                    "reference": "ABC123/45GHV",
                    "date": "2026-11-10T10:00:00Z",
                    "evidence": "idcard",
                    "method": "physical_document",
                    "trustFramework": "eidas"
                }
            ]
        }
    ]
}
```

Example verification read response of another client with Object Authorisation for the same domain name:

<!-- example valid verificationProcess.read -->
```json
{
    "@type": "verificationProcess",
    "deletionDeadline": "2026-11-24T14:51:08Z",
    "holders": [
        {
            "@type": "holderVerification",
            "verifications": [
                { "@type": "verificationInformation", "claims": [ "name" ], "result": "failed" }
            ]
        }
    ]
}
```

## Messages {#examples-messages}

Example message read response with a Domain Status Message Object:

<!-- example valid message.read -->
```json
{
    "@type": "message",
    "id": "8960348c-2a2b-4c41-9d8e-1f7e2b6c0a11",
    "creationDate": "2026-11-12T14:51:08Z",
    "status": "queued",
    "data": {
        "@type": "domainStatusMessage",
        "objectType": "domainName",
        "objectId": "foo.example",
        "status": [ { "@type": "domainStatus", "label": "serverHold" } ],
        "holders": [
            { "@type": "objectReference", "objectType": "contact", "objectId": "sh8013" }
        ],
        "deletionDeadline": "2026-11-24T14:51:08Z",
        "notices": [
            {
                "@type": "registryNotice",
                "code": "1001",
                "text": "Verification information must be provided for the holders to avoid deletion",
                "arguments": [ "2026-11-24T14:51:08Z" ]
            }
        ]
    }
}
```

Example message read response with a Contact Verification Message Object:

<!-- example valid message.read -->
```json
{
    "@type": "message",
    "id": "5d1c7a40-8b3e-4f0a-a6d2-3c9e8f1b2d44",
    "creationDate": "2026-11-12T15:00:00Z",
    "status": "queued",
    "data": {
        "@type": "contactVerificationMessage",
        "objectType": "contact",
        "objectId": "sh8013",
        "claims": [ "name", "address" ],
        "referencedDomains": 2,
        "earliestDeletion": {
            "@type": "datedObjectReference",
            "objectType": "domainName",
            "objectId": "foo.example",
            "date": "2026-11-24T14:51:08Z"
        },
        "notices": [
            {
                "@type": "registryNotice",
                "code": "1002",
                "text": "Please provide the requested verification information by an update of the contact"
            }
        ]
    }
}
```

## Invalid Examples {#examples-invalid}

Example contact create request with verification information without the evidence:

<!-- example invalid contact.create -->
```json
{
    "@type": "contact",
    "id": "sh8013",
    "contactInfo": {
        "@type": "Card",
        "version": "2.0",
        "kind": "individual",
        "name": { "full": "Jane Doe" },
        "emails": { "email": { "address": "jane@example.com" } }
    },
    "verifications": [
        {
            "@type": "verificationInformation",
            "claims": [ "name" ],
            "result": "success",
            "reference": "ABC123/45GHT",
            "date": "2026-11-11T14:36:21Z",
            "method": "auth",
            "trustFramework": "eidas"
        }
    ]
}
```

Example contact update request with a result other than `success` or `failed`:

<!-- example invalid contact.update -->
```json
{
    "@type": "contact",
    "contactInfo": {
        "@type": "Card",
        "version": "2.0",
        "kind": "individual",
        "name": { "full": "Jane Doe" }
    },
    "verifications": [
        {
            "@type": "verificationInformation",
            "claims": [ "name" ],
            "result": "pending",
            "reference": "ABC123/45GHX",
            "date": "2026-11-11T14:36:21Z",
            "evidence": "passport",
            "method": "physical_document",
            "trustFramework": "eidas"
        }
    ]
}
```

Example verification read response without a deadline:

<!-- example invalid verificationProcess.read -->
```json
{
    "@type": "verificationProcess",
    "holders": [
        { "@type": "holderVerification", "holder": { "@type": "contact", "id": "sh8013" } }
    ]
}
```

Example message read response with a Domain Status Message Object without a status:

<!-- example invalid message.read -->
```json
{
    "@type": "message",
    "id": "8960348c-2a2b-4c41-9d8e-1f7e2b6c0a11",
    "creationDate": "2026-11-12T14:51:08Z",
    "status": "queued",
    "data": {
        "@type": "domainStatusMessage",
        "objectType": "domainName",
        "objectId": "foo.example",
        "holders": [
            { "@type": "objectReference", "objectType": "contact", "objectId": "sh8013" }
        ]
    }
}
```

# IANA Considerations {#iana}

This document has no IANA actions. The extension is a private extension [@!I-D.wullink-rpp-extension-guidelines, section 10], and its Identifier is formed by reverse domain name notation [@!I-D.wullink-rpp-extension-guidelines, section 7] under the domain `pawel-kow.github.io`.

For a standardised version of the extension, the following entries would be registered in the RPP Data Object Registry [@!I-D.ietf-rpp-data-objects].

Object: verificationInformation

Object Name: Verification Information Object

Object Type: Component

Description: A record of a verification of the contact information of a contact: the claims verified, the result, the date, the evidence, the method, and the trust framework.

Reference: [This-ID]

Data Elements

| Element Identifier | Element Name | Card. | Mutability | Data Type | Description |
| ------------------ | ------------ | ----- | ---------- | --------- | ----------- |
| claims | Claims | 1+ | read-write | String | The claims of the contact information that were verified. |
| result | Result | 1 | read-write | String | The result of the verification. |
| reference | Reference | 0-1 | read-write | String | An identifier of the verification in the records of the sponsoring client. |
| date | Date | 0-1 | read-write | Timestamp | The date and time of the verification. |
| evidence | Evidence | 0-1 | read-write | String | The kind of evidence on which the verification is based. |
| method | Method | 0-1 | read-write | String | The method of the verification. |
| trustFramework | Trust Framework | 0-1 | read-write | String | The trust framework whose rules the verification follows. |

Object: holderVerification

Object Name: Holder Verification Object

Object Type: Component

Description: The verification information of one holder of a domain name.

Reference: [This-ID]

Data Elements

| Element Identifier | Element Name | Card. | Mutability | Data Type | Description |
| ------------------ | ------------ | ----- | ---------- | --------- | ----------- |
| holder | Holder | 0-1 | read-only | Aggregation[Contact Data Object] | The holder. |
| verifications | Verifications | 0+ | read-only | Verification Information Object | The verifications of the holder. |

Object: contact (additions)

Data Elements

| Element Identifier | Element Name  | Card. | Mutability | Data Type                       | Description                                                                 |
| ------------------ | ------------- | ----- | ---------- | ------------------------------- | --------------------------------------------------------------------------- |
| verifications      | Verifications | 0+    | read-write | Verification Information Object | The verifications of the contact information that the sponsoring client performed. |

Object: processes (additions)

Data Elements

| Element Identifier   | Element Name           | Card. | Mutability | Data Type                                | Description                                           |
| -------------------- | ---------------------- | ----- | ---------- | ---------------------------------------- | ----------------------------------------------------- |
| verificationProcess  | Verification Processes | 0+    | read-only  | Aggregation[Verification Process Object] | The verification processes of the owning domain name. |

Object: verificationProcess

Object Name: Verification Process Object

Object Type: Process

Extends: baseProcess

Description: Represents the verification of the holders of a domain name that the server requires, with its deadlines.

Reference: [This-ID]

Data Elements

| Element Identifier | Element Name      | Card. | Mutability | Data Type                  | Description |
| ------------------ | ----------------- | ----- | ---------- | -------------------------- | ----------- |
| holdDeadline       | Hold Deadline     | 0-1   | read-only  | Timestamp                  | The date and time after which the server places the domain name on hold. |
| deletionDeadline   | Deletion Deadline | 0-1   | read-only  | Timestamp                  | The date and time after which the server deletes the domain name. |
| holders            | Holders           | 1+    | read-only  | Holder Verification Object | The verification information of the holders of the domain name. |

Operations: read. Input Data Elements: (None). Parameters: (None).

Object: domainStatusMessage

Object Name: Domain Status Message Object

Object Type: Component

Extends: baseMessage

Description: Notification for the sponsoring client of the status of a domain name that the server decided after a request of the client, for example after a risk assessment, and of the deadlines to provide verification information.

Reference: [This-ID]

Data Elements

| Element Identifier | Element Name | Card. | Mutability | Data Type | Description |
| ------------------ | ------------ | ----- | ---------- | --------- | ----------- |
| status | Status | 1+ | read-only | Domain Name Status Object | The status of the domain name. |
| holders | Holders | 1+ | read-only | Object Reference Object | The holders of the domain name that the notification concerns. |
| holdDeadline | Hold Deadline | 0-1 | read-only | Timestamp | The date and time by which verification information must be provided, after which the server places the domain name on hold. |
| deletionDeadline | Deletion Deadline | 0-1 | read-only | Timestamp | The date and time by which verification information must be provided, after which the server deletes the domain name. |
| notices | Notices | 0+ | read-only | Registry Notice Object | The notices of the registry about the event that the message reports. |

Object: contactVerificationMessage

Object Name: Contact Verification Message Object

Object Type: Component

Extends: baseMessage

Description: Notification for the sponsoring client that verification information must be provided for a contact, to avoid that the domain names that refer to it are placed on hold or deleted.

Reference: [This-ID]

Data Elements

| Element Identifier | Element Name | Card. | Mutability | Data Type | Description |
| ------------------ | ------------ | ----- | ---------- | --------- | ----------- |
| claims | Claims | 1+ | read-only | String | The claims of the contact to verify, for example `name`, `address`, `email`, or `phone`. |
| referencedDomains | Referenced Domain Names | 1 | read-only | Integer | The number of domain names that refer to the contact. |
| earliestHold | Earliest Hold | 0-1 | read-only | Dated Object Reference Object | The domain name that refers to the contact and that the server places on hold first, with the deadline for it. |
| earliestDeletion | Earliest Deletion | 1 | read-only | Dated Object Reference Object | The domain name that refers to the contact and that the server deletes first, with the deadline for it. |
| notices | Notices | 1+ | read-only | Registry Notice Object | The notices of the registry about the event that the message reports. |

Object: message (additions)

Operation: query

Parameters: the values of `type` (Message Type) include the identifiers of the message types above.

# Security Considerations {#security}

The extension inherits the authentication and authorisation services of the objects it extends [@!I-D.wullink-rpp-extension-guidelines, section 12]. Only the sponsoring client of a contact provides and reads its Verifications, and a server queues the message types of the extension for the sponsoring client of the domain name or the contact only.

A Read of a Verification Process Object by another client requires the Object Authorisation of the domain name (#verification-process-read), so that a client that does not know it cannot learn whether the holders of a domain name are verified, or the deadlines after which the domain name is placed on hold or deleted.

A failed verification, or a verification that is not provided by a deadline, can lead the server to place a domain name on hold or to delete it, so that it no longer resolves. A client that provides Verifications for a holder therefore affects every domain name that the contact holds.

# Privacy Considerations {#privacy}

A Verification Information Object records how the contact information of a holder, who can be a natural person, was verified: which claims, with which result, when, with which kind of evidence, for example an identity card or a passport, and by which method. It is personal data that the sponsoring client processes to meet verification obligations, such as those of [@NIS2, Article 28]. It contains the kind of the evidence and not the evidence itself. A client SHOULD NOT put personal data, such as the number of an identity document, in the Reference, because the Reference serves only to find the record of the verification at the sponsoring client, and the server can pass it to the registry.

The server discloses the complete verification information of a contact to the sponsoring client only, in the Read of the contact and of the Verification Process Object of a domain name that the contact holds. To another client that presents the Object Authorisation of a domain name, it discloses the Claims and the Result of the verification information of each holder, without the Handle ID of the holder. It discloses verification information to no other client. A server that records its exchanges with the registry in logs handles the verification information in them as personal data: it limits access to those logs and how long it keeps them.

The message types of the extension name contacts by their Handle ID and carry no contact information, such as the name or the postal address of a holder. The Claims of a Contact Verification Message Object name the kinds of contact information to verify, not their values, and the message types carry no verification information. The privacy considerations of the Registry Notice Object [@!RPP-MESSAGES] apply to their notices.

# Internationalisation Considerations {#i18n}

None.

{removeInRFC="true"}
{toc="exclude"}
# Changes History

{toc="exclude"}
{numbered="false"}
## 0.1.0

* initial version: the verification information object and the data element verifications of the contact data object, the holder verification object, the verification process object and its data element of the processes object, and the domain status and contact verification message types, moved from the extension de.denic.rpp.rri 0.3.0, with the values of the claims, the evidence, the method and the trust framework and the number of verifications of a contact left to the policy of the server, the claim phone, and the vocabulary of openid connect for identity assurance as a source of values #264

{backmatter}

<reference anchor="RPP-MESSAGES" target="https://github.com/pawel-kow/ietf-rpp-api-epp-proxy-python/blob/main/docs/extensions/messages-extension.md">
  <front>
    <title>Message Components Extension for the RESTful Provisioning Protocol (RPP)</title>
    <author initials="P." surname="Kowalik" fullname="Pawel Kowalik"/>
    <date year="2026" month="November"/>
  </front>
</reference>

<reference anchor="NIS2" target="https://eur-lex.europa.eu/eli/dir/2022/2555/oj">
  <front>
    <title>Directive (EU) 2022/2555 of the European Parliament and of the Council of 14 December 2022 on measures for a high common level of cybersecurity across the Union (NIS 2 Directive)</title>
    <author>
      <organization>European Parliament and Council of the European Union</organization>
    </author>
    <date year="2022" month="December"/>
  </front>
</reference>

<reference anchor="OIDC-IDA" target="https://openid.net/">
  <front>
    <title>OpenID Connect for Identity Assurance 1.0</title>
    <author>
      <organization>OpenID Foundation</organization>
    </author>
  </front>
</reference>

<reference anchor="OIDC-IDA-SCHEMA" target="https://openid.net/">
  <front>
    <title>OpenID Identity Assurance Schema Definition 1.0</title>
    <author>
      <organization>OpenID Foundation</organization>
    </author>
  </front>
</reference>
