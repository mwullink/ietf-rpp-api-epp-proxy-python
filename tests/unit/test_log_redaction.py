"""#294: secrets are redacted by regex on log output, whatever logged them: the patterns of EPP and RRI on every handler."""
import logging

from registry_adapter.common.redaction.redacting_filter import REDACTED, RedactingFilter
from registry_adapter.common.redaction.secret_patterns import secret_attribute, secret_element
from registry_adapter.epp.log_redaction import EPP_SECRETS
from registry_adapter.rri.log_redaction import RRI_SECRETS

PROXY_FILTER = RedactingFilter((*EPP_SECRETS, *RRI_SECRETS))


def record(msg, *args, exc_info=None):
    return logging.LogRecord("registry_adapter.common.transport.tcp_client", logging.DEBUG, __file__, 1, msg, args,
                             exc_info)


def redacted(msg, *args) -> str:
    entry = record(msg, *args)
    assert PROXY_FILTER.filter(entry)
    return entry.getMessage()


def test_the_password_of_an_epp_login_is_redacted():
    line = redacted("Sent message: %s", "<login>\n  <clID>reg-1</clID>\n  <pw>s3cret</pw>\n</login>")

    assert "s3cret" not in line and f"<pw>{REDACTED}</pw>" in line and "<clID>reg-1</clID>" in line


def test_a_new_epp_password_is_redacted():
    assert "n3w" not in redacted("<pw>old</pw><newPW>n3w</newPW>")


def test_the_authinfo_password_of_an_epp_object_is_redacted_with_its_prefix_and_attributes():
    line = redacted('<domain:authInfo><domain:pw roid="SH8013-REP">2fooBAR</domain:pw></domain:authInfo>')

    assert "2fooBAR" not in line and f'<domain:pw roid="SH8013-REP">{REDACTED}</domain:pw>' in line


def test_a_password_over_several_lines_is_redacted():
    assert "two" not in redacted("<contact:pw>one\ntwo</contact:pw>")


def test_each_secret_of_a_message_is_redacted_and_what_lies_between_them_kept():
    line = redacted("<pw>a1</pw><name>example.com</name><pw>b2</pw>")

    assert "a1" not in line and "b2" not in line and "<name>example.com</name>" in line


def test_the_password_of_an_rri_login_is_redacted():
    line = redacted("<login><user>DENIC-1000022-RRI</user><password>s3cret</password></login>")

    assert "s3cret" not in line and "DENIC-1000022-RRI" in line


def test_the_authinfo_of_an_rri_chprov_is_redacted():
    assert "Geheim-123" not in redacted("<domain:chprov><domain:authInfo>Geheim-123</domain:authInfo></domain:chprov>")


def test_the_hash_of_an_rri_authinfo1_is_redacted_and_its_other_attributes_kept():
    line = redacted('<domain:createAuthInfo1 hash="4e0a9f" expire="20271231"><domain:handle>x.de</domain:handle>')

    assert "4e0a9f" not in line and f'hash="{REDACTED}"' in line and 'expire="20271231"' in line


def test_a_message_without_a_secret_is_unchanged():
    assert redacted("<domain:info><domain:name>example.de</domain:name></domain:info>") == (
        "<domain:info><domain:name>example.de</domain:name></domain:info>")


def test_an_empty_or_self_closing_password_element_is_kept():
    assert redacted("<pw/><pw></pw>") == f"<pw/><pw>{REDACTED}</pw>"


def test_the_text_of_an_exception_is_redacted():
    try:
        raise ValueError("refused <pw>s3cret</pw>")
    except ValueError as error:
        entry = record("failed", exc_info=(type(error), error, error.__traceback__))
    PROXY_FILTER.filter(entry)

    assert "s3cret" not in logging.Formatter().format(entry)


def test_redacting_twice_changes_nothing_more():
    entry = record("<pw>%s</pw>", "s3cret")
    PROXY_FILTER.filter(entry)
    once = entry.getMessage()
    PROXY_FILTER.filter(entry)

    assert entry.getMessage() == once


def test_a_pattern_names_the_element_whatever_its_prefix_but_not_a_longer_name():
    only_pw = RedactingFilter((secret_element("pw"),))

    entry = record("<x:pw>a</x:pw><pwd>b</pwd>")
    only_pw.filter(entry)

    assert entry.getMessage() == f"<x:pw>{REDACTED}</x:pw><pwd>b</pwd>"


def test_an_attribute_pattern_takes_either_quote_but_not_a_longer_name():
    only_hash = RedactingFilter((secret_attribute("hash"),))

    entry = record("<a hash='1' bighash=\"2\"/>")
    only_hash.filter(entry)

    assert entry.getMessage() == f"<a hash='{REDACTED}' bighash=\"2\"/>"


def test_a_text_only_pattern_leaves_an_element_with_children_to_their_patterns():
    only_text = RedactingFilter((secret_element("authInfo", text_only=True),))

    entry = record("<authInfo><pw>a</pw></authInfo><authInfo>b</authInfo>")
    only_text.filter(entry)

    assert entry.getMessage() == f"<authInfo><pw>a</pw></authInfo><authInfo>{REDACTED}</authInfo>"
