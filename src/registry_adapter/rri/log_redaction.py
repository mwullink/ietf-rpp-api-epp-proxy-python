"""The secrets of RRI that no log shows (#294): the password of the LOGIN, the AuthInfo of a CHPROV or an INFO (the
element `authInfo` with text; the `authInfo` of a reply that only says whether there is one is redacted too; EPP's `authInfo`, which holds a `pw`, is left to EPP's pattern), and the
SHA-256 of an AuthInfo1 (the attribute `hash` of CREATE-AUTHINFO1), which can be guessed for a short secret."""
from registry_adapter.common.redaction.secret_patterns import secret_attribute, secret_element

RRI_SECRETS = (secret_element("password"), secret_element("authInfo", text_only=True), secret_attribute("hash"))
