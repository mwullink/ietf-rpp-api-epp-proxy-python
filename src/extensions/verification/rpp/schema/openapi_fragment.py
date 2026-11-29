"""The OpenAPI fragment of the verification extension: the path of the Process Object it adds to a domain name
(docs/extensions/verification-extension.md), made by `rpp.schema.process_openapi`."""
from rpp.schema.process_openapi import ProcessPaths, process_paths

HANDLERS = "extensions.verification.rpp.handlers"

PROCESSES = (
    ProcessPaths("verificationProcess", "domainNameVerificationProcesses", f"{HANDLERS}.verification_process_handlers"),
)


def openapi_fragment(drafts: dict) -> dict:
    """The paths and the schemas the extension adds to the OpenAPI document `drafts`, which it reads and does not change."""
    schemas: dict = {}
    return {"paths": process_paths(drafts, schemas, PROCESSES), "components": {"schemas": schemas}}
