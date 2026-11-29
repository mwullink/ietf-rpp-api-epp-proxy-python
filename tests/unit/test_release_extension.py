"""The release extension (docs/extensions/release-extension.md) with and without the rri extension, which adds `keepNameservers` to
its Process Object: the first extension that extends a prefixed definition of another one."""
import pytest

from extensions.release.core.model.release import Release
from extensions.release.rpp.mapping import release_process
from extensions.release.rpp.mapping.release_process_members import RELEASE_PROCESS_MEMBERS
from rpp.mapping.message.messages import model_to_rpp
from rpp.schema.effective_schema import compose
from rpp.schema.extensions import EXTENSIONS
from tests.helper.profiles import RRI_PROFILE
from tests.unit.test_rri_messages import backend, queue

pytestmark = pytest.mark.lazy_schemas

MESSAGES = "io.github.pawel-kow.rpp.messages"
RELEASE = "io.github.pawel-kow.rpp.release"
RRI = "de.denic.rpp.rri"

WITH_RRI = (MESSAGES, RELEASE, RRI)
RELEASE_ONLY = (MESSAGES, RELEASE)


def test_release_with_rri_takes_keep_nameservers_and_states_what_applied():
    release = release_process.rpp_to_release({"@type": "releaseProcess", "keepNameservers": False}, WITH_RRI)

    assert release == Release(keep_nameservers=False)
    assert release_process.model_to_rpp(release, WITH_RRI) == {"@type": "releaseProcess", "keepNameservers": False}


def test_release_with_rri_and_no_member_keeps_the_name_servers_and_says_so():
    release = release_process.rpp_to_release({"@type": "releaseProcess"}, WITH_RRI)

    assert release == Release(keep_nameservers=True)
    assert release_process.model_to_rpp(release, WITH_RRI) == {"@type": "releaseProcess", "keepNameservers": True}


def test_release_alone_refuses_keep_nameservers_and_has_no_member_in_its_answer():
    with pytest.raises(ValueError, match="Undeclared property: 'keepNameservers'"):
        release_process.rpp_to_release({"@type": "releaseProcess", "keepNameservers": False}, RELEASE_ONLY)

    release = release_process.rpp_to_release({"@type": "releaseProcess"}, RELEASE_ONLY)

    assert release == Release()
    assert release_process.model_to_rpp(release, RELEASE_ONLY) == {"@type": "releaseProcess"}


def test_the_effective_schema_composes_the_definition_of_release_with_the_one_of_rri():
    with_rri = compose([EXTENSIONS[e] for e in WITH_RRI], [], inject=False)
    without = compose([EXTENSIONS[e] for e in RELEASE_ONLY], [], inject=False)

    for definition, branch in (("create", "ext.rri.releaseProcess.create"), ("read", "ext.rri.releaseProcess.read")):
        holder = with_rri[f"ext.release.releaseProcess.{definition}"]
        assert {"$ref": f"#/$defs/{branch}"} in holder["allOf"]
        assert without[f"ext.release.releaseProcess.{definition}"].get("allOf") is None
    assert "keepNameservers" in with_rri["ext.rri.releaseProcess.create"]["properties"]


def test_several_extensions_keep_the_name_servers_only_if_every_one_does():
    assert RELEASE_PROCESS_MEMBERS._merge([True, False]) == Release(keep_nameservers=False)
    assert RELEASE_PROCESS_MEMBERS._merge([True, True]) == Release(keep_nameservers=True)
    assert RELEASE_PROCESS_MEMBERS._merge([]) == Release(keep_nameservers=True)


def test_the_leaves_of_the_profile_hold_the_release_with_those_of_rri_and_authinfo():
    assert RRI_PROFILE.domainName.processes.releaseProcess.operations == ("create",)
    assert RRI_PROFILE.domainName.processes.verificationProcess.operations == ("read",)
    assert RRI_PROFILE.domainName.processes.authInfoProcess.operations == ("create", "read", "delete")


def test_a_preset_without_release_gets_a_service_notice_for_the_release_of_a_domain():
    gateway, _ = backend(queue("domainTransit"))
    message = gateway.messages.poll().payload.message

    with_it = model_to_rpp(message, backend_name="RRI", extensions=RRI_PROFILE.extensions)["data"]
    without = model_to_rpp(message, backend_name="RRI", extensions=tuple(e for e in RRI_PROFILE.extensions if e not in (RELEASE, RRI)))["data"]

    assert with_it["@type"] == "domainReleaseMessage" and with_it["objectType"] == "domainName"
    assert without["@type"] == "serviceNoticeMessage"
