import logging

from core.capabilities.backend_profile import BackendProfile
from registry_adapter.epp.extension_part import EppExtensionPart, namespace_prefixes, needed_extensions
from registry_adapter.epp.gateways.epp_contact_gateway import EppContactGateway
from registry_adapter.epp.gateways.epp_domain_gateway import EppDomainGateway
from registry_adapter.epp.gateways.epp_host_gateway import EppHostGateway
from registry_adapter.epp.gateways.epp_message_gateway import EppMessageGateway
from registry_adapter.epp.gateways.epp_organisation_gateway import EppOrganisationGateway
from registry_adapter.epp.idn_tables import IdnTables
from registry_adapter.epp.session.epp_client import EPPClient

logger = logging.getLogger(__name__)


class EppBackend:
    """The registry over one EPP session (a `RegistryBackend`). The session is the `EPPClient`'s, and the login is
    the `clID` the registry stores as sponsor."""

    def __init__(self, epp_client: EPPClient, ns_map: dict[str, str], profile: BackendProfile,
                 idn_tables: IdnTables | None = None, extension_parts: list[EppExtensionPart] = ()):
        """
        Args:
            epp_client: The session, which logs in with the EPP extensions of the parts (`login_extensions`).
            ns_map: The namespace prefixes the commands are rendered with (`rpp_epp_ns_map`); an EPP extension of a part
                that it does not name is rendered with the extension's own prefix.
            profile: What the server holds, from the config.
            idn_tables: The map between a domain's LGR and the IDN table of EPP. Without it no LGR is offered, and
                reads leave out the IDN data.
            extension_parts: The EPP parts of the registered RPP extensions (`load_extension_parts`).
        """
        idn_tables = idn_tables or IdnTables()
        ns_map = namespace_prefixes(extension_parts, ns_map)
        self.epp_client = epp_client
        self.profile = profile
        self._needed = needed_extensions(extension_parts)
        self.domains = EppDomainGateway(epp_client, ns_map, idn_tables, extension_parts)
        self.contacts = EppContactGateway(epp_client, ns_map, extension_parts)
        self.hosts = EppHostGateway(epp_client, ns_map, extension_parts)
        self.messages = EppMessageGateway(epp_client, ns_map)
        self.organisations = EppOrganisationGateway()
        self._extensions = {part.extension_id: part.gateways(epp_client, ns_map, extension_parts) for part in extension_parts
                            if part.gateways is not None}

    @property
    def sponsor_id(self) -> str:
        return self.epp_client.username

    @property
    def connected(self) -> bool:
        return self.epp_client.connected

    def extension(self, extension_id: str):
        try:
            return self._extensions[extension_id]
        except KeyError:
            raise KeyError(f"The EPP backend has no gateways for the extension {extension_id}: its part has none, or the extension "
                           f"is not registered") from None

    def connect(self) -> None:
        """Logs in. An EPP extension a part needs that the server's greeting does not offer is logged: each command that
        needs it answers 501 (`UNIMPLEMENTED_EXTENSION`)."""
        self.epp_client.connect()
        if not self.epp_client.connected:
            return
        for extension in self._needed:
            if not self.epp_client.supports_extension(extension.uri):
                logger.warning("The EPP server does not offer %s, which an RPP extension of this deployment needs: its commands "
                               "answer 501", extension.uri)

    def disconnect(self) -> None:
        self.epp_client.disconnect()

    def verify_credentials(self, user: str, password: str) -> bool:
        return self.epp_client.verify_credentials(user, password)
