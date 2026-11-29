"""The OpenAPI fragment of the release extension: the path of the Process Object it adds to a domain name
(docs/extensions/release-extension.md), made by `rpp.schema.process_openapi`."""
from rpp.schema.process_openapi import ProcessPaths, process_paths

HANDLERS = "extensions.release.rpp.handlers"

PROCESSES = (
    ProcessPaths("releaseProcess", "domainNameReleaseProcesses", f"{HANDLERS}.release_process_handlers"),
)


def openapi_fragment(drafts: dict) -> dict:
    """The paths and the schemas the extension adds to the OpenAPI document `drafts`, which it reads and does not change."""
    schemas: dict = {}
    return {"paths": process_paths(drafts, schemas, PROCESSES), "components": {"schemas": schemas}}
