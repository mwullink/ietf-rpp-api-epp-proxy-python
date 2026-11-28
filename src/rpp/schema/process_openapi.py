"""The OpenAPI paths of the Process Objects an extension adds to a domain name. Core §16.1 derives the paths from the
Identifier of an object (guidelines §5.7); the OpenAPI document of the drafts has none of them, so they are made from the
paths of the domain's transfer processes (not approve and reject), under the plural of the identifier (core §16.1.1). Their
schemas are plain objects: the mappers validate with the schema of the extension. Operations without a handler (a list, a
read by id, the update) answer 501."""
import copy
import re
from dataclasses import dataclass

TEMPLATE = "domainNameTransferProcesses"

SUFFIXES = ("", "/latest", "/{processId}")

OPERATIONS = {"transferCreate": "create", "transferRead": "read", "transferDelete": "delete",
              "transferReadInstance": "readInstance", "transferDeleteInstance": "deleteInstance"}

SCHEMA_REF = re.compile(r"^#/components/schemas/gen\.domainTransferProcess(\.\w+)$")


def plural(identifier: str) -> str:
    """Core §16.1.1, for the identifiers here: `es` after an `s` (`authInfoProcess` is `authInfoProcesses`)."""
    return f"{identifier}es" if identifier.endswith("s") else f"{identifier}s"


@dataclass(frozen=True)
class ProcessPaths:
    """A Process Object of a domain name: its identifier, the operationId prefix of its paths, and the module of its handlers."""
    identifier: str
    prefix: str
    controller: str


def _renamed(node, schemas: dict, process: ProcessPaths):
    """The node of a path of the domain's transfer process, for another process: its operationIds and schemas renamed, its
    descriptions left out, as they describe the transfer, and its handler named."""
    if isinstance(node, list):
        return [_renamed(item, schemas, process) for item in node]
    if not isinstance(node, dict):
        return node
    renamed = {}
    for key, value in node.items():
        if key == "description" and isinstance(value, str) and "operationId" in node:
            continue
        if key == "operationId":
            operation = value.removeprefix(f"{TEMPLATE}_")
            value = f"{process.prefix}_{OPERATIONS.get(operation, operation)}"
        elif key == "$ref" and isinstance(value, str):
            match = SCHEMA_REF.fullmatch(value)
            if match:
                name = f"ext.{process.identifier}{match.group(1)}"
                schemas[name] = {"type": "object", "description": "Validated with the schema of the extension"}
                value = f"#/components/schemas/{name}"
        renamed[key] = _renamed(value, schemas, process)
    if "operationId" in renamed:
        renamed["x-openapi-router-controller"] = process.controller
    return renamed


def process_paths(drafts: dict, schemas: dict, processes: tuple[ProcessPaths, ...]) -> dict:
    """The paths of the processes of a domain name, from the OpenAPI document `drafts`, which it reads and does not change;
    the schemas they refer to are added to `schemas`."""
    paths = {}
    template = "/domainNames/{name}/processes/transferProcesses"
    for process in processes:
        for suffix in SUFFIXES:
            path = copy.deepcopy(drafts["paths"][f"{template}{suffix}"])
            paths[f"/domainNames/{{name}}/processes/{plural(process.identifier)}{suffix}"] = _renamed(path, schemas, process)
    return paths
