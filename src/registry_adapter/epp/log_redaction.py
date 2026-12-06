"""The secrets of EPP that no log shows (#294): the password of the login and its new password (RFC 5730), and the
password of an object's authInfo (`<domain:pw>`, `<contact:pw>`, RFC 5731 and 5733), whatever their prefix."""
from registry_adapter.common.redaction.secret_patterns import secret_element

EPP_SECRETS = (secret_element("pw"), secret_element("newPW"))
