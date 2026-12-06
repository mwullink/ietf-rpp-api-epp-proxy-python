"""#294: the logging keys of the configuration, `rpp_log_level` and `rpp_debug_log_*`."""
import pytest

from settings.load_settings import load_settings
from settings.logging_settings import DEFAULT_CATEGORIES


def write(tmp_path, extra=""):
    path = tmp_path / "c.yaml"
    path.write_text("rpp_epp_host: h\n" + extra)
    return str(path)


def test_without_the_keys_the_level_is_info_and_the_debug_log_off_with_the_default_categories(tmp_path):
    logging = load_settings(write(tmp_path)).logging

    assert logging.rpp_log_level == "INFO" and logging.rpp_debug_log_enabled is False
    assert logging.rpp_debug_log_max_bytes == 8192
    assert logging.rpp_debug_log_categories == DEFAULT_CATEGORIES
    assert DEFAULT_CATEGORIES["wire"] == ("registry_adapter.common.transport",)
    assert "registry_adapter" in DEFAULT_CATEGORIES["proxy"] and "rpp" in DEFAULT_CATEGORIES["proxy"]


def test_the_keys_are_read(tmp_path):
    logging = load_settings(write(tmp_path, "rpp_log_level: debug\nrpp_debug_log_enabled: true\n"
                                            "rpp_debug_log_max_bytes: 4096\n"
                                            "rpp_debug_log_categories:\n  wire: [registry_adapter.common]\n"
                                            "  epp: [registry_adapter.epp, registry_adapter.common.transport]\n")).logging

    assert logging.rpp_log_level == "DEBUG" and logging.rpp_debug_log_enabled is True
    assert logging.rpp_debug_log_max_bytes == 4096
    assert logging.rpp_debug_log_categories == {
        "wire": ("registry_adapter.common",), "epp": ("registry_adapter.epp", "registry_adapter.common.transport")}


@pytest.mark.parametrize("extra, key", [
    ("rpp_log_level: LOUD\n", "rpp_log_level"),
    ("rpp_debug_log_enabled: yes please\n", "rpp_debug_log_enabled"),
    ("rpp_debug_log_max_bytes: 0\n", "rpp_debug_log_max_bytes"),
    ("rpp_debug_log_max_bytes: true\n", "rpp_debug_log_max_bytes"),
    ("rpp_debug_log_categories: [wire]\n", "rpp_debug_log_categories"),
    ("rpp_debug_log_categories:\n  Wire: [a]\n", "rpp_debug_log_categories"),
    ("rpp_debug_log_categories:\n  wire: []\n", "rpp_debug_log_categories"),
    ("rpp_debug_log_categories:\n  wire: a\n", "rpp_debug_log_categories"),
    ("rpp_debug_log_categories:\n  wire: ['']\n", "rpp_debug_log_categories"),
])
def test_a_value_of_the_wrong_shape_stops_the_server(tmp_path, extra, key):
    with pytest.raises(ValueError, match=key):
        load_settings(write(tmp_path, extra))
